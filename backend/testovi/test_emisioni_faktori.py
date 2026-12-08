"""Provjera ručne tabele data/emisioni_faktori.csv."""
from app.referentni_podaci import ucitaj_emisione_faktore_iz_csv


def faktori():
    return {f["izvor_energije"]: f for f in ucitaj_emisione_faktore_iz_csv()}


def test_reverzibilne_he_i_skladistenje_ne_ulaze_u_racun():
    f = faktori()
    assert not f["B10"]["ukljucen"] and not f["B25"]["ukljucen"]


def test_svaki_ukljuceni_izvor_ima_faktor_i_izvor():
    for kod, f in faktori().items():
        if f["ukljucen"]:
            assert f["g_co2_po_kwh"] is not None and f["g_co2_po_kwh"] >= 0, kod
            assert f["izvor"].strip(), kod


def test_svi_entsoe_kodovi_su_u_tabeli():
    kodovi = {f"B{i:02d}" for i in range(1, 21)} | {"B25"}
    assert kodovi <= set(faktori())


def test_obnovljivi_izvori():
    f = faktori()
    assert {k for k, v in f.items() if v["ukljucen"] and v["obnovljiv"]} == {
        "B01", "B09", "B11", "B12", "B13", "B15", "B16", "B18", "B19"}
    assert not f["B14"]["obnovljiv"]  # nuklearna je niskougljenična, ali nije OIE
