"""Osvježavanje živih podataka (struja sa ENTSO-E, vazduh sa Open-Meteo).

Ovo su JEDINA mjesta gdje aplikacija zove eksterne API-je za žive podatke. Funkcije su obične, pa ih
pozivaju (vidi CLAUDE.md, pravilo 4):
  - APScheduler jednom na sat i pri pokretanju (app/main.py);
  - zaštićeni endpoint POST /api/osvjezi (spoljni okidač);
  - provjera zastarjelosti pri zahtjevu (`pokreni_ako_zastarjelo`): ako su podaci stariji od 1 sata,
    osvježavanje se pokreće u pozadini, a korisnik odmah dobija posljednje sačuvane podatke.

Otpornost: greška jedne države ili jednog izvora ne zaustavlja ostale; stari podaci ostaju u bazi.
"""
import logging
import math
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta

from sqlalchemy import delete, func, insert, select
from sqlalchemy.orm import Session

from app.db import SesijaLokalna
from app.modeli import Drzava, Grad, Osvjezavanje, StrujaPrognoza, StrujaProizvodnja, VazduhPoSatu
from app.preuzimanje import entsoe, openmeteo
from app.servisi.struja import POTROSNJA, VRSTE_PROGNOZE, u_satne_prosjeke
from app.vrijeme import pocetak_sata, sada_utc, utc

log = logging.getLogger(__name__)

STRUJA = "struja"
VAZDUH = "vazduh"
CUVAJ_DANA = 10  # starije satne podatke brišemo (Neon baza je mala)
DOPUNA_DANA = 7  # pri pokretanju se dopunjava najviše 7 dana unazad
PREKLAPANJE = timedelta(hours=6)  # posljednjih 6 sati se preuzima ponovo (izvori dopunjuju i ispravljaju)
# Istovremeni upiti ka ENTSO-E: odgovor često traje ~20 s, a ograničenje je 400 upita u minuti
# (20 niti ≈ 60 upita u minuti). Povremeni HTTP 599 rješavaju ponovni pokušaji u entsoe.py.
NAJVISE_NITI_ENTSOE = 20
ZASTARJELO_POSLE = timedelta(hours=1)
NE_POKUSAVAJ_PONOVO_PRIJE = timedelta(minutes=10)  # ako izvor ne radi, ne pokušavaj pri svakom zahtjevu

_brave = {STRUJA: threading.Lock(), VAZDUH: threading.Lock()}


# ---------- Zapis o osvježavanju ----------

def _zabiljezi(izvor: str, *, pocetak: datetime | None = None, uspjeh: datetime | None = None,
               poruka: str | None = None) -> None:
    with SesijaLokalna() as s:
        red = s.get(Osvjezavanje, izvor) or Osvjezavanje(izvor=izvor, poruka="")
        if pocetak:
            red.posljednji_pokusaj = pocetak
        if uspjeh:
            red.posljednji_uspjeh = uspjeh
        if poruka is not None:
            red.poruka = poruka[:1000]
        s.merge(red)
        s.commit()


def stanje_osvjezavanja(sesija: Session) -> dict[str, Osvjezavanje]:
    return {r.izvor: r for r in sesija.scalars(select(Osvjezavanje))}


def _zameni_redove(sesija: Session, model, uslov, redovi: list[dict]) -> None:
    """Briše stare redove u istom periodu i upisuje nove (radi isto na SQLite-u i Postgres-u)."""
    sesija.execute(delete(model).where(*uslov))
    if redovi:
        sesija.execute(insert(model), redovi)


def _obrisi_stare(sesija: Session, model) -> None:
    sesija.execute(delete(model).where(model.vrijeme < sada_utc() - timedelta(days=CUVAJ_DANA)))


# ---------- Struja (ENTSO-E) ----------

PROIZVODNJA = "proizvodnja"
PROGNOZA_POTROSNJE = "prognoza_potrosnje"
PROGNOZA_VS = "prognoza_vjetra_i_sunca"
VRSTE_U_UPITU = {PROGNOZA_POTROSNJE: [POTROSNJA], PROGNOZA_VS: list(VRSTE_PROGNOZE.values())}
PROGNOZA_VAZI = timedelta(hours=6)  # prognoza koja već pokriva sjutra preuzima se ponovo tek posle 6 sati
_preuzete_prognoze: dict[tuple[str, str], datetime] = {}  # (iso3, upit) -> kad je posljednji put preuzeta


