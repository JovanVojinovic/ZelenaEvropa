"""Provjera EIC kodova: šta ENTSO-E vraća za svaku državu iz data/drzave.csv.

Pokretanje (iz foldera backend, sa aktiviranim .venv):
    python skripte\\provjeri_eic.py

Za svaku državu sa EIC kodom: jučerašnja stvarna proizvodnja po izvorima (broj sati, izvori,
kašnjenje posljednjeg podatka), prognoza potrošnje i prognoza vjetra i sunca za danas i sjutra.
Ništa ne upisuje u bazu.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.preuzimanje import entsoe  # noqa: E402
from app.referentni_podaci import ucitaj_drzave_iz_csv  # noqa: E402


def provjeri(drzava: dict) -> str:
    sada = datetime.now(timezone.utc)
    danas = sada.replace(hour=0, minute=0, second=0, microsecond=0)
    juce = danas - timedelta(days=1)
    prekosjutra = danas + timedelta(days=2)
    eic = drzava["eic"]
    redovi = [f"=== {drzava['naziv']} ({drzava['iso3']}, {eic})"]

    try:
        tacke = [t for t in entsoe.preuzmi_proizvodnju(eic, juce, sada) if not t.potrosnja]
        sati_juce = {t.pocetak.replace(minute=0) for t in tacke if t.pocetak < danas}
        izvori = sorted({entsoe.VRSTE_IZVORA.get(t.izvor, t.izvor) for t in tacke})
        najnovije = max(t.pocetak + t.trajanje for t in tacke)
        kasni = (sada - najnovije).total_seconds() / 3600
        rez = sorted({int(t.trajanje.total_seconds() // 60) for t in tacke})
        redovi.append(f"  proizvodnja: DA, juče {len(sati_juce)}/24 sati, rezolucija {rez} min, "
                      f"kašnjenje ~{kasni:.1f} h")
        redovi.append(f"  izvori ({len(izvori)}): {', '.join(izvori)}")
    except (entsoe.GreskaEntsoe, ValueError) as e:
        redovi.append(f"  proizvodnja: NEMA ({e})")

    try:
        p = entsoe.preuzmi_potrosnju(eic, danas, prekosjutra, prognoza=True)
        do = max(t.pocetak + t.trajanje for t in p)
        redovi.append(f"  prognoza potrošnje: DA, do {do:%Y-%m-%d %H:%M} UTC")
    except (entsoe.GreskaEntsoe, ValueError) as e:
        redovi.append(f"  prognoza potrošnje: NEMA ({e})")

    try:
        p = entsoe.preuzmi_prognozu_vjetra_i_sunca(eic, danas, prekosjutra)
        do = max(t.pocetak + t.trajanje for t in p)
        izvori = sorted({entsoe.VRSTE_IZVORA.get(t.izvor, t.izvor) for t in p})
        redovi.append(f"  prognoza vjetra i sunca: DA ({', '.join(izvori)}), do {do:%Y-%m-%d %H:%M} UTC")
    except (entsoe.GreskaEntsoe, ValueError) as e:
        redovi.append(f"  prognoza vjetra i sunca: NEMA ({e})")
    return "\n".join(redovi)


def main() -> None:
    drzave = ucitaj_drzave_iz_csv()
    bez_eic = [d["naziv"] for d in drzave if not d["eic"]]
    if bez_eic:
        print("Bez EIC koda:", ", ".join(bez_eic), "\n")
    with ThreadPoolExecutor(max_workers=6) as izvrsilac:
        for tekst in izvrsilac.map(provjeri, [d for d in drzave if d["eic"]]):
            print(tekst)


if __name__ == "__main__":
    main()
