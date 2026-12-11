"""Padežni oblici naziva država: svih 41 država iz data/drzave.csv ima instrumental."""
import csv
from pathlib import Path

from app.padezi import INSTRUMENTAL, instrumental

DRZAVE = Path(__file__).resolve().parents[2] / "data" / "drzave.csv"


def test_instrumental_za_sve_drzave():
    with DRZAVE.open(encoding="utf-8") as f:
        drzave = {r["iso3"]: r["naziv"] for r in csv.DictReader(f)}
    assert len(drzave) == 41
    assert set(INSTRUMENTAL) == set(drzave)
    # svaki oblik počinje istim slovom kao naziv i završava se nastavkom instrumentala
    for iso3, oblik in INSTRUMENTAL.items():
        assert oblik[0] == drzave[iso3][0], iso3
        assert oblik.endswith(("om", "em")), iso3


def test_primjeri_i_rezerva():
    assert instrumental("FIN", "Finska") == "Finskom"
    assert instrumental("BIH", "Bosna i Hercegovina") == "Bosnom i Hercegovinom"
    assert instrumental("GBR", "Ujedinjeno Kraljevstvo") == "Ujedinjenim Kraljevstvom"
    assert instrumental("XYZ", "Nepoznata") == "državom Nepoznata"
