"""Struja za Veliku Britaniju: NESO Carbon Intensity API (https://api.carbonintensity.org.uk, bez ključa, CC BY 4.0).

Zašto: ENTSO-E posle Brexita (od 2021) ne objavljuje proizvodnju za Veliku Britaniju.

Šta se koristi:
  - /generation/{od}/{do}: stvarni miks proizvodnje po gorivu, u % (ne MW), po pola sata;
  - /regional/intensity/{od}/{do}: prognoza miksa po gorivu za regione; region 18 („GB") je cijela
    Velika Britanija, do 48 h unaprijed (i za protekle sate, što treba za usklađivanje procjene).
NESO-ov sopstveni intenzitet se NE koristi: intenzitet računamo sami, našim IPCC faktorima i bez uvoza,
da bude uporediv sa ostalim državama. Velika Britanija = Engleska, Škotska i Vels (bez Sjeverne Irske).

Gorivo se prevodi u ENTSO-E šifru izvora, pa dalje sve ide istim kodom kao za ENTSO-E (satni prosjeci,
potpuni sati, intenzitet, dnevni profil). Vrijednosti su udjeli u % (ne MW).
"""
import logging
from datetime import datetime, timedelta, timezone

import requests

from app.preuzimanje.entsoe import Tacka

log = logging.getLogger(__name__)

API_ADRESA = "https://api.carbonintensity.org.uk"
REGION_GB = 18  # „GB" u regionalnim podacima = cijela Velika Britanija
POLA_SATA = timedelta(minutes=30)

# NESO gorivo -> ENTSO-E šifra izvora (za emisioni faktor iz data/emisioni_faktori.csv).
# Uvoz („imports") se izostavlja: računa se samo proizvodnja u zemlji, kao i za ostale države.
GORIVO_U_SIFRU = {
    "biomass": "B01",  # biomasa
    "coal": "B05",  # kameni ugalj
    "gas": "B04",  # prirodni gas
    "nuclear": "B14",  # nuklearna
    "hydro": "B11",  # hidroelektrane (isti faktor kao akumulacione)
    "solar": "B16",  # sunce
    "wind": "B18",  # vjetar: NESO ne razdvaja kopno i more; faktor za vjetar na moru (12 g, na kopnu 11 g)
    "other": "B20",  # ostalo
}
# Nazivi za prikaz kad se izvor odnosi na NESO gorivo (naziv ENTSO-E šifre bi bio netačan, npr. „vjetar na moru")
NAZIVI = {"B05": "ugalj", "B11": "hidroelektrane", "B18": "vjetar (na kopnu i moru)"}

IZVOR = "NESO Carbon Intensity API (CC BY 4.0)"
NAPOMENA = "Velika Britanija, bez Sjeverne Irske."


class GreskaNeso(Exception):
    """NESO API ne odgovara ili je odgovor neočekivan."""


def _vrijeme(tekst: str) -> datetime:
    """'2026-12-08T16:30Z' -> datetime u UTC."""
    return datetime.strptime(tekst, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)


def _format(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def u_tacke(periodi: list[dict]) -> list[Tacka]:
    """Periodi od pola sata sa miksom ({from, to, generationmix: [{fuel, perc}]}) -> tačke po šifri izvora.

    Uvoz i nepoznata goriva se preskaču. Vrijednost tačke je udio u % (u polju mw, jer dalje ide istim
    putem kao ENTSO-E; satni prosjek dvije polovine sata je udio u tom satu).
    """
    tacke = []
    for p in periodi:
        pocetak = _vrijeme(p["from"])
        trajanje = _vrijeme(p["to"]) - pocetak
        for g in p.get("generationmix") or []:
            sifra = GORIVO_U_SIFRU.get(g.get("fuel"))
            if sifra is None or g.get("perc") is None:
                continue
            tacke.append(Tacka(sifra, pocetak, trajanje, float(g["perc"]), False))
    return tacke


def periodi_regiona(podaci: list[dict], region: int = REGION_GB) -> list[dict]:
    """Iz regionalnog odgovora ({from, to, regions: [...]}) uzima periode jednog regiona."""
    rezultat = []
    for p in podaci:
        r = next((x for x in p.get("regions", []) if x.get("regionid") == region), None)
        if r:
            rezultat.append({"from": p["from"], "to": p["to"], "generationmix": r.get("generationmix")})
    return rezultat


def _get(putanja: str) -> list[dict]:
    try:
        odgovor = requests.get(f"{API_ADRESA}{putanja}", headers={"Accept": "application/json"}, timeout=60)
    except requests.RequestException as e:
        raise GreskaNeso(f"mrežna greška ({type(e).__name__})") from e
    if odgovor.status_code != 200:
        raise GreskaNeso(f"HTTP {odgovor.status_code}")
    try:
        podaci = odgovor.json()["data"]
    except (ValueError, KeyError) as e:
        raise GreskaNeso("neočekivan odgovor") from e
    return podaci if isinstance(podaci, list) else [podaci]


def preuzmi_proizvodnju(od: datetime, do: datetime) -> list[Tacka]:
    """Stvarni miks proizvodnje (udjeli u %) po pola sata, od `od` do `do` (UTC)."""
    return u_tacke(_get(f"/generation/{_format(od)}/{_format(do)}"))


def preuzmi_prognozu_miksa(od: datetime, do: datetime) -> list[Tacka]:
    """Prognoza miksa za cijelu Veliku Britaniju (region 18), po pola sata, od `od` do `do` (najviše ~48 h
    unaprijed; stiže i za protekle sate)."""
    return u_tacke(periodi_regiona(_get(f"/regional/intensity/{_format(od)}/{_format(do)}")))
