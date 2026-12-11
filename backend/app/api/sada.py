"""Rute: režim „Sada" na mapi i u panelu države (struja i vazduh uživo), gradovi i stanje osvježavanja.

Sve se čita iz baze. Ako su podaci stariji od 1 sata, osvježavanje se pokreće u pozadini, a odgovor
odmah sadrži posljednje sačuvane podatke i vrijeme ažuriranja.
"""
import math
from datetime import datetime, timedelta
from enum import Enum

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.sheme import (
    AzuriranoOdgovor, GradOdgovor, IzvorStrujeOdgovor, KategorijaVazduhaOdgovor, MjeraStrujeOdgovor,
    PokazateljSadaOdgovor, ProsjekEuSadaOdgovor, RazlogBezPodatka, SadaDrzavaOdgovor, SadaEuOdgovor, SadaMapaOdgovor, StanjeOsvjezavanjaOdgovor,
    StrujaDrzaveOdgovor, TackaVazduhaOdgovor, VazduhDrzaveOdgovor, VazduhSataOdgovor, VrijednostSadaOdgovor,
)
from app.citanje_zivih import (
    NAPOMENA_STARIJEG_PODATKA, STARIJI_PODATAK_POSLE_SATI, SatVazduha, mjere_svih, nazivi_izvora, sati_proizvodnje,
    stariji_od_dana, stariji_podatak, u_kategorije, ucitaj_faktore, ucitaj_kategorije, vazduh_grada, vazduh_u_satu,
)
from app.db import daj_sesiju
from app.modeli import Drzava, Grad, StrujaPreuzimanje
from app.osvjezavanje import ENERGINET, FUNKCIJE, NESO, STRUJA, VAZDUH, pokreni_ako_zastarjelo, stanje_osvjezavanja, u_toku
from app.preuzimanje import energinet, neso
from app.servisi.struja import Mjera, izracunaj_mjeru, prosjeci_eu_po_satu, prosjek_eu_za_sat, serija_mjera
from app.servisi.vazduh import kategorija_za
from app.vrijeme import pocetak_sata, sada_utc, utc

ruter = APIRouter(prefix="/api", tags=["podaci uživo"])

IZVOR_STRUJE = ("ENTSO-E Transparency Platform (stvarna proizvodnja po izvorima, po satu); emisioni faktori: "
                "medijane životnog ciklusa IPCC AR5 (data/emisioni_faktori.csv)")
NAPOMENA_STRUJE = ("Računa se samo proizvodnja u državi, bez uvoza i izvoza struje. Reverzibilne hidroelektrane i "
                   "baterije nisu uračunate. Neke države ne prijavljuju sve izvore (npr. Crna Gora i Srbija ne "
                   "prijavljuju sunce, Kosovo samo lignit).")
# Države za koje izvor sigurno ne prijavljuje sve elektrane: napomena uz vrijednost (oblačić na mapi „Sada",
# ⓘ u panelu, „Ograničenja" u „Moj dan"). Kosovo: ENTSO-E (EIC 10Y1001C--00100H) u posljednjih 30 dana šalje samo
# B02 (lignit), provjereno 11. 12. 2026, pa je intenzitet uvijek faktor lignita, a udio OIE 0 %.
NAPOMENA_NEPOTPUNIH = {
    "XKX": ("Podaci za Kosovo možda nisu potpuni: ENTSO-E za Kosovo objavljuje samo proizvodnju iz lignita, bez "
            "vjetroelektrana i hidroelektrana, pa je stvarni intenzitet vjerovatno nešto niži, a udio obnovljivih "
            "izvora veći od prikazanog."),
}
IZVOR_STRUJE_NESO = (f"{neso.IZVOR}: miks proizvodnje po gorivu, po pola sata (svedeno na sat); emisioni faktori: "
                     "medijane životnog ciklusa IPCC AR5 (data/emisioni_faktori.csv)")
NAPOMENA_STRUJE_NESO = (f"{neso.NAPOMENA} Računa se samo proizvodnja, bez uvoza struje; intenzitet računamo našim "
                        "emisionim faktorima (ne NESO-ovim), da bude uporediv sa ostalim državama. NESO daje udjele "
                        "goriva, ne MW.")
