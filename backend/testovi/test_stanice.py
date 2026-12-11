"""Mjerenja stanica (WAQI): preračun US AQI -> PM2.5 µg/m³ -> evropski indeks, granica svježine (4 h),
prosjek 24 h, čitanje WAQI odgovora i povratak na model kad stanica ne radi ili nema tokena.

Ne zove eksterne API-je i ne dira lokalnu bazu (SQLite u memoriji). Brojevi u testovima su probni.
"""
from datetime import datetime, timedelta, timezone

import pytest
import requests
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import config
from app import osvjezavanje as o
from app.api import moj_dan
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import Grad, VazduhPoSatu, VazduhRitam, VazduhStanica
from app.preuzimanje import waqi
from app.referentni_podaci import sinhronizuj_referentne_tabele, ucitaj_gradove_iz_csv
from app.servisi.vazduh import (
    SVJEZE_MJERENJE, izracunaj_ritam, mala_razlika_ritma, opis_perioda, pm25_u_indeks, prozor_ritma,
    sezona_za_mjesec, stanje_stanice, us_aqi_u_pm25,
)
from app.vrijeme import granice_dana, lokalni_dan, pocetak_sata, sada_utc, zona

SADA = datetime(2026, 12, 11, 15, 30, tzinfo=timezone.utc)
SAT = timedelta(hours=1)


# ---------- US AQI -> µg/m³ (EPA) ----------

def test_epa_2024_granice_pojaseva():
    assert us_aqi_u_pm25(0) == 0.0
    assert us_aqi_u_pm25(50) == 9.0  # kraj „Good" po tabeli iz 2024 (ranije 12,0)
    assert us_aqi_u_pm25(51) == 9.1
    assert us_aqi_u_pm25(100) == 35.4
    assert us_aqi_u_pm25(150) == 55.4
    assert us_aqi_u_pm25(200) == 125.4
    assert us_aqi_u_pm25(300) == 225.4
    assert us_aqi_u_pm25(500) == 325.4


def test_epa_2012_se_razlikuje_samo_tamo_gdje_je_epa_mijenjala_granice():
    assert us_aqi_u_pm25(50, "2012") == 12.0
    assert us_aqi_u_pm25(200, "2012") == 150.4
    assert us_aqi_u_pm25(125, "2012") == us_aqi_u_pm25(125, "2024")  # 101–150 isto u obje tabele
    # Bijelo Polje 11. 12. (US AQI 178): 94,0 µg/m³ po 2024, 107,8 po 2012
    assert us_aqi_u_pm25(178) == 94.0
    assert us_aqi_u_pm25(178, "2012") == 107.8


def test_epa_linearno_unutar_pojasa_i_nepoznata_tabela():
    # 51–100 -> 9,1–35,4: AQI 86 = 9,1 + 35/49 * 26,3
    assert us_aqi_u_pm25(86) == round(9.1 + 35 / 49 * 26.3, 1)
    assert us_aqi_u_pm25(86, "1999") == us_aqi_u_pm25(86)  # nepoznata tabela -> podrazumijevana (2024)


def test_epa_van_tabele():
    assert us_aqi_u_pm25(None) is None
    assert us_aqi_u_pm25(-1) is None
    assert us_aqi_u_pm25(600) > us_aqi_u_pm25(500)  # iznad 500 nastavlja nagibom posljednjeg pojasa


# ---------- µg/m³ -> evropski indeks (granice kao Open-Meteo european_aqi_pm2_5) ----------

def test_eea_granice_pojaseva():
    for c, indeks in [(0, 0), (5, 20), (15, 40), (50, 60), (90, 80), (140, 100)]:
        assert pm25_u_indeks(c) == indeks


def test_eea_isti_rezultat_kao_open_meteo():
    # parovi (satni PM2.5, european_aqi_pm2_5) iz Open-Meteo odgovora od 11. 12. 2026. (Open-Meteo zaokružuje)
    for c, om in [(13.9, 38), (9.1, 28), (35.2, 52), (62.5, 66), (176.1, 114), (158.1, 107)]:
        assert abs(pm25_u_indeks(c) - om) <= 0.5


def test_eea_iznad_140_nagib_04():
    assert pm25_u_indeks(333) == round(100 + (333 - 140) * 0.4, 1)
    assert pm25_u_indeks(None) is None and pm25_u_indeks(-3) is None


