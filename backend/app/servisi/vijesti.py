"""Obrada vijesti iz RSS-a: čišćenje teksta, duplikati, filter tema i pretraga izraza.

Pravila za izraze (data/vijesti_teme.csv, data/vijesti_kljucne_rijeci.csv):
  - traže se CIJELE riječi („Serbia" ne pogađa „Serbian", „Austria" ne pogađa „Australia");
  - `*` na kraju riječi = bilo koji nastavak („Pljevlj*" -> Pljevlja, Pljevljima; „Serbian*" -> Serbians);
  - izraz od više riječi: riječi redom, razmak između njih može biti bilo koji („Crn* Gor*" -> Crnoj Gori);
  - izraz koji počinje VELIKIM slovom traži se tačno tako („Malta" ne pogađa „malta" = građevinski
    materijal, „EPS" ne pogađa „eps"); izraz malim slovima traži se bez obzira na veličinu slova.
"""
import html
import re
import unicodedata
from datetime import datetime, timedelta
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import lxml.html

DUZINA_OPISA = 200  # znakova u prikazu
NAJVISE_OPISA = 1000  # znakova u bazi (dovoljno za označavanje; prikazuje se samo početak)
CUVAJ_DANA = 60

# WordPress na kraj opisa dodaje „The post <naslov> appeared first on <sajt>." (i bez razmaka ispred)
_WORDPRESS_PODNOZJE = re.compile(r"\s*The post\b.*?\bappeared first on\b.*$", re.DOTALL)
# „[…]" ili „[...]" na kraju skraćenog opisa
_ZAGRADA_NASTAVKA = re.compile(r"\s*\[(?:…|\.\.\.|&hellip;)\]\s*$")
_RAZMACI = re.compile(r"\s+")
# Naslov koji je samo datum (npr. „08.12.2026." na sajtu Agencije za zaštitu životne sredine: pravna obavještenja)
_SAMO_DATUM = re.compile(r"^\s*\d{1,2}\.\s?\d{1,2}\.\s?\d{4}\.?\s*$")


# Emodži i slični piktogrami (npr. 📢 ✅ 💚 iz opisa crnogorskih portala): interfejs je bez emodžija (docs/dizajn.md)
_EMODZI = re.compile("[🀀-🫿☀-➿⬀-⯿️‍]")


def ocisti_html(tekst: str | None) -> str:
    """HTML iz RSS opisa -> običan tekst (bez oznaka, slika i entiteta), jedan red, bez WordPress podnožja."""
    if not tekst:
        return ""
    if "<" in tekst:
        try:
            dokument = lxml.html.fragment_fromstring(tekst, create_parent="div")
            for el in dokument.iter("script", "style"):
                el.drop_tree()
            tekst = dokument.text_content()
        except Exception:  # neispravan HTML: grubo uklanjanje oznaka
            tekst = re.sub(r"<[^>]+>", " ", tekst)
    tekst = html.unescape(tekst).replace(" ", " ")
    tekst = _WORDPRESS_PODNOZJE.sub("", tekst)
    tekst = _EMODZI.sub(" ", tekst)
    tekst = _RAZMACI.sub(" ", tekst).strip()
    return _ZAGRADA_NASTAVKA.sub("", tekst).strip()


def skrati(tekst: str, duzina: int = DUZINA_OPISA) -> str:
    """Skraćuje na granici riječi i dodaje „…" (tekst do `duzina` znakova ostaje isti)."""
    if len(tekst) <= duzina:
        return tekst
    rez = tekst[:duzina]
    if " " in rez:
        rez = rez[: rez.rfind(" ")]
    return rez.rstrip(" ,;:.-–—") + "…"


# Oznake jezika u nazivu izvora (npr. „Balkan Green Energy News (srpski)"): služe samo da se u bazi razlikuju
# dva feeda istog sajta; jezik vijesti se ne prikazuje, pa se oznaka skida iz naziva za prikaz.
OZNAKE_JEZIKA = (" (srpski)", " (engleski)", " (crnogorski)")


def naziv_za_prikaz(naziv: str) -> str:
    """Naziv izvora bez oznake jezika: „Balkan Green Energy News (srpski)" -> „Balkan Green Energy News"."""
    for oznaka in OZNAKE_JEZIKA:
        if naziv.endswith(oznaka):
            return naziv[: -len(oznaka)]
    return naziv


def je_cirilica(naslov: str) -> bool:
    """Da li je naslov pretežno na ćirilici. Takve vijesti se preskaču u svim feedovima (npr. makedonske
    verzije BGEN vijesti koje postoje i latinicom); aplikacija je na latinici."""
    slova = [z for z in naslov if z.isalpha()]
    return bool(slova) and sum("\u0400" <= z <= "\u04ff" for z in slova) > len(slova) / 2


