"""Zaštita endpointa POST /api/osvjezi (osvježavanje se ne pokreće stvarno)."""
import pytest
from fastapi.testclient import TestClient

from app.api import osvjezi as modul
from app.main import app

KLJUC = "probni-kljuc-za-test"


@pytest.fixture
def klijent(monkeypatch):
    pokrenuti = []
    monkeypatch.setattr(modul, "OSVJEZI_KLJUC", KLJUC)
    monkeypatch.setattr(modul, "pokreni_u_pozadini", lambda izvori: pokrenuti.extend(izvori) or list(izvori))
    return TestClient(app), pokrenuti


def test_bez_kljuca_je_zabranjeno(klijent):
    k, pokrenuti = klijent
    assert k.post("/api/osvjezi").status_code == 403
    assert pokrenuti == []


def test_pogresan_kljuc_je_zabranjen(klijent):
    k, pokrenuti = klijent
    assert k.post("/api/osvjezi", headers={"X-Osvjezi-Kljuc": "pogresan"}).status_code == 403
    assert pokrenuti == []


def test_ispravan_kljuc_pokrece_u_pozadini(klijent):
    k, pokrenuti = klijent
    odgovor = k.post("/api/osvjezi?sta=struja", headers={"X-Osvjezi-Kljuc": KLJUC})
    assert odgovor.status_code == 202
    assert odgovor.json() == {"pokrenuto": ["struja"], "vec_radi": []}
    assert pokrenuti == ["struja"]


def test_prazan_kljuc_u_podesavanjima_sve_zabranjuje(monkeypatch):
    monkeypatch.setattr(modul, "OSVJEZI_KLJUC", "")
    assert TestClient(app).post("/api/osvjezi", headers={"X-Osvjezi-Kljuc": ""}).status_code == 403
