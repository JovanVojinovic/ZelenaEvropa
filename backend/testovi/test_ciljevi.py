"""Testovi za ciljeve za 2030: sadržaj data/ciljevi.csv i izbor cilja za državu."""
from types import SimpleNamespace

from app.api.put_i_masina import cilj_za_drzavu
from app.referentni_podaci import ucitaj_ciljeve_iz_csv, ucitaj_drzave_iz_csv

VRSTE = {"pojedinacni", "nacionalni_doprinos_NECP", "zajednicki_EU"}


def test_svaka_clanica_eu_ima_nacionalni_doprinos():
    ciljevi = {c["iso3"]: c for c in ucitaj_ciljeve_iz_csv()}
    clanice = [d["iso3"] for d in ucitaj_drzave_iz_csv() if d["status"] == "clanica_eu"]
    assert len(clanice) == 27
    for iso3 in clanice:
        assert ciljevi[iso3]["vrsta_cilja"] == "nacionalni_doprinos_NECP", iso3


def test_energetska_zajednica_ima_obavezujuce_ciljeve():
    ciljevi = {c["iso3"]: c for c in ucitaj_ciljeve_iz_csv()}
    for iso3 in ["ALB", "BIH", "GEO", "XKX", "MDA", "MNE", "MKD", "SRB", "UKR"]:
        assert ciljevi[iso3]["vrsta_cilja"] == "pojedinacni", iso3


def test_zajednicki_cilj_eu_samo_za_eu27():
    zajednicki = [c for c in ucitaj_ciljeve_iz_csv() if c["vrsta_cilja"] == "zajednicki_EU"]
    assert [(c["iso3"], c["ciljna_vrijednost"]) for c in zajednicki] == [("EU27", 42.5)]


def test_svaki_cilj_ima_izvor_link_i_ispravan_oblik():
    for c in ucitaj_ciljeve_iz_csv():
        assert c["vrsta_cilja"] in VRSTE
        assert c["izvor"] and c["link"].startswith("https://")
        assert len(c["izvor"]) <= 256 and len(c["link"]) <= 256  # dužina kolona u bazi
        assert 0 < c["ciljna_vrijednost"] < 100
        assert c["ciljna_godina"] == 2030


def test_napomene_za_belgiju_estoniju_poljsku():
    ciljevi = {c["iso3"]: c for c in ucitaj_ciljeve_iz_csv()}
    assert "nacrt NECP-a" in ciljevi["BEL"]["izvor"]
    assert "privremena" in ciljevi["EST"]["izvor"]
    assert "privremena" in ciljevi["POL"]["izvor"]


def test_cilj_za_drzavu_ne_dodjeljuje_zajednicki_cilj():
    ciljevi = {
        "DEU": SimpleNamespace(iso3="DEU", ciljna_vrijednost=41.0),
        "EU27": SimpleNamespace(iso3="EU27", ciljna_vrijednost=42.5),
    }
    assert cilj_za_drzavu(ciljevi, "DEU").ciljna_vrijednost == 41.0
    # članica bez sopstvenog reda ne dobija zajednički cilj EU; ni EU27 nije "država"
    assert cilj_za_drzavu(ciljevi, "FRA") is None
    assert cilj_za_drzavu(ciljevi, "EU27") is None
    assert cilj_za_drzavu(ciljevi, "NOR") is None