def test_lanac_us_aqi_u_indeks():
    # Bar (US AQI 21) je „Prihvatljiv" i po modelu i po stanici; Bijelo Polje (178) je „Veoma loš"
    assert 15 <= pm25_u_indeks(us_aqi_u_pm25(21)) < 20
    assert 80 <= pm25_u_indeks(us_aqi_u_pm25(178)) < 100


# ---------- svježina i prosjek ----------

def niz(sati_unazad, pm25=20.0, od=SADA - timedelta(hours=2.5)):
    """Mjerenja svaki sat unazad od `od`: (vrijeme, pm2_5, us_aqi)."""
    return [(od - k * SAT, pm25, 60.0) for k in range(sati_unazad)]


def test_svjeze_mjerenje_se_koristi():
    st = stanje_stanice(niz(1), SADA)
    assert st is not None and st.starost_h == 2.5 and st.indeks == pm25_u_indeks(20.0)


def test_granica_svjezine_je_4_sata():
    assert SVJEZE_MJERENJE == timedelta(hours=4)
    assert stanje_stanice(niz(1, od=SADA - timedelta(hours=4)), SADA) is not None
    assert stanje_stanice(niz(1, od=SADA - timedelta(hours=4, minutes=1)), SADA) is None
    assert stanje_stanice([], SADA) is None


def test_indeks_je_iz_posljednjeg_sata_ne_iz_prosjeka():
    mjerenja = niz(24, pm25=10.0)
    mjerenja[0] = (mjerenja[0][0], 333.0, 400.0)
    st = stanje_stanice(mjerenja, SADA)
    assert st.pm2_5 == 333.0 and st.indeks == pm25_u_indeks(333.0)
    assert st.prosjek_24h == round((333 + 23 * 10) / 24, 1)


def test_prosjek_24h_tek_od_18_sati():
    assert stanje_stanice(niz(17), SADA).prosjek_24h is None
    st = stanje_stanice(niz(18), SADA)
    assert st.prosjek_24h == 20.0 and st.sati_u_prosjeku == 18
    # sat stariji od 24 h se ne broji
    assert stanje_stanice(niz(30), SADA).sati_u_prosjeku == 24


def test_mjerenje_iz_buducnosti_se_ne_uzima():
    buduce = [(SADA + timedelta(hours=2), 500.0, 450.0)]
    st = stanje_stanice(buduce + niz(1), SADA)
    assert st.pm2_5 == 20.0


# ---------- WAQI odgovor ----------

def odgovor_waqi(pm25=86, aqi=86, iso="2026-12-11T14:00:00+01:00"):
    return {"status": "ok", "data": {"aqi": aqi, "city": {"name": "Pljevlja, Montenegro"},
                                     "iaqi": {"pm25": {"v": pm25}, "o3": {"v": 17}},
                                     "time": {"s": "2026-12-11 14:00:00", "tz": "+01:00", "iso": iso}}}


def test_waqi_cita_iaqi_pm25_ne_ukupni_indeks_i_vrijeme_u_utc():
    m = waqi.parsiraj_odgovor(odgovor_waqi(pm25=21, aqi=17), "12634")
    assert m.us_aqi_pm2_5 == 21.0  # ukupni indeks 17 (ozon) se ne koristi
    assert m.vrijeme == datetime(2026, 12, 11, 13, 0, tzinfo=timezone.utc)
    assert m.stanica_id == "12634"


def test_waqi_bez_pm25_vraca_none():
    podaci = odgovor_waqi()
    del podaci["data"]["iaqi"]["pm25"]
    assert waqi.parsiraj_odgovor(podaci, "1") is None
    assert waqi.parsiraj_odgovor(odgovor_waqi(pm25="-"), "1") is None


def test_waqi_greska_statusa():
    with pytest.raises(waqi.GreskaWaqi):
        waqi.parsiraj_odgovor({"status": "error", "data": "Invalid key"}, "1")


def test_waqi_bez_tokena_i_token_nikad_u_poruci(monkeypatch):
    with pytest.raises(waqi.GreskaWaqi, match="nema WAQI_TOKEN"):
        waqi.preuzmi_stanicu("1", "")

    def pada(url, params, timeout):
        raise requests.ConnectionError(f"Max retries exceeded with url: /feed/@1/?token={params['token']}")
    monkeypatch.setattr(waqi.requests, "get", pada)
    with pytest.raises(waqi.GreskaWaqi) as greska:
        waqi.preuzmi_stanicu("1", "tajni-token-123")
    assert "tajni-token-123" not in str(greska.value)


