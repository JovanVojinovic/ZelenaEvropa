"""Eurostat API (SDMX-CSV, bez ključa)."""
import io
import logging

import pandas as pd
import requests

from app.pokazatelji import EU_KOD, POKAZATELJI

log = logging.getLogger(__name__)

ADRESA = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{skup}?format=SDMX-CSV"
EUROSTAT_EU = "EU27_2020"  # agregat EU27 (sastav od 2020.)


def preuzmi(drzave: list[dict], od_godine: int = 2000) -> pd.DataFrame:
    eurostat_u_iso3 = {d["eurostat"]: d["iso3"] for d in drzave}
    eurostat_u_iso3[EUROSTAT_EU] = EU_KOD
    rezultat = []
    for p in POKAZATELJI:
        dijelovi = p["izvorni"].split(":")
        if dijelovi[0] != "eurostat":
            continue
        skup, filter_tekst = dijelovi[1], dijelovi[2]
        log.info("Eurostat: preuzimam %s", skup)
        odgovor = requests.get(ADRESA.format(skup=skup), timeout=180)
        odgovor.raise_for_status()
        tabela = pd.read_csv(io.BytesIO(odgovor.content))

        for uslov in filter_tekst.split(","):
            kolona, vrijednost = uslov.split("=")
            tabela = tabela[tabela[kolona] == vrijednost]
        tabela = tabela[tabela["geo"].isin(eurostat_u_iso3) & tabela["OBS_VALUE"].notna()]
        tabela = tabela[tabela["TIME_PERIOD"].astype(int) >= od_godine]

        rezultat.append(pd.DataFrame({
            "iso3": tabela["geo"].map(eurostat_u_iso3),
            "godina": tabela["TIME_PERIOD"].astype(int),
            "pokazatelj": p["kod"],
            "vrijednost": tabela["OBS_VALUE"].astype(float),
            "jedinica": p["jedinica"],
            "izvor": p["izvor"],
        }))
    return pd.concat(rezultat, ignore_index=True)