def _izvrsi_upit(iso3: str, upit: str, eic: str, od: datetime, do: datetime) -> tuple[str, str, dict | None, str | None]:
    """Jedan ENTSO-E upit (radi u posebnoj niti, bez baze). Vraća (iso3, upit, satni podaci ili None, napomena)."""
    try:
        if upit == PROIZVODNJA:
            return iso3, upit, u_satne_prosjeke(entsoe.preuzmi_proizvodnju(eic, od, do)), None
        if upit == PROGNOZA_POTROSNJE:
            tacke = entsoe.preuzmi_potrosnju(eic, od, do, prognoza=True)
        else:
            tacke = entsoe.preuzmi_prognozu_vjetra_i_sunca(eic, od, do)
        # Prognoza vjetra i sunca dolazi sa šiframa izvora (B16, B18, B19); prevodimo u vrste
        sati = u_satne_prosjeke(tacke, samo_puni_sati=False)
        return iso3, upit, {
            (POTROSNJA if o == POTROSNJA else VRSTE_PROGNOZE[o], sat): mw
            for (o, sat), mw in sati.items() if o == POTROSNJA or o in VRSTE_PROGNOZE
        }, None
    except entsoe.NemaPodataka:
        return iso3, upit, None, "nema podataka"
    except (entsoe.GreskaEntsoe, ValueError) as e:
        return iso3, upit, None, f"greška ({e})"


def _upisi(sesija: Session, iso3: str, upit: str, podaci: dict) -> None:
    sati = [sat for _, sat in podaci]
    if upit == PROIZVODNJA:
        _zameni_redove(sesija, StrujaProizvodnja,
                       (StrujaProizvodnja.iso3 == iso3, StrujaProizvodnja.vrijeme >= min(sati),
                        StrujaProizvodnja.vrijeme <= max(sati)),
                       [dict(iso3=iso3, vrijeme=sat, izvor_energije=izvor, mw=mw) for (izvor, sat), mw in podaci.items()])
    else:
        _zameni_redove(sesija, StrujaPrognoza,
                       (StrujaPrognoza.iso3 == iso3, StrujaPrognoza.vrsta.in_(VRSTE_U_UPITU[upit]),
                        StrujaPrognoza.vrijeme >= min(sati), StrujaPrognoza.vrijeme <= max(sati)),
                       [dict(iso3=iso3, vrijeme=sat, vrsta=vrsta, mw=mw) for (vrsta, sat), mw in podaci.items()])


def _napravi_upite(sesija: Session, sada: datetime) -> list[tuple[str, str, str, datetime, datetime]]:
    """Lista upita (iso3, upit, eic, od, do) za ovo osvježavanje.

    Proizvodnja: od posljednjeg sačuvanog sata (uz preklapanje od 6 h); ako nema podataka za 7 dana,
    dopuna 7 dana. Prognoze (od juče, zbog lokalnog „danas" u istočnijim zonama, do kraja sjutrašnjeg
    dana): preskaču se ako u bazi već pokrivaju sjutrašnji dan i preuzete su u posljednjih 6 sati
    (ENTSO-E je spor, a prognoza za dan unaprijed se objavljuje jednom dnevno).
    """
    drzave = sesija.execute(select(Drzava.iso3, Drzava.eic).where(Drzava.eic.is_not(None))).all()
    posljednji = dict(sesija.execute(select(StrujaProizvodnja.iso3, func.max(StrujaProizvodnja.vrijeme))
                                     .group_by(StrujaProizvodnja.iso3)).all())
    pokrivenost: dict[tuple[str, str], datetime] = {}
    for iso3, vrsta, do in sesija.execute(select(StrujaPrognoza.iso3, StrujaPrognoza.vrsta, func.max(StrujaPrognoza.vrijeme))
                                          .group_by(StrujaPrognoza.iso3, StrujaPrognoza.vrsta)):
        upit = PROGNOZA_POTROSNJE if vrsta == POTROSNJA else PROGNOZA_VS
        pokrivenost[(iso3, upit)] = max(pokrivenost.get((iso3, upit), utc(do)), utc(do))

    najranije = pocetak_sata(sada - timedelta(days=DOPUNA_DANA))
    ponoc = sada.replace(hour=0, minute=0, second=0, microsecond=0)
    p_od, p_do = ponoc - timedelta(days=1), ponoc + timedelta(days=2)
    sjutra_pokriveno_od = p_do - timedelta(hours=3)  # posljednji sat sjutrašnjeg dana i u istočnijim zonama

    upiti = []
    for iso3, eic in drzave:
        p = posljednji.get(iso3)
        od = najranije if p is None or utc(p) < najranije else max(najranije, pocetak_sata(utc(p) - PREKLAPANJE))
        upiti.append((iso3, PROIZVODNJA, eic, od, sada))
        for upit in (PROGNOZA_POTROSNJE, PROGNOZA_VS):
            pokriveno = pokrivenost.get((iso3, upit), p_od) >= sjutra_pokriveno_od
            preuzeto = _preuzete_prognoze.get((iso3, upit))
            if not (pokriveno and preuzeto and sada - preuzeto < PROGNOZA_VAZI):
                upiti.append((iso3, upit, eic, p_od, p_do))
    return upiti


