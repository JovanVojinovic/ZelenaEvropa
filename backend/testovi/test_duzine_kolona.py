"""Svaka vrijednost iz ručnih tabela (data/*.csv) mora stati u svoju kolonu.

SQLite ne provjerava dužinu teksta, pa bi predugačka vrijednost lokalno prošla, a na Neonu (Postgres)
pala pri upisu (tako je bilo sa vrsta_cilja = "nacionalni_doprinos_NECP" u VARCHAR(20)).
"""
import pytest

from app import referentni_podaci as r
from app.modeli import AqiSavjet, Cilj, Drzava, EmisioniFaktor, Grad, Pokazatelj, RssIzvor, Uredjaj, VijestKljucnaRijec, VijestPreskok, VijestTema

TABELE = [
    (Drzava, r.ucitaj_drzave_iz_csv), (Cilj, r.ucitaj_ciljeve_iz_csv), (Grad, r.ucitaj_gradove_iz_csv),
    (EmisioniFaktor, r.ucitaj_emisione_faktore_iz_csv), (Uredjaj, r.ucitaj_uredjaje_iz_csv),
    (AqiSavjet, r.ucitaj_aqi_savjete_iz_csv), (Pokazatelj, lambda: r.POKAZATELJI),
    (RssIzvor, r.ucitaj_rss_izvore_iz_csv), (VijestTema, r.ucitaj_teme_vijesti_iz_csv), (VijestPreskok, r.ucitaj_preskoke_vijesti_iz_csv),
    (VijestKljucnaRijec, r.ucitaj_kljucne_rijeci_iz_csv),
]


@pytest.mark.parametrize("model, ucitaj", TABELE, ids=[m.__tablename__ for m, _ in TABELE])
def test_vrijednosti_iz_csv_staju_u_kolone(model, ucitaj):
    predugo = []
    for red in ucitaj():
        for kolona in model.__table__.columns:
            duzina = getattr(kolona.type, "length", None)
            vrijednost = red.get(kolona.name)
            if duzina and vrijednost is not None and len(str(vrijednost)) > duzina:
                predugo.append(f"{kolona.name}: {len(str(vrijednost))} > {duzina} ({str(vrijednost)[:40]}…)")
    assert not predugo, predugo


def test_opis_otpada_upozorava_na_neprikupljen_otpad():
    from app.pokazatelji import POKAZATELJI
    opis = next(p["opis"] for p in POKAZATELJI if p["kod"] == "otpad_po_stanovniku")
    assert "nije prikupljen" in opis and len(opis) <= 512
