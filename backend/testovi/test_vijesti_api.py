"""GET /api/vijesti na probnoj bazi u memoriji: filter po državi, redosljed grupa, stranice, 404."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import vijesti as modul
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import Vijest, VijestDrzava
from app.referentni_podaci import sinhronizuj_referentne_tabele
from app.vrijeme import sada_utc


@pytest.fixture
def klijent(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    sada = sada_utc()
    # probne vijesti (samo za test): (id, prije koliko dana, države)
    probne = [(1, 10, ["DEU"]), (2, 1, []), (3, 3, ["SRB"]), (4, 20, ["MNE"]), (5, 2, ["MNE", "SRB"]), (6, 0, ["FRA"])]
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)
        for vid, dana, drzave in probne:
            t = sada - timedelta(days=dana)
            s.add(Vijest(id=vid, link=f"https://primjer.org/{vid}", naslov=f"Vijest {vid}", naslov_kljuc=f"vijest {vid}",
                         opis="", izvor="Probni", jezik="en", objavljeno=t, preuzeto=t))
            s.add_all(VijestDrzava(vijest_id=vid, iso3=k) for k in drzave)
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s

    app.dependency_overrides[daj_sesiju] = sesija
    monkeypatch.setattr(modul, "pokreni_ako_zastarjelo", lambda s: None)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_sve_drzave_po_grupama(klijent):
    d = klijent.get("/api/vijesti").json()
    assert [v["id"] for v in d["vijesti"]] == [5, 4, 3, 6, 2, 1]  # Crna Gora, Zapadni Balkan, Evropa; unutar grupe od najnovije
    assert [v["grupa"] for v in d["vijesti"]] == ["crna_gora", "crna_gora", "zapadni_balkan", "evropa", "evropa", "evropa"]
    assert d["ukupno"] == 6 and d["novih_7_dana"] == 4
    assert d["napomena"] == "Prikazujemo samo naslov i kratak opis; cijela vijest je na sajtu izvora."


def test_filter_po_drzavi_i_stranice(klijent):
    d = klijent.get("/api/vijesti?drzava=srb").json()
    assert d["drzava"] == "SRB" and d["naziv_drzave"] == "Srbija"
    assert [v["id"] for v in d["vijesti"]] == [5, 3] and d["novih_7_dana"] == 2
    assert sorted(d["vijesti"][0]["drzave"]) == ["MNE", "SRB"]
    d = klijent.get("/api/vijesti?drzava=MNE&limit=1&offset=1").json()
    assert [v["id"] for v in d["vijesti"]] == [4] and d["ukupno"] == 2 and d["novih_7_dana"] == 1


def test_drzava_bez_vijesti_i_nepoznata_drzava(klijent):
    d = klijent.get("/api/vijesti?drzava=ISL").json()
    assert d["vijesti"] == [] and d["ukupno"] == 0
    assert klijent.get("/api/vijesti?drzava=XYZ").status_code == 404
