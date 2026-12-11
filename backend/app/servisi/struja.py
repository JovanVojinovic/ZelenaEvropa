"""Izračuni za struju uživo: satni prosjeci, ugljenični intenzitet, udio OIE, prosjek EU, procjena za
naredne sate, zeleni sati i „Tvoja utičnica sada".

Sve funkcije su čiste (bez baze i mreže), pa se mogu testirati.

Ograničenje (važi za sve): računa se samo proizvodnja u državi, bez uvoza i izvoza struje.
"""
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np

from app.vrijeme import SAT, lokalni_dan, pocetak_sata

# Prognoza vjetra i sunca (ENTSO-E A69): šifra izvora -> vrsta u tabeli struja_prognoza
VRSTE_PROGNOZE = {"B16": "sunce", "B18": "vjetar_more", "B19": "vjetar_kopno"}
IZVOR_ZA_VRSTU = {v: k for k, v in VRSTE_PROGNOZE.items()}
POTROSNJA = "potrosnja"

# Provjera da li je sat potpun (vidi potpuni_sati)
PRAG_VELIKOG_IZVORA = 0.10  # izvor sa bar 10 % proizvodnje prethodnog prihvaćenog sata
PRAG_NULE = 0.01  # „pao na nulu" = ostalo najviše 1 % prethodne vrijednosti
NAJVISE_ODBACENIH_ZAREDOM = 24  # posle toliko sati zaredom promjena se smatra stvarnom (npr. remont)
PROVJERAVANI_SATI = 3  # posljednji sati, koji još mogu biti djelimični
PRAG_ZNACAJNOG_IZVORA = 0.01
PRAG_PADA_ZBIRA = 0.6
SUNCE = "B16"
# Prosjek EU „sada" se računa za posljednji sat za koji podatke ima bar ovoliko članica EU
NAJMANJE_CLANICA_ZA_PROSJEK = 20
# Zeleni sat: procijenjeni intenzitet je među 25 % najnižih tog dana i ispod dnevnog prosjeka
PERCENTIL_ZELENIH = 25
PERCENTIL_PRLJAVIH = 75
NAJMANJE_SATI_ZA_DAN = 6
# Dnevni ritam elektrana se računa iz posljednjih 7 dana izmjerenih (potpunih) sati
DANA_ZA_PROFIL = 7
# „Razlika je mala, nije vrijedno čekanja": najzeleniji sat u istom periodu je manje od 10 % čistiji od „sada".
# 10 %, jer je medijana greške naše procjene po državi ~8 % (vidi docs/napredak.md, „Tačnost procjene"): manja
# razlika je unutar greške, pa ne tvrdimo da je čekanje bolje.
PRAG_MALE_RAZLIKE = 0.10
# Objašnjenje zašto su neki sati prljaviji (iz izmjerene proizvodnje po izvorima): prikazuje se samo kad se udio
# glavnog izvora između najprljavijih i najčistijih sati razlikuje bar 10 procentnih poena (i najprljaviji sati su
# i u izmjerenim podacima bar 10 % prljaviji), uz bar 12 izmjerenih sati u svakoj grupi
PRAG_OBJASNJENJA_PP = 10.0
PRAG_DRUGOG_IZVORA_PP = 5.0
NAJMANJE_SATI_ZA_OBJASNJENJE = 12
# Grupe izvora (ENTSO-E šifre) za objašnjenje; naziv je u genitivu: „iz uglja", „iz hidroelektrana"
GRUPE_ZA_OBJASNJENJE = {
    "uglja": ("B02", "B03", "B05", "B07", "B08"), "gasa": ("B04",), "nafte": ("B06",),
    "nuklearnih elektrana": ("B14",), "hidroelektrana": ("B11", "B12"), "vjetra": ("B18", "B19"),
    "sunca": ("B16",), "biomase": ("B01",),
}
# Usklađivanje procjene sa posljednjim izmjerenim satima (vidi faktor_uskladjivanja)
SATI_ZA_USKLADJIVANJE = 6  # koristi se do 6 posljednjih potpunih izmjerenih sati
NAJSTARIJI_ZA_USKLADJIVANJE = timedelta(hours=12)  # stariji sati su iz drugog dijela dana, ne koriste se
FAKTOR_NAJMANJE = 0.7
FAKTOR_NAJVISE = 1.3
PROGNOZA = "prognoza"  # procjena iz prognoze vjetra i sunca + dnevnog ritma ostatka miksa
PROFIL = "profil"  # procjena samo iz dnevnog ritma (država nema prognozu vjetra i sunca)
MIKS = "miks"  # procjena iz prognoze cijelog miksa po gorivu (NESO, Velika Britanija)
PREFIKS_MIKSA = "miks_"  # vrsta u tabeli struja_prognoza za prognozu miksa: "miks_" + šifra izvora, npr. miks_B04


