"""Probna skripta: šta stvarno stiže sa ENTSO-E za Crnu Goru, Srbiju i Njemačku.

Pokretanje (iz foldera backend, sa aktiviranim .venv):
    python skripte\\test_entsoe.py

Ispisuje jučerašnju proizvodnju po izvorima (MWh i udio), rezoluciju i
popunjenost, te da li postoje potrošnja i prognoze za danas/sjutra.
Ništa ne upisuje u bazu.
"""
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.preuzimanje import entsoe  # noqa: E402

# EIC kodovi oblasti (bidding zone / država)
OBLASTI = {
    "Crna Gora": "10YCS-CG-TSO---S",
    "Srbija": "10YCS-SERBIATSOV",
    "Njemačka": "10Y1001A1001A83F",
}
# Ako za Njemačku kao državu nema podataka, probamo zonu DE-LU
REZERVNE = {"Njemačka": "10Y1001A1001A82H"}


def ponoc_utc(dan: datetime) -> datetime:
    return datetime(dan.year, dan.month, dan.day, tzinfo=timezone.utc)


def opisi_proizvodnju(tacke: list[entsoe.Tacka], ocekivano_sati: int) -> None:
    mwh_po_izvoru: dict[str, float] = defaultdict(float)
    potrosnja_mwh: dict[str, float] = defaultdict(float)
    rezolucije = set()
    sati_sa_podacima = set()
    for t in tacke:
        mwh = t.mw * t.trajanje.total_seconds() / 3600
        rezolucije.add(int(t.trajanje.total_seconds() // 60))
        if t.potrosnja:
            potrosnja_mwh[t.izvor] += mwh
        else:
            mwh_po_izvoru[t.izvor] += mwh
            sati_sa_podacima.add(t.pocetak.replace(minute=0))

    ukupno = sum(mwh_po_izvoru.values())
    print(f"  rezolucija: {sorted(rezolucije)} min; sati sa podacima: {len(sati_sa_podacima)}/{ocekivano_sati}")
    print(f"  ukupna proizvodnja: {ukupno:,.0f} MWh")
    for izvor, mwh in sorted(mwh_po_izvoru.items(), key=lambda x: -x[1]):
        naziv = entsoe.VRSTE_IZVORA.get(izvor, izvor)
        udio = 100 * mwh / ukupno if ukupno else 0
        print(f"    {izvor} {naziv:<30} {mwh:>12,.0f} MWh  {udio:5.1f} %")
    for izvor, mwh in potrosnja_mwh.items():
        print(f"    (potrošnja) {izvor} {entsoe.VRSTE_IZVORA.get(izvor, izvor)}: {mwh:,.0f} MWh")


def probaj(naziv: str, funkcija, *argumenti) -> list[entsoe.Tacka] | None:
    try:
        tacke = funkcija(*argumenti)
        print(f"  {naziv}: DA ({len(tacke)} tačaka)")
        return tacke
    except entsoe.GreskaEntsoe as e:
        print(f"  {naziv}: NEMA ({e})")
        return None


def main() -> None:
    sada = datetime.now(timezone.utc)
    danas = ponoc_utc(sada)
    juce = danas - timedelta(days=1)
    prekosjutra = danas + timedelta(days=2)
    print(f"Jučerašnji dan (UTC): {juce:%Y-%m-%d}\n")

    for drzava, eic in OBLASTI.items():
        print(f"=== {drzava} ({eic}) ===")
        try:
            tacke = entsoe.preuzmi_proizvodnju(eic, juce, danas)
        except entsoe.GreskaEntsoe as e:
            print(f"  proizvodnja: NEMA ({e})")
            tacke = None
            if drzava in REZERVNE:
                eic = REZERVNE[drzava]
                print(f"  probam rezervni kod {eic}")
                tacke = probaj("proizvodnja", entsoe.preuzmi_proizvodnju, eic, juce, danas)
        if tacke:
            opisi_proizvodnju(tacke, 24)

        # Najnoviji podatak o proizvodnji (koliko kasni)
        danasnje = probaj("proizvodnja danas", entsoe.preuzmi_proizvodnju, eic, danas, sada)
        if danasnje:
            najnovije = max(t.pocetak + t.trajanje for t in danasnje)
            kasnjenje = (sada - najnovije).total_seconds() / 3600
            print(f"    posljednji podatak do {najnovije:%H:%M} UTC (kašnjenje ~{kasnjenje:.1f} h)")

        probaj("stvarna potrošnja juče", entsoe.preuzmi_potrosnju, eic, juce, danas)
        probaj("prognoza potrošnje danas+sjutra", entsoe.preuzmi_potrosnju, eic, danas, prekosjutra, True)
        prognoza = probaj("prognoza vjetra i sunca danas+sjutra", entsoe.preuzmi_prognozu_vjetra_i_sunca, eic, danas, prekosjutra)
        if prognoza:
            izvori = sorted({entsoe.VRSTE_IZVORA.get(t.izvor, t.izvor) for t in prognoza})
            do = max(t.pocetak + t.trajanje for t in prognoza)
            print(f"    izvori u prognozi: {', '.join(izvori)}; prognoza do {do:%Y-%m-%d %H:%M} UTC")
        print()


if __name__ == "__main__":
    main()