IZVOR_STRUJE_ENERGINET = (f"{energinet.IZVOR}: stvarna proizvodnja po gorivu, po satu, zone DK1 i DK2; emisioni "
                          "faktori: medijane životnog ciklusa IPCC AR5 (data/emisioni_faktori.csv)")
NAPOMENA_STRUJE_ENERGINET = (f"{energinet.NAPOMENA} ENTSO-E od 4. 11. 2026. ne objavljuje proizvodnju za Dansku, pa "
                             "podaci dolaze od danskog operatora prenosnog sistema. Računa se samo proizvodnja, bez "
                             "uvoza i izvoza struje; intenzitet računamo našim emisionim faktorima (ne Energinet-ovim), "
                             "da bude uporediv sa ostalim državama. Energinet upozorava da sunce ponekad pogrešno "
                             "prijavljuje proizvodnju noću.")
# Izvor za mapu (sve države): ENTSO-E, za Veliku Britaniju NESO, za Dansku Energinet
IZVOR_STRUJE_MAPA = (f"{IZVOR_STRUJE}; Velika Britanija (bez Sjeverne Irske): {neso.IZVOR}; "
                     f"Danska: {energinet.IZVOR}")
NEMA_TRENUTNO = "ENTSO-E trenutno nema podataka o proizvodnji struje za ovu državu."
# Isto, kad podatke daje drugi izvor (privremeni prekid ili prvo osvježavanje još traje)
NEMA_TRENUTNO_PO_IZVORU = {
    NESO: "NESO trenutno nema podataka o proizvodnji struje za Veliku Britaniju.",
    ENERGINET: "Energinet trenutno nema podataka o proizvodnji struje za Dansku.",
}
IZVOR_VAZDUHA = "Open-Meteo Air Quality API, model CAMS European Air Quality Forecast (Copernicus)"
NAPOMENA_VAZDUHA = ("Procjena modela (CAMS, ~11 km), ne mjerenje stanice. Model ne prikazuje dobro zagađenje u "
                    "kotlinama (npr. Pljevlja) i lokalno zagađenje od grijanja, pa stvarne vrijednosti mogu biti "
                    "znatno veće.")
# Mjerenja stanica (WAQI); operater stanica po državi (samo Crna Gora ima uparene stanice)
OPERATER_STANICA = {"MNE": "Agencija za zaštitu životne sredine CG"}
NAPOMENA_STANICE = ("Mjerenje stanice: WAQI objavljuje US AQI za PM2.5, koji preračunavamo u µg/m³ (EPA tabela) i u "
                    "evropski indeks (iste granice kao model). Indeks je samo iz PM2.5. Podaci nisu provjereni "
                    "(objavljuju se uživo).")
NAPOMENA_RITMA = {"zima": "Neprovjereni podaci, jedna zima ({period}).", "ljeto": "Neprovjereni podaci, jedno ljeto ({period})."}
NAPOMENA_NAJBOLJEG_STANICA = ("Najbolji sati po prognozi modela. Model dobro prati kad se vazduh popravlja tokom "
                              "dana, ali može potcijeniti nivo zagađenja.")


# Napomena uz stariji podatak, po izvoru (ENTSO-E za Balkan objavljuje kasnije; NESO i Energinet obično objavljuju
# odmah, pa stariji podatak kod njih znači privremeni prekid ili da novije još nismo preuzeli)
NAPOMENA_STARIJEG_PO_IZVORU = {
    NESO: "Novije podatke za Veliku Britaniju NESO još nije objavio ili ih još nismo preuzeli.",
    ENERGINET: "Novije podatke za Dansku Energinet još nije objavio ili ih još nismo preuzeli.",
}


def napomena_starijeg(d: Drzava) -> str:
    """Napomena za stariji podatak sa stvarnim izvorom države (ENTSO-E, NESO ili Energinet)."""
    return NAPOMENA_STARIJEG_PO_IZVORU.get(d.izvor_struje, NAPOMENA_STARIJEG_PODATKA)


def izvor_struje(d: Drzava) -> str:
    return {NESO: IZVOR_STRUJE_NESO, ENERGINET: IZVOR_STRUJE_ENERGINET}.get(d.izvor_struje, IZVOR_STRUJE)


