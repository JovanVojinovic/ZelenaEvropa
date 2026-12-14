"""Osvježavanje živih podataka (struja sa ENTSO-E, NESO za Veliku Britaniju i Energinet za Dansku; vazduh sa
Open-Meteo) i vijesti (RSS).

Ovo su JEDINA mjesta gdje aplikacija zove eksterne API-je za žive podatke. Funkcije su obične, pa ih
pozivaju:
  - APScheduler jednom na sat i pri pokretanju (app/main.py); struja još jednom u hh:50, samo ako osvježavanje
    u hh:20 nije uspjelo (`ponovi_struju_ako_nije_uspjela`);
  - zaštićeni endpoint POST /api/osvjezi (spoljni okidač);
  - provjera zastarjelosti pri zahtjevu (`pokreni_ako_zastarjelo`): ako je POSLJEDNJE PREUZIMANJE starije
    od 1 sata, osvježavanje se pokreće u pozadini, a korisnik odmah dobija posljednje sačuvane podatke.
    (Ne gleda se posljednji izmjereni sat: Crna Gora kasni ~15 h, pa bi inače svaki zahtjev pokretao
    osvježavanje.)
Isto osvježavanje se nikad ne pokreće dvaput istovremeno (brava po izvoru).

Otpornost: greška jedne države ili jednog izvora ne zaustavlja ostale; stari podaci ostaju u bazi.
"""
import logging
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.orm import Session

from app import config
from app.db import SesijaLokalna
from app.modeli import (
    Drzava, Grad, Osvjezavanje, RssIzvor, StrujaPreuzimanje, StrujaPrognoza, StrujaProizvodnja, VazduhPoSatu, VazduhStanica, Vijest,
    VijestDrzava,
    VijestKljucnaRijec, VijestPreskok, VijestTema,
)
from app.preuzimanje import energinet, entsoe, neso, openmeteo, prevodi, rss, slike, waqi
from app.servisi import vijesti as sv
from app.servisi.struja import PREFIKS_MIKSA, POTROSNJA, VRSTE_PROGNOZE, u_satne_prosjeke
from app.servisi.vazduh import us_aqi_u_pm25
from app.vrijeme import pocetak_sata, sada_utc, utc

log = logging.getLogger(__name__)

STRUJA = "struja"
VAZDUH = "vazduh"
VIJESTI = "vijesti"
CUVAJ_DANA = 10  # starije satne podatke brišemo (Neon baza je mala)
DOPUNA_DANA = 7  # pri pokretanju se dopunjava najviše 7 dana unazad
PREKLAPANJE = timedelta(hours=6)  # posljednjih 6 sati se preuzima ponovo (izvori dopunjuju i ispravljaju)
# Istovremeni upiti ka ENTSO-E: najviše 5, da ne preopteretimo servis (ograničenje je 400 upita u minuti,
# ali pri većem broju istovremenih upita ENTSO-E češće vraća HTTP 599 connectTimeout).
NAJVISE_NITI_ENTSOE = 5
# „Prekidač": ako ovoliko prvih upita zaredom padne na privremenoj grešci (a nijedan ne uspije), ENTSO-E
# očigledno ne radi, pa se preostali upiti otkazuju i pokušava se ponovo za 10 minuta.
PREKIDAC_POSLE_GRESAKA = 6
ZASTARJELO_POSLE = timedelta(hours=1)
# Vijesti se osvježavaju na 3 h, pa su zastarjele tek posle 3 h
ZASTARJELO_PO_IZVORU = {VIJESTI: timedelta(hours=3)}
NAJVISE_NITI_RSS = 5
NAJVISE_NITI_WAQI = 5  # 5 stanica: svi upiti istovremeno (svaki sa rokom od 15 s)
# og:image sa stranica članaka: najviše 4 stranice istovremeno (ne opterećujemo sajtove izvora), svaka sa
# rokom od 5 s (app/preuzimanje/slike.py); posle 90 s se nove stranice više ne otvaraju (vijesti ostaju bez slike)
NAJVISE_NITI_SLIKE = 4
NAJDUZE_SLIKE_S = 90
# Ponovni pokušaj og:image za vijesti bez slike (sajt je ranije bio spor ili nedostupan): samo vijesti
# preuzete u posljednja 24 h i najviše 20 po osvježavanju, da ne opterećujemo sajtove izvora
PONOVI_SLIKE_ZA = timedelta(hours=24)
PONOVI_SLIKE_NAJVISE = 20
NE_POKUSAVAJ_PONOVO_PRIJE = timedelta(minutes=10)  # ako izvor ne radi, ne pokušavaj pri svakom zahtjevu

_brave = {STRUJA: threading.Lock(), VAZDUH: threading.Lock(), VIJESTI: threading.Lock()}
_brava_stanica = threading.Lock()  # stanice se preuzimaju i van osvježavanja vazduha (na 20 min)
PRIVREMENA = "privremena greška"
OTKAZAN = "otkazan"  # upit nije poslat jer je prekidač uključen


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
PROGNOZA_MIKSA = "prognoza_miksa"  # NESO: prognoza miksa po gorivu (Velika Britanija)
VRSTE_U_UPITU = {PROGNOZA_POTROSNJE: [POTROSNJA], PROGNOZA_VS: list(VRSTE_PROGNOZE.values()),
                 PROGNOZA_MIKSA: [PREFIKS_MIKSA + sifra for sifra in neso.GORIVO_U_SIFRU.values()]}
# vrijednosti drzave.izvor_struje; za Energinet (Danska) proizvodnja dolazi od Energinet-a, prognoze sa ENTSO-E
ENTSOE, NESO, ENERGINET = "entsoe", "neso", "energinet"
PROGNOZA_MIKSA_UNAZAD = timedelta(hours=24)  # i za protekle sate (usklađivanje procjene)
PROGNOZA_MIKSA_UNAPRIJED = timedelta(hours=48)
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
    except entsoe.PrivremenaGreska as e:
        return iso3, upit, None, f"{PRIVREMENA} ({str(e)[:120]})"
    except (entsoe.GreskaEntsoe, ValueError) as e:
        return iso3, upit, None, f"greška ({e})"


