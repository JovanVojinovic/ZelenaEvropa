"""Ulazna tačka backenda (FastAPI)."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.api import drzave, pokazatelji, put_i_masina
from app.config import FRONTEND_URL
from app.db import SesijaLokalna
from app.referentni_podaci import napravi_tabele, sinhronizuj_referentne_tabele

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
    yield


app = FastAPI(
    title="Zelena Evropa API",
    description="Interaktivna platforma o Zelenoj agendi sa podacima uživo.",
    version="0.2.0",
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
