"""Uvoz godišnjih podataka (OWID, World Bank, Eurostat) u bazu iz DATABASE_URL.

Pokreće se sa računara tima, za lokalnu bazu i za Neon:
    cd backend
    python skripte\\uvoz_godisnjih.py

Ako jedan izvor ne radi, ostali se ipak uvoze; za izvor koji nije uspio
stari podaci u bazi ostaju netaknuti.
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import delete  # noqa: E402

from app.db import SesijaLokalna  # noqa: E402
from app.modeli import GodisnjaVrijednost  # noqa: E402
from app.preuzimanje import eurostat, owid, worldbank  # noqa: E402
from app.referentni_podaci import (  # noqa: E402
    napravi_tabele, sinhronizuj_referentne_tabele, ucitaj_drzave_iz_csv,
)

log = logging.getLogger("uvoz")

IZVORI = {"OWID": owid.preuzmi, "World Bank": worldbank.preuzmi, "Eurostat": eurostat.preuzmi}


def upisi(sesija, tabela) -> int:
    """Za svaki pokazatelj iz tabele briše stare redove i upisuje nove (jedna transakcija)."""
    tabela = tabela.drop_duplicates(subset=["iso3", "godina", "pokazatelj"], keep="last")
    for pokazatelj in tabela["pokazatelj"].unique():
        sesija.execute(delete(GodisnjaVrijednost).where(GodisnjaVrijednost.pokazatelj == pokazatelj))
    sesija.bulk_insert_mappings(GodisnjaVrijednost, tabela.to_dict("records"))
    return len(tabela)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    napravi_tabele()
    drzave = ucitaj_drzave_iz_csv()
    with SesijaLokalna() as sesija:
        sinhronizuj_referentne_tabele(sesija)
        uspjeh = True
        for naziv, funkcija in IZVORI.items():
            try:
                tabela = funkcija(drzave)
                broj = upisi(sesija, tabela)
                sesija.commit()
                log.info("%s: upisano %d redova", naziv, broj)
            except Exception:
                sesija.rollback()
                uspjeh = False
                log.exception("%s: uvoz nije uspio, stari podaci ostaju", naziv)
    sys.exit(0 if uspjeh else 1)


if __name__ == "__main__":
    main()