def _upisi(sesija: Session, iso3: str, upit: str, podaci: dict) -> None:
    sati = [sat for _, sat in podaci]
    if upit == PROIZVODNJA:
        _zameni_redove(sesija, StrujaProizvodnja,
                       (StrujaProizvodnja.iso3 == iso3, StrujaProizvodnja.vrijeme >= min(sati),
                        StrujaProizvodnja.vrijeme <= max(sati)),
                       [dict(iso3=iso3, vrijeme=sat, izvor_energije=izvor, mw=mw) for (izvor, sat), mw in podaci.items()])
        # vrijeme preuzimanja države (ista transakcija kao proizvodnja; isto za ENTSO-E, NESO i Energinet)
        red = sesija.get(StrujaPreuzimanje, iso3)
        if red is None:
            sesija.add(StrujaPreuzimanje(iso3=iso3, preuzeto=sada_utc()))
        else:
            red.preuzeto = sada_utc()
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
    drzave = sesija.execute(select(Drzava.iso3, Drzava.eic, Drzava.izvor_struje)
                            .where(Drzava.eic.is_not(None), Drzava.izvor_struje.in_((ENTSOE, ENERGINET)))).all()
    posljednji = dict(sesija.execute(select(StrujaProizvodnja.iso3, func.max(StrujaProizvodnja.vrijeme))
                                     .group_by(StrujaProizvodnja.iso3)).all())
    pokrivenost: dict[tuple[str, str], datetime] = {}
    for iso3, vrsta, do in sesija.execute(select(StrujaPrognoza.iso3, StrujaPrognoza.vrsta, func.max(StrujaPrognoza.vrijeme))
                                          .group_by(StrujaPrognoza.iso3, StrujaPrognoza.vrsta)):
        upit = PROGNOZA_POTROSNJE if vrsta == POTROSNJA else PROGNOZA_VS
        pokrivenost[(iso3, upit)] = max(pokrivenost.get((iso3, upit), utc(do)), utc(do))

    ponoc = sada.replace(hour=0, minute=0, second=0, microsecond=0)
    p_od, p_do = ponoc - timedelta(days=1), ponoc + timedelta(days=2)
    sjutra_pokriveno_od = p_do - timedelta(hours=3)  # posljednji sat sjutrašnjeg dana i u istočnijim zonama

    upiti = []
    for iso3, eic, izvor in drzave:
        if izvor == ENTSOE:  # Danska: proizvodnja sa Energinet-a (_osvjezi_energinet), prognoze odavde
            upiti.append((iso3, PROIZVODNJA, eic, _od_kada(posljednji.get(iso3), sada), sada))
        for upit in (PROGNOZA_POTROSNJE, PROGNOZA_VS):
            pokriveno = pokrivenost.get((iso3, upit), p_od) >= sjutra_pokriveno_od
            preuzeto = _preuzete_prognoze.get((iso3, upit))
            if not (pokriveno and preuzeto and sada - preuzeto < PROGNOZA_VAZI):
                upiti.append((iso3, upit, eic, p_od, p_do))
    return upiti


def _od_kada(posljednji: datetime | None, sada: datetime) -> datetime:
    """Od kog sata se preuzima proizvodnja: od posljednjeg sačuvanog sata uz preklapanje od 6 h; ako nema
    podataka za 7 dana, dopuna 7 dana."""
    najranije = pocetak_sata(sada - timedelta(days=DOPUNA_DANA))
    if posljednji is None or utc(posljednji) < najranije:
        return najranije
    return max(najranije, pocetak_sata(utc(posljednji) - PREKLAPANJE))


def _osvjezi_neso(sada: datetime) -> tuple[list[str], list[str]]:
    """Države sa izvorom NESO (Velika Britanija): stvarni miks (od posljednjeg sačuvanog sata) i prognoza
    miksa (od prije 24 h do 48 h unaprijed). Dva brza poziva; greška jednog ne zaustavlja drugi ni ENTSO-E.
    Vraća (države sa novom proizvodnjom, greške)."""
    with SesijaLokalna() as s:
        drzave = list(s.scalars(select(Drzava.iso3).where(Drzava.izvor_struje == NESO)))
        posljednji = dict(s.execute(select(StrujaProizvodnja.iso3, func.max(StrujaProizvodnja.vrijeme))
                                    .where(StrujaProizvodnja.iso3.in_(drzave)).group_by(StrujaProizvodnja.iso3)).all())
    sa_proizvodnjom, greske = [], []
    sat = pocetak_sata(sada)
    for iso3 in drzave:  # NESO pokriva samo Veliku Britaniju; petlja je radi opšteg slučaja
        for upit, preuzmi in (
            (PROIZVODNJA, lambda: u_satne_prosjeke(neso.preuzmi_proizvodnju(_od_kada(posljednji.get(iso3), sada), sada))),
            (PROGNOZA_MIKSA, lambda: {(PREFIKS_MIKSA + izvor, t): v for (izvor, t), v in u_satne_prosjeke(
                neso.preuzmi_prognozu_miksa(sat - PROGNOZA_MIKSA_UNAZAD, sat + PROGNOZA_MIKSA_UNAPRIJED),
                samo_puni_sati=False).items()}),
        ):
            try:
                podaci = preuzmi()
                if podaci:
                    with SesijaLokalna() as s:
                        _upisi(s, iso3, upit, podaci)
                        s.commit()
                    if upit == PROIZVODNJA:
                        sa_proizvodnjom.append(iso3)
            except neso.GreskaNeso as e:
                log.info("NESO %s %s: %s", iso3, upit, e)
                greske.append(f"{iso3} {upit} (NESO): {e}")
            except Exception:
                log.exception("NESO %s %s nije uspio", iso3, upit)
                greske.append(f"{iso3} {upit} (NESO): greška")
    return sa_proizvodnjom, greske


def _osvjezi_energinet(sada: datetime) -> tuple[list[str], list[str]]:
    """Države sa izvorom Energinet (Danska): stvarna proizvodnja od posljednjeg sačuvanog sata (uz
    preklapanje od 6 h; bez podataka: 7 dana unazad). Jedan poziv; greška ne zaustavlja ostale izvore.
    Vraća (države sa novom proizvodnjom, greške)."""
    with SesijaLokalna() as s:
        drzave = list(s.scalars(select(Drzava.iso3).where(Drzava.izvor_struje == ENERGINET)))
        posljednji = dict(s.execute(select(StrujaProizvodnja.iso3, func.max(StrujaProizvodnja.vrijeme))
                                    .where(StrujaProizvodnja.iso3.in_(drzave)).group_by(StrujaProizvodnja.iso3)).all())
    sa_proizvodnjom, greske = [], []
    for iso3 in drzave:  # Energinet pokriva samo Dansku; petlja je radi opšteg slučaja
        try:
            podaci = u_satne_prosjeke(energinet.preuzmi_proizvodnju(_od_kada(posljednji.get(iso3), sada), sada))
            if podaci:
                with SesijaLokalna() as s:
                    _upisi(s, iso3, PROIZVODNJA, podaci)
                    s.commit()
                sa_proizvodnjom.append(iso3)
        except energinet.GreskaEnerginet as e:
            log.info("Energinet %s: %s", iso3, e)
            greske.append(f"{iso3} {PROIZVODNJA} (Energinet): {e}")
        except Exception:
            log.exception("Energinet %s nije uspio", iso3)
            greske.append(f"{iso3} {PROIZVODNJA} (Energinet): greška")
    return sa_proizvodnjom, greske


