"""GET /api/drzave: polje ima_struju_uzivo (iz razlog_bez_struje u data/drzave.csv), da Moj dan unaprijed zna
da za Island, Tursku, Maltu i Ukrajinu ne prikazuje kartice struje (G1)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Baza, daj_sesiju
from app.main import app
from app.referentni_podaci import sinhronizuj_referentne_tabele


@pytest.fixture
def klijent():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)

    def sesija():
        with Sesija() as s:
            yield s

    app.dependency_overrides[daj_sesiju] = sesija
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_drzave_bez_struje_uzivo(klijent):
    drzave = {d["iso3"]: d for d in klijent.get("/api/drzave").json()}
    bez = {k for k, d in drzave.items() if not d["ima_struju_uzivo"]}
    assert bez == {"ISL", "TUR", "MLT", "UKR"}
    # Velika Britanija (NESO) i Danska (Energinet) imaju struju uživo iz drugih izvora
    assert drzave["GBR"]["ima_struju_uzivo"] and drzave["DNK"]["ima_struju_uzivo"] and drzave["MNE"]["ima_struju_uzivo"]
