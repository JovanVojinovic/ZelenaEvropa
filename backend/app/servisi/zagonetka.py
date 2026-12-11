"""Zagonetka „Pogodi državu": izbor države dana, tragovi iz podataka sa sajta i redosljed tragova.

Čiste funkcije (bez baze i mreže). Ulaz su „činjenice" (Cinjenice) koje app/citanje_zagonetke.py
pročita iz baze ISTIM funkcijama koje koriste mapa, tabela, panel, Vremeplov i mapa „Sada", pa se
brojke, rangovi i prosjek EU u tragovima poklapaju sa onim što korisnik vidi na sajtu.

Glavna pravila (vidi i docs/napredak.md, korak 7):
- uvijek 6 tragova; 6. je uvijek susjed („Graniči se sa …");
- posle svakog traga broj država koje odgovaraju svim dosadašnjim tragovima opada;
- dok odgovara više od 7 država, trag se mora moći provjeriti bez znanja odgovora (mapa, tabela,
  mapa „Put do 2030", mapa „Sada" ili panel IMENOVANE države); tragovi iz panela kandidata (Trend,
  njen Vremeplov, proizvodnja po izvorima) dozvoljeni su tek kad odgovara 7 ili manje;
- posle 6 tragova odgovara samo tražena država; posle 4. poželjno najviše 3;
- ista vrsta traga najviše dva puta; prvo slovo naziva samo ako drugačije ne ide.
"""
import hashlib
import math
import logging
import random
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from app.padezi import instrumental
from app.servisi.poredjenje import ocjena_prema_eu
from app.servisi.vremenska_masina import NADJENA, NAJBOLJA, VremenskaMasina

log = logging.getLogger(__name__)

BROJ_TRAGOVA = 6
# Zagonetka br. 1 je bila 11. 12. 2026. (dan se računa po vremenu u Podgorici)
POCETAK = date(2026, 12, 11)
ZONA_ZAGONETKE = "Europe/Podgorica"
# Tragovi iz panela kandidata dozvoljeni su tek kad odgovara najviše ovoliko država
PRAG_PANELA = 7
# Poželjan broj država koje odgovaraju posle tragova 1–5 (od najšireg ka najužem traga)
CILJ_BROJA = (24, 13, 7, 3, 2)
# Posle 4. traga poželjno najviše ovoliko država
POSLE_CETVRTOG = 3
# Čvrsta pravila toka: prvi trag je širok (odgovara bar ovoliko država), a država nije jasna prije 4. traga
NAJMANJE_POSLE_PRVOG = 10
NAJMANJE_POSLE_TRECEG = 2
# Trag uživo smije zamijeniti godišnji samo ako tok sužavanja ostane skoro jednako postepen
TOLERANCIJA_UZIVO = 0.8
GODINA_TRENDA = 2015
# Trag uživo: uslov mora važiti u svakom od posljednja 24 potpuna sata države; sat bez podataka se
# preskače, ali mora postojati bar ovoliko sati (inače se država ne može provjeriti)
SATI_UZIVO = 24
NAJMANJE_SATI_UZIVO = 18
NAJBOLJIH = 10  # „među 10 država sa najčistijom strujom"

# Imenovane (referentne) države za poređenje: Crna Gora, poznate velike države i još nekoliko
POZNATE = ("MNE", "DEU", "FRA", "ITA", "ESP", "POL")
OSTALE_REFERENCE = ("GBR", "SRB", "HRV", "AUT", "GRC", "SWE", "NLD", "ROU")

# Vrste tragova
EU = "eu"                    # strana prosjeka EU na mapi
RANG = "rang"                # rang u opsegu (tabela)
POREDI = "poredi"            # poređenje sa imenovanom državom
VREMEPLOV = "vremeplov"      # Vremeplov imenovane države
PUT = "put"                  # status na mapi „Put do 2030"
STATUS = "status"            # odnos prema EU
TREND = "trend"              # grafik Trend u panelu kandidata
UZOR = "uzor"                # Vremeplov u panelu kandidata
UZIVO_MAPA = "uzivo_mapa"    # mapa „Sada" (cijela 24 sata)
UZIVO_IZVORI = "uzivo_izvori"  # proizvodnja po izvorima u panelu „Sada" kandidata
SUSJED = "susjed"
SLOVO = "slovo"
JEDNOM = {PUT, STATUS, SUSJED, SLOVO, UZIVO_MAPA, UZIVO_IZVORI}
NAJVISE_PO_VRSTI = 2
# Među godišnjim tragovima isti pokazatelj samo jednom (npr. ne „Sitne čestice lošija od EU" pa „Sitne čestice
# 31.–40. mjesto"); dvaput samo kao izuzetak, kad bez toga ne ostaje jedna država posle 6 tragova (napredak.md).
NAJVISE_PO_POKAZATELJU = 1
NAJVISE_PO_POKAZATELJU_IZUZETAK = 2
# Odnos prema EU (članica / kandidat …) najranije kao 3. trag: prvi tragovi šalju korisnika na sajt
NAJRANIJE_STATUS = 3
# Prvi trag dnevne zagonetke: pokazatelji su podijeljeni u dvije grupe koje se smjenjuju po danima, pa prvi trag
# nikad nije o istom pokazatelju (pa ni iste vrste i o istom pokazatelju) kao prvi trag prethodnog dana. Pravilo ne
# zavisi od plana prethodnog dana (nema lanca „juče zavisi od prekjuče"). Trag uživo nikad nije prvi.
GRUPE_PRVOG_TRAGA = (
    frozenset({"co2_po_stanovniku", "otpad_po_stanovniku"}),
    frozenset({"udio_oie_u_bruto_potrosnji", "izlozenost_pm25", "put_do_2030"}),
)

KRATKI_NAZIVI = {
    "co2_po_stanovniku": "CO₂ po stanovniku",
    "udio_oie_u_bruto_potrosnji": "Obnovljivi izvori",
    "otpad_po_stanovniku": "Otpad",
    "izlozenost_pm25": "Sitne čestice",
}
PUT_DO_2030 = "put_do_2030"
NAZIVI_STATUSA_PUTA = {
    "ispunila": "ispunila cilj", "na_putu": "na putu", "blizu_cilja": "blizu cilja", "kasni": "kasni",
    "nazaduje": "nazaduje", "nema_cilja": "nema cilja",
}

# Kratka verzija traga (kartica na mapi, jedan red): oko 30 znakova, NAJVISE_KRATKO je čvrsta granica (test)
NAJVISE_KRATKO = 32
KRATKO_POKAZATELJ = {
    "co2_po_stanovniku": "CO₂", "udio_oie_u_bruto_potrosnji": "OIE", "otpad_po_stanovniku": "Otpad",
    "izlozenost_pm25": "Sitne čestice",
}
# Poređenje: „Više OIE nego Italija" (nominativ iza „nego", pa ne trebaju padeži naziva)
KRATKO_POREDJENJE = {
    "co2_po_stanovniku": ("Veći CO₂", "Manji CO₂"), "udio_oie_u_bruto_potrosnji": ("Više OIE", "Manje OIE"),
    "otpad_po_stanovniku": ("Više otpada", "Manje otpada"), "izlozenost_pm25": ("Više PM2.5", "Manje PM2.5"),
}
KRATKO_TREND = {  # naziv i glagol (porastao/pao) u pravom rodu
    "co2_po_stanovniku": ("CO₂", "porastao", "pao"), "udio_oie_u_bruto_potrosnji": ("OIE", "porastao", "pao"),
    "otpad_po_stanovniku": ("otpad", "porastao", "pao"), "izlozenost_pm25": ("čestice", "porasle", "pale"),
}
KRATKO_OCJENE = {"bolje": "bolja od EU", "blizu": "blizu prosjeka EU", "losije": "lošija od EU"}
# Dugi nazivi država u kratkim tragovima
KRATKI_NAZIVI_DRZAVA = {"GBR": "UK", "BIH": "BiH", "MKD": "S. Makedonija"}

