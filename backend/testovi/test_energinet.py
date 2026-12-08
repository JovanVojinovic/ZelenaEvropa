"""Danska (Energinet, Energi Data Service): zbir zona DK1 i DK2 po satu, gorivo -> naš emisioni faktor,
bez razmjene (uvoza/izvoza) i osvježavanje (bez mreže: Energinet se zamjenjuje probnim funkcijama)."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Drzava, StrujaProizvodnja
from app.preuzimanje import energinet
from app.referentni_podaci import ucitaj_emisione_faktore_iz_csv
from app.servisi.struja import Faktor, izracunaj_mjeru, u_satne_prosjeke

UTC = timezone.utc
SAT = datetime(2026, 12, 8, 17, tzinfo=UTC)


def zapis(zona, vrijeme="2026-12-08T17:00:00", **kolone):
    return {"TimeUTC": vrijeme, "PriceArea": zona, **kolone}


def test_zbir_zona_po_satu_bez_razmjene():
    zapisi = [
        zapis("DK1", FossilHardCoal=210.0, OffshoreWindPower=50.0, ExchangeGermany=-750.0, GrossCon=3390.0),
        zapis("DK2", FossilHardCoal=0.0, OffshoreWindPower=450.0, ExchangeSweden=1199.0, CO2PerkWh=23.0),
    ]
    sati = u_satne_prosjeke(energinet.u_tacke(zapisi))
    assert sati == {("B05", SAT): pytest.approx(210), ("B18", SAT): pytest.approx(500)}


def test_biogas_ide_u_biomasu_a_negativna_vrijednost_je_nula():
    zapisi = [zapis("DK1", Biomass=558.0, Biogas=-5.3), zapis("DK2", Biomass=846.0, Biogas=10.0)]
    sati = u_satne_prosjeke(energinet.u_tacke(zapisi))
    assert sati == {("B01", SAT): pytest.approx(558 + 846 + 10)}


def test_sat_sa_samo_jednom_zonom_se_preskace():
    zapisi = [zapis("DK1", FossilGas=100.0), zapis("DK2", FossilGas=50.0),
              zapis("DK1", "2026-12-08T18:00:00", FossilGas=120.0)]  # DK2 za 18 h još nije stigla
    sati = u_satne_prosjeke(energinet.u_tacke(zapisi))
    assert sati == {("B04", SAT): pytest.approx(150)}


def test_prazne_vrijednosti_i_sunce_za_sopstvenu_potrosnju_se_preskacu():
    zapisi = [zapis("DK1", HydroPower=None, SolarPower=64.0, SolarPowerSelfCon=30.0),
              zapis("DK2", HydroPower=None, SolarPower=1.0)]
    assert u_satne_prosjeke(energinet.u_tacke(zapisi)) == {("B16", SAT): pytest.approx(65)}


def test_sve_kolone_imaju_nas_emisioni_faktor():
    faktori = {r["izvor_energije"]: r for r in ucitaj_emisione_faktore_iz_csv()}
    for kolona, sifra in energinet.KOLONA_U_SIFRU.items():
        assert faktori[sifra]["g_co2_po_kwh"] is not None and faktori[sifra]["ukljucen"], kolona


def test_intenzitet_racunamo_nasim_faktorima():
    faktori = {"B05": Faktor(820, True, False), "B18": Faktor(12, True, True)}
    zapisi = [zapis("DK1", FossilHardCoal=100.0, OffshoreWindPower=100.0, CO2PerkWh=999.0),
              zapis("DK2", OffshoreWindPower=200.0)]
    po_izvorima = {izvor: mw for (izvor, _), mw in u_satne_prosjeke(energinet.u_tacke(zapisi)).items()}
    mjera = izracunaj_mjeru(po_izvorima, faktori)
    assert mjera.intenzitet == pytest.approx((100 * 820 + 300 * 12) / 400)  # ne Energinet-ovih 999
    assert mjera.udio_oie == pytest.approx(75)


SADA = datetime(2026, 12, 8, 18, 5, tzinfo=UTC)


@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    zajednicko = dict(iso2="XX", eurostat="XX", worldbank="XXX", owid="XXX", ne_a3="XXX", status="clanica_eu")
    with Sesija() as s:
        s.add(Drzava(iso3="DNK", naziv="Danska", eic="10Y1001A1001A65H", izvor_struje="energinet", **zajednicko))
        s.add(Drzava(iso3="MNE", naziv="Crna Gora", eic="10YCS-CG-TSO---S", izvor_struje="entsoe", **zajednicko))
        s.commit()
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    return Sesija


def test_danska_proizvodnja_ne_ide_na_entsoe_a_prognoze_idu(baza):
    with baza() as s:
        upiti = {(u[0], u[1]) for u in o._napravi_upite(s, SADA)}
    assert ("DNK", o.PROIZVODNJA) not in upiti
    assert {("DNK", o.PROGNOZA_POTROSNJE), ("DNK", o.PROGNOZA_VS), ("MNE", o.PROIZVODNJA)} <= upiti


def test_energinet_upisuje_proizvodnju_od_7_dana_unazad(baza, monkeypatch):
    pozivi = []

    def probna(od, do):
        pozivi.append((od, do))
        return energinet.u_tacke([zapis("DK1", FossilGas=100.0), zapis("DK2", FossilGas=50.0)])
    monkeypatch.setattr(o.energinet, "preuzmi_proizvodnju", probna)
    sa_proizvodnjom, greske = o._osvjezi_energinet(SADA)
    assert sa_proizvodnjom == ["DNK"] and greske == []
    assert pozivi == [(datetime(2026, 12, 1, 18, tzinfo=UTC), SADA)]  # prazna baza: 7 dana
    with baza() as s:
        assert s.execute(select(StrujaProizvodnja.iso3, StrujaProizvodnja.izvor_energije,
                                StrujaProizvodnja.mw)).all() == [("DNK", "B04", 150.0)]


def test_kad_energinet_ne_radi_greska_se_biljezi(baza, monkeypatch):
    def pada(od, do):
        raise energinet.GreskaEnerginet("HTTP 429")
    monkeypatch.setattr(o.energinet, "preuzmi_proizvodnju", pada)
    sa_proizvodnjom, greske = o._osvjezi_energinet(SADA)
    assert sa_proizvodnjom == [] and len(greske) == 1 and "HTTP 429" in greske[0]
