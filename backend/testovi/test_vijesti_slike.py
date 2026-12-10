"""Slike uz vijesti: slika iz RSS-a, og:image sa stranice članka, relativne i http adrese, logo koji se
ponavlja i neuspio zahtjev. Bez mreže (stranice i feedovi su probni tekstovi; adrese su izmišljene samo za test)."""
from datetime import datetime, timedelta, timezone

import pytest
import requests
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.api import vijesti as api_vijesti
from app.db import Baza, daj_sesiju
from app.main import app
from app.modeli import RssIzvor, Vijest
from app.preuzimanje import slike
from app.preuzimanje.rss import StavkaRss, procitaj
from app.servisi import vijesti as sv

UTC = timezone.utc
SADA = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def rss(stavka: str) -> bytes:
    return (f'<?xml version="1.0"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" '
            f'xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>T</title>'
            f'<item><title>Vijest</title><link>https://izvor.me/clanak/1</link>{stavka}</item></channel></rss>').encode()


# ---------- slika iz RSS-a ----------

def test_slika_iz_media_content():
    stavke = procitaj(rss('<media:content url="https://cdn.izvor.me/a.jpg" medium="image" width="1024" />'))
    assert stavke[0].slika == "https://cdn.izvor.me/a.jpg"


def test_slika_iz_enclosure():
    stavke = procitaj(rss('<enclosure url="https://izvor.me/b.jpg" type="image/jpeg" length="1000" />'))
    assert stavke[0].slika == "https://izvor.me/b.jpg"


def test_enclosure_koji_nije_slika_se_preskace():
    stavke = procitaj(rss('<enclosure url="https://izvor.me/podkast.mp3" type="audio/mpeg" length="1000" />'))
    assert stavke[0].slika is None


def test_slika_iz_opisa_i_sadrzaja_bez_emodzija_i_sitnih_slika():
    opis = ('<description>&lt;img src="https://s.w.org/images/core/emoji/15/72x72/1f4e2.png" /&gt;'
            '&lt;img src="https://izvor.me/brojac.gif" width="1" height="1" /&gt;Tekst</description>')
    sadrzaj = '<content:encoded><![CDATA[<p><img src="https://izvor.me/c-1024x576.jpg" width="1024" /></p>]]></content:encoded>'
    assert procitaj(rss(opis + sadrzaj))[0].slika == "https://izvor.me/c-1024x576.jpg"


def test_rss_bez_slike():
    assert procitaj(rss("<description>Samo tekst</description>"))[0].slika is None


def test_nove_vijesti_uzimaju_sliku_iz_rss_samo_za_izvore_sa_slikama():
    stavka = StavkaRss("Naslov", "https://izvor.me/1", "", SADA, slika="/slike/a.jpg")
    zajedno = dict(izvor="Probni", jezik="cnr", opsti=False, obrazac_teme=None, sada=SADA)
    sa = sv.nove_vijesti([stavka], poznati_linkovi=set(), poznati_kljucevi=set(), slike=True, **zajedno)
    bez = sv.nove_vijesti([stavka], poznati_linkovi=set(), poznati_kljucevi=set(), slike=False, **zajedno)
    assert sa[0]["slika_url"] == "https://izvor.me/slike/a.jpg"  # relativna adresa -> puna prema članku
    assert bez[0]["slika_url"] is None


# ---------- provjera adrese ----------

@pytest.mark.parametrize("adresa, ocekivano", [
    ("https://izvor.me/a.jpg", "https://izvor.me/a.jpg"),
    ("/wp-content/a.jpg", "https://izvor.me/wp-content/a.jpg"),  # relativna prema adresi članka
    ("a.jpg", "https://izvor.me/clanak/a.jpg"),
    ("//cdn.izvor.me/a.jpg", "https://cdn.izvor.me/a.jpg"),  # bez protokola: preuzima https od članka
    ("https://izvor.me/a.jpg?w=800&amp;h=600", "https://izvor.me/a.jpg?w=800&h=600"),  # HTML entitet
    ("http://izvor.me/a.jpg", None),  # http se odbacuje
    ("data:image/png;base64,AAAA", None),
    ("javascript:alert(1)", None),
    ("https://izvor.me/ima razmak.jpg", None),
    ("", None),
    (None, None),
    ("https://izvor.me/" + "a" * 1000 + ".jpg", None),  # predugačka za kolonu
])
def test_adresa_slike(adresa, ocekivano):
    assert sv.adresa_slike(adresa, "https://izvor.me/clanak/1") == ocekivano


