"""Uobičajeni dnevni ritam PM2.5 za gradove sa stanicom (Crna Gora), iz satnih EEA podataka -> tabela vazduh_ritam.

Jednokratno (ili povremeno) se pokreće sa računara tima, kao uvoz_godisnjih.py:
    cd backend
    pip install -r requirements-skripte.txt      # pyarrow, samo za ovu skriptu (ne ide na Render)
    python skripte\\uvoz_ritma_vazduha.py         # baza iz DATABASE_URL (lokalno SQLite)
    python skripte\\uvoz_ritma_vazduha.py --neon  # Neon, preko NEON_DATABASE_URL_DIRECT iz .env

Izvor: EEA Air Quality Download Service (https://eeadmz1-downloads-api-appservice.azurewebsites.net/),
skup 1 = „Up-To-Date" (UTD): neprovjereni satni podaci tekuće godine. Provjereni podaci (E1a, 2020–2025) za
Crnu Goru imaju samo dnevne vrijednosti, pa za ritam unutar dana ne služe. Stanice: kolona eea_stanica u
data/gradovi.csv (kodovi potvrđeni poređenjem vrijednosti sa OpenAQ, vidi docs/napredak.md).

U bazu ide samo gotov ritam (medijana po satu u danu, po sezoni), ne sirovi sati. Ništa se ne piše na disk.
"""
import csv
import io
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from dotenv import dotenv_values

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

if "--neon" in sys.argv:
    _neon = dotenv_values(Path(__file__).resolve().parents[2] / ".env").get("NEON_DATABASE_URL_DIRECT")
    if not _neon:
        sys.exit("U .env nema NEON_DATABASE_URL_DIRECT")
    os.environ["DATABASE_URL"] = _neon

import pandas as pd  # noqa: E402
from sqlalchemy import delete  # noqa: E402

from app.config import PUTANJA_DATA  # noqa: E402
from app.db import SesijaLokalna, engine  # noqa: E402
from app.modeli import VazduhRitam  # noqa: E402
from app.referentni_podaci import napravi_tabele  # noqa: E402
from app.servisi.vazduh import izracunaj_ritam, mala_razlika_ritma, prozor_ritma  # noqa: E402
from app.vrijeme import zona  # noqa: E402

log = logging.getLogger("uvoz_ritma")

API_LISTA = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/ParquetFile/urls"
SKUP_UTD = 1
# Vrijeme u EEA fajlovima (kolona Start) nema oznaku zone. Pretpostavka: UTC (poklapa se sa OpenAQ, koji isti
# sat označava krajem: EEA Start 05:00 = OpenAQ 06:00Z). OTVORENO PITANJE (docs/napredak.md): provjeriti
# poređenjem sa WAQI mjerenjima kad EEA ponovo objavljuje; ako je UTC+1, ovdje upisati 1.
EEA_POMAK_OD_UTC_SATI = 0
IZVOR = ("EEA Air Quality Download Service, neprovjereni satni podaci (UTD), stanica {kod}; "
         "operater: Agencija za zaštitu životne sredine CG")


def stanice_iz_csv() -> dict[str, tuple[str, str]]:
    """EEA kod stanice -> (iso3, grad), iz data/gradovi.csv (kolona eea_stanica)."""
    with open(PUTANJA_DATA / "gradovi.csv", encoding="utf-8", newline="") as f:
        return {r["eea_stanica"].strip(): (r["iso3"], r["grad"]) for r in csv.DictReader(f)
                if (r.get("eea_stanica") or "").strip()}


def adrese_fajlova(godina: int) -> list[str]:
    tijelo = {"countries": ["ME"], "cities": [], "pollutants": ["PM2.5"], "dataset": SKUP_UTD,
              "dateTimeStart": f"{godina}-01-01T00:00:00Z", "dateTimeEnd": f"{godina + 1}-01-01T00:00:00Z",
              "aggregationType": "hour"}
    odgovor = requests.post(API_LISTA, json=tijelo, timeout=120)
    odgovor.raise_for_status()
    return [r.strip() for r in odgovor.text.lstrip("﻿").splitlines()[1:] if r.strip()]


def satna_mjerenja(sadrzaj: bytes) -> list[tuple[datetime, float]]:
    """Parquet fajl jedne stanice -> važeći satni podaci: (početak sata u UTC, PM2.5 µg/m³)."""
    d = pd.read_parquet(io.BytesIO(sadrzaj))
    d = d[(d["AggType"] == "hour") & (d["Validity"] == 1) & d["Value"].notna()]
    d = d[d["Value"].astype(float) >= 0]
    pomak = timedelta(hours=EEA_POMAK_OD_UTC_SATI)
    return [((pd.Timestamp(t).to_pydatetime() - pomak).replace(tzinfo=timezone.utc), float(v))
            for t, v in zip(d["Start"], d["Value"])]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        import pyarrow  # noqa: F401
    except ImportError:
        sys.exit("Nedostaje pyarrow: pip install -r requirements-skripte.txt")
    log.info("Ciljna baza: %s", engine.url.get_backend_name())
    napravi_tabele()
    stanice = stanice_iz_csv()
    godina = datetime.now(timezone.utc).year
    tz = zona("Europe/Podgorica")

    mjerenja: dict[str, list] = {kod: [] for kod in stanice}
    for adresa in adrese_fajlova(godina):
        kod = next((k for k in stanice if f"SPO-{k}_" in adresa), None)
        if kod is None:
            continue
        odgovor = requests.get(adresa, timeout=180)
        odgovor.raise_for_status()
        mjerenja[kod].extend(satna_mjerenja(odgovor.content))

    with SesijaLokalna() as sesija:
        for kod, (iso3, grad) in stanice.items():
            jedinstvena = sorted(dict(mjerenja[kod]).items())  # isti sat iz dva fajla samo jednom
            ritam = izracunaj_ritam(jedinstvena, tz)
            if not ritam:
                log.warning("%s (%s): nema dovoljno podataka za ritam (%d sati); stari ritam ostaje", grad, kod,
                            len(jedinstvena))
                continue
            sesija.execute(delete(VazduhRitam).where(VazduhRitam.iso3 == iso3, VazduhRitam.grad == grad))
            for sezona, r in ritam.items():
                for sat in range(24):
                    sesija.add(VazduhRitam(iso3=iso3, grad=grad, sezona=sezona, sat=sat,
                                           medijana_pm2_5=r.medijane[sat], broj_sati=r.broj_sati[sat],
                                           period_od=r.period_od, period_do=r.period_do,
                                           opis_perioda=r.opis_perioda, stanica=kod, izvor=IZVOR.format(kod=kod)))
                naj, najg = prozor_ritma(r.medijane), prozor_ritma(r.medijane, najbolji=False)
                log.info("%s %s (%s): %d sati, najbolje %02d–%02d h, najgore %02d–%02d h%s", grad, sezona,
                         r.opis_perioda, sum(r.broj_sati.values()), *naj, *najg,
                         ", nema velike razlike između sati" if mala_razlika_ritma(r.medijane) else "")
        sesija.commit()
    log.info("Gotovo.")


if __name__ == "__main__":
    main()