def osvjezi_struju() -> str:
    """Preuzima struju za sve države sa EIC kodom i upisuje u bazu. Vraća kratak izvještaj.

    Upiti idu paralelno (ENTSO-E na jedan upit često odgovara 20 s); upis u bazu je u glavnoj niti,
    za svaki upit u posebnoj transakciji, pa greška jedne države ne poništava ostale.
    """
    if not _brave[STRUJA].acquire(blocking=False):
        return "struja: osvježavanje već radi"
    try:
        sada = sada_utc()
        _zabiljezi(STRUJA, pocetak=sada)
        with SesijaLokalna() as s:
            upiti = _napravi_upite(s, sada)

        sa_proizvodnjom, greske = [], []
        bez_proizvodnje = []
        with ThreadPoolExecutor(max_workers=NAJVISE_NITI_ENTSOE) as izvrsilac:
            buduci = [izvrsilac.submit(_izvrsi_upit, *u) for u in upiti]
            for b in as_completed(buduci):
                iso3, upit, podaci, napomena = b.result()
                if napomena:
                    log.info("ENTSO-E %s %s: %s", iso3, upit, napomena)
                    if napomena.startswith("greška"):
                        greske.append(f"{iso3} {upit}: {napomena}")
                    elif upit == PROIZVODNJA:
                        bez_proizvodnje.append(iso3)
                    continue
                if upit != PROIZVODNJA:
                    _preuzete_prognoze[(iso3, upit)] = sada
                if not podaci:
                    if upit == PROIZVODNJA:
                        bez_proizvodnje.append(iso3)
                    continue
                try:
                    with SesijaLokalna() as s:
                        _upisi(s, iso3, upit, podaci)
                        s.commit()
                    if upit == PROIZVODNJA:
                        sa_proizvodnjom.append(iso3)
                except Exception:
                    log.exception("Upis struje za %s (%s) nije uspio", iso3, upit)
                    greske.append(f"{iso3} {upit}: upis u bazu")

        with SesijaLokalna() as s:
            _obrisi_stare(s, StrujaProizvodnja)
            _obrisi_stare(s, StrujaPrognoza)
            s.commit()

        trajanje = (sada_utc() - sada).total_seconds()
        izvjestaj = (f"struja: {len(upiti)} upita, novi podaci o proizvodnji za {len(sa_proizvodnjom)} država; "
                     f"bez novih podataka: {', '.join(sorted(bez_proizvodnje)) or '-'}; "
                     f"greške: {'; '.join(greske) or '-'}; trajanje {trajanje:.0f} s")
        _zabiljezi(STRUJA, uspjeh=sada if sa_proizvodnjom else None, poruka=izvjestaj)
        log.info(izvjestaj)
        return izvjestaj
    except Exception as e:
        log.exception("Osvježavanje struje nije uspjelo")
        _zabiljezi(STRUJA, poruka=f"greška: {e}")
        return f"struja: greška ({e})"
    finally:
        _brave[STRUJA].release()


# ---------- Vazduh (Open-Meteo) ----------

