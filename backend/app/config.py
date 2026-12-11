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



def _sqlite_od_korijena(url: str) -> str:
    """Relativnu SQLite putanju (sqlite:///./zelena_evropa.db) veže za korijen repozitorijuma.

    Inače bi zavisila od foldera iz kog se program pokrene: pokreni.py podiže backend iz backend/,
    a uvoz se često pokreće iz korijena, pa bi to bile dvije različite baze.
    """
    prefiks = "sqlite:///"
    if not url.startswith(prefiks):
        return url
    putanja = url[len(prefiks):]
    if not putanja or putanja == ":memory:" or Path(putanja).is_absolute():
        return url
    return prefiks + (KORIJEN / putanja).resolve().as_posix()


DATABASE_URL = _sqlite_od_korijena(os.getenv("DATABASE_URL") or _PODRAZUMIJEVANA_BAZA)
ENTSOE_TOKEN = os.getenv("ENTSOE_TOKEN", "")
OSVJEZI_KLJUC = os.getenv("OSVJEZI_KLJUC", "")
# Token za WAQI (api.waqi.info): mjerenja stanica Agencije za zaštitu životne sredine CG. Bez tokena se
# stanice preskaču i prikazuje se samo model (aplikacija radi i bez njega).
WAQI_TOKEN = os.getenv("WAQI_TOKEN", "").strip()
# EPA tabela prelomnih tačaka za preračun US AQI -> PM2.5 µg/m³: "2024" (važeća) ili "2012" (stara).
# Otvoreno pitanje: koju tabelu WAQI koristi (provjera kad EEA ponovo objavljuje, vidi docs/napredak.md).
EPA_TABELA_PM25 = os.getenv("EPA_TABELA_PM25", "2024").strip()
# Da li backend sam osvježava žive podatke (APScheduler jednom na sat i pri pokretanju).
# Isključiti (ne) ako osvježavanje radi samo spoljni okidač (POST /api/osvjezi).
OSVJEZAVANJE_U_POZADINI = os.getenv("OSVJEZAVANJE_U_POZADINI", "da").strip().lower() in ("da", "1", "true")
FRONTEND_URL = [
    adresa.strip()
    for adresa in os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")
    if adresa.strip()
]