# Grupe izvora struje (ENTSO-E šifre) za tragove iz proizvodnje po izvorima
GRUPE_IZVORA = {
    "nuklearna": ("B14",), "vjetar": ("B18", "B19"), "hidro": ("B11", "B12"),
    "ugalj": ("B02", "B03", "B05", "B07", "B08"), "gas": ("B04",), "sunce": ("B16",), "biomasa": ("B01",),
}
# Pragovi udjela izvora (od najvećeg): trag uzima najveći koji važi u svakom od 24 sata (sa rezervom 2 p.p.)
PRAGOVI_IZVORA = (("75", 75.0, "tri četvrtine"), ("67", 200 / 3, "dvije trećine"), ("50", 50.0, "polovine"),
                  ("33", 100 / 3, "trećine"), ("25", 25.0, "četvrtine"), ("20", 20.0, "petine"),
                  ("10", 10.0, "desetine"))
REZERVA_PRAGA = 2.0
KRATKO_GRUPA = {  # genitiv, kratko: „Iz uglja > ½ struje"
    "nuklearna": "nuklearnih el.", "vjetar": "vjetra", "hidro": "hidroelektrana", "ugalj": "uglja",
    "gas": "gasa", "sunce": "sunca", "biomasa": "biomase",
}
KRATKO_PRAGA = {"75": "¾", "67": "⅔", "50": "½", "33": "⅓", "25": "¼", "20": "⅕", "10": "⅒"}
NAZIVI_GRUPA = {  # u genitivu: „udio vjetra", „najviše struje iz uglja"
    "nuklearna": "nuklearnih elektrana", "vjetar": "vjetra (na kopnu i na moru)",
    "hidro": "hidroelektrana (protočnih i akumulacionih)", "ugalj": "uglja i sličnih goriva (u panelu: lignit, kameni ugalj, gas iz uglja, uljni škriljac, treset)",
    "gas": "prirodnog gasa", "sunce": "sunca", "biomasa": "biomase",
}


# ---------- Činjenice (ulaz) ----------

@dataclass
class PodaciPokazatelja:
    """Godišnji pokazatelj kako ga prikazuju mapa, tabela, Trend i Vremeplov."""
    kod: str
    jedinica: str
    vece_je_bolje: bool
    vrijednosti: dict[str, tuple[int, float]]           # iso3 -> (godina, vrijednost) kao na mapi
    rangovi: dict[str, int]                              # kao u tabeli (jednake vrijednosti dijele rang)
    eu: tuple[int, float] | None                         # prosjek EU na mapi (godina, vrijednost)
    serije: dict[str, list[tuple[int, float]]] = field(default_factory=dict)  # Trend (samo naše države)
    vremeplov: dict[str, VremenskaMasina] = field(default_factory=dict)       # rezultat Vremeplova po državi

    @property
    def kratko(self) -> str:
        return KRATKI_NAZIVI.get(self.kod, self.kod)


@dataclass
class SatStruje:
    intenzitet: float               # g CO₂/kWh
    udio_oie: float                 # %
    udjeli: dict[str, float]        # grupa izvora -> % proizvodnje (kao „proizvodnja po izvorima" u panelu)


@dataclass
class StrujaDrzave:
    sati: dict[datetime, SatStruje]   # potpuni sati (UTC), posljednja ~3 dana
    posljednji: datetime              # sat koji mapa „Sada" prikazuje za ovu državu
    mapa_intenzitet: float
    mapa_oie: float


@dataclass
class PodaciUzivo:
    drzave: dict[str, StrujaDrzave]
    eu_po_satu: dict[datetime, tuple[float, float]]   # sat -> (intenzitet, udio OIE), isto kao mapa „Sada"
    eu_mapa: tuple[float, float] | None                # prosjek EU koji mapa „Sada" trenutno prikazuje


@dataclass
class Cinjenice:
    drzave: list[str]                       # iso3, abecedno (redosljed bitova u maskama)
    nazivi: dict[str, str]
    statusi: dict[str, str]                 # clanica_eu / zapadni_balkan / kandidat / van_eu
    susjedi: dict[str, set[str]]
    pokazatelji: dict[str, PodaciPokazatelja]
    put: dict[str, str] = field(default_factory=dict)       # status na mapi „Put do 2030"
    put_detalj: dict[str, tuple[float | None, int | None, float | None]] = field(default_factory=dict)
    koordinate: dict[str, tuple[float, float]] = field(default_factory=dict)  # glavni grad (lat, lon)
    uzivo: PodaciUzivo | None = None

    def __post_init__(self):
        self.drzave = sorted(self.drzave)
        self._indeks = {iso3: i for i, iso3 in enumerate(self.drzave)}

    def bit(self, iso3: str) -> int:
        return 1 << self._indeks[iso3]

    def maska(self, iso3s) -> int:
        m = 0
        for i in iso3s:
            if i in self._indeks:
                m |= 1 << self._indeks[i]
        return m

    @property
    def sve(self) -> int:
        return (1 << len(self.drzave)) - 1

    def iz_maske(self, maska: int) -> list[str]:
        return [d for i, d in enumerate(self.drzave) if maska >> i & 1]


def broj_jedinica(maska: int) -> int:
    return bin(maska).count("1")


# ---------- Država dana, vježba, udaljenost ----------

def broj_zagonetke(dan: date) -> int:
    return (dan - POCETAK).days + 1


def dan_zagonetke(broj: int) -> date:
    return POCETAK + timedelta(days=broj - 1)


def _redosljed_ciklusa(drzave: list[str], ciklus: int) -> list[str]:
    redosljed = sorted(drzave)
    random.Random(f"zagonetka-ciklus-{ciklus}").shuffle(redosljed)
    return redosljed


def drzava_dana(dan: date, drzave: list[str]) -> str:
    """Determinisano iz datuma: države idu redom jedne nasumične permutacije (ciklus od 41 dan), pa se
    nijedna ne ponavlja dok se ne prođu sve. Nova permutacija za svaki ciklus; ako bi prva država novog
    ciklusa bila ista kao posljednja prethodnog, zamijene se prve dvije (nikad ista dva dana zaredom)."""
    d = (dan - POCETAK).days
    ciklus, pozicija = divmod(d, len(drzave))
    redosljed = _redosljed_ciklusa(drzave, ciklus)
    if ciklus > 0 and redosljed[0] == _redosljed_ciklusa(drzave, ciklus - 1)[-1]:
        redosljed[0], redosljed[1] = redosljed[1], redosljed[0]
    return redosljed[pozicija]


def pokazatelji_prvog_traga(dan: date | None) -> frozenset[str] | None:
    """Pokazatelji dozvoljeni za 1. trag tog dana (None = bez ograničenja, npr. „Vježbaj")."""
    if dan is None:
        return None
    return GRUPE_PRVOG_TRAGA[(dan - POCETAK).days % len(GRUPE_PRVOG_TRAGA)]


def drzava_vjezbe(token: str, drzave: list[str]) -> str:
    """Režim „Vježbaj": država se izvodi iz nasumičnog tokena na serveru; frontend dobija samo token."""
    h = int(hashlib.sha256(f"vjezba-{token}".encode()).hexdigest(), 16)
    return sorted(drzave)[h % len(drzave)]


def udaljenost_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Udaljenost po velikom krugu (haversine), u km."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def smjer_stepeni(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Početni smjer (azimut) od a ka b: 0 = sjever, 90 = istok."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    y = math.sin(lon2 - lon1) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(lon2 - lon1)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


SMJEROVI = ("sjever", "sjeveroistok", "istok", "jugoistok", "jug", "jugozapad", "zapad", "sjeverozapad")


def naziv_smjera(stepeni: float) -> str:
    return SMJEROVI[round(stepeni / 45) % 8]


# ---------- Tragovi ----------

@dataclass
class Trag:
    kljuc: str                 # jedinstven opis traga (ne otkriva traženu državu)
    vrsta: str
    tekst: str
    maska: int                 # države koje odgovaraju tragu
    detalj: str = ""           # stvarna vrijednost tražene države (prikazuje se tek na kraju igre)
    pokazatelj: str | None = None
    referenca: str | None = None   # imenovana država (ne ponavlja se u istoj zagonetki)
    iz_panela: bool = False        # provjerava se u panelu kandidata: tek kad odgovara ≤ 7
    uzivo: bool = False
    sirina_ranga: int | None = None
    poznata: bool = True           # referenca je poznata država (prednost pri izboru)
    link: dict = field(default_factory=dict)  # „Traži na sajtu →": rezim, pokazatelj, drzava, kartica, tabela
    kratko: str = ""               # kratka verzija za karticu na mapi (najviše NAJVISE_KRATKO znakova)


