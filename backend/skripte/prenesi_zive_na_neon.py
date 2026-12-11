"""Priprema Neon baze za podatke uživo i prenos posljednjih 7 dana iz lokalne baze.

Zašto: besplatni Render server ima malo memorije i gasi se posle 15 minuta, pa prvo punjenje od 7 dana
(oko 40 država sa ENTSO-E) tamo ne prolazi. Zato se 7 dana prenese sa računara tima, a server na
Renderu posle samo dopunjava sate koji fale (od posljednjeg sačuvanog sata).

Pokreće se sa računara tima, iz foldera backend:
    python skripte\\prenesi_zive_na_neon.py

Šta radi:
  1. na Neonu (NEON_DATABASE_URL_DIRECT iz .env) pravi tabele koje ne postoje i dodaje nove kolone;
  2. upisuje ručne tabele iz data/ (države, ciljevi, gradovi, uređaji, emisioni faktori, savjeti za vazduh);
  3. provjerava da svaka kolona iz modela postoji na Neonu;
  4. iz lokalne baze (DATABASE_URL iz .env, SQLite) prenosi struju (proizvodnja i prognoza) i vazduh
     za posljednjih 7 dana (i prognozu unaprijed) i stanje osvježavanja.
Na Neonu se prvo brišu redovi iz istog perioda, pa se skripta može pokrenuti više puta.
Adrese baza se nigdje ne ispisuju.
"""
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path

from dotenv import dotenv_values

KORIJEN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KORIJEN / "backend"))

_env = dotenv_values(KORIJEN / ".env")
_neon = _env.get("NEON_DATABASE_URL_DIRECT")
_lokalna = _env.get("DATABASE_URL") or ""
if not _neon:
    sys.exit("U .env nema NEON_DATABASE_URL_DIRECT")
if not _lokalna.startswith("sqlite"):
    sys.exit("DATABASE_URL u .env treba da bude lokalna SQLite baza (izvor podataka za prenos)")
# app.db pravi engine pri uvozu, pa se ciljna baza (Neon) postavlja PRIJE uvoza
os.environ["DATABASE_URL"] = _neon

from sqlalchemy import create_engine, delete, func, inspect, insert, select  # noqa: E402

from app.db import Baza, SesijaLokalna, engine  # noqa: E402
from app.modeli import Osvjezavanje, StrujaPreuzimanje, StrujaPrognoza, StrujaProizvodnja, VazduhPoSatu  # noqa: E402
from app.osvjezavanje import DOPUNA_DANA  # noqa: E402
from app.referentni_podaci import napravi_tabele, sinhronizuj_referentne_tabele  # noqa: E402
from app.vrijeme import pocetak_sata, sada_utc, utc  # noqa: E402

log = logging.getLogger("prenos")

ZIVE_TABELE = (StrujaProizvodnja, StrujaPrognoza, VazduhPoSatu)
PAKET = 5000  # redova po jednom INSERT-u


def provjeri_kolone() -> list[str]:
    """Kolone iz modela koje ne postoje na Neonu (prazna lista = sve je u redu)."""
    inspektor = inspect(engine)
    tabele = set(inspektor.get_table_names())
    fali = []
    for naziv, tabela in Baza.metadata.tables.items():
        if naziv not in tabele:
            fali.append(f"tabela {naziv}")
            continue
        postoje = {k["name"] for k in inspektor.get_columns(naziv)}
        fali += [f"{naziv}.{k.name}" for k in tabela.columns if k.name not in postoje]
    return fali


def u_red(model, red) -> dict:
    """Red iz SQLite-a -> rječnik za upis (bez id; vremena kao UTC sa zonom)."""
    d = {k.name: getattr(red, k.name) for k in model.__table__.columns if k.name != "id"}
    return {k: (utc(v) if hasattr(v, "tzinfo") and v is not None else v) for k, v in d.items()}


def prenesi(lokalna, od) -> None:
    for model in ZIVE_TABELE:
        with lokalna.connect() as k:
            redovi = [u_red(model, r) for r in k.execute(select(model).where(model.vrijeme >= od.replace(tzinfo=None)))]
        with engine.begin() as k:  # jedna transakcija po tabeli: ili sve ili ništa
            k.execute(delete(model).where(model.vrijeme >= od))
            for i in range(0, len(redovi), PAKET):
                k.execute(insert(model), redovi[i:i + PAKET])
        log.info("%s: preneseno %d redova", model.__tablename__, len(redovi))

    with lokalna.connect() as k:
        stanje = [u_red(Osvjezavanje, r) for r in k.execute(select(Osvjezavanje))]
        preuzimanja = [u_red(StrujaPreuzimanje, r) for r in k.execute(select(StrujaPreuzimanje))]
    with SesijaLokalna() as s:
        for r in stanje:
            s.merge(Osvjezavanje(**r))
        for r in preuzimanja:  # kad je koja država preuzeta (za „Preuzeto …" u panelu)
            s.merge(StrujaPreuzimanje(**r))
        s.commit()
    for r in stanje:
        log.info("osvježavanje %s: posljednji uspjeh %s UTC", r["izvor"],
                 r["posljednji_uspjeh"].strftime("%Y-%m-%d %H:%M") if r["posljednji_uspjeh"] else "nikad")


def izvjestaj() -> None:
    """Posljednji sat proizvodnje po državi na Neonu (da se vidi šta je stiglo)."""
    with SesijaLokalna() as s:
        po_drzavi = s.execute(select(StrujaProizvodnja.iso3, func.min(StrujaProizvodnja.vrijeme),
                                     func.max(StrujaProizvodnja.vrijeme))
                              .group_by(StrujaProizvodnja.iso3).order_by(StrujaProizvodnja.iso3)).all()
        gradova = s.scalar(select(func.count(func.distinct(VazduhPoSatu.grad))))
    log.info("Struja na Neonu: %d država", len(po_drzavi))
    for iso3, prvi, posljednji in po_drzavi:
        log.info("  %s  %s – %s UTC", iso3, utc(prvi).strftime("%d. %m. %H:%M"), utc(posljednji).strftime("%d. %m. %H:%M"))
    log.info("Vazduh na Neonu: %d gradova", gradova)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    log.info("Ciljna baza: %s (direktna Neon adresa iz .env)", engine.url.get_backend_name())

    napravi_tabele()
    with SesijaLokalna() as s:
        sinhronizuj_referentne_tabele(s)
    log.info("Tabele i ručne tabele iz data/ su na Neonu")

    fali = provjeri_kolone()
    if fali:
        sys.exit("Na Neonu nedostaje: " + ", ".join(fali))
    log.info("Provjera kolona: sve kolone iz modela postoje na Neonu")

    od = pocetak_sata(sada_utc() - timedelta(days=DOPUNA_DANA))
    prenesi(create_engine(_lokalna), od)
    izvjestaj()


if __name__ == "__main__":
    main()
