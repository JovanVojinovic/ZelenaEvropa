"""Osvježavanje: uslov zastarjelosti, zaključavanje (nema dvostrukog pokretanja) i „prekidač" za ENTSO-E.

Ne zove eksterne API-je i ne dira lokalnu bazu: koristi se privremena SQLite baza u memoriji.
"""
import threading
import time
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Grad
from app.preuzimanje.openmeteo import SatVazduha

SADA = datetime(2026, 12, 8, 14, 0, tzinfo=timezone.utc)


# ---------- uslov zastarjelosti ----------

def test_bez_ijednog_preuzimanja_treba_osvjeziti():
    assert o.treba_osvjeziti(None, None, SADA)


def test_preuzimanje_mlade_od_sata_ne_osvjezava():
    # i kad sami podaci kasne (Crna Gora ~15 h): gleda se samo vrijeme posljednjeg preuzimanja
    assert not o.treba_osvjeziti(SADA - timedelta(minutes=50), SADA - timedelta(minutes=50), SADA)


def test_preuzimanje_starije_od_sata_osvjezava():
    assert o.treba_osvjeziti(SADA - timedelta(minutes=70), SADA - timedelta(minutes=70), SADA)


def test_posle_neuspjelog_pokusaja_ceka_se_10_minuta():
    # ENTSO-E ne radi: uspjeh je star, ali pokušaj je bio prije 5 minuta
    assert not o.treba_osvjeziti(SADA - timedelta(hours=3), SADA - timedelta(minutes=5), SADA)
    assert o.treba_osvjeziti(SADA - timedelta(hours=3), SADA - timedelta(minutes=11), SADA)


# ---------- privremena baza ----------

@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        s.add(Grad(iso3="MNE", naziv="Podgorica", lat=42.44, lon=19.26, glavni_grad=True, izvor="test"))
        s.commit()
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    return Sesija


# ---------- zaključavanje ----------

def test_dok_osvjezavanje_traje_drugo_se_ne_pokrece(baza, monkeypatch):
    pocelo, pusti = threading.Event(), threading.Event()
    pozivi = []

    def sporo_preuzimanje(koordinate, prosli_dani=1, dani_prognoze=2):
        pozivi.append(1)
        pocelo.set()
        pusti.wait(5)
        return [[SatVazduha(SADA, 20.0, 5.0, 8.0)] for _ in koordinate]

    monkeypatch.setattr(o.openmeteo, "preuzmi_vazduh", sporo_preuzimanje)
    prva = threading.Thread(target=o.osvjezi_vazduh)
    prva.start()
    assert pocelo.wait(5)
    try:
        assert o.u_toku(o.VAZDUH)
        assert o.osvjezi_vazduh() == "vazduh: osvježavanje već radi"
        assert o.pokreni_u_pozadini([o.VAZDUH]) == []
    finally:
        pusti.set()
        prva.join(5)
    assert len(pozivi) == 1
    assert not o.u_toku(o.VAZDUH)


def test_zauzeta_brava_struje_ne_salje_upite(monkeypatch):
    monkeypatch.setattr(o, "_napravi_upite", lambda *a: pytest.fail("ne smije praviti upite"))
    assert o._brave[o.STRUJA].acquire(blocking=False)
    try:
        assert o.osvjezi_struju() == "struja: osvježavanje već radi"
    finally:
        o._brave[o.STRUJA].release()


# ---------- prekidač ----------

def lazni_upiti(broj):
    return [(f"D{i:02d}", o.PROIZVODNJA, "EIC", SADA - timedelta(hours=6), SADA) for i in range(broj)]


def test_kad_entsoe_ne_odgovara_preostali_upiti_se_otkazuju(baza, monkeypatch):
    pozvani = []
    monkeypatch.setattr(o, "_napravi_upite", lambda s, sada: lazni_upiti(40))

    def pada(iso3, upit, eic, od, do):
        pozvani.append(iso3)
        time.sleep(0.02)  # kao čekanje na mrežu
        return iso3, upit, None, f"{o.PRIVREMENA} (HTTP 599 connectTimeout)"

    monkeypatch.setattr(o, "_izvrsi_upit", pada)
    izvjestaj = o.osvjezi_struju()
    assert "ENTSO-E ne odgovara" in izvjestaj
    # prekidač poslije 6 grešaka; poslati su još samo upiti koji su već bili u toku u ostalim nitima
    assert len(pozvani) <= o.PREKIDAC_POSLE_GRESAKA + o.NAJVISE_NITI_ENTSOE - 1
    with baza() as s:
        red = s.get(o.Osvjezavanje, o.STRUJA)
        assert red.posljednji_pokusaj is not None and red.posljednji_uspjeh is None


