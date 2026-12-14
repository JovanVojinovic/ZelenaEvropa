"""Neispravno pokretanje modela vazduha (14. 12. 2026. Open-Meteo je za sve sate vratio 0): nule se ne prihvataju,
uzima se ranije pokretanje, a dobra prognoza u bazi se ne briše. Ne zove eksterne API-je."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Grad, VazduhPoSatu
from app.preuzimanje import openmeteo as om
from app.preuzimanje.openmeteo import SatVazduha
from app.vrijeme import utc

SADA = datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc)
T0 = datetime(2026, 12, 13, 23, 0, tzinfo=timezone.utc)
SATI = [T0 + timedelta(hours=i) for i in range(4)]
PG = [(42.44, 19.26)]


def niz(*aqi):
    return [SatVazduha(t, a, a / 2, a / 2, "pm2_5") for t, a in zip(SATI, aqi)]


def lazni_api(monkeypatch, redovno, pokretanja):
    """pokretanja: {"2026-12-13T00:00": sati ili izuzetak}; vraća spisak traženih pokretanja."""
    trazena = []

    def poziv(koordinate, adresa, dodatni):
        if adresa == om.API_ADRESA:
            return [redovno for _ in koordinate]
        trazena.append(dodatni["run"])
        odgovor = pokretanja[dodatni["run"]]
        if isinstance(odgovor, Exception):
            raise odgovor
        return [odgovor for _ in koordinate]

    monkeypatch.setattr(om, "_jedan_poziv", poziv)
    monkeypatch.setattr(om, "sada_utc", lambda: SADA)
    return trazena


def test_ispravni_podaci_ne_traze_ranije_pokretanje(monkeypatch):
    trazena = lazni_api(monkeypatch, niz(54, 48, 44, 40), {})
    assert [s.european_aqi for s in om.preuzmi_vazduh(PG)[0]] == [54, 48, 44, 40]
    assert trazena == []


def test_nule_se_zamjenjuju_jucerasnjim_pokretanjem(monkeypatch):
    trazena = lazni_api(monkeypatch, niz(54, 0, 0, 0), {"2026-12-13T00:00": niz(99, 48, 44, 40)})
    sati = om.preuzmi_vazduh(PG)[0]
    assert [s.european_aqi for s in sati] == [54, 48, 44, 40]  # ispravan sat ostaje iz redovnog odgovora
    assert [s.iz_ranijeg for s in sati] == [False, True, True, True]
    assert trazena == ["2026-12-13T00:00"]


def test_ako_je_i_jucerasnje_neispravno_uzima_se_prekjucerasnje(monkeypatch):
    trazena = lazni_api(monkeypatch, niz(54, 0, 0, 0), {
        "2026-12-13T00:00": niz(0, 0, 0, 0), "2026-12-12T00:00": niz(50, 47, 43, 41)})
    assert [s.european_aqi for s in om.preuzmi_vazduh(PG)[0]] == [54, 47, 43, 41]
    assert trazena == ["2026-12-13T00:00", "2026-12-12T00:00"]


def test_bez_ispravnog_pokretanja_sati_se_izostavljaju(monkeypatch):
    greska = om.GreskaOpenMeteo("HTTP 503")
    lazni_api(monkeypatch, niz(54, 0, 0, 0), {f"2026-12-{d}T00:00": greska for d in (11, 12, 13)})
    assert [(s.vrijeme, s.european_aqi) for s in om.preuzmi_vazduh(PG)[0]] == [(T0, 54)]


def test_nula_samo_jednog_zagadjivaca_je_ispravna():
    assert not om.neispravan(SatVazduha(T0, 12, 0.0, 0.0))
    assert not om.neispravan(SatVazduha(T0, None, None, None))
    assert om.neispravan(SatVazduha(T0, 0, 0.0, 0.0))


@pytest.fixture
def baza(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        s.add(Grad(iso3="MNE", naziv="Podgorica", lat=42.44, lon=19.26, glavni_grad=True, izvor="test"))
        s.commit()
    monkeypatch.setattr(o, "SesijaLokalna", Sesija)
    monkeypatch.setattr(o, "_obrisi_stare", lambda s, model: None)
    return Sesija


def test_baza_cuva_dobru_prognozu_i_brise_ranije_upisane_nule(baza, monkeypatch):
    with baza() as s:
        for t, a in zip(SATI, (54, 48, 0, 0)):
            s.add(VazduhPoSatu(iso3="MNE", grad="Podgorica", vrijeme=t, european_aqi=a, pm2_5=a / 2, pm10=a / 2))
        s.commit()
    # stigla su samo dva sata: prvi (nova vrijednost) i posljednji; drugi i treći su izostavljeni kao neispravni
    stiglo = [SatVazduha(SATI[0], 55, 20, 20), SatVazduha(SATI[3], 40, 15, 15, iz_ranijeg=True)]
    monkeypatch.setattr(o.openmeteo, "preuzmi_vazduh", lambda koordinate, prosli_dani=1: [stiglo])
    izvjestaj = o._osvjezi_model_vazduha(SADA)
    with baza() as s:
        redovi = {utc(t): a for t, a in s.execute(select(VazduhPoSatu.vrijeme, VazduhPoSatu.european_aqi))}
    assert redovi == {SATI[0]: 55, SATI[1]: 48, SATI[3]: 40}
    assert "1 sati iz ranijeg pokretanja" in izvjestaj