def osvjezi_struju() -> str:
    """Preuzima struju (ENTSO-E za države sa EIC kodom, NESO za Veliku Britaniju, Energinet za Dansku) i upisuje u bazu. Vraća izvještaj.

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
        otkazano = 0
        prekinuto = threading.Event()
        # Brojanje grešaka je u samim nitima (pod bravom), da se prekidač uključi čim padne 6. upit,
        # a ne tek kad glavna nit stigne da obradi rezultat (do tada bi slobodne niti slale nove upite)
        brojac = {"uspjelih": 0, "zaredom": 0}
        brava_brojaca = threading.Lock()

        def zadatak(u):
            # nit provjeri prekidač prije slanja upita
            if prekinuto.is_set():
                return u[0], u[1], None, OTKAZAN
            rezultat = _izvrsi_upit(*u)
            napomena = rezultat[3]
            with brava_brojaca:
                if napomena and napomena.startswith(PRIVREMENA):
                    brojac["zaredom"] += 1
                    if brojac["uspjelih"] == 0 and brojac["zaredom"] >= PREKIDAC_POSLE_GRESAKA:
                        prekinuto.set()
                else:
                    brojac["uspjelih"] += 1
                    brojac["zaredom"] = 0
            return rezultat

        with ThreadPoolExecutor(max_workers=NAJVISE_NITI_ENTSOE) as izvrsilac:
            buduci = [izvrsilac.submit(zadatak, u) for u in upiti]
            otkazivanje_obavljeno = False
            for b in as_completed(buduci):
                if prekinuto.is_set() and not otkazivanje_obavljeno:
                    otkazivanje_obavljeno = True
                    otkazano += sum(x.cancel() for x in buduci)
                    log.warning("ENTSO-E ne odgovara (%d upita zaredom): preostali upiti se otkazuju",
                                PREKIDAC_POSLE_GRESAKA)
                if b.cancelled():
                    continue
                iso3, upit, podaci, napomena = b.result()
                if napomena == OTKAZAN:
                    otkazano += 1
                    continue
                if napomena:
                    log.info("ENTSO-E %s %s: %s", iso3, upit, napomena)
                    if napomena.startswith(("greška", PRIVREMENA)):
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

        # Velika Britanija (NESO), posle ENTSO-E
        neso_drzave, neso_greske = _osvjezi_neso(sada)
        sa_proizvodnjom += neso_drzave
        greske += neso_greske
        # Danska (Energinet): proizvodnja
        dk_drzave, dk_greske = _osvjezi_energinet(sada)
        sa_proizvodnjom += dk_drzave
        greske += dk_greske

        with SesijaLokalna() as s:
            _obrisi_stare(s, StrujaProizvodnja)
            _obrisi_stare(s, StrujaPrognoza)
            s.commit()

        trajanje = (sada_utc() - sada).total_seconds()
        greske_kratko = "; ".join(greske[:5]) + (f"; … još {len(greske) - 5}" if len(greske) > 5 else "")
        izvjestaj = (f"struja: {len(upiti)} upita, novi podaci o proizvodnji za {len(sa_proizvodnjom)} država; "
                     f"bez novih podataka: {', '.join(sorted(bez_proizvodnje)) or '-'}; "
                     + (f"ENTSO-E ne odgovara: otkazano {otkazano} upita; " if otkazano else "")
                     + f"greške ({len(greske)}): {greske_kratko or '-'}; trajanje {trajanje:.0f} s")
        # Uspjeh: bar jedna država je dobila novu proizvodnju, a ENTSO-E je odgovarao (prekidač nije uključen).
        # Ako je samo NESO ili Energinet uspio, a ENTSO-E nije, to se ne računa kao uspjeh (ponavlja se u hh:50).
        uspjelo = bool(sa_proizvodnjom) and not otkazano
        _zabiljezi(STRUJA, uspjeh=sada if uspjelo else None, poruka=izvjestaj)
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
    """Vazduh: model za sve gradove iz data/gradovi.csv (Open-Meteo, jedan ili dva grupna poziva), pa mjerenja
    stanica (WAQI) za gradove sa ručno uparenom stanicom. Greška jednog izvora ne zaustavlja drugi; „uspjeh"
    osvježavanja se bilježi po modelu (on pokriva sve gradove)."""
    if not _brave[VAZDUH].acquire(blocking=False):
        return "vazduh: osvježavanje već radi"
    try:
        sada = sada_utc()
        _zabiljezi(VAZDUH, pocetak=sada)
        try:
            izvjestaj_modela, uspjeh = _osvjezi_model_vazduha(sada), True
        except Exception as e:
            log.exception("Osvježavanje vazduha (model) nije uspjelo")
            izvjestaj_modela, uspjeh = f"greška ({e})", False
        izvjestaj = (f"vazduh: {izvjestaj_modela}; stanice: {osvjezi_stanice(sada)}; "
                     f"trajanje {(sada_utc() - sada).total_seconds():.0f} s")
        _zabiljezi(VAZDUH, uspjeh=sada if uspjeh else None, poruka=izvjestaj)
        log.info(izvjestaj)
        return izvjestaj
    finally:
        _brave[VAZDUH].release()


def _osvjezi_model_vazduha(sada: datetime) -> str:
    """Model (Open-Meteo) za sve gradove; greška se prosljeđuje (osvjezi_vazduh je bilježi)."""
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
        # Nule neispravnog pokretanja modela koje su ranije upisane (openmeteo ih više ne vraća)
        s.execute(delete(VazduhPoSatu).where(VazduhPoSatu.european_aqi == 0, VazduhPoSatu.pm2_5 == 0,
                                             VazduhPoSatu.pm10 == 0))
        for g, sati in zip(gradovi, rezultati):
            if not sati:
                continue
            _zameni_redove(
                s, VazduhPoSatu,
                (VazduhPoSatu.iso3 == g.iso3, VazduhPoSatu.grad == g.naziv,
                 # samo sati koji su stigli: sat izostavljen kao neispravan ne briše raniju dobru prognozu
                 VazduhPoSatu.vrijeme.in_([h.vrijeme for h in sati])),
                [dict(iso3=g.iso3, grad=g.naziv, vrijeme=h.vrijeme, european_aqi=h.european_aqi,
                      pm2_5=h.pm2_5, pm10=h.pm10, glavni_zagadjivac=h.glavni_zagadjivac) for h in sati],
            )
        _obrisi_stare(s, VazduhPoSatu)
        s.commit()
    iz_ranijeg = len({h.vrijeme for sati in rezultati for h in sati if h.iz_ranijeg})
    dodatak = f" ({iz_ranijeg} sati iz ranijeg pokretanja modela, jer je posljednje neispravno)" if iz_ranijeg else ""
    return f"model {len(gradovi)} gradova, {prosli_dani} prošlih dana + prognoza{dodatak}"


# Posljednje vrijeme mjerenja po stanici (WAQI uid) koje je već u bazi, i spisak uparenih stanica: drže se u
# memoriji procesa, da preuzimanje na 20 minuta ne budi bazu kad WAQI vrati isto mjerenje kao prošli put.
_posljednje_mjerenje: dict[str, datetime] = {}
_stanice: list | None = None


def _uparene_stanice() -> list:
    """Gradovi sa uparenom stanicom (iso3, naziv, waqi_stanica): iz baze samo prvi put, posle iz memorije
    (spisak se mijenja samo sa data/gradovi.csv, tj. pri novom pokretanju)."""
    global _stanice
    if _stanice is None:
        with SesijaLokalna() as s:
            gradovi = s.execute(select(Grad.iso3, Grad.naziv, Grad.waqi_stanica)
                                .where(Grad.waqi_stanica.is_not(None))).all()
        if gradovi:
            _stanice = list(gradovi)
        return list(gradovi)
    return _stanice


def osvjezi_samo_stanice() -> str:
    """Samo stanice (raspored na 20 minuta, app/main.py); model i struja ostaju na jednom na sat."""
    izvjestaj = f"stanice: {osvjezi_stanice(sada_utc())}"
    log.info(izvjestaj)
    return izvjestaj


def osvjezi_stanice(sada: datetime, preuzmi=None) -> str:
    """Posljednja mjerenja PM2.5 stanica (WAQI) za gradove sa ručno uparenom stanicom; dopisuje se u
    vazduh_stanica. Isto mjerenje (stanica + vrijeme mjerenja) se ne upisuje dvaput, ni kad stigne u više
    osvježavanja; dva osvježavanja stanica ne rade istovremeno (brava). Nikad ne baca grešku: bez tokena ili kad
    WAQI ne radi samo se vrati izvještaj, a „Moj dan" prikazuje model. `preuzmi` je zamjena za testove."""
    if not _brava_stanica.acquire(blocking=False):
        return "osvježavanje stanica već radi"
    try:
        return _osvjezi_stanice(sada, preuzmi)
    finally:
        _brava_stanica.release()


