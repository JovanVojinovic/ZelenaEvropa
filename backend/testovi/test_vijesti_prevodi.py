"""Ista vijest na dva jezika (Balkan Green Energy News engleski i srpski): ostaje srpska verzija."""
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import RssIzvor, Vijest, VijestDrzava
from app.servisi import vijesti as sv

SADA = datetime(2026, 12, 10, 18, tzinfo=timezone.utc)
EN = "https://balkangreenenergynews.com"
SR = "https://balkangreenenergynews.com/rs"

# Prekidač jezika kakav je na stranici srpske verzije (skraćeno)
STRANICA_SR = """<header><div class="language">
 <a href="https://balkangreenenergynews.com/fuel-marking-underway-in-montenegro-energy-ministry/" class="language-item">EN </a>
 <a href="https://balkangreenenergynews.com/rs/" class="language-item active">SR </a></div></header>"""
# Stranica bez engleske verzije: EN vodi na naslovnu
STRANICA_BEZ = """<div class="language"><a href="https://balkangreenenergynews.com/" class="language-item">EN</a>
 <a href="https://balkangreenenergynews.com/rs/" class="language-item">SR</a></div>"""


# Engleska stranica koja pokazuje na srpsku (sajt nekad poveže samo ovaj smjer)
STRANICA_EN = """<div class="language"><a href="https://balkangreenenergynews.com/" class="language-item active">EN</a>
 <a href="https://balkangreenenergynews.com/rs/evropska-komisija/" class="language-item">SR</a></div>"""


def test_link_drugog_jezika_iz_prekidaca_jezika():
    assert sv.link_drugog_jezika_iz_html(STRANICA_SR, EN, osim=SR) == \
        "https://balkangreenenergynews.com/fuel-marking-underway-in-montenegro-energy-ministry"
    assert sv.link_drugog_jezika_iz_html(STRANICA_BEZ, EN, osim=SR) == ""
    assert sv.link_drugog_jezika_iz_html("<p>nema prekidača</p>", EN, osim=SR) == ""
    # sa engleske stranice: srpska verzija (ne naslovna /rs)
    assert sv.link_drugog_jezika_iz_html(STRANICA_EN, SR) == "https://balkangreenenergynews.com/rs/evropska-komisija"
    assert sv.link_drugog_jezika_iz_html(STRANICA_SR, SR) == ""


@pytest.mark.parametrize("naslov, cirilica", [
    ("Забрзување на енергетската транзиција во Северна Македонија", True),
    ("Ubrzavanje energetske tranzicije u Severnoj Makedoniji", False),
    ("EPCG: 5 MW", False),
])
def test_cirilica(naslov, cirilica):
    assert sv.je_cirilica(naslov) is cirilica


@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine)
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    with Sesija() as s:
        s.add(RssIzvor(naziv="BGEN", url="f1", sajt=EN, jezik="en", opsti=False))
        s.add(RssIzvor(naziv="BGEN sr", url="f2", sajt=SR, jezik="sr", opsti=False, prevod_od="BGEN"))
        s.commit()
    return Sesija


def _vijest(vid, link, izvor, **ostalo):
    return Vijest(id=vid, link=link, naslov=f"n{vid}", naslov_kljuc=f"k{vid}", opis="", izvor=izvor, jezik="sr",
                  objavljeno=SADA, preuzeto=SADA, **ostalo)


def test_engleska_verzija_ispada_i_kad_je_ranije_upisana(baza):
    original = f"{EN}/fuel-marking"
    with baza() as s:
        s.add(_vijest(1, original, "BGEN"))           # engleska upisana u ranijem osvježavanju
        s.add(_vijest(2, f"{SR}/markiranje", "BGEN sr"))  # srpska, još neprovjerena
        s.add(VijestDrzava(vijest_id=1, iso3="MNE"))
        s.commit()
    novi = [dict(link=f"{EN}/drugo", izvor="BGEN")]

    def preuzmi(link, sajt, osim=None):
        return original if link.startswith(SR) else ""  # srpska pokazuje na englesku; engleske nemaju par
    originali = o.povezi_prevode(novi, preuzmi=preuzmi)
    assert originali == {original}
    with baza() as s:
        assert s.scalar(select(Vijest.link_drugog_jezika).where(Vijest.id == 2)) == original
        assert o.ukloni_originale(s, originali) == 1
        s.commit()
        assert list(s.scalars(select(Vijest.id))) == [2]


def test_nova_engleska_se_ne_upisuje_a_neuspjela_stranica_ostaje_neprovjerena(baza):
    original = f"{EN}/gas-deal"
    novi = [dict(link=original, izvor="BGEN"), dict(link=f"{SR}/gas", izvor="BGEN sr"),
            dict(link=f"{SR}/pada", izvor="BGEN sr")]
    originali = o.povezi_prevode(novi, preuzmi=lambda link, *_: None if link.endswith("pada")
                                 else (original if link.startswith(SR) else ""))
    assert [r["link"] for r in novi if r["link"] not in originali] == [f"{SR}/gas", f"{SR}/pada"]
    assert novi[2]["link_drugog_jezika"] is None  # pokušava se ponovo sljedeći put


def test_par_i_kad_samo_engleska_stranica_pokazuje_na_srpsku(baza):
    srpska = f"{SR}/evropska-komisija"
    with baza() as s:
        s.add(_vijest(1, srpska, "BGEN sr", link_drugog_jezika=""))  # srpska stranica nema link ka engleskoj
        s.commit()
    novi = [dict(link=f"{EN}/commission-confirms", izvor="BGEN"), dict(link=f"{EN}/bez-para", izvor="BGEN")]
    originali = o.povezi_prevode(novi, preuzmi=lambda link, *_: srpska if link.endswith("confirms") else "")
    assert originali == {f"{EN}/commission-confirms"}
    # link engleske je zapamćen uz srpsku, pa se u sljedećem osvježavanju preskače kao poznat
    with baza() as s:
        assert o.poznati_originali(s) == {f"{EN}/commission-confirms"}


def test_cirilica_se_preskace_samo_u_oznacenom_izvoru():
    """BGEN srpski feed: makedonska (ćirilica) verzija ispada; vijest na ćirilici iz drugog izvora ostaje."""
    from types import SimpleNamespace
    stavke = [SimpleNamespace(naslov="Забрзување на енергетската транзиција", link="https://p.mk/1", opis="",
                              objavljeno=SADA, slika=None),
              SimpleNamespace(naslov="Ubrzavanje energetske tranzicije", link="https://p.mk/2", opis="",
                              objavljeno=SADA, slika=None)]

    def nove(preskoci):
        return [r["naslov"] for r in sv.nove_vijesti(stavke, izvor="X", jezik="sr", opsti=False, obrazac_teme=None,
                                                    poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA,
                                                    preskoci_cirilicu=preskoci)]
    assert nove(True) == ["Ubrzavanje energetske tranzicije"]
    assert len(nove(False)) == 2


def test_samo_bgen_srpski_preskace_cirilicu_u_csv():
    from app.referentni_podaci import ucitaj_rss_izvore_iz_csv
    oznaceni = [r["naziv"] for r in ucitaj_rss_izvore_iz_csv() if r["preskoci_cirilicu"]]
    assert oznaceni == ["Balkan Green Energy News (srpski)"]
