"""Pydantic modeli odgovora (prikazuju se u /docs kao API dokumentacija)."""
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


class VrijednostNaMapi(BaseModel):
    iso3: str
    naziv: str
    vrijednost: float
    godina: int
    rang: int = Field(description="1 = najbolja država među onima sa podatkom")


class ProsjekEu(BaseModel):
    vrijednost: float
    godina: int


class MapaOdgovor(BaseModel):
    pokazatelj: PokazateljOdgovor
    vrijednosti: list[VrijednostNaMapi]
    prosjek_eu: ProsjekEu | None = Field(description="Agregat EU27 iz izvora, posljednja godina")
    bez_podatka: list[str] = Field(description="Nazivi država za koje nema podatka")


class PokazateljDrzave(BaseModel):
    pokazatelj: PokazateljOdgovor
    vrijednost: float | None
    godina: int | None
    prosjek_eu: ProsjekEu | None = Field(description="Prosjek EU za istu (ili najbližu raniju) godinu")
    razlika_posto: float | None = Field(description="Odstupanje od prosjeka EU u %")
    iznad_prosjeka: bool | None
    bolje_od_prosjeka: bool | None = Field(description="Da li je odstupanje dobro za Zelenu agendu")
    rang: int | None
    broj_drzava: int = Field(description="Broj država sa podatkom za rang")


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
    potreban_tempo: float | None = Field(description="Potreban rast u p.p. godišnje do ciljne godine")
    stvarni_tempo: float | None = Field(description="Nagib linearnog trenda posljednjih do 10 godina (p.p./god.)")
    procjena_cilj_godina: float | None = Field(description="Procjena za ciljnu godinu ako se tempo nastavi")
    godina_dostizanja: int | None = Field(description="Procijenjena godina kad trend pređe cilj")
    godine_tempa: list[int] | None = Field(description="Prva i posljednja godina iz kojih je računat tempo")
    tacke: list[TackaTrenda] = Field(description="Stvarne vrijednosti")
    trend: list[TackaTrenda] = Field(description="Prava trenda, produžena do ciljne godine (procjena)")
    pretpostavka: str
    eu: PoredjenjeEuOdgovor | None = Field(description="Prosjek EU27 naspram zajedničkog cilja EU od 42,5 %")


class StatusNaMapi(BaseModel):
    iso3: str
    naziv: str
    status: str
    posljednja_vrijednost: float | None
    posljednja_godina: int | None
    cilj: float | None
    vrsta_cilja: str | None


class PutDo2030MapaOdgovor(BaseModel):
    pokazatelj: PokazateljOdgovor
    drzave: list[StatusNaMapi]
    pretpostavka: str
    granica_blizu_pp: float = Field(description="„Blizu cilja\": procjena za 2030. najviše ovoliko p.p. ispod cilja")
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
