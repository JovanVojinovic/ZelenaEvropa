"""Režim „Sada" (GET /api/sada/mapa i /api/sada/drzava/{iso3}) na probnoj bazi u memoriji.

Probni podaci (samo za test): 21 članica EU ima proizvodnju do prije 3 sata, Njemačka do prije 2 sata
(za taj sat nema prosjeka EU), Francuska do prije 5 sati, Crna Gora do prije 26 sati.
"""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import moj_dan, sada
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import Osvjezavanje, StrujaPreuzimanje, StrujaProizvodnja
from app.referentni_podaci import sinhronizuj_referentne_tabele
from app.vrijeme import pocetak_sata, sada_utc

CLANICE = ['AUT', 'BEL', 'BGR', 'HRV', 'CYP', 'CZE', 'EST', 'FIN', 'GRC', 'HUN', 'IRL', 'ITA', 'LVA', 'LTU', 'LUX',
           'NLD', 'POL', 'PRT', 'ROU', 'SVK', 'SVN']
SAT = pocetak_sata(sada_utc())
PREUZETO_FRA = SAT - timedelta(minutes=10)
POSLJEDNJI = {**{iso3: 3 for iso3 in CLANICE}, "DEU": 2, "FRA": 5, "MNE": 26,
              "GBR": 8, "DNK": 8, "XKX": 3}  # prije koliko sati (GBR: NESO, DNK: Energinet)


def redovi(iso3, prije):
    """Proizvodnja od prije 30 sati do posljednjeg sata; udio hidro raste iz sata u sat, da se prosjeci EU
    razlikuju po satima."""
    for k in range(30, prije - 1, -1):
        t = SAT - timedelta(hours=k)
        yield StrujaProizvodnja(iso3=iso3, vrijeme=t, izvor_energije="B12", mw=100.0 + 10 * (30 - k))
        yield StrujaProizvodnja(iso3=iso3, vrijeme=t, izvor_energije="B02", mw=500.0)


@pytest.fixture
def klijent(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)
        for iso3, prije in POSLJEDNJI.items():
            s.add_all(redovi(iso3, prije))
        # posljednji „uspjeh" je star (osvježavanje se upisuje tek na kraju), a Francuska je preuzeta prije 10 min
        s.add(Osvjezavanje(izvor="struja", posljednji_pokusaj=SAT - timedelta(hours=10),
                           posljednji_uspjeh=SAT - timedelta(hours=10), poruka=""))
        s.add(StrujaPreuzimanje(iso3="FRA", preuzeto=PREUZETO_FRA))
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s

    # bez osvježavanja u pozadini (ne zovemo eksterne API-je u testu)
    monkeypatch.setattr(sada, "pokreni_ako_zastarjelo", lambda s: None)
    monkeypatch.setattr(moj_dan, "pokreni_ako_zastarjelo", lambda s: None)
    app.dependency_overrides[daj_sesiju] = sesija
    yield TestClient(app)
    app.dependency_overrides.clear()


def iso(prije):
    return (SAT - timedelta(hours=prije)).isoformat().replace("+00:00", "Z")


def test_mapa_poredi_svaku_drzavu_sa_prosjekom_eu_iz_njenog_sata(klijent):
    d = klijent.get("/api/sada/mapa?pokazatelj=intenzitet").json()
    v = {x["iso3"]: x for x in d["vrijednosti"]}
    # legenda: najnoviji sat sa prosjekom EU
    assert d["prosjek_eu"]["vrijeme"] == iso(3)
    # Francuska: prosjek iz istog sata (prije 5 h), ne najnoviji
    assert v["FRA"]["vrijeme"] == iso(5)
    assert v["FRA"]["prosjek_eu"]["vrijeme"] == iso(5) and v["FRA"]["prosjek_eu"]["isti_sat"]
    assert v["FRA"]["prosjek_eu"]["intenzitet"] != d["prosjek_eu"]["intenzitet"]
    # Crna Gora (kasni ~1 dan): prosjek iz njenog sata
    assert v["MNE"]["prosjek_eu"]["vrijeme"] == iso(26) and v["MNE"]["prosjek_eu"]["isti_sat"]
    # Njemačka: za njen sat nema prosjeka (samo jedna članica), pa najbliži, uz oznaku
    assert v["DEU"]["vrijeme"] == iso(2)
    assert v["DEU"]["prosjek_eu"]["vrijeme"] == iso(3) and not v["DEU"]["prosjek_eu"]["isti_sat"]


