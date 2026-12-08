"""Testovi za data/gradovi.csv: svaki grad je u svojoj državi (npr. „Mitrovica" na Kosovu, a ne
Sremska Mitrovica u Srbiji; „Bar" u Crnoj Gori), svaka država ima glavni grad, Zapadni Balkan 4–6 gradova.

Granice: Natural Earth 1:50m iz frontend/public/granice_evrope.geojson (koordinate zaokružene na
3 decimale). Grad na obali može pasti malo van grube granice, pa je dozvoljeno do 10 km od granice.
"""
import json
import math
from collections import Counter

import pytest

from app.config import KORIJEN
from app.referentni_podaci import ucitaj_drzave_iz_csv, ucitaj_gradove_iz_csv

GRADOVI = ucitaj_gradove_iz_csv()
DRZAVE = {d["iso3"]: d for d in ucitaj_drzave_iz_csv()}
NAJVECA_UDALJENOST_KM = 10


def _granice() -> dict[str, list]:
    with open(KORIJEN / "frontend" / "public" / "granice_evrope.geojson", encoding="utf-8") as f:
        podaci = json.load(f)
    return {o["properties"]["iso3"]: o["geometry"]["coordinates"] for o in podaci["features"] if o["properties"]["iso3"]}


GRANICE = _granice()


def _u_prstenu(lon: float, lat: float, prsten: list) -> bool:
    """Ray casting: broj presjeka vodoravne zrake sa ivicama prstena."""
    unutra = False
    for (x1, y1), (x2, y2) in zip(prsten, prsten[1:] + prsten[:1]):
        if (y1 > lat) != (y2 > lat):
            x = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if x > lon:
                unutra = not unutra
    return unutra


def _unutra(lon: float, lat: float, multipoligon: list) -> bool:
    for poligon in multipoligon:
        spoljasnji, *rupe = poligon
        if _u_prstenu(lon, lat, spoljasnji) and not any(_u_prstenu(lon, lat, r) for r in rupe):
            return True
    return False


def _km(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    y = math.radians(lat2 - lat1)
    return 6371 * math.hypot(x, y)


def _udaljenost_od_granice_km(lon: float, lat: float, multipoligon: list) -> float:
    """Približna najmanja udaljenost tačke od ivica (dovoljno tačno za nekoliko km)."""
    najmanja = math.inf
    for poligon in multipoligon:
        for prsten in poligon:
            for (x1, y1), (x2, y2) in zip(prsten, prsten[1:]):
                dx, dy = x2 - x1, y2 - y1
                d2 = dx * dx + dy * dy
                s = 0 if d2 == 0 else max(0, min(1, ((lon - x1) * dx + (lat - y1) * dy) / d2))
                najmanja = min(najmanja, _km(lon, lat, x1 + s * dx, y1 + s * dy))
    return najmanja


@pytest.mark.parametrize("grad", GRADOVI, ids=lambda g: f"{g['iso3']}-{g['naziv']}")
def test_grad_je_u_svojoj_drzavi(grad):
    granica = GRANICE[grad["iso3"]]
    lon, lat = grad["lon"], grad["lat"]
    if not _unutra(lon, lat, granica):
        udaljenost = _udaljenost_od_granice_km(lon, lat, granica)
        assert udaljenost <= NAJVECA_UDALJENOST_KM, f"{grad['naziv']} je {udaljenost:.0f} km van granice"


def test_svaka_drzava_ima_tacno_jedan_glavni_grad():
    glavni = Counter(g["iso3"] for g in GRADOVI if g["glavni_grad"])
    assert set(glavni) == set(DRZAVE)
    assert set(glavni.values()) == {1}


def test_zapadni_balkan_ima_4_do_6_gradova_a_ostale_drzave_samo_glavni():
    broj = Counter(g["iso3"] for g in GRADOVI)
    for iso3, d in DRZAVE.items():
        if d["status"] == "zapadni_balkan":
            assert 4 <= broj[iso3] <= 6, iso3
        else:
            assert broj[iso3] == 1, iso3


def test_crna_gora_ima_gradove_iz_specifikacije():
    nazivi = {g["naziv"] for g in GRADOVI if g["iso3"] == "MNE"}
    assert nazivi == {"Podgorica", "Nikšić", "Pljevlja", "Bijelo Polje", "Bar", "Herceg Novi"}


def test_svaki_grad_ima_izvor():
    assert all("GeoNames" in g["izvor"] for g in GRADOVI)
