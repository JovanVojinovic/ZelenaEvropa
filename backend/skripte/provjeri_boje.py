"""Provjera boja iz frontend/src/index.css: kontrast (WCAG) i razlikovanje za daltoniste.

Pokretanje (iz korijena repozitorijuma):  python backend\\skripte\\provjeri_boje.py

Boje se čitaju direktno iz index.css (svijetla i tamna tema), pa rezultat uvijek odgovara kodu.

- Kontrast po WCAG 2.1: tekst bar 4,5:1 prema pozadini, oblici (stubići, pločice) bar 3:1.
- Razlika boja: ΔE u prostoru OKLab (× 100). Daltonizam se simulira matricama
  Machado, Oliveira i Fernandes (2009), potpuna jačina, za deuteranopiju, protanopiju i tritanopiju.
  Cilj: bar 8 za daltoniste i bar 15 za normalan vid (isti ciljevi kao u docs/dizajn/izmjene-dizajna.md).

Skripta ništa ne mijenja, samo ispisuje tabelu; izlazni kod je 1 ako neka provjera ne prođe.
"""
from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

KORIJEN = Path(__file__).resolve().parents[2]
CSS = KORIJEN / "frontend" / "src" / "index.css"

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


def main() -> int:
    # Windows konzola (cp1252) ne zna za Δ, ≥ i naša slova
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    teme =ucitaj_teme(CSS.read_text(encoding="utf-8"))
    sve_u_redu = True
    for tema, boje in teme.items():
        print(f"\n=== Tema: {tema}")
        for naziv, imena in GRUPE.items():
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
                sve_u_redu &= ok
                print(f"    {vid or 'normalan vid':14} najmanja ΔE {d:5.1f} ({a} / {b})  cilj ≥ {cilj:g}  {'u redu' if ok else 'NE PROLAZI'}")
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
