"""Ulazna tačka backenda (FastAPI)."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import FRONTEND_URL

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="Zelena Evropa API",
    description="Interaktivna platforma o Zelenoj agendi sa podacima uživo.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_URL,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
