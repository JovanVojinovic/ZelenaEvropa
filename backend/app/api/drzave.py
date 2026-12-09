"""Rute: spisak država, panel države i trend pokazatelja kroz godine."""
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.pokazatelji import nadji_pokazatelj
from app.api.sheme import (
    DrzavaOdgovor, PanelDrzaveOdgovor, PokazateljDrzave, PokazateljOdgovor, ProsjekEu, TackaTrenda, TrendOdgovor,
)
from app.db import daj_sesiju
from app.modeli import Drzava, GodisnjaVrijednost, Pokazatelj
from app.pokazatelji import EU_KOD, IZVOR_EUROSTAT
from app.servisi.poredjenje import odstupanje_od_eu, posljednje_vrijednosti, rangiraj, vrijednost_za_godinu

ruter = APIRouter(prefix="/api/drzave", tags=["države"])


EUROSTAT_BEZ_UK = "Eurostat ne objavljuje podatke za UK od 2020"


def napomena_bez_podatka(drzava: Drzava, pokazatelj: Pokazatelj) -> str | None:
    """Objašnjenje umjesto praznog polja. Eurostat posle Brexita nema UK (u našim tabelama ni ranije godine)."""
    if drzava.eurostat == "UK" and pokazatelj.izvor.startswith(IZVOR_EUROSTAT):
        return EUROSTAT_BEZ_UK
    return None


def nadji_drzavu(sesija: Session, iso3: str) -> Drzava:
    d = sesija.get(Drzava, iso3.upper())
    if d is None:
        raise HTTPException(404, f"Nepoznata država: {iso3}")
    return d


@ruter.get(
    "",
    response_model=list[DrzavaOdgovor],
    summary="Spisak država",
    description="Svih 40 država sa kodovima i statusom u odnosu na EU.",
)
def spisak_drzava(sesija: Session = Depends(daj_sesiju)):
    return sesija.scalars(select(Drzava).order_by(Drzava.naziv)).all()


@ruter.get(
    "/{iso3}",
    response_model=PanelDrzaveOdgovor,
    summary="Panel države",
    description="Za svaki pokazatelj: posljednja vrijednost i godina, prosjek EU za istu godinu, "
                "odstupanje od prosjeka (u %, i da li je to dobro) i rang među državama. "
                "Za zbirne veličine (ukupni CO₂, stanovništvo) poređenje sa EU se ne radi.",
)
def panel_drzave(iso3: str, sesija: Session = Depends(daj_sesiju)):
    drzava = nadji_drzavu(sesija, iso3)
    sve_drzave = set(sesija.scalars(select(Drzava.iso3)))
    pokazatelji = sesija.scalars(select(Pokazatelj).order_by(Pokazatelj.redosljed)).all()

    # Sve vrijednosti odjednom, pa grupisanje u Python-u (jedan upit umjesto 15)
    po_pokazatelju: dict[str, list[tuple]] = defaultdict(list)
    for r in sesija.execute(select(GodisnjaVrijednost.pokazatelj, GodisnjaVrijednost.iso3,
                                   GodisnjaVrijednost.godina, GodisnjaVrijednost.vrijednost)):
        po_pokazatelju[r.pokazatelj].append((r.iso3, r.godina, r.vrijednost))

    rezultat = []
    for p in pokazatelji:
        redovi = po_pokazatelju.get(p.kod, [])
        posljednje = {k: v for k, v in posljednje_vrijednosti(redovi).items() if k in sve_drzave}
        rangovi = rangiraj({k: t.vrijednost for k, t in posljednje.items()}, p.vece_je_bolje)
        eu_serija = {g: v for i, g, v in redovi if i == EU_KOD}
        tacka = posljednje.get(drzava.iso3)

        stavka = dict(
            pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
            vrijednost=tacka.vrijednost if tacka else None,
            godina=tacka.godina if tacka else None,
            prosjek_eu=None, razlika_posto=None, iznad_prosjeka=None, bolje_od_prosjeka=None, ocjena=None,
            rang=None if p.zbirni else rangovi.get(drzava.iso3), broj_drzava=len(posljednje),
            napomena=None if tacka else napomena_bez_podatka(drzava, p),
        )
        if tacka and not p.zbirni:
            eu = vrijednost_za_godinu(eu_serija, tacka.godina)
            if eu:
                stavka["prosjek_eu"] = ProsjekEu(vrijednost=eu.vrijednost, godina=eu.godina)
                stavka.update(odstupanje_od_eu(tacka.vrijednost, eu.vrijednost, p.vece_je_bolje))
        rezultat.append(PokazateljDrzave(**stavka))

    return PanelDrzaveOdgovor(drzava=DrzavaOdgovor.model_validate(drzava, from_attributes=True),
                              pokazatelji=rezultat)


@ruter.get(
    "/{iso3}/trend/{pokazatelj}",
    response_model=TrendOdgovor,
    summary="Trend pokazatelja kroz godine",
    description="Vrijednosti pokazatelja po godinama za jednu državu. Za prosjek EU koristi `iso3 = EU27`. "
                "Isti endpoint se koristi i za poređenje država na grafiku.",
)
def trend(iso3: str, pokazatelj: str, sesija: Session = Depends(daj_sesiju)):
    p = nadji_pokazatelj(sesija, pokazatelj)
    iso3 = iso3.upper()
    naziv = "Prosjek EU (EU27)" if iso3 == EU_KOD else nadji_drzavu(sesija, iso3).naziv
    redovi = sesija.execute(
        select(GodisnjaVrijednost.godina, GodisnjaVrijednost.vrijednost)
        .where(GodisnjaVrijednost.iso3 == iso3, GodisnjaVrijednost.pokazatelj == pokazatelj)
        .order_by(GodisnjaVrijednost.godina)
    ).all()
    return TrendOdgovor(
        iso3=iso3, naziv=naziv, pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
        tacke=[TackaTrenda(godina=g, vrijednost=v) for g, v in redovi],
    )
