"""Izračuni za vazduh: kategorija evropskog indeksa, „najbolji vazduh do kraja dana" (od tekućeg sata) i
mjerenja stanica (preračun US AQI -> PM2.5 µg/m³ -> evropski indeks 0–100, svježina, prosjek 24 h).

Model: procjena CAMS Europe (~11 km) preko Open-Meteo. Stanice: mjerenja preko WAQI (samo gradovi sa ručno
uparenom stanicom u data/gradovi.csv).
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.vrijeme import SAT

# ---------- Preračun US AQI -> PM2.5 (µg/m³) ----------
# WAQI za PM2.5 objavljuje US AQI (EPA), ne koncentraciju. Preračun nazad: linearno unutar pojasa EPA tabele
# prelomnih tačaka (AQI_od, AQI_do, C_od, C_do). Izvor: US EPA, Technical Assistance Document for the Reporting
# of Daily Air Quality – the Air Quality Index (AQI), tabela PM2.5 (2012: 40 CFR 58 App. G; 2024: izmjena
# granica od 6. 5. 2024, https://www.epa.gov/system/files/documents/2024-02/pm-naaqs-air-quality-index-fact-sheet.pdf).
# Koju tabelu WAQI koristi nije potvrđeno (otvoreno pitanje u docs/napredak.md); bira se u config.py.
EPA_TABELE_PM25 = {
    "2012": [(0, 50, 0.0, 12.0), (51, 100, 12.1, 35.4), (101, 150, 35.5, 55.4), (151, 200, 55.5, 150.4),
             (201, 300, 150.5, 250.4), (301, 400, 250.5, 350.4), (401, 500, 350.5, 500.4)],
    "2024": [(0, 50, 0.0, 9.0), (51, 100, 9.1, 35.4), (101, 150, 35.5, 55.4), (151, 200, 55.5, 125.4),
             (201, 300, 125.5, 225.4), (301, 500, 225.5, 325.4)],
}
PODRAZUMIJEVANA_EPA_TABELA = "2024"


def us_aqi_u_pm25(aqi: float | None, tabela: str = PODRAZUMIJEVANA_EPA_TABELA) -> float | None:
    """US AQI za PM2.5 -> koncentracija PM2.5 u µg/m³ (EPA tabela `tabela`).

    AQI je cijeli broj, a pojasevi se ne dodiruju (50 / 51), pa se vrijednost između (npr. 50,5) svrstava u
    pojas čiji je početak najbliži. Iznad 500 (van EPA tabele) nastavlja se nagibom posljednjeg pojasa.
    """
    if aqi is None or aqi < 0:
        return None
    pojasevi = EPA_TABELE_PM25.get(tabela) or EPA_TABELE_PM25[PODRAZUMIJEVANA_EPA_TABELA]
    for i_od, i_do, c_od, c_do in pojasevi:
        if aqi <= i_do + 0.5:
            i = max(aqi, i_od)
            return round(c_od + (i - i_od) * (c_do - c_od) / (i_do - i_od), 1)
    i_od, i_do, c_od, c_do = pojasevi[-1]
    return round(c_od + (aqi - i_od) * (c_do - c_od) / (i_do - i_od), 1)


# ---------- PM2.5 (µg/m³) -> evropski indeks 0–100 ----------
# Iste granice koje Open-Meteo koristi za european_aqi_pm2_5: EEA pojasevi iz 2024, satna koncentracija,
# linearno unutar pojasa (https://open-meteo.com/en/docs/air-quality-api, odjeljak „European Air Quality Index").
# Provjereno 11. 12. 2026. na podacima Open-Meteo: 144 sata (Pljevlja i Podgorica), odstupanje najviše 0,5
# (zaokruživanje). Iznad 140 µg/m³ Open-Meteo nastavlja nagibom posljednjeg pojasa (0,4 po µg/m³), provjereno
# na 6 sati iz baze (Sarajevo i Priština, 144–176 µg/m³).
GRANICE_EEA_PM25 = [(0.0, 5.0, 0, 20), (5.0, 15.0, 20, 40), (15.0, 50.0, 40, 60), (50.0, 90.0, 60, 80),
                    (90.0, 140.0, 80, 100)]


def pm25_u_indeks(c: float | None) -> float | None:
    """PM2.5 (µg/m³, satna vrijednost) -> evropski podindeks za PM2.5 (0–100, iznad 100 izuzetno loš)."""
    if c is None or c < 0:
        return None
    for c_od, c_do, i_od, i_do in GRANICE_EEA_PM25:
        if c <= c_do:
            return round(i_od + (c - c_od) * (i_do - i_od) / (c_do - c_od), 1)
    c_od, c_do, i_od, i_do = GRANICE_EEA_PM25[-1]
    return round(i_od + (c - c_od) * (i_do - i_od) / (c_do - c_od), 1)


# ---------- Stanje stanice ----------
# Mjerenje je „svježe" ako nije starije od 4 h (Agencija objavljuje sa ~2,5 h kašnjenja; granica od 3 h bi
# značila da prikaz skače između stanice i modela iz sata u sat)
SVJEZE_MJERENJE = timedelta(hours=4)
# Prosjek 24 h se prikazuje (kao dodatni podatak) tek kad ima bar 18 od 24 sata
SATI_ZA_PROSJEK = 18
PROZOR_PROSJEKA = timedelta(hours=24)


@dataclass(frozen=True)
class StanjeStanice:
    vrijeme: datetime  # vrijeme posljednjeg mjerenja, UTC
    pm2_5: float  # µg/m³, posljednje mjerenje
    us_aqi_pm2_5: float
    indeks: float  # evropski indeks iz posljednjeg sata (kao model)
    starost_h: float
    prosjek_24h: float | None  # µg/m³; None ako ima manje od SATI_ZA_PROSJEK sati
    sati_u_prosjeku: int


def stanje_stanice(mjerenja: list[tuple[datetime, float, float]], sada: datetime) -> StanjeStanice | None:
    """Posljednje mjerenje stanice ako je svježe (najviše SVJEZE_MJERENJE staro), inače None (prikazuje se model).

    `mjerenja` su (vrijeme UTC, pm2_5 µg/m³, us_aqi). Indeks je iz posljednjeg sata, istim granicama kao model.
    Mjerenje „iz budućnosti" (pogrešan sat na izvoru) se ne uzima.
    """
    vazeca = [m for m in mjerenja if m[1] is not None and m[0] <= sada + timedelta(minutes=5)]
    if not vazeca:
        return None
    vrijeme, pm25, us_aqi = max(vazeca, key=lambda m: m[0])
    starost = sada - vrijeme
    if starost > SVJEZE_MJERENJE:
        return None
    u_prozoru = {t: c for t, c, _ in vazeca if vrijeme - PROZOR_PROSJEKA < t <= vrijeme}
    prosjek = round(sum(u_prozoru.values()) / len(u_prozoru), 1) if len(u_prozoru) >= SATI_ZA_PROSJEK else None
    return StanjeStanice(vrijeme=vrijeme, pm2_5=pm25, us_aqi_pm2_5=us_aqi, indeks=pm25_u_indeks(pm25),
                         starost_h=round(max(starost / timedelta(hours=1), 0.0), 1),
                         prosjek_24h=prosjek, sati_u_prosjeku=len(u_prozoru))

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


# ---------- Uobičajeni dnevni ritam (medijana po satu, po sezoni) ----------
# Sezone po lokalnom mjesecu: zima = sezona grijanja (nov–feb), ljeto = jun–avg. Za ostale mjesece ritma nema
# (prelazni mjeseci liče čas na jednu, čas na drugu sezonu).
SEZONE = {11: "zima", 12: "zima", 1: "zima", 2: "zima", 6: "ljeto", 7: "ljeto", 8: "ljeto"}
# Mjesec ulazi u ritam samo ako ima bar 7 dana mjerenja (inače bi npr. 25 sati iz decembra „glumilo" decembar)
NAJMANJE_SATI_U_MJESECU = 7 * 24
DUZINA_PROZORA = 3  # najbolji / najgori prozor ritma: 3 uzastopna sata
# „Nema velike razlike između sati": najbolji i najgori sat se razlikuju za manje od 10 bodova indeksa
MALA_RAZLIKA_RITMA = 10
MJESECI = ["jan", "feb", "mar", "apr", "maj", "jun", "jul", "avg", "sep", "okt", "nov", "dec"]


def sezona_za_mjesec(mjesec: int) -> str | None:
    return SEZONE.get(mjesec)


def opis_perioda(mjeseci: list[tuple[int, int]]) -> str:
    """(godina, mjesec) -> kratak opis, npr. [(2026,1),(2026,2),(2026,11)] -> „jan–feb i nov 2026"."""
    redom = sorted(set(mjeseci))
    if not redom:
        return ""
    nizovi: list[list[tuple[int, int]]] = [[redom[0]]]
    for g, m in redom[1:]:
        pg, pm = nizovi[-1][-1]
        if (g, m) == ((pg, pm + 1) if pm < 12 else (pg + 1, 1)):
            nizovi[-1].append((g, m))
        else:
            nizovi.append([(g, m)])
    ista_godina = len({g for g, _ in redom}) == 1

    def tekst(niz):
        (g1, m1), (g2, m2) = niz[0], niz[-1]
        if ista_godina:
            return MJESECI[m1 - 1] if niz[0] == niz[-1] else f"{MJESECI[m1 - 1]}–{MJESECI[m2 - 1]}"
        if niz[0] == niz[-1]:
            return f"{MJESECI[m1 - 1]} {g1}"
        return f"{MJESECI[m1 - 1]} {g1} – {MJESECI[m2 - 1]} {g2}"

    dijelovi = [tekst(n) for n in nizovi]
    spojeno = dijelovi[0] if len(dijelovi) == 1 else ", ".join(dijelovi[:-1]) + " i " + dijelovi[-1]
    return f"{spojeno} {redom[0][0]}" if ista_godina else spojeno


