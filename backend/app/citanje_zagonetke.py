"""Čitanje činjenica za zagonetku iz baze, istim funkcijama koje koriste mapa, tabela, panel, Vremeplov
i mapa „Sada" (zato se brojke u tragovima uvijek poklapaju sa onim što korisnik vidi).

Rezultat se kratko čuva u memoriji procesa (ne na disku): godišnji podaci 15 minuta, živi 5 minuta,
osnovni plan tragova dok važe godišnji podaci. Tako svaki pokušaj u igri ne računa sve iznova.
"""
import threading
import time
from dataclasses import replace
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.citanje_godisnjih import podaci_mape, serije_pokazatelja, statusi_puta
from app.citanje_zivih import mjere_svih, sati_proizvodnje, ucitaj_faktore
from app.modeli import Drzava, Grad, Pokazatelj, Susjed
from app.pokazatelji import REDOSLJED_MAPE
from app.servisi.struja import izracunaj_mjeru, prosjeci_eu_po_satu, prosjek_eu, serija_mjera
from app.servisi.vremenska_masina import vremenska_masina
from app.servisi.zagonetka import (
    GRUPE_IZVORA, Cinjenice, PodaciPokazatelja, PodaciUzivo, SatStruje, StrujaDrzave, Trag, sastavi_sigurno,
    tragovi_godisnji, POZNATE, OSTALE_REFERENCE,
)
from app.vrijeme import sada_utc

TRAJANJE_GODISNJIH_S = 15 * 60
TRAJANJE_ZIVIH_S = 5 * 60
# Tragovi uživo gledaju posljednja 24 sata svake države; države koje kasne (npr. Albanija) imaju
# posljednji sat i do ~2 dana unazad, pa se čita 3 dana
SATI_ZIVIH = 72

_brava = threading.Lock()
_kes: dict[str, tuple[float, int, object]] = {}
_planovi: dict[tuple, list[Trag]] = {}


def obrisi_kes() -> None:
    with _brava:
        _kes.clear()
        _planovi.clear()


def _iz_kesa(naziv: str, sesija: Session, trajanje: float, napravi):
    baza = id(sesija.get_bind())
    with _brava:
        unos = _kes.get(naziv)
        if unos and unos[1] == baza and time.monotonic() - unos[0] < trajanje:
            return unos[2]
    vrijednost = napravi(sesija)
    with _brava:
        _kes[naziv] = (time.monotonic(), baza, vrijednost)
        if naziv == "godisnje":
            _planovi.clear()
    return vrijednost


def _godisnje(sesija: Session) -> Cinjenice:
    drzave = list(sesija.scalars(select(Drzava)))
    nase = {d.iso3 for d in drzave}
    pokazatelji = {}
    for kod in REDOSLJED_MAPE:
        p = sesija.get(Pokazatelj, kod)
        if p is None:
            continue
        pm = podaci_mape(sesija, p, nase)
        # Vremeplov: isti ulaz kao endpoint /api/drzave/{iso3}/vremenska-masina/{pokazatelj} (samo naše države)
        serije = {k: v for k, v in serije_pokazatelja(sesija, kod).items() if k in nase}
        pokazatelji[kod] = PodaciPokazatelja(
            kod=kod, jedinica=p.jedinica, vece_je_bolje=p.vece_je_bolje,
            vrijednosti={k: (t.godina, t.vrijednost) for k, t in pm.posljednje.items()},
            rangovi=pm.rangovi, eu=(pm.eu.godina, pm.eu.vrijednost) if pm.eu else None, serije=serije,
            vremeplov={k: vremenska_masina(serije, k, p.vece_je_bolje) for k in sorted(nase)},
        )
    put, put_detalj = {}, {}
    for s in statusi_puta(sesija):
        put[s.drzava.iso3] = s.status
        put_detalj[s.drzava.iso3] = (s.tacke[-1][1] if s.tacke else None, s.tacke[-1][0] if s.tacke else None,
                                     s.cilj.ciljna_vrijednost if s.cilj else None)
    susjedi: dict[str, set[str]] = {d: set() for d in nase}
    for r in sesija.scalars(select(Susjed)):
        susjedi.setdefault(r.iso3, set()).add(r.susjed)
    koordinate = {g.iso3: (g.lat, g.lon) for g in sesija.scalars(select(Grad).where(Grad.glavni_grad.is_(True)))}
    return Cinjenice(
        drzave=sorted(nase), nazivi={d.iso3: d.naziv for d in drzave}, statusi={d.iso3: d.status for d in drzave},
        susjedi=susjedi, pokazatelji=pokazatelji, put=put, put_detalj=put_detalj, koordinate=koordinate,
    )