def formatiraj_broj(v: float, jedinica: str = "") -> str:
    """Kao formatirajBroj na frontendu (sr-Latn-ME): decimale prema veličini, zarez, tačka za hiljade."""
    aps = abs(v)
    decimale = 0 if aps >= 100 else 1 if aps >= 10 else 2
    tekst = f"{v:,.{decimale}f}"
    if decimale:
        tekst = tekst.rstrip("0").rstrip(".")
    tekst = tekst.replace(",", " ").replace(".", ",").replace(" ", ".")
    return f"{tekst} {jedinica}".strip()


def _ocjena_mape(v: float, eu: float, vece_je_bolje: bool) -> str | None:
    """Kao boja na mapi: bolje / blizu / lošije prema prosjeku EU (prag ±10 %, isti kao mapa i panel)."""
    if eu == 0:
        return None
    return ocjena_prema_eu((v - eu) / abs(eu) * 100, vece_je_bolje)


RECI_OCJENE = {"bolje": "bolja od prosjeka EU",
               "blizu": "blizu prosjeka EU (±10 % – svijetla boja u sredini legende)",
               "losije": "lošija od prosjeka EU"}

# Poređenje sa imenovanom državom: (veće, manje) i opis
FRAZE_POREDJENJA = {
    "co2_po_stanovniku": ("veći", "manji", "CO₂ po stanovniku"),
    "udio_oie_u_bruto_potrosnji": ("veći", "manji", "udio obnovljivih izvora"),
    "otpad_po_stanovniku": ("više", "manje", "komunalnog otpada po stanovniku"),
    "izlozenost_pm25": ("veću", "manju", "izloženost sitnim česticama (PM2.5)"),
}
# Trend: naziv u rečenici i glagol (porastao/pao) u pravom rodu
FRAZE_TRENDA = {
    "co2_po_stanovniku": ("CO₂ po stanovniku", "porastao", "pao"),
    "udio_oie_u_bruto_potrosnji": ("udio obnovljivih izvora", "porastao", "pao"),
    "otpad_po_stanovniku": ("komunalni otpad po stanovniku", "porastao", "pao"),
    "izlozenost_pm25": ("izloženost sitnim česticama", "porasla", "pala"),
}
UDJELI_TRENDA = ((0.5, "polovine"), (1 / 3, "trećine"), (0.25, "četvrtine"), (0.2, "petine"), (0.1, "desetine"))
PP_TRENDA = (20, 15, 10, 5)  # za udio OIE: procentni poeni
REZERVA_TRENDA_UDIO = 0.03   # tražena država mora preći prag bar za ovoliko (da se na grafiku jasno vidi)
REZERVA_TRENDA_PP = 1.5


def _naziv(c: Cinjenice, iso3: str) -> str:
    return c.nazivi.get(iso3, iso3)


def _kratak_naziv(c: Cinjenice, iso3: str) -> str:
    return KRATKI_NAZIVI_DRZAVA.get(iso3, _naziv(c, iso3))


def _tragovi_pokazatelja(c: Cinjenice, t: str, p: PodaciPokazatelja, reference: list[str]) -> list[Trag]:
    tragovi = []
    if t not in p.vrijednosti:
        return tragovi  # tražena država nema podatak: pokazatelj se preskače
    godina, v = p.vrijednosti[t]
    j = p.jedinica
    vrijednost = f"{p.kratko}: {formatiraj_broj(v, j)} ({godina}.)"
    link_mape = {"rezim": "godisnje", "pokazatelj": p.kod}

    # a) strana prosjeka EU (boja na mapi)
    if p.eu:
        eu = p.eu[1]
        o = _ocjena_mape(v, eu, p.vece_je_bolje)
        if o:
            maska = c.maska(d for d, (_, x) in p.vrijednosti.items() if _ocjena_mape(x, eu, p.vece_je_bolje) == o)
            tragovi.append(Trag(
                kljuc=f"eu:{p.kod}:{o}", vrsta=EU, pokazatelj=p.kod, maska=maska, link=link_mape,
                tekst=f"Na mapi „{p.kratko}\" ova država je {RECI_OCJENE[o]}.",
                kratko=f"{KRATKO_POKAZATELJ[p.kod]}: {KRATKO_OCJENE[o]}",
                detalj=f"{vrijednost}; prosjek EU {formatiraj_broj(eu, j)} ({p.eu[0]}.)."))

    # b) rang u opsegu (tabela): širi opseg (10 mjesta) za ranije tragove, uži (5) za kasnije
    n = len(p.vrijednosti)
    r = p.rangovi[t]
    for sirina in (10, 5):
        od = (r - 1) // sirina * sirina + 1
        do = min(od + sirina - 1, n)
        if od == 1 and do == n:
            continue
        maska = c.maska(d for d, rr in p.rangovi.items() if od <= rr <= do)
        opseg = f"među prvih {do} mjesta" if od == 1 else f"između {od}. i {do}. mjesta"
        kratak_opseg = f"prvih {do} mjesta" if od == 1 else f"{od}.–{do}. mjesto"
        tragovi.append(Trag(
            kljuc=f"rang:{p.kod}:{od}-{do}", vrsta=RANG, pokazatelj=p.kod, maska=maska, sirina_ranga=sirina,
            link={**link_mape, "tabela": True},
            tekst=f"U tabeli „{p.kratko}\" (ispod mape: „Prikaži kao tabelu\") ova država je {opseg} (od {n}).",
            kratko=f"{KRATKO_POKAZATELJ[p.kod]}: {kratak_opseg}",
            detalj=f"{vrijednost}; {r}. od {n} u tabeli."))

    # c) poređenje sa imenovanom državom
    vise, manje, opis = FRAZE_POREDJENJA[p.kod]
    for ref in reference:
        if ref == t or ref not in p.vrijednosti:
            continue
        vr = p.vrijednosti[ref][1]
        # razlika mora biti jasno vidljiva i u zaokruženim brojevima (bar 2 %)
        if abs(v - vr) < 0.02 * max(abs(v), abs(vr)):
            continue
        veca = v > vr
        maska = c.maska(d for d, (_, x) in p.vrijednosti.items() if (x > vr if veca else x < vr))
        tragovi.append(Trag(
            kljuc=f"poredi:{p.kod}:{ref}:{'vece' if veca else 'manje'}", vrsta=POREDI, pokazatelj=p.kod,
            referenca=ref, poznata=ref in POZNATE, maska=maska,
            link={"rezim": "godisnje", "pokazatelj": p.kod, "drzava": ref, "kartica": "pregled"},
            tekst=f"Ova država ima {vise if veca else manje} {opis} nego {_naziv(c, ref)}.",
            kratko=f"{KRATKO_POREDJENJE[p.kod][0 if veca else 1]} nego {_kratak_naziv(c, ref)}",
            detalj=f"{vrijednost}; {_naziv(c, ref)}: {formatiraj_broj(vr, j)} ({p.vrijednosti[ref][0]}.)."))

    # d) Vremeplov imenovane države: tražena država je uzor ili među „ostalima"
    for ref in c.drzave:
        vm = p.vremeplov.get(ref)
        if ref == t or not vm or vm.status != NADJENA:
            continue
        navedene = [vm.uzor] + list(vm.ostali or [])
        moja = next((u for u in navedene if u.iso3 == t), None)
        if moja is None:
            continue
        tragovi.append(Trag(
            kljuc=f"vremeplov:{p.kod}:{ref}", vrsta=VREMEPLOV, pokazatelj=p.kod, referenca=ref,
            poznata=ref in POZNATE, maska=c.maska(u.iso3 for u in navedene),
            link={"rezim": "godisnje", "pokazatelj": p.kod, "drzava": ref, "kartica": "vremeplov"},
            tekst=f"Klikni na državu {_naziv(c, ref)} i otvori karticu Vremeplov (pokazatelj „{p.kratko}\"): "
                  f"ova država je jedna od navedenih.",
            kratko=f"U Vremeplovu: {_kratak_naziv(c, ref)}",
            detalj=f"{'Bila je na današnjem nivou' if moja.na_nivou else 'Prešla je današnji nivo'} države "
                   f"{_naziv(c, ref)} ({formatiraj_broj(vm.vrijednost, j)}) "
                   f"{moja.godina_nivoa}. godine ({formatiraj_broj(moja.vrijednost_nivoa, j)})."))

    # j) Trend u panelu kandidata: promjena od 2015. do posljednje godine
    tragovi.extend(_trend(c, t, p))

    # k) Vremeplov u panelu kandidata
    vm = p.vremeplov.get(t)
    if vm and vm.status == NADJENA:
        x = vm.uzor.iso3
        maska = c.maska(d for d, w in p.vremeplov.items() if w.status == NADJENA and w.uzor.iso3 == x)
        tragovi.append(Trag(
            kljuc=f"uzor:{p.kod}:{x}", vrsta=UZOR, pokazatelj=p.kod, iz_panela=True, maska=maska,
            link={"rezim": "godisnje", "pokazatelj": p.kod, "kartica": "vremeplov"},
            tekst=f"U njenom Vremeplovu (pokazatelj „{p.kratko}\") uzor je država {_naziv(c, x)}.",
            kratko=f"Uzor u Vremeplovu: {_kratak_naziv(c, x)}",
            detalj=(f"{vrijednost}; na tom nivou je {_naziv(c, x)} bila {vm.uzor.godina_nivoa}. godine."
                    if vm.uzor.na_nivou else
                    f"{vrijednost}; taj nivo je {_naziv(c, x)} prešla {vm.uzor.godina_nivoa}. godine.")))
    elif vm and vm.status == NAJBOLJA:
        maska = c.maska(d for d, w in p.vremeplov.items() if w.status == NAJBOLJA)
        tragovi.append(Trag(
            kljuc=f"uzor:{p.kod}:najbolja", vrsta=UZOR, pokazatelj=p.kod, iz_panela=True, maska=maska,
            link={"rezim": "godisnje", "pokazatelj": p.kod, "kartica": "vremeplov"},
            tekst=f"U njenom Vremeplovu (pokazatelj „{p.kratko}\") piše da je ispred svih ostalih država.",
            kratko="Vremeplov: ispred svih država",
            detalj=f"{vrijednost}; najbolja od svih država po ovom pokazatelju."))
    return tragovi


