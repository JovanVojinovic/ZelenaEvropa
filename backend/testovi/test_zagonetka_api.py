"""API zagonetke: tok listića, pomoć, pogađanje i da rješenje ne stiže u pregledač prije kraja igre.

Činjenice su probne (zagonetka_probni_podaci.py); jedan test ide i kroz pravu bazu u memoriji."""
import json
import random
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.zagonetka as api
from app.citanje_zagonetke import obrisi_kes
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import GodisnjaVrijednost
from app.pokazatelji import REDOSLJED_MAPE
from app.referentni_podaci import sinhronizuj_referentne_tabele
from testovi.zagonetka_probni_podaci import drzave_iz_csv, napravi_cinjenice

C = napravi_cinjenice(seme=3)
GODISNJE = replace(C, uzivo=None)


@pytest.fixture
def klijent(monkeypatch):
    trazena = {"iso3": "PRT"}
    monkeypatch.setattr(api, "cinjenice", lambda sesija: (GODISNJE, C))
    monkeypatch.setattr(api, "pokreni_ako_zastarjelo", lambda sesija: None)
    monkeypatch.setattr(api, "drzava_dana", lambda dan, drzave: trazena["iso3"])

    def bez_baze():
        yield None
    app.dependency_overrides[daj_sesiju] = bez_baze
    k = TestClient(app)
    k.trazena = trazena
    yield k
    app.dependency_overrides.clear()


def _pogresne(t, n):
    return [d for d in sorted(C.drzave) if d != t][:n]


def test_tok_listica_pogresan_pokusaj_i_pomoc(klijent):
    s = klijent.post("/api/zagonetka/stanje", json={}).json()
    assert s["listici"] == 6 and len(s["tragovi"]) == 1 and not s["kraj"] and s["rjesenje"] is None
    assert s["odgovara"] == s["tragovi"][0]["odgovara"] and s["pomoc_dozvoljena"]

    otkriveni = [t["kljuc"] for t in s["tragovi"]]
    p = klijent.post("/api/zagonetka/pokusaj", json={"otkriveni": otkriveni, "pokusaj": "SRB"}).json()
    assert p["tacno"] is False and p["km"] > 0 and p["smjer"] in ("zapad", "jugozapad", "sjeverozapad")
    assert p["stanje"]["listici"] == 5 and len(p["stanje"]["tragovi"]) == 2
    # prvi trag ostaje isti
    assert p["stanje"]["tragovi"][0]["kljuc"] == otkriveni[0]

    otkriveni = [t["kljuc"] for t in p["stanje"]["tragovi"]]
    s = klijent.post("/api/zagonetka/stanje", json={"otkriveni": otkriveni, "pogresni": ["SRB"], "pomoci": 1}).json()
    assert s["listici"] == 4 and len(s["tragovi"]) == 3

    # ista država ne može dvaput
    r = klijent.post("/api/zagonetka/pokusaj", json={"pogresni": ["SRB"], "pokusaj": "SRB"})
    assert r.status_code == 409


def test_pomoc_nije_dozvoljena_kad_ostane_jedan_listic(klijent):
    s = klijent.post("/api/zagonetka/stanje", json={"pogresni": _pogresne("PRT", 5)}).json()
    assert s["listici"] == 1 and len(s["tragovi"]) == 6 and not s["pomoc_dozvoljena"]
    r = klijent.post("/api/zagonetka/stanje", json={"pogresni": _pogresne("PRT", 5), "pomoci": 1})
    assert r.status_code == 422


def test_nula_listica_je_kraj_sa_rjesenjem(klijent):
    p = klijent.post("/api/zagonetka/pokusaj", json={"pogresni": _pogresne("PRT", 5), "pokusaj": "ISL"}).json()
    s = p["stanje"]
    assert s["kraj"] and not s["pogodjeno"] and s["listici"] == 0
    assert s["rjesenje"]["iso3"] == "PRT" and len(s["rjesenje"]["nauceno"]) == 6
    assert all(n["detalj"] and n["link"]["drzava"] == "PRT" for n in s["rjesenje"]["nauceno"])
    # posle kraja nema novih pokušaja
    r = klijent.post("/api/zagonetka/pokusaj", json={"pogresni": _pogresne("PRT", 5) + ["ISL"], "pokusaj": "ESP"})
    assert r.status_code == 409