def link_drugog_jezika_iz_html(sadrzaj: str, sajt: str, osim: str | None = None) -> str:
    """Iz prekidača jezika na stranici članka (linkovi sa klasom „language-item") vraća link istog članka na
    sajtu `sajt` (npr. engleska verzija), a ne na sajtu `osim` (npr. srpsko izdanje u podfolderu /rs) i ne
    naslovnu stranu. "" = stranica nema taj link (članak nije preveden ili sajt ga nije povezao)."""
    trazeni = ocisti_link(sajt).rstrip("/")
    izbjegni = ocisti_link(osim).rstrip("/") if osim else None
    for href, klasa in re.findall(r'<a\s[^>]*?href="([^"]+)"[^>]*?class="([^"]*)"', sadrzaj):
        if "language-item" not in klasa.split():
            continue
        link = ocisti_link(html.unescape(href)).rstrip("/")
        if izbjegni and (link == izbjegni or link.startswith(izbjegni + "/")):
            continue
        if link.startswith(trazeni + "/"):
            return link
    return ""


def naslov_je_datum(naslov: str) -> bool:
    return bool(_SAMO_DATUM.match(naslov))


def kljuc_naslova(naslov: str) -> str:
    """Naslov za poređenje duplikata: mala slova, bez dijakritika i interpunkcije, jedan razmak."""
    tekst = naslov.lower().replace("đ", "dj")
    tekst = "".join(z for z in unicodedata.normalize("NFKD", tekst) if not unicodedata.combining(z))
    tekst = re.sub(r"[^\w\s]", " ", tekst)
    return _RAZMACI.sub(" ", tekst).strip()


def ocisti_link(link: str) -> str:
    """Link bez utm_ parametara (praćenje kampanja), bez sidra (#...) i bez kose crte na kraju putanje."""
    dijelovi = urlsplit(link.strip())
    upit = urlencode([(k, v) for k, v in parse_qsl(dijelovi.query, keep_blank_values=True)
                      if not k.lower().startswith("utm_")])
    putanja = dijelovi.path.rstrip("/") or "/"
    return urlunsplit((dijelovi.scheme, dijelovi.netloc.lower(), putanja, upit, ""))


def datum_objave(objavljeno: datetime | None, sada: datetime) -> datetime:
    """Vijest bez datuma dobija vrijeme preuzimanja; datum iz budućnosti (greška u feedu) se svodi na sada."""
    if objavljeno is None or objavljeno > sada + timedelta(hours=1):
        return sada
    return objavljeno


# ---------- Slika za pregled linka ----------

# Ista adresa slike u ovoliko ili više vijesti = logo ili opšta slika sajta, ne fotografija vijesti
PRAG_LOGOA = 3
NAJDUZA_ADRESA_SLIKE = 1000


def adresa_slike(adresa: str | None, osnova: str) -> str | None:
    """Adresa slike iz RSS-a ili og:image -> puna https:// adresa, ili None.

    Relativna adresa („/slike/a.jpg", „//cdn.x/a.jpg") pretvara se u punu prema adresi članka (`osnova`).
    Sve što na kraju nije https:// (http://, data:, javascript:...) se odbacuje: pregledač bi http sliku
    na https stranici blokirao ili upozorio.
    """
    if not adresa:
        return None
    adresa = html.unescape(adresa).strip()
    if not adresa or any(z.isspace() for z in adresa):
        return None
    try:
        puna = urljoin(osnova, adresa)
        dijelovi = urlsplit(puna)
    except ValueError:
        return None
    if dijelovi.scheme.lower() != "https" or not dijelovi.netloc or len(puna) > NAJDUZA_ADRESA_SLIKE:
        return None
    return puna


def ponovljene_slike(adrese) -> set[str]:
    """Adrese slika koje se javljaju u PRAG_LOGOA ili više vijesti (logo sajta, opšta slika), za skrivanje."""
    brojevi: dict[str, int] = {}
    for a in adrese:
        if a:
            brojevi[a] = brojevi.get(a, 0) + 1
    return {a for a, n in brojevi.items() if n >= PRAG_LOGOA}


# ---------- Pretraga izraza ----------

def _priprema_teksta(tekst: str) -> str:
    """Ujednačava apostrofe i razmake prije pretrage („Georgia’s" = „Georgia's")."""
    return tekst.replace("’", "'").replace(" ", " ")