def _promjena_trenda(p: PodaciPokazatelja, d: str) -> tuple[float, int] | None:
    """Promjena od GODINA_TRENDA do posljednje godine (kao na mapi): udio za relativne pokazatelje,
    procentni poeni za udio OIE. None ako nema obje vrijednosti."""
    if d not in p.vrijednosti:
        return None
    pocetak = dict(p.serije.get(d, [])).get(GODINA_TRENDA)
    godina, kraj = p.vrijednosti[d]
    if pocetak is None or godina <= GODINA_TRENDA:
        return None
    if p.jedinica == "%":
        return kraj - pocetak, godina
    if pocetak == 0:
        return None
    return (kraj - pocetak) / abs(pocetak), godina


def _trend(c: Cinjenice, t: str, p: PodaciPokazatelja) -> list[Trag]:
    pr = _promjena_trenda(p, t)
    if pr is None:
        return []
    promjena, godina = pr
    naziv, rast, pad = FRAZE_TRENDA[p.kod]
    pp = p.jedinica == "%"
    pragovi = [(x, f"{x} procentnih poena") for x in PP_TRENDA] if pp else list(UDJELI_TRENDA)
    k_naziv, k_rast, k_pad = KRATKO_TREND[p.kod]
    rezerva = REZERVA_TRENDA_PP if pp else REZERVA_TRENDA_UDIO
    for prag, opis in pragovi:
        if abs(promjena) >= prag + rezerva:
            raste = promjena > 0

            def odgovara(d):
                x = _promjena_trenda(p, d)
                return x is not None and (x[0] > 0) == raste and abs(x[0]) >= prag
            pocetak = dict(p.serije[t])[GODINA_TRENDA]
            kraj = p.vrijednosti[t][1]
            promjena_tekst = (f"{formatiraj_broj(promjena)} procentnih poena" if pp
                              else f"{formatiraj_broj(promjena * 100)} %")
            return [Trag(
                kljuc=f"trend:{p.kod}:{'rast' if raste else 'pad'}:{prag:.3g}", vrsta=TREND, pokazatelj=p.kod,
                iz_panela=True, maska=c.maska(d for d in c.drzave if odgovara(d)),
                link={"rezim": "godisnje", "pokazatelj": p.kod, "kartica": "trend"},
                tekst=f"Na grafiku Trend u njenom panelu (pokazatelj „{p.kratko}\"): od {GODINA_TRENDA}. do "
                      f"posljednje godine {naziv} je {rast if raste else pad} za više od {opis}.",
                kratko=f"Trend: {k_naziv} {k_rast if raste else k_pad} > "
                       + (f"{prag} %" if pp else f"{prag * 100:.0f} %"),
                detalj=f"{p.kratko}: {formatiraj_broj(pocetak, p.jedinica)} ({GODINA_TRENDA}.) → "
                       f"{formatiraj_broj(kraj, p.jedinica)} ({godina}.), {promjena_tekst}.")]
    return []


def tragovi_godisnji(c: Cinjenice, t: str, reference: list[str]) -> list[Trag]:
    """Svi mogući godišnji tragovi za traženu državu t (svaki je tačan za t)."""
    tragovi = []
    for p in c.pokazatelji.values():
        tragovi.extend(_tragovi_pokazatelja(c, t, p, reference))

    # e) Put do 2030 (status na mapi)
    s = c.put.get(t)
    if s in NAZIVI_STATUSA_PUTA:
        v, g, cilj = c.put_detalj.get(t, (None, None, None))
        detalj = f"Udio OIE u bruto finalnoj potrošnji: {formatiraj_broj(v, '%')} ({g}.)" if v is not None else ""
        detalj += f", cilj za 2030: {formatiraj_broj(cilj, '%')}." if cilj is not None else "; nema cilj u okviru EU ili Energetske zajednice."
        tragovi.append(Trag(
            kljuc=f"put:{s}", vrsta=PUT, pokazatelj=PUT_DO_2030, maska=c.maska(d for d, x in c.put.items() if x == s),
            link={"rezim": "godisnje", "pokazatelj": PUT_DO_2030},
            tekst=f"Na mapi „Put do 2030\" ova država ima status: {NAZIVI_STATUSA_PUTA[s]}.", detalj=detalj,
            kratko=f"Put do 2030: {NAZIVI_STATUSA_PUTA[s]}"))

    # g) odnos prema EU (polje status; region i broj stanovnika se ne koriste)
    st = c.statusi.get(t)
    nije_clanica = c.maska(d for d, x in c.statusi.items() if x != "clanica_eu")
    if st == "clanica_eu":
        tragovi.append(Trag(kljuc="status:clanica", vrsta=STATUS, maska=c.maska(
            d for d, x in c.statusi.items() if x == "clanica_eu"), tekst="Članica je Evropske unije.",
            detalj="Članica EU.", link={"rezim": "godisnje"}, kratko="Članica EU"))
    elif st:
        tragovi.append(Trag(kljuc="status:nije_clanica", vrsta=STATUS, maska=nije_clanica,
                            tekst="Nije članica Evropske unije.", detalj="Nije članica EU.", link={"rezim": "godisnje"},
                            kratko="Nije članica EU"))
        if st in ("zapadni_balkan", "kandidat"):
            tragovi.append(Trag(
                kljuc="status:kandidat", vrsta=STATUS, link={"rezim": "godisnje"},
                maska=c.maska(d for d, x in c.statusi.items() if x in ("zapadni_balkan", "kandidat")),
                tekst="Nije članica EU, ali je kandidat ili potencijalni kandidat za članstvo.",
                detalj="Kandidat ili potencijalni kandidat za članstvo u EU.",
                kratko="Kandidat za članstvo u EU"))
        else:
            tragovi.append(Trag(
                kljuc="status:van_eu", vrsta=STATUS, link={"rezim": "godisnje"},
                maska=c.maska(d for d, x in c.statusi.items() if x == "van_eu"),
                tekst="Nije članica EU niti kandidat za članstvo.", detalj="Nije članica EU niti kandidat.",
                kratko="Nije u EU niti kandidat"))
    return tragovi