@dataclass(frozen=True)
class RitamSezone:
    medijane: dict[int, float]  # lokalni sat 0–23 -> medijana PM2.5 (µg/m³)
    broj_sati: dict[int, int]
    period_od: datetime  # UTC
    period_do: datetime
    opis_perioda: str


def izracunaj_ritam(mjerenja: list[tuple[datetime, float]], tz) -> dict[str, RitamSezone]:
    """Satna mjerenja (početak sata u UTC, PM2.5) -> ritam po sezoni: medijana po lokalnom satu u danu.

    Mjeseci sa manje od NAJMANJE_SATI_U_MJESECU mjerenja se izostavljaju. Sezona bez svih 24 sata se izostavlja.
    """
    po_mjesecu: dict[tuple[int, int], list[tuple[datetime, int, float]]] = {}
    for t, v in mjerenja:
        if v is None or v < 0:
            continue
        lokalno = t.astimezone(tz)
        po_mjesecu.setdefault((lokalno.year, lokalno.month), []).append((t, lokalno.hour, v))
    po_sezoni: dict[str, list] = {}
    for (g, m), redovi in po_mjesecu.items():
        sezona = sezona_za_mjesec(m)
        if sezona and len(redovi) >= NAJMANJE_SATI_U_MJESECU:
            po_sezoni.setdefault(sezona, []).append(((g, m), redovi))
    rezultat = {}
    for sezona, mjeseci in po_sezoni.items():
        svi = [r for _, redovi in mjeseci for r in redovi]
        po_satu: dict[int, list[float]] = {}
        for _, sat, v in svi:
            po_satu.setdefault(sat, []).append(v)
        if len(po_satu) < 24:
            continue
        medijane = {s: round(_medijana(v), 1) for s, v in po_satu.items()}
        rezultat[sezona] = RitamSezone(
            medijane=medijane, broj_sati={s: len(v) for s, v in po_satu.items()},
            period_od=min(t for t, _, _ in svi), period_do=max(t for t, _, _ in svi),
            opis_perioda=opis_perioda([gm for gm, _ in mjeseci]))
    return rezultat