@dataclass(frozen=True)
class Faktor:
    """Emisioni faktor izvora (g CO₂e/kWh) i da li izvor ulazi u račun i da li je obnovljiv."""
    g_co2_po_kwh: float | None
    ukljucen: bool
    obnovljiv: bool


@dataclass(frozen=True)
class Mjera:
    intenzitet: float  # g CO₂e/kWh
    udio_oie: float  # %
    ukupno_mw: float  # proizvodnja koja ulazi u račun (bez skladištenja i reverzibilnih HE)


@dataclass(frozen=True)
class ProcjenaSata:
    vrijeme: datetime  # početak sata, UTC
    intenzitet: float  # procjena g CO₂e/kWh
    udio_vjetra_i_sunca: float | None  # % prognozirane potrošnje (kod MIKS: % miksa); None kod metode PROFIL
    metoda: str = PROGNOZA


# ---------- Satni prosjeci iz ENTSO-E tačaka ----------

def u_satne_prosjeke(tacke, samo_puni_sati: bool = True) -> dict[tuple[str, datetime], float]:
    """ENTSO-E tačke (15, 30 ili 60 min) -> prosjek MW po (oznaka, sat). Prosjek MW u satu = MWh u tom satu.

    Oznaka je šifra izvora (npr. B16) ili „potrosnja" za seriju bez izvora (prognoza potrošnje).
    Serije potrošnje kod proizvodnje (pumpanje vode) se preskaču. Ako je `samo_puni_sati`, sat se
    zadržava samo kad su stigle sve vrijednosti unutar njega (npr. 4 od 4 četvrti sata); djelimičan
    sat stiže pri sljedećem osvježavanju. Ista tačka poslata dvaput računa se jednom.
    """
    jedinstvene: dict[tuple[str, datetime], tuple[float, timedelta]] = {}
    for t in tacke:
        if t.potrosnja:
            continue
        oznaka = t.izvor or POTROSNJA
        jedinstvene[(oznaka, t.pocetak)] = (t.mw, t.trajanje)

    po_satu: dict[tuple[str, datetime], list[tuple[float, timedelta]]] = defaultdict(list)
    for (oznaka, pocetak), vrijednost in jedinstvene.items():
        po_satu[(oznaka, pocetak_sata(pocetak))].append(vrijednost)

    rezultat = {}
    for kljuc, vrijednosti in po_satu.items():
        pokriveno = sum((trajanje for _, trajanje in vrijednosti), timedelta())
        if samo_puni_sati and pokriveno < SAT:
            continue
        sekunde = pokriveno.total_seconds()
        rezultat[kljuc] = sum(mw * trajanje.total_seconds() for mw, trajanje in vrijednosti) / sekunde
    return rezultat


# ---------- Intenzitet i udio OIE ----------

def izracunaj_mjeru(po_izvorima: dict[str, float], faktori: dict[str, Faktor]) -> Mjera | None:
    """Ugljenični intenzitet = Σ(proizvodnja izvora × emisioni faktor) / ukupna proizvodnja;
    udio OIE = obnovljivi izvori / ukupna proizvodnja.

    Izvori sa `ukljucen = False` (reverzibilne HE, skladištenje) ne ulaze ni u brojilac ni u imenilac.
    Nepoznata šifra izvora i negativne vrijednosti se preskaču.
    """
    ukupno = emisija = obnovljivo = 0.0
    for izvor, mw in po_izvorima.items():
        f = faktori.get(izvor)
        if f is None or not f.ukljucen or f.g_co2_po_kwh is None or mw <= 0:
            continue
        ukupno += mw
        emisija += mw * f.g_co2_po_kwh
        if f.obnovljiv:
            obnovljivo += mw
    if ukupno <= 0:
        return None
    return Mjera(intenzitet=emisija / ukupno, udio_oie=100 * obnovljivo / ukupno, ukupno_mw=ukupno)