# ---------- Tragovi uživo ----------

def _prozor(s: StrujaDrzave) -> list[datetime]:
    """Posljednja 24 potpuna sata države, zaključno sa satom koji mapa „Sada" prikazuje."""
    od = s.posljednji - timedelta(hours=SATI_UZIVO - 1)
    return sorted(h for h in s.sati if od <= h <= s.posljednji)


def _bolje(a: float, b: float, mjera: str) -> bool:
    return a < b if mjera == "intenzitet" else a > b


def _vrijednost(sat: SatStruje, mjera: str) -> float:
    return sat.intenzitet if mjera == "intenzitet" else sat.udio_oie


def _mapa(s: StrujaDrzave, mjera: str) -> float:
    return s.mapa_intenzitet if mjera == "intenzitet" else s.mapa_oie


MJERE_UZIVO = {
    "intenzitet": dict(naziv="Intenzitet struje", jedinica="g CO₂/kWh", bolje="čistiju struju",
                       losije="prljaviju struju", najbolji="najčistijom strujom", najgori="najprljavijom strujom",
                       k_bolje="Čistija struja", k_losije="Prljavija struja", k_top="Uživo: među 10 najčistijih",
                       k_ref_bolje="Čistija", k_ref_losije="Prljavija",
                       k_dno="Uživo: među 10 najprljavijih"),
    "oie": dict(naziv="OIE u struji", jedinica="%", bolje="veći udio obnovljivih izvora u struji",
                losije="manji udio obnovljivih izvora u struji", najbolji="najvećim udjelom obnovljivih izvora u struji",
                najgori="najmanjim udjelom obnovljivih izvora u struji",
                k_bolje="Više OIE u struji", k_losije="Manje OIE u struji", k_top="Uživo: OIE među 10 najvećih",
                k_ref_bolje="Više OIE", k_ref_losije="Manje OIE",
                k_dno="Uživo: OIE među 10 najmanjih"),
}
UVOD_UZIVO = "Uživo: u svakom od posljednja 24 sata ova država je"


def detalj_poredjenja_24h(u: PodaciUzivo, t: str, ref: str, mjera: str, bolja: bool, naziv_ref: str) -> str:
    """Detalj traga „u svakom od posljednja 24 sata čistija/prljavija nego X" (prikaz na kraju igre, posle naziva
    tražene države): najgora vrijednost tražene države i najbolja države X u tih 24 h (za „bolja"), odnosno
    obrnuto, npr. „u posljednja 24 sata najviše 70 g CO₂/kWh, Njemačka najmanje 250 g CO₂/kWh".
    Ako se rasponi preklapaju (uslov važi sat po sat, ne ukupno), prikazuju se oba raspona."""
    s, r = u.drzave[t], u.drzave[ref]
    sati = [h for h in _prozor(s) if h in r.sati]
    moje = [_vrijednost(s.sati[h], mjera) for h in sati]
    njene = [_vrijednost(r.sati[h], mjera) for h in sati]
    j = MJERE_UZIVO[mjera]["jedinica"]
    if not sati:
        return f"{MJERE_UZIVO[mjera]['naziv']}: {formatiraj_broj(_mapa(s, mjera), j)}; {naziv_ref}: {formatiraj_broj(_mapa(r, mjera), j)}."
    # za intenzitet je manje bolje: tražena država „najviše" (najgore), X „najmanje" (najbolje); za OIE obrnuto
    manje_je_bolje = mjera == "intenzitet"
    moja_max = manje_je_bolje == bolja
    moja = max(moje) if moja_max else min(moje)
    njena = min(njene) if moja_max else max(njene)
    if _bolje(moja, njena, mjera) == bolja and moja != njena:
        rijec = ("najviše", "najmanje") if moja_max else ("najmanje", "najviše")
        return (f"u posljednja {SATI_UZIVO} sata {rijec[0]} {formatiraj_broj(moja, j)}, "
                f"{naziv_ref} {rijec[1]} {formatiraj_broj(njena, j)}.")
    def raspon(x):
        return f"od {formatiraj_broj(min(x))} do {formatiraj_broj(max(x), j)}"
    return f"u posljednja {SATI_UZIVO} sata {raspon(moje)}, {naziv_ref} {raspon(njene)} (poređeno sat po sat)."


def _uslovi_uzivo(u: PodaciUzivo, d: str, mjera: str, reference: list[str]) -> dict[str, bool]:
    """Koji uslovi uživo važe za državu d (svaki sat posljednja 24 sata + ono što mapa sada prikazuje)."""
    s = u.drzave.get(d)
    rezultat: dict[str, bool] = {}
    if s is None:
        return rezultat
    prozor = _prozor(s)
    if len(prozor) < NAJMANJE_SATI_UZIVO:
        return rezultat
    v = {h: _vrijednost(s.sati[h], mjera) for h in prozor}

    def rang_u_satu(h, najbolji: bool) -> int:
        ostali = [_vrijednost(o.sati[h], mjera) for k, o in u.drzave.items() if k != d and h in o.sati]
        return 1 + sum(1 for x in ostali if (_bolje(x, v[h], mjera) if najbolji else _bolje(v[h], x, mjera)))

    def rang_na_mapi(najbolji: bool) -> int:
        moja = _mapa(s, mjera)
        ostali = [_mapa(o, mjera) for k, o in u.drzave.items() if k != d]
        return 1 + sum(1 for x in ostali if (_bolje(x, moja, mjera) if najbolji else _bolje(moja, x, mjera)))

    for najbolji, kljuc in ((True, "top"), (False, "dno")):
        rezultat[kljuc] = (all(rang_u_satu(h, najbolji) <= NAJBOLJIH for h in prozor)
                           and rang_na_mapi(najbolji) <= NAJBOLJIH)

    vece = mjera == "oie"
    sati_eu = [h for h in prozor if h in u.eu_po_satu]
    if u.eu_mapa and len(sati_eu) >= NAJMANJE_SATI_UZIVO:
        indeks = 0 if mjera == "intenzitet" else 1
        ocjene = {_ocjena_mape(v[h], u.eu_po_satu[h][indeks], vece) for h in sati_eu}
        ocjene.add(_ocjena_mape(_mapa(s, mjera), u.eu_mapa[indeks], vece))
        for o in ("bolje", "losije"):
            rezultat[f"eu:{o}"] = ocjene == {o}

    for ref in reference:
        r = u.drzave.get(ref)
        if ref == d or r is None:
            continue
        zajednicki = [h for h in prozor if h in r.sati]
        if len(zajednicki) < NAJMANJE_SATI_UZIVO:
            continue
        bolja = all(_bolje(v[h], _vrijednost(r.sati[h], mjera), mjera) for h in zajednicki) \
            and _bolje(_mapa(s, mjera), _mapa(r, mjera), mjera)
        losija = all(_bolje(_vrijednost(r.sati[h], mjera), v[h], mjera) for h in zajednicki) \
            and _bolje(_mapa(r, mjera), _mapa(s, mjera), mjera)
        rezultat[f"ref:{ref}:bolje"] = bolja
        rezultat[f"ref:{ref}:losije"] = losija
    return rezultat


def _uslovi_izvora(u: PodaciUzivo, d: str) -> dict[str, bool]:
    """Uslovi iz proizvodnje po izvorima (panel „Sada") za državu d, za svaki sat posljednja 24 sata."""
    s = u.drzave.get(d)
    if s is None:
        return {}
    prozor = _prozor(s)
    if len(prozor) < NAJMANJE_SATI_UZIVO:
        return {}
    rezultat = {}
    vodeci = set()
    for h in prozor:
        udjeli = s.sati[h].udjeli
        if not udjeli:
            return {}
        najveci = max(udjeli.values())
        vodeci.add(tuple(sorted(g for g, x in udjeli.items() if x == najveci)))
    if len(vodeci) == 1 and len(next(iter(vodeci))) == 1:
        rezultat[f"najvise:{next(iter(vodeci))[0]}"] = True
    for g in GRUPE_IZVORA:
        najmanji = min(s.sati[h].udjeli.get(g, 0.0) for h in prozor)
        najveci = max(s.sati[h].udjeli.get(g, 0.0) for h in prozor)
        for kljuc_praga, prag, _ in PRAGOVI_IZVORA:
            rezultat[f"udio:{g}:{kljuc_praga}"] = najmanji > prag
        rezultat[f"bez:{g}"] = najveci == 0
        rezultat[f"najmanji:{g}"] = najmanji  # pomoćno (za izbor praga sa rezervom)
    return rezultat


