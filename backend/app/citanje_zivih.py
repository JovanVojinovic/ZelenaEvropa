"""Čitanje živih podataka iz baze (za endpointe). Ovdje nema poziva eksternih API-ja.

Proizvodnja struje svih država (posljednjih 7 dana) i emisioni faktori drže se u memoriji procesa, da svaki
zahtjev ne čita desetine hiljada redova iz Neon baze (besplatni plan: 5 GB mrežnog prometa mjesečno). Vidi
`sati_proizvodnje` i docs/napredak.md („Manje prometa iz Neon baze").
"""
import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeli import (
    AqiSavjet, EmisioniFaktor, StrujaPreuzimanje, StrujaPrognoza, StrujaProizvodnja, VazduhPoSatu, VazduhRitam,
    VazduhStanica,
)
from app.servisi.struja import Faktor, Mjera, serija_mjera
from app.servisi.vazduh import Kategorija
from app.vrijeme import pocetak_sata, sada_utc, utc

# „Stariji podatak": posljednji potpuni izmjereni sat se završio prije više od 3 sata (npr. ENTSO-E za Albaniju i
# Sj. Makedoniju objavljuje jednom dnevno, za Crnu Goru hidro i lignit ~15 h kasnije). Prikazuje se kao informacija
# („Posljednji potpuni podaci: juče u 23:00"), ne kao greška. Riječ „kasni" se ne koristi, jer u „Put do 2030" znači
# da država kasni za ciljem. Uobičajeno: ENTSO-E objavi sat ~1 h posle njegovog kraja, a osvježavamo jednom na sat
# (hh:20), pa je posljednji sat najviše ~2,5 h star; 3 h znači da izvor stvarno kasni.
STARIJI_PODATAK_POSLE_SATI = 3
# Podatak stariji od jednog dana: u panelu umjesto „Uživo" stoji „Stariji podatak"
STARIJI_OD_DANA_SATI = 24
NAPOMENA_STARIJEG_PODATKA = "ENTSO-E za ovu državu objavljuje podatke sa zakašnjenjem."


# ---------- Keš u memoriji ----------

# Proizvodnja: koliko dana se drži (najduži period koji endpointi traže je 7 dana) i koliko se unazad ponovo čita
# za državu čije se preuzimanje promijenilo. Osvježavanje upisuje od posljednjeg sačuvanog sata − 6 h
# (PREKLAPANJE u osvjezavanje.py), pa 7 h sigurno obuhvata sve što se moglo promijeniti.
KES_DANA = 7
KES_PREKLAPANJE = timedelta(hours=7)
# Jednom dnevno se sve čita iznova (npr. posle skripte koja puni Neon, koja ne mijenja vrijeme preuzimanja)
KES_PUNO_CITANJE_S = 24 * 3600
# Emisioni faktori (ručna tabela, mijenja se samo pri pokretanju): najviše 1 h stari
KES_FAKTORA_S = 3600

_brava_kesa = threading.Lock()


@dataclass
class _KesProizvodnje:
    baza: int  # id engine-a (testovi imaju svoje baze)
    od: datetime  # najstariji sat u kešu
    ucitano: float  # time.monotonic() punog čitanja
    najnovije: datetime | None  # max(preuzeto) pri posljednjoj provjeri
    preuzeto: dict[str, datetime]  # iso3 -> vrijeme preuzimanja pri posljednjem čitanju
    sirovo: dict[str, dict[datetime, dict[str, float]]]  # iso3 -> sat -> izvor -> MW
    verzija: int = 0
    mjere: dict = field(default_factory=dict)  # (verzija, faktori) -> iso3 -> sat -> Mjera


_kes_proizvodnje: _KesProizvodnje | None = None
_kes_faktora: tuple[int, float, dict] | None = None


def obrisi_kes() -> None:
    """Briše keš (za testove i posle ručnih izmjena baze)."""
    global _kes_proizvodnje, _kes_faktora
    with _brava_kesa:
        _kes_proizvodnje = None
        _kes_faktora = None