# ---------- osvježavanje: tihi povratak na model ----------

@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        s.add(Grad(iso3="MNE", naziv="Pljevlja", lat=43.36, lon=19.36, glavni_grad=False, izvor="test",
                   waqi_stanica="12631", stanica="Pljevlja"))
        s.add(Grad(iso3="MNE", naziv="Bar", lat=42.09, lon=19.10, glavni_grad=False, izvor="test",
                   waqi_stanica="12634", stanica="Bar"))
        s.add(Grad(iso3="MNE", naziv="Herceg Novi", lat=42.45, lon=18.54, glavni_grad=False, izvor="test"))
        s.commit()
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    # memorija posljednjih mjerenja i spisak stanica su na nivou procesa: svaki test počinje prazan
    monkeypatch.setattr(o, "_posljednje_mjerenje", {})
    monkeypatch.setattr(o, "_stanice", None)
    return Sesija


def mjerenje(uid, us_aqi=86.0, vrijeme=datetime(2026, 12, 11, 13, tzinfo=timezone.utc)):
    return waqi.MjerenjeStanice(stanica_id=uid, naziv=uid, vrijeme=vrijeme, us_aqi_pm2_5=us_aqi)


def broj_mjerenja(Sesija):
    with Sesija() as s:
        return s.scalar(select(func.count()).select_from(VazduhStanica))


def test_bez_tokena_stanice_se_preskacu_bez_greske(baza, monkeypatch):
    monkeypatch.setattr(config, "WAQI_TOKEN", "")
    assert o.osvjezi_stanice(SADA) == "preskočeno (nema WAQI_TOKEN)"
    assert broj_mjerenja(baza) == 0


def test_stanica_koja_ne_radi_ne_zaustavlja_ostale(baza):
    def preuzmi(uid, token):
        if uid == "12631":
            raise waqi.GreskaWaqi("stanica 12631: HTTP 503")
        return mjerenje(uid, us_aqi=21.0)
    izvjestaj = o.osvjezi_stanice(SADA, preuzmi=preuzmi)
    assert "novih mjerenja 1" in izvjestaj and "HTTP 503" in izvjestaj
    with baza() as s:
        red = s.scalars(select(VazduhStanica)).one()
    # samo uparene stanice (Herceg Novi nema stanicu); vrijednost preračunata po EPA 2024
    assert (red.grad, red.izvor, red.pm2_5) == ("Bar", "stanica", us_aqi_u_pm25(21.0))


def test_kad_waqi_potpuno_padne_osvjezavanje_ne_baca_gresku(baza):
    def pada(uid, token):
        raise RuntimeError("neočekivano")
    assert "greške (2)" in o.osvjezi_stanice(SADA, preuzmi=pada)
    assert broj_mjerenja(baza) == 0


def test_isto_mjerenje_se_ne_upisuje_dvaput(baza):
    o.osvjezi_stanice(SADA, preuzmi=lambda uid, token: mjerenje(uid))
    o.osvjezi_stanice(SADA + timedelta(hours=1), preuzmi=lambda uid, token: mjerenje(uid))
    assert broj_mjerenja(baza) == 2  # 2 stanice, isto vrijeme mjerenja


def test_isto_mjerenje_kroz_vise_osvjezavanja_na_20_minuta(baza):
    # Agencija objavi jedno mjerenje na sat; mi pitamo svakih 20 min: 3 poziva -> 1 red po stanici
    for k in range(3):
        o.osvjezi_stanice(SADA + timedelta(minutes=20 * k), preuzmi=lambda uid, token: mjerenje(uid))
    assert broj_mjerenja(baza) == 2
    # novo mjerenje (sljedeći sat) se dopisuje
    o.osvjezi_stanice(SADA + timedelta(hours=1), preuzmi=lambda uid, token: mjerenje(
        uid, vrijeme=datetime(2026, 12, 11, 14, tzinfo=timezone.utc)))
    assert broj_mjerenja(baza) == 4


def test_isto_mjerenje_ne_budi_bazu(baza, monkeypatch):
    o.osvjezi_stanice(SADA, preuzmi=lambda uid, token: mjerenje(uid))
    otvorene = []
    monkeypatch.setattr(o, "SesijaLokalna", lambda: otvorene.append(1) or pytest.fail("baza se ne smije dirati"))
    izvjestaj = o.osvjezi_stanice(SADA + timedelta(minutes=20), preuzmi=lambda uid, token: mjerenje(uid))
    assert "baza nije dirana" in izvjestaj and not otvorene


