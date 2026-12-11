"""Ulazna tačka backenda (FastAPI)."""
import logging
from contextlib import asynccontextmanager
from datetime import timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.api import drzave, moj_dan, osvjezi, pokazatelji, put_i_masina, sada, vijesti, zagonetka
from app.config import FRONTEND_URL, OSVJEZAVANJE_U_POZADINI
from app.db import SesijaLokalna
from app.osvjezavanje import (
    osvjezi_samo_stanice, osvjezi_vijesti, osvjezi_zive_podatke, ponovi_struju_ako_nije_uspjela,
)
from app.referentni_podaci import napravi_tabele, sinhronizuj_referentne_tabele
from app.vrijeme import sada_utc

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


@asynccontextmanager
async def zivotni_ciklus(app: FastAPI):
    # Pri pokretanju: tabele i ručne tabele iz data/ (brzo, bez eksternih API-ja)
    try:
        napravi_tabele()
        with SesijaLokalna() as sesija:
            sinhronizuj_referentne_tabele(sesija)
    except Exception:
        log.exception("Priprema baze pri pokretanju nije uspjela")

    # Živi podaci: jednom na sat (20 min posle punog sata, jer ENTSO-E kasni ~1 h) i jednom odmah posle
    # pokretanja, u pozadini (start se ne blokira). Ako u bazi nema podataka za proteklih 7 dana,
    # osvježavanje ih samo dopuni (vidi app/osvjezavanje.py).
    raspored = None
    if OSVJEZAVANJE_U_POZADINI:
        raspored = BackgroundScheduler(timezone="UTC")
        raspored.add_job(osvjezi_zive_podatke, "cron", minute=20, id="zivi_podaci", max_instances=1, coalesce=True)
        raspored.add_job(osvjezi_zive_podatke, "date", run_date=sada_utc() + timedelta(seconds=5), id="zivi_na_startu")
        # Struja još jednom u hh:50, samo ako posljednje osvježavanje nije uspjelo (npr. ENTSO-E nije radio u hh:20)
        raspored.add_job(ponovi_struju_ako_nije_uspjela, "cron", minute=50, id="struja_ponovo", max_instances=1,
                         coalesce=True)
        # Vijesti (RSS): na 3 sata i jednom posle pokretanja (brzo, ~10 s)
        # Stanice (WAQI) na 20 minuta: u hh:20 ih preuzima osvježavanje vazduha, a u hh:00 i hh:40 ovaj posao
        # (Agencija objavljuje jednom na sat, ali u različito vrijeme; ovako se ne propušta nijedan sat)
        raspored.add_job(osvjezi_samo_stanice, "cron", minute="0,40", id="stanice", max_instances=1, coalesce=True)
        raspored.add_job(osvjezi_vijesti, "cron", hour="*/3", minute=40, id="vijesti", max_instances=1, coalesce=True)
        raspored.add_job(osvjezi_vijesti, "date", run_date=sada_utc() + timedelta(seconds=10), id="vijesti_na_startu")
        raspored.start()
        log.info("Raspored osvježavanja živih podataka i vijesti pokrenut")
    yield
    if raspored:
        raspored.shutdown(wait=False)


app = FastAPI(
    title="Zelena Evropa API",
    description="Interaktivna platforma o Zelenoj agendi sa podacima uživo.",
    version="0.3.0",
    lifespan=zivotni_ciklus,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_URL,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pokazatelji.ruter)
app.include_router(drzave.ruter)
app.include_router(put_i_masina.ruter)
app.include_router(sada.ruter)
app.include_router(moj_dan.ruter)
app.include_router(vijesti.ruter)
app.include_router(zagonetka.ruter)
app.include_router(osvjezi.ruter)


class OdgovorHealth(BaseModel):
    status: str


@app.get(
    "/health",
    response_model=OdgovorHealth,
    summary="Provjera da li backend radi",
    description="Vraća {\"status\": \"ok\"} bez pristupa bazi. Koristi se za provjeru hostinga i ping.",
    tags=["sistem"],
)
def health() -> OdgovorHealth:
    return OdgovorHealth(status="ok")