def test_relativna_adresa_na_http_clanku_se_odbacuje():
    assert sv.adresa_slike("/a.jpg", "http://izvor.me/clanak/1") is None


# ---------- og:image ----------

def test_og_image_iz_zaglavlja_stranice():
    stranica = b"""<html><head><meta property="og:title" content="Naslov">
      <meta property="og:image" content="https://izvor.me/og.jpg"></head><body>Tekst</body></html>"""
    assert slike.og_iz_html(stranica, "https://izvor.me/clanak/1") == "https://izvor.me/og.jpg"


def test_og_image_relativna_adresa():
    stranica = b'<html><head><meta content="/gen/og/1.jpg" property="og:image"></head></html>'
    assert slike.og_iz_html(stranica, "https://www.izvor.me/clanak/1") == "https://www.izvor.me/gen/og/1.jpg"


def test_og_image_http_odbija_se_ali_ostaje_https_rezerva():
    stranica = b"""<html><head><meta property="og:image" content="http://izvor.me/og.jpg">
      <meta name="twitter:image" content="https://izvor.me/tw.jpg"></head></html>"""
    assert slike.og_iz_html(stranica, "https://izvor.me/1") == "https://izvor.me/tw.jpg"
    samo_http = b'<html><head><meta property="og:image" content="http://izvor.me/og.jpg"></head></html>'
    assert slike.og_iz_html(samo_http, "https://izvor.me/1") is None


def test_stranica_bez_og_image_i_prazna_stranica():
    assert slike.og_iz_html(b"<html><head><title>T</title></head></html>", "https://izvor.me/1") is None
    assert slike.og_iz_html(b"", "https://izvor.me/1") is None


class LazniOdgovor:
    def __init__(self, status=200, tijelo=b"", tip="text/html; charset=utf-8", url="https://izvor.me/1"):
        self.status_code, self._tijelo, self.headers, self.url = status, tijelo, {"Content-Type": tip}, url

    def iter_content(self, chunk_size):
        for i in range(0, len(self._tijelo), chunk_size):
            yield self._tijelo[i:i + chunk_size]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_og_slika_cita_stranicu(monkeypatch):
    tijelo = b'<html><head><meta property="og:image" content="/a.jpg"></head><body>' + b"x" * 100000 + b"</body></html>"
    # stranica preusmjerena: relativna adresa se računa prema konačnoj adresi
    monkeypatch.setattr(slike.requests, "get", lambda *a, **k: LazniOdgovor(tijelo=tijelo, url="https://novi.izvor.me/c/1"))
    assert slike.og_slika("https://izvor.me/1") == "https://novi.izvor.me/a.jpg"


@pytest.mark.parametrize("greska", [requests.Timeout, requests.ConnectionError, ValueError])
def test_og_slika_neuspio_zahtjev_vraca_none(monkeypatch, greska):
    def pada(*a, **k):
        raise greska("probna greška")
    monkeypatch.setattr(slike.requests, "get", pada)
    assert slike.og_slika("https://izvor.me/1") is None


def test_og_slika_http_greska_i_tip_koji_nije_html(monkeypatch):
    monkeypatch.setattr(slike.requests, "get", lambda *a, **k: LazniOdgovor(status=404))
    assert slike.og_slika("https://izvor.me/1") is None
    monkeypatch.setattr(slike.requests, "get", lambda *a, **k: LazniOdgovor(tip="application/pdf", tijelo=b"%PDF"))
    assert slike.og_slika("https://izvor.me/1") is None


@pytest.mark.parametrize("status", [403, 429])
def test_og_slika_odbijanje_baca_odbijeno(monkeypatch, status):
    monkeypatch.setattr(slike.requests, "get", lambda *a, **k: LazniOdgovor(status=status))
    with pytest.raises(slike.Odbijeno):
        slike.og_slika("https://izvor.me/1")


