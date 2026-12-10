"""Preuzimanje RSS feeda (bez ključa). Vraća samo ono što aplikacija smije da prikaže: naslov, opis iz
RSS-a, link, datum i adresu slike za pregled linka (ako je feed ima). Cijeli tekst članka se nikad ne
preuzima, a slika se ne preuzima (samo njena adresa)."""
import calendar
import re
from dataclasses import dataclass
from datetime import datetime, timezone

import feedparser
import requests

# Pošten naziv klijenta (bez lažnog predstavljanja kao pregledač)
ZAGLAVLJA = {"User-Agent": "ZelenaEvropa/1.0 (studentski projekat; RSS citac)",
             "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.5"}
ROK = 20  # sekundi


class GreskaRss(Exception):
    """Feed ne odgovara ili nije ispravan RSS/Atom."""


@dataclass
class StavkaRss:
    naslov: str
    link: str
    opis: str  # sirovi opis iz RSS-a (može imati HTML)
    objavljeno: datetime | None  # UTC
    slika: str | None = None  # sirova adresa slike iz feeda (može biti relativna ili http; provjerava se kasnije)


def _datum(stavka) -> datetime | None:
    vrijeme = stavka.get("published_parsed") or stavka.get("updated_parsed")
    if not vrijeme:
        return None
    # feedparser vraća vrijeme već pretvoreno u UTC (time.struct_time)
    return datetime.fromtimestamp(calendar.timegm(vrijeme), tz=timezone.utc)


_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
_ATRIBUT = re.compile(r"""([a-zA-Z-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
# Sitne ili ukrasne slike u tekstu (emodži, brojači posjeta, avatari) nisu slika vijesti
_UKRASNE = ("/emoji/", "s.w.org/images", "gravatar.com", "feedburner", "pixel")
NAJMANJA_STRANICA = 100  # px: <img> sa navedenom širinom ili visinom manjom od ovoga se preskače


def _prva_slika_iz_html(tekst: str) -> str | None:
    """Prva <img> u HTML-u opisa ili sadržaja koja nije ukras ili sitna slika."""
    for oznaka in _IMG.findall(tekst or ""):
        atributi = {k.lower(): a or b for k, a, b in _ATRIBUT.findall(oznaka)}
        src = atributi.get("src", "")
        if not src or any(u in src.lower() for u in _UKRASNE):
            continue
        if any(atributi.get(d, "").isdigit() and int(atributi[d]) < NAJMANJA_STRANICA for d in ("width", "height")):
            continue
        return src
    return None


def _je_slika(tip: str | None, medium: str | None = None) -> bool:
    return (medium or "").lower() == "image" or (tip or "").lower().startswith("image/")


def slika_stavke(s) -> str | None:
    """Adresa slike iz stavke feeda, redom: media:content, media:thumbnail, enclosure (image/*),
    prva <img> u opisu, prva <img> u sadržaju (content:encoded). Bez slike -> None."""
    for m in s.get("media_content") or []:
        if m.get("url") and (_je_slika(m.get("type"), m.get("medium")) or not (m.get("type") or m.get("medium"))):
            return m["url"]
    for m in s.get("media_thumbnail") or []:
        if m.get("url"):
            return m["url"]
    for l in s.get("links") or []:
        if l.get("rel") == "enclosure" and l.get("href") and _je_slika(l.get("type")):
            return l["href"]
    slika = _prva_slika_iz_html(s.get("summary") or s.get("description") or "")
    if slika:
        return slika
    for c in s.get("content") or []:
        slika = _prva_slika_iz_html(c.get("value") or "")
        if slika:
            return slika
    return None


def procitaj(sadrzaj: bytes) -> list[StavkaRss]:
    """Sadržaj feeda -> stavke. Stavke bez naslova ili linka se preskaču."""
    feed = feedparser.parse(sadrzaj)
    if not feed.entries and feed.bozo:
        raise GreskaRss(f"neispravan feed ({type(feed.bozo_exception).__name__})")
    stavke = []
    for s in feed.entries:
        naslov, link = (s.get("title") or "").strip(), (s.get("link") or "").strip()
        if naslov and link.startswith(("http://", "https://")):
            stavke.append(StavkaRss(naslov, link, s.get("summary") or s.get("description") or "", _datum(s),
                                    slika_stavke(s)))
    return stavke


def preuzmi(url: str) -> list[StavkaRss]:
    try:
        odgovor = requests.get(url, headers=ZAGLAVLJA, timeout=ROK)
    except requests.RequestException as e:
        raise GreskaRss(f"mrežna greška ({type(e).__name__})") from e
    if odgovor.status_code != 200:
        raise GreskaRss(f"HTTP {odgovor.status_code}")
    return procitaj(odgovor.content)
