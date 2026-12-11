"""Rute: dnevna zagonetka „Pogodi državu" i režim „Vježbaj".

Bez naloga: napredak igre čuva pregledač (localStorage) i šalje ga uz svaki zahtjev (otkriveni tragovi,
pogrešni pokušaji, broj pomoći). Server iz toga računa sljedeći trag, broj država koje odgovaraju i
udaljenost. Tražena država (rješenje) šalje se tek kad je igra gotova.
"""
import re
import secrets
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.sheme import (
    LinkTragaOdgovor, NauceniTragOdgovor, PokusajOdgovor, PokusajZahtjev, RjesenjeOdgovor, StanjeZagonetkeOdgovor,
    StanjeZagonetkeZahtjev, TragOdgovor, VjezbaOdgovor,
)
from app.citanje_zagonetke import cinjenice, osnovni_plan
from app.db import daj_sesiju
from app.osvjezavanje import pokreni_ako_zastarjelo
from app.servisi.zagonetka import (
    BROJ_TRAGOVA, TREND, UZIVO_IZVORI, UZIVO_MAPA, UZOR, ZONA_ZAGONETKE, Cinjenice, Trag, brojevi_kandidata,
    broj_zagonetke, dan_zagonetke, drzava_dana, drzava_vjezbe, naziv_smjera, plan_igre, pokazatelji_prvog_traga,
    smjer_stepeni, udaljenost_km,
)
from app.vrijeme import sada_utc

ruter = APIRouter(prefix="/api/zagonetka", tags=["zagonetka"])

TOKEN = re.compile(r"[0-9a-f]{16}")


def danas() -> date:
    """Dan po vremenu u Podgorici (za sve korisnike isti)."""
    return sada_utc().astimezone(ZoneInfo(ZONA_ZAGONETKE)).date()


def pocetak_sljedeceg_dana(dan: date) -> datetime:
    sutra = datetime.combine(dan + timedelta(days=1), time(0), tzinfo=ZoneInfo(ZONA_ZAGONETKE))
    return sutra.astimezone(ZoneInfo("UTC"))


def _trazena(c: Cinjenice, z: StanjeZagonetkeZahtjev) -> tuple[str, str, int | None, date | None]:
    """(tražena država, seme za izbor tragova, broj zagonetke, dan)."""
    if z.vjezba is not None:
        if not TOKEN.fullmatch(z.vjezba):
            raise HTTPException(422, "Neispravan token vježbe")
        return drzava_vjezbe(z.vjezba, c.drzave), f"vjezba-{z.vjezba}", None, None
    danasnji = broj_zagonetke(danas())
    broj = danasnji if z.broj is None else z.broj
    if broj > danasnji or broj < 1:
        raise HTTPException(422, "Ta zagonetka još ne postoji")
    if broj < danasnji - 1:
        # jučerašnja se može završiti (igra započeta prije ponoći), starije ne
        raise HTTPException(status.HTTP_410_GONE, "Ta zagonetka je istekla")
    dan = dan_zagonetke(broj)
    return drzava_dana(dan, c.drzave), f"dan-{dan.isoformat()}", broj, dan


def _provjeri_drzavu(c: Cinjenice, iso3: str | None) -> str | None:
    if iso3 is None:
        return None
    iso3 = iso3.upper()
    if iso3 not in c.nazivi:
        raise HTTPException(422, f"Nepoznata država: {iso3}")
    return iso3


def _link(tr: Trag) -> LinkTragaOdgovor:
    return LinkTragaOdgovor(**{k: v for k, v in tr.link.items() if k in LinkTragaOdgovor.model_fields})


def _link_rjesenja(tr: Trag, t: str) -> LinkTragaOdgovor:
    """Panel tražene države sa pokazateljem iz traga (za „Danas si naučio")."""
    if tr.vrsta in (UZIVO_MAPA, UZIVO_IZVORI):
        return LinkTragaOdgovor(rezim="sada", pokazatelj=tr.link.get("pokazatelj"), drzava=t)
    kartica = {TREND: "trend", UZOR: "vremeplov"}.get(tr.vrsta, "pregled")
    return LinkTragaOdgovor(rezim="godisnje", pokazatelj=tr.pokazatelj, drzava=t, kartica=kartica)


