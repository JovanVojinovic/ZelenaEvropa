"""Izračuni za vazduh: kategorija evropskog indeksa i „najbolji vazduh do kraja dana" (od tekućeg sata).

Vrijednosti su procjena modela CAMS Europe (~11 km) preko Open-Meteo, ne mjerenje stanice.
"""
from dataclasses import dataclass
from datetime import datetime

from app.vrijeme import SAT

# „Najbolji vazduh": sati u kojima je indeks najviše ovoliko iznad najnižeg indeksa u ostatku dana
TOLERANCIJA_AQI = 5


@dataclass(frozen=True)
class Kategorija:
    broj: int  # 1 = dobar ... 6 = izuzetno loš
    naziv: str
    od: float
    do: float | None  # None = bez gornje granice


@dataclass(frozen=True)
class NajboljiVazduh:
    od: datetime  # početak prvog sata, UTC
    do: datetime  # kraj posljednjeg sata, UTC
    najnizi_aqi: float


# Evropski indeks (EEA) je najveći od podindeksa pojedinih zagađivača; taj zagađivač „određuje" indeks.
# Redosljed je i prednost kad su dva podindeksa jednaka.
ZAGADJIVACI = ("pm2_5", "pm10", "no2", "o3", "so2")


def glavni_zagadjivac(podindeksi: dict[str, float | None]) -> str | None:
    """Zagađivač sa najvećim podindeksom (npr. Pariz: PM2.5 24, NO₂ 51 -> „no2"), ili None bez podataka."""
    poznati = [(v, -i, z) for i, z in enumerate(ZAGADJIVACI) if (v := podindeksi.get(z)) is not None]
    return max(poznati)[2] if poznati else None


def kategorija_za(aqi: float | None, kategorije: list[Kategorija]) -> Kategorija | None:
    """Kategorija u koju indeks spada: od ≤ aqi < do (granica pripada višoj kategoriji, npr. 20 = prihvatljiv)."""
    if aqi is None:
        return None
    for k in sorted(kategorije, key=lambda k: k.od):
        if aqi >= k.od and (k.do is None or aqi < k.do):
            return k
    return None


def najbolji_vazduh(sati: list[tuple[datetime, float | None]],
                    tolerancija: float = TOLERANCIJA_AQI) -> NajboljiVazduh | None:
    """Najduži niz uzastopnih sati sa najnižim indeksom (najviše `tolerancija` iznad minimuma).

    `sati` su (početak sata, indeks) za ostatak dana. Sat bez vrijednosti prekida niz.
    Kod jednako dugih nizova bira se raniji.
    """
    poznati = sorted((t, v) for t, v in sati if v is not None)
    if not poznati:
        return None
    najnizi = min(v for _, v in poznati)
    granica = najnizi + tolerancija

    najbolji: tuple[datetime, datetime] | None = None
    pocetak = prethodni = None
    for t, v in poznati + [(None, None)]:  # stražar na kraju zatvara posljednji niz
        nastavlja = (t is not None and v <= granica and prethodni is not None and t - prethodni == SAT
                     and pocetak is not None)
        if nastavlja:
            prethodni = t
            continue
        if pocetak is not None:
            if najbolji is None or (prethodni - pocetak) > (najbolji[1] - najbolji[0]):
                najbolji = (pocetak, prethodni)
        pocetak = prethodni = None
        if t is not None and v <= granica:
            pocetak = prethodni = t
    od, posljednji = najbolji
    return NajboljiVazduh(od=od, do=posljednji + SAT, najnizi_aqi=najnizi)