def obrazac(izraz: str) -> str:
    """Izraz iz CSV-a -> regularni izraz (vidi pravila na vrhu modula)."""
    rijeci = []
    for rijec in izraz.split():
        if rijec.endswith("*"):
            rijeci.append(re.escape(rijec[:-1]) + r"\w*")
        else:
            rijeci.append(re.escape(rijec))
    jezgro = r"\s+".join(rijeci)
    tacno = izraz[:1].isupper()
    return rf"(?<!\w){jezgro}(?!\w)" if tacno else rf"(?i:(?<!\w){jezgro}(?!\w))"


def spoji_obrasce(izrazi: list[str]) -> re.Pattern | None:
    """Više izraza -> jedan regularni izraz (pogodak = bilo koji izraz). Prazna lista -> None."""
    izrazi = [i.strip() for i in izrazi if i and i.strip()]
    if not izrazi:
        return None
    return re.compile("|".join(obrazac(i) for i in izrazi))


def obrazac_preskoka(preskoci: list[tuple[str, bool]]) -> re.Pattern | None:
    """Obrasci naslova koji nisu vijesti (data/vijesti_preskoci.csv) -> jedan regularni izraz.

    Bez razlike velikih i malih slova („JAVNI POZIV" = „Javni poziv"); izraz sa `samo_na_pocetku`
    pogađa samo kad naslov njime počinje („Tender za nabavku…" da, „EPCG raspisala tender…" ne).
    """
    dijelovi = []
    for izraz, samo_na_pocetku in preskoci:
        if izraz and izraz.strip():
            o = obrazac(izraz.strip().lower())
            dijelovi.append(rf"^\W*{o}" if samo_na_pocetku else o)
    return re.compile("|".join(dijelovi), re.IGNORECASE) if dijelovi else None


def nije_vijest(obrazac_presk: re.Pattern | None, naslov: str, opis: str = "",
                obrazac_opisa: re.Pattern | None = None) -> bool:
    """Naslov odgovara obrascu iz data/vijesti_preskoci.csv, ili opis obrascu sa `gdje` = naslov_ili_opis."""
    if obrazac_presk and obrazac_presk.search(_priprema_teksta(naslov)):
        return True
    return bool(obrazac_opisa and opis and obrazac_opisa.search(_priprema_teksta(opis)))


def obrasci_preskoka(redovi) -> tuple[re.Pattern | None, re.Pattern | None]:
    """Redovi (izraz, samo_na_pocetku, i_u_opisu) iz tabele vijesti_preskoci -> (obrazac naslova, obrazac opisa).
    Obrazac naslova sadrži sva pravila; obrazac opisa samo ona sa `i_u_opisu`."""
    redovi = list(redovi)
    return (obrazac_preskoka([(i, p) for i, p, _ in redovi]),
            obrazac_preskoka([(i, False) for i, _, u_opisu in redovi if u_opisu]))


def sadrzi(obrazac_teme: re.Pattern | None, tekst: str, izuzeci: re.Pattern | None = None) -> bool:
    """Da li tekst sadrži temu. Izuzeci (npr. „Ministarstvo energetike") se prvo brišu iz teksta,
    pa vijest koja temu pominje samo kroz njih ne prolazi."""
    tekst = _priprema_teksta(tekst)
    if izuzeci:
        tekst = izuzeci.sub(" ", tekst)
    return bool(obrazac_teme and obrazac_teme.search(tekst))


def prolazi_temu(obrazac_teme: re.Pattern | None, naslov: str, opis: str, izuzeci: re.Pattern | None = None,
                 tema_u_naslovu: bool = False) -> bool:
    """Filter tema za vijest iz opšteg izvora: tema u naslovu ili opisu, a za izvore sa `tema_u_naslovu`
    (rss_izvori.csv, npr. portal Vijesti) samo u naslovu."""
    return sadrzi(obrazac_teme, naslov if tema_u_naslovu else f"{naslov} {opis}", izuzeci)


# ---------- Nove vijesti iz jednog feeda ----------

