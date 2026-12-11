"""„Put do 2030": koliko je država daleko od svog cilja i da li će ga stići dosadašnjim tempom.

Pretpostavka (prikazuje se uz rezultat): tempo ostaje kao u posljednjih do 10 godina.
Stvarni tempo = nagib prave (linearna regresija, metod najmanjih kvadrata) kroz te godine.
Procjena za ciljnu godinu = posljednja vrijednost + stvarni tempo × broj godina od posljednje do ciljne godine,
pa se status uvijek može objasniti iz dva broja (tempo i potreban tempo).
"""
import math
from dataclasses import dataclass, field

import numpy as np

PROZOR_GODINA = 10       # koliko posljednjih godina ulazi u tempo
NAJMANJE_TACAKA = 5      # manje od ovoga: tempo se ne računa (premalo podataka)
NAJKASNIJA_PROCJENA = 2100  # godina dostizanja dalje od ovoga se ne prikazuje (nema smisla)
# „Blizu cilja": procjena za ciljnu godinu je ispod cilja najviše ovoliko procentnih poena
GRANICA_BLIZU_PP = 3.0
# Tempo između −0,05 i 0,05 (u %/god.) se piše „ne raste" i ne računa se kao nazadovanje
PRAG_BEZ_PROMJENE = 0.05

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
    # procjena: od posljednje godine (posljednja vrijednost) do ciljne godine, dosadašnjim tempom
    trend: list[tuple[int, float]] = field(default_factory=list)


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
        nagib, _ = linearni_trend(prozor)
        procjena = posljednja + nagib * preostalo_godina
        rezultat.stvarni_tempo = round(nagib, 2)
        rezultat.procjena_cilj_godina = round(procjena, 1)
        rezultat.godine_tempa = (prozor[0][0], posljednja_godina)
        rezultat.trend = [(g, round(posljednja + nagib * (g - posljednja_godina), 2))
                          for g in range(posljednja_godina, ciljna_godina + 1)]
        if razlika > 0 and nagib > 0:
            # zaokruživanje prije ceil: 5,0000000001 godina (greška decimalnog računa) treba da bude 5
            godina = posljednja_godina + max(1, math.ceil(round(razlika / nagib, 6)))
            rezultat.godina_dostizanja = godina if godina <= NAJKASNIJA_PROCJENA else None

    rezultat.status = odredi_status(posljednja, cilj, rezultat.stvarni_tempo, rezultat.procjena_cilj_godina)
    return rezultat


def _broj(x: float) -> str:
    """Jedna decimala sa zarezom (kao na frontendu), npr. 0,9."""
    return f"{x:.1f}".replace(".", ",").replace("-", "−")


def _tempo(tempo: float) -> str:
    """„raste oko 0,7 % godišnje" / „opada oko 0,4 % godišnje" / „ne raste" (|tempo| < 0,05)."""
    if abs(tempo) < PRAG_BEZ_PROMJENE:
        return "ne raste"
    return f"{'raste' if tempo > 0 else 'opada'} oko {_broj(abs(tempo))} % godišnje"


def osnova_statusa(put: PutDo2030) -> str:
    """Kratka osnova statusa za panel, npr. „Od 2016. raste oko 0,7 % godišnje, a do cilja treba 1,7 % godišnje.
    Tim tempom bi 2030. bio oko 19,8 % – kasni." Promjena udjela je „% godišnje" (20 % → 21 % = 1 % godišnje)."""
    if put.status == ISPUNILA:
        return (f"Udio ({_broj(put.posljednja_vrijednost)} %, {put.posljednja_godina}.) je već na cilju "
                f"({_broj(put.cilj)} %) ili iznad.")
    if put.status == PREMALO_PODATAKA or put.stvarni_tempo is None:
        return (f"U posljednjih {PROZOR_GODINA} godina ima manje od {NAJMANJE_TACAKA} godina podataka, pa se tempo "
                f"ne računa i status se ne može odrediti.")
    treba = f", a do cilja treba {_broj(put.potreban_tempo)} % godišnje" if put.potreban_tempo else ""
    naziv = {NA_PUTU: "na putu", BLIZU_CILJA: "blizu cilja", KASNI: "kasni", NAZADUJE: "nazaduje"}[put.status]
    return (f"Od {put.godine_tempa[0]}. {_tempo(put.stvarni_tempo)}{treba}. "
            f"Tim tempom bi {put.ciljna_godina}. bio oko {_broj(put.procjena_cilj_godina)} % – {naziv}.")


def osnova_kratko(put: PutDo2030) -> str | None:
    """Kratko za kolonu tabele: „raste 0,9 %, treba 1,2 % godišnje" / „ne raste, treba 1,5 % godišnje"."""
    if put.status == ISPUNILA or put.stvarni_tempo is None:
        return None
    t = put.stvarni_tempo
    smjer = "ne raste" if abs(t) < PRAG_BEZ_PROMJENE else f"{'raste' if t > 0 else 'opada'} {_broj(abs(t))} %"
    if not put.potreban_tempo:
        return f"{smjer}{'' if smjer == 'ne raste' else ' godišnje'}"
    return f"{smjer}, treba {_broj(put.potreban_tempo)} % godišnje"


def odredi_status(posljednja: float, cilj: float, nagib: float | None, procjena: float | None) -> str:
    """Ispunila (već na cilju) > premalo podataka > nazaduje (nagib ≤ −0,05) > na putu (procjena ≥ cilj)
    > blizu cilja (procjena najviše GRANICA_BLIZU_PP ispod cilja) > kasni (više od toga ispod cilja).
    Procjena = posljednja vrijednost + tempo × godine do cilja; tempo oko nule („ne raste") nije nazadovanje."""
    if posljednja >= cilj:
        return ISPUNILA
    if nagib is None:
        return PREMALO_PODATAKA
    if nagib <= -PRAG_BEZ_PROMJENE:
        return NAZADUJE
    if procjena is not None and procjena >= cilj:
        return NA_PUTU
    # zaokruživanje: 41,0 − 3,0 = 38,0 mora biti „blizu" i kad decimalni račun da 37,9999999
    if procjena is not None and round(cilj - procjena, 6) <= GRANICA_BLIZU_PP:
        return BLIZU_CILJA
    return KASNI
