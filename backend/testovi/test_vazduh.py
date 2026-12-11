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


# ---------- Koji zagađivač određuje indeks (E20) ----------

def test_glavni_zagadjivac_je_najveci_podindeks():
    from app.servisi.vazduh import glavni_zagadjivac
    # Pariz 11. 12. 2026. u 12 h (CAMS): indeks 51 određuje NO₂, ne PM2.5
    assert glavni_zagadjivac({"pm2_5": 24, "pm10": 15, "no2": 51, "o3": 5, "so2": 3}) == "no2"
    assert glavni_zagadjivac({"pm2_5": 40, "pm10": 22, "no2": 10, "o3": None, "so2": 1}) == "pm2_5"
    # jednaki podindeksi: prednost po redu (PM2.5 prije NO₂)
    assert glavni_zagadjivac({"pm2_5": 30, "no2": 30}) == "pm2_5"
    assert glavni_zagadjivac({"pm2_5": None, "no2": None}) is None


def test_open_meteo_odgovor_sa_podindeksima():
    from app.preuzimanje.openmeteo import parsiraj_odgovor
    podaci = {"hourly": {
        "time": ["2026-12-11T12:00", "2026-12-11T13:00"],
        "european_aqi": [51, None], "pm2_5": [6.9, None], "pm10": [9.0, None],
        "european_aqi_pm2_5": [24, None], "european_aqi_pm10": [15, None],
        "european_aqi_nitrogen_dioxide": [51, None], "european_aqi_ozone": [5, None],
        "european_aqi_sulphur_dioxide": [3, None],
    }}
    sati = parsiraj_odgovor(podaci)
    assert sati[0].glavni_zagadjivac == "no2"
    assert sati[1].glavni_zagadjivac is None  # bez indeksa nema ni glavnog zagađivača
    # odgovor bez podindeksa (stari format): radi, glavni zagađivač nepoznat
    bez = parsiraj_odgovor({"hourly": {"time": ["2026-12-11T12:00"], "european_aqi": [30], "pm2_5": [10.0],
                                       "pm10": [12.0]}})
    assert bez[0].european_aqi == 30 and bez[0].glavni_zagadjivac is None