def test_dopuna_og_slika_neuspjeh_ne_zaustavlja_ostale():
    redovi = [dict(link="https://izvor.me/1", izvor="A", slika_url=None),
              dict(link="https://izvor.me/2", izvor="A", slika_url=None),
              dict(link="https://izvor.me/3", izvor="A", slika_url="https://izvor.me/rss.jpg")]

    def preuzmi(link):
        if link.endswith("/1"):
            raise requests.Timeout("probna greška")
        return "https://izvor.me/og2.jpg"

    assert o.dopuni_og_slike(redovi, preuzmi=preuzmi) == 1
    assert [r["slika_url"] for r in redovi] == [None, "https://izvor.me/og2.jpg", "https://izvor.me/rss.jpg"]


def test_dopuna_posle_ukupnog_roka_ne_otvara_nove_stranice():
    redovi = [dict(link=f"https://izvor.me/{i}", izvor="A", slika_url=None) for i in range(3)]
    assert o.dopuni_og_slike(redovi, preuzmi=lambda link: pytest.fail("ne smije otvarati"), rok_ukupno=-1) == 0


def test_posle_403_ostale_vijesti_tog_izvora_se_preskacu():
    # jedna nit, da redosljed bude predvidljiv: prva stranica izvora A vrati 403, ostale A se ne otvaraju; B radi
    redovi = [dict(link=f"https://a.me/{i}", izvor="A", slika_url=None) for i in range(4)]
    redovi += [dict(link=f"https://b.me/{i}", izvor="B", slika_url=None) for i in range(2)]
    otvorene = []

    def preuzmi(link):
        otvorene.append(link)
        if link.startswith("https://a.me/"):
            raise slike.Odbijeno("HTTP 403")
        return link + ".jpg"

    odbijeni = set()
    assert o.dopuni_og_slike(redovi, preuzmi=preuzmi, odbijeni=odbijeni, niti=1) == 2
    assert odbijeni == {"A"}
    assert otvorene == ["https://a.me/0", "https://b.me/0", "https://b.me/1"]
    # isti skup važi i za sljedeći poziv u istom osvježavanju (ponovni pokušaj): A se više ne otvara
    assert o.dopuni_og_slike([dict(link="https://a.me/9", izvor="A", slika_url=None)], preuzmi=preuzmi,
                             odbijeni=odbijeni) == 0
    assert "https://a.me/9" not in otvorene


def test_posle_403_paralelno_najvise_onoliko_stranica_koliko_je_niti():
    redovi = [dict(link=f"https://a.me/{i}", izvor="A", slika_url=None) for i in range(30)]
    otvorene = []

    def preuzmi(link):
        otvorene.append(link)
        raise slike.Odbijeno("HTTP 429")

    o.dopuni_og_slike(redovi, preuzmi=preuzmi)
    assert 1 <= len(otvorene) <= o.NAJVISE_NITI_SLIKE  # samo one koje su već bile započete


# ---------- ponovni pokušaj (vijesti već u bazi) ----------

@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    return Sesija


def dodaj_vijest(Sesija, vid, izvor, preuzeto_prije, slika=None):
    t = SADA - preuzeto_prije
    with Sesija() as s:
        s.add(Vijest(id=vid, link=f"https://izvor.me/{vid}", naslov=f"Vijest {vid}", naslov_kljuc=f"vijest {vid}",
                     opis="", slika_url=slika, izvor=izvor, jezik="cnr", objavljeno=t, preuzeto=t))
        s.commit()


def slike_u_bazi(Sesija):
    with Sesija() as s:
        return {v.id: v.slika_url for v in s.query(Vijest)}


def og_za_test(link):
    return link + "/og.jpg"


def test_ponovni_pokusaj_daje_sliku_samo_novijim_od_24_h_i_izvorima_sa_slikama(baza):
    dodaj_vijest(baza, 1, "Sa slikama", timedelta(hours=3))  # bez slike, iz posljednja 24 h: dobija sliku
    dodaj_vijest(baza, 2, "Sa slikama", timedelta(hours=30))  # starija od 24 h: ne dira se
    dodaj_vijest(baza, 3, "Bez slika", timedelta(hours=3))  # izvor sa slike = ne: ne dira se
    dodaj_vijest(baza, 4, "Sa slikama", timedelta(hours=3), slika="https://izvor.me/rss.jpg")  # već ima sliku
    dodaj_vijest(baza, 5, "Sa slikama", timedelta(0))  # preuzeta u ovom osvježavanju (upravo pokušana): ne dira se
    otvorene = []

    def preuzmi(link):
        otvorene.append(link)
        return og_za_test(link)

    assert o.ponovi_slike(SADA, {"Sa slikama"}, preuzmi=preuzmi) == 1
    assert otvorene == ["https://izvor.me/1"]
    assert slike_u_bazi(baza) == {1: "https://izvor.me/1/og.jpg", 2: None, 3: None,
                                  4: "https://izvor.me/rss.jpg", 5: None}


