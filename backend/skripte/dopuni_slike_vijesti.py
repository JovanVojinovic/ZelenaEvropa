"""Jednokratna dopuna slika za vijesti koje su već u bazi (posle uvođenja kolone vijesti.slika_url).

Nove vijesti dobijaju sliku same pri osvježavanju; ova skripta je samo za vijesti preuzete ranije.
Prvo doda kolonu ako je nema (migracija) i upiše ručne tabele iz data/ (kolona `slike` u rss_izvori),
pa svakoj vijesti bez slike (samo izvori sa slikama) doda sliku iz RSS-a, ako je vijest još u feedu,
ili og:image sa stranice članka. Može se pokrenuti više puta (dira samo vijesti bez slike).

    cd backend
    python skripte\\dopuni_slike_vijesti.py          # baza iz DATABASE_URL (lokalno SQLite)
    python skripte\\dopuni_slike_vijesti.py --neon   # Neon, preko NEON_DATABASE_URL_DIRECT iz .env
"""
import logging
import os
import sys
from pathlib import Path

from dotenv import dotenv_values

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

if "--neon" in sys.argv:
    # Mora se postaviti PRIJE uvoza app.db, jer se engine pravi pri uvozu modula
    _neon = dotenv_values(Path(__file__).resolve().parents[2] / ".env").get("NEON_DATABASE_URL_DIRECT")
    if not _neon:
        sys.exit("U .env nema NEON_DATABASE_URL_DIRECT")
    os.environ["DATABASE_URL"] = _neon

from app.db import SesijaLokalna  # noqa: E402
from app.osvjezavanje import dopuni_slike_postojecih  # noqa: E402
from app.referentni_podaci import napravi_tabele, sinhronizuj_referentne_tabele  # noqa: E402


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):  # Windows konzola: ispis sa č, ć, š, ž
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    napravi_tabele()  # dodaje kolone vijesti.slika_url i rss_izvori.slike ako ih nema
    with SesijaLokalna() as s:
        sinhronizuj_referentne_tabele(s)
    print(dopuni_slike_postojecih())


if __name__ == "__main__":
    main()
