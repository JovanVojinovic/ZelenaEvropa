"""Rute: „Put do 2030" (po državi i za mapu) i „Vremenska mašina".

Sve se računa iz baze pri zahtjevu (čiste funkcije u app/servisi/), pa je rezultat uvijek usklađen
sa posljednjim uvezenim godišnjim podacima.
"""
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.pokazatelji import nadji_pokazatelj
from app.api.sheme import (
    CiljOdgovor, PokazateljOdgovor, PutDo2030MapaOdgovor, PutDo2030Odgovor, StatusNaMapi, TackaTrenda,
    UzorOdgovor, VremenskaMasinaOdgovor,
)
from app.db import daj_sesiju
from app.modeli import Cilj, Drzava, GodisnjaVrijednost
from app.pokazatelji import EU_KOD
from app.servisi.put_do_2030 import NAJMANJE_TACAKA, PROZOR_GODINA, izracunaj_put
from app.servisi.vremenska_masina import vremenska_masina

ruter = APIRouter(prefix="/api", tags=["Put do 2030 i Vremenska mašina"])

POKAZATELJ_CILJA = "udio_oie_u_bruto_potrosnji"
CILJNA_GODINA = 2030
NEMA_CILJA = "nema_cilja"
NEMA_PODATKA = "nema_podatka"
PRETPOSTAVKA = (
    f"Procjena: pretpostavlja se da se tempo iz posljednjih do {PROZOR_GODINA} godina nastavlja "
    f"(linearni trend; računa se ako postoji bar {NAJMANJE_TACAKA} godina podataka)."
)


def serije_pokazatelja(sesija: Session, pokazatelj: str) -> dict[str, list[tuple[int, float]]]:
    """iso3 → [(godina, vrijednost)] za jedan pokazatelj (uključujući EU27)."""
    serije: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for iso3, godina, vrijednost in sesija.execute(
        select(GodisnjaVrijednost.iso3, GodisnjaVrijednost.godina, GodisnjaVrijednost.vrijednost)
        .where(GodisnjaVrijednost.pokazatelj == pokazatelj)
        .order_by(GodisnjaVrijednost.godina)
    ):
        serije[iso3].append((godina, vrijednost))
    return serije


def cilj_za_drzavu(ciljevi: dict[str, Cilj], drzava: Drzava) -> Cilj | None:
    """Pojedinačni cilj države; za članice EU zajednički cilj EU; inače nema cilja."""
    if drzava.iso3 in ciljevi:
        return ciljevi[drzava.iso3]
    if drzava.status == "clanica_eu":
        return ciljevi.get(EU_KOD)
    return None


def ciljevi_za_2030(sesija: Session) -> dict[str, Cilj]:
    return {c.iso3: c for c in sesija.scalars(
        select(Cilj).where(Cilj.pokazatelj == POKAZATELJ_CILJA, Cilj.ciljna_godina == CILJNA_GODINA))}


@ruter.get(
    "/drzave/{iso3}/put-do-2030",
    response_model=PutDo2030Odgovor,
    summary="Put do 2030 za jednu državu",
    description="Udio OIE u bruto finalnoj potrošnji energije naspram cilja za 2030: preostala razlika (p.p.), "
                "potreban i stvarni tempo, procjena za 2030. i procijenjena godina dostizanja cilja. "
                "Ugovorne strane Energetske zajednice imaju pojedinačne ciljeve (Odluka 2022/02/MC-EnC), "
                "članice EU se porede sa zajedničkim ciljem EU (Direktiva (EU) 2023/2413). "
                "Sve procjene pretpostavljaju da se dosadašnji tempo nastavlja.",
)
def put_drzave(iso3: str, sesija: Session = Depends(daj_sesiju)):
    drzava = nadji_drzavu(sesija, iso3)
    p = nadji_pokazatelj(sesija, POKAZATELJ_CILJA)
    tacke = serije_pokazatelja(sesija, POKAZATELJ_CILJA).get(drzava.iso3, [])
    cilj = cilj_za_drzavu(ciljevi_za_2030(sesija), drzava)

    odgovor = dict(
        iso3=drzava.iso3, naziv=drzava.naziv, pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
        cilj=None, posljednja_godina=None, posljednja_vrijednost=None, razlika_pp=None, potreban_tempo=None,
        stvarni_tempo=None, procjena_cilj_godina=None, godina_dostizanja=None, godine_tempa=None,
        tacke=[TackaTrenda(godina=g, vrijednost=v) for g, v in tacke], trend=[], pretpostavka=PRETPOSTAVKA,
    )
    if tacke:
        odgovor.update(posljednja_godina=tacke[-1][0], posljednja_vrijednost=tacke[-1][1])
    if cilj is None:
        return PutDo2030Odgovor(status=NEMA_CILJA, **odgovor)
    odgovor["cilj"] = CiljOdgovor(vrijednost=cilj.ciljna_vrijednost, godina=cilj.ciljna_godina,
                                  vrsta=cilj.vrsta_cilja, izvor=cilj.izvor, link=cilj.link)

    put = izracunaj_put(tacke, cilj.ciljna_vrijednost, cilj.ciljna_godina)
    if put is None:
        return PutDo2030Odgovor(status=NEMA_PODATKA, **odgovor)
    odgovor.update(
        razlika_pp=put.razlika_pp, potreban_tempo=put.potreban_tempo, stvarni_tempo=put.stvarni_tempo,
        procjena_cilj_godina=put.procjena_cilj_godina, godina_dostizanja=put.godina_dostizanja,
        godine_tempa=list(put.godine_tempa) if put.godine_tempa else None,
        trend=[TackaTrenda(godina=g, vrijednost=v) for g, v in put.trend],
    )
    return PutDo2030Odgovor(status=put.status, **odgovor)


