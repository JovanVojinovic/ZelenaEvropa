"""Probne činjenice za testove zagonetke: prave države, statusi, susjedi i glavni gradovi iz data/,
a vrijednosti pokazatelja i struje uživo su IZMIŠLJENE (samo za testove, nikad u aplikaciji)."""
import csv
import random
from datetime import datetime, timedelta, timezone

from app.config import PUTANJA_DATA
from app.servisi.poredjenje import rangiraj
from app.servisi.vremenska_masina import vremenska_masina
from app.servisi.zagonetka import (
    GRUPE_IZVORA, Cinjenice, PodaciPokazatelja, PodaciUzivo, SatStruje, StrujaDrzave,
)

POKAZATELJI = {  # kod: (jedinica, vece_je_bolje, raspon)
    "co2_po_stanovniku": ("t", False, (1.0, 15.0)),
    "udio_oie_u_bruto_potrosnji": ("%", True, (5.0, 80.0)),
    "otpad_po_stanovniku": ("kg", False, (250.0, 800.0)),
    "izlozenost_pm25": ("µg/m³", False, (4.0, 30.0)),
}
# Kao u stvarnim podacima: Turska nema udio OIE (Eurostat), UK nema Eurostat pokazatelje
BEZ_PODATKA = {("TUR", "udio_oie_u_bruto_potrosnji"), ("GBR", "udio_oie_u_bruto_potrosnji"),
               ("GBR", "otpad_po_stanovniku")}
STATUSI_PUTA = ["ispunila", "na_putu", "blizu_cilja", "kasni", "kasni", "kasni", "nazaduje", "nema_cilja"]
SADA = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)


def _csv(naziv):
    with open(PUTANJA_DATA / naziv, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def drzave_iz_csv():
    return _csv("drzave.csv")


def napravi_cinjenice(seme: int = 1, sa_uzivo: bool = True) -> Cinjenice:
    rng = random.Random(seme)
    drzave = drzave_iz_csv()
    iso3 = sorted(d["iso3"] for d in drzave)
    susjedi = {i: set() for i in iso3}
    for r in _csv("susjedi.csv"):
        susjedi[r["iso3"]].add(r["susjed"])
    clanice = [d["iso3"] for d in drzave if d["status"] == "clanica_eu"]

    pokazatelji = {}
    for kod, (jedinica, vece, (od, do)) in POKAZATELJI.items():
        serije = {}
        for i in iso3:
            if (i, kod) in BEZ_PODATKA:
                continue
            v = rng.uniform(od, do)
            nagib = rng.uniform(-0.04, 0.04) * (do - od)
            serije[i] = [(g, round(max(0.5, v + nagib * (g - 2023) + rng.uniform(-0.01, 0.01) * (do - od)), 2))
                         for g in range(2008, 2024)]
        vrijednosti = {i: s[-1] for i, s in serije.items()}
        eu = round(sum(vrijednosti[i][1] for i in clanice if i in vrijednosti) / len(clanice), 2)
        pokazatelji[kod] = PodaciPokazatelja(
            kod=kod, jedinica=jedinica, vece_je_bolje=vece, vrijednosti=vrijednosti,
            rangovi=rangiraj({i: v for i, (_, v) in vrijednosti.items()}, vece), eu=(2023, eu), serije=serije,
            vremeplov={i: vremenska_masina(serije, i, vece) for i in iso3},
        )

    put = {i: rng.choice(STATUSI_PUTA) for i in iso3}
    put["TUR"] = "nema_podatka"
    koordinate = {r["iso3"]: (float(r["lat"]), float(r["lon"])) for r in _csv("gradovi.csv") if r["glavni_grad"] == "da"}
    c = Cinjenice(
        drzave=iso3, nazivi={d["iso3"]: d["naziv"] for d in drzave}, statusi={d["iso3"]: d["status"] for d in drzave},
        susjedi=susjedi, pokazatelji=pokazatelji, put=put,
        put_detalj={i: (30.0, 2023, 40.0) for i in iso3}, koordinate=koordinate,
    )
    if sa_uzivo:
        c.uzivo = napravi_uzivo(rng, [d["iso3"] for d in drzave if not d["razlog_bez_struje"]], clanice)
    return c


def napravi_uzivo(rng, sa_strujom, clanice, sati=48) -> PodaciUzivo:
    """Struja po satu: svaka država ima svoj stabilan miks (uz mali šum), pa uslovi uživo često važe."""
    drzave = {}
    for i in sa_strujom:
        osnova = {g: rng.uniform(0, 1) ** 2 for g in GRUPE_IZVORA}
        if rng.random() < 0.5:
            osnova["ugalj"] = 0.0
        if rng.random() < 0.6:
            osnova["nuklearna"] = 0.0
        kasni = rng.choice([0, 0, 0, 5, 15])  # neke države kasne (kao Crna Gora)
        posljednji = SADA - timedelta(hours=kasni)
        po_satu = {}
        for h in range(sati):
            vrijeme = posljednji - timedelta(hours=h)
            miks = {g: max(0.0, x * rng.uniform(0.9, 1.1)) for g, x in osnova.items()}
            ukupno = sum(miks.values()) or 1.0
            udjeli = {g: 100 * x / ukupno for g, x in miks.items()}
            oie = udjeli["vjetar"] + udjeli["hidro"] + udjeli["sunce"] + udjeli["biomasa"]
            intenzitet = (udjeli["ugalj"] * 8.2 + udjeli["gas"] * 4.9 + udjeli["biomasa"] * 2.3
                          + (udjeli["vjetar"] + udjeli["nuklearna"]) * 0.12 + udjeli["hidro"] * 0.24 + udjeli["sunce"] * 0.48)
            po_satu[vrijeme] = SatStruje(intenzitet=intenzitet, udio_oie=oie, udjeli=udjeli)
        m = po_satu[posljednji]
        drzave[i] = StrujaDrzave(sati=po_satu, posljednji=posljednji, mapa_intenzitet=m.intenzitet, mapa_oie=m.udio_oie)
    eu_po_satu = {}
    for h in range(sati):
        vrijeme = SADA - timedelta(hours=h)
        lista = [drzave[i].sati[vrijeme] for i in clanice if i in drzave and vrijeme in drzave[i].sati]
        if len(lista) >= 15:
            eu_po_satu[vrijeme] = (sum(x.intenzitet for x in lista) / len(lista), sum(x.udio_oie for x in lista) / len(lista))
    return PodaciUzivo(drzave=drzave, eu_po_satu=eu_po_satu, eu_mapa=eu_po_satu[max(eu_po_satu)])