def test_pogodak(klijent):
    p = klijent.post("/api/zagonetka/pokusaj", json={"pogresni": ["SRB"], "pokusaj": "PRT"}).json()
    assert p["tacno"] and p["km"] is None
    assert p["stanje"]["pogodjeno"] and p["stanje"]["kraj"] and p["stanje"]["listici"] == 5
    assert p["stanje"]["rjesenje"]["naziv"] == "Portugalija"
    # ponovni prikaz kraja: samo uz tačnu državu
    assert klijent.post("/api/zagonetka/stanje", json={"pogresni": ["SRB"], "pogodjena": "PRT"}).json()["kraj"]
    assert klijent.post("/api/zagonetka/stanje", json={"pogodjena": "ESP"}).status_code == 422


@pytest.mark.parametrize("t", ["PRT", "MNE", "DEU", "MLT", "TUR", "ISL", "GBR"])
def test_rjesenje_se_ne_salje_prije_kraja(klijent, t):
    klijent.trazena["iso3"] = t
    naziv = C.nazivi[t]
    pogresni, otkriveni, pomoci = [], [], 0
    rng = random.Random(t)
    for korak in range(6):
        if korak % 2 and pomoci < 2:
            pomoci += 1
            odgovor = klijent.post("/api/zagonetka/stanje", json={"otkriveni": otkriveni, "pogresni": pogresni,
                                                                  "pomoci": pomoci}).json()
            stanje = odgovor
        else:
            pokusaj = rng.choice([d for d in C.drzave if d != t and d not in pogresni])
            odgovor = klijent.post("/api/zagonetka/pokusaj", json={"otkriveni": otkriveni, "pogresni": pogresni,
                                                                   "pomoci": pomoci, "pokusaj": pokusaj}).json()
            pogresni.append(pokusaj)
            stanje = odgovor["stanje"]
        tekst = json.dumps(odgovor, ensure_ascii=False)
        if stanje["kraj"]:
            assert stanje["rjesenje"]["iso3"] == t
            break
        assert stanje["rjesenje"] is None
        assert naziv not in tekst, (t, korak)
        assert f'"{t}"' not in tekst and f":{t}:" not in tekst and not tekst.count(f":{t}\""), (t, korak)
        otkriveni = [tr["kljuc"] for tr in stanje["tragovi"]]


def test_stare_i_buduce_zagonetke(klijent):
    assert klijent.post("/api/zagonetka/stanje", json={"broj": 99999}).status_code == 422
    assert klijent.post("/api/zagonetka/stanje", json={"broj": 0}).status_code == 422


def test_vjezba(klijent):
    token = klijent.post("/api/zagonetka/vjezba").json()["vjezba"]
    assert len(token) == 16
    s = klijent.post("/api/zagonetka/stanje", json={"vjezba": token}).json()
    assert s["broj"] is None and s["vjezba"] == token and s["rjesenje"] is None
    assert klijent.post("/api/zagonetka/stanje", json={"vjezba": "nije-token"}).status_code == 422


def test_stanje_iz_prave_baze_u_memoriji(monkeypatch):
    """Cijeli put kroz bazu: ručne tabele (države, susjedi, gradovi) + probne godišnje vrijednosti, bez struje."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    rng = random.Random(5)
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)
        for kod in REDOSLJED_MAPE:
            for d in [r["iso3"] for r in drzave_iz_csv()] + ["EU27"]:
                for g in range(2010, 2024):
                    s.add(GodisnjaVrijednost(iso3=d, godina=g, pokazatelj=kod, vrijednost=rng.uniform(5, 50),
                                             jedinica="", izvor="probno"))
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s
    obrisi_kes()
    monkeypatch.setattr(api, "pokreni_ako_zastarjelo", lambda sesija: None)
    app.dependency_overrides[daj_sesiju] = sesija
    try:
        k = TestClient(app)
        s = k.post("/api/zagonetka/stanje", json={"pogresni": ["SRB", "HRV", "MNE", "ALB", "BIH"]}).json()
        assert len(s["tragovi"]) == 6 and s["tragovi"][-1]["vrsta"] == "susjed" and s["tragovi"][-1]["odgovara"] == 1
    finally:
        app.dependency_overrides.clear()
        obrisi_kes()
