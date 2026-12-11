"""Testovi za „Vremensku mašinu" (izmišljeni brojevi, samo za provjeru izračuna)."""
from app.servisi.vremenska_masina import NADJENA, NAJBOLJA, NEMA_PODATKA, NEMA_UZORA, vremenska_masina


def prava(od, do, pocetak, korak):
    return [(g, pocetak + korak * (g - od)) for g in range(od, do + 1)]


def test_nadjena_veca_je_bolje():
    serije = {
        "AAA": [(2023, 30.0)],
        "BBB": prava(2005, 2023, 20.0, 1.0),   # 30 dostigla 2015, 2025 nema → 2023 je +8 kasnije
        "CCC": prava(2005, 2023, 25.0, 0.5),   # 30 dostigla 2015, deset godina kasnije (do 2023) +4
    }
    r = vremenska_masina(serije, "AAA", vece_je_bolje=True)
    assert r.status == NADJENA
    assert r.godina == 2023 and r.vrijednost == 30.0
    assert r.uzor.iso3 == "BBB"
    assert r.uzor.godina_nivoa == 2015
    assert r.uzor.godina_kasnije == 2023
    assert r.uzor.napredak == 8.0
    assert [u.iso3 for u in r.ostali] == ["CCC"]


def test_manje_je_bolje():
    # CO₂: A danas 5 t; B je sa 9 t pala na 5 t 2010, pa na 3 t 2018
    serije = {
        "AAA": [(2022, 5.0)],
        "BBB": [(2005, 9.0), (2008, 6.0), (2010, 5.0), (2014, 4.0), (2018, 3.0), (2022, 2.5)],
    }
    r = vremenska_masina(serije, "AAA", vece_je_bolje=False)
    assert r.status == NADJENA
    assert r.uzor.godina_nivoa == 2010
    assert r.uzor.godina_kasnije == 2018  # 2022 je 12 godina kasnije, preko granice od 10
    assert r.uzor.napredak == 2.0


def test_uvijek_bolja_nije_uzor():
    # BBB je od početka podataka iznad nivoa: ne zna se kad ga je dostigla
    serije = {"AAA": [(2023, 30.0)], "BBB": prava(2005, 2023, 50.0, 0.5)}
    r = vremenska_masina(serije, "AAA", vece_je_bolje=True)
    assert r.status == NEMA_UZORA


def test_premalo_godina_posle():
    # BBB je nivo dostigla 2020, a podaci idu do 2023: manje od 5 godina posle
    serije = {"AAA": [(2023, 30.0)], "BBB": prava(2010, 2023, 20.0, 1.0)}
    assert vremenska_masina(serije, "AAA", vece_je_bolje=True).status == NEMA_UZORA


def test_najbolja():
    serije = {"AAA": [(2023, 80.0)], "BBB": prava(2005, 2023, 20.0, 1.0), "CCC": [(2023, 60.0)]}
    r = vremenska_masina(serije, "AAA", vece_je_bolje=True)
    assert r.status == NAJBOLJA


def test_nivo_dostignut_prije_2000_se_ne_racuna():
    serije = {"AAA": [(2023, 30.0)], "BBB": [(1995, 20.0), (1998, 31.0)] + prava(2000, 2023, 32.0, 0.1)}
    assert vremenska_masina(serije, "AAA", vece_je_bolje=True).status == NEMA_UZORA


def test_nema_podatka():
    assert vremenska_masina({"BBB": [(2020, 1.0)]}, "AAA", vece_je_bolje=True).status == NEMA_PODATKA


def test_uzor_koji_je_nivo_presao_skokom_nije_na_nivou():
    # Crna Gora 4,11 t (manje je bolje); uzor: 5,0 t (2014) pa 3,82 t (2015): razlika 7 % -> „prešla", ne „na nivou"
    serije = {
        "MNE": [(2023, 4.11)],
        "MLT": [(2010, 5.2), (2014, 5.0), (2015, 3.82), (2020, 3.0)],
    }
    vm = vremenska_masina(serije, "MNE", vece_je_bolje=False)
    assert vm.status == NADJENA and vm.uzor.godina_nivoa == 2015
    assert not vm.uzor.na_nivou
    assert (vm.uzor.godina_prije, vm.uzor.vrijednost_prije) == (2014, 5.0)


def test_uzor_blizu_nivoa_je_na_nivou():
    serije = {"MNE": [(2023, 4.11)], "MLT": [(2010, 5.2), (2014, 4.3), (2015, 4.05), (2020, 3.0)]}
    vm = vremenska_masina(serije, "MNE", vece_je_bolje=False)
    assert vm.uzor.na_nivou  # 4,05 naspram 4,11: 1,5 %