def potpuni_sati(sati: dict[datetime, dict[str, float]], faktori: dict[str, "Faktor"] | None = None) -> list[datetime]:
    """Sati (rastuće) za koje su izvori već prijavili stvarne vrijednosti.

    Poredi se sa prethodnim PRIHVAĆENIM satom:
    A. (svi sati) Veliki izvor (bar 10 % proizvodnje) pao je na skoro nulu ili nestao. Tako izgleda kad
       operator unaprijed pošalje 0 MW (Crna Gora: hidro i lignit = 0 od ponoći do dopune) ili pošalje
       samo dio izvora (Grčka u 21 h UTC: samo vjetar). Sat se preskače. Ako se to ponavlja 24 sata
       zaredom, promjena se smatra stvarnom (npr. elektrana u remontu) i sat se prihvata. Sunce se ovdje
       ne gleda, jer svakog dana normalno padne na nulu.
    B. (posljednja 3 sata) Nedostaje izvor sa bar 1 % proizvodnje: taj sat i svi posle njega se ne
       koriste dok ne stignu svi podaci.
    C. (posljednja 3 sata) Zbir je pao ispod 60 % prethodnog sata: stigao je samo dio vrijednosti
       (Srbija: dio lignita u posljednjem satu), sat se preskače.
    Stariji sati su konačni, pa stvaran nagli pad (npr. Albanija noću smanji rad hidroelektrana) i
    izvor koji normalno nestane (sunce u sumrak) ne prekidaju seriju.
    Ne računaju se izvori koji ne ulaze u intenzitet (reverzibilne HE, baterije), jer jako variraju.
    """
    def racuna_se(izvor: str) -> bool:
        return faktori is None or izvor not in faktori or faktori[izvor].ukljucen

    redom = sorted(sati)
    granica = len(redom) - PROVJERAVANI_SATI
    rezultat: list[datetime] = []
    prethodni: dict[str, float] = {}
    odbaceno_zaredom = 0
    for i, sat in enumerate(redom):
        miks = {k: max(v, 0) for k, v in sati[sat].items() if racuna_se(k)}
        if rezultat:
            ukupno = sum(prethodni.values())
            pao_na_nulu = any(k != SUNCE and v >= PRAG_VELIKOG_IZVORA * ukupno and miks.get(k, 0) <= PRAG_NULE * v
                              for k, v in prethodni.items())
            if pao_na_nulu and odbaceno_zaredom < NAJVISE_ODBACENIH_ZAREDOM:
                odbaceno_zaredom += 1
                continue
            if i >= granica:
                znacajni = {k for k, v in prethodni.items() if ukupno > 0 and v / ukupno >= PRAG_ZNACAJNOG_IZVORA}
                if not znacajni <= set(miks):
                    break
                if sum(miks.values()) < PRAG_PADA_ZBIRA * ukupno:
                    continue
        rezultat.append(sat)
        prethodni = miks
        odbaceno_zaredom = 0
    return rezultat


def serija_mjera(sati: dict[datetime, dict[str, float]], faktori: dict[str, Faktor]) -> dict[datetime, Mjera]:
    """Mjere za sve potpune sate (za grafik i za „posljednji sat")."""
    rezultat = {}
    for sat in potpuni_sati(sati, faktori):
        m = izracunaj_mjeru(sati[sat], faktori)
        if m is not None:
            rezultat[sat] = m
    return rezultat


def prosjeci_eu_po_satu(mjere: dict[str, dict[datetime, Mjera]], clanice: set[str],
                        najmanje: int = NAJMANJE_CLANICA_ZA_PROSJEK) -> dict[datetime, tuple[Mjera, int]]:
    """Prosjek članica EU za svaki sat za koji podatke ima bar `najmanje` članica: sat -> (mjera, broj država).

    Ponderisan proizvodnjom (velika država utiče više), kao i prosjek EU u godišnjem režimu.
    """
    po_satu: dict[datetime, list[Mjera]] = defaultdict(list)
    for iso3, serija in mjere.items():
        if iso3 in clanice:
            for sat, m in serija.items():
                po_satu[sat].append(m)
    rezultat = {}
    for sat, lista in po_satu.items():
        if len(lista) >= najmanje:
            ukupno = sum(m.ukupno_mw for m in lista)
            rezultat[sat] = (Mjera(
                intenzitet=sum(m.intenzitet * m.ukupno_mw for m in lista) / ukupno,
                udio_oie=sum(m.udio_oie * m.ukupno_mw for m in lista) / ukupno,
                ukupno_mw=ukupno,
            ), len(lista))
    return rezultat


