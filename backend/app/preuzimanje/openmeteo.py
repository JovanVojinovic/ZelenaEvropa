"""Preuzimanje kvaliteta vazduha sa Open-Meteo Air Quality API-ja (bez ključa).

Dokumentacija: https://open-meteo.com/en/docs/air-quality-api
- Model: CAMS European Air Quality Forecast (~11 km), zato `domains=cams_europe`.
- Više gradova u jednom pozivu: koordinate odvojene zarezom; odgovor je tada lista objekata,
  istim redom kao koordinate.
- Vremena se traže u UTC (`timezone=GMT`).
- Besplatan API je samo za nekomercijalnu upotrebu (do 10.000 poziva dnevno); podaci CC BY 4.0
  (navodi se CAMS i Open-Meteo).
"""
import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from app.servisi.vazduh import glavni_zagadjivac

log = logging.getLogger(__name__)

API_ADRESA = "https://air-quality-api.open-meteo.com/v1/air-quality"
# Podindeksi evropskog indeksa po zagađivaču (ukupni indeks = najveći od njih): koji zagađivač određuje indeks
PODINDEKSI = {
    "pm2_5": "european_aqi_pm2_5", "pm10": "european_aqi_pm10", "no2": "european_aqi_nitrogen_dioxide",
    "o3": "european_aqi_ozone", "so2": "european_aqi_sulphur_dioxide",
}
PROMJENLJIVE = ("european_aqi", "pm2_5", "pm10", *PODINDEKSI.values())
NAJVISE_GRADOVA_PO_POZIVU = 50  # kraća adresa (URL) i manji odgovor; svi gradovi staju u 2 poziva
BROJ_POKUSAJA = 3


class GreskaOpenMeteo(Exception):
    """Greška pri pozivu Open-Meteo."""


@dataclass
class SatVazduha:
    vrijeme: datetime  # početak sata, UTC
    european_aqi: float | None
    pm2_5: float | None
    pm10: float | None
    glavni_zagadjivac: str | None = None  # pm2_5 / pm10 / no2 / o3 / so2 (najveći podindeks)


def _vrijeme(tekst: str) -> datetime:
    # Format npr. "2026-12-08T13:00" (GMT)
    return datetime.strptime(tekst, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)


def parsiraj_odgovor(podaci: dict) -> list[SatVazduha]:
    """Jedan objekat odgovora (jedan grad) -> lista sati."""
    satno = podaci["hourly"]
    sati = []
    for i, t in enumerate(satno["time"]):
        aqi = satno["european_aqi"][i]
        # stariji odgovor (ili test) bez podindeksa: glavni zagađivač ostaje nepoznat
        podindeksi = {z: (satno.get(kljuc) or [None] * (i + 1))[i] for z, kljuc in PODINDEKSI.items()}
        sati.append(SatVazduha(
            vrijeme=_vrijeme(t),
            european_aqi=aqi,
            pm2_5=satno["pm2_5"][i],
            pm10=satno["pm10"][i],
            glavni_zagadjivac=glavni_zagadjivac(podindeksi) if aqi is not None else None,
        ))
    return sati


def _jedan_poziv(koordinate: list[tuple[float, float]], prosli_dani: int, dani_prognoze: int) -> list[list[SatVazduha]]:
    parametri = {
        "latitude": ",".join(f"{lat:.4f}" for lat, _ in koordinate),
        "longitude": ",".join(f"{lon:.4f}" for _, lon in koordinate),
        "hourly": ",".join(PROMJENLJIVE),
        "past_days": prosli_dani,
        "forecast_days": dani_prognoze,
        "timezone": "GMT",
        "domains": "cams_europe",
    }
    greska = ""
    for pokusaj in range(1, BROJ_POKUSAJA + 1):
        if pokusaj > 1:
            time.sleep(3 * (pokusaj - 1))
        try:
            odgovor = requests.get(API_ADRESA, params=parametri, timeout=60)
        except requests.RequestException as e:
            greska = f"mrežna greška: {e}"
            continue
        if odgovor.status_code == 429 or odgovor.status_code >= 500:
            greska = f"HTTP {odgovor.status_code}"
            continue
        if odgovor.status_code != 200:
            raise GreskaOpenMeteo(f"HTTP {odgovor.status_code}: {odgovor.text[:200]}")
        podaci = odgovor.json()
        # Za jednu koordinatu odgovor je objekat, za više lista
        lista = podaci if isinstance(podaci, list) else [podaci]
        if len(lista) != len(koordinate):
            raise GreskaOpenMeteo(f"očekivano {len(koordinate)} gradova, stiglo {len(lista)}")
        return [parsiraj_odgovor(p) for p in lista]
    raise GreskaOpenMeteo(f"{greska} (posle {BROJ_POKUSAJA} pokušaja)")


def preuzmi_vazduh(koordinate: list[tuple[float, float]], prosli_dani: int = 1,
                   dani_prognoze: int = 2) -> list[list[SatVazduha]]:
    """Vazduh po satu za listu (lat, lon): prošli dani + prognoza (danas i sjutra). Rezultat je istim redom."""
    rezultat: list[list[SatVazduha]] = []
    for i in range(0, len(koordinate), NAJVISE_GRADOVA_PO_POZIVU):
        rezultat.extend(_jedan_poziv(koordinate[i:i + NAJVISE_GRADOVA_PO_POZIVU], prosli_dani, dani_prognoze))
    return rezultat
