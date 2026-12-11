"""Provjera boja iz frontend/src/index.css: kontrast (WCAG) i razlikovanje za daltoniste.

Pokretanje (iz korijena repozitorijuma):  python backend\\skripte\\provjeri_boje.py

Boje se čitaju direktno iz index.css (svijetla i tamna tema), pa rezultat uvijek odgovara kodu.

- Kontrast po WCAG 2.1: tekst bar 4,5:1 prema pozadini, oblici (stubići, pločice) bar 3:1.
- Razlika boja: ΔE u prostoru OKLab (× 100). Daltonizam se simulira matricama
  Machado, Oliveira i Fernandes (2009), potpuna jačina, za deuteranopiju, protanopiju i tritanopiju.
  Cilj: bar 8 za daltoniste i bar 15 za normalan vid (isti ciljevi kao u docs/dizajn/izmjene-dizajna.md).
- Mapa sa izabranom državom: ostale države imaju neprozirnost IZBLIJEDJELO iz Mapa.jsx (0,9) preko boje mora;
  te boje se provjeravaju istim ciljevima, s tim da je ΔE ispod 15 za normalan vid samo upozorenje.

Skripta ništa ne mijenja, samo ispisuje tabelu; izlazni kod je 1 ako neka provjera ne prođe.
"""
from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

KORIJEN = Path(__file__).resolve().parents[2]
CSS = KORIJEN / "frontend" / "src" / "index.css"
MAPA_JSX = KORIJEN / "frontend" / "src" / "komponente" / "Mapa.jsx"