def test_ponovni_pokusaj_najvise_20_najnovijih(baza):
    for i in range(1, 26):
        dodaj_vijest(baza, i, "Sa slikama", timedelta(minutes=10 * i))  # 1 je najnovija
    otvorene = []

    def preuzmi(link):
        otvorene.append(link)
        return og_za_test(link)

    assert o.ponovi_slike(SADA, {"Sa slikama"}, preuzmi=preuzmi) == o.PONOVI_SLIKE_NAJVISE == 20
    assert sorted(otvorene) == sorted(f"https://izvor.me/{i}" for i in range(1, 21))
    stanje = slike_u_bazi(baza)
    assert all(stanje[i] for i in range(1, 21)) and not any(stanje[i] for i in range(21, 26))


def test_ponovni_pokusaj_preskace_izvor_koji_je_odbio_zahtjev(baza):
    dodaj_vijest(baza, 1, "Odbija", timedelta(hours=1))
    dodaj_vijest(baza, 2, "Radi", timedelta(hours=1))
    odbijeni = {"Odbija"}  # odbio je zahtjev u prvom preuzimanju istog osvježavanja
    otvorene = []

    def preuzmi(link):
        otvorene.append(link)
        return og_za_test(link)

    assert o.ponovi_slike(SADA, {"Odbija", "Radi"}, odbijeni, preuzmi=preuzmi) == 1
    assert otvorene == ["https://izvor.me/2"]


def test_ponovni_pokusaj_neuspio_zahtjev_ostavlja_vijest_bez_slike(baza):
    dodaj_vijest(baza, 1, "Sa slikama", timedelta(hours=1))

    def pada(link):
        raise requests.Timeout("probna greška")

    assert o.ponovi_slike(SADA, {"Sa slikama"}, preuzmi=pada) == 0
    assert slike_u_bazi(baza) == {1: None}


# ---------- logo koji se ponavlja ----------

def test_ponovljene_slike():
    adrese = ["https://x.me/logo.png"] * 3 + ["https://x.me/a.jpg", "https://x.me/b.jpg", "https://x.me/b.jpg", None]
    assert sv.ponovljene_slike(adrese) == {"https://x.me/logo.png"}


@pytest.fixture
def klijent(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    logo = "https://izvor.me/logo.png"
    # probne vijesti (samo za test): (id, izvor, slika)
    probne = [(1, "Sa slikama", "https://izvor.me/1.jpg"), (2, "Sa slikama", logo), (3, "Sa slikama", logo),
              (4, "Sa slikama", logo), (5, "Bez slika", "https://drugi.me/5.jpg"), (6, "Sa slikama", None)]
    with Sesija() as s:
        s.add_all([RssIzvor(naziv="Sa slikama", url="https://izvor.me/feed", sajt="https://izvor.me", jezik="cnr",
                            opsti=False, slike=True),
                   RssIzvor(naziv="Bez slika", url="https://drugi.me/feed", sajt="https://drugi.me", jezik="en",
                            opsti=False, slike=False)])
        for vid, izvor, slika in probne:
            t = SADA - timedelta(hours=vid)
            s.add(Vijest(id=vid, link=f"https://izvor.me/{vid}", naslov=f"Vijest {vid}", naslov_kljuc=f"vijest {vid}",
                         opis="", slika_url=slika, izvor=izvor, jezik="cnr", objavljeno=t, preuzeto=t))
        s.commit()

    def sesija():
        with Sesija() as s:
            yield s

    app.dependency_overrides[daj_sesiju] = sesija
    monkeypatch.setattr(api_vijesti, "pokreni_ako_zastarjelo", lambda s: None)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_api_skriva_logo_koji_se_ponavlja_i_slike_izvora_bez_slika(klijent):
    slike_po_id = {v["id"]: v["slika_url"] for v in klijent.get("/api/vijesti").json()["vijesti"]}
    assert slike_po_id == {1: "https://izvor.me/1.jpg", 2: None, 3: None, 4: None, 5: None, 6: None}