def test_pojedinacne_greske_ne_zaustavljaju_ostale_drzave(baza, monkeypatch):
    pozvani = []
    monkeypatch.setattr(o, "_napravi_upite", lambda s, sada: lazni_upiti(20))

    def svaki_treci_pada(iso3, upit, eic, od, do):
        pozvani.append(iso3)
        if int(iso3[1:]) % 3 == 0:
            return iso3, upit, None, f"{o.PRIVREMENA} (HTTP 503)"
        return iso3, upit, None, "nema podataka"

    monkeypatch.setattr(o, "_izvrsi_upit", svaki_treci_pada)
    izvjestaj = o.osvjezi_struju()
    assert len(pozvani) == 20 and "ENTSO-E ne odgovara" not in izvjestaj


# ---------- ponovni pokušaj u hh:50 ----------

def test_ponovni_pokusaj_samo_posle_neuspjeha():
    pocetak = SADA - timedelta(minutes=30)
    assert not o.treba_ponoviti_struju(None, None)  # još nije bilo osvježavanja
    assert not o.treba_ponoviti_struju(pocetak, pocetak)  # hh:20 je uspio
    assert o.treba_ponoviti_struju(None, pocetak)  # nikad nije uspjelo
    assert o.treba_ponoviti_struju(pocetak - timedelta(hours=1), pocetak)  # hh:20 nije uspio, prethodno jeste


def test_ponovni_pokusaj_pokrece_osvjezavanje_samo_kad_treba(baza, monkeypatch):
    pozivi = []
    monkeypatch.setattr(o, "osvjezi_struju", lambda: pozivi.append(1) or "struja: ok")
    # uspjelo u hh:20 -> ništa
    o._zabiljezi(o.STRUJA, pocetak=SADA, uspjeh=SADA)
    assert "nije potreban" in o.ponovi_struju_ako_nije_uspjela() and pozivi == []
    # novi pokušaj nije uspio -> ponovo
    o._zabiljezi(o.STRUJA, pocetak=SADA + timedelta(hours=1))
    assert o.ponovi_struju_ako_nije_uspjela() == "struja: ok" and pozivi == [1]


def test_ponovni_pokusaj_se_ne_pokrece_dok_osvjezavanje_traje(baza, monkeypatch):
    monkeypatch.setattr(o, "osvjezi_struju", lambda: pytest.fail("ne smije se pokrenuti"))
    o._zabiljezi(o.STRUJA, pocetak=SADA)
    assert o._brave[o.STRUJA].acquire(blocking=False)
    try:
        assert o.ponovi_struju_ako_nije_uspjela() == "struja: osvježavanje već radi"
    finally:
        o._brave[o.STRUJA].release()


def test_samo_neso_bez_entsoe_nije_uspjeh(baza, monkeypatch):
    # ENTSO-E ne odgovara (prekidač), a NESO je dao Veliku Britaniju: osvježavanje se ne računa kao uspjelo
    monkeypatch.setattr(o, "_napravi_upite", lambda s, sada: lazni_upiti(20))
    monkeypatch.setattr(o, "_izvrsi_upit", lambda iso3, upit, eic, od, do: (iso3, upit, None, f"{o.PRIVREMENA} (HTTP 503)"))
    monkeypatch.setattr(o, "_osvjezi_neso", lambda sada: (["GBR"], []))
    assert "ENTSO-E ne odgovara" in o.osvjezi_struju()
    with baza() as s:
        red = s.get(o.Osvjezavanje, o.STRUJA)
        assert o.treba_ponoviti_struju(red.posljednji_uspjeh, red.posljednji_pokusaj)


# ---------- vrijeme preuzimanja po državi ----------

def test_upis_proizvodnje_biljezi_vrijeme_preuzimanja_drzave(baza):
    podaci = {("B12", SADA): 100.0}
    with baza() as s:
        o._upisi(s, "MNE", o.PROIZVODNJA, podaci)
        s.commit()
        prvo = s.get(o.StrujaPreuzimanje, "MNE").preuzeto
    with baza() as s:
        o._upisi(s, "MNE", o.PROIZVODNJA, podaci)  # drugo preuzimanje: isti red, novo vrijeme
        s.commit()
        assert s.query(o.StrujaPreuzimanje).count() == 1
        assert s.get(o.StrujaPreuzimanje, "MNE").preuzeto >= prvo
    with baza() as s:  # prognoza nije proizvodnja: ne mijenja vrijeme preuzimanja
        o._upisi(s, "SRB", o.PROGNOZA_POTROSNJE, {("potrosnja", SADA): 5000.0})
        s.commit()
        assert s.get(o.StrujaPreuzimanje, "SRB") is None
