"""Rute: vijesti iz RSS-a (čitaju samo iz baze; preuzimanje je u app/osvjezavanje.py)."""
from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.sheme import IzvorVijestiOdgovor, VijestOdgovor, VijestiOdgovor
from app.db import daj_sesiju
from app.modeli import RssIzvor, Vijest
from app.osvjezavanje import VIJESTI, pokreni_ako_zastarjelo, stanje_osvjezavanja
from app.servisi.vijesti import skrati
from app.vrijeme import sada_utc, utc

ruter = APIRouter(prefix="/api", tags=["vijesti"])

NAPOMENA = "Prikazujemo samo naslov i kratak opis; cijela vijest je na sajtu izvora."


def vijest_odgovor(v: Vijest, drzave: list[str] | None = None, grupa: str = "evropa") -> VijestOdgovor:
    return VijestOdgovor(id=v.id, naslov=v.naslov, opis=skrati(v.opis), link=v.link, izvor=v.izvor, jezik=v.jezik,
                         objavljeno=utc(v.objavljeno), drzave=drzave or [], grupa=grupa)


def azurirano_vijesti(sesija: Session):
    r = stanje_osvjezavanja(sesija).get(VIJESTI)
    return utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None


@ruter.get(
    "/vijesti",
    response_model=VijestiOdgovor,
    summary="Vijesti o Zelenoj agendi",
    description="Najnovije vijesti iz RSS izvora (data/rss_izvori.csv), od najnovije. Samo naslov, kratak opis "
                "(~200 znakova), link ka originalu, izvor i datum. Čuvaju se posljednjih 60 dana.",
)
def lista_vijesti(limit: int = Query(30, ge=1, le=200), offset: int = Query(0, ge=0),
                  sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    ukupno = sesija.scalar(select(func.count()).select_from(Vijest))
    novih = sesija.scalar(select(func.count()).select_from(Vijest)
                          .where(Vijest.objavljeno >= sada_utc() - timedelta(days=7)))
    redovi = sesija.scalars(select(Vijest).order_by(Vijest.objavljeno.desc(), Vijest.id.desc())
                            .limit(limit).offset(offset)).all()
    return VijestiOdgovor(drzava=None, naziv_drzave=None, vijesti=[vijest_odgovor(v) for v in redovi],
                          ukupno=ukupno, novih_7_dana=novih, azurirano=azurirano_vijesti(sesija), napomena=NAPOMENA)


@ruter.get(
    "/vijesti/izvori",
    response_model=list[IzvorVijestiOdgovor],
    summary="Izvori vijesti",
    description="RSS izvori iz data/rss_izvori.csv: naziv, sajt, jezik, država izvora i da li je opšti portal.",
)
def izvori_vijesti(sesija: Session = Depends(daj_sesiju)):
    return sesija.scalars(select(RssIzvor).order_by(RssIzvor.redosljed)).all()
