"""Testovi za „Put do 2030" (izmišljeni brojevi, samo za provjeru izračuna)."""
import pytest

from app.servisi.put_do_2030 import (
    BLIZU_CILJA, GRANICA_BLIZU_PP, ISPUNILA, KASNI, NA_PUTU, NAZADUJE, PREMALO_PODATAKA, izracunaj_put,
    linearni_trend, odredi_status, osnova_kratko, osnova_statusa,
)


def prava(od, do, pocetak, korak):
    return [(g, pocetak + korak * (g - od)) for g in range(od, do + 1)]


def test_linearni_trend_tacan_za_pravu():
    nagib, odsjecak = linearni_trend(prava(2014, 2023, 30.0, 0.5))
    assert nagib == pytest.approx(0.5)
    assert nagib * 2023 + odsjecak == pytest.approx(34.5)


def test_na_putu_i_godina_dostizanja():
    # 30 → 34,5 (2014–2023), +0,5 p.p./god.; cilj 38: 2030. → 38,0 → stiže tačno 2030.
    r = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=38.0)
    assert r.status == NA_PUTU
    assert r.stvarni_tempo == pytest.approx(0.5)
    assert r.razlika_pp == pytest.approx(3.5)
    assert r.potreban_tempo == pytest.approx(0.5)
    assert r.procjena_cilj_godina == pytest.approx(38.0)
    assert r.godina_dostizanja == 2030
    assert r.godine_tempa == (2014, 2023)
    assert r.trend[0] == (2014, pytest.approx(30.0)) and r.trend[-1][0] == 2030


def test_kasni():
    r = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=45.0)
    assert r.status == KASNI
    assert r.procjena_cilj_godina == pytest.approx(38.0)
    assert r.potreban_tempo == pytest.approx(1.5)
    assert r.godina_dostizanja == 2044  # 30 + 0,5·(g − 2014) ≥ 45 → g = 2044


def test_granica_blizu_je_3_pp():
    assert GRANICA_BLIZU_PP == 3.0


def test_blizu_cilja_tacno_na_granici():
    # procjena za 2030. = 38,0; cilj 41,0 → 3,0 p.p. ispod → još „blizu cilja"
    r = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=41.0)
    assert r.procjena_cilj_godina == pytest.approx(38.0)
    assert r.status == BLIZU_CILJA


def test_kasni_malo_preko_granice():
    # procjena 38,0; cilj 41,2 → 3,2 p.p. ispod → „kasni"
    assert izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=41.2).status == KASNI


def test_redosljed_statusa():
    # nazaduje ima prednost i kad je procjena blizu cilja
    assert odredi_status(posljednja=39.0, cilj=40.0, nagib=-0.1, procjena=38.5) == NAZADUJE
    assert odredi_status(posljednja=35.0, cilj=40.0, nagib=0.5, procjena=40.0) == NA_PUTU
    assert odredi_status(posljednja=35.0, cilj=40.0, nagib=0.3, procjena=37.5) == BLIZU_CILJA
    assert odredi_status(posljednja=35.0, cilj=40.0, nagib=0.1, procjena=36.0) == KASNI
    assert odredi_status(posljednja=40.0, cilj=40.0, nagib=-1.0, procjena=30.0) == ISPUNILA


def test_nazaduje():
    r = izracunaj_put(prava(2014, 2023, 40.0, -0.3), cilj=50.0)
    assert r.status == NAZADUJE
    assert r.godina_dostizanja is None


def test_ispunila_iako_pada():
    r = izracunaj_put(prava(2014, 2023, 60.0, -0.2), cilj=50.0)
    assert r.status == ISPUNILA
    assert r.razlika_pp < 0
    assert r.potreban_tempo is None


def test_premalo_podataka():
    r = izracunaj_put(prava(2021, 2024, 20.0, 1.0), cilj=27.4)
    assert r.status == PREMALO_PODATAKA
    assert r.stvarni_tempo is None and r.trend == []
    assert r.potreban_tempo == pytest.approx((27.4 - 23.0) / 6, abs=0.01)  # zaokruženo na 2 decimale


def test_tempo_samo_iz_posljednjih_10_godina():
    # Prvih 10 godina brz rast (+2), posljednjih 10 ravno: tempo mora biti 0, ne mješavina
    tacke = prava(2004, 2013, 10.0, 2.0) + [(g, 28.0) for g in range(2014, 2024)]
    r = izracunaj_put(tacke, cilj=40.0)
    assert r.godine_tempa == (2014, 2023)
    assert r.stvarni_tempo == pytest.approx(0.0, abs=1e-9)
    assert r.status == KASNI


def test_nema_vrijednosti():
    assert izracunaj_put([], cilj=40.0) is None


def test_neporedane_tacke():
    tacke = list(reversed(prava(2014, 2023, 30.0, 0.5)))
    assert izracunaj_put(tacke, cilj=38.0).posljednja_godina == 2023



# ---------- osnova statusa (rečenica u panelu, kolona u tabeli) ----------

def test_osnova_statusa_objasnjava_blizu_cilja_bez_pp():
    # 30 → 34,5 (2014–2023), +0,5 godišnje; cilj 41: procjena 38,0, 3,0 ispod -> „blizu cilja"
    r = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=41.0)
    tekst = osnova_statusa(r)
    assert r.status == BLIZU_CILJA
    assert "raste oko 0,5 % godišnje" in tekst and "treba rasti oko 0,9 % godišnje" in tekst
    assert "2030. bi bio oko 38,0 %" in tekst and "blizu cilja" in tekst
    assert "p.p." not in tekst
    assert osnova_kratko(r) == "raste 0,5 %, treba 0,9 % godišnje"


def test_osnova_statusa_kasni_i_nazaduje():
    kasni = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=45.0)
    assert kasni.status == KASNI and "„kasni\"" in osnova_statusa(kasni)
    pada = izracunaj_put(prava(2014, 2023, 30.0, -0.4), cilj=40.0)
    assert pada.status == NAZADUJE and "opada oko 0,4 % godišnje" in osnova_statusa(pada)
    assert osnova_kratko(pada).startswith("opada 0,4 %")


def test_osnova_statusa_ispunila_i_premalo_podataka():
    ispunila = izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=30.0)
    assert ispunila.status == ISPUNILA and "već na cilju" in osnova_statusa(ispunila)
    assert osnova_kratko(ispunila) is None
    malo = izracunaj_put([(2021, 20.0), (2022, 21.0), (2023, 22.0)], cilj=30.0)
    assert malo.status == PREMALO_PODATAKA and "manje od 5 godina" in osnova_statusa(malo)



def test_osnova_kaze_kad_je_posljednja_vrijednost_ispod_prave():
    # rast 0,5 godišnje, ali posljednja godina pala za 3 ispod prave (kao Slovačka 2025)
    tacke = prava(2014, 2022, 30.0, 0.5) + [(2023, 31.5)]
    r = izracunaj_put(tacke, cilj=40.0)
    tekst = osnova_statusa(r)
    assert "Posljednja vrijednost (31,5 %, 2023.) je ispod linije trenda" in tekst
    # na pravoj liniji nema te rečenice
    assert "linije trenda" not in osnova_statusa(izracunaj_put(prava(2014, 2023, 30.0, 0.5), cilj=40.0))
