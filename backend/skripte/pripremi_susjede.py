"""Pravi data/susjedi.csv: kopnene granice između naših 41 država (za posljednji trag zagonetke).

Pokreće se jednom (rezultat je u repozitorijumu, ručno provjeren):
    cd backend
    python skripte\\pripremi_susjede.py

Postupak: u granicama sa mape (frontend/public/granice_evrope.geojson, Natural Earth 1:50m) dvije
države se dodiruju ako imaju bar 2 zajedničke tačke ivice (susjedne države u Natural Earth-u dijele
iste tačke granice). Susjedi van naših 41 (Rusija, Bjelorusija, Lihtenštajn …) se ne upisuju.
Spisak je posle ručno upoređen sa stvarnim granicama (vidi docs/napredak.md, korak 7); ručne
izmjene su u RUCNE_IZMJENE ispod (trenutno nijedna nije bila potrebna).
"""
import csv
import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import KORIJEN, PUTANJA_DATA  # noqa: E402

GRANICE = KORIJEN / "frontend" / "public" / "granice_evrope.geojson"
IZLAZ = PUTANJA_DATA / "susjedi.csv"
NAJMANJE_ZAJEDNICKIH_TACAKA = 2
IZVOR = ("Natural Earth 1:50m (ne_50m_admin_0_countries), zajedničke tačke granice; "
         "ručno provjereno 11. 12. 2026")
# Ručne izmjene posle provjere: {("AAA", "BBB"): True (dodaj) / False (ukloni)}
RUCNE_IZMJENE: dict[tuple[str, str], bool] = {}


def prstenovi(geometrija):
    if geometrija["type"] == "Polygon":
        return geometrija["coordinates"]
    return [prsten for poligon in geometrija["coordinates"] for prsten in poligon]


def izracunaj_parove(geojson) -> set[tuple[str, str]]:
    drzave_tacke = defaultdict(set)  # tačka -> države kojima pripada
    for f in geojson["features"]:
        iso3 = f["properties"].get("iso3")
        if not iso3:
            continue
        for prsten in prstenovi(f["geometry"]):
            for x, y in prsten:
                drzave_tacke[(round(x, 3), round(y, 3))].add(iso3)
    broj = defaultdict(int)
    for drzave in drzave_tacke.values():
        for a, b in combinations(sorted(drzave), 2):
            broj[(a, b)] += 1
    return {par for par, n in broj.items() if n >= NAJMANJE_ZAJEDNICKIH_TACAKA}


def main() -> None:
    parovi = izracunaj_parove(json.loads(GRANICE.read_text(encoding="utf-8")))
    for (a, b), dodaj in RUCNE_IZMJENE.items():
        par = tuple(sorted((a, b)))
        if dodaj:
            parovi.add(par)
        else:
            parovi.discard(par)
    redovi = sorted({(a, b) for a, b in parovi} | {(b, a) for a, b in parovi})
    with open(IZLAZ, "w", encoding="utf-8", newline="") as f:
        pisac = csv.writer(f)
        pisac.writerow(["iso3", "susjed", "izvor"])
        for a, b in redovi:
            pisac.writerow([a, b, IZVOR])
    print(f"Upisano {len(parovi)} granica ({len(redovi)} redova) u {IZLAZ}")


if __name__ == "__main__":
    main()
