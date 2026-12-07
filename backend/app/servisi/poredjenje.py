"""Izračuni za mapu i panel države: posljednja vrijednost, rang, odstupanje od prosjeka EU."""
from dataclasses import dataclass


@dataclass
class Tacka:
    godina: int
    vrijednost: float


def posljednje_vrijednosti(redovi: list[tuple[str, int, float]]) -> dict[str, Tacka]:
    """Od redova (iso3, godina, vrijednost) uzima najnoviju godinu za svaku državu."""
    rezultat: dict[str, Tacka] = {}
    for iso3, godina, vrijednost in redovi:
        if iso3 not in rezultat or godina > rezultat[iso3].godina:
            rezultat[iso3] = Tacka(godina, vrijednost)
    return rezultat


def rangiraj(vrijednosti: dict[str, float], vece_je_bolje: bool) -> dict[str, int]:
    """Rang 1 = najbolja država. Jednake vrijednosti dijele isti rang."""
    poredane = sorted(vrijednosti.values(), reverse=vece_je_bolje)
    return {iso3: poredane.index(v) + 1 for iso3, v in vrijednosti.items()}


def vrijednost_za_godinu(serija: dict[int, float], godina: int) -> Tacka | None:
    """Vrijednost za traženu godinu; ako je nema, posljednja ranija; ako ni nje nema, najbliža kasnija."""
    if not serija:
        return None
    if godina in serija:
        return Tacka(godina, serija[godina])
    ranije = [g for g in serija if g < godina]
    g = max(ranije) if ranije else min(serija)
    return Tacka(g, serija[g])


def odstupanje_od_eu(vrijednost: float, eu: float, vece_je_bolje: bool) -> dict:
    """Koliko % je vrijednost iznad (+) ili ispod (−) prosjeka EU i da li je to bolje."""
    if eu == 0:
        return {"razlika_posto": None, "iznad_prosjeka": vrijednost > 0, "bolje_od_prosjeka": None}
    razlika = (vrijednost - eu) / abs(eu) * 100
    iznad = vrijednost > eu
    if vrijednost == eu:
        bolje = None
    else:
        bolje = iznad if vece_je_bolje else not iznad
    return {"razlika_posto": round(razlika, 1), "iznad_prosjeka": iznad, "bolje_od_prosjeka": bolje}
