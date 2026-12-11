"""Rute: „Put do 2030" (po državi i za mapu) i „Vremeplov" (u kodu: vremenska mašina).

Sve se računa iz baze pri zahtjevu (čiste funkcije u app/servisi/), pa je rezultat uvijek usklađen
sa posljednjim uvezenim godišnjim podacima.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.pokazatelji import nadji_pokazatelj
from app.api.sheme import (
    CiljOdgovor, PokazateljOdgovor, PoredjenjeEuOdgovor, PutDo2030MapaOdgovor, PutDo2030Odgovor, StatusNaMapi, TackaTrenda,
    UzorOdgovor, VremenskaMasinaOdgovor,
)
from app.citanje_godisnjih import (  # noqa: F401 (POKAZATELJ_CILJA i ostalo uvoze i drugi moduli)
    CILJNA_GODINA, NEMA_CILJA, NEMA_PODATKA, POKAZATELJ_CILJA, cilj_za_drzavu, ciljevi_za_2030, serije_pokazatelja,
    statusi_puta,
)
from app.db import daj_sesiju
from app.modeli import Cilj, Drzava
from app.pokazatelji import EU_KOD
from app.servisi.put_do_2030 import (
    GRANICA_BLIZU_PP, NAJMANJE_TACAKA, PROZOR_GODINA, izracunaj_put, osnova_kratko, osnova_statusa,
)
from app.servisi.vremenska_masina import vremenska_masina

ruter = APIRouter(prefix="/api", tags=["Put do 2030 i Vremeplov"])

PRETPOSTAVKA = (
    f"Procjena: posljednja vrijednost + dosadašnji tempo × broj godina do ciljne godine; tempo je nagib "
    f"linearnog trenda za posljednjih do {PROZOR_GODINA} godina (računa se ako postoji bar {NAJMANJE_TACAKA} "
    f"godina podataka). Pretpostavlja se da se tempo nastavlja."
)


def u_cilj_odgovor(c: Cilj) -> CiljOdgovor:
    return CiljOdgovor(vrijednost=c.ciljna_vrijednost, godina=c.ciljna_godina, vrsta=c.vrsta_cilja,
                       izvor=c.izvor, link=c.link)


def poredjenje_eu(serije: dict[str, list[tuple[int, float]]], ciljevi: dict[str, Cilj]) -> PoredjenjeEuOdgovor | None:
    """Prosjek EU27 naspram zajedničkog cilja EU (isti izračun kao za države)."""
    cilj = ciljevi.get(EU_KOD)
    put = izracunaj_put(serije.get(EU_KOD, []), cilj.ciljna_vrijednost, cilj.ciljna_godina) if cilj else None
    if put is None:
        return None
    return PoredjenjeEuOdgovor(
        status=put.status, cilj=u_cilj_odgovor(cilj), posljednja_godina=put.posljednja_godina,
        posljednja_vrijednost=put.posljednja_vrijednost, stvarni_tempo=put.stvarni_tempo,
        potreban_tempo=put.potreban_tempo, procjena_cilj_godina=put.procjena_cilj_godina,
        godina_dostizanja=put.godina_dostizanja,
    )


@ruter.get(
    "/drzave/{iso3}/put-do-2030",
    response_model=PutDo2030Odgovor,
    summary="Put do 2030 za jednu državu",
    description="Udio OIE u bruto finalnoj potrošnji energije naspram cilja za 2030: preostala razlika (procentni poeni), "
                "potreban i stvarni tempo, procjena za 2030. i procijenjena godina dostizanja cilja. "
                "Ugovorne strane Energetske zajednice imaju obavezujuće ciljeve (Odluka 2022/02/MC-EnC); "
                "članice EU imaju indikativni nacionalni doprinos zajedničkom cilju EU iz konačnih NECP planova "
                "(COM(2025) 274 final, Aneks, Tabela 3). Polje `eu` poredi prosjek EU27 sa zajedničkim ciljem "
                "EU od 42,5 % (Direktiva (EU) 2023/2413). Sve procjene pretpostavljaju da se dosadašnji tempo nastavlja.",
)
def put_drzave(iso3: str, sesija: Session = Depends(daj_sesiju)):
    drzava = nadji_drzavu(sesija, iso3)
    p = nadji_pokazatelj(sesija, POKAZATELJ_CILJA)
    serije = serije_pokazatelja(sesija, POKAZATELJ_CILJA)
    tacke = serije.get(drzava.iso3, [])
    ciljevi = ciljevi_za_2030(sesija)
    cilj = cilj_za_drzavu(ciljevi, drzava.iso3)

    odgovor = dict(
        iso3=drzava.iso3, naziv=drzava.naziv, pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
        cilj=None, posljednja_godina=None, posljednja_vrijednost=None, razlika_pp=None, potreban_tempo=None,
        stvarni_tempo=None, procjena_cilj_godina=None, godina_dostizanja=None, godine_tempa=None,
        tacke=[TackaTrenda(godina=g, vrijednost=v) for g, v in tacke], trend=[], pretpostavka=PRETPOSTAVKA,
        eu=poredjenje_eu(serije, ciljevi),
    )
    if tacke:
        odgovor.update(posljednja_godina=tacke[-1][0], posljednja_vrijednost=tacke[-1][1])
    if cilj is None:
        return PutDo2030Odgovor(status=NEMA_CILJA, **odgovor)
    odgovor["cilj"] = u_cilj_odgovor(cilj)

    put = izracunaj_put(tacke, cilj.ciljna_vrijednost, cilj.ciljna_godina)
    if put is None:
        return PutDo2030Odgovor(status=NEMA_PODATKA, **odgovor)
    odgovor.update(
        razlika_pp=put.razlika_pp, potreban_tempo=put.potreban_tempo, stvarni_tempo=put.stvarni_tempo,
        procjena_cilj_godina=put.procjena_cilj_godina, godina_dostizanja=put.godina_dostizanja,
        godine_tempa=list(put.godine_tempa) if put.godine_tempa else None,
        trend=[TackaTrenda(godina=g, vrijednost=v) for g, v in put.trend], osnova=osnova_statusa(put),
    )
    return PutDo2030Odgovor(status=put.status, **odgovor)


@ruter.get(
    "/put-do-2030",
    response_model=PutDo2030MapaOdgovor,
    summary="Put do 2030 za sve države (za bojenje mape)",
    description="Status svake države prema cilju za 2030: ispunila / na_putu / blizu_cilja / kasni / nazaduje / "
                "premalo_podataka / nema_cilja / nema_podatka. `granica_blizu_pp` je granica za „blizu cilja\".",
)
def put_svih(sesija: Session = Depends(daj_sesiju)):
    p = nadji_pokazatelj(sesija, POKAZATELJ_CILJA)
    serije = serije_pokazatelja(sesija, POKAZATELJ_CILJA)
    ciljevi = ciljevi_za_2030(sesija)
    # isti izračun koristi i zagonetka (app/citanje_godisnjih.py)
    rezultat = [
        StatusNaMapi(
            iso3=s.drzava.iso3, naziv=s.drzava.naziv, status=s.status,
            posljednja_vrijednost=s.tacke[-1][1] if s.tacke else None,
            posljednja_godina=s.tacke[-1][0] if s.tacke else None,
            cilj=s.cilj.ciljna_vrijednost if s.cilj else None, vrsta_cilja=s.cilj.vrsta_cilja if s.cilj else None,
            osnova_kratko=osnova_kratko(s.put) if s.put else None,
        )
        for s in statusi_puta(sesija)
    ]
    return PutDo2030MapaOdgovor(pokazatelj=PokazateljOdgovor.model_validate(p, from_attributes=True),
                                drzave=rezultat, pretpostavka=PRETPOSTAVKA, eu=poredjenje_eu(serije, ciljevi),
                                granica_blizu_pp=GRANICA_BLIZU_PP)


@ruter.get(
    "/drzave/{iso3}/vremenska-masina/{pokazatelj}",
    response_model=VremenskaMasinaOdgovor,
    summary="Vremeplov",
    description="Koja je država već bila na današnjem nivou izabrane države (od 2000.), u kojoj godini, i "
                "šta je postigla u narednih 5–10 godina. Smjer („bolje\") se uzima iz `vece_je_bolje`. "
                "Za zbirne veličine (ukupni CO₂, stanovništvo) poređenje nema smisla (status `zbirni`).",
)
def vremenska_masina_drzave(iso3: str, pokazatelj: str, sesija: Session = Depends(daj_sesiju)):
    drzava = nadji_drzavu(sesija, iso3)
    p = nadji_pokazatelj(sesija, pokazatelj)
    nazivi = {d.iso3: d.naziv for d in sesija.scalars(select(Drzava))}
    # samo naše države (41), bez agregata EU27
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
            na_nivou=u.na_nivou, godina_prije=u.godina_prije, vrijednost_prije=u.vrijednost_prije,
            tacke=[TackaTrenda(godina=g, vrijednost=v) for g, v in serije[u.iso3]],
        )

    osnova["ostali"] = [u_odgovor(u) for u in (vm.ostali or [])]
    return VremenskaMasinaOdgovor(status=vm.status, godina=vm.godina, vrijednost=vm.vrijednost,
                                  uzor=u_odgovor(vm.uzor) if vm.uzor else None, **osnova)