def _procitaj_proizvodnju(sesija: Session, od: datetime, iso3: str | None = None) -> dict:
    upit = select(StrujaProizvodnja.iso3, StrujaProizvodnja.vrijeme, StrujaProizvodnja.izvor_energije,
                  StrujaProizvodnja.mw).where(StrujaProizvodnja.vrijeme >= od)
    if iso3:
        upit = upit.where(StrujaProizvodnja.iso3 == iso3)
    rezultat: dict[str, dict[datetime, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for i, t, izvor, mw in sesija.execute(upit):
        rezultat[i][utc(t)][izvor] = mw
    return rezultat


def _azuriran_kes(sesija: Session) -> _KesProizvodnje:
    """Keš proizvodnje, dopunjen iz baze samo ako se nešto promijenilo.

    Svaki poziv čita jedan red (max vremena preuzimanja). Kad se ono promijeni, čita se spisak preuzimanja
    (~40 redova) i proizvodnja samo za države čije se preuzimanje promijenilo, i to od njihovog posljednjeg
    sata u kešu − 7 h. Sve iznova: pri prvom zahtjevu, za drugu bazu i jednom dnevno.
    """
    global _kes_proizvodnje
    baza = id(sesija.get_bind())
    najnovije = sesija.scalar(select(func.max(StrujaPreuzimanje.preuzeto)))
    najnovije = utc(najnovije) if najnovije else None
    with _brava_kesa:
        k = _kes_proizvodnje
        sada = sada_utc()
        if k is None or k.baza != baza or time.monotonic() - k.ucitano > KES_PUNO_CITANJE_S:
            od = pocetak_sata(sada - timedelta(days=KES_DANA, hours=1))
            preuzeto = {i: utc(p) for i, p in sesija.execute(select(StrujaPreuzimanje.iso3, StrujaPreuzimanje.preuzeto))}
            sirovo = {i: dict(s) for i, s in _procitaj_proizvodnju(sesija, od).items()}
            _kes_proizvodnje = _KesProizvodnje(baza, od, time.monotonic(), najnovije, preuzeto, sirovo)
            return _kes_proizvodnje
        if najnovije != k.najnovije:
            preuzeto = {i: utc(p) for i, p in sesija.execute(select(StrujaPreuzimanje.iso3, StrujaPreuzimanje.preuzeto))}
            for iso3 in [i for i, p in preuzeto.items() if k.preuzeto.get(i) != p]:
                stari = k.sirovo.get(iso3, {})
                od_i = max(k.od, max(stari) - KES_PREKLAPANJE) if stari else k.od
                novo = _procitaj_proizvodnju(sesija, od_i, iso3).get(iso3, {})
                k.sirovo[iso3] = {**{t: m for t, m in stari.items() if t < od_i}, **novo}
            # najstariji sati izlaze iz keša (drži se 7 dana + 1 h)
            k.od = max(k.od, pocetak_sata(sada - timedelta(days=KES_DANA, hours=1)))
            for iso3, s in k.sirovo.items():
                k.sirovo[iso3] = {t: m for t, m in s.items() if t >= k.od}
            k.preuzeto, k.najnovije = preuzeto, najnovije
            k.verzija += 1
            k.mjere.clear()
        return k


def ucitaj_faktore(sesija: Session) -> dict[str, Faktor]:
    global _kes_faktora
    baza = id(sesija.get_bind())
    with _brava_kesa:
        if _kes_faktora and _kes_faktora[0] == baza and time.monotonic() - _kes_faktora[1] < KES_FAKTORA_S:
            return _kes_faktora[2]
    faktori = {f.izvor_energije: Faktor(f.g_co2_po_kwh, f.ukljucen, f.obnovljiv)
               for f in sesija.scalars(select(EmisioniFaktor))}
    with _brava_kesa:
        _kes_faktora = (baza, time.monotonic(), faktori)
    return faktori


def nazivi_izvora(sesija: Session) -> dict[str, EmisioniFaktor]:
    return {f.izvor_energije: f for f in sesija.scalars(select(EmisioniFaktor))}


def ucitaj_kategorije(sesija: Session) -> list[AqiSavjet]:
    return list(sesija.scalars(select(AqiSavjet).order_by(AqiSavjet.kategorija)))


def u_kategorije(savjeti: list[AqiSavjet]) -> list[Kategorija]:
    return [Kategorija(s.kategorija, s.naziv, s.aqi_od, s.aqi_do) for s in savjeti]


def sati_proizvodnje(sesija: Session, od: datetime, iso3: str | None = None) -> dict[str, dict[datetime, dict[str, float]]]:
    """iso3 -> sat -> izvor -> MW (od datuma `od`; za jednu ili sve države). Iz keša u memoriji (posljednjih
    7 dana); stariji period se čita iz baze. Rezultat se ne mijenja (rječnici izvora su zajednički sa kešom)."""
    k = _azuriran_kes(sesija)
    if utc(od) < k.od:
        return _procitaj_proizvodnju(sesija, od, iso3)
    drzave = [iso3] if iso3 else list(k.sirovo)
    return {i: {t: m for t, m in k.sirovo[i].items() if t >= od} for i in drzave if i in k.sirovo}


def mjere_svih(sesija: Session, faktori: dict[str, Faktor], sati: int = 48) -> dict[str, dict[datetime, Mjera]]:
    """Mjere (intenzitet, udio OIE) po potpunom satu za sve države, za posljednjih `sati` sati (najviše 7 dana).
    Mjere se računaju iz cijelog keša (7 dana) jednom po verziji keša, pa se samo izdvoji traženi period."""
    k = _azuriran_kes(sesija)
    kljuc = (k.verzija, frozenset(faktori.items()))
    with _brava_kesa:
        sve = k.mjere.get(kljuc)
    if sve is None:
        sve = {iso3: serija_mjera(s, faktori) for iso3, s in k.sirovo.items()}
        with _brava_kesa:
            k.mjere[kljuc] = sve
    od = sada_utc() - timedelta(hours=sati)
    return {iso3: {t: m for t, m in s.items() if t >= od} for iso3, s in sve.items()}


def prognoza_drzave(sesija: Session, iso3: str, od: datetime, do: datetime) -> dict[datetime, dict[str, float]]:
    """sat -> vrsta (potrosnja, sunce, vjetar_kopno, vjetar_more) -> MW."""
    rezultat: dict[datetime, dict[str, float]] = defaultdict(dict)
    for t, vrsta, mw in sesija.execute(
        select(StrujaPrognoza.vrijeme, StrujaPrognoza.vrsta, StrujaPrognoza.mw)
        .where(StrujaPrognoza.iso3 == iso3, StrujaPrognoza.vrijeme >= od, StrujaPrognoza.vrijeme < do)
    ):
        rezultat[utc(t)][vrsta] = mw
    return rezultat


@dataclass(frozen=True)
class SatVazduha:
    vrijeme: datetime  # UTC
    european_aqi: float | None
    pm2_5: float | None
    pm10: float | None
    glavni_zagadjivac: str | None = None


def vazduh_grada(sesija: Session, iso3: str, grad: str, od: datetime, do: datetime) -> list[SatVazduha]:
    return [SatVazduha(utc(t), aqi, pm25, pm10, glavni) for t, aqi, pm25, pm10, glavni in sesija.execute(
        select(VazduhPoSatu.vrijeme, VazduhPoSatu.european_aqi, VazduhPoSatu.pm2_5, VazduhPoSatu.pm10,
               VazduhPoSatu.glavni_zagadjivac)
        .where(VazduhPoSatu.iso3 == iso3, VazduhPoSatu.grad == grad,
               VazduhPoSatu.vrijeme >= od, VazduhPoSatu.vrijeme < do)
        .order_by(VazduhPoSatu.vrijeme)
    )]


def mjerenja_stanice(sesija: Session, iso3: str, grad: str, od: datetime) -> list[tuple[datetime, float, float]]:
    """Mjerenja stanice grada od `od`: (vrijeme UTC, pm2_5 µg/m³, us_aqi)."""
    return [(utc(t), pm25, aqi) for t, pm25, aqi in sesija.execute(
        select(VazduhStanica.vrijeme, VazduhStanica.pm2_5, VazduhStanica.us_aqi_pm2_5)
        .where(VazduhStanica.iso3 == iso3, VazduhStanica.grad == grad, VazduhStanica.vrijeme >= od)
        .order_by(VazduhStanica.vrijeme)
    )]


def ritam_grada(sesija: Session, iso3: str, grad: str, sezona: str) -> list[VazduhRitam]:
    """Uobičajeni dnevni ritam grada za sezonu (24 reda, po satu); prazno ako ga nema."""
    return list(sesija.scalars(select(VazduhRitam).where(VazduhRitam.iso3 == iso3, VazduhRitam.grad == grad,
                                                         VazduhRitam.sezona == sezona).order_by(VazduhRitam.sat)))


def vazduh_u_satu(sesija: Session, sat: datetime) -> dict[tuple[str, str], SatVazduha]:
    """Vazduh svih gradova za jedan sat: (iso3, grad) -> vrijednosti."""
    return {(i, g): SatVazduha(utc(t), aqi, pm25, pm10, glavni)
            for i, g, t, aqi, pm25, pm10, glavni in sesija.execute(
        select(VazduhPoSatu.iso3, VazduhPoSatu.grad, VazduhPoSatu.vrijeme, VazduhPoSatu.european_aqi,
               VazduhPoSatu.pm2_5, VazduhPoSatu.pm10, VazduhPoSatu.glavni_zagadjivac)
        .where(VazduhPoSatu.vrijeme == sat)
    )}


def starost_sati(vrijeme: datetime) -> float:
    """Koliko je sati prošlo od KRAJA sata `vrijeme` (vrijeme je početak sata, UTC)."""
    return (sada_utc() - (utc(vrijeme) + timedelta(hours=1))) / timedelta(hours=1)


def stariji_podatak(vrijeme: datetime | None) -> bool:
    """Posljednji potpuni sat se završio prije više od 3 sata (ili podatka nema)."""
    return vrijeme is None or starost_sati(vrijeme) > STARIJI_PODATAK_POSLE_SATI


def stariji_od_dana(vrijeme: datetime | None) -> bool:
    return vrijeme is not None and starost_sati(vrijeme) > STARIJI_OD_DANA_SATI
