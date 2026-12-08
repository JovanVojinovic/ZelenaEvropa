"""Struja za Dansku: Energinet, Energi Data Service (https://api.energidataservice.dk, bez ključa, CC BY 4.0).

Zašto: ENTSO-E od 4. 11. 2026. ne objavljuje proizvodnju za Dansku (ni za DK1 ni za DK2). Prognoze
potrošnje i vjetra/sunca za Dansku i dalje stižu sa ENTSO-E, pa se odavde uzima samo stvarna proizvodnja.

Skup podataka „Generation per Production Type and Exchange" (GenerationProdTypeExchange): proizvodnja po
gorivu, po satu, za zone DK1 (zapad) i DK2 (istok). Vrijednosti su MWh u satu, tj. prosječna snaga u MW,
isto kao kod ENTSO-E. Dvije zone se sabiraju u Dansku; sat se upisuje samo kad su stigle obje zone.
Razmjena struje sa susjedima (uvoz/izvoz) i Energinet-ov sopstveni intenzitet (CO2PerkWh) se NE koriste:
intenzitet računamo sami, našim IPCC faktorima i bez uvoza, da bude uporediv sa ostalim državama.

Gorivo se prevodi u ENTSO-E šifru izvora, pa dalje sve ide istim kodom kao za ENTSO-E.
"""
import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

from app.preuzimanje.entsoe import Tacka

log = logging.getLogger(__name__)

API_ADRESA = "https://api.energidataservice.dk/dataset/GenerationProdTypeExchange"
ZONE = ("DK1", "DK2")
SAT = timedelta(hours=1)

# Kolona Energinet-a -> ENTSO-E šifra izvora (za emisioni faktor iz data/emisioni_faktori.csv).
# Izostavljeno: razmjena (Exchange*, uvoz/izvoz), potrošnja (GrossCon), sunce za sopstvenu potrošnju
# (SolarPowerSelfCon: procjena modela, ne isporučuje se u mrežu; ENTSO-E ga takođe ne broji).
KOLONA_U_SIFRU = {
    "Biomass": "B01",  # biomasa
    "Biogas": "B01",  # biogas se, kao kod ENTSO-E, broji u biomasu
    "FossilGas": "B04",  # prirodni gas
    "FossilHardCoal": "B05",  # kameni ugalj
    "FossilOil": "B06",  # nafta
    "HydroPower": "B11",  # hidroelektrane (u Danskoj skoro nula)
    "SolarPower": "B16",  # sunce
    "Waste": "B17",  # otpad
    "OffshoreWindPower": "B18",  # vjetar na moru
    "OnshoreWindPower": "B19",  # vjetar na kopnu
}
# Nazivi za prikaz kad se izvor odnosi na Energinet kolonu (naziv ENTSO-E šifre bi bio netačan)
NAZIVI = {"B01": "biomasa i biogas", "B11": "hidroelektrane"}

IZVOR = "Energinet, Energi Data Service (CC BY 4.0, www.energidataservice.dk)"
NAPOMENA = "Danska, zbir zona DK1 i DK2."


class GreskaEnerginet(Exception):
    """Energi Data Service ne odgovara ili je odgovor neočekivan."""


def _vrijeme(tekst: str) -> datetime:
    """'2026-12-08T17:00:00' (UTC) -> datetime u UTC."""
    return datetime.fromisoformat(tekst).replace(tzinfo=timezone.utc)


def _format(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")


def u_tacke(zapisi: list[dict]) -> list[Tacka]:
    """Zapisi po zoni i satu -> satne tačke po šifri izvora (zbir DK1 + DK2, u MW).

    Sat u kom nisu stigle obje zone se preskače (stiže pri sljedećem osvježavanju). Negativne vrijednosti
    (biogas povremeno prijavljuje malo negativnu vrijednost, tj. sopstvenu potrošnju elektrane) računaju
    se kao 0. Prazne vrijednosti (null) se preskaču.
    """
    po_zoni: dict[datetime, dict[str, dict]] = defaultdict(dict)
    for z in zapisi:
        if z.get("PriceArea") in ZONE and z.get("TimeUTC"):
            po_zoni[_vrijeme(z["TimeUTC"])][z["PriceArea"]] = z  # isti sat dvaput: važi posljednji

    tacke = []
    for sat, zone in sorted(po_zoni.items()):
        if set(zone) != set(ZONE):
            continue
        zbir: dict[str, float] = defaultdict(float)
        for z in zone.values():
            for kolona, sifra in KOLONA_U_SIFRU.items():
                vrijednost = z.get(kolona)
                if vrijednost is not None:
                    zbir[sifra] += max(float(vrijednost), 0.0)
        tacke += [Tacka(sifra, sat, SAT, mw) for sifra, mw in zbir.items()]
    return tacke


def preuzmi_proizvodnju(od: datetime, do: datetime) -> list[Tacka]:
    """Proizvodnja Danske po izvorima, po satu, od `od` do `do` (UTC; `do` nije uključen). Jedan poziv."""
    parametri = {"start": _format(od), "end": _format(do), "timezone": "UTC", "limit": 0,
                 "columns": ",".join(["TimeUTC", "PriceArea", *KOLONA_U_SIFRU])}
    try:
        odgovor = requests.get(API_ADRESA, params=parametri, timeout=60)
    except requests.RequestException as e:
        raise GreskaEnerginet(f"mrežna greška ({type(e).__name__})") from e
    if odgovor.status_code != 200:
        # 429 = previše zahtjeva u kratkom roku; pokušava se pri sljedećem osvježavanju
        raise GreskaEnerginet(f"HTTP {odgovor.status_code}")
    try:
        zapisi = odgovor.json()["records"]
    except (ValueError, KeyError) as e:
        raise GreskaEnerginet("neočekivan odgovor") from e
    return u_tacke(zapisi)
