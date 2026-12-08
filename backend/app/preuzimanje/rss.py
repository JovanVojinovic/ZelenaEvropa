"""Preuzimanje RSS feeda (bez ključa). Vraća samo ono što aplikacija smije da prikaže: naslov, opis iz
RSS-a, link i datum. Cijeli tekst članka se nikad ne preuzima."""
import calendar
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


def _datum(stavka) -> datetime | None:
    vrijeme = stavka.get("published_parsed") or stavka.get("updated_parsed")
    if not vrijeme:
        return None
    # feedparser vraća vrijeme već pretvoreno u UTC (time.struct_time)
    return datetime.fromtimestamp(calendar.timegm(vrijeme), tz=timezone.utc)


def procitaj(sadrzaj: bytes) -> list[StavkaRss]:
    """Sadržaj feeda -> stavke. Stavke bez naslova ili linka se preskaču."""
    feed = feedparser.parse(sadrzaj)
    if not feed.entries and feed.bozo:
        raise GreskaRss(f"neispravan feed ({type(feed.bozo_exception).__name__})")
    stavke = []
    for s in feed.entries:
        naslov, link = (s.get("title") or "").strip(), (s.get("link") or "").strip()
        if naslov and link.startswith(("http://", "https://")):
            stavke.append(StavkaRss(naslov, link, s.get("summary") or s.get("description") or "", _datum(s)))
    return stavke


def preuzmi(url: str) -> list[StavkaRss]:
    try:
        odgovor = requests.get(url, headers=ZAGLAVLJA, timeout=ROK)
    except requests.RequestException as e:
        raise GreskaRss(f"mrežna greška ({type(e).__name__})") from e
    if odgovor.status_code != 200:
        raise GreskaRss(f"HTTP {odgovor.status_code}")
    return procitaj(odgovor.content)
