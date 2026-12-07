"""Učitavanje ručnih tabela iz data/ u bazu (pri pokretanju i pri uvozu).

Ne piše ništa na disk, samo čita CSV fajlove iz repozitorijuma.
"""
import csv
import logging

from sqlalchemy.orm import Session

from app.config import PUTANJA_DATA
from app.db import Baza, engine
from app.modeli import Cilj, Drzava, Pokazatelj
from app.pokazatelji import POKAZATELJI, REDOSLJED_MAPE

log = logging.getLogger(__name__)


def ucitaj_drzave_iz_csv() -> list[dict]:
    with open(PUTANJA_DATA / "drzave.csv", encoding="utf-8", newline="") as f:
        redovi = list(csv.DictReader(f))
    for r in redovi:
        r["eic"] = r["eic"] or None
    return redovi


def ucitaj_ciljeve_iz_csv() -> list[dict]:
    """Ciljevi za 2030. (svaka vrijednost sa izvorom i linkom); prazna vrijednost = cilj nepoznat, preskače se."""
    with open(PUTANJA_DATA / "ciljevi.csv", encoding="utf-8", newline="") as f:
        redovi = list(csv.DictReader(f))
    rezultat = []
    for r in redovi:
        if not r["ciljna_vrijednost"].strip():
            continue
        r["ciljna_vrijednost"] = float(r["ciljna_vrijednost"])
        r["ciljna_godina"] = int(r["ciljna_godina"])
        rezultat.append(r)
    return rezultat


def napravi_tabele() -> None:
    Baza.metadata.create_all(engine)


def sinhronizuj_referentne_tabele(sesija: Session) -> None:
    """Upisuje/ažurira države, opise pokazatelja i ciljeve (merge radi i na SQLite-u i na Postgres-u)."""
    for r in ucitaj_drzave_iz_csv():
        sesija.merge(Drzava(**r))
    for r in ucitaj_ciljeve_iz_csv():
        sesija.merge(Cilj(**r))
    for i, p in enumerate(POKAZATELJI):
        sesija.merge(Pokazatelj(
            kod=p["kod"], naziv=p["naziv"], jedinica=p["jedinica"], vece_je_bolje=p["vece_je_bolje"],
            izvor=p["izvor"], opis=p["opis"], na_mapi=p.get("na_mapi", False), zbirni=p.get("zbirni", False),
            redosljed=REDOSLJED_MAPE.index(p["kod"]) if p["kod"] in REDOSLJED_MAPE else 100 + i,
        ))
    sesija.commit()