def _osvjezi_stanice(sada: datetime, preuzmi) -> str:
    try:
        preuzmi = preuzmi or waqi.preuzmi_stanicu
        if preuzmi is waqi.preuzmi_stanicu and not config.WAQI_TOKEN:
            return "preskočeno (nema WAQI_TOKEN)"
        gradovi = _uparene_stanice()
        if not gradovi:
            return "nema uparenih stanica"

        def jedna(uid):
            try:
                return preuzmi(uid, config.WAQI_TOKEN), None
            except Exception as e:  # jedna stanica koja ne radi ne zaustavlja ostale
                return None, str(e)[:150]

        with ThreadPoolExecutor(max_workers=NAJVISE_NITI_WAQI) as izvrsilac:
            rezultati = list(izvrsilac.map(jedna, [g.waqi_stanica for g in gradovi]))

        greske, bez_pm25, nova = [], [], []
        for g, (m, greska) in zip(gradovi, rezultati):
            if greska:
                greske.append(greska)
            elif m is None:
                bez_pm25.append(g.naziv)
            elif _posljednje_mjerenje.get(m.stanica_id) != m.vrijeme:
                nova.append((g, m))

        # Baza se dira samo kad stigne mjerenje koje nismo već vidjeli (Neon se tako ne budi svakih 20 minuta)
        novih = 0
        if nova:
            with SesijaLokalna() as s:
                for g, m in nova:
                    pm25 = us_aqi_u_pm25(m.us_aqi_pm2_5, config.EPA_TABELA_PM25)
                    postoji = s.scalar(select(VazduhStanica.id).where(VazduhStanica.stanica_id == m.stanica_id,
                                                                      VazduhStanica.vrijeme == m.vrijeme))
                    if postoji is None and pm25 is not None:
                        s.add(VazduhStanica(iso3=g.iso3, grad=g.naziv, stanica_id=m.stanica_id, vrijeme=m.vrijeme,
                                            us_aqi_pm2_5=m.us_aqi_pm2_5, pm2_5=pm25, izvor="stanica", preuzeto=sada))
                        novih += 1
                s.commit()  # mjerenja stanica se ne brišu posle 10 dana (dnevni ritam, vidi modeli.py)
            for _, m in nova:
                _posljednje_mjerenje[m.stanica_id] = m.vrijeme
        izvjestaj = f"{len(gradovi)} stanica, novih mjerenja {novih}" + ("" if nova else " (baza nije dirana)")
        if bez_pm25:
            izvjestaj += f", bez PM2.5: {', '.join(bez_pm25)}"
        if greske:
            izvjestaj += f", greške ({len(greske)}): {'; '.join(greske)}"
        return izvjestaj
    except Exception as e:
        log.exception("Osvježavanje stanica nije uspjelo")
        return f"greška ({str(e)[:200]})"


# ---------- Vijesti (RSS) ----------

def oznaci_vijesti(sesija: Session) -> int:
    """Iznova označava SVE vijesti u bazi po državi (ključne riječi iz baze). Tako izmjena ključnih riječi
    važi i za ranije preuzete vijesti. Vraća broj veza vijest–država."""
    oznacivac = sv.Oznacivac(sesija.execute(
        select(VijestKljucnaRijec.iso3, VijestKljucnaRijec.izraz, VijestKljucnaRijec.vrsta)).all())
    drzava_izvora = dict(sesija.execute(select(RssIzvor.naziv, RssIzvor.drzava_izvora)).all())
    veze = [dict(vijest_id=vid, iso3=iso3)
            for vid, naslov, opis, izvor in sesija.execute(select(Vijest.id, Vijest.naslov, Vijest.opis, Vijest.izvor))
            for iso3 in sorted(sv.drzave_vijesti(oznacivac, naslov, opis, drzava_izvora.get(izvor)))]
    sesija.execute(delete(VijestDrzava))
    if veze:
        sesija.execute(insert(VijestDrzava), veze)
    return len(veze)


