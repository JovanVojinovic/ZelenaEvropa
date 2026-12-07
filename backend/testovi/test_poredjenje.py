from app.servisi.poredjenje import (
    odstupanje_od_eu, posljednje_vrijednosti, rangiraj, vrijednost_za_godinu,
)


def test_posljednje_vrijednosti_uzima_najnoviju_godinu():
    redovi = [("MNE", 2020, 5.0), ("MNE", 2022, 4.0), ("SRB", 2019, 6.0)]
    r = posljednje_vrijednosti(redovi)
    assert (r["MNE"].godina, r["MNE"].vrijednost) == (2022, 4.0)
    assert r["SRB"].godina == 2019


def test_rang_kad_je_manje_bolje():
    assert rangiraj({"A": 3.0, "B": 1.0, "C": 2.0}, vece_je_bolje=False) == {"B": 1, "C": 2, "A": 3}


def test_rang_kad_je_vece_bolje_i_jednake_vrijednosti():
    assert rangiraj({"A": 50.0, "B": 50.0, "C": 10.0}, vece_je_bolje=True) == {"A": 1, "B": 1, "C": 3}


def test_vrijednost_za_godinu_uzima_raniju_ako_nema_tacne():
    serija = {2018: 1.0, 2020: 2.0}
    assert vrijednost_za_godinu(serija, 2020).vrijednost == 2.0
    assert vrijednost_za_godinu(serija, 2023).godina == 2020
    assert vrijednost_za_godinu(serija, 2010).godina == 2018
    assert vrijednost_za_godinu({}, 2020) is None


def test_odstupanje_iznad_prosjeka_je_lose_za_co2():
    r = odstupanje_od_eu(6.0, 5.0, vece_je_bolje=False)
    assert r == {"razlika_posto": 20.0, "iznad_prosjeka": True, "bolje_od_prosjeka": False}


def test_odstupanje_iznad_prosjeka_je_dobro_za_oie():
    r = odstupanje_od_eu(30.0, 25.0, vece_je_bolje=True)
    assert r["bolje_od_prosjeka"] is True
    assert r["razlika_posto"] == 20.0
