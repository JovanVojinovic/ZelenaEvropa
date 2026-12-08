"""Preuzimanje podataka sa ENTSO-E Transparency Platform (XML).

Dokumentacija API-ja: https://transparency.entsoe.eu/content/static_content/Static%20content/web%20api/Guide.html
Vremena se šalju i vraćaju u UTC.
"""
import logging
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import requests
from lxml import etree

from app.config import ENTSOE_TOKEN

log = logging.getLogger(__name__)

API_ADRESA = "https://web-api.tp.entsoe.eu/api"

# Šifre izvora proizvodnje (psrType) -> naziv na našem jeziku
VRSTE_IZVORA = {
    "B01": "biomasa",
    "B02": "lignit",
    "B03": "gas iz uglja",
    "B04": "prirodni gas",
    "B05": "kameni ugalj",
    "B06": "nafta",
    "B07": "uljni škriljac",
    "B08": "treset",
    "B09": "geotermalna",
    "B10": "reverzibilne hidroelektrane",
    "B11": "protočne hidroelektrane",
    "B12": "akumulacione hidroelektrane",
    "B13": "energija mora",
    "B14": "nuklearna",
    "B15": "ostali obnovljivi",
    "B16": "sunce",
    "B17": "otpad",
    "B18": "vjetar na moru",
    "B19": "vjetar na kopnu",
    "B20": "ostalo",
    "B25": "skladištenje energije",
}

# Vrste dokumenata koje koristimo
PROIZVODNJA_STVARNA = {"documentType": "A75", "processType": "A16"}
POTROSNJA_STVARNA = {"documentType": "A65", "processType": "A16"}
POTROSNJA_PROGNOZA = {"documentType": "A65", "processType": "A01"}
VJETAR_SUNCE_PROGNOZA = {"documentType": "A69", "processType": "A01"}


class GreskaEntsoe(Exception):
    """Greška pri pozivu ENTSO-E (poruka nikad ne sadrži token)."""


class PrivremenaGreska(GreskaEntsoe):
    """ENTSO-E privremeno ne odgovara (mrežna greška, HTTP 429 ili 5xx) ni posle ponovnih pokušaja."""


class NemaPodataka(GreskaEntsoe):
    """ENTSO-E je odgovorio, ali za tu oblast i period nema podataka („No matching data found")."""


# Ponovni pokušaji samo za privremene greške (mreža, HTTP 429 i 5xx, npr. 599 „connectTimeout")
BROJ_POKUSAJA = 3
PAUZA_IZMEDJU_POKUSAJA_S = 2  # pauza raste: 2 s, pa 4 s


@dataclass
class Tacka:
    izvor: str | None  # psrType (npr. "B16") ili None za potrošnju
    pocetak: datetime  # UTC
    trajanje: timedelta
    mw: float
    potrosnja: bool = False  # True ako je serija potrošnja (npr. pumpanje vode)


