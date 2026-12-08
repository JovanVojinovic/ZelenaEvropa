"""Rute: vijesti iz RSS-a (čitaju samo iz baze; preuzimanje je u app/osvjezavanje.py)."""
from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.sheme import IzvorVijestiOdgovor, VijestOdgovor, VijestiOdgovor
from app.db import daj_sesiju
from app.modeli import Drzava, RssIzvor, Vijest, VijestDrzava
from app.osvjezavanje import VIJESTI, pokreni_ako_zastarjelo, stanje_osvjezavanja
from app.servisi import vijesti as sv
from app.servisi.vijesti import skrati
from app.vrijeme import sada_utc, utc

ruter = APIRouter(prefix="/api", tags=["vijesti"])

NAPOMENA = "Prikazujemo samo naslov i kratak opis; cijela vijest je na sajtu izvora."


def vijest_odgovor(v: Vijest, drzave: list[str], zapadni_balkan: set[str]) -> VijestOdgovor:
    return VijestOdgovor(id=v.id, naslov=v.naslov, opis=skrati(v.opis), link=v.link, izvor=v.izvor, jezik=v.jezik,
                         objavljeno=utc(v.objavljeno), drzave=drzave,
                         grupa=sv.grupa_vijesti(drzave, zapadni_balkan))


def azurirano_vijesti(sesija: Session):
    r = stanje_osvjezavanja(sesija).get(VIJESTI)
    return utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None


def drzave_po_vijesti(sesija: Session, ids: list[int]) -> dict[int, list[str]]:
    rezultat: dict[int, list[str]] = {i: [] for i in ids}
    if ids:
        for vid, iso3 in sesija.execute(select(VijestDrzava.vijest_id, VijestDrzava.iso3)
                                        .where(VijestDrzava.vijest_id.in_(ids)).order_by(VijestDrzava.iso3)):
            rezultat[vid].append(iso3)
    return rezultat


@ruter.get(
    "/vijesti",
    response_model=VijestiOdgovor,
    summary="Vijesti o Zelenoj agendi",
    description="Vijesti iz RSS izvora (data/rss_izvori.csv) iz posljednjih 60 dana. Samo naslov, kratak opis "
                "(~200 znakova), link ka originalu, izvor, jezik i datum.\n\n"
                "- Bez `drzava` (sve države): redosljed Crna Gora → ostatak Zapadnog Balkana → ostala Evropa, unutar "
                "grupe od najnovije (polje `grupa`).\n"
                "- Sa `drzava`: samo vijesti koje pominju tu državu (ključne riječi iz data/vijesti_kljucne_rijeci.csv), "
                "od najnovije.\n\n"
                "`novih_7_dana` je broj vijesti za isti filter objavljenih u posljednjih 7 dana.",
    responses={404: {"description": "Nepoznata država"}},
)
def lista_vijesti(drzava: str | None = Query(None, description="ISO3 kod države (npr. MNE); prazno = sve države"),
                  limit: int = Query(30, ge=1, le=200), offset: int = Query(0, ge=0),
                  sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    zapadni_balkan = set(sesija.scalars(select(Drzava.iso3).where(Drzava.status == "zapadni_balkan")))
    prije_7_dana = sada_utc() - timedelta(days=7)
    d = nadji_drzavu(sesija, drzava) if drzava else None

    if d:
        osnova = select(Vijest).join(VijestDrzava, VijestDrzava.vijest_id == Vijest.id).where(VijestDrzava.iso3 == d.iso3)
        ukupno = sesija.scalar(select(func.count()).select_from(osnova.subquery()))
        novih = sesija.scalar(select(func.count()).select_from(osnova.where(Vijest.objavljeno >= prije_7_dana).subquery()))
        stranica = sesija.scalars(osnova.order_by(Vijest.objavljeno.desc(), Vijest.id.desc()).limit(limit).offset(offset)).all()
        po_vijesti = drzave_po_vijesti(sesija, [v.id for v in stranica])
    else:
        # Sve države: redosljed po grupi traži države svake vijesti (najviše nekoliko hiljada vijesti za 60 dana)
        sve = sesija.scalars(select(Vijest)).all()
        po_vijesti = drzave_po_vijesti(sesija, [v.id for v in sve])
        sve = sv.sortiraj(sve, lambda v: sv.grupa_vijesti(po_vijesti[v.id], zapadni_balkan), lambda v: utc(v.objavljeno))
        ukupno = len(sve)
        novih = sum(1 for v in sve if utc(v.objavljeno) >= prije_7_dana)
        stranica = sve[offset:offset + limit]

    return VijestiOdgovor(
        drzava=d.iso3 if d else None, naziv_drzave=d.naziv if d else None,
        vijesti=[vijest_odgovor(v, po_vijesti[v.id], zapadni_balkan) for v in stranica],
        ukupno=ukupno, novih_7_dana=novih, azurirano=azurirano_vijesti(sesija), napomena=NAPOMENA)


@ruter.get(
    "/vijesti/izvori",
    response_model=list[IzvorVijestiOdgovor],
    summary="Izvori vijesti",
    description="RSS izvori iz data/rss_izvori.csv: naziv, sajt, jezik, država izvora i da li je opšti portal.",
)
def izvori_vijesti(sesija: Session = Depends(daj_sesiju)):
    return sesija.scalars(select(RssIzvor).order_by(RssIzvor.redosljed)).all()
