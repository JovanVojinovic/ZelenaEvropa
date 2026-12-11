"""Pydantic modeli odgovora (prikazuju se u /docs kao API dokumentacija)."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class PokazateljOdgovor(BaseModel):
    kod: str = Field(description="Kod pokazatelja, npr. co2_po_stanovniku")
    naziv: str
    jedinica: str
    vece_je_bolje: bool = Field(description="Da li je veća vrijednost bolja za Zelenu agendu")
    zbirni: bool = Field(description="Zbirna veličina (ne poredi se sa agregatom EU)")
    na_mapi: bool = Field(description="Da li se pokazatelj nudi za bojenje mape")
    izvor: str
    opis: str


class DrzavaOdgovor(BaseModel):
    iso3: str
    iso2: str
    naziv: str
    ne_a3: str = Field(description="Kod u Natural Earth granicama (ADM0_A3)")
    status: str = Field(description="clanica_eu / zapadni_balkan / kandidat / van_eu")
    ima_struju_uzivo: bool = Field(description="false za države za koje izvor uopšte ne objavljuje struju uživo "
                                               "(Island, Turska, Malta, Ukrajina); frontend tada ne prikazuje kartice struje")


class VrijednostNaMapi(BaseModel):
    iso3: str
    naziv: str
    vrijednost: float
    godina: int
    rang: int = Field(description="1 = najbolja država među onima sa podatkom")


class ProsjekEu(BaseModel):
    vrijednost: float
    godina: int


class RazlogBezPodatka(BaseModel):
    iso3: str
    naziv: str
    razlog: str


class MapaOdgovor(BaseModel):
    pokazatelj: PokazateljOdgovor
    vrijednosti: list[VrijednostNaMapi]
    prosjek_eu: ProsjekEu | None = Field(description="Agregat EU27 iz izvora, posljednja godina")
    bez_podatka: list[str] = Field(description="Nazivi država za koje nema podatka")
    razlozi_bez_podatka: list[RazlogBezPodatka] = Field(
        default_factory=list, description="Države bez podatka sa razlogom (za tooltip na mapi)")


class PokazateljDrzave(BaseModel):
    pokazatelj: PokazateljOdgovor
    vrijednost: float | None
    godina: int | None
    prosjek_eu: ProsjekEu | None = Field(description="Prosjek EU za istu (ili najbližu raniju) godinu")
    razlika_posto: float | None = Field(description="Odstupanje od prosjeka EU u %")
    iznad_prosjeka: bool | None
    bolje_od_prosjeka: bool | None = Field(
        description="Smjer odstupanja: da li je vrijednost na boljoj strani prosjeka EU (bez praga)")
    ocjena: Literal["bolje", "blizu", "losije"] | None = Field(
        None, description="Ocjena prema prosjeku EU sa pragom ±10 % (kao boje mape): do 10 % razlike je 'blizu'")
    rang: int | None
    broj_drzava: int = Field(description="Broj država sa podatkom za rang")
    napomena: str | None = Field(None, description="Zašto nema podatka (npr. Eurostat i UK posle Brexita)")


class PanelDrzaveOdgovor(BaseModel):
    drzava: DrzavaOdgovor
    pokazatelji: list[PokazateljDrzave]


class TackaTrenda(BaseModel):
    godina: int
    vrijednost: float


class TrendOdgovor(BaseModel):
    iso3: str
    naziv: str
    pokazatelj: PokazateljOdgovor
    tacke: list[TackaTrenda]


# ---------- Put do 2030 ----------

class CiljOdgovor(BaseModel):
    vrijednost: float = Field(description="Ciljna vrijednost (u jedinici pokazatelja)")
    godina: int = Field(description="Ciljna godina")
    vrsta: str = Field(description="pojedinacni (obavezujući cilj, Energetska zajednica) / "
                                   "nacionalni_doprinos_NECP (indikativni doprinos članice EU zajedničkom cilju) / "
                                   "zajednicki_EU (obavezujući cilj EU kao cjeline)")
    izvor: str = Field(description="Pravni akt iz kojeg je cilj")
    link: str


class PoredjenjeEuOdgovor(BaseModel):
    """Prosjek EU27 naspram zajedničkog cilja EU (za poređenje)."""
    status: str
    cilj: CiljOdgovor
    posljednja_godina: int | None
    posljednja_vrijednost: float | None
    stvarni_tempo: float | None
    potreban_tempo: float | None
    procjena_cilj_godina: float | None
    godina_dostizanja: int | None


class PutDo2030Odgovor(BaseModel):
    iso3: str
    naziv: str
    pokazatelj: PokazateljOdgovor
    status: str = Field(description="ispunila / na_putu / blizu_cilja / kasni / nazaduje / premalo_podataka / "
                                    "nema_cilja / nema_podatka")
    cilj: CiljOdgovor | None
    posljednja_godina: int | None
    posljednja_vrijednost: float | None
    razlika_pp: float | None = Field(description="Cilj − posljednja vrijednost, u procentnim poenima")
    potreban_tempo: float | None = Field(description="Potreban rast udjela godišnje do ciljne godine (procentni poeni)")
    stvarni_tempo: float | None = Field(description="Nagib linearnog trenda posljednjih do 10 godina (procentni poeni godišnje)")
    procjena_cilj_godina: float | None = Field(description="Procjena za ciljnu godinu ako se tempo nastavi")
    godina_dostizanja: int | None = Field(description="Procijenjena godina kad trend pređe cilj")
    godine_tempa: list[int] | None = Field(description="Prva i posljednja godina iz kojih je računat tempo")
    tacke: list[TackaTrenda] = Field(description="Stvarne vrijednosti")
    trend: list[TackaTrenda] = Field(description="Procjena od posljednje godine do ciljne: posljednja vrijednost "
                                                "+ tempo × godine (prava linija)")
    pretpostavka: str
    osnova: str | None = Field(None, description="Rečenica sa osnovom statusa (tempo, potreban tempo, procjena)")
    eu: PoredjenjeEuOdgovor | None = Field(description="Prosjek EU27 naspram zajedničkog cilja EU od 42,5 %")


class StatusNaMapi(BaseModel):
    iso3: str
    naziv: str
    status: str
    posljednja_vrijednost: float | None
    posljednja_godina: int | None
    cilj: float | None
    vrsta_cilja: str | None
    osnova_kratko: str | None = Field(None, description="Tempo i potreban tempo, npr. „raste 0,9 %, treba 1,2 % godišnje\"")


class PutDo2030MapaOdgovor(BaseModel):
    pokazatelj: PokazateljOdgovor
    drzave: list[StatusNaMapi]
    pretpostavka: str
    granica_blizu_pp: float = Field(description="„Blizu cilja\": procjena za 2030. najviše ovoliko procentnih poena ispod cilja")
    eu: PoredjenjeEuOdgovor | None = Field(description="Prosjek EU27 naspram zajedničkog cilja EU od 42,5 %")


# ---------- Vremenska mašina ----------

class UzorOdgovor(BaseModel):
    iso3: str
    naziv: str
    godina_nivoa: int = Field(description="Godina kad je uzor bio na današnjem nivou izabrane države")
    vrijednost_nivoa: float
    godina_kasnije: int = Field(description="5–10 godina posle godina_nivoa")
    vrijednost_kasnije: float
    napredak: float = Field(description="Promjena u boljem smjeru od godina_nivoa do godina_kasnije")
    na_nivou: bool = Field(True, description="Vrijednost uzora u godina_nivoa je najviše 3 % od današnjeg nivoa; "
                                             "false: uzor je nivo „prešao\" (vidi godina_prije i vrijednost_prije)")
    godina_prije: int | None = Field(None, description="Posljednja godina prije prelaska, kad je uzor bio lošiji")
    vrijednost_prije: float | None = None
    tacke: list[TackaTrenda] = Field(description="Cijela serija uzora (za grafik pomjeren u vremenu)")


class VremenskaMasinaOdgovor(BaseModel):
    iso3: str
    naziv: str
    pokazatelj: PokazateljOdgovor
    status: str = Field(description="nadjena / najbolja / nema_uzora / nema_podatka / zbirni")
    godina: int | None
    vrijednost: float | None
    uzor: UzorOdgovor | None
    ostali: list[UzorOdgovor] = Field(description="Još do 3 države koje su bile na tom nivou")
    tacke: list[TackaTrenda] = Field(description="Serija izabrane države")


# ---------- Živi podaci: zajedničko ----------

class AzuriranoOdgovor(BaseModel):
    """Kad su podaci posljednji put uspješno preuzeti sa izvora (UTC)."""
    struja: datetime | None = Field(description="Posljednje preuzimanje struje (ENTSO-E, NESO, Energinet): kad je "
                                                "posljednja država dobila nove podatke")
    vazduh: datetime | None = Field(description="Posljednje uspješno preuzimanje sa Open-Meteo")


class GradOdgovor(BaseModel):
    iso3: str
    naziv: str
    lat: float
    lon: float
    glavni_grad: bool
    izvor: str = Field(description="Izvor koordinata (GeoNames)")


class KategorijaVazduhaOdgovor(BaseModel):
    kategorija: int = Field(description="1 = dobar … 6 = izuzetno loš")
    naziv: str
    aqi_od: float
    aqi_do: float | None = Field(description="None = bez gornje granice")


class MjeraStrujeOdgovor(BaseModel):
    vrijeme: datetime = Field(description="Početak sata (UTC)")
    intenzitet: float = Field(description="Ugljenični intenzitet, g CO₂e/kWh")
    udio_oie: float = Field(description="Udio obnovljivih izvora u proizvodnji, %")


class ProsjekEuSadaOdgovor(MjeraStrujeOdgovor):
    broj_drzava: int = Field(description="Broj članica EU sa podacima za taj sat")
    isti_sat: bool = Field(True, description="Prosjek je iz istog sata kao podatak države sa kojim se poredi; "
                                             "false: za taj sat nema prosjeka, pa je uzet najbliži raspoloživi "
                                             "(sat piše u `vrijeme`)")


class SadaEuOdgovor(BaseModel):
    serija: list[ProsjekEuSadaOdgovor] = Field(description="Prosjek članica EU za svaki sat posljednjih 7 dana "
                                                           "(samo sati sa podacima za bar 20 članica)")
    napomena: str


class VazduhSataOdgovor(BaseModel):
    vrijeme: datetime = Field(description="Početak sata (UTC)")
    european_aqi: float | None
    pm2_5: float | None = Field(description="µg/m³")
    pm10: float | None = Field(description="µg/m³")
    kategorija: int | None
    naziv_kategorije: str | None
    glavni_zagadjivac: str | None = Field(None, description="Zagađivač koji određuje indeks (najveći podindeks): "
                                                            "pm2_5 / pm10 / no2 / o3 / so2; prazno za stare podatke")


# ---------- Režim „Sada" na mapi ----------

class PokazateljSadaOdgovor(BaseModel):
    kod: str = Field(description="oie / intenzitet / vazduh")
    naziv: str
    jedinica: str
    vece_je_bolje: bool
    izvor: str
    opis: str


class VrijednostSadaOdgovor(BaseModel):
    iso3: str
    naziv: str
    vrijednost: float
    vrijeme: datetime = Field(description="Sat na koji se vrijednost odnosi (UTC)")
    vremenska_zona: str = Field(description="IANA zona države, za prikaz vremena po lokalnom vremenu")
    stariji_podatak: bool = Field(description="Posljednji potpuni sat se završio prije više od 3 sata: izvor za državu "
                                              "objavljuje sa zakašnjenjem")
    napomena: str | None = Field(None, description="Npr. „Velika Britanija, bez Sjeverne Irske.\" (izvor NESO)")
    napomena_starijeg_podatka: str | None = Field(None, description="Kad je podatak stariji: napomena sa stvarnim "
                                                                    "izvorom države (ENTSO-E, NESO ili Energinet)")
    prosjek_eu: ProsjekEuSadaOdgovor | None = Field(None, description="Prosjek EU iz istog sata kao vrijednost države "
                                                                     "(ili najbližeg raspoloživog), za poređenje")


class TackaVazduhaOdgovor(BaseModel):
    iso3: str
    drzava: str
    grad: str
    lat: float
    lon: float
    vazduh: VazduhSataOdgovor | None


class SadaMapaOdgovor(BaseModel):
    pokazatelj: PokazateljSadaOdgovor
    vrijednosti: list[VrijednostSadaOdgovor] = Field(description="Struja: posljednji potpuni sat po državi")
    prosjek_eu: ProsjekEuSadaOdgovor | None = Field(description="Prosjek članica EU ponderisan proizvodnjom, najnoviji "
                                                                "sat (za legendu); za poređenje svaka vrijednost ima svoj")
    bez_podatka: list[str] = Field(description="Nazivi država bez podataka")
    razlozi_bez_podatka: list["RazlogBezPodatka"] = Field(default_factory=list,
                                                         description="Struja: zašto država nema podatke")
    tacke: list[TackaVazduhaOdgovor] = Field(description="Vazduh: tačka na glavnom gradu svake države")
    kategorije: list[KategorijaVazduhaOdgovor]
    granica_starijeg_podatka_h: int = Field(description="Posle koliko sati (od kraja posljednjeg sata) je podatak stariji")
    napomena: str
    azurirano: AzuriranoOdgovor


# ---------- Panel države u režimu „Sada" ----------

class IzvorStrujeOdgovor(BaseModel):
    izvor: str = Field(description="ENTSO-E šifra, npr. B16")
    naziv: str
    mw: float | None = Field(description="Prosjek MW u satu (= MWh); None kad izvor daje samo udjele (NESO)")
    udio: float | None = Field(description="Udio u proizvodnji koja ulazi u račun, %; None za izuzete izvore")
    obnovljiv: bool
    ukljucen: bool = Field(description="False: skladištenje i reverzibilne HE, ne ulaze u intenzitet ni udio OIE")


class StrujaDrzaveOdgovor(BaseModel):
    ima_podatke: bool
    posljednji_sat: MjeraStrujeOdgovor | None = Field(description="Posljednji potpuni izmjereni sat")
    stariji_podatak: bool = Field(description="Posljednji potpuni sat se završio prije više od 3 sata")
    stariji_od_dana: bool = Field(False, description="Posljednji potpuni sat se završio prije više od 24 sata: "
                                                     "panel umjesto „Uživo\" pokazuje „Stariji podatak\"")
    napomena_starijeg_podatka: str | None = Field(description="Tekst za prikaz kad je podatak stariji")
    po_izvorima: list[IzvorStrujeOdgovor] = Field(description="Proizvodnja po izvorima u posljednjem satu")
    serija: list[MjeraStrujeOdgovor] = Field(description="Posljednjih 7 dana, po satu")
    prosjek_eu: ProsjekEuSadaOdgovor | None = Field(description="Prosjek EU iz istog sata kao posljednji potpuni sat "
                                                                "države (ili najbližeg raspoloživog)")
    preuzeto: datetime | None = Field(None, description="Kad je proizvodnja ove države posljednji put preuzeta (UTC)")
    izvor: str
    napomena: str


class VazduhDrzaveOdgovor(BaseModel):
    grad: str
    ima_podatke: bool
    sada: VazduhSataOdgovor | None
    serija: list[VazduhSataOdgovor] = Field(description="Posljednjih 7 dana do sadašnjeg sata")
    izvor: str
    napomena: str


class SadaDrzavaOdgovor(BaseModel):
    iso3: str
    naziv: str
    vremenska_zona: str
    struja: StrujaDrzaveOdgovor
    vazduh: VazduhDrzaveOdgovor
    kategorije: list[KategorijaVazduhaOdgovor]
    granica_starijeg_podatka_h: int
    azurirano: AzuriranoOdgovor


# ---------- „Moj dan" ----------

class SatPrognozeStrujeOdgovor(BaseModel):
    vrijeme: datetime = Field(description="Početak sata (UTC)")
    intenzitet: float = Field(description="Procjena intenziteta, g CO₂e/kWh")
    udio_vjetra_i_sunca: float | None = Field(description="Prognoza: (vjetar + sunce) / potrošnja, %; None kod metode „profil“")
    metoda: str = Field(description="prognoza = prognoza vjetra i sunca + dnevni ritam ostatka miksa; "
                                    "profil = samo dnevni ritam (država nema prognozu vjetra i sunca)")
    izmjereno: float | None = Field(description="Izmjereni intenzitet za sat koji je prošao (ako postoji)")
    zeleni: bool
    prljavi: bool = Field(description="Među 25 % najprljavijih sati tog dana (i iznad dnevnog prosjeka)")
    proslo: bool = Field(description="Sat je već prošao")


class IntervalOdgovor(BaseModel):
    od: datetime
    do: datetime


class UredjajOdgovor(BaseModel):
    kod: str
    naziv: str
    opis: str
    potrosnja_kwh: float
    izvor: str
    link: str
    co2_sada_g: float | None = Field(description="kWh × intenzitet sada")
    co2_najzeleniji_g: float | None = Field(description="kWh × procijenjeni intenzitet u najzelenijem satu")
    co2_najprljaviji_g: float | None = Field(description="kWh × procijenjeni intenzitet u najprljavijem satu današnjeg dana")
    usteda_g: float | None = Field(description="Ušteda ako se sačeka najzeleniji sat (0 ako je sada najbolje)")
    co2_prosjek_eu_g: float | None = Field(description="kWh × prosječan intenzitet EU (isti prosjek kao `prosjek_eu`)")


class StrujaMogDanaOdgovor(BaseModel):
    ima_podatke: bool = Field(description="Ima izmjerenu proizvodnju")
    ima_prognozu: bool = Field(description="Država ima prognozu vjetra i sunca na ENTSO-E")
    ima_prognozu_za_sjutra: bool = Field(description="Procjena postoji i za sjutrašnji dan")
    napomena_sjutra: str | None = Field(description="Tekst kad sjutrašnja prognoza još nije stigla")
    sada: MjeraStrujeOdgovor | None = Field(description="Posljednji potpuni izmjereni sat")
    stariji_podatak: bool = Field(description="Posljednji potpuni sat se završio prije više od 3 sata (tada je "
                                              "„sada\" procjena za tekući sat)")
    napomena_starijeg_podatka: str | None
    preuzeto: datetime | None = Field(None, description="Kad je proizvodnja ove države posljednji put preuzeta (UTC)")
    intenzitet_sada: float | None = Field(description="Intenzitet za utičnicu: procjena za tekući sat (ista metoda kao za "
                                                      "najzeleniji sat); ako procjene nema, posljednji izmjereni sat")
    intenzitet_sada_je_procjena: bool
    prosjek_eu: ProsjekEuSadaOdgovor | None = Field(description="Prosjek EU za poređenje, iz sata vrijednosti „sada\" "
                                                                "(izmjereni sat ili, kad je to procjena, tekući sat), "
                                                                "a ako za njega nema prosjeka, iz najbližeg raspoloživog")
    prosjek_eu_izmjereni: ProsjekEuSadaOdgovor | None = Field(
        None, description="Prosjek EU iz posljednjeg izmjerenog sata države (za poređenje udjela OIE iz `sada`); "
                          "ako za njega nema prosjeka, iz najbližeg raspoloživog")
    prognoza: list[SatPrognozeStrujeOdgovor] = Field(description="Danas (i sjutra, ako ima procjenu) po lokalnom vremenu")
    zeleni_intervali: list[IntervalOdgovor] = Field(description="Uzastopni zeleni sati spojeni u intervale")
    dan_perioda: date | None = Field(None, description="Dan koji gledaju kartica „Kad uključiti\" i utičnica (lokalno): "
                                                       "danas dok ima zelenih sati od sada, inače sjutra")
    najzeleniji_sat: SatPrognozeStrujeOdgovor | None = Field(description="Najčistiji sat u `dan_perioda`, od sadašnjeg sata")
    prljavi_intervali: list[IntervalOdgovor] = Field(description="Uzastopni najprljaviji sati spojeni u intervale")
    najprljaviji_sat: SatPrognozeStrujeOdgovor | None = Field(description="Najprljaviji sat u `dan_perioda` (cijeli lokalni dan, i sati koji su prošli)")
    mala_razlika: bool = Field(description="Najzeleniji sat je manje od 10 % čistiji od sada (medijana greške procjene "
                                           "je ~8 %): „razlika je mala, nije vrijedno čekanja\"")
    napomena_razlike: str | None
    objasnjenje_razlike: str | None = Field(None, description="Zašto su najprljaviji sati prljaviji, iz izmjerene "
                                                              "proizvodnje po izvorima (posljednjih 7 dana, isti sati u "
                                                              "danu); prazno kad podaci to jasno ne pokazuju")
    napomena_cijene: str = Field("", description="CO₂ nije isto što i cijena struje")
    uticnica: list[UredjajOdgovor]
    pretpostavka: str
    faktor_uskladjivanja: float | None = Field(
        description="Procjene su pomnožene ovim faktorom: prosjek (izmjereno ÷ procijenjeno) za posljednjih do 6 "
                    "potpunih izmjerenih sati, ograničen na 0,7–1,3. None: bez usklađivanja (posljednji potpuni sat "
                    "stariji od 12 h ili nema podataka)")
    izvor: str
    napomena: str


class SavjetOdgovor(BaseModel):
    kategorija: int
    naziv: str
    opsta_populacija: str
    osjetljive_grupe: str
    osjetljive_grupe_su: str
    izvor: str
    napomena: str


class NajboljiVazduhOdgovor(BaseModel):
    od: datetime
    do: datetime
    najnizi_aqi: float


class MjerenjeStaniceOdgovor(BaseModel):
    stanica: str = Field(description="Naziv stanice, npr. Podgorica UB")
    stanica_id: str = Field(description="WAQI uid stanice (ručno upareno u data/gradovi.csv)")
    vrijeme: datetime = Field(description="Vrijeme posljednjeg mjerenja kako ga stanica objavi (UTC)")
    starost_h: float = Field(description="Koliko je sati prošlo od mjerenja (najviše 4, inače se prikazuje model)")
    pm2_5: float = Field(description="PM2.5 u µg/m³, preračunato iz US AQI (EPA tabela)")
    us_aqi_pm2_5: float = Field(description="US AQI za PM2.5 kako ga objavljuje WAQI")
    european_aqi: float = Field(description="Evropski indeks iz PM2.5 posljednjeg sata (iste granice kao model)")
    kategorija: int | None
    naziv_kategorije: str | None
    prosjek_24h_pm2_5: float | None = Field(description="Prosjek PM2.5 za 24 h do posljednjeg mjerenja (µg/m³); "
                                                        "prazno dok nema bar 18 od 24 sata")
    sati_u_prosjeku: int = Field(description="Broj izmjerenih sati u posljednja 24 h")
    epa_tabela: str = Field(description="EPA tabela za preračun US AQI -> µg/m³ (2024 ili 2012)")
    izvor: str
    napomena: str


class SatRitmaOdgovor(BaseModel):
    sat: int = Field(description="Lokalni sat u danu (0–23, početak sata)")
    medijana_pm2_5: float = Field(description="Medijana PM2.5 u tom satu (µg/m³)")
    european_aqi: float = Field(description="Evropski indeks iz medijane (iste granice kao model)")
    kategorija: int | None = Field(None, description="EEA kategorija indeksa (1–6), za boju stubića")
    naziv_kategorije: str | None = None
    vrijeme: datetime | None = Field(None, description="Početak tog lokalnog sata danas (UTC), za grafik dana")


class RitamOdgovor(BaseModel):
    sezona: str = Field(description="zima (nov–feb) ili ljeto (jun–avg)")
    najbolji_od: int | None = Field(description="Početak najboljeg prozora od 3 sata (lokalni sat, 0–23)")
    najbolji_do: int | None = Field(description="Kraj najboljeg prozora (lokalni sat, 3–24)")
    najgori_od: int | None
    najgori_do: int | None
    mala_razlika: bool = Field(description="Najbolji i najgori sat se razlikuju za manje od 10 bodova indeksa")
    sati: list[SatRitmaOdgovor]
    opis_perioda: str = Field(description="Period mjerenja, npr. „jan–feb i nov 2026\"")
    stanica: str = Field(description="EEA kod stanice")
    izvor: str
    napomena: str


class MjerenjeDanasOdgovor(BaseModel):
    vrijeme: datetime = Field(description="Vrijeme mjerenja (UTC)")
    pm2_5: float = Field(description="PM2.5 µg/m³ (preračunato iz US AQI)")
    european_aqi: float = Field(description="Evropski indeks iz PM2.5")


class VazduhMogDanaOdgovor(BaseModel):
    ima_podatke: bool
    izvor_sada: str = Field("model", description="Šta se prikazuje kao trenutno stanje: 'stanica' (svježe "
                                                 "mjerenje, najviše 4 h staro) ili 'model'")
    sada: VazduhSataOdgovor | None = Field(description="Model za tekući sat (uvijek model; mjerenje je u `stanica`)")
    stanica: MjerenjeStaniceOdgovor | None = Field(None, description="Svježe mjerenje stanice; prazno ako grad nema "
                                                                     "stanicu ili je mjerenje starije od 4 h")
    ima_stanicu: bool = Field(False, description="Grad ima ručno uparenu stanicu (i kad mjerenje trenutno nije svježe)")
    savjet: SavjetOdgovor | None = Field(description="Savjet za kategoriju koja se prikazuje (stanica ili model)")
    prognoza: list[VazduhSataOdgovor] = Field(description="Model, danas i sjutra po lokalnom vremenu")
    najbolji_danas: NajboljiVazduhOdgovor | None = Field(description="Uzastopni sati sa najnižim indeksom u ostatku "
                                                                     "dana, po prognozi modela")
    najbolji_samo_prozor: bool = Field(False, description="true kad se prikazuje mjerenje stanice: prikazuje se samo "
                                                          "vremenski prozor, bez indeksa iz modela")
    napomena_najboljeg: str | None = None
    mjerenja_danas: list[MjerenjeDanasOdgovor] = Field(
        [], description="Današnja mjerenja stanice (od lokalne ponoći do sada), za grafik uz ritam. Samo današnji dan: "
                        "arhiva mjerenja se ne izlaže (pravila WAQI-ja)")
    ritam: RitamOdgovor | None = Field(None, description="Uobičajeni dnevni ritam PM2.5 sa stanice za tekuću sezonu (medijana po satu); prazno za gradove bez stanice i u prelaznim mjesecima")
    izvor: str
    napomena: str


class MojDanOdgovor(BaseModel):
    drzava: DrzavaOdgovor
    vremenska_zona: str
    grad: GradOdgovor
    struja: StrujaMogDanaOdgovor
    vazduh: VazduhMogDanaOdgovor
    kategorije: list[KategorijaVazduhaOdgovor]
    granica_starijeg_podatka_h: int
    azurirano: AzuriranoOdgovor


# ---------- Osvježavanje ----------

class StanjeOsvjezavanjaOdgovor(BaseModel):
    izvor: str
    posljednji_pokusaj: datetime | None
    posljednji_uspjeh: datetime | None
    poruka: str
    u_toku: bool = Field(description="Osvježavanje upravo traje")
    uspjesno: bool | None = Field(description="Posljednji završeni pokušaj je uspio (None dok traje ili ako pokušaja nije bilo)")


class OsvjeziOdgovor(BaseModel):
    pokrenuto: list[str] = Field(description="Izvori za koje je osvježavanje pokrenuto u pozadini")
    vec_radi: list[str] = Field(description="Izvori koji se već osvježavaju")


# ---------- Vijesti ----------

class IzvorVijestiOdgovor(BaseModel):
    naziv: str = Field(description="Naziv za prikaz, bez oznake jezika feeda")
    sajt: str = Field(description="Adresa sajta izvora")
    jezik: str = Field(description="en = engleski, sr = srpski, cnr = crnogorski")
    drzava_izvora: str | None = Field(description="ISO3 države izvora (npr. MNE); prazno za regionalne i evropske izvore")
    opsti: bool = Field(description="Opšti portal: uzimaju se samo vijesti koje prođu filter tema")


class VijestOdgovor(BaseModel):
    id: int
    naslov: str
    opis: str = Field(description="Kratak opis iz RSS-a, očišćen od HTML-a i skraćen na ~200 znakova")
    link: str = Field(description="Link ka originalnom članku (cijela vijest je samo na sajtu izvora)")
    slika_url: str | None = Field(None, description="Adresa slike za pregled linka koju objavljuje izvor (https://; "
                                  "učitava se direktno sa sajta izvora, ne kopira se). None = bez slike")
    izvor: str
    jezik: str
    objavljeno: datetime = Field(description="Vrijeme objave (UTC)")
    drzave: list[str] = Field(default_factory=list, description="ISO3 država koje vijest pominje (ključne riječi)")
    grupa: str = Field("evropa", description="crna_gora / zapadni_balkan / evropa: grupa za redosljed")


class VijestiOdgovor(BaseModel):
    drzava: str | None = Field(description="ISO3 izabrane države; None = sve države")
    naziv_drzave: str | None
    vijesti: list[VijestOdgovor]
    ukupno: int = Field(description="Ukupan broj vijesti za filter (za „Prikaži još“)")
    novih_7_dana: int = Field(description="Broj vijesti objavljenih u posljednjih 7 dana (za filter)")
    azurirano: datetime | None = Field(description="Kad su vijesti posljednji put uspješno preuzete (UTC)")
    napomena: str


# ---------- Zagonetka „Pogodi državu" ----------

class LinkTragaOdgovor(BaseModel):
    """Gdje se trag provjerava („Traži na sajtu →"): parametri adrese /mapa. Nikad ne sadrži traženu državu."""
    rezim: Literal["godisnje", "sada"] = "godisnje"
    pokazatelj: str | None = Field(None, description="Kod pokazatelja na mapi, `put_do_2030`, ili `oie`/`intenzitet` u režimu Sada")
    drzava: str | None = Field(None, description="Imenovana država čiji panel treba otvoriti (nikad tražena)")
    kartica: str | None = Field(None, description="Kartica panela: pregled / trend / vremeplov")
    tabela: bool = Field(False, description="Otvoriti i tabelu ispod mape")
    poredi: str | None = Field(None, description="Režim Sada: država (ISO3) ili `EU` čija se linija dodaje na "
                                                 "grafik 7 dana u panelu svake države (provjera traga uživo)")


class TragOdgovor(BaseModel):
    redni: int = Field(description="1–6")
    kljuc: str = Field(description="Opis traga za ponovno slanje (ne otkriva traženu državu)")
    vrsta: str = Field(description="eu / rang / poredi / vremeplov / put / status / trend / uzor / uzivo_mapa / "
                                   "uzivo_izvori / susjed / slovo")
    tekst: str
    kratko: str = Field(description="Kratka verzija traga za jedan red (kartica na mapi), najviše 32 znaka")
    uzivo: bool = Field(description="Trag iz podataka uživo (važi u svakom od posljednja 24 sata)")
    iz_panela: bool = Field(description="Provjerava se u panelu kandidata (dozvoljeno tek kad odgovara ≤ 7 država)")
    odgovara: int = Field(description="Koliko država odgovara svim tragovima do ovog (bez pogađanja)")
    link: LinkTragaOdgovor
    zamjenjuje: str | None = Field(None, description="Ključ ranije otkrivenog traga uživo koji više ne važi i "
                                                     "koji ovaj trag zamjenjuje")


class NauceniTragOdgovor(BaseModel):
    redni: int
    tekst: str
    detalj: str = Field(description="Stvarna vrijednost tražene države (npr. „Obnovljivi izvori: 36,7 %, 13. od 37\")")
    link: LinkTragaOdgovor = Field(description="Panel tražene države sa tim pokazateljem")


class RjesenjeOdgovor(BaseModel):
    iso3: str
    naziv: str
    nauceno: list[NauceniTragOdgovor] = Field(description="Svi otkriveni tragovi sa vrijednošću tražene države")


class StanjeZagonetkeOdgovor(BaseModel):
    broj: int | None = Field(description="Broj dnevne zagonetke (null u režimu Vježbaj)")
    datum: str | None = Field(description="Dan dnevne zagonetke (YYYY-MM-DD, po vremenu u Podgorici)")
    vjezba: str | None = Field(description="Token igre u režimu Vježbaj")
    ukupno_drzava: int
    najvise_listica: int
    listici: int = Field(description="Preostali listići (= rezultat na kraju)")
    tragovi: list[TragOdgovor] = Field(description="Do sada otkriveni tragovi (1 + pogrešni pokušaji + pomoći, najviše 6)")
    odgovara: int = Field(description="Koliko država odgovara svim otkrivenim tragovima i nije već pogrešno pogađano")
    pomoc_dozvoljena: bool
    kraj: bool
    pogodjeno: bool
    rjesenje: RjesenjeOdgovor | None = Field(description="Samo na kraju igre")
    sljedeca: datetime = Field(description="Kad počinje sljedeća dnevna zagonetka (ponoć u Podgorici, UTC)")


class PokusajOdgovor(BaseModel):
    pokusaj: str
    naziv: str
    tacno: bool
    km: float | None = Field(description="Udaljenost glavnih gradova (pogođena → tražena), u km; null kad je tačno")
    smjer_stepeni: float | None = Field(description="Smjer od pogođene ka traženoj državi (0 = sjever, 90 = istok)")
    smjer: str | None = Field(description="sjever / sjeveroistok / … / sjeverozapad")
    stanje: StanjeZagonetkeOdgovor


class VjezbaOdgovor(BaseModel):
    vjezba: str = Field(description="Token nove igre u režimu Vježbaj (država se iz njega izvodi na serveru)")


class StanjeZagonetkeZahtjev(BaseModel):
    broj: int | None = Field(None, description="Broj dnevne zagonetke (podrazumijevano današnja; dozvoljena i jučerašnja)")
    vjezba: str | None = Field(None, description="Token igre u režimu Vježbaj; tada se `broj` ne koristi")
    ref: str | None = Field(None, description="ISO3 države koju je korisnik izabrao (može biti referenca u poređenju)")
    otkriveni: list[str] = Field([], description="Ključevi već prikazanih tragova, redom (da ostanu isti)")
    pogresni: list[str] = Field([], description="ISO3 pogrešno pogađanih država, redom")
    pomoci: int = Field(0, ge=0, le=5, description="Koliko puta je korišćena „Pomoć\"")
    pogodjena: str | None = Field(None, description="ISO3 pogođene države (za ponovni prikaz kraja igre)")


class PokusajZahtjev(StanjeZagonetkeZahtjev):
    pokusaj: str = Field(description="ISO3 države koju korisnik pogađa")