def prosjek_eu(mjere: dict[str, dict[datetime, Mjera]], clanice: set[str],
               najmanje: int = NAJMANJE_CLANICA_ZA_PROSJEK) -> tuple[datetime, Mjera, int] | None:
    """Prosjek članica EU za posljednji sat za koji podatke ima bar `najmanje` članica.

    Vraća (sat, mjera, broj država) ili None. Isti prosjek po satu koriste tragovi uživo u zagonetki.
    """
    po_satu = prosjeci_eu_po_satu(mjere, clanice, najmanje)
    if not po_satu:
        return None
    sat = max(po_satu)
    m, broj = po_satu[sat]
    return sat, m, broj


def prosjek_eu_za_sat(po_satu: dict[datetime, tuple[Mjera, int]], sat: datetime) -> tuple[datetime, Mjera, int] | None:
    """Prosjek EU za sat na koji se odnosi podatak države, da se porede isti sati.

    Ako za taj sat nema prosjeka (premalo članica ima podatke), uzima se najbliži raspoloživi sat; kad su dva
    jednako blizu, raniji (za njega je obično stiglo više država). Vraća (sat prosjeka, mjera, broj država) ili None.
    """
    if not po_satu:
        return None
    najblizi = sat if sat in po_satu else min(po_satu, key=lambda s: (abs(s - sat), s))
    m, broj = po_satu[najblizi]
    return najblizi, m, broj


# ---------- Procjena za naredne sate (zeleni sati, utičnica) ----------

@dataclass(frozen=True)
class DnevniProfil:
    """Uobičajeni dnevni ritam elektrana države: intenzitet po lokalnom satu u danu (0–23).

    `ostatak` je dio miksa BEZ vjetra i sunca (hidro, ugalj, gas, nuklearna…), `ukupno` cijeli miks.
    Sat koji nema podatke uzima prosjek svih sati.
    """
    ostatak: dict[int, float]
    ukupno: dict[int, float]
    ostatak_prosjek: float | None
    ukupno_prosjek: float | None
    broj_sati: int

    def ostatak_u(self, sat_u_danu: int) -> float | None:
        return self.ostatak.get(sat_u_danu, self.ostatak_prosjek)

    def ukupno_u(self, sat_u_danu: int) -> float | None:
        return self.ukupno.get(sat_u_danu, self.ukupno_prosjek)


def dnevni_profil(sati: dict[datetime, dict[str, float]], faktori: dict[str, Faktor], tz: ZoneInfo) -> DnevniProfil | None:
    """Prosječan sastav miksa za svaki sat u danu (lokalno vrijeme), iz izmjerenih potpunih sati.

    Prosjek je ponderisan proizvodnjom: MW istog izvora se saberu za sve dane u tom satu, pa se iz zbira
    računa intenzitet (Σ emisija / Σ proizvodnja), kao i za jedan sat.
    """
    if not sati:
        return None
    ostatak: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    ukupno: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for t, miks in sati.items():
        h = t.astimezone(tz).hour
        for izvor, mw in miks.items():
            ukupno[h][izvor] += mw
            if izvor not in VRSTE_PROGNOZE:
                ostatak[h][izvor] += mw

    def po_satu(zbirovi):
        rezultat = {}
        for h, zbir in zbirovi.items():
            m = izracunaj_mjeru(zbir, faktori)
            if m is not None:
                rezultat[h] = m.intenzitet
        return rezultat

    def prosjek(zbirovi):
        svi: dict[str, float] = defaultdict(float)
        for zbir in zbirovi.values():
            for izvor, mw in zbir.items():
                svi[izvor] += mw
        m = izracunaj_mjeru(svi, faktori)
        return m.intenzitet if m else None

    return DnevniProfil(po_satu(ostatak), po_satu(ukupno), prosjek(ostatak), prosjek(ukupno), len(sati))


