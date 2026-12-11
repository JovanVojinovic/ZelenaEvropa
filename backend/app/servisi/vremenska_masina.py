"""„Vremenska mašina": koja je država već bila na današnjem nivou izabrane države i šta je postigla posle.

Primjer: „Crna Gora danas ima udio OIE kakav je Portugal imao 2012. Deset godina kasnije Portugal je bio na …"

Postupak za državu A, pokazatelj P (smjer iz vece_je_bolje):
1. V = posljednja vrijednost države A (godina Ga).
2. Za svaku drugu državu B: prva godina T (od OD_GODINE) kad je B dostigla V idući u boljem smjeru,
   tj. B je u T bila na V ili bolje, a u nekoj ranijoj godini lošije od V (prelazak nivoa, ne samo
   „uvijek bolja"). T mora biti prije Ga.
3. Od B se traži bar NAJMANJE_GODINA_POSLE godina podataka posle T, da se vidi šta je postigla.
4. Bira se država koja je u narednih do NAJVISE_GODINA_POSLE godina najviše napredovala; kod jednakih,
   ona koja je nivo dostigla skorije.
"""
from dataclasses import dataclass

OD_GODINE = 2000
NAJMANJE_GODINA_POSLE = 5
NAJVISE_GODINA_POSLE = 10
# Ako se vrijednost uzora u godini prelaska razlikuje od današnjeg nivoa više od 3 %, ne piše se „na tom nivou je
# bila", nego „taj nivo je prešla" uz vrijednosti prije i posle prelaska (npr. Malta 2015: 3,82 t, a nivo 4,11 t)
PRAG_ISTOG_NIVOA = 0.03

NADJENA = "nadjena"
NAJBOLJA = "najbolja"      # država je bolja od svih ostalih (niko nije bio ispred nje)
NEMA_UZORA = "nema_uzora"  # niko nije prešao taj nivo od 2000. uz dovoljno kasnijih podataka
NEMA_PODATKA = "nema_podatka"


@dataclass
class Uzor:
    iso3: str
    godina_nivoa: int            # T: kad je uzor bio na današnjem nivou države A
    vrijednost_nivoa: float      # vrijednost uzora u godini T
    godina_kasnije: int          # T + k (k između 5 i 10)
    vrijednost_kasnije: float
    napredak: float              # promjena u boljem smjeru (pozitivno = bolje), u jedinici pokazatelja
    godina_prije: int | None = None        # posljednja godina prije T kad je uzor bio lošiji od nivoa
    vrijednost_prije: float | None = None
    na_nivou: bool = True                  # vrijednost u T je najviše 3 % od nivoa


def isti_nivo(vrijednost: float, nivo: float) -> bool:
    """Da li je vrijednost dovoljno blizu nivoa (najviše 3 % razlike) da se kaže „na tom nivou"."""
    if nivo == 0:
        return vrijednost == 0
    return abs(vrijednost - nivo) / abs(nivo) <= PRAG_ISTOG_NIVOA


@dataclass
class VremenskaMasina:
    status: str
    godina: int | None = None
    vrijednost: float | None = None
    uzor: Uzor | None = None
    ostali: list[Uzor] | None = None  # sljedeći kandidati (do 3), radi poređenja


def _bolje_ili_jednako(a: float, b: float, vece_je_bolje: bool) -> bool:
    return a >= b if vece_je_bolje else a <= b


def nadji_uzor_za_drzavu(serija: list[tuple[int, float]], nivo: float, do_godine: int,
                         vece_je_bolje: bool) -> Uzor | None:
    """Za jednu državu B: kad je prvi put prešla nivo i koliko je napredovala posle toga."""
    serija = sorted((g, v) for g, v in serija if g >= OD_GODINE)
    bila_losija = False
    prije = None  # posljednja lošija tačka prije prelaska
    for i, (g, v) in enumerate(serija):
        if g >= do_godine:
            return None
        if not _bolje_ili_jednako(v, nivo, vece_je_bolje):
            bila_losija = True
            prije = (g, v)
            continue
        if not bila_losija:
            return None  # od početka podataka već bolja: ne znamo kad je dostigla nivo
        posle = [(g2, v2) for g2, v2 in serija[i + 1:] if g2 - g <= NAJVISE_GODINA_POSLE]
        if not posle or posle[-1][0] - g < NAJMANJE_GODINA_POSLE:
            return None
        g_k, v_k = posle[-1]
        napredak = (v_k - v) if vece_je_bolje else (v - v_k)
        return Uzor(iso3="", godina_nivoa=g, vrijednost_nivoa=v, godina_kasnije=g_k,
                    vrijednost_kasnije=v_k, napredak=napredak, godina_prije=prije[0], vrijednost_prije=prije[1],
                    na_nivou=isti_nivo(v, nivo))
    return None


def vremenska_masina(serije: dict[str, list[tuple[int, float]]], iso3: str,
                     vece_je_bolje: bool) -> VremenskaMasina:
    """serije: iso3 → [(godina, vrijednost)] za jedan pokazatelj, samo države (bez agregata EU)."""
    vlastita = sorted(serije.get(iso3, []))
    if not vlastita:
        return VremenskaMasina(status=NEMA_PODATKA)
    godina, nivo = vlastita[-1]

    kandidati = []
    for druga, serija in serije.items():
        if druga == iso3 or not serija:
            continue
        uzor = nadji_uzor_za_drzavu(serija, nivo, godina, vece_je_bolje)
        if uzor:
            uzor.iso3 = druga
            kandidati.append(uzor)

    if not kandidati:
        # Da li je država bolja od posljednje vrijednosti svih ostalih?
        ostale = [sorted(s)[-1][1] for d, s in serije.items() if d != iso3 and s]
        najbolja = bool(ostale) and all(not _bolje_ili_jednako(v, nivo, vece_je_bolje) for v in ostale)
        return VremenskaMasina(status=NAJBOLJA if najbolja else NEMA_UZORA, godina=godina, vrijednost=nivo)

    kandidati.sort(key=lambda u: (-u.napredak, -u.godina_nivoa))
    return VremenskaMasina(status=NADJENA, godina=godina, vrijednost=nivo, uzor=kandidati[0],
                           ostali=kandidati[1:4])
