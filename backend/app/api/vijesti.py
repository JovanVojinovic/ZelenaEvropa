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

NAPOMENA = ("Prikazujemo samo naslov, kratak opis i sliku za pregled linka koju objavljuje izvor (učitava se sa "
            "sajta izvora); cijela vijest je na sajtu izvora.")


class SkriveneSlike:
    """Koje slike se ne prikazuju: slike izvora bez slika (kolona `slike` u data/rss_izvori.csv) i adrese
    koje se ponavljaju u PRAG_LOGOA ili više vijesti (logo ili opšta slika sajta, ne fotografija vijesti)."""

    def __init__(self, sesija: Session):
        self.izvori_bez = set(sesija.scalars(select(RssIzvor.naziv).where(RssIzvor.slike.is_(False))))
        self.ponovljene = set(sesija.scalars(
            select(Vijest.slika_url).where(Vijest.slika_url.is_not(None))
            .group_by(Vijest.slika_url).having(func.count() >= sv.PRAG_LOGOA)))

    def slika(self, v: Vijest) -> str | None:
        if not v.slika_url or v.izvor in self.izvori_bez or v.slika_url in self.ponovljene:
            return None
        return v.slika_url


def vijest_odgovor(v: Vijest, drzave: list[str], zapadni_balkan: set[str], skrivene: SkriveneSlike) -> VijestOdgovor:
    return VijestOdgovor(id=v.id, naslov=v.naslov, opis=skrati(v.opis), link=v.link, slika_url=skrivene.slika(v),
                         izvor=sv.naziv_za_prikaz(v.izvor), jezik=v.jezik, objavljeno=utc(v.objavljeno), drzave=drzave,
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
                "(~200 znakova), adresa slike za pregled linka (`slika_url`), link ka originalu, izvor, jezik i datum.\n\n"
                "`slika_url` je slika iz RSS-a ili og:image sa stranice članka (samo https://). Prazna je za izvore "
                "bez slika (logo umjesto fotografije) i za adresu koja se ponavlja u 3 ili više vijesti (logo sajta). "
                "Slika se ne kopira: pregledač je učitava direktno sa sajta izvora.\n\n"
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
        # Sve države: redosljed po grupi traži države svake vijesti (najviše nekoliko hiljada vijesti za 60 dana).
        # Za redosljed se čitaju samo id i datum; cijele vijesti (naslov, opis…) samo za prikazanu stranicu,
        # da se iz baze ne prenose opisi svih vijesti (mrežni promet Neon baze).
        kljucevi = sesija.execute(select(Vijest.id, Vijest.objavljeno)).all()
        po_vijesti = drzave_po_vijesti(sesija, [r.id for r in kljucevi])
        kljucevi = sv.sortiraj(kljucevi, lambda r: sv.grupa_vijesti(po_vijesti[r.id], zapadni_balkan),
                               lambda r: utc(r.objavljeno))
        ukupno = len(kljucevi)
        novih = sum(1 for r in kljucevi if utc(r.objavljeno) >= prije_7_dana)
        ids = [r.id for r in kljucevi[offset:offset + limit]]
        po_id = {v.id: v for v in sesija.scalars(select(Vijest).where(Vijest.id.in_(ids)))} if ids else {}
        stranica = [po_id[i] for i in ids]

    skrivene = SkriveneSlike(sesija)
    return VijestiOdgovor(
        drzava=d.iso3 if d else None, naziv_drzave=d.naziv if d else None,
        vijesti=[vijest_odgovor(v, po_vijesti[v.id], zapadni_balkan, skrivene) for v in stranica],
        ukupno=ukupno, novih_7_dana=novih, azurirano=azurirano_vijesti(sesija), napomena=NAPOMENA)


@ruter.get(
    "/vijesti/izvori",
    response_model=list[IzvorVijestiOdgovor],
    summary="Izvori vijesti",
    description="RSS izvori iz data/rss_izvori.csv: naziv, sajt, jezik, država izvora i da li je opšti portal.",
)
def izvori_vijesti(sesija: Session = Depends(daj_sesiju)):
    # Naziv bez oznake jezika; dva feeda istog sajta (BGEN engleski i srpski) se prikazuju kao jedan izvor
    izvori, vidjeni = [], set()
    for iz in sesija.scalars(select(RssIzvor).order_by(RssIzvor.redosljed)):
        naziv = sv.naziv_za_prikaz(iz.naziv)
        if naziv in vidjeni:
            continue
        vidjeni.add(naziv)
        izvori.append(IzvorVijestiOdgovor(naziv=naziv, sajt=iz.sajt, jezik=iz.jezik, drzava_izvora=iz.drzava_izvora,
                                          opsti=bool(iz.opsti)))
    return izvori