def procijeni_sate(sati: list[datetime], prognoza: dict[datetime, dict[str, float]], profil: DnevniProfil | None,
                   faktori: dict[str, Faktor], tz: ZoneInfo, dozvoli_profil: bool = True) -> list[ProcjenaSata]:
    """Procjena intenziteta za zadane sate (UTC).

    Sa prognozom cijelog miksa po gorivu (metoda MIKS, Velika Britanija): intenzitet tog miksa našim
        emisionim faktorima (isto kao za izmjereni sat).
    Sa prognozom vjetra i sunca (metoda PROGNOZA):
        udio vjetra i sunca = (prognoza vjetra + sunca) / prognoza potrošnje (najviše 100 %);
        intenzitet = udio × intenzitet vjetra i sunca + (1 − udio) × intenzitet ostatka miksa,
        gdje je ostatak miksa PROSJEČAN sastav bez vjetra i sunca u ISTOM SATU U DANU (posljednjih 7 dana).
    Bez prognoze (metoda PROFIL, samo ako `dozvoli_profil`): prosječan intenzitet cijelog miksa u tom satu.
    Sat za koji se ne može procijeniti se izostavlja.
    """
    rezultat = []
    if profil is None:
        return rezultat
    for sat in sorted(sati):
        h = sat.astimezone(tz).hour
        p = prognoza.get(sat, {})
        miks = {v[len(PREFIKS_MIKSA):]: mw for v, mw in p.items() if v.startswith(PREFIKS_MIKSA)}
        m = izracunaj_mjeru(miks, faktori) if miks else None
        if m is not None:
            vs = sum(mw for izvor, mw in miks.items() if izvor in VRSTE_PROGNOZE and mw > 0)
            rezultat.append(ProcjenaSata(sat, m.intenzitet, min(100.0, 100 * vs / m.ukupno_mw), MIKS))
            continue
        potrosnja = p.get(POTROSNJA)
        ima_vs = any(v in IZVOR_ZA_VRSTU for v in p)
        ostatak = profil.ostatak_u(h)
        if potrosnja and potrosnja > 0 and ima_vs and ostatak is not None:
            vs = {v: mw for v, mw in p.items() if v in IZVOR_ZA_VRSTU and mw > 0}
            ukupno_vs = sum(vs.values())
            udio = min(ukupno_vs / potrosnja, 1.0)
            intenzitet_vs = (sum(mw * faktori[IZVOR_ZA_VRSTU[v]].g_co2_po_kwh for v, mw in vs.items()) / ukupno_vs
                             if ukupno_vs > 0 else 0.0)
            rezultat.append(ProcjenaSata(sat, udio * intenzitet_vs + (1 - udio) * ostatak, 100 * udio, PROGNOZA))
        elif dozvoli_profil and profil.ukupno_u(h) is not None:
            rezultat.append(ProcjenaSata(sat, profil.ukupno_u(h), None, PROFIL))
    return rezultat


def faktor_uskladjivanja(izmjereno: dict[datetime, float], procijenjeno: dict[datetime, float],
                         sada: datetime) -> float | None:
    """Faktor kojim se množe procjene, da se približe onome što je stvarno izmjereno.

    izmjereno: intenzitet potpunih izmjerenih sati; procijenjeno: šta naša metoda daje za te iste sate.
    Faktor = prosjek (izmjereno ÷ procijenjeno) za posljednjih do 6 potpunih sati koji imaju i procjenu,
    ograničen na 0,7–1,3 (da jedan neobičan sat ne iskrivi sve).
    Vraća None (= bez usklađivanja, faktor 1) ako je posljednji potpuni sat stariji od 12 h (ti sati su iz
    drugog dijela dana, npr. Crna Gora) ili nema nijednog sata sa obje vrijednosti.
    Sati stariji od 12 h se ne koriste ni kad postoji noviji (može biti rupa u podacima).
    """
    if not izmjereno:
        return None
    granica = sada - NAJSTARIJI_ZA_USKLADJIVANJE
    if max(izmjereno) < granica:
        return None
    parovi = [(izmjereno[t], procijenjeno[t]) for t in sorted(izmjereno, reverse=True)
              if t >= granica and procijenjeno.get(t, 0) > 0][:SATI_ZA_USKLADJIVANJE]
    if not parovi:
        return None
    faktor = float(np.mean([i / p for i, p in parovi]))
    return min(max(faktor, FAKTOR_NAJMANJE), FAKTOR_NAJVISE)


