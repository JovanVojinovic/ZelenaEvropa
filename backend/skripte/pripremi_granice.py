"""Pravi frontend/public/granice_evrope.geojson iz Natural Earth granica (1:50m).

Pokreće se jednom (rezultat je u repozitorijumu):
    cd backend
    python skripte\\pripremi_granice.py

- zadržava naših 40 država i susjede (sivo, kao pozadina);
- izbacuje dijelove van Evrope (npr. Francuska Gvajana);
- zaokružuje koordinate na 3 decimale (~100 m) da fajl bude mali.
Države se povezuju preko ADM0_A3 (ISO_A3 je za Francusku, Norvešku i Kosovo -99).
Natural Earth je u javnom vlasništvu (public domain).
"""
import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import KORIJEN, PUTANJA_DATA  # noqa: E402
from app.referentni_podaci import ucitaj_drzave_iz_csv  # noqa: E402

ADRESA = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
          "geojson/ne_50m_admin_0_countries.geojson")
SIROVI = PUTANJA_DATA / "raw" / "ne_50m_admin_0_countries.geojson"
IZLAZ = KORIJEN / "frontend" / "public" / "granice_evrope.geojson"

# Susjedi koji se crtaju sivo (nisu među 40 država)
SUSJEDI = {"RUS", "BLR", "TUR", "CYN", "AND", "MCO", "LIE", "SMR", "VAT", "MAR", "DZA", "TUN", "LBY",
           "EGY", "SYR", "IRQ", "IRN", "ARM", "AZE", "KAZ", "ISR", "LBN", "JOR", "SAU", "GRL"}
# Okvir Evrope (lon, lat); poligoni potpuno van okvira se izbacuju
MIN_LON, MAX_LON, MIN_LAT, MAX_LAT = -32, 60, 27, 82


def u_okviru(prsten) -> bool:
    return any(MIN_LON <= x <= MAX_LON and MIN_LAT <= y <= MAX_LAT for x, y in prsten)


def zaokruzi(prsten):
    rezultat = []
    for x, y in prsten:
        tacka = [round(x, 3), round(y, 3)]
        if not rezultat or rezultat[-1] != tacka:
            rezultat.append(tacka)
    return rezultat


def main() -> None:
    if SIROVI.exists():
        izvor = json.loads(SIROVI.read_text(encoding="utf-8"))
    else:
        izvor = requests.get(ADRESA, timeout=120).json()

    nase = {d["ne_a3"]: d["iso3"] for d in ucitaj_drzave_iz_csv()}
    obiljezja = []
    for f in izvor["features"]:
        a3 = f["properties"]["ADM0_A3"]
        if a3 not in nase and a3 not in SUSJEDI:
            continue
        g = f["geometry"]
        poligoni = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        poligoni = [[zaokruzi(p) for p in pol] for pol in poligoni if u_okviru(pol[0])]
        if not poligoni:
            continue
        obiljezja.append({
            "type": "Feature",
            "properties": {"iso3": nase.get(a3), "naziv_en": f["properties"]["NAME"]},
            "geometry": {"type": "MultiPolygon", "coordinates": poligoni},
        })

    nadjene = {f["properties"]["iso3"] for f in obiljezja if f["properties"]["iso3"]}
    nedostaju = sorted(set(nase.values()) - nadjene)
    IZLAZ.write_text(json.dumps({"type": "FeatureCollection", "features": obiljezja},
                                ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Upisano {len(obiljezja)} država u {IZLAZ} ({IZLAZ.stat().st_size // 1024} KB)")
    if nedostaju:
        print("Nisu pronađene u Natural Earth:", nedostaju)


if __name__ == "__main__":
    main()