def test_novo_mjerenje_budi_bazu_samo_za_tu_stanicu(baza):
    o.osvjezi_stanice(SADA, preuzmi=lambda uid, token: mjerenje(uid))
    novo = datetime(2026, 12, 11, 14, tzinfo=timezone.utc)
    izvjestaj = o.osvjezi_stanice(SADA + timedelta(minutes=40), preuzmi=lambda uid, token: mjerenje(
        uid, vrijeme=novo if uid == "12631" else datetime(2026, 12, 11, 13, tzinfo=timezone.utc)))
    assert "novih mjerenja 1" in izvjestaj and broj_mjerenja(baza) == 3


def test_mjerenja_stanica_se_ne_brisu_posle_10_dana(baza):
    staro = SADA - timedelta(days=60)
    with baza() as s:
        s.add(VazduhStanica(iso3="MNE", grad="Bar", stanica_id="12634", vrijeme=staro, us_aqi_pm2_5=21.0,
                            pm2_5=3.8, izvor="stanica", preuzeto=staro))
        s.commit()
    o.osvjezi_stanice(SADA, preuzmi=lambda uid, token: mjerenje(uid))
    assert broj_mjerenja(baza) == 3


def test_dva_osvjezavanja_stanica_ne_rade_istovremeno(baza):
    with o._brava_stanica:
        assert o.osvjezi_stanice(SADA, preuzmi=lambda uid, token: pytest.fail("ne smije preuzimati")) \
            == "osvježavanje stanica već radi"


def test_greska_modela_ne_zaustavlja_stanice(baza, monkeypatch):
    def pada(koordinate, prosli_dani=1, dani_prognoze=2):
        raise RuntimeError("Open-Meteo ne radi")
    monkeypatch.setattr(o.openmeteo, "preuzmi_vazduh", pada)
    monkeypatch.setattr(o, "osvjezi_stanice", lambda sada: "2 stanice, novih mjerenja 2")
    izvjestaj = o.osvjezi_vazduh()
    assert "Open-Meteo ne radi" in izvjestaj and "novih mjerenja 2" in izvjestaj


# ---------- „Moj dan": stanica ili model ----------

def test_gradovi_csv_upareni_samo_rucno_navedene_stanice():
    sa_stanicom = {g["naziv"]: g["waqi_stanica"] for g in ucitaj_gradove_iz_csv() if g["waqi_stanica"]}
    assert sa_stanicom == {"Podgorica": "12630", "Nikšić": "12632", "Pljevlja": "12631",
                           "Bijelo Polje": "12633", "Bar": "12634"}


@pytest.fixture
def klijent(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    sat = pocetak_sata(sada_utc())
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)
        # model za Pljevlja, Bar i Herceg Novi: indeks 30 („Prihvatljiv") za 12 sati oko sadašnjeg
        for grad in ("Pljevlja", "Bar", "Herceg Novi"):
            for k in range(-6, 6):
                s.add(VazduhPoSatu(iso3="MNE", grad=grad, vrijeme=sat + k * SAT, european_aqi=30.0, pm2_5=10.0,
                                   pm10=12.0, glavni_zagadjivac="pm2_5"))
        # Pljevlja: svježe mjerenje (prije 2,5 h), 333 µg/m³; Bar: posljednje mjerenje prije 5 h (nije svježe)
        sada = sada_utc()
        s.add(VazduhStanica(iso3="MNE", grad="Pljevlja", stanica_id="12631", vrijeme=sada - timedelta(hours=2.5),
                            us_aqi_pm2_5=400.0, pm2_5=333.0, izvor="stanica", preuzeto=sada))
        s.add(VazduhStanica(iso3="MNE", grad="Bar", stanica_id="12634", vrijeme=sada - timedelta(hours=5),
                            us_aqi_pm2_5=21.0, pm2_5=3.8, izvor="stanica", preuzeto=sada))
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s

    monkeypatch.setattr(moj_dan, "pokreni_ako_zastarjelo", lambda s: None)
    app.dependency_overrides[daj_sesiju] = sesija
    yield TestClient(app)
    app.dependency_overrides.clear()


