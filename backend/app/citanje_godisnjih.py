"""Čitanje godišnjih podataka iz baze, zajedničko za mapu, „Put do 2030", Vremeplov i zagonetku.

Zagonetka namjerno koristi iste funkcije kao mapa i tabela, da se brojke, rangovi i prosjek EU u
tragovima uvijek poklapaju sa onim što korisnik vidi na sajtu.

Sve godišnje vrijednosti (~15.000 redova) drže se u memoriji procesa i ponovo se čitaju iz baze samo kad se
tabela promijeni (provjera: broj redova i najveći id, jedan red po zahtjevu). Uvoz briše i ponovo upisuje
redove, pa se najveći id tada uvijek promijeni.
"""
import threading
from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeli import Cilj, Drzava, GodisnjaVrijednost, Pokazatelj
from app.pokazatelji import EU_KOD
from app.servisi.poredjenje import Tacka, posljednje_vrijednosti, rangiraj
from app.servisi.put_do_2030 import PutDo2030, izracunaj_put

POKAZATELJ_CILJA = "udio_oie_u_bruto_potrosnji"
CILJNA_GODINA = 2030
NEMA_CILJA = "nema_cilja"
NEMA_PODATKA = "nema_podatka"


@dataclass
class PodaciMape:
    """Ono što mapa i tabela prikazuju za jedan pokazatelj."""
    posljednje: dict[str, Tacka]   # iso3 -> posljednja godina i vrijednost (samo naše države)
    rangovi: dict[str, int]        # 1 = najbolja; jednake vrijednosti dijele rang
    eu: Tacka | None               # posljednja vrijednost agregata EU27 (prosjek EU na mapi)


_brava = threading.Lock()
_kes: tuple[int, tuple, dict[str, list[tuple[str, int, float]]]] | None = None  # (baza, verzija, podaci)


def obrisi_kes() -> None:
    global _kes
    with _brava:
        _kes = None


def sve_godisnje(sesija: Session) -> dict[str, list[tuple[str, int, float]]]:
    """pokazatelj -> [(iso3, godina, vrijednost)] po godinama, iz memorije; iz baze samo kad se tabela promijeni."""
    global _kes
    baza = id(sesija.get_bind())
    verzija = tuple(sesija.execute(select(func.count(), func.max(GodisnjaVrijednost.id))).one())
    with _brava:
        if _kes and _kes[0] == baza and _kes[1] == verzija:
            return _kes[2]
    podaci: dict[str, list[tuple[str, int, float]]] = defaultdict(list)
    for pokazatelj, iso3, godina, vrijednost in sesija.execute(
        select(GodisnjaVrijednost.pokazatelj, GodisnjaVrijednost.iso3, GodisnjaVrijednost.godina,
               GodisnjaVrijednost.vrijednost).order_by(GodisnjaVrijednost.godina)
    ):
        podaci[pokazatelj].append((iso3, godina, vrijednost))
    podaci = dict(podaci)
    with _brava:
        _kes = (baza, verzija, podaci)
    return podaci


def podaci_mape(sesija: Session, p: Pokazatelj, nase_drzave: set[str]) -> PodaciMape:
    posljednje = posljednje_vrijednosti(sve_godisnje(sesija).get(p.kod, []))
    eu = posljednje.pop(EU_KOD, None)
    posljednje = {iso3: t for iso3, t in posljednje.items() if iso3 in nase_drzave}
    rangovi = rangiraj({iso3: t.vrijednost for iso3, t in posljednje.items()}, p.vece_je_bolje)
    return PodaciMape(posljednje=posljednje, rangovi=rangovi, eu=eu)


def serije_pokazatelja(sesija: Session, pokazatelj: str) -> dict[str, list[tuple[int, float]]]:
    """iso3 → [(godina, vrijednost)] za jedan pokazatelj (uključujući EU27), po godinama."""
    serije: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for iso3, godina, vrijednost in sve_godisnje(sesija).get(pokazatelj, []):
        serije[iso3].append((godina, vrijednost))
    return serije


def ciljevi_za_2030(sesija: Session) -> dict[str, Cilj]:
    return {c.iso3: c for c in sesija.scalars(
        select(Cilj).where(Cilj.pokazatelj == POKAZATELJ_CILJA, Cilj.ciljna_godina == CILJNA_GODINA))}


def cilj_za_drzavu(ciljevi: dict[str, Cilj], iso3: str) -> Cilj | None:
    """Cilj same države: obavezujući cilj (Energetska zajednica) ili nacionalni doprinos iz NECP-a (članice EU).

    Zajednički cilj EU (42,5 %) se NE dodjeljuje pojedinačnim državama, jer važi za EU kao cjelinu;
    koristi se samo za poređenje prosjeka EU27.
    """
    if iso3 == EU_KOD:
        return None
    return ciljevi.get(iso3)


@dataclass
class StatusPuta:
    drzava: Drzava
    status: str                      # ispunila / na_putu / blizu_cilja / kasni / nazaduje / … / nema_cilja / nema_podatka
    tacke: list[tuple[int, float]]
    cilj: Cilj | None
    put: PutDo2030 | None


def statusi_puta(sesija: Session) -> list[StatusPuta]:
    """Status svake države prema cilju za 2030 (isto što boji mapu „Put do 2030"), po nazivu države."""
    serije = serije_pokazatelja(sesija, POKAZATELJ_CILJA)
    ciljevi = ciljevi_za_2030(sesija)
    rezultat = []
    for d in sesija.scalars(select(Drzava).order_by(Drzava.naziv)):
        tacke = serije.get(d.iso3, [])
        cilj = cilj_za_drzavu(ciljevi, d.iso3)
        put = izracunaj_put(tacke, cilj.ciljna_vrijednost, cilj.ciljna_godina) if cilj else None
        status = NEMA_CILJA if cilj is None else (put.status if put else NEMA_PODATKA)
        rezultat.append(StatusPuta(drzava=d, status=status, tacke=tacke, cilj=cilj, put=put))
    return rezultat
