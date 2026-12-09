"""Lokalni dan u UTC: ponoć po lokalnom vremenu države (Moj dan dijeli sate na danas i sjutra po ovome)."""
from datetime import date, datetime, timedelta, timezone

from app.vrijeme import granice_dana, lokalni_dan, zona


def test_istanbul_utc_plus_3_cijele_godine():
    tz = zona("Europe/Istanbul")  # Ankara; Turska od 2016. nema ljetnje računanje vremena
    for dan in (date(2026, 1, 15), date(2026, 7, 15), date(2026, 12, 9)):
        od, do = granice_dana(dan, tz)
        ponoc_utc = datetime(dan.year, dan.month, dan.day, tzinfo=timezone.utc)
        assert od == ponoc_utc - timedelta(hours=3)  # lokalna ponoć = 21:00 UTC prethodnog dana
        assert do - od == timedelta(hours=24)  # bez dana od 23 ili 25 sati


def test_istanbul_dan_se_mijenja_u_21_utc():
    tz = zona("Europe/Istanbul")
    assert lokalni_dan(datetime(2026, 12, 9, 20, 59, tzinfo=timezone.utc), tz) == date(2026, 12, 9)
    assert lokalni_dan(datetime(2026, 12, 9, 21, 0, tzinfo=timezone.utc), tz) == date(2026, 12, 10)


def test_podgorica_ljetnje_racunanje_23_i_25_sati():
    tz = zona("Europe/Podgorica")
    od, do = granice_dana(date(2026, 3, 29), tz)
    assert (do - od).total_seconds() == 23 * 3600
    od, do = granice_dana(date(2026, 10, 25), tz)
    assert (do - od).total_seconds() == 25 * 3600