def ukloni_preskocene(sesija, obrazac_presk, obrazac_opisa=None) -> int:
    """Briše ranije preuzete vijesti koje se sada preskaču: naslov (ili opis, za pravila `naslov_ili_opis`)
    odgovara obrascima iz data/vijesti_preskoci.csv, ili je naslov na ćirilici. Tako dopuna liste važi i za
    vijesti koje su već u bazi. Vraća broj obrisanih."""
    ids = [i for i, naslov, opis in sesija.execute(select(Vijest.id, Vijest.naslov, Vijest.opis))
           if sv.je_cirilica(naslov) or sv.nije_vijest(obrazac_presk, naslov, opis or "", obrazac_opisa)]
    if ids:
        sesija.execute(delete(VijestDrzava).where(VijestDrzava.vijest_id.in_(ids)))
        sesija.execute(delete(Vijest).where(Vijest.id.in_(ids)))
    return len(ids)


def obrasci_tema(sesija):
    """Filter tema i izuzeci iz baze (data/vijesti_teme.csv) -> (obrazac_teme, izuzeci_teme)."""
    redovi = sesija.execute(select(VijestTema.izraz, VijestTema.izuzetak)).all()
    return (sv.spoji_obrasce([i for i, izuzetak in redovi if not izuzetak]),
            sv.spoji_obrasce([i for i, izuzetak in redovi if izuzetak]))


def ukloni_van_teme(sesija, obrazac_teme, izuzeci_teme) -> int:
    """Briše ranije preuzete vijesti iz opštih izvora koje više ne prolaze filter tema (posle izmjene
    data/vijesti_teme.csv ili kolone tema_u_naslovu u data/rss_izvori.csv), da izmjena važi i za vijesti koje
    su već u bazi. Vraća broj obrisanih."""
    if not obrazac_teme:
        return 0
    opsti = {naziv: bool(u_naslovu) for naziv, u_naslovu in
             sesija.execute(select(RssIzvor.naziv, RssIzvor.tema_u_naslovu).where(RssIzvor.opsti.is_(True)))}
    ids = [i for i, naslov, opis, izvor in sesija.execute(select(Vijest.id, Vijest.naslov, Vijest.opis, Vijest.izvor)
                                                          .where(Vijest.izvor.in_(list(opsti))))
           if not sv.prolazi_temu(obrazac_teme, naslov, opis, izuzeci_teme, opsti[izvor])]
    if ids:
        sesija.execute(delete(VijestDrzava).where(VijestDrzava.vijest_id.in_(ids)))
        sesija.execute(delete(Vijest).where(Vijest.id.in_(ids)))
    return len(ids)


PREVODI_NAJVISE = 40      # ranijih vijesti bez provjerenog para na drugom jeziku, po osvježavanju
NAJDUZE_PREVODI_S = 60    # ukupni rok za čitanje stranica


def povezi_prevode(za_upis: list[dict], preuzmi=None, rok_ukupno: float = NAJDUZE_PREVODI_S) -> set[str]:
    """Ista vijest na dva jezika (rss_izvori.csv: izvor sa `prevod_od` je prevod tog izvora, npr. srpsko i
    englesko izdanje BGEN-a): vraća linkove vijesti iz izvora-originala koje se NE prikazuju, jer postoji
    verzija na našem jeziku.

    Za nove vijesti oba izvora (`za_upis`) i za ranije neprovjerene (najviše PREVODI_NAJVISE) čita se stranica
    članka i iz prekidača jezika upisuje `link_drugog_jezika`. Sajt ponekad poveže samo jedan smjer, pa je
    par prepoznat ako srpska vijest pokazuje na englesku ILI engleska na srpsku koja je kod nas.
    Stranica koja ne odgovori ostaje neprovjerena (None) i pokušava se sljedeći put.
    """
    preuzmi = preuzmi or prevodi.link_drugog_jezika
    for r in za_upis:
        r.setdefault("link_drugog_jezika", None)
    with SesijaLokalna() as s:
        sajtovi = dict(s.execute(select(RssIzvor.naziv, RssIzvor.sajt)).all())
        par = {prevod: original for prevod, original in s.execute(select(RssIzvor.naziv, RssIzvor.prevod_od))
               if original and original in sajtovi}
        if not par:
            return set()
        # za svaki izvor: (sajt na kom se traži druga verzija, sajt koji se preskače)
        trazi = {prevod: (sajtovi[original], sajtovi[prevod]) for prevod, original in par.items()}
        trazi.update({original: (sajtovi[prevod], None) for prevod, original in par.items()})
        raniji = [dict(id=vid, link=link, izvor=izvor, link_drugog_jezika=None) for vid, link, izvor in s.execute(
            select(Vijest.id, Vijest.link, Vijest.izvor)
            .where(Vijest.izvor.in_(trazi), Vijest.link_drugog_jezika.is_(None))
            .order_by(Vijest.objavljeno.desc(), Vijest.id.desc()).limit(PREVODI_NAJVISE))]
    kandidati = [r for r in za_upis if r["izvor"] in trazi] + raniji
    kraj = time.monotonic() + rok_ukupno

    def jedna(r: dict) -> str | None:
        if time.monotonic() > kraj:
            return None
        try:
            return preuzmi(r["link"], *trazi[r["izvor"]])
        except Exception:
            log.debug("par na drugom jeziku %s nije uspio", r["link"], exc_info=True)
            return None

    if kandidati:
        with ThreadPoolExecutor(max_workers=NAJVISE_NITI_SLIKE) as izvrsilac:
            for r, link in zip(kandidati, izvrsilac.map(jedna, kandidati)):
                r["link_drugog_jezika"] = link
    with SesijaLokalna() as s:
        for r in raniji:
            if r["link_drugog_jezika"] is not None:
                s.execute(update(Vijest).where(Vijest.id == r["id"])
                          .values(link_drugog_jezika=r["link_drugog_jezika"]))
        s.commit()
        sve = list(s.execute(select(Vijest.link, Vijest.izvor, Vijest.link_drugog_jezika)
                             .where(Vijest.izvor.in_(trazi))))
    sve += [(r["link"], r["izvor"], r["link_drugog_jezika"]) for r in za_upis if r["izvor"] in trazi]
    prevodi_linkovi = {link for link, izvor, _ in sve if izvor in par}
    originali_prevoda = {drugi for _, izvor, drugi in sve if izvor in par and drugi}
    # par pronađen samo sa engleske stranice: link engleske se upisuje i uz srpsku vijest, da se engleska
    # u sljedećim osvježavanjima odmah preskoči (poznati linkovi), bez ponovnog čitanja stranice
    obrnuti = {drugi: link for link, izvor, drugi in sve
               if izvor not in par and drugi in prevodi_linkovi and link not in originali_prevoda}
    if obrnuti:
        for r in za_upis:
            if r["link"] in obrnuti:
                r["link_drugog_jezika"] = obrnuti[r["link"]]
        with SesijaLokalna() as s:
            for prevod, original in obrnuti.items():
                s.execute(update(Vijest).where(Vijest.link == prevod, Vijest.izvor.in_(par))
                          .values(link_drugog_jezika=original))
            s.commit()
    return originali_prevoda | set(obrnuti.values())


