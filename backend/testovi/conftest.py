"""Zajedničko za sve testove: keševi u memoriji se brišu prije svakog testa (svaki test ima svoju bazu)."""
import pytest

from app import citanje_godisnjih, citanje_zagonetke, citanje_zivih


@pytest.fixture(autouse=True)
def prazni_kesevi():
    citanje_zivih.obrisi_kes()
    citanje_godisnjih.obrisi_kes()
    citanje_zagonetke.obrisi_kes()
    yield
