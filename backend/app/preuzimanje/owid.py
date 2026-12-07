"""Our World in Data: CSV fajlovi sa GitHub-a (CO₂ i energija)."""
import io
import logging

import pandas as pd
import requests

from app.pokazatelji import EU_KOD, POKAZATELJI

log = logging.getLogger(__name__)

ADRESE = {
    "owid_co2": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv",
    "owid_energija": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv",
}
# Kosovo u OWID fajlovima nema iso_code, pa ga prepoznajemo po nazivu
NAZIVI_BEZ_KODA = {"Kosovo": "OWID_KOS", "European Union (27)": EU_KOD}


def preuzmi(drzave: list[dict], od_godine: int = 2000) -> pd.DataFrame:
    """Vraća dugi format: iso3, godina, pokazatelj, vrijednost, jedinica, izvor."""
    owid_u_iso3 = {d["owid"]: d["iso3"] for d in drzave}
    owid_u_iso3[EU_KOD] = EU_KOD
    rezultat = []
    for skup, adresa in ADRESE.items():
        log.info("OWID: preuzimam %s", skup)
        odgovor = requests.get(adresa, timeout=120)
        odgovor.raise_for_status()
        tabela = pd.read_csv(io.BytesIO(odgovor.content), low_memory=False)
        for naziv, kod in NAZIVI_BEZ_KODA.items():
            tabela.loc[tabela["country"] == naziv, "iso_code"] = kod
        tabela = tabela[tabela["iso_code"].isin(owid_u_iso3) & (tabela["year"] >= od_godine)]

        for p in POKAZATELJI:
            izvor_skup, kolona = p["izvorni"].split(":", 1)
            if izvor_skup != skup:
                continue
            dio = tabela[["iso_code", "year", kolona]].dropna()
            rezultat.append(pd.DataFrame({
                "iso3": dio["iso_code"].map(owid_u_iso3),
                "godina": dio["year"].astype(int),
                "pokazatelj": p["kod"],
                "vrijednost": dio[kolona].astype(float),
                "jedinica": p["jedinica"],
                "izvor": p["izvor"],
            }))
    return pd.concat(rezultat, ignore_index=True)