# Machado et al. 2009, jačina 1.0 (linearni RGB)
MATRICE = {
    "deuteranopija": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protanopija": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "tritanopija": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}

CILJ_NORMALAN = 15.0
CILJ_DALTONIZAM = 8.0

# Grupe boja koje se moraju međusobno razlikovati (svaki par)
GRUPE = {
    "Mapa: 5 koraka prema prosjeku EU": ["--mapa-k1", "--mapa-k2", "--mapa-k3", "--mapa-k4", "--mapa-k5"],
    "Mapa: statusi „Put do 2030“": ["--mapa-k1", "--mapa-k2", "--mapa-blizu", "--mapa-k4", "--mapa-k5", "--mapa-k3"],
    "Grafik struje: čisti / ostali / prljavi sati": ["--podatak-bolje", "--sati-ostali", "--podatak-losije"],
    "Grafik vazduha sa stanicom: uobičajen dan / današnja mjerenja": ["--serija-1", "--vazduh-mjerenje"],
}

# (opis, boja, pozadina, najmanji kontrast)
KONTRAST = [
    ("tekst „bolje“ na kartici", "--tekst-bolje", "--surface", 4.5),
    ("tekst „bolje“ na podkartici", "--tekst-bolje", "--surface-2", 4.5),
    ("tekst „bolje“ na zelenom čipu", "--tekst-bolje", "--bolje-soft", 4.5),
    ("tekst „lošije“ na kartici", "--tekst-losije", "--surface", 4.5),
    ("tekst „lošije“ na podkartici", "--tekst-losije", "--surface-2", 4.5),
    ("tekst „lošije“ na crvenom čipu", "--tekst-losije", "--losije-soft", 4.5),
    ("tekst „lošije“ na zelenoj kartici", "--tekst-losije", "--bolje-soft", 4.5),
    ("običan tekst na zelenoj kartici", "--text", "--bolje-soft", 4.5),
    ("status mape „bolje“ (tekst)", "--status-bolje-tekst", "--status-bolje-soft", 4.5),
    ("status mape „lošije“ (tekst)", "--status-losije-tekst", "--status-losije-soft", 4.5),
    ("stubić „čisti sat“", "--podatak-bolje", "--surface", 3.0),
    ("stubić „prljavi sat“", "--podatak-losije", "--surface", 3.0),
    ("stubić „ostali sat“", "--sati-ostali", "--surface", 3.0),
    ("stubić „čisti sat“ u sjenci prošlih sati", "--podatak-bolje", "--grafik-proslo", 3.0),
    ("stubić „prljavi sat“ u sjenci prošlih sati", "--podatak-losije", "--grafik-proslo", 3.0),
    ("stubić „ostali sat“ u sjenci prošlih sati", "--sati-ostali", "--grafik-proslo", 3.0),
    ("linija „sada“ na kartici", "--grafik-sada", "--surface", 3.0),
    ("linija „sada“ u sjenci prošlih sati", "--grafik-sada", "--grafik-proslo", 3.0),
    # Grafik vazduha sa stanicom (Moj dan): linija = uobičajen dan, tačke = današnja mjerenja (i u sjenci prošlih sati)
    ("vazduh: linija uobičajenog dana", "--serija-1", "--surface", 3.0),
    ("vazduh: linija uobičajenog dana u sjenci prošlih sati", "--serija-1", "--grafik-proslo", 3.0),
    ("vazduh: tačka današnjeg mjerenja", "--vazduh-mjerenje", "--surface", 3.0),
    ("vazduh: tačka današnjeg mjerenja u sjenci prošlih sati", "--vazduh-mjerenje", "--grafik-proslo", 3.0),
    # Skala sitnih čestica (PM2.5) u panelu: okvir ima pozadinu --surface-2
    ("skala PM2.5: tačka „bolje“", "--skala-bolje", "--surface-2", 3.0),
    ("skala PM2.5: tačka „lošije“", "--skala-losije", "--surface-2", 3.0),
    ("skala PM2.5: tačka „blizu prosjeka“", "--text", "--surface-2", 3.0),
    ("skala PM2.5: crtice 5 i 10", "--skala-crtica", "--surface-2", 3.0),
    ("skala PM2.5: isprekidana linija prosjeka EU", "--text", "--surface-2", 3.0),
    ("skala PM2.5: linija prosjeka EU preko ispune", "--text", "--skala-ispuna", 3.0),
    ("skala PM2.5: ispuna naspram prazne trake", "--skala-ispuna", "--skala-traka", 1.5),
    ("skala PM2.5: brojevi 0, 5 i 10", "--text-muted", "--surface-2", 4.5),
    # Moj dan (G1): izabrana kartica-sažetak ima pozadinu --accent-soft
    ("Moj dan: „bolje“ na izabranoj kartici", "--tekst-bolje", "--accent-soft", 4.5),
    ("Moj dan: „lošije“ na izabranoj kartici", "--tekst-losije", "--accent-soft", 4.5),
    ("Moj dan: sporedni tekst na izabranoj kartici", "--text-muted", "--accent-soft", 4.5),
    ("Moj dan: okvir izabrane kartice", "--accent", "--bg", 3.0),
    # Zagonetka (korak 7): tačno/netačno nije samo boja (ikonica + riječ); ovdje su listići, brojke i male mape
    # Listići: pun = ispunjen, izgubljen = prazan obris (razlika u obliku i ispuni, ista boja akcenta)
    ("Zagonetka: list (ispuna i obris) na kartici", "--accent", "--surface", 3.0),
    ("Zagonetka: obris izgubljenog lista na podkartici", "--accent", "--surface-2", 3.0),
    ("Zagonetka: obris lista u traci na mapi (pozadina stranice)", "--accent", "--bg", 3.0),
    ("Zagonetka: broj „Odgovara“", "--accent", "--accent-soft", 4.5),
    ("Zagonetka: tekst na „Odgovara“ i tačnom pokušaju", "--text", "--accent-soft", 4.5),
    ("Zagonetka: broj traga", "--accent", "--surface", 4.5),
    ("Zagonetka: sporedni tekst na pozadini traga", "--text-muted", "--surface-2", 4.5),
    ("Zagonetka: traka raspodjele", "--text-muted", "--surface-2", 3.0),
    ("Zagonetka: rješenje i kolekcija na maloj mapi", "--accent", "--mapa-neutralno", 3.0),
    ("Zagonetka: ostale države na maloj mapi (prema moru)", "--mapa-neutralno", "--mapa-more", 1.2),
    # Zagonetka na mapi: kartica (računar), pilula i donji list (telefon); kartica je --surface, redovi --surface-2
    ("Kartica zagonetke: kratki trag u redu", "--text", "--surface-2", 4.5),
    ("Kartica zagonetke: ikonica vrste traga u redu", "--text-muted", "--surface-2", 3.0),
    ("Kartica zagonetke: najnoviji trag (tekst)", "--text", "--accent-soft", 4.5),
    ("Kartica zagonetke: najnoviji trag (ivica)", "--accent", "--accent-soft", 3.0),
    ("Kartica zagonetke: ikonica najnovijeg traga", "--text-muted", "--accent-soft", 3.0),
    ("Kartica zagonetke: broj najnovijeg traga u krugu", "--na-akcentu", "--accent", 4.5),
    ("Kartica zagonetke: broj traga u krugu", "--text", "--border", 4.5),
    ("Kartica zagonetke: zaključan trag (tekst, katanac)", "--text-muted", "--surface", 4.5),
    ("Kartica zagonetke: isprekidana ivica zaključanog", "--ivica-jaca", "--surface", 2.0),
    ("Kartica zagonetke: okvir kartice i pilule prema mapi", "--ivica-jaca", "--mapa-more", 1.5),
    ("Kartica zagonetke: „Traži na sajtu →“ u otvorenom redu", "--accent", "--surface-2", 4.5),
    ("Kartica zagonetke: tekst pilule", "--text", "--surface", 4.5),
    ("Kartica zagonetke: pokušaj (strelica, km)", "--text-muted", "--surface", 4.5),
]


def ucitaj_teme(css: str) -> dict[str, dict[str, str]]:
    """Vrati {"svijetla": {ime: #hex}, "tamna": {...}}; tamna nasljeđuje ono što ne mijenja."""
    def blok(selektor: str) -> str:
        m = re.search(re.escape(selektor) + r"\s*\{(.*?)\n\}", css, re.S)
        if not m:
            raise SystemExit(f"Nije pronađen blok {selektor} u {CSS}")
        return m.group(1)

    def boje(tekst: str) -> dict[str, str]:
        return {m.group(1): m.group(2).lower() for m in re.finditer(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})\b", tekst)}

    svijetla = boje(blok(":root[data-theme='light']"))
    tamna = {**svijetla, **boje(blok(":root[data-theme='dark']"))}
    return {"svijetla": svijetla, "tamna": tamna}


def u_linearno(hex_boja: str) -> tuple[float, float, float]:
    kanali = [int(hex_boja[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in kanali)


def simuliraj(lin, matrica):
    return tuple(min(1.0, max(0.0, sum(m * c for m, c in zip(red, lin)))) for red in matrica)


def oklab(lin):
    r, g, b = lin
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l_ + 0.7936617850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def delta_e(a: str, b: str, vid: str | None = None) -> float:
    la, lb = u_linearno(a), u_linearno(b)
    if vid:
        la, lb = simuliraj(la, MATRICE[vid]), simuliraj(lb, MATRICE[vid])
    return sum((x - y) ** 2 for x, y in zip(oklab(la), oklab(lb))) ** 0.5 * 100


def kontrast(a: str, b: str) -> float:
    def svjetlina(h):
        r, g, bl = u_linearno(h)
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    la, lb = sorted((svjetlina(a), svjetlina(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def izblijedjelo() -> float | None:
    """Neprozirnost ostalih država kad je jedna izabrana (IZBLIJEDJELO u Mapa.jsx), ili None."""
    m = re.search(r"const IZBLIJEDJELO = ([0-9.]+)", MAPA_JSX.read_text(encoding="utf-8"))
    return float(m.group(1)) if m else None


def pomijesaj(boja: str, pozadina: str, alfa: float) -> str:
    """Boja sa neprozirnošću `alfa` preko pozadine (kao SVG: miješanje u sRGB)."""
    kanali = [round(alfa * int(boja[i:i + 2], 16) + (1 - alfa) * int(pozadina[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{k:02x}" for k in kanali)


def main() -> int:
    # Windows konzola (cp1252) ne zna za Δ, ≥ i naša slova
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    teme = ucitaj_teme(CSS.read_text(encoding="utf-8"))
    alfa = izblijedjelo()
    sve_u_redu = True
    for tema, boje_teme in teme.items():
        print(f"\n=== Tema: {tema}")
        grupe = [(naziv, imena, boje_teme) for naziv, imena in GRUPE.items()]
        # Mapa sa izabranom državom: ostale države su malo izblijeđene preko boje mora (jedini izuzetak od pravila)
        if alfa is not None and "--mapa-more" in boje_teme:
            blijede = {ime: pomijesaj(h, boje_teme["--mapa-more"], alfa) for ime, h in boje_teme.items()}
            grupe += [(f"{naziv} – ostale države pri izboru (neprozirnost {alfa:g})", imena, blijede)
                      for naziv, imena in GRUPE.items() if naziv.startswith("Mapa")]
        for naziv, imena, boje in grupe:
            # Izblijeđene države: za daltoniste cilj 8 je obavezan; za normalan vid je ispod 15 samo upozorenje
            # (svako vidljivo blijeđenje spusti dva para na ~14,2–15,0; odluka tima, docs/napredak.md)
            izblijedjene = "pri izboru" in naziv
            nedostaju = [i for i in imena if i not in boje]
            if nedostaju:
                print(f"  {naziv}: nema promjenljivih {nedostaju}")
                sve_u_redu = False
                continue
            print(f"  {naziv}")
            for vid, cilj in [(None, CILJ_NORMALAN), *((v, CILJ_DALTONIZAM) for v in MATRICE)]:
                parovi = [(delta_e(boje[a], boje[b], vid), a, b) for a, b in itertools.combinations(imena, 2)]
                d, a, b = min(parovi)
                ok = d >= cilj
                upozorenje = not ok and izblijedjene and vid is None
                if not upozorenje:
                    sve_u_redu &= ok
                stanje = "u redu" if ok else ("UPOZORENJE (izuzetak, vidi napredak.md)" if upozorenje else "NE PROLAZI")
                print(f"    {vid or 'normalan vid':14} najmanja ΔE {d:5.1f} ({a} / {b})  cilj ≥ {cilj:g}  {stanje}")
        boje = boje_teme
        print("  Kontrast (WCAG)")
        for opis, fg, bg, minimum in KONTRAST:
            if fg not in boje or bg not in boje:
                print(f"    {opis}: nema {fg} ili {bg}")
                sve_u_redu = False
                continue
            k = kontrast(boje[fg], boje[bg])
            ok = k >= minimum
            sve_u_redu &= ok
            print(f"    {opis:36} {boje[fg]} na {boje[bg]}  {k:4.1f}:1  cilj ≥ {minimum:g}  {'u redu' if ok else 'NE PROLAZI'}")
    print("\nSve provjere prolaze." if sve_u_redu else "\nNeke provjere NE PROLAZE.")
    return 0 if sve_u_redu else 1


if __name__ == "__main__":
    sys.exit(main())
