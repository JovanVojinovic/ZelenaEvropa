"""Čitanje živih podataka iz baze (za endpointe). Ovdje nema poziva eksternih API-ja."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeli import AqiSavjet, EmisioniFaktor, StrujaPrognoza, StrujaProizvodnja, VazduhPoSatu, VazduhRitam, VazduhStanica
from app.servisi.struja import Faktor, Mjera, serija_mjera
from app.servisi.vazduh import Kategorija
from app.vrijeme import sada_utc, utc

# „Stariji podatak": posljednji potpuni izmjereni sat se završio prije više od 3 sata (npr. ENTSO-E za Albaniju i
# Sj. Makedoniju objavljuje jednom dnevno, za Crnu Goru hidro i lignit ~15 h kasnije). Prikazuje se kao informacija
# („Posljednji potpuni podaci: juče u 23:00"), ne kao greška. Riječ „kasni" se ne koristi, jer u „Put do 2030" znači
# da država kasni za ciljem. Uobičajeno: ENTSO-E objavi sat ~1 h posle njegovog kraja, a osvježavamo jednom na sat
# (hh:20), pa je posljednji sat najviše ~2,5 h star; 3 h znači da izvor stvarno kasni.
STARIJI_PODATAK_POSLE_SATI = 3
# Podatak stariji od jednog dana: u panelu umjesto „Uživo" stoji „Stariji podatak"
STARIJI_OD_DANA_SATI = 24
NAPOMENA_STARIJEG_PODATKA = "ENTSO-E za ovu državu objavljuje podatke sa zakašnjenjem."


def ucitaj_faktore(sesija: Session) -> dict[str, Faktor]:
    return {f.izvor_energije: Faktor(f.g_co2_po_kwh, f.ukljucen, f.obnovljiv) for f in sesija.scalars(select(EmisioniFaktor))}


def nazivi_izvora(sesija: Session) -> dict[str, EmisioniFaktor]:
    return {f.izvor_energije: f for f in sesija.scalars(select(EmisioniFaktor))}


def ucitaj_kategorije(sesija: Session) -> list[AqiSavjet]:
    return list(sesija.scalars(select(AqiSavjet).order_by(AqiSavjet.kategorija)))


def u_kategorije(savjeti: list[AqiSavjet]) -> list[Kategorija]:
    return [Kategorija(s.kategorija, s.naziv, s.aqi_od, s.aqi_do) for s in savjeti]


def sati_proizvodnje(sesija: Session, od: datetime, iso3: str | None = None) -> dict[str, dict[datetime, dict[str, float]]]:
    """iso3 -> sat -> izvor -> MW (od datuma `od`; za jednu ili sve države)."""
    upit = select(StrujaProizvodnja.iso3, StrujaProizvodnja.vrijeme, StrujaProizvodnja.izvor_energije,
                  StrujaProizvodnja.mw).where(StrujaProizvodnja.vrijeme >= od)
    if iso3:
        upit = upit.where(StrujaProizvodnja.iso3 == iso3)
    rezultat: dict[str, dict[datetime, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for i, t, izvor, mw in sesija.execute(upit):
        rezultat[i][utc(t)][izvor] = mw
    return rezultat


def mjere_svih(sesija: Session, faktori: dict[str, Faktor], sati: int = 48) -> dict[str, dict[datetime, Mjera]]:
    """Mjere (intenzitet, udio OIE) po potpunom satu za sve države, za posljednjih `sati` sati."""
    sirovo = sati_proizvodnje(sesija, sada_utc() - timedelta(hours=sati))
    return {iso3: serija_mjera(s, faktori) for iso3, s in sirovo.items()}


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