def uskladi(procjene: list[ProcjenaSata], faktor: float | None) -> list[ProcjenaSata]:
    """Procjene pomnožene faktorom. Množenje pozitivnim brojem ne mijenja redosljed sati, pa zeleni i
    najprljaviji sati ostaju isti; mijenjaju se samo grami."""
    if faktor is None:
        return list(procjene)
    return [replace(p, intenzitet=p.intenzitet * faktor) for p in procjene]


def _sati_po_percentilu(procjene: list[ProcjenaSata], tz: ZoneInfo, percentil: float, najnizi: bool) -> set[datetime]:
    """Po lokalnom danu: sati među najnižim (ili najvišim) po intenzitetu, do zadatog percentila tog dana,
    i ujedno ispod (iznad) dnevnog prosjeka. Dan sa manje od 6 sati ili sa svim satima jednakim nema takvih sati."""
    po_danu: dict = defaultdict(list)
    for p in procjene:
        po_danu[lokalni_dan(p.vrijeme, tz)].append(p)
    rezultat = set()
    for sati in po_danu.values():
        if len(sati) < NAJMANJE_SATI_ZA_DAN:
            continue
        intenziteti = np.array([p.intenzitet for p in sati])
        prag = float(np.percentile(intenziteti, percentil))
        prosjek = float(intenziteti.mean())
        if najnizi:
            rezultat |= {p.vrijeme for p in sati if p.intenzitet <= prag and p.intenzitet < prosjek}
        else:
            rezultat |= {p.vrijeme for p in sati if p.intenzitet >= prag and p.intenzitet > prosjek}
    return rezultat


def zeleni_sati(procjene: list[ProcjenaSata], tz: ZoneInfo) -> set[datetime]:
    """Zeleni sati: po lokalnom danu, sati čiji je procijenjeni intenzitet među 25 % najnižih tog dana
    (25. percentil) i ispod dnevnog prosjeka. Dan sa manje od 6 procijenjenih sati nema zelenih sati;
    dan u kojem su svi sati jednaki takođe nema.
    """
    return _sati_po_percentilu(procjene, tz, PERCENTIL_ZELENIH, najnizi=True)


def prljavi_sati(procjene: list[ProcjenaSata], tz: ZoneInfo) -> set[datetime]:
    """Najprljaviji sati, simetrično zelenim: po lokalnom danu, među 25 % najviših (75. percentil)
    i iznad dnevnog prosjeka."""
    return _sati_po_percentilu(procjene, tz, PERCENTIL_PRLJAVIH, najnizi=False)


def najprljaviji_sat(procjene: list[ProcjenaSata], od: datetime, do: datetime) -> ProcjenaSata | None:
    """Sat sa najvećim procijenjenim intenzitetom u [od, do) (kod jednakih, raniji)."""
    kandidati = [p for p in procjene if od <= p.vrijeme < do]
    if not kandidati:
        return None
    return max(kandidati, key=lambda p: (round(p.intenzitet, 6), -p.vrijeme.timestamp()))


def najzeleniji_sat(procjene: list[ProcjenaSata], od: datetime) -> ProcjenaSata | None:
    """Sat sa najmanjim procijenjenim intenzitetom od `od` nadalje (kod jednakih, raniji)."""
    kandidati = [p for p in procjene if p.vrijeme >= pocetak_sata(od)]
    if not kandidati:
        return None
    return min(kandidati, key=lambda p: (round(p.intenzitet, 6), p.vrijeme))


def mala_razlika(intenzitet_sada: float, intenzitet_najbolji: float) -> bool:
    """Da li je najzeleniji sat manje od 10 % čistiji od „sada" (tada: „razlika je mala, nije vrijedno čekanja")."""
    if intenzitet_sada <= 0:
        return True
    return (intenzitet_sada - intenzitet_najbolji) / intenzitet_sada < PRAG_MALE_RAZLIKE


def co2_grama(kwh: float, intenzitet: float) -> float:
    """CO₂ za radnju: potrošnja (kWh) × intenzitet (g CO₂e/kWh) = grami CO₂e."""
    return kwh * intenzitet


