"""Procjena budućih sati na stvarnim podacima ENTSO-E (snimak iz baze 8. 12. 2026, testovi/podaci/).

Crna Gora: lignit radi stalno, a hidroelektrane se uključuju u vršnim satima (popodne i uveče),
pa je struja najčistija popodne/uveče, a najprljavija noću. Njemačka: sati sa najviše vjetra
su najčistiji. Srbija (snimak u 16:34 UTC): procjena za protekle sate je bila previsoka (više
hidroelektrana nego prosječno u prethodnoj sedmici), pa je usklađivanje spušta prema izmjerenom.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from app.referentni_podaci import ucitaj_emisione_faktore_iz_csv
from app.servisi.struja import (
    FAKTOR_NAJMANJE, FAKTOR_NAJVISE, NAJSTARIJI_ZA_USKLADJIVANJE, PROGNOZA, Faktor, dnevni_profil,
    faktor_uskladjivanja, najprljaviji_sat, najzeleniji_sat, prljavi_sati, procijeni_sate, serija_mjera, uskladi,
    zeleni_sati,
)
from app.vrijeme import zona

PODACI = Path(__file__).parent / "podaci"
FAKTORI = {f["izvor_energije"]: Faktor(f["g_co2_po_kwh"], f["ukljucen"], f["obnovljiv"])
           for f in ucitaj_emisione_faktore_iz_csv()}


def vrijeme(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def ucitaj(iso3):
    d = json.loads((PODACI / f"struja_{iso3}_2026-12-08.json").read_text(encoding="utf-8"))
    tz = zona(d["vremenska_zona"])
    proizvodnja = {vrijeme(k): v for k, v in d["proizvodnja"].items()}
    prognoza = {vrijeme(k): v for k, v in d["prognoza"].items()}
    serija = serija_mjera(proizvodnja, FAKTORI)
    profil = dnevni_profil({t: proizvodnja[t] for t in serija}, FAKTORI, tz)
    # sati prognoze za koje postoji i vjetar/sunce (danas); sjutrašnja prognoza vjetra i sunca još nije stigla
    procjene = procijeni_sate(sorted(prognoza), prognoza, profil, FAKTORI, tz, dozvoli_profil=False)
    return tz, vrijeme(d["sada"]), serija, procjene


def lokalni_sati(skup, tz):
    return sorted(t.astimezone(tz).hour for t in skup)


def test_crna_gora_stvarni_podaci_noc_je_prljavija_od_vecera():
    tz, _, serija, _ = ucitaj("MNE")
    po_satu = {}
    for t, m in serija.items():
        po_satu.setdefault(t.astimezone(tz).hour, []).append(m.intenzitet)
    noc = np.mean([v for h in range(1, 6) for v in po_satu[h]])
    vece = np.mean([v for h in range(16, 21) for v in po_satu[h]])
    assert noc > 380 and vece < 250


def test_crna_gora_zeleni_sati_su_popodne_i_uvece_ne_nocu():
    tz, sada, _, procjene = ucitaj("MNE")
    assert len(procjene) == 24 and all(p.metoda == PROGNOZA for p in procjene)
    zeleni = lokalni_sati(zeleni_sati(procjene, tz), tz)
    assert zeleni and all(14 <= h <= 21 for h in zeleni)
    najcistiji = min(procjene, key=lambda p: p.intenzitet)
    najprljaviji = max(procjene, key=lambda p: p.intenzitet)
    assert 14 <= najcistiji.vrijeme.astimezone(tz).hour <= 21
    assert 0 <= najprljaviji.vrijeme.astimezone(tz).hour <= 6
    # od 14:45 po lokalnom vremenu najzeleniji sat je u toku popodneva/večeri
    assert 15 <= najzeleniji_sat(procjene, sada).vrijeme.astimezone(tz).hour <= 21


def test_crna_gora_najprljaviji_sati_su_nocu_i_skoro_duplo_prljaviji():
    tz, _, _, procjene = ucitaj("MNE")
    prljavi = prljavi_sati(procjene, tz)
    assert prljavi and all(0 <= h <= 6 for h in lokalni_sati(prljavi, tz))
    assert not prljavi & zeleni_sati(procjene, tz)
    najgori = najprljaviji_sat(procjene, procjene[0].vrijeme, procjene[-1].vrijeme + (procjene[1].vrijeme - procjene[0].vrijeme))
    assert 0 <= najgori.vrijeme.astimezone(tz).hour <= 6
    # noću je CO₂ po kWh skoro duplo veći nego u zelenim satima
    po_vremenu = {p.vrijeme: p.intenzitet for p in procjene}
    zeleni = zeleni_sati(procjene, tz)
    odnos = np.mean([po_vremenu[t] for t in prljavi]) / np.mean([po_vremenu[t] for t in zeleni])
    assert 1.7 < odnos < 2.5


def test_njemacka_najcistiji_sati_su_oni_sa_najvise_vjetra():
    tz, _, _, procjene = ucitaj("DEU")
    udjeli = np.array([p.udio_vjetra_i_sunca for p in procjene])
    intenziteti = np.array([p.intenzitet for p in procjene])
    # više vjetra i sunca -> niži intenzitet (skoro savršena negativna veza)
    assert np.corrcoef(udjeli, intenziteti)[0, 1] < -0.95
    zeleni = zeleni_sati(procjene, tz)
    prag = np.percentile(udjeli, 70)
    assert zeleni and all(p.udio_vjetra_i_sunca >= prag for p in procjene if p.vrijeme in zeleni)
    assert len(procjene) == 24  # procjena za svaki sat današnjeg dana
    assert max(udjeli) > 55  # noć 7./8. 12. je bila vjetrovita


# ---------- usklađivanje sa posljednjim izmjerenim satima ----------

def faktor_za(iso3):
    """Faktor usklađivanja kao u ruti /api/moj-dan: procjena naše metode za nedavne izmjerene sate."""
    d = json.loads((PODACI / f"struja_{iso3}_2026-12-08.json").read_text(encoding="utf-8"))
    tz = zona(d["vremenska_zona"])
    sada = vrijeme(d["sada"])
    proizvodnja = {vrijeme(k): v for k, v in d["proizvodnja"].items()}
    prognoza = {vrijeme(k): v for k, v in d["prognoza"].items()}
    serija = serija_mjera(proizvodnja, FAKTORI)
    profil = dnevni_profil({t: proizvodnja[t] for t in serija}, FAKTORI, tz)
    nedavni = [t for t in serija if t >= sada - NAJSTARIJI_ZA_USKLADJIVANJE]
    procijenjeno = {p.vrijeme: p.intenzitet for p in procijeni_sate(nedavni, prognoza, profil, FAKTORI, tz)}
    izmjereno = {t: m.intenzitet for t, m in serija.items()}
    return faktor_uskladjivanja(izmjereno, procijenjeno, sada), izmjereno, procijenjeno, sada


def test_crna_gora_bez_uskladjivanja_jer_su_izmjereni_sati_stari():
    # ENTSO-E za Crnu Goru danas šalje nule unaprijed, pa je posljednji potpuni sat od prethodne večeri
    faktor, izmjereno, _, sada = faktor_za("MNE")
    assert sada - max(izmjereno) > timedelta(hours=12)
    assert faktor is None


def test_srbija_uskladjena_procjena_je_bliza_izmjerenom():
    faktor, izmjereno, procijenjeno, sada = faktor_za("SRB")
    assert faktor is not None and FAKTOR_NAJMANJE <= faktor <= FAKTOR_NAJVISE
    assert faktor < 0.95  # procjena je bila previsoka, pa se spušta
    zajednicki = sorted(t for t in procijenjeno if t in izmjereno)[-6:]
    assert len(zajednicki) == 6
    greska_prije = np.mean([abs(procijenjeno[t] - izmjereno[t]) for t in zajednicki])
    greska_posle = np.mean([abs(procijenjeno[t] * faktor - izmjereno[t]) for t in zajednicki])
    assert greska_posle < greska_prije
    # posljednji izmjereni sat je bliži usklađenoj procjeni nego neusklađenoj
    posljednji = max(zajednicki)
    assert abs(procijenjeno[posljednji] * faktor - izmjereno[posljednji]) < abs(procijenjeno[posljednji] - izmjereno[posljednji])


def test_srbija_uskladjivanje_ne_mijenja_zelene_ni_prljave_sate():
    faktor, _, _, sada = faktor_za("SRB")
    d = json.loads((PODACI / "struja_SRB_2026-12-08.json").read_text(encoding="utf-8"))
    tz = zona(d["vremenska_zona"])
    proizvodnja = {vrijeme(k): v for k, v in d["proizvodnja"].items()}
    prognoza = {vrijeme(k): v for k, v in d["prognoza"].items()}
    serija = serija_mjera(proizvodnja, FAKTORI)
    profil = dnevni_profil({t: proizvodnja[t] for t in serija}, FAKTORI, tz)
    danas = [t for t in prognoza if t.astimezone(tz).date() == sada.astimezone(tz).date()]
    procjene = procijeni_sate(danas, prognoza, profil, FAKTORI, tz)
    assert len(procjene) == 24
    uskladjene = uskladi(procjene, faktor)
    assert zeleni_sati(uskladjene, tz) == zeleni_sati(procjene, tz) != set()
    assert prljavi_sati(uskladjene, tz) == prljavi_sati(procjene, tz) != set()