def test_panel_drzave_poredi_sa_prosjekom_eu_iz_njenog_sata(klijent):
    d = klijent.get("/api/sada/drzava/FRA").json()
    assert d["struja"]["posljednji_sat"]["vrijeme"] == iso(5)
    assert d["struja"]["prosjek_eu"]["vrijeme"] == iso(5) and d["struja"]["prosjek_eu"]["isti_sat"]


def test_vrijeme_azuriranja_je_posljednje_preuzimanje_ne_stari_uspjeh(klijent):
    d = klijent.get("/api/sada/mapa?pokazatelj=oie").json()
    assert d["azurirano"]["struja"] == PREUZETO_FRA.isoformat().replace("+00:00", "Z")


def test_panel_pokazuje_kad_je_preuzeta_bas_ta_drzava(klijent):
    assert klijent.get("/api/sada/drzava/FRA").json()["struja"]["preuzeto"] == PREUZETO_FRA.isoformat().replace("+00:00", "Z")
    # za državu bez zapisa (stari podaci): nema vremena, frontend tada pokazuje opšte vrijeme ažuriranja
    assert klijent.get("/api/sada/drzava/AUT").json()["struja"]["preuzeto"] is None


def test_stariji_podatak_tek_kad_je_sat_zavrsen_prije_vise_od_3_sata(klijent):
    v = {x["iso3"]: x for x in klijent.get("/api/sada/mapa?pokazatelj=oie").json()["vrijednosti"]}
    # sat koji je počeo prije 3 h završio se prije 2 h: uobičajeno kašnjenje izvora, bez oznake
    assert not v["AUT"]["stariji_podatak"] and not v["DEU"]["stariji_podatak"]
    # završen prije 4 h (Francuska) i prije 25 h (Crna Gora): stariji podatak
    assert v["FRA"]["stariji_podatak"] and v["MNE"]["stariji_podatak"]


def test_panel_za_podatak_stariji_od_dana(klijent):
    mne = klijent.get("/api/sada/drzava/MNE").json()["struja"]
    assert mne["stariji_podatak"] and mne["stariji_od_dana"] and mne["napomena_starijeg_podatka"]
    fra = klijent.get("/api/sada/drzava/FRA").json()["struja"]
    assert fra["stariji_podatak"] and not fra["stariji_od_dana"]
    aut = klijent.get("/api/sada/drzava/AUT").json()["struja"]
    assert not aut["stariji_podatak"] and not aut["stariji_od_dana"] and aut["napomena_starijeg_podatka"] is None


def test_moj_dan_stariji_podatak_i_prosjek_eu(klijent):
    odgovor = klijent.get("/api/moj-dan?drzava=AUT")
    assert odgovor.status_code == 200
    s = odgovor.json()["struja"]
    assert not s["stariji_podatak"]
    # „sada" je izmjereni sat (prije 3 h), pa je i prosjek EU iz tog sata
    assert s["sada"]["vrijeme"] == iso(3) and s["prosjek_eu"]["vrijeme"] == iso(3) and s["prosjek_eu"]["isti_sat"]
    assert s["prosjek_eu_izmjereni"] == s["prosjek_eu"]