def _udjeli_grupa(miks: dict[str, float], faktori) -> dict[str, float]:
    """Udio grupa izvora u %, kao „proizvodnja po izvorima" u panelu „Sada" (bez skladištenja)."""
    m = izracunaj_mjeru(miks, faktori)
    if m is None:
        return {}
    udjeli = {}
    for grupa, sifre in GRUPE_IZVORA.items():
        zbir = sum(max(miks.get(s, 0.0), 0.0) for s in sifre if s in faktori and faktori[s].ukljucen)
        udjeli[grupa] = 100 * zbir / m.ukupno_mw
    return udjeli


def _zivi(sesija: Session) -> PodaciUzivo:
    faktori = ucitaj_faktore(sesija)
    drzave = list(sesija.scalars(select(Drzava)))
    clanice = {d.iso3 for d in drzave if d.status == "clanica_eu"}
    # Isto kao mapa „Sada": posljednji potpuni sat svake države (48 h) i prosjek EU za taj trenutak
    mapa = mjere_svih(sesija, faktori)
    sirovo = sati_proizvodnje(sesija, sada_utc() - timedelta(hours=SATI_ZIVIH))
    duze = {iso3: serija_mjera(s, faktori) for iso3, s in sirovo.items()}
    rezultat = {}
    for d in drzave:
        serija = mapa.get(d.iso3)
        if not d.ima_struju_uzivo or not serija:
            continue
        posljednji = max(serija)
        sati = {h: SatStruje(intenzitet=m.intenzitet, udio_oie=m.udio_oie,
                             udjeli=_udjeli_grupa(sirovo[d.iso3][h], faktori))
                for h, m in duze.get(d.iso3, {}).items() if h <= posljednji}
        m = serija[posljednji]
        sati[posljednji] = SatStruje(intenzitet=m.intenzitet, udio_oie=m.udio_oie,
                                     udjeli=_udjeli_grupa(sirovo[d.iso3][posljednji], faktori))
        rezultat[d.iso3] = StrujaDrzave(sati=sati, posljednji=posljednji, mapa_intenzitet=round(m.intenzitet, 1),
                                        mapa_oie=round(m.udio_oie, 1))
    eu_mapa = prosjek_eu(mapa, clanice)
    return PodaciUzivo(
        drzave=rezultat,
        eu_po_satu={h: (m.intenzitet, m.udio_oie) for h, (m, _) in prosjeci_eu_po_satu(duze, clanice).items()},
        eu_mapa=(eu_mapa[1].intenzitet, eu_mapa[1].udio_oie) if eu_mapa else None,
    )


def cinjenice(sesija: Session) -> tuple[Cinjenice, Cinjenice]:
    """(godišnje činjenice, iste sa živim podacima). Prve služe kao ključ za keš osnovnog plana."""
    godisnje = _iz_kesa("godisnje", sesija, TRAJANJE_GODISNJIH_S, _godisnje)
    zivi = _iz_kesa("zivi", sesija, TRAJANJE_ZIVIH_S, _zivi)
    return godisnje, replace(godisnje, uzivo=zivi)


def osnovni_plan(godisnje: Cinjenice, t: str, seme: str, prvi: frozenset[str] | None = None) -> list[Trag]:
    """Osnovni plan (samo godišnji tragovi, podrazumijevane reference): isti za sve korisnike tog dana.
    `prvi`: pokazatelji dozvoljeni za 1. trag tog dana (pokazatelji_prvog_traga)."""
    kljuc = (id(godisnje), t, seme, prvi)
    with _brava:
        if kljuc in _planovi:
            return _planovi[kljuc]
    plan = sastavi_sigurno(godisnje, t, tragovi_godisnji(godisnje, t, list(POZNATE + OSTALE_REFERENCE)), seme,
                           prvi=prvi)
    with _brava:
        if len(_planovi) > 500:
            _planovi.clear()
        _planovi[kljuc] = plan
    return plan