def napomena_struje(d: Drzava, ima_podatke: bool) -> str:
    """Napomena uz struju države; kad nema podataka, razlog (npr. „ENTSO-E ne objavljuje … za Maltu")."""
    if not ima_podatke:
        return d.razlog_bez_struje or NEMA_TRENUTNO_PO_IZVORU.get(d.izvor_struje, NEMA_TRENUTNO)
    opsta = {NESO: NAPOMENA_STRUJE_NESO, ENERGINET: NAPOMENA_STRUJE_ENERGINET}.get(d.izvor_struje, NAPOMENA_STRUJE)
    posebna = NAPOMENA_NEPOTPUNIH.get(d.iso3)
    return f"{posebna} {opsta}" if posebna else opsta


class PokazateljSada(str, Enum):
    oie = "oie"
    intenzitet = "intenzitet"
    vazduh = "vazduh"


POKAZATELJI_SADA = {
    PokazateljSada.oie: PokazateljSadaOdgovor(
        kod="oie", naziv="Udio OIE u struji sada", jedinica="%", vece_je_bolje=True, izvor=IZVOR_STRUJE_MAPA,
        opis="Udio obnovljivih izvora (voda, vjetar, sunce, biomasa, geotermalna) u proizvodnji struje u "
             "posljednjem izmjerenom satu."),
    PokazateljSada.intenzitet: PokazateljSadaOdgovor(
        kod="intenzitet", naziv="Ugljenični intenzitet struje sada", jedinica="g CO₂/kWh", vece_je_bolje=False,
        izvor=IZVOR_STRUJE_MAPA,
        opis="Koliko grama CO₂ (ekvivalenta, životni ciklus) nastaje po kWh proizvedene struje u posljednjem "
             "izmjerenom satu: Σ(proizvodnja izvora × emisioni faktor) / ukupna proizvodnja."),
    PokazateljSada.vazduh: PokazateljSadaOdgovor(
        kod="vazduh", naziv="Kvalitet vazduha sada (glavni grad)", jedinica="EAQI", vece_je_bolje=False,
        izvor=IZVOR_VAZDUHA,
        opis="Evropski indeks kvaliteta vazduha (EEA) u glavnom gradu za tekući sat. " + NAPOMENA_VAZDUHA),
}


def azurirano(sesija: Session) -> AzuriranoOdgovor:
    """Vrijeme ažuriranja za natpis ispod mape. Struja: kad je posljednja država dobila nove podatke. Osvježavanje
    traje i po nekoliko minuta, a „posljednji uspjeh\" se upisuje tek na kraju (sa vremenom početka), pa bi natpis
    kasnio za podacima koji su već na mapi."""
    stanje = stanje_osvjezavanja(sesija)

    def uspjeh(izvor):
        r = stanje.get(izvor)
        return utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None
    vremena = [t for t in (uspjeh(STRUJA), sesija.scalar(select(func.max(StrujaPreuzimanje.preuzeto)))) if t]
    return AzuriranoOdgovor(struja=max(utc(t) for t in vremena) if vremena else None, vazduh=uspjeh(VAZDUH))


def preuzeto_drzave(sesija: Session, iso3: str):
    """Kad je proizvodnja države posljednji put preuzeta (None: prije uvođenja ovog zapisa)."""
    r = sesija.get(StrujaPreuzimanje, iso3)
    return utc(r.preuzeto) if r else None


def kategorije_odgovor(savjeti) -> list[KategorijaVazduhaOdgovor]:
    return [KategorijaVazduhaOdgovor(kategorija=s.kategorija, naziv=s.naziv, aqi_od=s.aqi_od, aqi_do=s.aqi_do)
            for s in savjeti]


def vazduh_odgovor(s: SatVazduha | None, kategorije) -> VazduhSataOdgovor | None:
    if s is None:
        return None
    k = kategorija_za(s.european_aqi, kategorije)
    return VazduhSataOdgovor(vrijeme=s.vrijeme, european_aqi=s.european_aqi, pm2_5=s.pm2_5, pm10=s.pm10,
                             kategorija=k.broj if k else None, naziv_kategorije=k.naziv if k else None,
                             glavni_zagadjivac=s.glavni_zagadjivac)


def mjera_odgovor(sat, m: Mjera) -> MjeraStrujeOdgovor:
    return MjeraStrujeOdgovor(vrijeme=sat, intenzitet=round(m.intenzitet, 1), udio_oie=round(m.udio_oie, 1))


