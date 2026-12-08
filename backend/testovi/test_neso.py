"""Velika Britanija (NESO Carbon Intensity API): pola sata -> sat, gorivo -> naš emisioni faktor, bez uvoza,
procjena iz prognoze miksa i osvježavanje (bez mreže: NESO se zamjenjuje probnim funkcijama)."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Drzava, StrujaPrognoza, StrujaProizvodnja
from app.preuzimanje import neso
from app.servisi.struja import (
    MIKS, PREFIKS_MIKSA, PROGNOZA, POTROSNJA, Faktor, dnevni_profil, izracunaj_mjeru, procijeni_sate,
    u_satne_prosjeke,
)

UTC = timezone.utc
LONDON = ZoneInfo("Europe/London")
FAKTORI = {
    "B01": Faktor(230, True, True), "B04": Faktor(490, True, False), "B05": Faktor(820, True, False),
    "B11": Faktor(24, True, True), "B14": Faktor(12, True, False), "B16": Faktor(48, True, True),
    "B18": Faktor(12, True, True), "B19": Faktor(11, True, True), "B20": Faktor(700, True, False),
}


def period(od, do, **udjeli):
    return {"from": od, "to": do, "generationmix": [{"fuel": g, "perc": p} for g, p in udjeli.items()]}


def test_dvije_polovine_sata_daju_prosjek_sata_bez_uvoza():
    periodi = [
        period("2026-12-08T10:00Z", "2026-12-08T10:30Z", gas=40, wind=40, imports=20),
        period("2026-12-08T10:30Z", "2026-12-08T11:00Z", gas=50, wind=30, imports=20),
    ]
    sati = u_satne_prosjeke(neso.u_tacke(periodi))
    sat = datetime(2026, 12, 8, 10, tzinfo=UTC)
    assert sati == {("B04", sat): pytest.approx(45), ("B18", sat): pytest.approx(35)}  # uvoz izostavljen


def test_sat_sa_samo_jednom_polovinom_se_preskace():
    periodi = [period("2026-12-08T09:30Z", "2026-12-08T10:00Z", gas=50, wind=50),
               period("2026-12-08T10:00Z", "2026-12-08T10:30Z", gas=50, wind=50),
               period("2026-12-08T10:30Z", "2026-12-08T11:00Z", gas=50, wind=50)]
    sati = {t for _, t in u_satne_prosjeke(neso.u_tacke(periodi))}
    assert sati == {datetime(2026, 12, 8, 10, tzinfo=UTC)}


def test_sva_goriva_imaju_nas_emisioni_faktor():
    assert set(neso.GORIVO_U_SIFRU) == {"biomass", "coal", "gas", "nuclear", "hydro", "solar", "wind", "other"}
    from app.referentni_podaci import ucitaj_emisione_faktore_iz_csv
    faktori = {f["izvor_energije"]: f for f in ucitaj_emisione_faktore_iz_csv()}
    for sifra in neso.GORIVO_U_SIFRU.values():
        assert faktori[sifra]["ukljucen"] and faktori[sifra]["g_co2_po_kwh"] is not None


def test_intenzitet_racunamo_nasim_faktorima_bez_uvoza():
    # 50 % gas, 40 % vjetar, 10 % uvoz -> uvoz ne ulazi: (50·490 + 40·12) / 90 = 277,6 g/kWh
    periodi = [period("2026-12-08T10:00Z", "2026-12-08T10:30Z", gas=50, wind=40, imports=10),
               period("2026-12-08T10:30Z", "2026-12-08T11:00Z", gas=50, wind=40, imports=10)]
    miks = {izvor: v for (izvor, _), v in u_satne_prosjeke(neso.u_tacke(periodi)).items()}
    m = izracunaj_mjeru(miks, FAKTORI)
    assert m.intenzitet == pytest.approx((50 * 490 + 40 * 12) / 90)
    assert m.udio_oie == pytest.approx(100 * 40 / 90)


def test_iz_regionalnog_odgovora_uzima_se_samo_velika_britanija():
    podaci = [{"from": "2026-12-08T10:00Z", "to": "2026-12-08T10:30Z", "regions": [
        {"regionid": 1, "shortname": "North Scotland", "generationmix": [{"fuel": "wind", "perc": 90}]},
        {"regionid": 18, "shortname": "GB", "generationmix": [{"fuel": "gas", "perc": 60}, {"fuel": "wind", "perc": 40}]},
    ]}]
    periodi = neso.periodi_regiona(podaci)
    assert periodi == [{"from": "2026-12-08T10:00Z", "to": "2026-12-08T10:30Z",
                        "generationmix": [{"fuel": "gas", "perc": 60}, {"fuel": "wind", "perc": 40}]}]


# ---------- procjena iz prognoze miksa ----------

def test_procjena_iz_prognoze_miksa():
    sat = datetime(2026, 12, 8, 18, tzinfo=UTC)
    prognoza = {sat: {PREFIKS_MIKSA + "B04": 60, PREFIKS_MIKSA + "B18": 30, PREFIKS_MIKSA + "B14": 10}}
    profil = dnevni_profil({sat - timedelta(days=1): {"B04": 50, "B18": 50}}, FAKTORI, LONDON)
    [p] = procijeni_sate([sat], prognoza, profil, FAKTORI, LONDON)
    assert p.metoda == MIKS
    assert p.intenzitet == pytest.approx((60 * 490 + 30 * 12 + 10 * 12) / 100)
    assert p.udio_vjetra_i_sunca == pytest.approx(30)


def test_bez_prognoze_miksa_ostaje_postojeca_metoda():
    sat = datetime(2026, 12, 8, 18, tzinfo=UTC)
    profil = dnevni_profil({sat - timedelta(days=1): {"B04": 50, "B19": 50}}, FAKTORI, LONDON)
    prognoza = {sat: {POTROSNJA: 100, "vjetar_kopno": 50}}
    [p] = procijeni_sate([sat], prognoza, profil, FAKTORI, LONDON)
    assert p.metoda == PROGNOZA


# ---------- osvježavanje ----------

SADA = datetime(2026, 12, 8, 14, 5, tzinfo=UTC)


@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    zajednicko = dict(iso2="XX", eurostat="XX", worldbank="XXX", owid="XXX", ne_a3="XXX", status="van_eu")
    with Sesija() as s:
        s.add(Drzava(iso3="GBR", naziv="Ujedinjeno Kraljevstvo", eic="10YGB----------A", izvor_struje="neso",
                     **zajednicko))
        s.add(Drzava(iso3="MNE", naziv="Crna Gora", eic="10YCS-CG-TSO---S", izvor_struje="entsoe", **zajednicko))
        s.add(Drzava(iso3="ISL", naziv="Island", eic=None, izvor_struje=None, **zajednicko))
        s.commit()
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    return Sesija


def polusati(od: datetime, broj: int, **udjeli):
    return neso.u_tacke([period((od + i * neso.POLA_SATA).strftime("%Y-%m-%dT%H:%MZ"),
                                (od + (i + 1) * neso.POLA_SATA).strftime("%Y-%m-%dT%H:%MZ"), **udjeli)
                         for i in range(broj)])


def test_velika_britanija_ne_ide_na_entsoe(baza):
    with baza() as s:
        upiti = o._napravi_upite(s, SADA)
    assert {u[0] for u in upiti} == {"MNE"}


def test_neso_upisuje_proizvodnju_i_prognozu_miksa(baza, monkeypatch):
    monkeypatch.setattr(o.neso, "preuzmi_proizvodnju",
                        lambda od, do: polusati(datetime(2026, 12, 8, 12, tzinfo=UTC), 4, gas=50, wind=50))
    monkeypatch.setattr(o.neso, "preuzmi_prognozu_miksa",
                        lambda od, do: polusati(datetime(2026, 12, 8, 14, tzinfo=UTC), 4, gas=30, wind=70))
    sa_proizvodnjom, greske = o._osvjezi_neso(SADA)
    assert sa_proizvodnjom == ["GBR"] and greske == []
    with baza() as s:
        proizvodnja = s.execute(select(StrujaProizvodnja.izvor_energije, StrujaProizvodnja.mw)).all()
        prognoza = s.execute(select(StrujaPrognoza.vrsta, StrujaPrognoza.mw)).all()
    assert sorted(proizvodnja) == [("B04", 50.0), ("B04", 50.0), ("B18", 50.0), ("B18", 50.0)]
    assert sorted(prognoza) == [("miks_B04", 30.0), ("miks_B04", 30.0), ("miks_B18", 70.0), ("miks_B18", 70.0)]


def test_kad_neso_ne_radi_greska_se_biljezi_a_ostalo_ide_dalje(baza, monkeypatch):
    def pada(od, do):
        raise neso.GreskaNeso("HTTP 503")
    monkeypatch.setattr(o.neso, "preuzmi_proizvodnju", pada)
    monkeypatch.setattr(o.neso, "preuzmi_prognozu_miksa",
                        lambda od, do: polusati(datetime(2026, 12, 8, 14, tzinfo=UTC), 2, gas=30, wind=70))
    sa_proizvodnjom, greske = o._osvjezi_neso(SADA)
    assert sa_proizvodnjom == [] and len(greske) == 1 and "HTTP 503" in greske[0]
    with baza() as s:  # prognoza je ipak upisana
        assert s.scalar(select(StrujaPrognoza.vrsta)) is not None
