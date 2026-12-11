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

if _url.startswith("sqlite"):
    engine = create_engine(_url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(
        _url,
        # Neon pooled adresa ide preko PgBouncer-a (transaction mode): bez pripremljenih upita
        connect_args={"prepare_threshold": None},
        # Konekcija u pool-u ne drži Neon budnim: pri vraćanju u pool SQLAlchemy radi rollback, pa konekcija miruje
        # van transakcije, a Neon budnim drži samo „idle in transaction" (docs: Scale to zero). Zato se sesije uvijek
        # zatvaraju (with / daj_sesiju) i nijedna ne ostaje otvorena dok se čeka eksterni API.
        pool_pre_ping=True,  # Neon gasi neaktivne konekcije; provjera prije upotrebe
        pool_recycle=300,
        pool_size=3,  # mala baza (0,25 CU) i mali server: malo konekcija je dovoljno
        max_overflow=2,
    )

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
