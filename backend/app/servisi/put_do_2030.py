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
