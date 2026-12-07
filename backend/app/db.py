"""SQLAlchemy engine i sesija. Ista logika za SQLite (lokalno) i Postgres (Neon)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL


def _sredi_url(url: str) -> str:
    """Neon daje 'postgresql://...'; za psycopg 3 SQLAlchemy traži 'postgresql+psycopg://'."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


_url = _sredi_url(DATABASE_URL)
_dodatno = {"check_same_thread": False} if _url.startswith("sqlite") else {}

engine = create_engine(_url, connect_args=_dodatno, pool_pre_ping=True)
SesijaLokalna = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Baza(DeclarativeBase):
    """Osnovna klasa za sve tabele (modeli.py)."""


def daj_sesiju():
    """FastAPI zavisnost: otvara sesiju za jedan zahtjev i zatvara je na kraju."""
    sesija = SesijaLokalna()
    try:
        yield sesija
    finally:
        sesija.close()
