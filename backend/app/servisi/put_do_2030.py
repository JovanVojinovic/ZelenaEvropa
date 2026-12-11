"""„Put do 2030": koliko je država daleko od svog cilja i da li će ga stići dosadašnjim tempom.

Pretpostavka (prikazuje se uz rezultat): tempo ostaje kao u posljednjih do 10 godina.
Stvarni tempo = nagib prave (linearna regresija, metod najmanjih kvadrata) kroz te godine.
"""
import math
from dataclasses import dataclass, field

import numpy as np

PROZOR_GODINA = 10       # koliko posljednjih godina ulazi u tempo
NAJMANJE_TACAKA = 5      # manje od ovoga: tempo se ne računa (premalo podataka)
NAJKASNIJA_PROCJENA = 2100  # godina dostizanja dalje od ovoga se ne prikazuje (nema smisla)
# „Blizu cilja": procjena za ciljnu godinu je ispod cilja najviše ovoliko procentnih poena
GRANICA_BLIZU_PP = 3.0
# Rečenica o osnovi statusa pominje kad posljednja vrijednost odstupa od prave trenda bar ovoliko
ODSTUPANJE_OD_PRAVE = 1.0

ISPUNILA = "ispunila"
NA_PUTU = "na_putu"
BLIZU_CILJA = "blizu_cilja"
KASNI = "kasni"
NAZADUJE = "nazaduje"
PREMALO_PODATAKA = "premalo_podataka"


@dataclass
class PutDo2030:
    status: str
    posljednja_godina: int
    posljednja_vrijednost: float
    cilj: float
    ciljna_godina: int
    razlika_pp: float                     # cilj − posljednja vrijednost (≤ 0 kad je cilj ispunjen)
    potreban_tempo: float | None          # p.p. godišnje do ciljne godine
    stvarni_tempo: float | None           # p.p. godišnje (nagib prave)
    procjena_cilj_godina: float | None    # vrijednost prave u ciljnoj godini
    godina_dostizanja: int | None         # prva godina kad prava pređe cilj
    godine_tempa: tuple[int, int] | None  # od-do godine iz kojih je računat tempo
    trend: list[tuple[int, float]] = field(default_factory=list)  # prava od početka prozora do ciljne godine


def linearni_trend(tacke: list[tuple[int, float]]) -> tuple[float, float]:
    """Nagib i odsječak prave y = nagib·godina + odsjecak (najmanji kvadrati)."""
    x = np.array([g for g, _ in tacke], dtype=float)
    y = np.array([v for _, v in tacke], dtype=float)
    nagib, odsjecak = np.polyfit(x, y, 1)
    return float(nagib), float(odsjecak)


def izracunaj_put(tacke: list[tuple[int, float]], cilj: float, ciljna_godina: int = 2030) -> PutDo2030 | None:
    """tacke: (godina, vrijednost) za državu. Vraća None ako nema nijedne vrijednosti."""
    if not tacke:
        return None
    tacke = sorted(tacke)
    posljednja_godina, posljednja = tacke[-1]
    razlika = cilj - posljednja
    preostalo_godina = ciljna_godina - posljednja_godina
    potreban = razlika / preostalo_godina if preostalo_godina > 0 and razlika > 0 else None

    prozor = [t for t in tacke if t[0] > posljednja_godina - PROZOR_GODINA]
    rezultat = PutDo2030(
        status=PREMALO_PODATAKA, posljednja_godina=posljednja_godina, posljednja_vrijednost=posljednja,
        cilj=cilj, ciljna_godina=ciljna_godina, razlika_pp=round(razlika, 2), potreban_tempo=None,
        stvarni_tempo=None, procjena_cilj_godina=None, godina_dostizanja=None, godine_tempa=None,
    )
    if potreban is not None:
        rezultat.potreban_tempo = round(potreban, 2)

    if len(prozor) >= NAJMANJE_TACAKA:
        nagib, odsjecak = linearni_trend(prozor)
        procjena = nagib * ciljna_godina + odsjecak
        rezultat.stvarni_tempo = round(nagib, 2)
        rezultat.procjena_cilj_godina = round(procjena, 1)
        rezultat.godine_tempa = (prozor[0][0], posljednja_godina)
        rezultat.trend = [(g, round(nagib * g + odsjecak, 2)) for g in range(prozor[0][0], ciljna_godina + 1)]
        if razlika > 0 and nagib > 0:
            # zaokruživanje prije ceil: 2030,0000000001 (greška decimalnog računa) treba da bude 2030
            godina = math.ceil(round((cilj - odsjecak) / nagib, 6))
            # prava može preći cilj i prije posljednje godine (ako je posljednja vrijednost ispod prave)
            godina = max(godina, posljednja_godina + 1)
            rezultat.godina_dostizanja = godina if godina <= NAJKASNIJA_PROCJENA else None

    rezultat.status = odredi_status(posljednja, cilj, rezultat.stvarni_tempo, rezultat.procjena_cilj_godina)
    return rezultat


