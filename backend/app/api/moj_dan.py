"""Ruta „Moj dan": struja (sada, zeleni sati, Tvoja utičnica) i vazduh (indeks, savjet, najbolji vazduh danas)
za izabranu državu i grad. Država i grad dolaze iz pregledača (nema naloga); sve se čita iz baze.
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.sada import (
    IZVOR_STRUJE, IZVOR_VAZDUHA, NAPOMENA_STRUJE, NAPOMENA_VAZDUHA, azurirano, kategorije_odgovor, mjera_odgovor,
    vazduh_odgovor,
)
from app.api.sheme import (
    DrzavaOdgovor, GradOdgovor, IntervalOdgovor, MojDanOdgovor, NajboljiVazduhOdgovor, SatPrognozeStrujeOdgovor,
    SavjetOdgovor, StrujaMogDanaOdgovor, UredjajOdgovor, VazduhMogDanaOdgovor,
)
from app.citanje_zivih import (
    ZASTARJELO_SATI, prognoza_drzave, sati_proizvodnje, u_kategorije, ucitaj_faktore, ucitaj_kategorije,
    vazduh_grada, zastarjelo,
)
from app.db import daj_sesiju
from app.modeli import Grad, Uredjaj
from app.osvjezavanje import pokreni_ako_zastarjelo
from app.servisi.struja import (
    PERCENTIL_ZELENIH, SATI_ZA_SASTAV_OSTATKA, ProcjenaSata, co2_grama, intenzitet_ostatka, najzeleniji_sat,
    procijeni_sate, serija_mjera, usteda_ako_se_saceka, zeleni_sati,
)
from app.servisi.vazduh import TOLERANCIJA_AQI, kategorija_za, najbolji_vazduh
from app.vrijeme import SAT, granice_dana, lokalni_dan, pocetak_sata, sada_utc, zona

ruter = APIRouter(prefix="/api", tags=["Moj dan"])

PRETPOSTAVKA_STRUJE = (
    f"Procjena za naredne sate: dio miksa bez vjetra i sunca (voda, ugalj, gas, nuklearna…) zadržava sastav iz "
    f"posljednjih {SATI_ZA_SASTAV_OSTATKA} izmjerenih sati, a udio vjetra i sunca je (prognoza vjetra + sunca) / "
    f"prognoza potrošnje (ENTSO-E, dan unaprijed). Zeleni sati: udio vjetra i sunca među "
    f"{100 - PERCENTIL_ZELENIH} % najvećih u tom danu i iznad dnevnog prosjeka."
)
OSJETLJIVE_GRUPE = "odrasli i djeca sa problemima disanja i odrasli sa srčanim oboljenjima"
NAPOMENA_SAVJETA = ("Preporuke: Evropska agencija za životnu sredinu (EEA), prevod naš. "
                    "Opšta smjernica, ne medicinski savjet.")


def zeleni_intervali(zeleni: set) -> list[IntervalOdgovor]:
    """Spaja uzastopne zelene sate u intervale od–do."""
    intervali: list[IntervalOdgovor] = []
    for sat in sorted(zeleni):
        if intervali and intervali[-1].do == sat:
            intervali[-1].do = sat + SAT
        else:
            intervali.append(IntervalOdgovor(od=sat, do=sat + SAT))
    return intervali


def sat_odgovor(p: ProcjenaSata, zeleni: set, sada) -> SatPrognozeStrujeOdgovor:
    return SatPrognozeStrujeOdgovor(
        vrijeme=p.vrijeme, udio_vjetra_i_sunca=round(p.udio_vjetra_i_sunca, 1),
        intenzitet=round(p.intenzitet, 1) if p.intenzitet is not None else None,
        zeleni=p.vrijeme in zeleni, proslo=p.vrijeme + SAT <= sada)


@ruter.get(
    "/moj-dan",
    response_model=MojDanOdgovor,
    summary="Moj dan: struja i vazduh za izabranu državu i grad",
    description=(
        "Struja (nivo države): posljednji izmjereni sat (intenzitet, udio OIE), procjena po satu za danas i sjutra "
        "(po lokalnom vremenu države) sa zelenim satima, najzeleniji sat i „Tvoja utičnica\" (CO₂ radnje sada, u "
        "najzelenijem satu i ušteda). Vazduh (izabrani grad): evropski indeks i PM2.5 za tekući sat, savjet EEA za "
        "opštu populaciju i osjetljive grupe, prognoza po satu i „najbolji vazduh danas\" (uzastopni sati sa indeksom "
        f"najviše {TOLERANCIJA_AQI} iznad najnižeg u ostatku dana). Bez `grad` uzima se glavni grad."
    ),
)
def moj_dan(drzava: str = Query(..., description="ISO3 kod države, npr. MNE"),
            grad: str | None = Query(None, description="Naziv grada sa liste /api/gradovi, npr. Pljevlja"),
            sesija: Session = Depends(daj_sesiju)):
    pokreni_ako_zastarjelo(sesija)
    d = nadji_drzavu(sesija, drzava)
    gradovi = list(sesija.scalars(select(Grad).where(Grad.iso3 == d.iso3)))
    if grad:
        izabrani = next((g for g in gradovi if g.naziv.lower() == grad.strip().lower()), None)
        if izabrani is None:
            raise HTTPException(404, f"Grad „{grad}\" nije na listi za {d.naziv}")
    else:
        izabrani = next((g for g in gradovi if g.glavni_grad), None)
        if izabrani is None:
            raise HTTPException(404, f"Za {d.naziv} nema gradova")

    tz = zona(d.vremenska_zona)
    sada = sada_utc()
    danas = lokalni_dan(sada, tz)
    od, kraj_danas = granice_dana(danas, tz)
    _, do = granice_dana(danas + timedelta(days=1), tz)
    faktori = ucitaj_faktore(sesija)
    savjeti = ucitaj_kategorije(sesija)
    kategorije = u_kategorije(savjeti)

    # ---------- Struja ----------
    sirovo = sati_proizvodnje(sesija, sada - timedelta(days=2), d.iso3).get(d.iso3, {})
    serija = serija_mjera(sirovo, faktori)
    posljednji = max(serija) if serija else None
    posljednji_sati = [sirovo[s] for s in sorted(serija)[-SATI_ZA_SASTAV_OSTATKA:]]
    procjene = procijeni_sate(prognoza_drzave(sesija, d.iso3, od, do),
                              intenzitet_ostatka(posljednji_sati, faktori) if posljednji_sati else None, faktori)
    zeleni = zeleni_sati(procjene, tz)
    najzeleniji = najzeleniji_sat(procjene, sada)

    # Intenzitet „sada" za utičnicu: izmjeren ako je svjež, inače procjena za tekući sat
    intenzitet_sada, je_procjena = None, False
    if posljednji and not zastarjelo(posljednji):
        intenzitet_sada = serija[posljednji].intenzitet
    else:
        tekuca = next((p for p in procjene if p.vrijeme == pocetak_sata(sada)), None)
        if tekuca and tekuca.intenzitet is not None:
            intenzitet_sada, je_procjena = tekuca.intenzitet, True

    uticnica = []
    for u in sesija.scalars(select(Uredjaj).order_by(Uredjaj.redosljed)):
        sada_g = co2_grama(u.potrosnja_kwh, intenzitet_sada) if intenzitet_sada is not None else None
        najbolje_g = co2_grama(u.potrosnja_kwh, najzeleniji.intenzitet) if najzeleniji else None
        usteda = (usteda_ako_se_saceka(u.potrosnja_kwh, intenzitet_sada, najzeleniji.intenzitet)
                  if sada_g is not None and najzeleniji else None)
        uticnica.append(UredjajOdgovor(
            kod=u.kod, naziv=u.naziv, opis=u.opis, potrosnja_kwh=u.potrosnja_kwh, izvor=u.izvor, link=u.link,
            co2_sada_g=round(sada_g, 1) if sada_g is not None else None,
            co2_najzeleniji_g=round(najbolje_g, 1) if najbolje_g is not None else None,
            usteda_g=round(usteda, 1) if usteda is not None else None))

    if not d.eic:
        napomena_struje = "Država nema podatke na ENTSO-E platformi."
    elif not serija and not procjene:
        napomena_struje = "ENTSO-E trenutno nema podataka o struji za ovu državu."
    else:
        napomena_struje = NAPOMENA_STRUJE
    struja = StrujaMogDanaOdgovor(
        ima_podatke=bool(serija), ima_prognozu=bool(procjene),
        sada=mjera_odgovor(posljednji, serija[posljednji]) if posljednji else None,
        zastarjelo=zastarjelo(posljednji),
        intenzitet_sada=round(intenzitet_sada, 1) if intenzitet_sada is not None else None,
        intenzitet_sada_je_procjena=je_procjena,
        prognoza=[sat_odgovor(p, zeleni, sada) for p in procjene],
        zeleni_intervali=zeleni_intervali(zeleni),
        najzeleniji_sat=sat_odgovor(najzeleniji, zeleni, sada) if najzeleniji else None,
        uticnica=uticnica, pretpostavka=PRETPOSTAVKA_STRUJE,
        izvor=IZVOR_STRUJE + "; prognoza potrošnje i vjetra/sunca za dan unaprijed (ENTSO-E)",
        napomena=napomena_struje,
    )

    # ---------- Vazduh ----------
    sati = vazduh_grada(sesija, d.iso3, izabrani.naziv, od, do)
    tekuci = next((s for s in sati if s.vrijeme == pocetak_sata(sada)), None)
    k = kategorija_za(tekuci.european_aqi, kategorije) if tekuci else None
    savjet = next((s for s in savjeti if k and s.kategorija == k.broj), None)
    najbolji = najbolji_vazduh([(s.vrijeme, s.european_aqi) for s in sati
                                if pocetak_sata(sada) <= s.vrijeme < kraj_danas])
    vazduh = VazduhMogDanaOdgovor(
        ima_podatke=any(s.european_aqi is not None for s in sati),
        sada=vazduh_odgovor(tekuci, kategorije),
        savjet=SavjetOdgovor(
            kategorija=savjet.kategorija, naziv=savjet.naziv, opsta_populacija=savjet.savjet_opsta_populacija,
            osjetljive_grupe=savjet.savjet_osjetljive_grupe, osjetljive_grupe_su=OSJETLJIVE_GRUPE,
            izvor=savjet.izvor, napomena=NAPOMENA_SAVJETA) if savjet else None,
        prognoza=[vazduh_odgovor(s, kategorije) for s in sati],
        najbolji_danas=NajboljiVazduhOdgovor(od=najbolji.od, do=najbolji.do, najnizi_aqi=najbolji.najnizi_aqi)
        if najbolji else None,
        izvor=IZVOR_VAZDUHA, napomena=NAPOMENA_VAZDUHA,
    )

    return MojDanOdgovor(
        drzava=DrzavaOdgovor.model_validate(d, from_attributes=True), vremenska_zona=str(tz),
        grad=GradOdgovor.model_validate(izabrani, from_attributes=True), struja=struja, vazduh=vazduh,
        kategorije=kategorije_odgovor(savjeti), granica_zastarjelosti_h=ZASTARJELO_SATI, azurirano=azurirano(sesija),
    )
