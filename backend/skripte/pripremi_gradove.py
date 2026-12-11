"""Pravi data/gradovi.csv: koordinate gradova iz GeoNames (preko Open-Meteo Geocoding API-ja).

Pokretanje (iz foldera backend, sa aktiviranim .venv):
    python skripte\\pripremi_gradove.py

Za svaki grad šalje upit sa filterom po državi (countryCode), uzima naseljeno mjesto (PPL*)
sa najviše stanovnika i ispisuje šta je izabrano, da tim može provjeriti.
Pokreće se ručno sa računara tima (aplikacija tokom rada ne piše fajlove).
"""
import csv
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import PUTANJA_DATA  # noqa: E402

API = "https://geocoding-api.open-meteo.com/v1/search"

# (iso3, naziv u aplikaciji, naziv za pretragu, glavni grad)
# Glavni gradovi svih država + 4–6 većih gradova po državi Zapadnog Balkana (lista koju je tim prihvatio)
GRADOVI = [
    ("AUT", "Beč", "Vienna", True), ("BEL", "Brisel", "Brussels", True), ("BGR", "Sofija", "Sofia", True),
    ("HRV", "Zagreb", "Zagreb", True), ("CYP", "Nikozija", "Nicosia", True), ("CZE", "Prag", "Prague", True),
    ("DNK", "Kopenhagen", "Copenhagen", True), ("EST", "Talin", "Tallinn", True), ("FIN", "Helsinki", "Helsinki", True),
    ("FRA", "Pariz", "Paris", True), ("DEU", "Berlin", "Berlin", True), ("GRC", "Atina", "Athens", True),
    ("HUN", "Budimpešta", "Budapest", True), ("IRL", "Dablin", "Dublin", True), ("ITA", "Rim", "Rome", True),
    ("LVA", "Riga", "Riga", True), ("LTU", "Viljnus", "Vilnius", True), ("LUX", "Luksemburg", "Luxembourg", True),
    ("MLT", "Valeta", "Valletta", True), ("NLD", "Amsterdam", "Amsterdam", True), ("POL", "Varšava", "Warsaw", True),
    ("PRT", "Lisabon", "Lisbon", True), ("ROU", "Bukurešt", "Bucharest", True), ("SVK", "Bratislava", "Bratislava", True),
    ("SVN", "Ljubljana", "Ljubljana", True), ("ESP", "Madrid", "Madrid", True), ("SWE", "Stokholm", "Stockholm", True),
    ("UKR", "Kijev", "Kyiv", True), ("MDA", "Kišinjev", "Chisinau", True), ("GEO", "Tbilisi", "Tbilisi", True),
    ("GBR", "London", "London", True), ("NOR", "Oslo", "Oslo", True), ("CHE", "Bern", "Bern", True),
    ("ISL", "Rejkjavik", "Reykjavik", True), ("TUR", "Ankara", "Ankara", True),
    # Crna Gora
    ("MNE", "Podgorica", "Podgorica", True), ("MNE", "Nikšić", "Niksic", False), ("MNE", "Pljevlja", "Pljevlja", False),
    ("MNE", "Bijelo Polje", "Bijelo Polje", False), ("MNE", "Bar", "Bar", False), ("MNE", "Herceg Novi", "Herceg Novi", False),
    # Srbija
    ("SRB", "Beograd", "Belgrade", True), ("SRB", "Novi Sad", "Novi Sad", False), ("SRB", "Niš", "Nis", False),
    ("SRB", "Kragujevac", "Kragujevac", False), ("SRB", "Subotica", "Subotica", False), ("SRB", "Pančevo", "Pancevo", False),
    # Bosna i Hercegovina
    ("BIH", "Sarajevo", "Sarajevo", True), ("BIH", "Banja Luka", "Banja Luka", False), ("BIH", "Tuzla", "Tuzla", False),
    ("BIH", "Zenica", "Zenica", False), ("BIH", "Mostar", "Mostar", False), ("BIH", "Bijeljina", "Bijeljina", False),
    # Sjeverna Makedonija
    ("MKD", "Skoplje", "Skopje", True), ("MKD", "Kumanovo", "Kumanovo", False), ("MKD", "Bitolj", "Bitola", False),
    ("MKD", "Tetovo", "Tetovo", False), ("MKD", "Prilep", "Prilep", False),
    # Albanija
    ("ALB", "Tirana", "Tirana", True), ("ALB", "Drač", "Durres", False), ("ALB", "Elbasan", "Elbasan", False),
    ("ALB", "Skadar", "Shkoder", False), ("ALB", "Valona", "Vlore", False),
    # Kosovo
    ("XKX", "Priština", "Pristina", True), ("XKX", "Prizren", "Prizren", False), ("XKX", "Peć", "Peja", False),
    ("XKX", "Mitrovica", "Mitrovice", False), ("XKX", "Đakovica", "Gjakove", False),
]


def nadji(pretraga: str, iso2: str) -> dict:
    odgovor = requests.get(API, params={"name": pretraga, "count": 20, "language": "en", "format": "json",
                                        "countryCode": iso2}, timeout=30)
    odgovor.raise_for_status()
    rezultati = [r for r in odgovor.json().get("results", [])
                 if r.get("country_code") == iso2 and str(r.get("feature_code", "")).startswith("PPL")]
    if not rezultati:
        raise ValueError(f"nema rezultata za {pretraga} ({iso2})")
    return max(rezultati, key=lambda r: r.get("population") or 0)


def main() -> None:
    with open(PUTANJA_DATA / "drzave.csv", encoding="utf-8", newline="") as f:
        iso2_za = {r["iso3"]: r["iso2"] for r in csv.DictReader(f)}

    # Ručno uparene stanice (waqi_stanica, stanica, eea_stanica) se čuvaju iz postojećeg fajla, da ih ponovno pokretanje ne obriše
    postojece = {}
    if (PUTANJA_DATA / "gradovi.csv").exists():
        with open(PUTANJA_DATA / "gradovi.csv", encoding="utf-8", newline="") as f:
            postojece = {(r["iso3"], r["grad"]): r for r in csv.DictReader(f)}

    redovi = []
    for iso3, naziv, pretraga, glavni in GRADOVI:
        r = nadji(pretraga, iso2_za[iso3])
        print(f"{iso3} {naziv:<14} -> {r['name']} ({r['country_code']}, {r.get('admin1', '')}), "
              f"{r['latitude']:.4f}, {r['longitude']:.4f}, stanovnika {r.get('population')}, geonameid {r['id']}")
        redovi.append({
            "iso3": iso3, "grad": naziv, "lat": round(r["latitude"], 4), "lon": round(r["longitude"], 4),
            "glavni_grad": "da" if glavni else "ne",
            "izvor": f"GeoNames (geonameid {r['id']}) preko Open-Meteo Geocoding API",
            "waqi_stanica": postojece.get((iso3, naziv), {}).get("waqi_stanica", ""),
            "stanica": postojece.get((iso3, naziv), {}).get("stanica", ""),
            "eea_stanica": postojece.get((iso3, naziv), {}).get("eea_stanica", ""),
        })
        time.sleep(0.2)

    with open(PUTANJA_DATA / "gradovi.csv", "w", encoding="utf-8", newline="") as f:
        pisac = csv.DictWriter(f, fieldnames=["iso3", "grad", "lat", "lon", "glavni_grad", "izvor",
                                               "waqi_stanica", "stanica", "eea_stanica"])
        pisac.writeheader()
        pisac.writerows(redovi)
    print(f"\nUpisano {len(redovi)} gradova u data/gradovi.csv")


if __name__ == "__main__":
    main()