def tragovi_uzivo(c: Cinjenice, t: str, reference: list[str]) -> tuple[list[Trag], list[Trag]]:
    """(tragovi sa mape „Sada", tragovi iz proizvodnje po izvorima). Prazno za države bez struje uživo
    ili kad uslov ne važi u svakom od posljednja 24 sata."""
    u = c.uzivo
    if u is None or t not in u.drzave:
        return [], []
    sa_mape, iz_izvora = [], []
    s = u.drzave[t]
    for mjera, m in MJERE_UZIVO.items():
        uslovi = {d: _uslovi_uzivo(u, d, mjera, reference) for d in u.drzave}
        moji = uslovi.get(t, {})
        vrijednost = f"{m['naziv']} (posljednji sat na mapi „Sada\"): {formatiraj_broj(_mapa(s, mjera), m['jedinica'])}"
        link = {"rezim": "sada", "pokazatelj": mjera}

        def maska(kljuc):
            return c.maska(d for d, x in uslovi.items() if x.get(kljuc))
        for kljuc, opis in (("top", m["najbolji"]), ("dno", m["najgori"])):
            if moji.get(kljuc):
                sa_mape.append(Trag(
                    kljuc=f"uzivo:{mjera}:{kljuc}", vrsta=UZIVO_MAPA, uzivo=True, pokazatelj=f"sada_{mjera}",
                    maska=maska(kljuc), link={**link, "tabela": True},
                    tekst=f"{UVOD_UZIVO} bila među {NAJBOLJIH} država sa {opis} (mapa „Sada\", {m['naziv']}).",
                    kratko=m[f"k_{kljuc}"],
                    detalj=f"{vrijednost}."))
        for o in ("bolje", "losije"):
            if moji.get(f"eu:{o}"):
                eu = u.eu_mapa[0 if mjera == "intenzitet" else 1]
                sa_mape.append(Trag(
                    kljuc=f"uzivo:{mjera}:eu:{o}", vrsta=UZIVO_MAPA, uzivo=True, pokazatelj=f"sada_{mjera}",
                    maska=maska(f"eu:{o}"), link={**link, "poredi": "EU"},
                    tekst=f"{UVOD_UZIVO} imala {m[o]} od prosjeka EU (mapa „Sada\", {m['naziv']}).",
                    kratko=f"{m[f'k_{o}']} nego EU",
                    detalj=f"{vrijednost}; prosjek EU {formatiraj_broj(eu, m['jedinica'])}."))
        for ref in reference:
            for o in ("bolje", "losije"):
                if moji.get(f"ref:{ref}:{o}"):
                    sa_mape.append(Trag(
                        kljuc=f"uzivo:{mjera}:ref:{ref}:{o}", vrsta=UZIVO_MAPA, uzivo=True, referenca=ref,
                        poznata=ref in POZNATE, pokazatelj=f"sada_{mjera}", maska=maska(f"ref:{ref}:{o}"),
                        link={**link, "drzava": ref, "poredi": ref},
                        tekst=f"{UVOD_UZIVO} imala {m[o]} nego {_naziv(c, ref)} (mapa „Sada\", {m['naziv']}).",
                        kratko=f"{m[f'k_ref_{o}']} nego {_kratak_naziv(c, ref)}",  # munja kaže da je uživo
                        detalj=detalj_poredjenja_24h(u, t, ref, mjera, o == "bolje", _naziv(c, ref))))

    # proizvodnja po izvorima (panel „Sada" kandidata)
    izvori = {d: _uslovi_izvora(u, d) for d in u.drzave}
    moji = izvori.get(t, {})
    uvod = "Uživo, u njenom panelu „Sada\" (proizvodnja po izvorima): u svakom od posljednja 24 sata"
    link = {"rezim": "sada"}

    def maska_izvora(kljuc):
        return c.maska(d for d, x in izvori.items() if x.get(kljuc) is True)
    for kljuc in [k for k, x in moji.items() if k.startswith("najvise:") and x is True]:
        g = kljuc.split(":")[1]
        iz_izvora.append(Trag(
            kljuc=f"izvori:{kljuc}", vrsta=UZIVO_IZVORI, uzivo=True, iz_panela=True, maska=maska_izvora(kljuc),
            link=link, tekst=f"{uvod} ova država je najviše struje dobijala iz {NAZIVI_GRUPA[g]}.",
            kratko=f"Najviše struje iz {KRATKO_GRUPA[g]}",
            detalj=f"Najveći izvor u svakom satu: {NAZIVI_GRUPA[g]}."))
    for g in GRUPE_IZVORA:
        najmanji = moji.get(f"najmanji:{g}")
        if najmanji is None:
            continue
        for kljuc_praga, prag, razlomak in PRAGOVI_IZVORA:  # samo najveći prag koji jasno važi
            if najmanji >= prag + REZERVA_PRAGA:
                kljuc = f"udio:{g}:{kljuc_praga}"
                iz_izvora.append(Trag(
                    kljuc=f"izvori:{kljuc}", vrsta=UZIVO_IZVORI, uzivo=True, iz_panela=True,
                    maska=maska_izvora(kljuc), link=link,
                    tekst=f"{uvod} iz {NAZIVI_GRUPA[g]} dolazilo je više od {razlomak} proizvedene struje "
                          f"(više od {prag:.0f} %).",
                    kratko=f"Iz {KRATKO_GRUPA[g]} > {KRATKO_PRAGA[kljuc_praga]} struje",
                    detalj=f"Najmanji udio {NAZIVI_GRUPA[g]} u posljednja 24 sata: {formatiraj_broj(najmanji, '%')}."))
                break
        if g in ("ugalj", "nuklearna") and moji.get(f"bez:{g}"):
            iz_izvora.append(Trag(
                kljuc=f"izvori:bez:{g}", vrsta=UZIVO_IZVORI, uzivo=True, iz_panela=True,
                maska=maska_izvora(f"bez:{g}"), link=link,
                tekst=f"{uvod} u proizvodnji struje nije bilo {NAZIVI_GRUPA[g]}.",
                kratko=f"Bez {KRATKO_GRUPA[g]} u struji",
                detalj=f"Bez {NAZIVI_GRUPA[g]} u posljednja 24 sata."))
    return sa_mape, iz_izvora


# ---------- Susjed i prvo slovo ----------

def trag_susjed(c: Cinjenice, t: str, maska_prije: int) -> Trag:
    """Uvijek 6. trag: susjed koji ostavlja najmanje kandidata (ili „nema kopnenu granicu")."""
    susjedi = sorted(c.susjedi.get(t, set()) & set(c.drzave))
    imena = ", ".join(_naziv(c, s) for s in sorted(susjedi, key=lambda s: _naziv(c, s)))
    if not susjedi:
        maska = c.maska(d for d in c.drzave if not c.susjedi.get(d))
        return Trag(kljuc="susjed:nema", vrsta=SUSJED, maska=maska, link={"rezim": "godisnje"},
                    tekst="Nema kopnenu granicu ni sa jednom državom sa mape.", kratko="Bez kopnene granice",
                    detalj="Nema kopnenih susjeda među državama sa mape.")
    najbolji = None
    for s in susjedi:
        maska = c.maska(d for d in c.drzave if s in c.susjedi.get(d, set()))
        broj = broj_jedinica(maska & maska_prije)
        if najbolji is None or broj < najbolji[0]:
            najbolji = (broj, s, maska)
    _, s, maska = najbolji
    return Trag(kljuc=f"susjed:{s}", vrsta=SUSJED, referenca=None, maska=maska, link={"rezim": "godisnje"},
                tekst=f"Graniči se sa {instrumental(s, _naziv(c, s))}.", detalj=f"Susjedi sa mape: {imena}.",
                kratko=f"Susjedna država: {_kratak_naziv(c, s)}")