def prosjeci_eu(sesija: Session, mjere) -> dict:
    """Prosjek članica EU za svaki sat: sat -> (mjera, broj država)."""
    clanice = set(sesija.scalars(select(Drzava.iso3).where(Drzava.status == "clanica_eu")))
    return prosjeci_eu_po_satu(mjere, clanice)


def prosjek_eu_odgovor(po_satu: dict, sat: datetime | None = None) -> ProsjekEuSadaOdgovor | None:
    """Prosjek EU za dati sat (ili najbliži raspoloživi); bez sata: najnoviji (za legendu ispod mape)."""
    if not po_satu:
        return None
    trazeni = sat if sat is not None else max(po_satu)
    sat_eu, m, broj = prosjek_eu_za_sat(po_satu, trazeni)
    return ProsjekEuSadaOdgovor(vrijeme=sat_eu, intenzitet=round(m.intenzitet, 1), udio_oie=round(m.udio_oie, 1),
                                broj_drzava=broj, isti_sat=sat_eu == trazeni)


def mjere_za_poredjenje(sesija: Session, faktori, sat: datetime | None):
    """Mjere svih država za prosjek EU: posljednjih 48 sati, a ako je sat države stariji, do tog sata
    (najviše 7 dana), da prosjek EU postoji i za sat države sa starijim podatkom (npr. Crna Gora)."""
    sati = 48
    if sat is not None:
        sati = min(7 * 24, max(sati, math.ceil((sada_utc() - utc(sat)) / timedelta(hours=1)) + 2))
    return mjere_svih(sesija, faktori, sati=sati)