def nove_vijesti(stavke, *, izvor: str, jezik: str, opsti: bool, obrazac_teme: re.Pattern | None,
                 poznati_linkovi: set[str], poznati_kljucevi: set[str], sada: datetime,
                 obrazac_presk: re.Pattern | None = None, slike: bool = True,
                 izuzeci_teme: re.Pattern | None = None, tema_u_naslovu: bool = False,
                 obrazac_opisa: re.Pattern | None = None) -> list[dict]:
    """Stavke jednog feeda -> redovi za tabelu vijesti (samo nove).

    `slika_url` je slika iz RSS-a (samo https://) ako izvor ima slike (`slike`); inače None. Vijesti bez
    slike iz RSS-a dobijaju kasnije og:image sa stranice članka (app/osvjezavanje.py).

    Preskače se: naslov koji je samo datum, naslov na ćirilici, naslov koji nije vijest (javni poziv, tender,
    čestitka, oglas za posao: `obrazac_presk`; plaćeni sadržaj i u opisu: `obrazac_opisa`), vijest starija od 60 dana, vijest iz opšteg izvora koja ne
    prođe filter tema (kod `tema_u_naslovu` tema mora biti u naslovu), i duplikat (isti link bez utm_ parametara ILI isti naslov bez velikih slova,
    dijakritika i interpunkcije, iz bilo kog izvora). `poznati_*` se dopunjavaju, pa se duplikati
    prepoznaju i unutar istog osvježavanja.
    """
    granica = sada - timedelta(days=CUVAJ_DANA)
    redovi = []
    for s in stavke:
        naslov = ocisti_html(s.naslov)
        if not naslov or naslov_je_datum(naslov) or nije_vijest(obrazac_presk, naslov):
            continue
        if je_cirilica(naslov):  # u svim feedovima
            continue
        link = ocisti_link(s.link)
        if len(link) > 1000:
            continue
        objavljeno = datum_objave(s.objavljeno, sada)
        if objavljeno < granica:
            continue
        opis = ocisti_html(s.opis)
        if opis == naslov:  # neki feedovi ponavljaju naslov kao opis
            opis = ""
        if nije_vijest(None, naslov, opis, obrazac_opisa):
            continue
        if opsti and not prolazi_temu(obrazac_teme, naslov, opis, izuzeci_teme, tema_u_naslovu):
            continue
        kljuc = kljuc_naslova(naslov)[:500]
        if link in poznati_linkovi or kljuc in poznati_kljucevi:
            continue
        poznati_linkovi.add(link)
        poznati_kljucevi.add(kljuc)
        slika = adresa_slike(getattr(s, "slika", None), link) if slike else None
        redovi.append(dict(link=link, naslov=naslov[:500], naslov_kljuc=kljuc, opis=opis[:NAJVISE_OPISA],
                           slika_url=slika, izvor=izvor, jezik=jezik, objavljeno=objavljeno, preuzeto=sada))
    return redovi


# ---------- Označavanje po državi ----------

class Oznacivac:
    """Pronalazi države koje vijest pominje, po ključnim riječima iz data/vijesti_kljucne_rijeci.csv.

    Za svaku državu: iz teksta se prvo obrišu njeni izuzeci (npr. „Georgia Power" za Gruziju), pa se traži
    bilo koji njen pojam. Jedna vijest može pominjati više država.
    """

    def __init__(self, kljucne_rijeci: list[tuple[str, str, str]]):
        pojmovi: dict[str, list[str]] = {}
        izuzeci: dict[str, list[str]] = {}
        for iso3, izraz, vrsta in kljucne_rijeci:
            (izuzeci if vrsta == "izuzetak" else pojmovi).setdefault(iso3, []).append(izraz)
        self._drzave = [(iso3, spoji_obrasce(lista), spoji_obrasce(izuzeci.get(iso3, [])))
                        for iso3, lista in pojmovi.items()]

    def oznaci(self, tekst: str) -> set[str]:
        tekst = _priprema_teksta(tekst)
        nadjene = set()
        for iso3, pojmovi, izuzeci in self._drzave:
            t = izuzeci.sub(" ", tekst) if izuzeci else tekst
            if pojmovi.search(t):
                nadjene.add(iso3)
        return nadjene


def drzave_vijesti(oznacivac: Oznacivac, naslov: str, opis: str, drzava_izvora: str | None) -> set[str]:
    """Države vijesti; vijest sa izvora iz određene države (npr. crnogorski portal) bez ijedne pogođene
    države pripisuje se toj državi."""
    drzave = oznacivac.oznaci(f"{naslov}\n{opis}")
    if not drzave and drzava_izvora:
        drzave = {drzava_izvora}
    return drzave


# ---------- Redosljed ----------

CRNA_GORA = "MNE"
GRUPE = ("crna_gora", "zapadni_balkan", "evropa")


def grupa_vijesti(drzave: set[str] | list[str], zapadni_balkan: set[str]) -> str:
    """Crna Gora na vrhu, zatim ostatak Zapadnog Balkana, pa ostala Evropa (i vijesti bez države)."""
    if CRNA_GORA in drzave:
        return "crna_gora"
    if any(d in zapadni_balkan for d in drzave):
        return "zapadni_balkan"
    return "evropa"


def sortiraj(vijesti: list, grupa_od, objavljeno_od) -> list:
    """Po grupi (Crna Gora -> Zapadni Balkan -> Evropa), unutar grupe od najnovije."""
    return sorted(vijesti, key=lambda v: (GRUPE.index(grupa_od(v)), -objavljeno_od(v).timestamp()))
