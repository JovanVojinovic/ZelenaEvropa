"""Testovi za vazduh: kategorije evropskog indeksa i „najbolji vazduh danas"."""
from datetime import datetime, timedelta, timezone

from app.referentni_podaci import ucitaj_aqi_savjete_iz_csv
from app.servisi.vazduh import Kategorija, kategorija_za, najbolji_vazduh

T0 = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)
KATEGORIJE = [Kategorija(r["kategorija"], r["naziv"], r["aqi_od"], r["aqi_do"]) for r in ucitaj_aqi_savjete_iz_csv()]


def sati(*vrijednosti):
    return [(T0 + timedelta(hours=i), v) for i, v in enumerate(vrijednosti)]


def test_kategorije_iz_csv_pokrivaju_sve_vrijednosti_bez_rupa():
    redom = sorted(KATEGORIJE, key=lambda k: k.od)
    assert [k.broj for k in redom] == [1, 2, 3, 4, 5, 6]
    assert redom[0].od == 0 and redom[-1].do is None
    for a, b in zip(redom, redom[1:]):
        assert a.do == b.od


def test_savjeti_imaju_tekst_i_izvor():
    for r in ucitaj_aqi_savjete_iz_csv():
        assert r["savjet_opsta_populacija"] and r["savjet_osjetljive_grupe"]
        assert "EEA" in r["izvor"] and "open-meteo" in r["izvor_granica"]


def test_kategorija_po_granicama_eea():
    assert kategorija_za(0, KATEGORIJE).naziv == "Dobar"
    assert kategorija_za(19.9, KATEGORIJE).naziv == "Dobar"
    assert kategorija_za(20, KATEGORIJE).naziv == "Prihvatljiv"  # granica pripada višoj kategoriji
    assert kategorija_za(59, KATEGORIJE).naziv == "Umjeren"
    assert kategorija_za(85, KATEGORIJE).naziv == "Veoma loš"
    assert kategorija_za(250, KATEGORIJE).naziv == "Izuzetno loš"
    assert kategorija_za(None, KATEGORIJE) is None


def test_najbolji_vazduh_je_najduzi_niz_blizu_minimuma():
    # minimum 20; sati sa ≤ 25: 13–14 h (2 sata) i 17–19 h (3 sata) -> bira se duži niz
    rezultat = najbolji_vazduh(sati(40, 22, 20, 50, 60, 24, 21, 25, 45))
    assert rezultat.od == T0 + timedelta(hours=5)
    assert rezultat.do == T0 + timedelta(hours=8)
    assert rezultat.najnizi_aqi == 20


def test_kod_jednako_dugih_nizova_bira_se_raniji():
    rezultat = najbolji_vazduh(sati(30, 30, 50, 30, 30))
    assert (rezultat.od, rezultat.do) == (T0, T0 + timedelta(hours=2))


def test_sat_bez_vrijednosti_prekida_niz():
    rezultat = najbolji_vazduh(sati(30, 30, None, 30, 30, 30))
    assert (rezultat.od, rezultat.do) == (T0 + timedelta(hours=3), T0 + timedelta(hours=6))


def test_jedan_sat_i_prazan_dan():
    rezultat = najbolji_vazduh(sati(42))
    assert (rezultat.od, rezultat.do) == (T0, T0 + timedelta(hours=1))
    assert najbolji_vazduh([]) is None
    assert najbolji_vazduh(sati(None, None)) is None
