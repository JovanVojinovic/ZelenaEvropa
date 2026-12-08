"""Putanja lokalne SQLite baze ne smije zavisiti od foldera iz kog se program pokrene."""
from pathlib import Path

from app.config import KORIJEN, _sqlite_od_korijena


def test_relativna_putanja_ide_u_korijen():
    url = _sqlite_od_korijena("sqlite:///./zelena_evropa.db")
    assert url == "sqlite:///" + (KORIJEN / "zelena_evropa.db").resolve().as_posix()
    assert Path(url[len("sqlite:///"):]).is_absolute()


def test_apsolutna_putanja_i_postgres_ostaju_isti():
    apsolutna = "sqlite:///" + (KORIJEN / "druga.db").as_posix()
    assert _sqlite_od_korijena(apsolutna) == apsolutna
    assert _sqlite_od_korijena("sqlite:///:memory:") == "sqlite:///:memory:"
    pg = "postgresql://korisnik:x@host/baza"
    assert _sqlite_od_korijena(pg) == pg
