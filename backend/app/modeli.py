"""Tabele baze."""
from sqlalchemy import Boolean, Float, Integer, String, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Baza


class Drzava(Baza):
    """Jedna od 40 država sa svim varijantama kodova (učitava se iz data/drzave.csv)."""
    __tablename__ = "drzave"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    iso2: Mapped[str] = mapped_column(String(2))
    naziv: Mapped[str] = mapped_column(String(64))
    eurostat: Mapped[str] = mapped_column(String(4))
    worldbank: Mapped[str] = mapped_column(String(4))
    owid: Mapped[str] = mapped_column(String(12))
    ne_a3: Mapped[str] = mapped_column(String(4))  # Natural Earth ADM0_A3
    eic: Mapped[str | None] = mapped_column(String(20), nullable=True)  # ENTSO-E
    status: Mapped[str] = mapped_column(String(20))  # clanica_eu / zapadni_balkan / kandidat / van_eu


class Pokazatelj(Baza):
    """Opis pokazatelja (naziv, jedinica, da li je veće bolje, izvor)."""
    __tablename__ = "pokazatelji"

    kod: Mapped[str] = mapped_column(String(64), primary_key=True)
    naziv: Mapped[str] = mapped_column(String(128))
    jedinica: Mapped[str] = mapped_column(String(32))
    vece_je_bolje: Mapped[bool] = mapped_column(Boolean)
    izvor: Mapped[str] = mapped_column(String(256))
    opis: Mapped[str] = mapped_column(String(512))
    na_mapi: Mapped[bool] = mapped_column(Boolean, default=False)
    # Zbirna veličina (npr. ukupni CO₂, broj stanovnika): ne poredi se sa agregatom EU
    zbirni: Mapped[bool] = mapped_column(Boolean, default=False)
    redosljed: Mapped[int] = mapped_column(Integer, default=0)


class Cilj(Baza):
    """Cilj za 2030. iz data/ciljevi.csv. iso3 = 'EU27' za zajednički cilj EU (važi za EU u cjelini)."""
    __tablename__ = "ciljevi"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    pokazatelj: Mapped[str] = mapped_column(String(64), primary_key=True)
    ciljna_godina: Mapped[int] = mapped_column(Integer, primary_key=True)
    ciljna_vrijednost: Mapped[float] = mapped_column(Float)
    vrsta_cilja: Mapped[str] = mapped_column(String(20))  # pojedinacni / zajednicki_EU
    izvor: Mapped[str] = mapped_column(String(256))
    link: Mapped[str] = mapped_column(String(256))


class GodisnjaVrijednost(Baza):
    """Godišnji pokazatelj u dugom formatu. iso3 = 'EU27' za prosjek EU."""
    __tablename__ = "godisnje_vrijednosti"
    __table_args__ = (
        UniqueConstraint("iso3", "godina", "pokazatelj", name="uq_godisnja"),
        Index("ix_godisnja_pokazatelj", "pokazatelj", "iso3"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    godina: Mapped[int] = mapped_column(Integer)
    pokazatelj: Mapped[str] = mapped_column(String(64))
    vrijednost: Mapped[float] = mapped_column(Float)
    jedinica: Mapped[str] = mapped_column(String(32))
    izvor: Mapped[str] = mapped_column(String(256))
