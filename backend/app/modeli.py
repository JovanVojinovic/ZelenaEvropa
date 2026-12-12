"""Tabele baze."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Baza


class Drzava(Baza):
    """Jedna od 41 države sa svim varijantama kodova (učitava se iz data/drzave.csv)."""
    __tablename__ = "drzave"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    iso2: Mapped[str] = mapped_column(String(2))
    naziv: Mapped[str] = mapped_column(String(64))
    eurostat: Mapped[str] = mapped_column(String(4))
    worldbank: Mapped[str] = mapped_column(String(4))
    owid: Mapped[str] = mapped_column(String(12))
    ne_a3: Mapped[str] = mapped_column(String(4))  # Natural Earth ADM0_A3
    eic: Mapped[str | None] = mapped_column(String(20), nullable=True)  # ENTSO-E
    status: Mapped[str] = mapped_column(String(20))  # clanica_eu / zapadni_balkan / kandidat / van_eu
    # IANA vremenska zona (npr. Europe/Podgorica): „danas" i prikaz vremena po lokalnom vremenu države
    vremenska_zona: Mapped[str | None] = mapped_column(String(40), nullable=True)
    # Odakle stižu podaci o struji uživo: entsoe / neso (Velika Britanija) / None (nema izvora)
    izvor_struje: Mapped[str | None] = mapped_column(String(16), nullable=True)
    # Zašto država nema podatke o struji uživo (prikazuje se umjesto praznog polja); None ako ih ima
    razlog_bez_struje: Mapped[str | None] = mapped_column(String(256), nullable=True)

    @property
    def ima_struju_uzivo(self) -> bool:
        """Da li država uopšte ima izvor struje uživo (Island, Turska, Malta, Ukrajina nemaju; vidi drzave.csv)."""
        return self.razlog_bez_struje is None


class Pokazatelj(Baza):
    """Opis pokazatelja (naziv, jedinica, da li je veće bolje, izvor)."""
    __tablename__ = "pokazatelji"

    kod: Mapped[str] = mapped_column(String(64), primary_key=True)
    naziv: Mapped[str] = mapped_column(String(128))
    jedinica: Mapped[str] = mapped_column(String(32))
    vece_je_bolje: Mapped[bool] = mapped_column(Boolean)
    izvor: Mapped[str] = mapped_column(String(256))
    opis: Mapped[str] = mapped_column(String(512))
    na_mapi: Mapped[bool] = mapped_column(Boolean, default=False)
    # Zbirna veličina (npr. ukupni CO₂, broj stanovnika): ne poredi se sa agregatom EU
    zbirni: Mapped[bool] = mapped_column(Boolean, default=False)
    redosljed: Mapped[int] = mapped_column(Integer, default=0)


class Cilj(Baza):
    """Cilj za 2030. iz data/ciljevi.csv. iso3 = 'EU27' za zajednički cilj EU (važi za EU u cjelini)."""
    __tablename__ = "ciljevi"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    pokazatelj: Mapped[str] = mapped_column(String(64), primary_key=True)
    ciljna_godina: Mapped[int] = mapped_column(Integer, primary_key=True)
    ciljna_vrijednost: Mapped[float] = mapped_column(Float)
    vrsta_cilja: Mapped[str] = mapped_column(String(32))  # pojedinacni / zajednicki_EU / nacionalni_doprinos_NECP
    izvor: Mapped[str] = mapped_column(String(512))
    link: Mapped[str] = mapped_column(String(256))


class GodisnjaVrijednost(Baza):
    """Godišnji pokazatelj u dugom formatu. iso3 = 'EU27' za prosjek EU."""
    __tablename__ = "godisnje_vrijednosti"
    __table_args__ = (
        UniqueConstraint("iso3", "godina", "pokazatelj", name="uq_godisnja"),
        Index("ix_godisnja_pokazatelj", "pokazatelj", "iso3"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    godina: Mapped[int] = mapped_column(Integer)
    pokazatelj: Mapped[str] = mapped_column(String(64))
    vrijednost: Mapped[float] = mapped_column(Float)
    jedinica: Mapped[str] = mapped_column(String(32))
    izvor: Mapped[str] = mapped_column(String(256))


class Susjed(Baza):
    """Kopnena granica između dvije naše države (data/susjedi.csv; svaki par je upisan u oba smjera).
    Koristi se za posljednji trag zagonetke („Graniči se sa …")."""
    __tablename__ = "susjedi"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    susjed: Mapped[str] = mapped_column(String(8), primary_key=True)
    izvor: Mapped[str] = mapped_column(String(256))


# ---------- Ručne tabele za žive podatke (iz data/*.csv) ----------

class Grad(Baza):
    """Grad za vazduh (data/gradovi.csv): glavni gradovi svih država i 4–6 gradova po državi Zapadnog Balkana."""
    __tablename__ = "gradovi"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    naziv: Mapped[str] = mapped_column(String(64), primary_key=True)
    lat: Mapped[float] = mapped_column(Float)
    lon: Mapped[float] = mapped_column(Float)
    glavni_grad: Mapped[bool] = mapped_column(Boolean)
    izvor: Mapped[str] = mapped_column(String(256))
    # Stanica za mjerenje vazduha (WAQI uid), ručno uparena; prazno = grad nema stanicu (prikazuje se model)
    waqi_stanica: Mapped[str | None] = mapped_column(String(16), nullable=True)
    stanica: Mapped[str | None] = mapped_column(String(64), nullable=True)  # naziv stanice, npr. Podgorica UB


class EmisioniFaktor(Baza):
    """Emisioni faktor po vrsti izvora struje (ENTSO-E šifra, npr. B02 = lignit), g CO₂e/kWh životnog ciklusa."""
    __tablename__ = "emisioni_faktori"

    izvor_energije: Mapped[str] = mapped_column(String(4), primary_key=True)
    naziv: Mapped[str] = mapped_column(String(64))
    g_co2_po_kwh: Mapped[float | None] = mapped_column(Float, nullable=True)
    # ukljucen = False: izvor se ne računa ni u intenzitet ni u udio OIE (skladištenje, reverzibilne HE)
    ukljucen: Mapped[bool] = mapped_column(Boolean)
    obnovljiv: Mapped[bool] = mapped_column(Boolean)
    izvor: Mapped[str] = mapped_column(String(512))
    pretpostavka: Mapped[str] = mapped_column(String(512))


class Uredjaj(Baza):
    """Radnja za „Tvoja utičnica sada" (data/uredjaji.csv): potrošnja struje u kWh, sa izvorom."""
    __tablename__ = "uredjaji"

    kod: Mapped[str] = mapped_column(String(32), primary_key=True)
    naziv: Mapped[str] = mapped_column(String(64))
    potrosnja_kwh: Mapped[float] = mapped_column(Float)
    opis: Mapped[str] = mapped_column(String(256))
    izvor: Mapped[str] = mapped_column(String(512))
    link: Mapped[str] = mapped_column(String(256))
    redosljed: Mapped[int] = mapped_column(Integer, default=0)


class AqiSavjet(Baza):
    """Kategorija evropskog indeksa kvaliteta vazduha sa granicama i savjetom EEA (data/aqi_savjeti.csv)."""
    __tablename__ = "aqi_savjeti"

    kategorija: Mapped[int] = mapped_column(Integer, primary_key=True)
    naziv: Mapped[str] = mapped_column(String(32))
    aqi_od: Mapped[float] = mapped_column(Float)
    aqi_do: Mapped[float | None] = mapped_column(Float, nullable=True)  # None = bez gornje granice
    savjet_opsta_populacija: Mapped[str] = mapped_column(String(512))
    savjet_osjetljive_grupe: Mapped[str] = mapped_column(String(512))
    izvor: Mapped[str] = mapped_column(String(512))
    izvor_granica: Mapped[str] = mapped_column(String(512))


# ---------- Živi podaci (po satu, vremena u UTC; čuva se samo ~10 dana) ----------

class StrujaProizvodnja(Baza):
    """Stvarna proizvodnja struje po izvoru, prosjek MW u satu (= MWh u tom satu). ENTSO-E A75."""
    __tablename__ = "struja_proizvodnja"
    __table_args__ = (
        UniqueConstraint("iso3", "vrijeme", "izvor_energije", name="uq_struja_proizvodnja"),
        Index("ix_struja_proizvodnja_drzava_vrijeme", "iso3", "vrijeme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    vrijeme: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # početak sata, UTC
    izvor_energije: Mapped[str] = mapped_column(String(4))  # ENTSO-E psrType, npr. B16
    mw: Mapped[float] = mapped_column(Float)


class StrujaPrognoza(Baza):
    """Prognoza za dan unaprijed po satu: potrošnja, sunce, vjetar na kopnu, vjetar na moru (MW). ENTSO-E A65/A69."""
    __tablename__ = "struja_prognoza"
    __table_args__ = (
        UniqueConstraint("iso3", "vrijeme", "vrsta", name="uq_struja_prognoza"),
        Index("ix_struja_prognoza_drzava_vrijeme", "iso3", "vrijeme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    vrijeme: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    vrsta: Mapped[str] = mapped_column(String(16))  # potrosnja / sunce / vjetar_kopno / vjetar_more
    mw: Mapped[float] = mapped_column(Float)


class VazduhPoSatu(Baza):
    """Kvalitet vazduha po satu za grad (Open-Meteo, model CAMS Europe ~11 km): prošli sati i prognoza."""
    __tablename__ = "vazduh_po_satu"
    __table_args__ = (
        UniqueConstraint("iso3", "grad", "vrijeme", name="uq_vazduh"),
        Index("ix_vazduh_grad_vrijeme", "iso3", "grad", "vrijeme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    grad: Mapped[str] = mapped_column(String(64))
    vrijeme: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    european_aqi: Mapped[float | None] = mapped_column(Float, nullable=True)
    pm2_5: Mapped[float | None] = mapped_column(Float, nullable=True)
    pm10: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Zagađivač koji određuje indeks (najveći podindeks): pm2_5 / pm10 / no2 / o3 / so2
    glavni_zagadjivac: Mapped[str | None] = mapped_column(String(8), nullable=True)


class VazduhStanica(Baza):
    """Mjerenja PM2.5 na stanicama (WAQI), po satu, odvojeno od modela (vazduh_po_satu).

    WAQI daje samo posljednje mjerenje, pa se svako novo mjerenje dopisuje: tako se skuplja niz po satu.
    Ne briše se posle 10 dana (kao ostali živi podaci): služi za kasnije dopunjavanje dnevnog ritma.
    Samo za internu upotrebu: sirova istorija se ne prikazuje ni kroz API (pravila WAQI-ja).
    """

    __tablename__ = "vazduh_stanica"
    __table_args__ = (
        UniqueConstraint("stanica_id", "vrijeme", name="uq_vazduh_stanica"),
        Index("ix_vazduh_stanica_grad", "iso3", "grad", "vrijeme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    grad: Mapped[str] = mapped_column(String(64))
    stanica_id: Mapped[str] = mapped_column(String(16))  # WAQI uid
    vrijeme: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # vrijeme mjerenja kako ga stanica objavi, UTC
    us_aqi_pm2_5: Mapped[float] = mapped_column(Float)  # kako ga WAQI objavi (iaqi.pm25)
    pm2_5: Mapped[float] = mapped_column(Float)  # µg/m³, preračunato iz US AQI (EPA tabela iz config.py)
    izvor: Mapped[str] = mapped_column(String(16), default="stanica")  # 'stanica' (model je u vazduh_po_satu)
    preuzeto: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class VazduhRitam(Baza):
    """Uobičajeni dnevni ritam PM2.5 na stanici: medijana po satu u danu (lokalno vrijeme), po sezoni.

    Puni ga skripta backend/skripte/uvoz_ritma_vazduha.py iz satnih EEA podataka (gotov ritam, ne sirovi sati).
    """

    __tablename__ = "vazduh_ritam"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    grad: Mapped[str] = mapped_column(String(64), primary_key=True)
    sezona: Mapped[str] = mapped_column(String(8), primary_key=True)  # zima (nov–feb) / ljeto (jun–avg)
    sat: Mapped[int] = mapped_column(Integer, primary_key=True)  # 0–23, lokalno vrijeme (početak sata)
    medijana_pm2_5: Mapped[float] = mapped_column(Float)  # µg/m³
    broj_sati: Mapped[int] = mapped_column(Integer)  # koliko izmjerenih sati ulazi u medijanu
    period_od: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # prvo mjerenje u sezoni (UTC)
    period_do: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # posljednje mjerenje u sezoni (UTC)
    opis_perioda: Mapped[str] = mapped_column(String(64))  # npr. „jan–feb i nov 2026"
    stanica: Mapped[str] = mapped_column(String(16))  # EEA kod stanice, npr. ME0001A
    izvor: Mapped[str] = mapped_column(String(256))


class StrujaPreuzimanje(Baza):
    """Kad je proizvodnja struje za državu posljednji put preuzeta sa izvora i upisana (UTC). Jedno osvježavanje
    traje i po nekoliko minuta i države se upisuju jedna po jedna, pa se vrijeme preuzimanja prikazuje po državi."""
    __tablename__ = "struja_preuzimanja"

    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
    preuzeto: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Osvjezavanje(Baza):
    """Stanje osvježavanja po izvoru (struja, vazduh): kad je posljednji put pokušano i kad je uspjelo."""
    __tablename__ = "osvjezavanja"

    izvor: Mapped[str] = mapped_column(String(16), primary_key=True)
    posljednji_pokusaj: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    posljednji_uspjeh: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    poruka: Mapped[str] = mapped_column(String(1024), default="")


# ---------- Vijesti (RSS; čuva se ~60 dana) ----------

class RssIzvor(Baza):
    """RSS izvor vijesti (data/rss_izvori.csv). opsti = True: uzimaju se samo vijesti koje prođu filter tema."""
    __tablename__ = "rss_izvori"

    naziv: Mapped[str] = mapped_column(String(100), primary_key=True)
    url: Mapped[str] = mapped_column(String(500))
    sajt: Mapped[str] = mapped_column(String(200))
    jezik: Mapped[str] = mapped_column(String(8))  # en / sr / cnr
    # Država izvora (npr. MNE za crnogorske portale); vijest bez pogođene države dobija nju. Prazno = regionalni/EU
    drzava_izvora: Mapped[str | None] = mapped_column(String(8), nullable=True)
    opsti: Mapped[bool] = mapped_column(Boolean)
    # Da li se uz vijesti ovog izvora prikazuje slika (ne za izvore čija je slika uvijek logo).
    # Može biti prazno samo zbog dodavanja kolone u postojeću tabelu; prazno = da.
    slike: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    # Naziv izvora čiji su ovo prevodi (npr. srpsko izdanje engleskog portala): kad članak postoji u oba,
    # prikazuje se samo verzija iz ovog izvora (naš jezik). Prazno = nije prevod.
    prevod_od: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # (Kolona preskoci_cirilicu je ukinuta 12. 12. 2026: ćirilica se preskače u svim feedovima; u postojećoj
    # bazi kolona ostaje prazna i ne koristi se.)
    # Opšti izvor kod kojeg tema mora biti u naslovu (ne samo u opisu); prazno = ne
    tema_u_naslovu: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    redosljed: Mapped[int] = mapped_column(Integer, default=0)


class VijestTema(Baza):
    """Izraz za filter tema (data/vijesti_teme.csv): vijest iz opšteg izvora mora sadržati bar jedan.
    Izuzetak (npr. „Ministarstvo energetike") se briše iz teksta prije provjere, pa se sam ne računa kao tema."""
    __tablename__ = "vijesti_teme"

    izraz: Mapped[str] = mapped_column(String(100), primary_key=True)
    # Prazno samo zbog dodavanja kolone u postojeću tabelu; prazno = tema
    izuzetak: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class VijestPreskok(Baza):
    """Obrazac naslova koji nije vijest (data/vijesti_preskoci.csv): javni poziv, tender, čestitka, oglas za posao.
    Važi za sve izvore, bez razlike velikih i malih slova; `samo_na_pocetku` = samo kad naslov tako počinje;
    `i_u_opisu` = obrazac važi i za opis (npr. plaćeni sadržaj „Promoted Content")."""
    __tablename__ = "vijesti_preskoci"

    izraz: Mapped[str] = mapped_column(String(100), primary_key=True)
    samo_na_pocetku: Mapped[bool] = mapped_column(Boolean, default=False)
    # Prazno samo zbog dodavanja kolone u postojeću tabelu; prazno = ne
    i_u_opisu: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class Vijest(Baza):
    """Vijest iz RSS-a: naslov, kratak opis, adresa slike za pregled linka, link, izvor i datum
    (nikad cijeli tekst članka; slika se ne kopira, čuva se samo njena adresa na sajtu izvora)."""
    __tablename__ = "vijesti"
    __table_args__ = (Index("ix_vijesti_objavljeno", "objavljeno"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    link: Mapped[str] = mapped_column(String(1000), unique=True)  # bez utm_ parametara
    naslov: Mapped[str] = mapped_column(String(500))
    # Naslov bez velikih slova, dijakritika i interpunkcije: za prepoznavanje duplikata
    naslov_kljuc: Mapped[str] = mapped_column(String(500), index=True)
    opis: Mapped[str] = mapped_column(String(1000))  # očišćen od HTML-a; prikazuje se skraćen na ~200 znakova
    # Adresa slike (iz RSS-a ili og:image sa stranice članka), samo https://; prazno = bez slike
    slika_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    # Samo za izvore koji imaju par (rss_izvori.csv, prevod_od): link istog članka na drugom jeziku, iz
    # prekidača jezika na stranici članka. None = još nije provjereno, "" = provjereno, nema ga.
    link_drugog_jezika: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    izvor: Mapped[str] = mapped_column(String(100))  # RssIzvor.naziv
    jezik: Mapped[str] = mapped_column(String(8))
    objavljeno: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # UTC
    preuzeto: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class VijestKljucnaRijec(Baza):
    """Ključna riječ za označavanje vijesti po državi (data/vijesti_kljucne_rijeci.csv).

    vrsta = pojam: izraz koji označava državu; izuzetak: fraza koja se prije pretrage briše iz teksta, samo za
    tu državu (npr. „Georgia Power" za Gruziju).
    """
    __tablename__ = "vijesti_kljucne_rijeci"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso3: Mapped[str] = mapped_column(String(8))
    izraz: Mapped[str] = mapped_column(String(100))
    vrsta: Mapped[str] = mapped_column(String(10))  # pojam / izuzetak


class VijestDrzava(Baza):
    """Koju državu vijest pominje (jedna vijest može imati više država). Računa se iznova pri svakom
    osvježavanju vijesti, pa izmjena ključnih riječi važi i za stare vijesti."""
    __tablename__ = "vijesti_drzave"
    __table_args__ = (Index("ix_vijesti_drzave_iso3", "iso3"),)

    vijest_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    iso3: Mapped[str] = mapped_column(String(8), primary_key=True)