def usteda_ako_se_saceka(kwh: float, intenzitet_sada: float, intenzitet_najbolji: float) -> float:
    """Koliko grama CO₂ se uštedi ako se radnja pomjeri u najzeleniji sat (0 ako je sada već najbolje)."""
    return max(0.0, co2_grama(kwh, intenzitet_sada) - co2_grama(kwh, intenzitet_najbolji))


def dan_perioda(zeleni: set[datetime], sada: datetime, tz: ZoneInfo):
    """Dan koji gledaju i kartica „Kad uključiti" i utičnica: dan prvog zelenog sata od tekućeg sata nadalje
    (danas dok ima zelenih sati, inače sjutra); bez zelenih sati – danas."""
    naredni = sorted(t for t in zeleni if t >= pocetak_sata(sada))
    return lokalni_dan(naredni[0] if naredni else sada, tz)


def intervali_lokalnih_sati(sati: set[int]) -> str:
    """{0,1,2,3,15,16} -> „00–04 h i 15–17 h" (uzastopni lokalni sati u danu)."""
    dijelovi, redom = [], sorted(sati)
    for h in redom:
        if dijelovi and dijelovi[-1][1] == h:
            dijelovi[-1][1] = h + 1
        else:
            dijelovi.append([h, h + 1])
    tekst = [f"{a:02d}–{b:02d} h" for a, b in dijelovi]
    return tekst[0] if len(tekst) == 1 else ", ".join(tekst[:-1]) + " i " + tekst[-1]


def _udjeli_grupa(sati: dict[datetime, dict[str, float]], faktori: dict[str, Faktor]) -> tuple[dict[str, float], float | None]:
    """Udio svake grupe izvora (%) u zbiru proizvodnje datih sati i intenzitet tog zbira."""
    zbir: dict[str, float] = defaultdict(float)
    for miks in sati.values():
        for izvor, mw in miks.items():
            zbir[izvor] += mw
    m = izracunaj_mjeru(zbir, faktori)
    if m is None or m.ukupno_mw <= 0:
        return {}, None
    udjeli = {g: 100 * sum(zbir.get(s, 0.0) for s in sifre if s in faktori and faktori[s].ukljucen and zbir.get(s, 0) > 0)
              / m.ukupno_mw for g, sifre in GRUPE_ZA_OBJASNJENJE.items()}
    return udjeli, m.intenzitet


def objasnjenje_razlike(izmjereni: dict[datetime, dict[str, float]], prljavi_h: set[int], cisti_h: set[int],
                        faktori: dict[str, Faktor], tz: ZoneInfo) -> str | None:
    """Rečenica zašto su najprljaviji sati prljaviji, iz IZMJERENE proizvodnje po izvorima (posljednjih 7 dana)
    u istim satima u danu (lokalno vrijeme). None kad podaci to jasno ne pokazuju (vidi PRAG_OBJASNJENJA_PP)."""
    if not prljavi_h or not cisti_h:
        return None
    u_prljavim = {t: m for t, m in izmjereni.items() if t.astimezone(tz).hour in prljavi_h}
    u_cistim = {t: m for t, m in izmjereni.items() if t.astimezone(tz).hour in cisti_h}
    if min(len(u_prljavim), len(u_cistim)) < NAJMANJE_SATI_ZA_OBJASNJENJE:
        return None
    (up, ip), (uc, ic) = _udjeli_grupa(u_prljavim, faktori), _udjeli_grupa(u_cistim, faktori)
    if ip is None or ic is None or ip < ic * (1 + PRAG_OBJASNJENJA_PP / 100):
        return None
    glavna = max(up, key=lambda g: up[g] - uc[g])
    if up[glavna] - uc[glavna] < PRAG_OBJASNJENJA_PP:
        return None
    tekst = (f"Po izmjerenoj proizvodnji u posljednjih 7 dana, u satima {intervali_lokalnih_sati(prljavi_h)} iz "
             f"{glavna} dolazi oko {up[glavna]:.0f} % struje, a u satima {intervali_lokalnih_sati(cisti_h)} oko "
             f"{uc[glavna]:.0f} %.")
    druga = max(uc, key=lambda g: uc[g] - up[g])
    if uc[druga] - up[druga] >= PRAG_DRUGOG_IZVORA_PP:
        tekst += f" U čistijim satima više struje dolazi iz {druga} ({up[druga]:.0f} % → {uc[druga]:.0f} %)."
    return tekst