def _stanje(sesija: Session, z: StanjeZagonetkeZahtjev) -> tuple[StanjeZagonetkeOdgovor, Cinjenice, str]:
    pokreni_ako_zastarjelo(sesija)  # živi podaci stariji od 1 h: osvježavanje u pozadini
    godisnje, c = cinjenice(sesija)
    t, seme, broj, dan = _trazena(c, z)
    ref = _provjeri_drzavu(c, z.ref) if z.ref else None
    pogresni = [_provjeri_drzavu(c, p) for p in z.pogresni]
    if len(set(pogresni)) != len(pogresni) or t in pogresni:
        raise HTTPException(422, "Neispravna lista pokušaja")
    if len(pogresni) + z.pomoci > BROJ_TRAGOVA:
        raise HTTPException(422, "Previše pokušaja i pomoći")
    pogodjena = _provjeri_drzavu(c, z.pogodjena)
    if pogodjena is not None and pogodjena != t:
        raise HTTPException(422, "To nije tražena država")

    listici = BROJ_TRAGOVA - len(pogresni) - z.pomoci
    otkriveno = min(BROJ_TRAGOVA, 1 + len(pogresni) + z.pomoci)
    prvi = pokazatelji_prvog_traga(dan)  # dnevna: prvi trag ne ponavlja pokazatelj prethodnog dana
    plan, zamijenjeni = plan_igre(c, t, seme, ref, z.otkriveni[:otkriveno], osnovni_plan(godisnje, t, seme, prvi), prvi)
    brojevi = brojevi_kandidata(c, plan)
    sa_pokusajima = brojevi_kandidata(c, plan[:otkriveno], iskljuci=c.maska(pogresni))
    pogodjeno = pogodjena == t
    kraj = pogodjeno or listici <= 0

    tragovi = [
        TragOdgovor(redni=i + 1, kljuc=tr.kljuc, vrsta=tr.vrsta, tekst=tr.tekst, kratko=tr.kratko, uzivo=tr.uzivo,
                    iz_panela=tr.iz_panela, odgovara=brojevi[i], link=_link(tr), zamjenjuje=zamijenjeni.get(i))
        for i, tr in enumerate(plan[:otkriveno])
    ]
    rjesenje = None
    if kraj:
        rjesenje = RjesenjeOdgovor(iso3=t, naziv=c.nazivi[t], nauceno=[
            NauceniTragOdgovor(redni=i + 1, tekst=tr.tekst, detalj=tr.detalj, link=_link_rjesenja(tr, t))
            for i, tr in enumerate(plan[:otkriveno])
        ])
    odgovor = StanjeZagonetkeOdgovor(
        broj=broj, datum=dan.isoformat() if dan else None, vjezba=z.vjezba, ukupno_drzava=len(c.drzave),
        najvise_listica=BROJ_TRAGOVA, listici=max(listici, 0), tragovi=tragovi,
        odgovara=sa_pokusajima[-1] if sa_pokusajima else len(c.drzave),
        pomoc_dozvoljena=not kraj and listici > 1 and otkriveno < BROJ_TRAGOVA,
        kraj=kraj, pogodjeno=pogodjeno, rjesenje=rjesenje, sljedeca=pocetak_sljedeceg_dana(danas()),
    )
    return odgovor, c, t


@ruter.post(
    "/stanje",
    response_model=StanjeZagonetkeOdgovor,
    summary="Stanje igre: otkriveni tragovi i koliko država odgovara",
    description="Pregledač šalje napredak (otkriveni tragovi, pogrešni pokušaji, broj pomoći); server vraća "
                "otkrivene tragove (1 + pokušaji + pomoći, najviše 6), broj država koje im odgovaraju i, samo kad "
                "je igra gotova, rješenje sa vrijednostima tražene države. „Pomoć\" = isti zahtjev sa `pomoci` "
                "većim za 1. Dnevna zagonetka je ista za sve (država se bira determinisano iz datuma po vremenu u "
                "Podgorici); tragovi uživo i poređenje sa izabranom državom (`ref`) mogu se razlikovati.",
    responses={410: {"description": "Zagonetka je starija od jučerašnje"}, 422: {"description": "Neispravno stanje"}},
)
def stanje_zagonetke(z: StanjeZagonetkeZahtjev, sesija: Session = Depends(daj_sesiju)):
    if z.pomoci:
        # „Pomoć" je dozvoljena samo dok ostaje bar jedan listić (ne smije završiti igru)
        if BROJ_TRAGOVA - len(z.pogresni) - z.pomoci < 1:
            raise HTTPException(422, "Pomoć više nije dozvoljena")
    return _stanje(sesija, z)[0]


@ruter.post(
    "/pokusaj",
    response_model=PokusajOdgovor,
    summary="Pogađanje države",
    description="Provjerava pokušaj. Pogrešan pokušaj troši jedan listić i otkriva sljedeći trag; uz njega se vraća "
                "udaljenost (km) i smjer od glavnog grada pogođene ka glavnom gradu tražene države. Istu državu nije "
                "moguće pogađati dvaput (409). Rješenje se vraća tek kad je igra gotova (pogodak ili 0 listića).",
    responses={409: {"description": "Država je već pogađana ili je igra gotova"}},
)
def pokusaj(z: PokusajZahtjev, sesija: Session = Depends(daj_sesiju)):
    pocetno, c, t = _stanje(sesija, z)
    if pocetno.kraj:
        raise HTTPException(status.HTTP_409_CONFLICT, "Igra je već gotova")
    p = _provjeri_drzavu(c, z.pokusaj)
    if p in z.pogresni:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ova država je već pogađana")
    osnova = z.model_dump(exclude={"pokusaj"})
    if p == t:
        stanje, _, _ = _stanje(sesija, StanjeZagonetkeZahtjev(**{**osnova, "pogodjena": t}))
        return PokusajOdgovor(pokusaj=p, naziv=c.nazivi[p], tacno=True, km=None, smjer_stepeni=None, smjer=None,
                              stanje=stanje)
    stanje, _, _ = _stanje(sesija, StanjeZagonetkeZahtjev(**{**osnova, "pogresni": [*z.pogresni, p]}))
    a, b = c.koordinate.get(p), c.koordinate.get(t)
    km = round(udaljenost_km(a, b), -1) if a and b else None
    ugao = round(smjer_stepeni(a, b)) % 360 if a and b else None
    return PokusajOdgovor(pokusaj=p, naziv=c.nazivi[p], tacno=False, km=km, smjer_stepeni=ugao,
                          smjer=naziv_smjera(ugao) if ugao is not None else None, stanje=stanje)


@ruter.post(
    "/vjezba",
    response_model=VjezbaOdgovor,
    summary="Nova igra u režimu „Vježbaj\"",
    description="Vraća nasumičan token; država se iz njega izvodi na serveru, pa ni ovdje rješenje ne ide pregledaču "
                "prije kraja igre. Ne utiče na niz dana ni statistiku (to vodi pregledač).",
)
def nova_vjezba():
    return VjezbaOdgovor(vjezba=secrets.token_hex(8))