def trag_slovo(c: Cinjenice, t: str) -> Trag:
    slovo = _naziv(c, t)[0].upper()
    return Trag(kljuc=f"slovo:{slovo}", vrsta=SLOVO, link={"rezim": "godisnje"},
                maska=c.maska(d for d in c.drzave if _naziv(c, d)[0].upper() == slovo),
                tekst=f"Naziv države počinje slovom „{slovo}\".", detalj=f"Naziv: {_naziv(c, t)}.",
                kratko=f"Naziv počinje slovom „{slovo}\"")


# ---------- Redosljed tragova ----------

def brojevi_kandidata(c: Cinjenice, tragovi: list[Trag], iskljuci: int = 0) -> list[int]:
    """Koliko država odgovara posle svakog traga (bez država iz `iskljuci`, npr. pogrešno pogađanih)."""
    maska = c.sve & ~iskljuci
    rezultat = []
    for tr in tragovi:
        maska &= tr.maska
        rezultat.append(broj_jedinica(maska))
    return rezultat


def _dozvoljen(niz: list[Trag], tr: Trag, n_prije: int, pozicija: int,
               po_pokazatelju: int = NAJVISE_PO_POKAZATELJU_IZUZETAK) -> bool:
    """Da li trag smije doći na `pozicija` (1–5) posle niza `niz`. `po_pokazatelju`: koliko puta smije isti
    godišnji pokazatelj (1 kad se plan sastavlja; 2 je granica izuzetka i provjera gotovog plana)."""
    if any(x.kljuc == tr.kljuc for x in niz):
        return False
    iste = sum(1 for x in niz if x.vrsta == tr.vrsta)
    if iste >= (1 if tr.vrsta in JEDNOM else NAJVISE_PO_VRSTI):
        return False
    if tr.pokazatelj and tr.vrsta not in (UZIVO_MAPA, UZIVO_IZVORI):
        if any(x.vrsta == tr.vrsta and x.pokazatelj == tr.pokazatelj for x in niz):
            return False
        if sum(1 for x in niz if x.pokazatelj == tr.pokazatelj) >= po_pokazatelju:
            return False
    if tr.vrsta == STATUS and pozicija < NAJRANIJE_STATUS:
        return False
    if tr.referenca and any(x.referenca == tr.referenca for x in niz):
        return False
    if tr.iz_panela and n_prije > PRAG_PANELA:
        return False
    if tr.sirina_ranga == 10 and pozicija > 3:
        return False
    if tr.sirina_ranga == 5 and pozicija < 3:
        return False
    return True


def _dobar_broj(pozicija: int, n: int, n_prije: int) -> bool:
    """Čvrsta pravila za broj kandidata posle traga na `pozicija` (1–5)."""
    if n >= n_prije and n_prije > 1:
        return False  # svaki trag mora suziti izbor (dok ne ostane jedna država)
    if pozicija == 1 and n < NAJMANJE_POSLE_PRVOG:
        return False
    if pozicija <= 3 and n < NAJMANJE_POSLE_TRECEG:
        return False
    return True


def cijena_plana(brojevi: list[int]) -> float:
    """Koliko tok brojeva kandidata odstupa od poželjnog (manje = bolje)."""
    cijena = sum(abs(math.log(n) - math.log(cilj)) for n, cilj in zip(brojevi, CILJ_BROJA))
    return cijena + (2.0 if len(brojevi) > 3 and brojevi[3] > POSLE_CETVRTOG else 0.0)


def ispravan_plan(c: Cinjenice, t: str, plan: list[Trag]) -> bool:
    """Sva pravila za gotov plan od 6 tragova (koristi se i u testovima)."""
    if len(plan) != BROJ_TRAGOVA or plan[-1].vrsta != SUSJED:
        return False
    bit = c.bit(t)
    if any(not tr.maska & bit for tr in plan):
        return False
    n_prije = len(c.drzave)
    maska = c.sve
    for i, tr in enumerate(plan[:-1]):
        if not _dozvoljen(plan[:i], tr, n_prije, i + 1):
            return False
        maska &= tr.maska
        n = broj_jedinica(maska)
        if not _dobar_broj(i + 1, n, n_prije):
            return False
        n_prije = n
    return maska & plan[-1].maska == bit


@dataclass
class _Stanje:
    niz: list[Trag]
    maska: int
    cijena: float


def _kazna(tr: Trag, pozicija: int, niz: list[Trag]) -> float:
    k = 0.0
    if tr.vrsta == SLOVO:
        k += 3 + (5 - pozicija)  # prvo slovo samo u nuždi, i što kasnije
    if tr.referenca and not tr.poznata:
        k += 0.3
    if any(x.vrsta == tr.vrsta for x in niz):
        k += 0.4  # raznovrsnost
    return k


def _zavrsi(c: Cinjenice, t: str, prvih5: list[Trag]) -> list[Trag]:
    maska = c.sve
    for tr in prvih5:
        maska &= tr.maska
    return list(prvih5) + [trag_susjed(c, t, maska)]


def sastavi_plan(c: Cinjenice, t: str, pool: list[Trag], seme: str, prefiks: list[Trag] | None = None,
                 sirina: int = 60, po_pokazatelju: int = NAJVISE_PO_POKAZATELJU,
                 prvi: frozenset[str] | None = None) -> list[Trag] | None:
    """Pretraga snopa (beam search): gradi niz tragova 1–5 tako da broj kandidata prati CILJ_BROJA, pa
    dodaje susjeda. Vraća najbolji plan u kojem posle 6 tragova odgovara samo t, ili None."""
    rng = random.Random(seme)
    prefiks = list(prefiks or [])
    maska = c.sve
    for tr in prefiks:
        maska &= tr.maska
    snop = [_Stanje(prefiks, maska, 0.0)]
    for pozicija in range(len(prefiks) + 1, BROJ_TRAGOVA):
        novi = []
        for st in snop:
            n_prije = broj_jedinica(st.maska)
            for tr in pool:
                if not _dozvoljen(st.niz, tr, n_prije, pozicija, po_pokazatelju):
                    continue
                if pozicija == 1 and prvi is not None and tr.pokazatelj not in prvi:
                    continue
                m = st.maska & tr.maska
                n = broj_jedinica(m)
                if not _dobar_broj(pozicija, n, n_prije):
                    continue
                cijena = (st.cijena + abs(math.log(n) - math.log(CILJ_BROJA[pozicija - 1]))
                          + _kazna(tr, pozicija, st.niz) + rng.random() * 0.25)
                novi.append(_Stanje(st.niz + [tr], m, cijena))
        if not novi:
            return None
        novi.sort(key=lambda s: s.cijena)
        snop = novi[:sirina]

    bit = c.bit(t)
    najbolji = None
    for st in snop:
        plan = _zavrsi(c, t, st.niz)
        if st.maska & plan[-1].maska != bit:
            continue
        brojevi = brojevi_kandidata(c, plan)
        cijena = st.cijena + (2.0 if brojevi[3] > POSLE_CETVRTOG else 0.0)
        if najbolji is None or cijena < najbolji[0]:
            najbolji = (cijena, plan)
    return najbolji[1] if najbolji else None


def sastavi_sigurno(c: Cinjenice, t: str, pool: list[Trag], seme: str,
                    prefiks: list[Trag] | None = None, prvi: frozenset[str] | None = None) -> list[Trag]:
    """Plan po svim pravilima ako ikako može (širi snop); zatim izuzetak (isti godišnji pokazatelj dvaput);
    tek onda prvo slovo kao rezerva."""
    # Izuzetak je potreban samo državama sa malo različitih godišnjih tragova: Ukrajina (2 pokazatelja + odnos
    # prema EU), Gruzija (3 + odnos prema EU) i UK (2 + „Put do 2030" + odnos prema EU) imaju manje od 5
    # pokazatelja za 5 mjesta; kod Gruzije i UK izuzetak nestaje kad trag uživo zauzme to mjesto.
    # Pravilo prvog traga (grupa pokazatelja za taj dan) se popušta tek kad ništa drugo ne ide
    for grupa in ([prvi, None] if prvi is not None and not prefiks else [None]):
        for sa_slovom, po_pokazatelju, sirina in (
                (False, NAJVISE_PO_POKAZATELJU, 60), (False, NAJVISE_PO_POKAZATELJU, 250),
                (False, NAJVISE_PO_POKAZATELJU_IZUZETAK, 60), (False, NAJVISE_PO_POKAZATELJU_IZUZETAK, 250),
                (True, NAJVISE_PO_POKAZATELJU, 250), (True, NAJVISE_PO_POKAZATELJU_IZUZETAK, 250)):
            p = pool + ([trag_slovo(c, t)] if sa_slovom else [])
            plan = sastavi_plan(c, t, p, seme, prefiks, sirina, po_pokazatelju, grupa)
            if plan:
                if po_pokazatelju > NAJVISE_PO_POKAZATELJU:
                    log.info("Zagonetka %s: isti godišnji pokazatelj dvaput (izuzetak, inače nema jedne države)", t)
                if prvi is not None and grupa is None and not prefiks:
                    log.warning("Zagonetka %s: prvi trag nije iz grupe pokazatelja za taj dan (nije moguće)", t)
                return plan
    raise ValueError(f"Nije moguće sastaviti tragove za {t}")