@ruter.get(
    "/sada/mapa",
    response_model=SadaMapaOdgovor,
    summary="Podaci za mapu u režimu „Sada\"",
    description="`pokazatelj=oie` ili `intenzitet`: posljednji potpuni izmjereni sat po državi (ENTSO-E) i prosjek "
                "članica EU ponderisan proizvodnjom. `pokazatelj=vazduh`: evropski indeks kvaliteta vazduha u glavnom "
                "gradu svake države za tekući sat (procjena modela CAMS). Vrijednost starija od "
                f"{STARIJI_PODATAK_POSLE_SATI} sata (od kraja sata) ima `stariji_podatak=true` (izvor za tu državu objavljuje sa "
                "zakašnjenjem). Vremena "
                "su u UTC; `vremenska_zona` služi za prikaz po lokalnom vremenu. Čita samo iz baze; ako je posljednje "
                "preuzimanje starije od 1 sata, osvježavanje se pokreće u pozadini.",
)
def sada_mapa(pokazatelj: PokazateljSada = Query(PokazateljSada.intenzitet),
              sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    sve = list(sesija.scalars(select(Drzava)))
    drzave = {d.iso3: d.naziv for d in sve}
    po_iso3 = {d.iso3: d for d in sve}
    zone = {d.iso3: d.vremenska_zona or "Europe/Podgorica" for d in sve}
    savjeti = ucitaj_kategorije(sesija)
    vrijednosti, tacke, bez_podatka, prosjek = [], [], [], None
    razlozi = []

    if pokazatelj == PokazateljSada.vazduh:
        kategorije = u_kategorije(savjeti)
        po_gradu = vazduh_u_satu(sesija, pocetak_sata(sada_utc()))
        for g in sesija.scalars(select(Grad).where(Grad.glavni_grad.is_(True)).order_by(Grad.iso3)):
            s = po_gradu.get((g.iso3, g.naziv))
            if s is None or s.european_aqi is None:
                bez_podatka.append(drzave[g.iso3])
            tacke.append(TackaVazduhaOdgovor(iso3=g.iso3, drzava=drzave[g.iso3], grad=g.naziv, lat=g.lat, lon=g.lon,
                                             vazduh=vazduh_odgovor(s, kategorije)))
    else:
        mjere = mjere_svih(sesija, ucitaj_faktore(sesija))
        po_satu = prosjeci_eu(sesija, mjere)
        for iso3, naziv in drzave.items():
            serija = mjere.get(iso3)
            if not serija:
                bez_podatka.append(naziv)
                razlozi.append(RazlogBezPodatka(iso3=iso3, naziv=naziv, razlog=napomena_struje(po_iso3[iso3], False)))
                continue
            sat = max(serija)
            m = serija[sat]
            stariji = stariji_podatak(sat)
            vrijednosti.append(VrijednostSadaOdgovor(
                iso3=iso3, naziv=naziv, vrijeme=sat, vremenska_zona=zone[iso3], stariji_podatak=stariji,
                napomena_starijeg_podatka=napomena_starijeg(po_iso3[iso3]) if stariji else None,
                napomena=NAPOMENA_NEPOTPUNIH.get(iso3) or (neso.NAPOMENA if po_iso3[iso3].izvor_struje == NESO else None),
                prosjek_eu=prosjek_eu_odgovor(po_satu, sat),
                vrijednost=round(m.udio_oie if pokazatelj == PokazateljSada.oie else m.intenzitet, 1)))
        prosjek = prosjek_eu_odgovor(po_satu)

    return SadaMapaOdgovor(
        pokazatelj=POKAZATELJI_SADA[pokazatelj], vrijednosti=vrijednosti, prosjek_eu=prosjek,
        bez_podatka=sorted(bez_podatka), razlozi_bez_podatka=sorted(razlozi, key=lambda r: r.naziv), tacke=tacke, kategorije=kategorije_odgovor(savjeti),
        granica_starijeg_podatka_h=STARIJI_PODATAK_POSLE_SATI,
        napomena=NAPOMENA_VAZDUHA if pokazatelj == PokazateljSada.vazduh else NAPOMENA_STRUJE,
        azurirano=azurirano(sesija),
    )


@ruter.get(
    "/sada/eu",
    response_model=SadaEuOdgovor,
    summary="Prosjek EU po satu (posljednjih 7 dana)",
    description="Prosjek članica EU (ponderisan proizvodnjom) za intenzitet i udio OIE, za svaki sat posljednjih "
                "7 dana sa podacima za bar 20 članica. Služi kao linija za poređenje na grafiku u panelu „Sada\".",
)
def sada_eu(sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    po_satu = prosjeci_eu(sesija, mjere_svih(sesija, ucitaj_faktore(sesija), sati=7 * 24))
    return SadaEuOdgovor(
        serija=[ProsjekEuSadaOdgovor(vrijeme=sat, intenzitet=round(m.intenzitet, 1), udio_oie=round(m.udio_oie, 1),
                                     broj_drzava=broj) for sat, (m, broj) in sorted(po_satu.items())],
        napomena="Prosjek članica EU sa podacima za taj sat, ponderisan proizvodnjom (veća država utiče više).",
    )


@ruter.get(
    "/sada/drzava/{iso3}",
    response_model=SadaDrzavaOdgovor,
    summary="Panel države u režimu „Sada\"",
    description="Struja: posljednji potpuni izmjereni sat (intenzitet, udio OIE, proizvodnja po izvorima), serija za "
                "posljednjih 7 dana po satu i prosjek EU. Vazduh u glavnom gradu: tekući sat i posljednjih 7 dana. "
                "Uz sve: izvor i vrijeme ažuriranja.",
)
def sada_drzava(iso3: str, sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    drzava = nadji_drzavu(sesija, iso3)
    faktori = ucitaj_faktore(sesija)
    savjeti = ucitaj_kategorije(sesija)
    kategorije = u_kategorije(savjeti)
    sada = sada_utc()

    # --- struja ---
    sirovo = sati_proizvodnje(sesija, sada - timedelta(days=7), drzava.iso3).get(drzava.iso3, {})
    serija = serija_mjera(sirovo, faktori)
    posljednji = max(serija) if serija else None
    po_izvorima = []
    if posljednji:
        izvori = nazivi_izvora(sesija)
        miks = sirovo[posljednji]
        ukupno = izracunaj_mjeru(miks, faktori).ukupno_mw
        je_neso = drzava.izvor_struje == NESO  # NESO daje udjele u %, ne MW
        for sifra, mw in sorted(miks.items(), key=lambda x: -x[1]):
            f = izvori.get(sifra)
            ukljucen = bool(f and f.ukljucen)
            naziv = {NESO: neso.NAZIVI, ENERGINET: energinet.NAZIVI}.get(drzava.izvor_struje, {}).get(sifra)
            po_izvorima.append(IzvorStrujeOdgovor(
                izvor=sifra, naziv=naziv or (f.naziv if f else sifra), mw=None if je_neso else round(mw, 1),
                udio=round(100 * max(mw, 0) / ukupno, 1) if ukljucen else None,
                obnovljiv=bool(f and f.obnovljiv), ukljucen=ukljucen))
    struja = StrujaDrzaveOdgovor(
        ima_podatke=bool(serija),
        posljednji_sat=mjera_odgovor(posljednji, serija[posljednji]) if posljednji else None,
        stariji_podatak=stariji_podatak(posljednji) and bool(serija),
        stariji_od_dana=stariji_od_dana(posljednji),
        napomena_starijeg_podatka=napomena_starijeg(drzava) if serija and stariji_podatak(posljednji) else None,
        po_izvorima=po_izvorima,
        serija=[mjera_odgovor(sat, m) for sat, m in sorted(serija.items())],
        prosjek_eu=prosjek_eu_odgovor(prosjeci_eu(sesija, mjere_za_poredjenje(sesija, faktori, posljednji)), posljednji)
        if posljednji else None,
        preuzeto=preuzeto_drzave(sesija, drzava.iso3),
        izvor=izvor_struje(drzava),
        napomena=napomena_struje(drzava, bool(serija)),
    )

    # --- vazduh (glavni grad) ---
    glavni = sesija.scalar(select(Grad).where(Grad.iso3 == drzava.iso3, Grad.glavni_grad.is_(True)))
    sati = vazduh_grada(sesija, drzava.iso3, glavni.naziv, sada - timedelta(days=7), pocetak_sata(sada) + timedelta(hours=1)) \
        if glavni else []
    tekuci = next((s for s in reversed(sati) if s.vrijeme == pocetak_sata(sada)), None)
    vazduh = VazduhDrzaveOdgovor(
        grad=glavni.naziv if glavni else "", ima_podatke=any(s.european_aqi is not None for s in sati),
        sada=vazduh_odgovor(tekuci, kategorije), serija=[vazduh_odgovor(s, kategorije) for s in sati],
        izvor=IZVOR_VAZDUHA, napomena=NAPOMENA_VAZDUHA,
    )
    return SadaDrzavaOdgovor(
        iso3=drzava.iso3, naziv=drzava.naziv, vremenska_zona=drzava.vremenska_zona or "Europe/Podgorica",
        struja=struja, vazduh=vazduh, kategorije=kategorije_odgovor(savjeti),
        granica_starijeg_podatka_h=STARIJI_PODATAK_POSLE_SATI, azurirano=azurirano(sesija),
    )


@ruter.get(
    "/gradovi",
    response_model=list[GradOdgovor],
    summary="Gradovi za izbor u „Moj dan\"",
    description="Glavni gradovi svih država i 4–6 većih gradova po državi Zapadnog Balkana (data/gradovi.csv). "
                "Sa `drzava=MNE` samo gradovi te države. Glavni grad je prvi.",
)
def gradovi(drzava: str | None = Query(None, description="ISO3 kod države"), sesija: Session = Depends(daj_sesiju)):
    upit = select(Grad).order_by(Grad.iso3, Grad.glavni_grad.desc(), Grad.naziv)
    if drzava:
        upit = upit.where(Grad.iso3 == nadji_drzavu(sesija, drzava).iso3)
    return sesija.scalars(upit).all()


@ruter.get(
    "/sada/stanje",
    response_model=list[StanjeOsvjezavanjaOdgovor],
    summary="Stanje osvježavanja živih podataka i vijesti",
    description="Za svaki izvor (struja, vazduh, vijesti): posljednji pokušaj, posljednje uspješno preuzimanje, kratak izvještaj, "
                "da li osvježavanje upravo traje (`u_toku`) i da li je posljednji završeni pokušaj uspio (`uspjesno`).",
)
def stanje(sesija: Session = Depends(daj_sesiju)):
    st = stanje_osvjezavanja(sesija)
    rezultat = []
    for izvor in FUNKCIJE:
        r = st.get(izvor)
        pokusaj = utc(r.posljednji_pokusaj) if r and r.posljednji_pokusaj else None
        uspjeh = utc(r.posljednji_uspjeh) if r and r.posljednji_uspjeh else None
        traje = u_toku(izvor)
        rezultat.append(StanjeOsvjezavanjaOdgovor(
            izvor=izvor, posljednji_pokusaj=pokusaj, posljednji_uspjeh=uspjeh, poruka=r.poruka if r else "",
            u_toku=traje,
            uspjesno=None if traje or pokusaj is None else (uspjeh is not None and uspjeh >= pokusaj)))
    return rezultat