def _format_vremena(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y%m%d%H%M")


def _sakrij_token(tekst: str) -> str:
    return tekst.replace(ENTSOE_TOKEN, "***") if ENTSOE_TOKEN else tekst


def posalji_upit(parametri: dict, pocetak: datetime, kraj: datetime, timeout: int = 60) -> bytes:
    """Šalje upit ENTSO-E i vraća sirovi XML.

    Baca NemaPodataka ako za period nema podataka, a GreskaEntsoe ako poziv ne uspije ni posle
    BROJ_POKUSAJA pokušaja (ponavljaju se samo privremene greške).
    """
    if not ENTSOE_TOKEN:
        raise GreskaEntsoe("ENTSOE_TOKEN nije podešen u .env")
    svi = {
        "securityToken": ENTSOE_TOKEN,
        **parametri,
        "periodStart": _format_vremena(pocetak),
        "periodEnd": _format_vremena(kraj),
    }
    greska = "nepoznata greška"
    for pokusaj in range(1, BROJ_POKUSAJA + 1):
        if pokusaj > 1:
            time.sleep(PAUZA_IZMEDJU_POKUSAJA_S * (pokusaj - 1))
        try:
            odgovor = requests.get(API_ADRESA, params=svi, timeout=timeout)
        except requests.RequestException as e:
            greska = _sakrij_token(f"mrežna greška: {e}")
            continue

        if odgovor.status_code == 429 or odgovor.status_code >= 500:
            greska = _sakrij_token(f"HTTP {odgovor.status_code}: {_razlog(odgovor.content)}")
            continue
        if odgovor.status_code != 200 or b"Acknowledgement_MarketDocument" in odgovor.content[:500]:
            razlog = _sakrij_token(f"HTTP {odgovor.status_code}: {_razlog(odgovor.content)}")
            if "No matching data found" in razlog:
                raise NemaPodataka(razlog)
            raise GreskaEntsoe(razlog)
        return odgovor.content
    raise PrivremenaGreska(f"{greska} (posle {BROJ_POKUSAJA} pokušaja)")


def _razlog(xml: bytes) -> str:
    """Izvlači tekst razloga iz ENTSO-E poruke o grešci (Acknowledgement)."""
    try:
        koren = etree.fromstring(xml)
        tekstovi = koren.xpath("//*[local-name()='Reason']/*[local-name()='text']/text()")
        if tekstovi:
            return " ".join(t.strip() for t in tekstovi)
    except etree.XMLSyntaxError:
        pass
    return xml[:200].decode("utf-8", errors="replace")


def _trajanje(rezolucija: str) -> timedelta:
    # ISO 8601 trajanja koja ENTSO-E koristi: PT15M, PT30M, PT60M, P1D
    mapa = {"PT15M": 15, "PT30M": 30, "PT60M": 60, "PT1H": 60, "P1D": 1440}
    if rezolucija not in mapa:
        raise ValueError(f"nepoznata rezolucija: {rezolucija}")
    return timedelta(minutes=mapa[rezolucija])


def _vrijeme(tekst: str) -> datetime:
    # Format npr. "2026-12-06T23:00Z"
    return datetime.strptime(tekst, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)


def parsiraj_vremenske_serije(xml: bytes) -> list[Tacka]:
    """Pretvara ENTSO-E XML (GL_MarketDocument) u listu tačaka.

    Ako u seriji nedostaju pozicije (curveType A03), vrijednost se ponavlja
    do sljedeće navedene pozicije, kako propisuje ENTSO-E.
    """
    koren = etree.fromstring(xml)

    def jedan(el, putanja):
        r = el.xpath(putanja)
        return r[0] if r else None

    tacke: list[Tacka] = []
    for serija in koren.xpath("//*[local-name()='TimeSeries']"):
        izvor = jedan(serija, ".//*[local-name()='MktPSRType']/*[local-name()='psrType']/text()")
        # Ako serija ima outBiddingZone (a nema inBiddingZone) kod proizvodnje, to je potrošnja (npr. pumpanje)
        ima_ulaz = bool(serija.xpath("./*[local-name()='inBiddingZone_Domain.mRID']"))
        ima_izlaz = bool(serija.xpath("./*[local-name()='outBiddingZone_Domain.mRID']"))
        potrosnja = izvor is not None and ima_izlaz and not ima_ulaz

        for period in serija.xpath("./*[local-name()='Period']"):
            start = _vrijeme(jedan(period, "./*[local-name()='timeInterval']/*[local-name()='start']/text()"))
            kraj = _vrijeme(jedan(period, "./*[local-name()='timeInterval']/*[local-name()='end']/text()"))
            korak = _trajanje(jedan(period, "./*[local-name()='resolution']/text()"))
            broj_mjesta = int((kraj - start) / korak)

            vrijednosti: dict[int, float] = {}
            for tacka in period.xpath("./*[local-name()='Point']"):
                poz = int(jedan(tacka, "./*[local-name()='position']/text()"))
                kol = float(jedan(tacka, "./*[local-name()='quantity']/text()"))
                vrijednosti[poz] = kol

            posljednja = None
            for poz in range(1, broj_mjesta + 1):
                if poz in vrijednosti:
                    posljednja = vrijednosti[poz]
                if posljednja is None:
                    continue
                tacke.append(Tacka(izvor, start + (poz - 1) * korak, korak, posljednja, potrosnja))
    return tacke


def preuzmi_proizvodnju(eic: str, pocetak: datetime, kraj: datetime) -> list[Tacka]:
    """Stvarna proizvodnja struje po izvorima (MW) za oblast sa datim EIC kodom."""
    xml = posalji_upit({**PROIZVODNJA_STVARNA, "in_Domain": eic}, pocetak, kraj)
    return parsiraj_vremenske_serije(xml)


def preuzmi_potrosnju(eic: str, pocetak: datetime, kraj: datetime, prognoza: bool = False) -> list[Tacka]:
    """Ukupna potrošnja (MW), stvarna ili prognoza za dan unaprijed."""
    vrsta = POTROSNJA_PROGNOZA if prognoza else POTROSNJA_STVARNA
    xml = posalji_upit({**vrsta, "outBiddingZone_Domain": eic}, pocetak, kraj)
    return parsiraj_vremenske_serije(xml)


def preuzmi_prognozu_vjetra_i_sunca(eic: str, pocetak: datetime, kraj: datetime) -> list[Tacka]:
    """Prognoza proizvodnje vjetra i sunca za dan unaprijed (MW)."""
    xml = posalji_upit({**VJETAR_SUNCE_PROGNOZA, "in_Domain": eic}, pocetak, kraj)
    return parsiraj_vremenske_serije(xml)
