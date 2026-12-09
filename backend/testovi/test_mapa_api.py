"""GET /api/mapa/{pokazatelj} na probnoj bazi u memoriji: država bez podatka dobija razlog za tooltip i karticu."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.pokazatelji import EUROSTAT_BEZ_UK
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import GodisnjaVrijednost
from app.referentni_podaci import sinhronizuj_referentne_tabele

POKAZATELJ = "udio_oie_u_bruto_potrosnji"  # Eurostat (nrg_ind_ren)


@pytest.fixture
def klijent():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    # probne vrijednosti (samo za test): podatak imaju samo tri države i EU
    with Sesija() as s:
        sinhronizuj_referentne_tabele(s)
        for iso3, v in [("EU27", 24.5), ("MNE", 40.0), ("SRB", 25.0), ("DEU", 21.0)]:
            s.add(GodisnjaVrijednost(iso3=iso3, godina=2023, pokazatelj=POKAZATELJ, vrijednost=v,
                                     jedinica="%", izvor="probno"))
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s

    app.dependency_overrides[daj_sesiju] = sesija
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_mapa_vraca_razlog_za_drzavu_bez_podatka(klijent):
    d = klijent.get(f"/api/mapa/{POKAZATELJ}").json()
    assert {v["iso3"] for v in d["vrijednosti"]} == {"MNE", "SRB", "DEU"}
    razlozi = {r["iso3"]: r for r in d["razlozi_bez_podatka"]}
    # svaka država bez podatka ima razlog, države sa podatkom nemaju
    assert len(razlozi) == 41 - 3
    assert not {"MNE", "SRB", "DEU"} & set(razlozi)
    assert all(r["razlog"] for r in razlozi.values())
    # UK: poznata napomena (Eurostat posle Brexita); ostale: opšta poruka sa nazivom izvora
    assert razlozi["GBR"]["razlog"] == EUROSTAT_BEZ_UK + "."
    assert razlozi["GBR"]["naziv"] == "Ujedinjeno Kraljevstvo"
    assert razlozi["CHE"]["razlog"] == "Eurostat (nrg_ind_ren) nema podatak za ovu državu."
    # Turska: Eurostat uopšte ne objavljuje nrg_ind_ren za nju (šrafura sa razlogom, kao za UK)
    assert razlozi["TUR"]["razlog"] == "Eurostat ne objavljuje ovaj pokazatelj za Tursku."
    # redosljed po nazivu, isti spisak kao bez_podatka
    assert [r["naziv"] for r in d["razlozi_bez_podatka"]] == d["bez_podatka"]
