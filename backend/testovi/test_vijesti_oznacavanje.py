"""Označavanje vijesti po državi (ključne riječi iz data/vijesti_kljucne_rijeci.csv), lažni pogoci,
crnogorski izvor bez države i redosljed Crna Gora -> Zapadni Balkan -> Evropa."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import RssIzvor, Vijest, VijestDrzava, VijestKljucnaRijec
from app.referentni_podaci import ucitaj_drzave_iz_csv, ucitaj_kljucne_rijeci_iz_csv
from app.servisi import vijesti as sv

KLJUCNE = ucitaj_kljucne_rijeci_iz_csv()
OZNACIVAC = sv.Oznacivac([(r["iso3"], r["izraz"], r["vrsta"]) for r in KLJUCNE])
ZB = {d["iso3"] for d in ucitaj_drzave_iz_csv() if d["status"] == "zapadni_balkan"}


def oznaci(tekst):
    return OZNACIVAC.oznaci(tekst)


def test_svaka_kljucna_rijec_je_za_poznatu_drzavu():
    drzave = {d["iso3"] for d in ucitaj_drzave_iz_csv()}
    assert {r["iso3"] for r in KLJUCNE} == drzave  # i svaka država ima bar jedan izraz


@pytest.mark.parametrize("tekst, drzave", [
    ("Montenegro launches solar auction", {"MNE"}),
    ("Vlada Crne Gore i EPCG o termoelektrani u Pljevljima", {"MNE"}),
    ("Sporazum Crnoj Gori i Srbiji donosi novi dalekovod", {"MNE", "SRB"}),
    ("Serbian government approves wind farms near Belgrade", {"SRB"}),
    ("EPS gradi solarnu elektranu u Kostolcu", {"SRB"}),
    ("Elektroprivreda Republike Srpske i Ugljevik", {"BIH"}),  # „Srpske" nije Srbija
    ("EPBiH’s unplanned borrowing", {"BIH"}),
    ("Georgia and Moldova sign energy deal", {"GEO", "MDA"}),
    ("Georgian grid operator", {"GEO"}),
    ("Slovakia and Slovenia", {"SVK", "SVN"}),
    ("Vijest iz Poljske: Poljska gasi ugalj", {"POL"}),
    ("Kosovo i Albanija: KEK i KESH", {"XKX", "ALB"}),
    ("North Macedonia's Skopje", {"MKD"}),
    ("Ireland and Northern Ireland share a grid", {"IRL", "GBR"}),
    ("Solarni park na Malti", {"MLT"}),
    ("Türkiye’s new solar auction", {"TUR"}),
    ("Turkey's coal plants and Istanbul grid", {"TUR"}),
    ("Gasovod od Turske do Bugarske", {"TUR", "BGR"}),
    ("Turski ministar energetike u Ankari", {"TUR"}),
])
def test_drzave_se_prepoznaju(tekst, drzave):
    assert oznaci(tekst) == drzave


@pytest.mark.parametrize("tekst, nije", [
    ("Georgia Power raises rates for customers in Atlanta, Georgia", "GEO"),  # američka savezna država
    ("The Georgia Public Service Commission approved Plant Vogtle", "GEO"),
    ("A wind farm in the US state of Georgia", "GEO"),
    ("Australia's rooftop solar boom", "AUT"),  # cijele riječi: Austria ≠ Australia
    ("SSE, Marubeni and Copenhagen Offshore Partners in Scotland", "DNK"),  # investitor, ne Danska
    ("Northern Ireland's new interconnector", "IRL"),
    ("Brussels proposes a new climate target", "BEL"),  # Brisel = institucije EU
    ("Countries reaffirm the Paris Agreement goals", "FRA"),  # Pariski sporazum
    ("Lignite phase-out in Western Macedonia", "MKD"),  # grčka regija
    ("Cijena građevinske malte raste", "MLT"),  # malta = građevinski materijal
    ("Offshore Island wind project", "ISL"),  # engleski „island", ne Island (država)
    ("Slovenski jezici i kultura", "SVN"),  # slovenski = slovenski narodi, ne Slovenija
    ("Poljski radovi kasne zbog kiše", "POL"),  # poljski = koji se odnosi na polje
    ("Microplastics in the Mediterranean", "ITA"),
    ("The carbon footprint of a roast turkey", "TUR"),  # turkey = ćurka (malim slovima)
    ("EU accedes to the Istanbul Convention", "TUR"),  # konvencija Savjeta Evrope, ne Turska
])
def test_lazni_pogoci(tekst, nije):
    assert nije not in oznaci(tekst)


def test_grcka_regija_zapadna_makedonija_je_grcka():
    assert oznaci("Lignite phase-out in Western Macedonia") == {"GRC"}


def test_crnogorski_izvor_bez_pogodjene_drzave_je_crna_gora():
    assert sv.drzave_vijesti(OZNACIVAC, "Akcija čišćenja obale", "Volonteri su sakupili otpad.", "MNE") == {"MNE"}
    # ako vijest pominje drugu državu, ostaje samo ta država
    assert sv.drzave_vijesti(OZNACIVAC, "Regionalna radionica u Tirani", "", "MNE") == {"ALB"}
    # izvor bez države (regionalni ili EU): vijest bez države ostaje bez države
    assert sv.drzave_vijesti(OZNACIVAC, "EU climate law", "", None) == set()


def test_redosljed_crna_gora_zapadni_balkan_evropa_pa_datum():
    t = datetime(2026, 12, 8, tzinfo=timezone.utc)
    vijesti = [("evropa nova", set(), t), ("srbija stara", {"SRB"}, t - timedelta(days=3)),
               ("cg stara", {"MNE", "DEU"}, t - timedelta(days=5)), ("srbija nova", {"SRB", "FRA"}, t),
               ("cg nova", {"MNE"}, t - timedelta(days=1)), ("njemacka", {"DEU"}, t - timedelta(days=1))]
    poredane = sv.sortiraj(vijesti, lambda v: sv.grupa_vijesti(v[1], ZB), lambda v: v[2])
    assert [v[0] for v in poredane] == ["cg nova", "cg stara", "srbija nova", "srbija stara", "evropa nova", "njemacka"]


def test_oznaci_vijesti_u_bazi_iznova(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    t = datetime(2026, 12, 8, tzinfo=timezone.utc)
    with Sesija() as s:
        s.add_all([RssIzvor(naziv="Vijesti", url="u", sajt="s", jezik="cnr", drzava_izvora="MNE", opsti=True),
                   RssIzvor(naziv="BGEN", url="u", sajt="s", jezik="en", drzava_izvora=None, opsti=False),
                   VijestKljucnaRijec(iso3="SRB", izraz="Serbia", vrsta="pojam")])
        s.add_all([Vijest(id=1, link="a", naslov="Serbia builds solar", naslov_kljuc="a", opis="", izvor="BGEN",
                          jezik="en", objavljeno=t, preuzeto=t),
                   Vijest(id=2, link="b", naslov="Deponija u Baru", naslov_kljuc="b", opis="", izvor="Vijesti",
                          jezik="cnr", objavljeno=t, preuzeto=t),
                   Vijest(id=3, link="c", naslov="EU climate law", naslov_kljuc="c", opis="", izvor="BGEN",
                          jezik="en", objavljeno=t, preuzeto=t)])
        s.add(VijestDrzava(vijest_id=3, iso3="DEU"))  # stara (pogrešna) oznaka se briše
        s.commit()
        assert o.oznaci_vijesti(s) == 2
        s.commit()
        assert sorted(s.execute(select(VijestDrzava.vijest_id, VijestDrzava.iso3)).all()) == [(1, "SRB"), (2, "MNE")]