def vazduh(klijent, grad):
    odgovor = klijent.get(f"/api/moj-dan?drzava=MNE&grad={grad}")
    assert odgovor.status_code == 200
    return odgovor.json()["vazduh"]


def test_moj_dan_svjeze_mjerenje_stanice(klijent):
    v = vazduh(klijent, "Pljevlja")
    assert v["izvor_sada"] == "stanica" and v["ima_stanicu"]
    st = v["stanica"]
    assert st["pm2_5"] == 333.0 and st["european_aqi"] == pm25_u_indeks(333.0)
    assert st["naziv_kategorije"] == "Izuzetno loš" and 2 <= st["starost_h"] <= 3
    assert "Agencija za zaštitu životne sredine CG" in st["izvor"] and "WAQI" in st["izvor"]
    # savjet prati kategoriju stanice, ne modela (model kaže „Prihvatljiv")
    assert v["savjet"]["naziv"] == "Izuzetno loš" and v["sada"]["naziv_kategorije"] == "Prihvatljiv"
    # najbolji vazduh: samo vremenski prozor iz modela, uz napomenu
    assert v["najbolji_samo_prozor"] and "prognozi modela" in v["napomena_najboljeg"]


def test_moj_dan_staro_mjerenje_vraca_model(klijent):
    v = vazduh(klijent, "Bar")
    assert v["izvor_sada"] == "model" and v["stanica"] is None and v["ima_stanicu"]
    assert v["savjet"]["naziv"] == "Prihvatljiv" and not v["najbolji_samo_prozor"]


def test_moj_dan_grad_bez_stanice_model_sa_napomenom_o_kotlinama(klijent):
    v = vazduh(klijent, "Herceg Novi")
    assert v["izvor_sada"] == "model" and not v["ima_stanicu"] and v["stanica"] is None
    assert "kotlinama" in v["napomena"]


# ---------- dnevni ritam (EEA, medijana po satu) ----------

TZ = zona("Europe/Podgorica")


def sati_ritma(od: datetime, dana: int, vrijednost_za_sat) -> list[tuple[datetime, float]]:
    """Satna mjerenja (UTC) za `dana` dana od `od`; vrijednost zavisi od lokalnog sata."""
    return [(od + k * SAT, vrijednost_za_sat((od + k * SAT).astimezone(TZ).hour)) for k in range(dana * 24)]


def test_sezone():
    assert [sezona_za_mjesec(m) for m in (11, 12, 1, 2)] == ["zima"] * 4
    assert [sezona_za_mjesec(m) for m in (6, 7, 8)] == ["ljeto"] * 3
    assert sezona_za_mjesec(4) is None and sezona_za_mjesec(10) is None


def test_opis_perioda():
    assert opis_perioda([(2026, 1), (2026, 2), (2026, 11)]) == "jan–feb i nov 2026"
    assert opis_perioda([(2026, 6), (2026, 7), (2026, 8)]) == "jun–avg 2026"
    assert opis_perioda([(2025, 12), (2026, 1), (2026, 2)]) == "dec 2025 – feb 2026"


def test_ritam_medijana_po_lokalnom_satu():
    # januar: zagađenje 60 uveče (20–22 h), 10 ostalo vrijeme (lokalno vrijeme, UTC+1)
    mjerenja = sati_ritma(datetime(2026, 1, 1, tzinfo=timezone.utc), 31, lambda h: 60.0 if 20 <= h <= 22 else 10.0)
    r = izracunaj_ritam(mjerenja, TZ)["zima"]
    assert r.medijane[21] == 60.0 and r.medijane[13] == 10.0
    assert r.broj_sati[21] == 31 and r.opis_perioda == "jan 2026"
    assert prozor_ritma(r.medijane, najbolji=False) == (20, 23)


def test_mjesec_sa_manje_od_7_dana_ne_ulazi_u_ritam():
    jan = sati_ritma(datetime(2026, 1, 1, tzinfo=timezone.utc), 31, lambda h: 10.0)
    dec = sati_ritma(datetime(2026, 12, 1, tzinfo=timezone.utc), 2, lambda h: 500.0)  # 48 sati
    r = izracunaj_ritam(jan + dec, TZ)["zima"]
    assert r.opis_perioda == "jan 2026" and max(r.medijane.values()) == 10.0
    assert "ljeto" not in izracunaj_ritam(jan, TZ)