def poznati_originali(sesija) -> set[str]:
    """Linkovi vijesti na drugom jeziku za koje kod nas već postoji verzija na našem jeziku: u novom
    osvježavanju se preskaču kao poznate (bez preuzimanja stranice i slike)."""
    prevodi_izvori = select(RssIzvor.naziv).where(RssIzvor.prevod_od.is_not(None))
    return {link for link in sesija.scalars(select(Vijest.link_drugog_jezika)
                                           .where(Vijest.izvor.in_(prevodi_izvori))) if link}


def ukloni_originale(sesija, originali: set[str]) -> int:
    """Briše vijesti sa datim linkovima (ista vijest postoji i na našem jeziku). Vraća broj obrisanih."""
    if not originali:
        return 0
    ids = list(sesija.scalars(select(Vijest.id).where(Vijest.link.in_(originali))))
    if ids:
        sesija.execute(delete(VijestDrzava).where(VijestDrzava.vijest_id.in_(ids)))
        sesija.execute(delete(Vijest).where(Vijest.id.in_(ids)))
    return len(ids)


def dopuni_og_slike(redovi: list[dict], preuzmi=None, rok_ukupno: float = NAJDUZE_SLIKE_S,
                    odbijeni: set[str] | None = None, niti: int = NAJVISE_NITI_SLIKE) -> int:
    """Vijestima (redovi sa `link` i `izvor`) bez `slika_url` dodaje og:image sa stranice članka.
    Vraća broj dodatih.

    Paralelno, najviše `niti` stranica istovremeno. Neuspio zahtjev (ili prekoračen ukupni rok) = vijest
    ostaje bez slike; greška se ne prenosi dalje. Ako sajt odbije zahtjev (HTTP 403/429, `slike.Odbijeno`),
    izvor se upisuje u `odbijeni`, a stranice ostalih vijesti tog izvora se ne otvaraju. Isti skup se
    prosljeđuje i ponovnom pokušaju, pa odbijanje važi do kraja tog osvježavanja.
    """
    preuzmi = preuzmi or slike.og_slika
    odbijeni = set() if odbijeni is None else odbijeni
    bez_slike = [r for r in redovi if not r.get("slika_url") and r.get("izvor") not in odbijeni]
    if not bez_slike:
        return 0
    kraj = time.monotonic() + rok_ukupno
    brava = threading.Lock()

    def jedna(r: dict) -> str | None:
        izvor = r.get("izvor")
        with brava:
            if izvor in odbijeni or time.monotonic() > kraj:
                return None
        try:
            return preuzmi(r["link"])
        except slike.Odbijeno as e:
            with brava:
                if izvor not in odbijeni:
                    log.info("og:image: %s odbija zahtjeve (%s), ostale stranice tog izvora se preskaču", izvor, e)
                odbijeni.add(izvor)
            return None
        except Exception:
            log.debug("og:image %s nije uspio", r["link"], exc_info=True)
            return None

    with ThreadPoolExecutor(max_workers=niti) as izvrsilac:
        rezultati = list(izvrsilac.map(jedna, bez_slike))
    dodato = 0
    for r, adresa in zip(bez_slike, rezultati):
        adresa = sv.adresa_slike(adresa, r["link"])  # og_slika već provjerava; ovdje i za zamjenu u testovima
        if adresa:
            r["slika_url"] = adresa
            dodato += 1
    return dodato


def _izvori_sa_slikama(sesija: Session) -> set[str]:
    """Nazivi izvora uz čije vijesti se prikazuje slika (prazna kolona `slike` = da)."""
    return {naziv for naziv, sl in sesija.execute(select(RssIzvor.naziv, RssIzvor.slike)) if sl is not False}


def ponovi_slike(sada, sa_slikama: set[str], odbijeni: set[str] | None = None, preuzmi=None) -> int:
    """Ponovni pokušaj og:image za vijesti bez slike: samo izvori sa slikama (`sa_slikama`), samo vijesti
    preuzete u posljednja 24 h (PONOVI_SLIKE_ZA), ali ne u ovom osvježavanju (preuzeto < sada: te su upravo
    pokušane), najnovije prve, najviše PONOVI_SLIKE_NAJVISE.
    Izvori iz `odbijeni` (odbili su zahtjev u ovom osvježavanju) se preskaču. Vraća broj dodatih slika.

    Tako vijest ne ostaje zauvijek bez slike ako je sajt bio spor baš kad je vijest preuzeta.
    """
    odbijeni = set() if odbijeni is None else odbijeni
    izvori = sa_slikama - odbijeni
    if not izvori:
        return 0
    with SesijaLokalna() as s:
        kandidati = [dict(id=vid, link=link, izvor=izvor, slika_url=None) for vid, link, izvor in s.execute(
            select(Vijest.id, Vijest.link, Vijest.izvor)
            .where(Vijest.slika_url.is_(None), Vijest.izvor.in_(izvori),
                   Vijest.preuzeto >= sada - PONOVI_SLIKE_ZA, Vijest.preuzeto < sada)
            .order_by(Vijest.preuzeto.desc(), Vijest.id.desc()).limit(PONOVI_SLIKE_NAJVISE))]
    if not kandidati:
        return 0
    dodato = dopuni_og_slike(kandidati, preuzmi=preuzmi, odbijeni=odbijeni)
    if dodato:
        with SesijaLokalna() as s:
            for r in kandidati:
                if r["slika_url"]:
                    s.execute(update(Vijest).where(Vijest.id == r["id"]).values(slika_url=r["slika_url"]))
            s.commit()
    return dodato