def osvjezi_vazduh() -> str:
    """Preuzima vazduh po satu za sve gradove iz data/gradovi.csv (jedan ili dva grupna poziva)."""
    if not _brave[VAZDUH].acquire(blocking=False):
        return "vazduh: osvježavanje već radi"
    try:
        sada = sada_utc()
        _zabiljezi(VAZDUH, pocetak=sada)
        with SesijaLokalna() as s:
            gradovi = s.execute(select(Grad.iso3, Grad.naziv, Grad.lat, Grad.lon).order_by(Grad.iso3, Grad.naziv)).all()
            posljednji = s.scalar(select(func.max(VazduhPoSatu.vrijeme)).where(VazduhPoSatu.vrijeme <= sada))

        # Prošli dani: koliko fali od posljednjeg sačuvanog sata (najmanje 1, najviše 7)
        if posljednji is None:
            prosli_dani = DOPUNA_DANA
        else:
            prosli_dani = min(DOPUNA_DANA, max(1, math.ceil((sada - utc(posljednji)) / timedelta(days=1))))
        rezultati = openmeteo.preuzmi_vazduh([(g.lat, g.lon) for g in gradovi], prosli_dani=prosli_dani)

        with SesijaLokalna() as s:
            for g, sati in zip(gradovi, rezultati):
                if not sati:
                    continue
                _zameni_redove(
                    s, VazduhPoSatu,
                    (VazduhPoSatu.iso3 == g.iso3, VazduhPoSatu.grad == g.naziv,
                     VazduhPoSatu.vrijeme >= sati[0].vrijeme, VazduhPoSatu.vrijeme <= sati[-1].vrijeme),
                    [dict(iso3=g.iso3, grad=g.naziv, vrijeme=h.vrijeme, european_aqi=h.european_aqi,
                          pm2_5=h.pm2_5, pm10=h.pm10) for h in sati],
                )
            _obrisi_stare(s, VazduhPoSatu)
            s.commit()

        izvjestaj = (f"vazduh: {len(gradovi)} gradova, {prosli_dani} prošlih dana + prognoza; "
                     f"trajanje {(sada_utc() - sada).total_seconds():.0f} s")
        _zabiljezi(VAZDUH, uspjeh=sada, poruka=izvjestaj)
        log.info(izvjestaj)
        return izvjestaj
    except Exception as e:
        log.exception("Osvježavanje vazduha nije uspjelo")
        _zabiljezi(VAZDUH, poruka=f"greška: {e}")
        return f"vazduh: greška ({e})"
    finally:
        _brave[VAZDUH].release()


# ---------- Zajedničko ----------

FUNKCIJE = {STRUJA: osvjezi_struju, VAZDUH: osvjezi_vazduh}


def osvjezi_zive_podatke() -> list[str]:
    """Osvježava vazduh (brzo) pa struju. Jedan izvor koji ne radi ne zaustavlja drugi."""
    return [osvjezi_vazduh(), osvjezi_struju()]


def radi(izvor: str) -> bool:
    return _brave[izvor].locked()


def pokreni_u_pozadini(izvori: list[str]) -> list[str]:
    """Pokreće osvježavanje u posebnoj niti (korisnik ne čeka). Vraća izvore koji su stvarno pokrenuti."""
    pokrenuti = []
    for izvor in izvori:
        if not radi(izvor):
            threading.Thread(target=FUNKCIJE[izvor], name=f"osvjezi-{izvor}", daemon=True).start()
            pokrenuti.append(izvor)
    return pokrenuti


def pokreni_ako_zastarjelo(sesija: Session) -> None:
    """Provjera pri zahtjevu: ako je posljednje uspješno osvježavanje starije od 1 sata, pokreni ga u
    pozadini (ne češće od jednom u 10 minuta, da izvor koji ne radi ne dobija upit pri svakom zahtjevu)."""
    try:
        sada = sada_utc()
        stanje = stanje_osvjezavanja(sesija)
        zastarjeli = []
        for izvor in FUNKCIJE:
            r = stanje.get(izvor)
            uspjeh = utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None
            pokusaj = utc(r.posljednji_pokusaj) if r and r.posljednji_pokusaj else None
            if (uspjeh is None or sada - uspjeh > ZASTARJELO_POSLE) and \
                    (pokusaj is None or sada - pokusaj > NE_POKUSAVAJ_PONOVO_PRIJE):
                zastarjeli.append(izvor)
        if zastarjeli:
            log.info("Živi podaci zastarjeli (%s): osvježavanje u pozadini", ", ".join(zastarjeli))
            pokreni_u_pozadini(zastarjeli)
    except Exception:
        log.exception("Provjera zastarjelosti nije uspjela")