def _medijana(vrijednosti: list[float]) -> float:
    s = sorted(vrijednosti)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def prozor_ritma(medijane: dict[int, float], najbolji: bool = True,
                 duzina: int = DUZINA_PROZORA) -> tuple[int, int] | None:
    """Najbolji (najniži prosjek medijana) ili najgori prozor od `duzina` uzastopnih sati u danu, u svim satima
    0–23 (i noću). Vraća (od, do) u lokalnim satima, npr. (12, 15) = 12–15 h; kod jednakih bira se raniji."""
    if any(s not in medijane for s in range(24)):
        return None
    prozori = [(sum(medijane[s] for s in range(od, od + duzina)) / duzina, od) for od in range(0, 25 - duzina)]
    vrijednost = min(v for v, _ in prozori) if najbolji else max(v for v, _ in prozori)
    od = min(o for v, o in prozori if v == vrijednost)
    return od, od + duzina


def mala_razlika_ritma(medijane: dict[int, float]) -> bool:
    """Da li se najbolji i najgori sat u ritmu razlikuju za manje od MALA_RAZLIKA_RITMA bodova evropskog indeksa."""
    indeksi = [pm25_u_indeks(v) for v in medijane.values()]
    return bool(indeksi) and max(indeksi) - min(indeksi) < MALA_RAZLIKA_RITMA