def dopuni_slike_postojecih() -> str:
    """Jednokratna dopuna: vijestima koje su već u bazi, a nemaju sliku, dodaje sliku iz RSS-a (ako je vijest
    još u feedu) ili og:image sa stranice članka. Samo za izvore sa slikama. Poziva je
    backend/skripte/dopuni_slike_vijesti.py."""
    with SesijaLokalna() as s:
        izvori = [(i.naziv, i.url) for i in s.scalars(select(RssIzvor)) if i.slike is not False]
        sa_slikama = {naziv for naziv, _ in izvori}
        bez = [dict(id=vid, link=link, izvor=izvor) for vid, link, izvor in
               s.execute(select(Vijest.id, Vijest.link, Vijest.izvor).where(Vijest.slika_url.is_(None)))
               if izvor in sa_slikama]
    if not bez:
        return "slike: sve vijesti izvora sa slikama već imaju sliku (ili ih nema)"

    # 1) slike iz RSS-a za vijesti koje su još u feedu (npr. Euractiv, čija stranica odbija automatske zahtjeve)
    iz_rss: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=NAJVISE_NITI_RSS) as izvrsilac:
        buduci = [izvrsilac.submit(rss.preuzmi, url) for _, url in izvori]
    for b in buduci:
        try:
            for st in b.result():
                link = sv.ocisti_link(st.link)
                adresa = sv.adresa_slike(st.slika, link)
                if adresa:
                    iz_rss[link] = adresa
        except Exception as e:
            log.info("RSS za dopunu slika nije uspio: %s", e)
    for r in bez:
        r["slika_url"] = iz_rss.get(r["link"])
    sa_rss = sum(1 for r in bez if r["slika_url"])

    # 2) og:image za ostale (bez ukupnog roka: skripta se pokreće ručno)
    odbijeni: set[str] = set()
    sa_og = dopuni_og_slike(bez, rok_ukupno=float("inf"), odbijeni=odbijeni)

    with SesijaLokalna() as s:
        for r in bez:
            if r["slika_url"]:
                s.execute(update(Vijest).where(Vijest.id == r["id"]).values(slika_url=r["slika_url"]))
        s.commit()
    return (f"slike: vijesti bez slike {len(bez)}, dodato iz RSS-a {sa_rss}, sa stranice članka (og:image) {sa_og}, "
            f"i dalje bez slike {len(bez) - sa_rss - sa_og}"
            + (f"; odbili zahtjeve (403/429): {', '.join(sorted(odbijeni))}" if odbijeni else ""))


def osvjezi_vijesti() -> str:
    """Preuzima sve RSS izvore iz baze (paralelno), upisuje nove vijesti i briše starije od 60 dana.

    Izvor koji ne radi se bilježi u izvještaju, a ostali se ipak obrade. Ništa se ne briše ako nijedan
    izvor ne odgovori (stare vijesti ostaju).
    """
    if not _brave[VIJESTI].acquire(blocking=False):
        return "vijesti: osvježavanje već radi"
    try:
        sada = sada_utc()
        _zabiljezi(VIJESTI, pocetak=sada)
        with SesijaLokalna() as s:
            izvori = [(i.naziv, i.url, i.jezik, i.opsti) for i in s.scalars(select(RssIzvor).order_by(RssIzvor.redosljed))]
            tema_u_naslovu = set(s.scalars(select(RssIzvor.naziv).where(RssIzvor.tema_u_naslovu.is_(True))))
            sa_slikama = _izvori_sa_slikama(s)
            obrazac_teme, izuzeci_teme = obrasci_tema(s)
            obrazac_presk, obrazac_opisa = sv.obrasci_preskoka(s.execute(
                select(VijestPreskok.izraz, VijestPreskok.samo_na_pocetku, VijestPreskok.i_u_opisu)).all())
            poznati_linkovi = set(s.scalars(select(Vijest.link))) | poznati_originali(s)
            poznati_kljucevi = set(s.scalars(select(Vijest.naslov_kljuc)))

        with ThreadPoolExecutor(max_workers=NAJVISE_NITI_RSS) as izvrsilac:
            buduci = {naziv: izvrsilac.submit(rss.preuzmi, url) for naziv, url, _, _ in izvori}

        novih, greske, uspjelih, za_upis = {}, [], 0, []
        for naziv, _, jezik, opsti in izvori:  # redom iz CSV-a: kod duplikata ostaje vijest ranijeg izvora
            try:
                stavke = buduci[naziv].result()
            except rss.GreskaRss as e:
                greske.append(f"{naziv}: {e}")
                continue
            except Exception as e:
                log.exception("RSS %s nije uspio", naziv)
                greske.append(f"{naziv}: greška ({type(e).__name__})")
                continue
            uspjelih += 1
            redovi = sv.nove_vijesti(stavke, izvor=naziv, jezik=jezik, opsti=opsti, obrazac_teme=obrazac_teme,
                                     poznati_linkovi=poznati_linkovi, poznati_kljucevi=poznati_kljucevi, sada=sada,
                                     obrazac_presk=obrazac_presk, slike=naziv in sa_slikama,
                                     izuzeci_teme=izuzeci_teme, tema_u_naslovu=naziv in tema_u_naslovu,
                                     obrazac_opisa=obrazac_opisa)
            za_upis.extend(redovi)
            novih[naziv] = len(redovi)

        # Ista vijest na dva jezika (npr. BGEN engleski i srpski): ostaje verzija na našem jeziku
        try:
            originali = povezi_prevode(za_upis)
        except Exception:
            log.exception("Povezivanje prevoda nije uspjelo")
            originali = set()
        for r in za_upis:
            if r["link"] in originali:
                novih[r["izvor"]] -= 1
        za_upis = [r for r in za_upis if r["link"] not in originali]

        # Slika: iz RSS-a (već u redovima), a za ostale vijesti izvora sa slikama og:image sa stranice članka
        sa_rss = sum(1 for r in za_upis if r["slika_url"])
        odbijeni: set[str] = set()  # izvori koji su odbili zahtjev (403/429): do kraja ovog osvježavanja bez og:image
        sa_og = dopuni_og_slike([r for r in za_upis if r["izvor"] in sa_slikama], odbijeni=odbijeni)

        with SesijaLokalna() as s:
            dvojezicnih = ukloni_originale(s, originali)
            if za_upis:
                s.execute(insert(Vijest), za_upis)
            if uspjelih:
                s.execute(delete(Vijest).where(Vijest.objavljeno < sada - timedelta(days=sv.CUVAJ_DANA)))
            preskocenih = (ukloni_preskocene(s, obrazac_presk, obrazac_opisa)
                           + ukloni_van_teme(s, obrazac_teme, izuzeci_teme))
            oznaci_vijesti(s)
            s.commit()
            ukupno = s.scalar(select(func.count()).select_from(Vijest))

        # Ponovni pokušaj za ranije vijesti bez slike (posle upisa novih, koje su upravo pokušane)
        try:
            ponovljeno = ponovi_slike(sada, sa_slikama, odbijeni)
        except Exception:
            log.exception("Ponovni pokušaj slika nije uspio")
            ponovljeno = 0

        odbili = f" (odbili zahtjeve: {', '.join(sorted(odbijeni))})" if odbijeni else ""
        izvjestaj = (f"vijesti: {uspjelih}/{len(izvori)} izvora, novih {sum(novih.values())} "
                     f"({', '.join(f'{k} {v}' for k, v in novih.items() if v) or '-'}), ukupno {ukupno}"
                     f"{f', uklonjeno ranijih koje nisu vijesti {preskocenih}' if preskocenih else ''}"
                     f"{f', uklonjeno ranijih na drugom jeziku {dvojezicnih}' if dvojezicnih else ''}; "
                     f"slike: iz RSS-a {sa_rss}, sa stranice članka {sa_og}, ponovni pokušaj {ponovljeno}{odbili}; "
                     f"greške ({len(greske)}): {'; '.join(greske) or '-'}; "
                     f"trajanje {(sada_utc() - sada).total_seconds():.0f} s")
        _zabiljezi(VIJESTI, uspjeh=sada if uspjelih else None, poruka=izvjestaj)
        log.info(izvjestaj)
        return izvjestaj
    except Exception as e:
        log.exception("Osvježavanje vijesti nije uspjelo")
        _zabiljezi(VIJESTI, poruka=f"greška: {e}")
        return f"vijesti: greška ({e})"
    finally:
        _brave[VIJESTI].release()