@ruter.get(
    "/put-do-2030",
    response_model=PutDo2030MapaOdgovor,
    summary="Put do 2030 za sve države (za bojenje mape)",
    description="Status svake države prema cilju za 2030: ispunila / na_putu / kasni / nazaduje / "
                "premalo_podataka / nema_cilja / nema_podatka.",
)
def put_svih(sesija: Session = Depends(daj_sesiju)):
    p = nadji_pokazatelj(sesija, POKAZATELJ_CILJA)
    serije = serije_pokazatelja(sesija, POKAZATELJ_CILJA)
    ciljevi = ciljevi_za_2030(sesija)
    rezultat = []
    for d in sesija.scalars(select(Drzava).order_by(Drzava.naziv)):
        tacke = serije.get(d.iso3, [])
        cilj = cilj_za_drzavu(ciljevi, d)
        put = izracunaj_put(tacke, cilj.ciljna_vrijednost, cilj.ciljna_godina) if cilj else None
        status = NEMA_CILJA if cilj is None else (put.status if put else NEMA_PODATKA)
        rezultat.append(StatusNaMapi(
            iso3=d.iso3, naziv=d.naziv, status=status,
            posljednja_vrijednost=tacke[-1][1] if tacke else None,
            posljednja_godina=tacke[-1][0] if tacke else None,
            cilj=cilj.ciljna_vrijednost if cilj else None, vrsta_cilja=cilj.vrsta_cilja if cilj else None,
        ))
    return PutDo2030MapaOdgovor(pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
                                drzave=rezultat, pretpostavka=PRETPOSTAVKA)


@ruter.get(
    "/drzave/{iso3}/vremenska-masina/{pokazatelj}",
    response_model=VremenskaMasinaOdgovor,
    summary="Vremenska mašina",
    description="Koja je država već bila na današnjem nivou izabrane države (od 2000.), u kojoj godini, i "
                "šta je postigla u narednih 5–10 godina. Smjer („bolje\") se uzima iz `vece_je_bolje`. "
                "Za zbirne veličine (ukupni CO₂, stanovništvo) poređenje nema smisla (status `zbirni`).",
)
def vremenska_masina_drzave(iso3: str, pokazatelj: str, sesija: Session = Depends(daj_sesiju)):
    drzava = nadji_drzavu(sesija, iso3)
    p = nadji_pokazatelj(sesija, pokazatelj)
    nazivi = {d.iso3: d.naziv for d in sesija.scalars(select(Drzava))}
    # samo naših 40 država, bez agregata EU27
    serije = {k: v for k, v in serije_pokazatelja(sesija, pokazatelj).items() if k in nazivi}
    vlastite = [TackaTrenda(godina=g, vrijednost=v) for g, v in serije.get(drzava.iso3, [])]
    osnova = dict(iso3=drzava.iso3, naziv=drzava.naziv,
                  pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True), tacke=vlastite, ostali=[])

    if p.zbirni:
        return VremenskaMasinaOdgovor(status="zbirni", godina=None, vrijednost=None, uzor=None, **osnova)

    vm = vremenska_masina(serije, drzava.iso3, p.vece_je_bolje)

    def u_odgovor(u):
        return UzorOdgovor(
            iso3=u.iso3, naziv=nazivi[u.iso3], godina_nivoa=u.godina_nivoa, vrijednost_nivoa=u.vrijednost_nivoa,
            godina_kasnije=u.godina_kasnije, vrijednost_kasnije=u.vrijednost_kasnije, napredak=round(u.napredak, 3),
            tacke=[TackaTrenda(godina=g, vrijednost=v) for g, v in serije[u.iso3]],
        )

    osnova["ostali"] = [u_odgovor(u) for u in (vm.ostali or [])]
    return VremenskaMasinaOdgovor(status=vm.status, godina=vm.godina, vrijednost=vm.vrijednost,
                                  uzor=u_odgovor(vm.uzor) if vm.uzor else None, **osnova)
