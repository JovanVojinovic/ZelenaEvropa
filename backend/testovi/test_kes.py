"""Keš u memoriji (manje prometa iz Neon baze): proizvodnja struje i godišnje vrijednosti.

Provjerava se da keš daje iste podatke kao baza, da se bez promjene iz baze čita samo jedan mali upit i da se
posle osvježavanja dopune samo države čije se preuzimanje promijenilo.
"""
from datetime import timedelta

import pytest
from sqlalchemy import create_engine, delete, event, insert
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import citanje_godisnjih, citanje_zivih
from app.db import Baza
from app.modeli import GodisnjaVrijednost, StrujaPreuzimanje, StrujaProizvodnja
from app.vrijeme import pocetak_sata, sada_utc

SAT = pocetak_sata(sada_utc())


@pytest.fixture
def baza():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    upiti: list[str] = []
    event.listen(engine, "before_cursor_execute", lambda c, cur, s, p, ctx, m: upiti.append(s))
    Sesija = sessionmaker(engine, expire_on_commit=False)
    with Sesija() as s:
        for iso3 in ("MNE", "SRB"):
            for k in range(1, 49):
                s.add(StrujaProizvodnja(iso3=iso3, vrijeme=SAT - k * timedelta(hours=1), izvor_energije="B02", mw=100.0))
            s.add(StrujaPreuzimanje(iso3=iso3, preuzeto=SAT - timedelta(minutes=30)))
        s.add_all([GodisnjaVrijednost(iso3="MNE", godina=2020 + g, pokazatelj="co2_po_stanovniku", vrijednost=3.0 + g,
                                      jedinica="t", izvor="test")
                   for g in range(3)])
        s.commit()
    yield Sesija, upiti


def test_bez_promjene_cita_se_samo_jedan_mali_upit(baza):
    Sesija, upiti = baza
    with Sesija() as s:
        prvo = citanje_zivih.sati_proizvodnje(s, SAT - timedelta(days=2))
        upiti.clear()
        drugo = citanje_zivih.sati_proizvodnje(s, SAT - timedelta(days=2))
    assert prvo == drugo and len(prvo["MNE"]) == 48
    assert len(upiti) == 1 and "max" in upiti[0].lower() and "struja_preuzimanja" in upiti[0]


def test_posle_osvjezavanja_dopunjava_se_samo_promijenjena_drzava(baza):
    Sesija, upiti = baza
    with Sesija() as s:
        citanje_zivih.sati_proizvodnje(s, SAT - timedelta(days=2))
        # osvježavanje: MNE ponovo upisuje posljednjih 6 h (nove vrijednosti) i novi sat; SRB se ne mijenja
        s.execute(delete(StrujaProizvodnja).where(StrujaProizvodnja.iso3 == "MNE",
                                                  StrujaProizvodnja.vrijeme >= SAT - timedelta(hours=7)))
        s.execute(insert(StrujaProizvodnja), [dict(iso3="MNE", vrijeme=SAT - k * timedelta(hours=1), izvor_energije="B02",
                                                   mw=200.0) for k in range(0, 8)])
        s.get(StrujaPreuzimanje, "MNE").preuzeto = SAT + timedelta(minutes=20)
        s.commit()
        upiti.clear()
        novo = citanje_zivih.sati_proizvodnje(s, SAT - timedelta(days=2))
    assert novo["MNE"][SAT]["B02"] == 200.0 and novo["MNE"][SAT - timedelta(hours=7)]["B02"] == 200.0
    assert novo["MNE"][SAT - timedelta(hours=8)]["B02"] == 100.0  # stariji sati ostaju iz keša
    assert all(m["B02"] == 100.0 for m in novo["SRB"].values())
    citanja = [u for u in upiti if "FROM struja_proizvodnja" in u]
    assert len(citanja) == 1  # samo MNE


def test_kes_daje_iste_mjere_kao_baza(baza):
    Sesija, _ = baza
    with Sesija() as s:
        faktori = {"B02": citanje_zivih.Faktor(820, True, False)}
        iz_kesa = citanje_zivih.mjere_svih(s, faktori, sati=24)
        direktno = citanje_zivih._procitaj_proizvodnju(s, sada_utc() - timedelta(hours=24))
    assert set(iz_kesa["MNE"]) == set(direktno["MNE"]) and all(m.intenzitet == 820 for m in iz_kesa["MNE"].values())


def test_stariji_period_od_kesa_cita_se_iz_baze(baza):
    Sesija, _ = baza
    with Sesija() as s:
        assert citanje_zivih.sati_proizvodnje(s, SAT - timedelta(days=30), "MNE")["MNE"]


def test_godisnje_iz_kesa_dok_se_tabela_ne_promijeni(baza):
    Sesija, upiti = baza
    with Sesija() as s:
        assert [g for _, g, _ in citanje_godisnjih.sve_godisnje(s)["co2_po_stanovniku"]] == [2020, 2021, 2022]
        upiti.clear()
        citanje_godisnjih.sve_godisnje(s)
        assert len(upiti) == 1  # samo provjera broja redova i najvećeg id
        # uvoz: briše i ponovo upisuje (novi id) -> keš se čita iznova
        s.execute(delete(GodisnjaVrijednost))
        s.add(GodisnjaVrijednost(iso3="MNE", godina=2023, pokazatelj="co2_po_stanovniku", vrijednost=9.0,
                                     jedinica="t", izvor="test"))
        s.commit()
        assert citanje_godisnjih.sve_godisnje(s)["co2_po_stanovniku"] == [("MNE", 2023, 9.0)]
