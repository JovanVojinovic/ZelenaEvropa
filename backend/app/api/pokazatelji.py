"""Rute: opisi pokazatelja i podaci za mapu."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.sheme import MapaOdgovor, PokazateljOdgovor, ProsjekEu, VrijednostNaMapi
from app.db import daj_sesiju
from app.modeli import Drzava, GodisnjaVrijednost, Pokazatelj
from app.pokazatelji import EU_KOD
from app.servisi.poredjenje import posljednje_vrijednosti, rangiraj

ruter = APIRouter(prefix="/api", tags=["pokazatelji i mapa"])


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
                "rang među državama i prosjek EU (agregat EU27 iz izvora).",
)
def podaci_za_mapu(pokazatelj: str, sesija: Session = Depends(daj_sesiju)):
    p = nadji_pokazatelj(sesija, pokazatelj)
    drzave = {d.iso3: d.naziv for d in sesija.scalars(select(Drzava))}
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
    )
