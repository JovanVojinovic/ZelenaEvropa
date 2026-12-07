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
