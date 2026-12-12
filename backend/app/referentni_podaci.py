"""Učitavanje ručnih tabela iz data/ u bazu (pri pokretanju i pri uvozu).

Ne piše ništa na disk, samo čita CSV fajlove iz repozitorijuma.
"""
import csv
import logging

from sqlalchemy import delete, inspect, text
from sqlalchemy.orm import Session

from app.config import PUTANJA_DATA
from app.db import Baza, engine
from app.modeli import (
    AqiSavjet, Cilj, Drzava, EmisioniFaktor, Grad, Pokazatelj, RssIzvor, Susjed, Uredjaj, VijestKljucnaRijec, VijestPreskok,
    VijestTema,
)
from app.pokazatelji import POKAZATELJI, REDOSLJED_MAPE

log = logging.getLogger(__name__)


def _procitaj(naziv: str) -> list[dict]:
    with open(PUTANJA_DATA / naziv, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _da(vrijednost: str) -> bool:
    return vrijednost.strip().lower() == "da"


def _broj(vrijednost: str) -> float | None:
    """Prazno polje = vrijednost nepoznata (ne izmišlja se)."""
    return float(vrijednost) if vrijednost.strip() else None


def ucitaj_drzave_iz_csv() -> list[dict]:
    redovi = _procitaj("drzave.csv")
    for r in redovi:
        r["eic"] = r["eic"] or None
        r["vremenska_zona"] = r.get("vremenska_zona") or None
        r["izvor_struje"] = r.get("izvor_struje") or None
        r["razlog_bez_struje"] = r.get("razlog_bez_struje") or None
    return redovi


def ucitaj_gradove_iz_csv() -> list[dict]:
    """Gradovi za vazduh: iso3, naziv, lat, lon, glavni_grad, izvor i (ako postoji) ručno uparena stanica
    (waqi_stanica = WAQI uid, stanica = naziv); prazno = grad nema stanicu."""
    return [dict(iso3=r["iso3"], naziv=r["grad"], lat=float(r["lat"]), lon=float(r["lon"]),
                 glavni_grad=_da(r["glavni_grad"]), izvor=r["izvor"],
                 waqi_stanica=(r.get("waqi_stanica") or "").strip() or None,
                 stanica=(r.get("stanica") or "").strip() or None) for r in _procitaj("gradovi.csv")]


def ucitaj_susjede_iz_csv() -> list[dict]:
    """Kopnene granice (oba smjera); provjera da je svaki par upisan i obrnuto."""
    redovi = [dict(iso3=r["iso3"].strip(), susjed=r["susjed"].strip(), izvor=r["izvor"]) for r in _procitaj("susjedi.csv")]
    parovi = {(r["iso3"], r["susjed"]) for r in redovi}
    if any((b, a) not in parovi for a, b in parovi):
        raise ValueError("susjedi.csv: svaka granica mora biti upisana u oba smjera")
    return redovi


def ucitaj_emisione_faktore_iz_csv() -> list[dict]:
    return [dict(izvor_energije=r["izvor_energije"], naziv=r["naziv"], g_co2_po_kwh=_broj(r["g_co2_po_kwh"]),
                 ukljucen=_da(r["ukljucen"]), obnovljiv=_da(r["obnovljiv"]), izvor=r["izvor"],
                 pretpostavka=r["pretpostavka"]) for r in _procitaj("emisioni_faktori.csv")]


def ucitaj_uredjaje_iz_csv() -> list[dict]:
    return [dict(kod=r["kod"], naziv=r["uredjaj"], potrosnja_kwh=float(r["potrosnja_kwh"]), opis=r["opis"],
                 izvor=r["izvor"], link=r["link"], redosljed=i) for i, r in enumerate(_procitaj("uredjaji.csv"))]


def ucitaj_aqi_savjete_iz_csv() -> list[dict]:
    return [dict(kategorija=int(r["kategorija"]), naziv=r["naziv"], aqi_od=float(r["aqi_od"]),
                 aqi_do=_broj(r["aqi_do"]), savjet_opsta_populacija=r["savjet_opsta_populacija"],
                 savjet_osjetljive_grupe=r["savjet_osjetljive_grupe"], izvor=r["izvor"],
                 izvor_granica=r["izvor_granica"]) for r in _procitaj("aqi_savjeti.csv")]


def ucitaj_rss_izvore_iz_csv() -> list[dict]:
    """RSS izvori vijesti; kolona napomena je samo za tim (ne ide u bazu). slike: da/ne (prikaz slike uz vijest)."""
    return [dict(naziv=r["naziv"], url=r["url"], sajt=r["sajt"], jezik=r["jezik"],
                 drzava_izvora=r["drzava_izvora"].strip() or None, opsti=_da(r["opsti"]),
                 slike=_da(r.get("slike") or "da"), prevod_od=(r.get("prevod_od") or "").strip() or None,
                 tema_u_naslovu=_da(r.get("tema_u_naslovu") or "ne"),
                 redosljed=i)
            for i, r in enumerate(_procitaj("rss_izvori.csv"))]


def ucitaj_teme_vijesti_iz_csv() -> list[dict]:
    """Izrazi za filter tema (vijesti iz opštih izvora); vrsta: tema / izuzetak."""
    redovi = []
    for r in _procitaj("vijesti_teme.csv"):
        vrsta = (r.get("vrsta") or "").strip() or "tema"
        if vrsta not in ("tema", "izuzetak"):
            raise ValueError(f"vijesti_teme.csv: nepoznata vrsta „{vrsta}\" ({r['izraz']})")
        if r["izraz"].strip():
            redovi.append(dict(izraz=r["izraz"].strip(), izuzetak=vrsta == "izuzetak"))
    return redovi


def ucitaj_preskoke_vijesti_iz_csv() -> list[dict]:
    """Obrasci naslova koji nisu vijesti (gdje: pocetak / bilo_gdje / naslov_ili_opis)."""
    redovi = []
    for r in _procitaj("vijesti_preskoci.csv"):
        gdje = r["gdje"].strip() or "bilo_gdje"
        if gdje not in ("pocetak", "bilo_gdje", "naslov_ili_opis"):
            raise ValueError(f"vijesti_preskoci.csv: nepoznato „gdje\" = {gdje} ({r['izraz']})")
        if r["izraz"].strip():
            redovi.append(dict(izraz=r["izraz"].strip(), samo_na_pocetku=gdje == "pocetak",
                               i_u_opisu=gdje == "naslov_ili_opis"))
    return redovi


def ucitaj_kljucne_rijeci_iz_csv() -> list[dict]:
    """Ključne riječi po državi za vijesti (vrsta: pojam / izuzetak)."""
    redovi = []
    for r in _procitaj("vijesti_kljucne_rijeci.csv"):
        vrsta = r["vrsta"].strip() or "pojam"
        if vrsta not in ("pojam", "izuzetak"):
            raise ValueError(f"vijesti_kljucne_rijeci.csv: nepoznata vrsta „{vrsta}\" ({r['izraz']})")
        if r["izraz"].strip():
            redovi.append(dict(iso3=r["iso3"].strip(), izraz=r["izraz"].strip(), vrsta=vrsta))
    return redovi


def ucitaj_ciljeve_iz_csv() -> list[dict]:
    """Ciljevi za 2030. (svaka vrijednost sa izvorom i linkom); prazna vrijednost = cilj nepoznat, preskače se."""
    with open(PUTANJA_DATA / "ciljevi.csv", encoding="utf-8", newline="") as f:
        redovi = list(csv.DictReader(f))
    rezultat = []
    for r in redovi:
        if not r["ciljna_vrijednost"].strip():
            continue
        r["ciljna_vrijednost"] = float(r["ciljna_vrijednost"])
        r["ciljna_godina"] = int(r["ciljna_godina"])
        rezultat.append(r)
    return rezultat


def napravi_tabele() -> None:
    """Pravi tabele koje ne postoje i dodaje nove kolone u postojeće tabele.

    create_all ne mijenja postojeće tabele, pa se nova kolona (iz modela) dodaje sa ALTER TABLE ... ADD COLUMN
    (ista naredba radi i na SQLite-u i na Postgres-u). Dodaju se samo kolone koje smiju biti prazne.
    """
    Baza.metadata.create_all(engine)
    dodaj_nove_kolone()
    prosiri_tekstualne_kolone()


def dodaj_nove_kolone() -> None:
    """Kolona koja postoji u modelu, a ne u tabeli u bazi, dodaje se (npr. drzave.izvor_struje)."""
    inspektor = inspect(engine)
    postojece = set(inspektor.get_table_names())
    for naziv, tabela in Baza.metadata.tables.items():
        if naziv not in postojece:
            continue
        u_bazi = {k["name"] for k in inspektor.get_columns(naziv)}
        for kolona in tabela.columns:
            if kolona.name in u_bazi or not kolona.nullable:
                continue
            tip = kolona.type.compile(dialect=engine.dialect)
            with engine.begin() as konekcija:
                konekcija.execute(text(f'ALTER TABLE "{naziv}" ADD COLUMN "{kolona.name}" {tip}'))
            log.info("Dodata kolona %s.%s (%s)", naziv, kolona.name, tip)


def prosiri_tekstualne_kolone() -> None:
    """Na Postgres-u: tekstualna kolona koja je u bazi uža nego u modelu se proširi (VARCHAR(n) -> VARCHAR(m)).

    Potrebno kad se u modelu poveća dužina kolone, a tabela na Neonu već postoji (create_all je ne mijenja).
    Na SQLite-u nije potrebno: SQLite ne provjerava dužinu teksta (zato je greška bila vidljiva samo na Neonu).
    """
    if engine.dialect.name != "postgresql":
        return
    inspektor = inspect(engine)
    postojece = set(inspektor.get_table_names())
    for naziv, tabela in Baza.metadata.tables.items():
        if naziv not in postojece:
            continue
        u_bazi = {k["name"]: getattr(k["type"], "length", None) for k in inspektor.get_columns(naziv)}
        for kolona in tabela.columns:
            zeljena = getattr(kolona.type, "length", None)
            sadasnja = u_bazi.get(kolona.name)
            if zeljena and sadasnja and sadasnja < zeljena:
                with engine.begin() as konekcija:
                    konekcija.execute(text(f'ALTER TABLE "{naziv}" ALTER COLUMN "{kolona.name}" TYPE VARCHAR({zeljena})'))
                log.info("Proširena kolona %s.%s: VARCHAR(%d) -> VARCHAR(%d)", naziv, kolona.name, sadasnja, zeljena)


def sinhronizuj_referentne_tabele(sesija: Session) -> None:
    """Upisuje/ažurira države, opise pokazatelja, ciljeve i ručne tabele za žive podatke (u jednoj transakciji)."""
    for r in ucitaj_drzave_iz_csv():
        sesija.merge(Drzava(**r))
    for r in ucitaj_ciljeve_iz_csv():
        sesija.merge(Cilj(**r))
    # Male tabele za žive podatke se upisuju iznova, da red obrisan iz CSV-a nestane i iz baze
    for model, redovi in ((Grad, ucitaj_gradove_iz_csv()), (EmisioniFaktor, ucitaj_emisione_faktore_iz_csv()),
                          (Uredjaj, ucitaj_uredjaje_iz_csv()), (AqiSavjet, ucitaj_aqi_savjete_iz_csv()),
                          (RssIzvor, ucitaj_rss_izvore_iz_csv()), (VijestTema, ucitaj_teme_vijesti_iz_csv()), (VijestPreskok, ucitaj_preskoke_vijesti_iz_csv()),
                          (VijestKljucnaRijec, ucitaj_kljucne_rijeci_iz_csv()), (Susjed, ucitaj_susjede_iz_csv())):
        sesija.execute(delete(model))
        sesija.add_all(model(**r) for r in redovi)
    for i, p in enumerate(POKAZATELJI):
        sesija.merge(Pokazatelj(
            kod=p["kod"], naziv=p["naziv"], jedinica=p["jedinica"], vece_je_bolje=p["vece_je_bolje"],
            izvor=p["izvor"], opis=p["opis"], na_mapi=p.get("na_mapi", False), zbirni=p.get("zbirni", False),
            redosljed=REDOSLJED_MAPE.index(p["kod"]) if p["kod"] in REDOSLJED_MAPE else 100 + i,
        ))
    sesija.commit()
