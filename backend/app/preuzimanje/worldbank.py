"""World Bank API (JSON, bez ključa)."""
import logging

import pandas as pd
import requests

from app.pokazatelji import EU_KOD, POKAZATELJI

log = logging.getLogger(__name__)

ADRESA = "https://api.worldbank.org/v2/country/{drzave}/indicator/{indikator}"
WB_EU = "EUU"  # agregat Evropske unije u World Bank-u


def preuzmi(drzave: list[dict], od_godine: int = 2000, do_godine: int = 2100) -> pd.DataFrame:
    wb_u_iso3 = {d["worldbank"]: d["iso3"] for d in drzave}
    wb_u_iso3[WB_EU] = EU_KOD
    kodovi = ";".join(wb_u_iso3)
    rezultat = []
    for p in POKAZATELJI:
        izvor_skup, indikator = p["izvorni"].split(":", 1)
        if izvor_skup != "wb":
            continue
        log.info("World Bank: preuzimam %s", indikator)
        odgovor = requests.get(
            ADRESA.format(drzave=kodovi, indikator=indikator),
            params={"format": "json", "per_page": 20000, "date": f"{od_godine}:{do_godine}"},
            timeout=120,
        )
        odgovor.raise_for_status()
        podaci = odgovor.json()
        if len(podaci) < 2 or not podaci[1]:
            log.warning("World Bank: nema podataka za %s", indikator)
            continue
        redovi = [
            {
                "iso3": wb_u_iso3[r["countryiso3code"]],
                "godina": int(r["date"]),
                "pokazatelj": p["kod"],
                "vrijednost": float(r["value"]),
                "jedinica": p["jedinica"],
                "izvor": p["izvor"],
            }
            for r in podaci[1]
            if r["value"] is not None and r["countryiso3code"] in wb_u_iso3
        ]
        rezultat.append(pd.DataFrame(redovi))
    return pd.concat(rezultat, ignore_index=True)