def ponovljeni_pokazatelji(plan: list[Trag]) -> int:
    """Koliko puta se godišnji pokazatelj ponavlja u planu (0 po pravilu; više samo kao izuzetak)."""
    pokazatelji = [tr.pokazatelj for tr in plan if tr.pokazatelj and tr.vrsta not in (UZIVO_MAPA, UZIVO_IZVORI)]
    return len(pokazatelji) - len(set(pokazatelji))


def _najbolja_zamjena(c: Cinjenice, t: str, plan: list[Trag], tragovi: list[Trag], pozicije: tuple[int, ...],
                     otkriveno: int) -> list[Trag] | None:
    """Najbolja zamjena jednog godišnjeg traga tragom uživo: plan mora ostati ispravan, a tok sužavanja
    skoro jednako postepen (TOLERANCIJA_UZIVO). Ranije pozicije iz `pozicije` imaju malu prednost."""
    granica = cijena_plana(brojevi_kandidata(c, plan)[:BROJ_TRAGOVA - 1]) + TOLERANCIJA_UZIVO
    najbolji = None
    for tr in tragovi:
        for redni, poz in enumerate(pozicije):
            if poz <= otkriveno:
                continue
            kandidat = _zavrsi(c, t, plan[:poz - 1] + [tr] + plan[poz:BROJ_TRAGOVA - 1])
            if not ispravan_plan(c, t, kandidat):
                continue
            cijena = cijena_plana(brojevi_kandidata(c, kandidat)[:BROJ_TRAGOVA - 1])
            if cijena > granica:
                continue
            cijena += 0.15 * redni + 1.0 * ponovljeni_pokazatelji(kandidat)  # prednost: ukloni izuzetak
            if najbolji is None or cijena < najbolji[0]:
                najbolji = (cijena, kandidat)
    return najbolji[1] if najbolji else None


def umetni_uzivo(c: Cinjenice, t: str, plan: list[Trag], sa_mape: list[Trag], iz_izvora: list[Trag],
                 otkriveno: int = 0) -> list[Trag]:
    """Trag uživo zamjenjuje jedan godišnji trag (sa mape „Sada": najčešće 2. ili 3.; iz proizvodnje po
    izvorima: što kasnije, jer je dozvoljen tek kad odgovara ≤ 7), ako plan i dalje poštuje sva pravila
    i sužava postepeno. Već otkriveni tragovi (prvih `otkriveno`) se ne mijenjaju."""
    if not any(tr.vrsta == UZIVO_MAPA for tr in plan):
        plan = _najbolja_zamjena(c, t, plan, sa_mape, (2, 3, 4, 5), otkriveno) or plan
    if not any(tr.vrsta == UZIVO_IZVORI for tr in plan):
        # Prednost imaju tragovi o onome što država ima (najveći izvor, udio izvora); o odsustvu („bez uglja")
        # samo ako nijedan takav ne može ući u plan (ne sužava izbor kako treba)
        ima = [tr for tr in iz_izvora if not tr.kljuc.startswith("izvori:bez:")]
        nema = [tr for tr in iz_izvora if tr.kljuc.startswith("izvori:bez:")]
        plan = (_najbolja_zamjena(c, t, plan, ima, (5, 4, 3, 2), otkriveno)
                or _najbolja_zamjena(c, t, plan, nema, (5, 4, 3, 2), otkriveno) or plan)
    return plan


def sa_referencom(c: Cinjenice, t: str, plan: list[Trag], ref: str | None, pool: list[Trag],
                  otkriveno: int = 0) -> list[Trag]:
    """Poređenje sa korisnikovom izabranom državom umjesto podrazumijevane reference (ako plan ostaje ispravan)."""
    if not ref or ref == t:
        return plan
    if any(tr.referenca == ref for tr in plan):
        return plan
    for i, tr in enumerate(plan[:BROJ_TRAGOVA - 1]):
        if tr.vrsta != POREDI or i < otkriveno:
            continue
        zamjena = next((x for x in pool if x.vrsta == POREDI and x.pokazatelj == tr.pokazatelj
                        and x.referenca == ref), None)
        if zamjena:
            kandidat = _zavrsi(c, t, plan[:i] + [zamjena] + plan[i + 1:BROJ_TRAGOVA - 1])
            if ispravan_plan(c, t, kandidat):
                return kandidat
    return plan


def reference_za(ref: str | None) -> list[str]:
    reference = list(POZNATE + OSTALE_REFERENCE)
    if ref and ref not in reference:
        reference.append(ref)
    return reference


def plan_igre(c: Cinjenice, t: str, seme: str, ref: str | None = None, otkriveni: list[str] | None = None,
              osnovni: list[Trag] | None = None, prvi: frozenset[str] | None = None) -> tuple[list[Trag], dict[int, str]]:
    """Konačnih 6 tragova za igru i zamijenjeni tragovi {pozicija (0–5): ključ starog traga}.

    1. Osnovni plan: samo godišnji tragovi i podrazumijevane reference, isti za sve korisnike tog dana.
    2. Ako korisnik ima izabranu državu, ona može postati referenca u poređenju.
    3. Tragovi uživo zamjenjuju po jedan godišnji (ako važe u svakom od posljednja 24 sata).
    4. Već otkriveni tragovi (ključevi iz pregledača) ostaju isti; trag uživo koji u međuvremenu više ne
       važi zamjenjuje se godišnjim tragom sa iste pozicije osnovnog plana (vidi `zamijenjeni`).
    """
    otkriveni = list(otkriveni or [])[:BROJ_TRAGOVA]
    pool_osnovni = tragovi_godisnji(c, t, list(POZNATE + OSTALE_REFERENCE))
    if osnovni is None:
        osnovni = sastavi_sigurno(c, t, pool_osnovni, seme, prvi=prvi)
    pool = tragovi_godisnji(c, t, reference_za(ref)) if ref else pool_osnovni
    sa_mape, iz_izvora = tragovi_uzivo(c, t, reference_za(ref))
    po_kljucu = {tr.kljuc: tr for tr in pool + sa_mape + iz_izvora}

    zamijenjeni: dict[int, str] = {}
    zamrznuti: list[Trag] = []
    for i, k in enumerate(otkriveni):
        if i == BROJ_TRAGOVA - 1:
            zamrznuti.append(_zavrsi(c, t, zamrznuti)[-1])  # susjed se uvijek računa iznova
            continue
        tr = po_kljucu.get(k)
        if tr is None or any(x.kljuc == k for x in zamrznuti):
            tr = osnovni[i]
            zamijenjeni[i] = k
        zamrznuti.append(tr)
    m = len(zamrznuti)

    plan = sa_referencom(c, t, osnovni, ref, pool, m)
    if m:
        kandidat = _zavrsi(c, t, zamrznuti[:BROJ_TRAGOVA - 1] + plan[m:BROJ_TRAGOVA - 1])
        if not ispravan_plan(c, t, kandidat) and m < BROJ_TRAGOVA - 1:
            # otkriveni tragovi se ne slažu sa ostatkom plana (npr. promijenio se trag uživo): dopuna od njih;
            # ako ni to ne ide, ostaje plan kakav jeste (otkriveni tragovi su i dalje tačni)
            try:
                kandidat = sastavi_sigurno(c, t, pool, seme, zamrznuti)
            except ValueError:
                pass
        plan = kandidat
    plan = umetni_uzivo(c, t, plan, sa_mape, iz_izvora, m)
    return plan, zamijenjeni
