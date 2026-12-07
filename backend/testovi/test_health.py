from fastapi.testclient import TestClient

from app.main import app


def test_health_vraca_ok():
    odgovor = TestClient(app).get("/health")
    assert odgovor.status_code == 200
    assert odgovor.json() == {"status": "ok"}