def _broj(x: float) -> str:
    """Jedna decimala sa zarezom (kao na frontendu), npr. 0,9."""
    return f"{x:.1f}".replace(".", ",").replace("-", "−")


def osnova_statusa(put: PutDo2030) -> str:
    """Jedna rečenica sa osnovom statusa, za panel: tempo, potreban tempo i procjena za ciljnu godinu.
    Promjena udjela se piše kao „% godišnje" (koliko se sam udio mijenja, npr. sa 20 % na 21 %), bez „p.p."."""
    c, g = _broj(put.cilj), put.ciljna_godina
    if put.status == ISPUNILA:
        return f"Udio ({_broj(put.posljednja_vrijednost)} %, {put.posljednja_godina}.) je već na cilju ({c} %) ili iznad."
    if put.status == PREMALO_PODATAKA or put.stvarni_tempo is None:
        return (f"U posljednjih {PROZOR_GODINA} godina ima manje od {NAJMANJE_TACAKA} godina podataka, pa se tempo "
                f"ne računa i status se ne može odrediti.")
    od, do = put.godine_tempa
    potreban = f"a do cilja treba rasti oko {_broj(put.potreban_tempo)} % godišnje" if put.potreban_tempo else ""
    if put.status == NAZADUJE:
        return f"Od {od}. do {do}. udio opada oko {_broj(-put.stvarni_tempo)} % godišnje, {potreban}."
    procjena = _broj(put.procjena_cilj_godina)
    zakljucak = {
        NA_PUTU: "na cilju ili iznad, pa je „na putu\"",
        BLIZU_CILJA: f"najviše {_broj(GRANICA_BLIZU_PP)} % ispod cilja ({c} %), pa je „blizu cilja\"",
        KASNI: f"više od {_broj(GRANICA_BLIZU_PP)} % ispod cilja ({c} %), pa „kasni\"",
    }[put.status]
    # Procjena je vrijednost prave trenda (ne posljednja vrijednost + tempo): kad posljednja vrijednost odstupa od
    # prave za bar 1 (npr. Slovačka 2025: 16,3 %, prava 18,5 %), to se kaže, da brojevi ne izgledaju nelogično
    linija = dict(put.trend).get(put.posljednja_godina)
    odstupanje = ""
    if linija is not None and abs(put.posljednja_vrijednost - linija) >= ODSTUPANJE_OD_PRAVE:
        strana = "ispod" if put.posljednja_vrijednost < linija else "iznad"
        odstupanje = (f" Posljednja vrijednost ({_broj(put.posljednja_vrijednost)} %, {put.posljednja_godina}.) je "
                      f"{strana} linije trenda (oko {_broj(linija)} %), a procjena se računa sa linije.")
    return (f"Od {od}. do {do}. udio raste oko {_broj(put.stvarni_tempo)} % godišnje, {potreban}. "
            f"Ako se taj trend nastavi, {g}. bi bio oko {procjena} %: {zakljucak}.{odstupanje}")


def osnova_kratko(put: PutDo2030) -> str | None:
    """Kratko za kolonu tabele: „raste 0,9 %, treba 1,2 % godišnje"."""
    if put.status == ISPUNILA or put.stvarni_tempo is None:
        return None
    smjer = "raste" if put.stvarni_tempo >= 0 else "opada"
    treba = f", treba {_broj(put.potreban_tempo)} %" if put.potreban_tempo else ""
    return f"{smjer} {_broj(abs(put.stvarni_tempo))} %{treba} godišnje"


def odredi_status(posljednja: float, cilj: float, nagib: float | None, procjena: float | None) -> str:
    """Ispunila (već na cilju) > premalo podataka > nazaduje (nagib < 0) > na putu (procjena ≥ cilj)
    > blizu cilja (procjena najviše GRANICA_BLIZU_PP ispod cilja) > kasni (više od toga ispod cilja)."""
    if posljednja >= cilj:
        return ISPUNILA
    if nagib is None:
        return PREMALO_PODATAKA
    if nagib < 0:
        return NAZADUJE
    if procjena is not None and procjena >= cilj:
        return NA_PUTU
    # zaokruživanje: 41,0 − 3,0 = 38,0 mora biti „blizu" i kad decimalni račun da 37,9999999
    if procjena is not None and round(cilj - procjena, 6) <= GRANICA_BLIZU_PP:
        return BLIZU_CILJA
    return KASNI
