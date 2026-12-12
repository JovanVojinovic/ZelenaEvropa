"""Slika za pregled linka (og:image) sa stranice članka, za vijesti čiji RSS nema sliku.

og:image je slika koju sajt sam objavljuje za pregled linka (kad se članak podijeli na društvenim
mrežama). Sa stranice se čita SAMO zaglavlje (<head>), do najviše 512 KB; tekst članka se ne čita i
ne čuva, a slika se ne preuzima: vraća se samo njena adresa (https://).

Ako stranica ne odgovori za 5 s, vrati grešku ili nema og:image, rezultat je None i vijest se čuva bez
slike (izvor koji ne radi ne zaustavlja ostale). Jedini izuzetak: HTTP 403 ili 429 (sajt odbija automatske zahtjeve ili traži
da usporimo) baca `Odbijeno`, da osvježavanje do sljedećeg puta ne otvara druge stranice tog izvora.
Blokada se ne zaobilazi (nema lažnog User-Agent-a ni ponavljanja).
"""
import logging
import time

import lxml.html
import requests

from app.preuzimanje.rss import ZAGLAVLJA as ZAGLAVLJA_RSS
from app.servisi.vijesti import adresa_slike

log = logging.getLogger(__name__)

ROK = 5  # sekundi za cijeli zahtjev (povezivanje + čitanje)
NAJVISE_BAJTOVA = 512 * 1024  # og:image je u <head>, koji je na početku stranice
ZAGLAVLJA = {"User-Agent": ZAGLAVLJA_RSS["User-Agent"], "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5"}
# Redom: prvo og:image (i njegova https varijanta), pa twitter:image kao rezerva
META_SLIKE = ("og:image:secure_url", "og:image", "og:image:url", "twitter:image", "twitter:image:src")
ODBIJANJE = (403, 429)  # 403 = zabranjeno (sajt odbija automatske zahtjeve), 429 = previše zahtjeva


class Odbijeno(Exception):
    """Sajt je odbio zahtjev (HTTP 403 ili 429): ne otvaramo druge stranice tog izvora u ovom osvježavanju."""


def og_iz_html(sadrzaj: bytes, osnova: str) -> str | None:
    """HTML (ili samo njegov početak) -> puna https adresa og:image, ili None.

    Relativna adresa se pretvara u punu prema adresi stranice (`osnova`); http:// adresa se odbacuje.
    """
    if not sadrzaj:
        return None
    try:
        dokument = lxml.html.fromstring(sadrzaj)
    except Exception:  # prazan ili neispravan HTML
        return None
    nadjene: dict[str, str] = {}
    for meta in dokument.iter("meta"):
        kljuc = (meta.get("property") or meta.get("name") or "").strip().lower()
        if kljuc in META_SLIKE and kljuc not in nadjene and meta.get("content"):
            nadjene[kljuc] = meta.get("content")
    for kljuc in META_SLIKE:
        adresa = adresa_slike(nadjene.get(kljuc), osnova)
        if adresa:
            return adresa
    return None


def og_slika(link: str, rok: float = ROK) -> str | None:
    """Preuzima početak stranice članka i vraća adresu og:image (https://) ili None; HTTP 403/429 -> `Odbijeno`."""
    kraj = time.monotonic() + rok
    try:
        with requests.get(link, headers=ZAGLAVLJA, timeout=rok, stream=True) as odgovor:
            if odgovor.status_code in ODBIJANJE:
                raise Odbijeno(f"HTTP {odgovor.status_code}")
            if odgovor.status_code != 200:
                log.debug("og:image %s: HTTP %s", link, odgovor.status_code)
                return None
            if "html" not in odgovor.headers.get("Content-Type", "html").lower():
                return None
            dijelovi, procitano = [], 0
            for dio in odgovor.iter_content(chunk_size=16 * 1024):
                dijelovi.append(dio)
                procitano += len(dio)
                if procitano >= NAJVISE_BAJTOVA or b"</head>" in dio.lower() or time.monotonic() > kraj:
                    break
            # odgovor.url = adresa posle preusmjeravanja (prema njoj se računa relativna adresa slike)
            return og_iz_html(b"".join(dijelovi), odgovor.url or link)
    except Odbijeno:
        raise
    except Exception as e:  # mreža, timeout, neispravan odgovor: vijest ostaje bez slike
        log.debug("og:image %s nije uspio: %s", link, type(e).__name__)
        return None
