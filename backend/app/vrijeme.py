"""Pomoćne funkcije za vrijeme: u bazi je sve u UTC, „danas" se računa po lokalnom vremenu države."""
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

SAT = timedelta(hours=1)


def sada_utc() -> datetime:
    return datetime.now(timezone.utc)


def utc(t: datetime) -> datetime:
    """SQLite vraća vrijeme bez zone (a čuvamo UTC), Postgres sa zonom: oba svodi na UTC sa zonom."""
    if t.tzinfo is None:
        return t.replace(tzinfo=timezone.utc)
    return t.astimezone(timezone.utc)


def pocetak_sata(t: datetime) -> datetime:
    return utc(t).replace(minute=0, second=0, microsecond=0)


def zona(naziv: str | None) -> ZoneInfo:
    return ZoneInfo(naziv or "Europe/Podgorica")


def lokalni_dan(t: datetime, tz: ZoneInfo) -> date:
    return utc(t).astimezone(tz).date()


def granice_dana(dan: date, tz: ZoneInfo) -> tuple[datetime, datetime]:
    """Početak i kraj lokalnog dana, u UTC (dan može imati 23 ili 25 sati zbog ljetnjeg računanja vremena)."""
    od = datetime.combine(dan, time(0), tzinfo=tz)
    do = datetime.combine(dan + timedelta(days=1), time(0), tzinfo=tz)
    return od.astimezone(timezone.utc), do.astimezone(timezone.utc)