def test_najbolji_prozor_trazi_se_u_svim_satima_i_nocu():
    medijane = {s: 30.0 for s in range(24)}
    for s in (3, 4, 5):
        medijane[s] = 5.0
    assert prozor_ritma(medijane) == (3, 6)  # noću je u redu
    medijane = {s: 30.0 for s in range(24)}
    medijane[22] = medijane[23] = medijane[21] = 1.0
    assert prozor_ritma(medijane) == (21, 24)  # posljednji prozor dana, do ponoći
    assert prozor_ritma({s: 10.0 for s in range(24)}) == (0, 3)  # jednako: raniji
    assert prozor_ritma({s: 10.0 for s in range(23)}) is None  # fali sat


def test_mala_razlika_ritma():
    assert mala_razlika_ritma({s: 8.0 + (s % 3) for s in range(24)})  # ljeto: 8–10 µg/m³
    assert not mala_razlika_ritma({s: 14.0 if s < 18 else 62.0 for s in range(24)})  # zima u kotlini


def test_moj_dan_prikazuje_ritam_tekuce_sezone(klijent):
    sezona = sezona_za_mjesec(lokalni_dan(sada_utc(), TZ).month)
    if sezona is None:
        pytest.skip("prelazni mjesec: ritam se ne prikazuje")
    from app.main import app as aplikacija
    sesija = next(aplikacija.dependency_overrides[daj_sesiju]())
    for sat in range(24):
        sesija.add(VazduhRitam(iso3="MNE", grad="Pljevlja", sezona=sezona, sat=sat,
                               medijana_pm2_5=62.0 if sat >= 20 else 14.0 if 12 <= sat < 16 else 30.0, broj_sati=80,
                               period_od=SADA, period_do=SADA, opis_perioda="jan–feb i nov 2026", stanica="ME0001A",
                               izvor="EEA (test)"))
    sesija.commit()
    r = vazduh(klijent, "Pljevlja")["ritam"]
    assert (r["najbolji_od"], r["najbolji_do"], r["najgori_od"], r["najgori_do"]) == (12, 15, 20, 23)
    assert not r["mala_razlika"] and len(r["sati"]) == 24
    # svaki sat ima kategoriju (boja stubića) i vrijeme danas, kao sati modela na grafiku
    s22 = r["sati"][22]
    assert s22["kategorija"] == 4 and s22["naziv_kategorije"] == "Loš"  # 62 µg/m³ -> indeks 64,8
    vrijeme = datetime.fromisoformat(s22["vrijeme"].replace("Z", "+00:00")).astimezone(TZ)
    assert vrijeme.hour == 22 and vrijeme.date() == lokalni_dan(sada_utc(), TZ)
    assert "Neprovjereni podaci" in r["napomena"] and "jan–feb i nov 2026" in r["napomena"]
    assert vazduh(klijent, "Herceg Novi")["ritam"] is None
    # uz ritam se prozor iz modela ne prikazuje, pa ni napomena o njemu
    assert vazduh(klijent, "Pljevlja")["napomena_najboljeg"] is None


def test_moj_dan_daje_samo_danasnja_mjerenja_stanice(klijent):
    from app.main import app as aplikacija
    sada = sada_utc()
    ponoc, _ = granice_dana(lokalni_dan(sada, TZ), TZ)
    sesija = next(aplikacija.dependency_overrides[daj_sesiju]())
    sesija.add(VazduhStanica(iso3="MNE", grad="Pljevlja", stanica_id="12631", vrijeme=ponoc - SAT,
                             us_aqi_pm2_5=150.0, pm2_5=55.0, izvor="stanica", preuzeto=sada))  # juče
    sesija.add(VazduhStanica(iso3="MNE", grad="Pljevlja", stanica_id="12631", vrijeme=ponoc,
                             us_aqi_pm2_5=100.0, pm2_5=35.0, izvor="stanica", preuzeto=sada))  # danas u ponoć
    sesija.commit()
    m = vazduh(klijent, "Pljevlja")["mjerenja_danas"]
    vremena = [datetime.fromisoformat(x["vrijeme"].replace("Z", "+00:00")) for x in m]
    assert ponoc in vremena and ponoc - SAT not in vremena
    assert all(ponoc <= v <= sada for v in vremena)
    prvo = m[vremena.index(ponoc)]
    assert prvo["pm2_5"] == 35.0 and prvo["european_aqi"] == pm25_u_indeks(35.0)
    assert vazduh(klijent, "Herceg Novi")["mjerenja_danas"] == []
