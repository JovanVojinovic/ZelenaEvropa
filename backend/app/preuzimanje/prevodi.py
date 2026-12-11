"""Link ka istom članku na drugom jeziku, iz prekidača jezika na stranici članka (Balkan Green Energy News:
„EN" / „SR"). Služi da se ista vijest ne prikaže dva puta. Sajt ponekad poveže samo jedan smjer, pa se
čitaju stranice obje verzije.

Čita se samo početak stranice (prekidač je u zaglavlju sajta, do 256 KB); tekst članka se ne čuva.
"""
import logging
import time

import requests

from app.preuzimanje.slike import ZAGLAVLJA
from app.servisi.vijesti import link_drugog_jezika_iz_html

log = logging.getLogger(__name__)

ROK = 5
NAJVISE_BAJTOVA = 256 * 1024


def link_drugog_jezika(link: str, sajt: str, osim: str | None = None, rok: float = ROK) -> str | None:
    """Link verzije na sajtu `sajt` ("" ako ga stranica nema) ili None ako stranica nije pročitana
    (pokušava se ponovo sljedeći put)."""
    kraj = time.monotonic() + rok
    try:
        with requests.get(link, headers=ZAGLAVLJA, timeout=rok, stream=True) as odgovor:
            if odgovor.status_code != 200:
                log.debug("prevod %s: HTTP %s", link, odgovor.status_code)
                return None
            dijelovi, procitano = [], 0
            for dio in odgovor.iter_content(chunk_size=16 * 1024):
                dijelovi.append(dio)
                procitano += len(dio)
                if procitano >= NAJVISE_BAJTOVA or time.monotonic() > kraj:
                    break
            sadrzaj = b"".join(dijelovi).decode(odgovor.encoding or "utf-8", errors="replace")
            return link_drugog_jezika_iz_html(sadrzaj, sajt, osim)
    except Exception as e:  # mreža, timeout: vijest ostaje, provjera se ponavlja sljedeći put
        log.debug("prevod %s nije uspio: %s", link, type(e).__name__)
        return None
