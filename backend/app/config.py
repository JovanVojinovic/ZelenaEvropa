"""Čita podešavanja iz .env fajla (u korijenu repozitorijuma) i iz promjenljivih okruženja."""
import os
from pathlib import Path

from dotenv import load_dotenv

KORIJEN = Path(__file__).resolve().parents[2]
PUTANJA_DATA = KORIJEN / "data"

# Na hostingu nema .env fajla: vrijednosti dolaze iz promjenljivih okruženja.
load_dotenv(KORIJEN / ".env")

# Podrazumijevana lokalna baza: zelena_evropa.db u korijenu repozitorijuma
_PODRAZUMIJEVANA_BAZA = "sqlite:///" + (KORIJEN / "zelena_evropa.db").as_posix()

DATABASE_URL = os.getenv("DATABASE_URL") or _PODRAZUMIJEVANA_BAZA
ENTSOE_TOKEN = os.getenv("ENTSOE_TOKEN", "")
OSVJEZI_KLJUC = os.getenv("OSVJEZI_KLJUC", "")
# Da li backend sam osvježava žive podatke (APScheduler jednom na sat i pri pokretanju).
# Isključiti (ne) ako osvježavanje radi samo spoljni okidač (POST /api/osvjezi).
OSVJEZAVANJE_U_POZADINI = os.getenv("OSVJEZAVANJE_U_POZADINI", "da").strip().lower() in ("da", "1", "true")
FRONTEND_URL = [
    adresa.strip()
    for adresa in os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")
    if adresa.strip()
]