# ---------- Zajedničko ----------

FUNKCIJE = {STRUJA: osvjezi_struju, VAZDUH: osvjezi_vazduh, VIJESTI: osvjezi_vijesti}


def osvjezi_zive_podatke() -> list[str]:
    """Osvježava vazduh (brzo) pa struju. Jedan izvor koji ne radi ne zaustavlja drugi."""
    return [osvjezi_vazduh(), osvjezi_struju()]


def u_toku(izvor: str) -> bool:
    """Da li osvježavanje izvora upravo traje (brava je zauzeta)."""
    return _brave[izvor].locked()


def pokreni_u_pozadini(izvori: list[str]) -> list[str]:
    """Pokreće osvježavanje u posebnoj niti (korisnik ne čeka). Vraća izvore koji su stvarno pokrenuti;
    izvor čije osvježavanje već traje se preskače (a i sama funkcija osvježavanja to provjerava bravom)."""
    pokrenuti = []
    for izvor in izvori:
        if not u_toku(izvor):
            threading.Thread(target=FUNKCIJE[izvor], name=f"osvjezi-{izvor}", daemon=True).start()
            pokrenuti.append(izvor)
    return pokrenuti


def treba_osvjeziti(posljednji_uspjeh: datetime | None, posljednji_pokusaj: datetime | None,
                    sada: datetime, granica: timedelta = ZASTARJELO_POSLE) -> bool:
    """Uslov zastarjelosti: posljednje USPJEŠNO PREUZIMANJE je starije od 1 sata (ili ga nije bilo),
    a posljednji pokušaj je bio prije više od 10 minuta (izvor koji ne radi ne dobija upit pri svakom
    zahtjevu). Koliko kasne sami podaci (npr. Crna Gora ~15 h) ovdje se ne gleda."""
    zastarjelo = posljednji_uspjeh is None or sada - posljednji_uspjeh > granica
    nedavno_pokusano = posljednji_pokusaj is not None and sada - posljednji_pokusaj <= NE_POKUSAVAJ_PONOVO_PRIJE
    return zastarjelo and not nedavno_pokusano


def treba_ponoviti_struju(posljednji_uspjeh: datetime | None, posljednji_pokusaj: datetime | None) -> bool:
    """Da li je posljednje osvježavanje struje propalo: bilo je pokušaja, a uspjeh je stariji od njega (ili ga
    nema). Kad osvježavanje uspije, uspjeh i pokušaj imaju isto vrijeme (početak osvježavanja)."""
    if posljednji_pokusaj is None:
        return False
    return posljednji_uspjeh is None or utc(posljednji_uspjeh) < utc(posljednji_pokusaj)


def ponovi_struju_ako_nije_uspjela() -> str:
    """Ponovni pokušaj u hh:50 (APScheduler): osvježava struju samo ako posljednje osvježavanje (ono u hh:20 ili
    ono koje je pokrenuo zahtjev) nije uspjelo i ako trenutno ne traje. Inače ne radi ništa."""
    if u_toku(STRUJA):
        return "struja: osvježavanje već radi"
    with SesijaLokalna() as s:
        r = s.get(Osvjezavanje, STRUJA)
        uspjeh = r.posljednji_uspjeh if r else None
        pokusaj = r.posljednji_pokusaj if r else None
    if not treba_ponoviti_struju(uspjeh, pokusaj):
        return "struja: posljednje osvježavanje je uspjelo, ponovni pokušaj nije potreban"
    log.info("Posljednje osvježavanje struje nije uspjelo: ponovni pokušaj")
    return osvjezi_struju()


def pokreni_ako_zastarjelo(sesija: Session) -> None:
    """Provjera pri zahtjevu: ako je posljednje preuzimanje starije od 1 sata (vijesti: 3 sata), pokreni osvježavanje u
    pozadini (korisnik ne čeka; ako osvježavanje već traje, ne pokreće se ponovo)."""
    try:
        sada = sada_utc()
        stanje = stanje_osvjezavanja(sesija)
        zastarjeli = []
        for izvor in FUNKCIJE:
            r = stanje.get(izvor)
            uspjeh = utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None
            pokusaj = utc(r.posljednji_pokusaj) if r and r.posljednji_pokusaj else None
            if treba_osvjeziti(uspjeh, pokusaj, sada, ZASTARJELO_PO_IZVORU.get(izvor, ZASTARJELO_POSLE)):
                zastarjeli.append(izvor)
        if zastarjeli:
            log.info("Podaci zastarjeli (%s): osvježavanje u pozadini", ", ".join(zastarjeli))
            pokreni_u_pozadini(zastarjeli)
    except Exception:
        log.exception("Provjera zastarjelosti nije uspjela")

