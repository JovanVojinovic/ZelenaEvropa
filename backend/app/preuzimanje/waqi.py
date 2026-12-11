"""Preuzimanje mjerenja PM2.5 sa stanica preko WAQI API-ja (World Air Quality Index, aqicn.org).

Dokumentacija: https://aqicn.org/json-api/doc/
- Token iz .env (WAQI_TOKEN); besplatan, za nekomercijalnu upotrebu, uz navođenje izvora (WAQI i operater stanice).
- Stanica se traži direktno po ID-u (`/feed/@<uid>/`), ručno upareno u data/gradovi.csv. Pretraga po oblasti
  (`/map/bounds`) ne vraća uvijek sve stanice (npr. Podgorica UB je nema), a senzore građana ne koristimo.
- Čita se samo `iaqi.pm25.v` (US AQI za PM2.5), ne ukupni indeks (`aqi`), koji može biti od drugog zagađivača.
- WAQI daje samo posljednje mjerenje stanice (bez istorije).
"""
import logging
from dataclasses import dataclass
from datetime import datetime, timezone

import requests

log = logging.getLogger(__name__)

API_ADRESA = "https://api.waqi.info/feed/@{uid}/"
ROK_S = 15


class GreskaWaqi(Exception):
    """Greška pri pozivu WAQI (poruka nikad ne sadrži token)."""


@dataclass(frozen=True)
class MjerenjeStanice:
    stanica_id: str
    naziv: str
    vrijeme: datetime  # vrijeme mjerenja kako ga stanica objavi, UTC
    us_aqi_pm2_5: float


def _bez_tokena(tekst: str, token: str) -> str:
    return tekst.replace(token, "***") if token else tekst


def parsiraj_odgovor(podaci: dict, uid: str) -> MjerenjeStanice | None:
    """Odgovor `/feed/@uid/` -> mjerenje PM2.5, ili None ako stanica trenutno nema PM2.5.

    Greška (GreskaWaqi) ako odgovor nije „ok" (npr. pogrešan token ili nepoznata stanica).
    """
    if podaci.get("status") != "ok":
        raise GreskaWaqi(f"stanica {uid}: {str(podaci.get('data'))[:100]}")
    d = podaci.get("data") or {}
    pm25 = ((d.get("iaqi") or {}).get("pm25") or {}).get("v")
    iso = (d.get("time") or {}).get("iso")
    if not isinstance(pm25, (int, float)) or isinstance(pm25, bool) or pm25 < 0 or not iso:
        return None
    vrijeme = datetime.fromisoformat(iso)
    if vrijeme.tzinfo is None:  # WAQI uvijek šalje zonu; bez nje ne znamo pravo vrijeme
        return None
    return MjerenjeStanice(stanica_id=str(uid), naziv=str((d.get("city") or {}).get("name") or uid),
                           vrijeme=vrijeme.astimezone(timezone.utc), us_aqi_pm2_5=float(pm25))


def preuzmi_stanicu(uid: str, token: str) -> MjerenjeStanice | None:
    """Posljednje mjerenje PM2.5 jedne stanice (None ako stanica nema PM2.5)."""
    if not token:
        raise GreskaWaqi("nema WAQI_TOKEN")
    try:
        odgovor = requests.get(API_ADRESA.format(uid=uid), params={"token": token}, timeout=ROK_S)
    except requests.RequestException as e:
        # poruka greške iz requests-a sadrži adresu sa tokenom, pa se token uklanja
        raise GreskaWaqi(f"stanica {uid}: mrežna greška ({_bez_tokena(str(e), token)[:150]})") from None
    if odgovor.status_code != 200:
        raise GreskaWaqi(f"stanica {uid}: HTTP {odgovor.status_code}")
    try:
        podaci = odgovor.json()
    except ValueError:
        raise GreskaWaqi(f"stanica {uid}: odgovor nije JSON") from None
    return parsiraj_odgovor(podaci, uid)
