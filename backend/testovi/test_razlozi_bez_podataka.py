"""Države bez podataka dobijaju objašnjenje umjesto praznog polja (struja uživo i Eurostat za UK)."""
from types import SimpleNamespace

from app.api.pokazatelji import EUROSTAT_BEZ_UK, napomena_bez_podatka, razlog_bez_podatka
from app.api.sada import NEMA_TRENUTNO, napomena_struje
from app.referentni_podaci import ucitaj_drzave_iz_csv

DRZAVE = {d["iso3"]: d for d in ucitaj_drzave_iz_csv()}


def test_izvor_struje_za_svaku_drzavu():
    assert DRZAVE["GBR"]["izvor_struje"] == "neso"
    assert DRZAVE["DNK"]["izvor_struje"] == "energinet" and DRZAVE["DNK"]["eic"]  # eic: prognoze sa ENTSO-E
    for d in DRZAVE.values():
        if d["izvor_struje"] == "entsoe":
            assert d["eic"], d["iso3"]
        # država bez izvora mora imati objašnjenje
        if d["izvor_struje"] is None:
            assert d["razlog_bez_struje"], d["iso3"]


def test_drzave_za_koje_entsoe_ne_objavljuje_proizvodnju_imaju_razlog():
    for iso3 in ("MLT", "UKR", "ISL", "TUR"):
        assert DRZAVE[iso3]["razlog_bez_struje"].startswith("ENTSO-E"), iso3
    assert DRZAVE["MNE"]["razlog_bez_struje"] is None
    assert DRZAVE["DNK"]["razlog_bez_struje"] is None  # Danska ima podatke preko Energinet-a


def test_napomena_struje_kad_nema_podataka():
    malta = SimpleNamespace(**DRZAVE["MLT"])
    assert napomena_struje(malta, ima_podatke=False) == DRZAVE["MLT"]["razlog_bez_struje"]
    # država bez upisanog razloga (npr. privremeni prekid): opšta poruka
    crna_gora = SimpleNamespace(**DRZAVE["MNE"])
    assert napomena_struje(crna_gora, ima_podatke=False) == NEMA_TRENUTNO
    # Danska bez podataka (npr. Energinet privremeno ne radi): poruka pominje Energinet, ne ENTSO-E
    assert napomena_struje(SimpleNamespace(**DRZAVE["DNK"]), ima_podatke=False).startswith("Energinet")
    assert "Sjeverne Irske" in napomena_struje(SimpleNamespace(**DRZAVE["GBR"]), ima_podatke=True)
    assert "DK1 i DK2" in napomena_struje(SimpleNamespace(**DRZAVE["DNK"]), ima_podatke=True)


def test_eurostat_napomena_samo_za_uk_i_eurostat_pokazatelje():
    uk = SimpleNamespace(**DRZAVE["GBR"])
    srbija = SimpleNamespace(**DRZAVE["SRB"])
    eurostat = SimpleNamespace(izvor="Eurostat (env_wasmun)")
    owid = SimpleNamespace(izvor="Our World in Data, CO₂ and Greenhouse Gas Emissions")
    assert napomena_bez_podatka(uk, eurostat) == EUROSTAT_BEZ_UK
    assert napomena_bez_podatka(uk, owid) is None
    assert napomena_bez_podatka(srbija, eurostat) is None


def test_turska_bez_udjela_oie_u_bruto_potrosnji():
    turska = SimpleNamespace(**DRZAVE["TUR"])
    oie = SimpleNamespace(izvor="Eurostat (nrg_ind_ren)")
    otpad = SimpleNamespace(izvor="Eurostat (env_wasmun)")
    assert napomena_bez_podatka(turska, oie) == "Eurostat ne objavljuje ovaj pokazatelj za Tursku"
    assert razlog_bez_podatka(turska, oie) == "Eurostat ne objavljuje ovaj pokazatelj za Tursku."
    # ostale Eurostat tabele Turska ima; ako neka godina fali, opšta poruka
    assert napomena_bez_podatka(turska, otpad) is None
    # ista napomena ne važi za druge države
    assert napomena_bez_podatka(SimpleNamespace(**DRZAVE["SRB"]), oie) is None


def test_turska_kandidat_bez_struje_uzivo():
    t = DRZAVE["TUR"]
    assert t["status"] == "kandidat" and t["eic"] == "10YTR-TEIAS----W"
    assert t["izvor_struje"] is None  # ENTSO-E nema ni proizvodnju ni prognoze (provjereno 9. 12. 2026)
    assert t["vremenska_zona"] == "Europe/Istanbul"


def test_razlog_za_tooltip_na_mapi():
    uk = SimpleNamespace(**DRZAVE["GBR"])
    moldavija = SimpleNamespace(**DRZAVE["MDA"])
    eurostat = SimpleNamespace(izvor="Eurostat (env_wasmun)")
    assert razlog_bez_podatka(uk, eurostat) == EUROSTAT_BEZ_UK + "."
    assert razlog_bez_podatka(moldavija, eurostat) == "Eurostat (env_wasmun) nema podatak za ovu državu."
