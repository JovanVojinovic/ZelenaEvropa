"""Rute: opisi pokazatelja i podaci za mapu."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.sheme import MapaOdgovor, PokazateljOdgovor, ProsjekEu, RazlogBezPodatka, VrijednostNaMapi
from app.db import daj_sesiju
from app.modeli import Drzava, GodisnjaVrijednost, Pokazatelj
from app.pokazatelji import EU_KOD, IZVOR_EUROSTAT
from app.servisi.poredjenje import posljednje_vrijednosti, rangiraj

ruter = APIRouter(prefix="/api", tags=["pokazatelji i mapa"])

EUROSTAT_BEZ_UK = "Eurostat ne objavljuje podatke za UK od 2020"
# Pojedinačni pokazatelji koje Eurostat za neku državu uopšte ne objavljuje: (iso3, izvor pokazatelja) -> razlog
EUROSTAT_BEZ_POKAZATELJA = {
    ("TUR", IZVOR_EUROSTAT + " (nrg_ind_ren)"): "Eurostat ne objavljuje ovaj pokazatelj za Tursku",
}


def napomena_bez_podatka(drzava: Drzava, pokazatelj: Pokazatelj) -> str | None:
    """Objašnjenje umjesto praznog polja. Eurostat posle Brexita nema UK (u našim tabelama ni ranije godine);
    za Tursku Eurostat ne objavljuje udio OIE u bruto finalnoj potrošnji (nrg_ind_ren)."""
    if drzava.eurostat == "UK" and pokazatelj.izvor.startswith(IZVOR_EUROSTAT):
        return EUROSTAT_BEZ_UK
    return EUROSTAT_BEZ_POKAZATELJA.get((drzava.iso3, pokazatelj.izvor))


def razlog_bez_podatka(drzava: Drzava, pokazatelj: Pokazatelj) -> str:
    """Razlog za tooltip na mapi: poznata napomena ili opšte „izvor nema podatak"."""
    napomena = napomena_bez_podatka(drzava, pokazatelj)
    return f"{napomena}." if napomena else f"{pokazatelj.izvor} nema podatak za ovu državu."


def nadji_pokazatelj(sesija: Session, kod: str) -> Pokazatelj:
    p = sesija.get(Pokazatelj, kod)
    if p is None:
        raise HTTPException(404, f"Nepoznat pokazatelj: {kod}")
    return p


@ruter.get(
    "/pokazatelji",
    response_model=list[PokazateljOdgovor],
    summary="Spisak godišnjih pokazatelja",
    description="Svi pokazatelji sa jedinicom, izvorom i oznakom da li je veća vrijednost bolja. "
                "Pokazatelji sa `na_mapi=true` nude se za bojenje mape.",
)
def spisak_pokazatelja(sesija: Session = Depends(daj_sesiju)):
    return sesija.scalars(select(Pokazatelj).order_by(Pokazatelj.redosljed)).all()


@ruter.get(
    "/mapa/{pokazatelj}",
    response_model=MapaOdgovor,
    summary="Podaci za bojenje mape",
    description="Za svaku državu posljednja dostupna vrijednost pokazatelja (i godina na koju se odnosi), "
                "rang među državama i prosjek EU (agregat EU27 iz izvora). Za države bez podatka i razlog "
                "(za tooltip na mapi).",
)
def podaci_za_mapu(pokazatelj: str, sesija: Session = Depends(daj_sesiju)):
    p = nadji_pokazatelj(sesija, pokazatelj)
    sve = {d.iso3: d for d in sesija.scalars(select(Drzava))}
    drzave = {iso3: d.naziv for iso3, d in sve.items()}
    redovi = sesija.execute(
        select(GodisnjaVrijednost.iso3, GodisnjaVrijednost.godina, GodisnjaVrijednost.vrijednost)
        .where(GodisnjaVrijednost.pokazatelj == pokazatelj)
    ).all()
    posljednje = posljednje_vrijednosti([tuple(r) for r in redovi])
    eu = posljednje.pop(EU_KOD, None)
    posljednje = {iso3: t for iso3, t in posljednje.items() if iso3 in drzave}
    rangovi = rangiraj({iso3: t.vrijednost for iso3, t in posljednje.items()}, p.vece_je_bolje)

    vrijednosti = [
        VrijednostNaMapi(iso3=iso3, naziv=drzave[iso3], vrijednost=t.vrijednost, godina=t.godina,
                         rang=rangovi[iso3])
        for iso3, t in sorted(posljednje.items(), key=lambda x: rangovi[x[0]])
    ]
    return MapaOdgovor(
        pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
        vrijednosti=vrijednosti,
        prosjek_eu=ProsjekEu(vrijednost=eu.vrijednost, godina=eu.godina) if eu else None,
        bez_podatka=sorted(drzave[i] for i in set(drzave) - set(posljednje)),
        razlozi_bez_podatka=[
            RazlogBezPodatka(iso3=i, naziv=drzave[i], razlog=razlog_bez_podatka(sve[i], p))
            for i in sorted(set(drzave) - set(posljednje), key=lambda i: drzave[i])
        ],
    )
