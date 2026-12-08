"""Naslovi koji nisu vijesti (data/vijesti_preskoci.csv): javni pozivi, tenderi, čestitke, oglasi za posao."""
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Vijest, VijestDrzava
from app.preuzimanje.rss import StavkaRss
from app.referentni_podaci import ucitaj_preskoke_vijesti_iz_csv
from app.servisi import vijesti as sv

OBRAZAC = sv.obrazac_preskoka([(r["izraz"], r["samo_na_pocetku"]) for r in ucitaj_preskoke_vijesti_iz_csv()])
SADA = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)


@pytest.mark.parametrize("naslov", [
    "JAVNI POZIV za angažovanje pravnog eksperta za izradu Nacrta zakona o zaštiti zemljišta",
    "Javni poziv za dodjelu sredstava NVO",
    "Srećan Svjetski dan volontera/ki",
    "SREĆNA Nova godina!",
    "Čestitka povodom Dana nezavisnosti",
    "Oglas za radno mjesto: savjetnik za kvalitet vazduha",
    "Poziv medijima da isprate regionalnu radionicu u Podgorici",
    "POZIV za učešće u LAG-u Gorska Vila",
    "Konkurs za najbolju ekološku fotografiju",
    "Tender za nabavku mjernih stanica",
    "„Tender\" – nabavka opreme",  # navodnik prije riječi na početku
    "Nabavka usluga monitoringa",
    "Call for applications: Climate Leaders 2027",
    "Vacancy: Policy Officer (Energy)",
    "Job opening at the Energy Community Secretariat",
])
def test_preskace_se(naslov):
    assert sv.nije_vijest(OBRAZAC, naslov)


@pytest.mark.parametrize("naslov", [
    "Clean energy technologies are driving job creation in the EU",  # „job" sam nije oglas
    "EPCG raspisala tender za solarnu elektranu Briska Gora",  # tender u sredini naslova = vijest
    "Montenegro launches tender for 250 MW solar plant",
    "NGOs call for coal exit by 2030",  # „call for" u sredini = vijest
    "Vlada uputila poziv Evropskoj komisiji",
    "Rezultati konkursa: Podgorica dobija nove autobuse",  # počinje sa „Rezultati"
    "Strateške karte buke",
    "SAOPŠTENJE ZA JAVNOST – Veoma visoke koncentracije zagađujućih materija u vazduhu u Pljevljima",
    "Srećković: nova pravila za otpad",  # „srećn*"/„srećan" su cijele riječi, ne dio prezimena
])
def test_vijest_ostaje(naslov):
    assert not sv.nije_vijest(OBRAZAC, naslov)


def test_nove_vijesti_preskace_po_naslovu():
    stavke = [StavkaRss("Srećan Svjetski dan volontera/ki", "https://ozon.org.me/a", "", SADA),
              StavkaRss("Akcija čišćenja obale", "https://ozon.org.me/b", "", SADA)]
    redovi = sv.nove_vijesti(stavke, izvor="Ozon", jezik="cnr", opsti=False, obrazac_teme=None,
                             poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA, obrazac_presk=OBRAZAC)
    assert [r["naslov"] for r in redovi] == ["Akcija čišćenja obale"]


def test_ranije_preuzete_se_uklanjaju_iz_baze():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    with sessionmaker(engine)() as s:
        for vid, naslov in [(1, "JAVNI POZIV za pravnog eksperta"), (2, "Strateške karte buke")]:
            s.add(Vijest(id=vid, link=f"l{vid}", naslov=naslov, naslov_kljuc=f"k{vid}", opis="", izvor="Agencija",
                         jezik="cnr", objavljeno=SADA, preuzeto=SADA))
            s.add(VijestDrzava(vijest_id=vid, iso3="MNE"))
        s.commit()
        assert o.ukloni_preskocene(s, OBRAZAC) == 1
        s.commit()
        assert list(s.scalars(select(Vijest.naslov))) == ["Strateške karte buke"]
        assert list(s.scalars(select(VijestDrzava.vijest_id))) == [2]