def test_moj_dan_udio_oie_poredi_sa_eu_iz_istog_izmjerenog_sata(klijent):
    # Crna Gora: posljednji izmjereni sat je od juče (prije 26 h); udio OIE iz tog sata se poredi sa EU iz istog sata
    s = klijent.get("/api/moj-dan?drzava=MNE").json()["struja"]
    assert s["stariji_podatak"]
    assert s["prosjek_eu_izmjereni"]["vrijeme"] == s["sada"]["vrijeme"] == iso(26)
    assert s["prosjek_eu_izmjereni"]["isti_sat"]



def test_napomena_starijeg_podatka_navodi_stvarni_izvor(klijent):
    v = {x["iso3"]: x for x in klijent.get("/api/sada/mapa?pokazatelj=oie").json()["vrijednosti"]}
    assert "ENTSO-E" in v["MNE"]["napomena_starijeg_podatka"]
    assert "NESO" in v["GBR"]["napomena_starijeg_podatka"] and "ENTSO-E" not in v["GBR"]["napomena_starijeg_podatka"]
    assert "Energinet" in v["DNK"]["napomena_starijeg_podatka"] and "ENTSO-E" not in v["DNK"]["napomena_starijeg_podatka"]
    assert v["AUT"]["napomena_starijeg_podatka"] is None  # nije stariji podatak
    gbr = klijent.get("/api/sada/drzava/GBR").json()["struja"]
    assert "NESO" in gbr["napomena_starijeg_podatka"] and "ENTSO-E" not in gbr["napomena_starijeg_podatka"]
    dnk = klijent.get("/api/moj-dan?drzava=DNK").json()["struja"]
    assert "Energinet" in dnk["napomena_starijeg_podatka"]


def test_prosjek_eu_po_satu_za_grafik(klijent):
    """Linija EU na grafiku 7 dana (trag zagonetke „čistija od prosjeka EU"): samo sati sa bar 20 članica."""
    d = klijent.get("/api/sada/eu").json()
    vremena = [s["vrijeme"] for s in d["serija"]]
    assert vremena == sorted(vremena)
    assert vremena[-1] == iso(3)  # prije 2 sata podatke ima samo Njemačka
    assert all(s["broj_drzava"] >= 20 for s in d["serija"])


def test_kosovo_ima_napomenu_o_nepotpunim_podacima(klijent):
    # ENTSO-E za Kosovo šalje samo lignit: napomena u oblačiću mape, u ⓘ panela i u „Moj dan"
    v = {x["iso3"]: x for x in klijent.get("/api/sada/mapa?pokazatelj=intenzitet").json()["vrijednosti"]}
    assert "Kosovo možda nisu potpuni" in v["XKX"]["napomena"]
    assert v["AUT"]["napomena"] is None
    assert "Kosovo možda nisu potpuni" in klijent.get("/api/sada/drzava/XKX").json()["struja"]["napomena"]
    assert "Kosovo možda nisu potpuni" in klijent.get("/api/moj-dan?drzava=XKX").json()["struja"]["napomena"]
    assert "možda nisu potpuni" not in klijent.get("/api/sada/drzava/AUT").json()["struja"]["napomena"]



def test_moj_dan_najzeleniji_i_najprljaviji_sat_u_istom_danu_kao_kartica(klijent):
    for iso3 in ("AUT", "MNE", "DEU"):
        odgovor = klijent.get(f"/api/moj-dan?drzava={iso3}").json()
        s, tz = odgovor["struja"], ZoneInfo(odgovor["vremenska_zona"])
        assert "ne cijena" in s["napomena_cijene"]
        if not s["najzeleniji_sat"]:
            continue

        def lokalni_dan(v):
            return datetime.fromisoformat(v.replace("Z", "+00:00")).astimezone(tz).date()

        dan = date.fromisoformat(s["dan_perioda"])
        assert lokalni_dan(s["najzeleniji_sat"]["vrijeme"]) == dan == lokalni_dan(s["najprljaviji_sat"]["vrijeme"])
        assert not s["najzeleniji_sat"]["proslo"]
