"""Ruta „Moj dan": struja (sada, zeleni sati, Tvoja utičnica) i vazduh (indeks, savjet, najbolji vazduh do kraja dana)
za izabranu državu i grad. Država i grad dolaze iz pregledača (nema naloga); sve se čita iz baze.
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.sada import (
    IZVOR_VAZDUHA, NAPOMENA_VAZDUHA, azurirano, izvor_struje, kategorije_odgovor, mjera_odgovor, mjere_za_poredjenje,
    napomena_starijeg, napomena_struje, preuzeto_drzave, prosjeci_eu, prosjek_eu_odgovor, vazduh_odgovor,
)
from app.api.sheme import (
    DrzavaOdgovor, GradOdgovor, IntervalOdgovor, MojDanOdgovor, NajboljiVazduhOdgovor, SatPrognozeStrujeOdgovor,
    SavjetOdgovor, StrujaMogDanaOdgovor, UredjajOdgovor, VazduhMogDanaOdgovor,
)
from app.citanje_zivih import (
    STARIJI_PODATAK_POSLE_SATI, prognoza_drzave, stariji_podatak, sati_proizvodnje, u_kategorije,
    ucitaj_faktore, ucitaj_kategorije, vazduh_grada,
)
from app.db import daj_sesiju
from app.modeli import Grad, Uredjaj
from app.osvjezavanje import pokreni_ako_zastarjelo
from app.servisi.struja import (
    DANA_ZA_PROFIL, IZVOR_ZA_VRSTU, MIKS, NAJSTARIJI_ZA_USKLADJIVANJE, PREFIKS_MIKSA, POTROSNJA, ProcjenaSata, co2_grama, dnevni_profil,
    faktor_uskladjivanja, mala_razlika, najprljaviji_sat, najzeleniji_sat, prljavi_sati, procijeni_sate, serija_mjera,
    uskladi, usteda_ako_se_saceka, zeleni_sati,
)
from app.servisi.vazduh import TOLERANCIJA_AQI, kategorija_za, najbolji_vazduh
from app.vrijeme import SAT, granice_dana, lokalni_dan, pocetak_sata, sada_utc, zona

ruter = APIRouter(prefix="/api", tags=["Moj dan"])

PRETPOSTAVKA_PROGNOZA = ("Procjena na osnovu uobičajenog dnevnog ritma elektrana u posljednjih 7 dana i prognoze "
                         "vjetra i sunca.")
PRETPOSTAVKA_MIKS = ("Procjena iz NESO prognoze miksa proizvodnje po gorivu (do 48 h unaprijed); intenzitet "
                     "računamo našim emisionim faktorima, bez uvoza.")
PRETPOSTAVKA_PROFIL = ("Procjena na osnovu uobičajenog dnevnog ritma elektrana u posljednjih 7 dana (za ovu državu "
                       "ENTSO-E nema prognozu vjetra i sunca).")
USKLADJENO = " Usklađeno sa posljednjim izmjerenim satima."
NAPOMENA_SJUTRA = "Prognoza za sjutra stiže popodne."
NEMA_VELIKE_RAZLIKE = "Danas nema velike razlike između sati."
OSJETLJIVE_GRUPE = "odrasli i djeca sa problemima disanja i odrasli sa srčanim oboljenjima"
NAPOMENA_SAVJETA = ("Preporuke: Evropska agencija za životnu sredinu (EEA), prevod naš. "
                    "Opšta smjernica, ne medicinski savjet.")


def u_intervale(sati: set) -> list[IntervalOdgovor]:
    """Spaja uzastopne sate (npr. zelene) u intervale od–do."""
    intervali: list[IntervalOdgovor] = []
    for sat in sorted(sati):
        if intervali and intervali[-1].do == sat:
            intervali[-1].do = sat + SAT
        else:
            intervali.append(IntervalOdgovor(od=sat, do=sat + SAT))
    return intervali


def sati_dana(od, do) -> list:
    """Svi sati (UTC) od `od` do `do`."""
    rezultat, t = [], od
    while t < do:
        rezultat.append(t)
        t += SAT
    return rezultat


def sat_odgovor(p: ProcjenaSata, zeleni: set, prljavi: set, sada, izmjereno: dict) -> SatPrognozeStrujeOdgovor:
    m = izmjereno.get(p.vrijeme)
    return SatPrognozeStrujeOdgovor(
        vrijeme=p.vrijeme, intenzitet=round(p.intenzitet, 1),
        udio_vjetra_i_sunca=round(p.udio_vjetra_i_sunca, 1) if p.udio_vjetra_i_sunca is not None else None,
        metoda=p.metoda, izmjereno=round(m.intenzitet, 1) if m else None,
        zeleni=p.vrijeme in zeleni, prljavi=p.vrijeme in prljavi, proslo=p.vrijeme + SAT <= sada)


@ruter.get(
    "/moj-dan",
    response_model=MojDanOdgovor,
    summary="Moj dan: struja i vazduh za izabranu državu i grad",
    description=(
        "Struja (nivo države): posljednji potpuni izmjereni sat (intenzitet, udio OIE), procjena intenziteta po satu "
        "za danas i sjutra (po lokalnom vremenu države; sjutra tek kad ENTSO-E objavi prognozu vjetra i sunca) sa "
        "zelenim satima (25 % najnižeg intenziteta u danu) i najprljavijim satima (25 % najvišeg), najzeleniji sat "
        "(od sada nadalje), najprljaviji sat današnjeg dana i „Tvoja utičnica\" (CO₂ radnje sada, u najzelenijem i "
        "najprljavijem satu, ušteda i poređenje sa prosjekom EU). Procjena: dio miksa bez vjetra i sunca ima prosječan "
        "sastav istog sata u danu iz posljednjih 7 dana; udio vjetra i sunca je iz prognoze ENTSO-E. Procjene se množe "
        "faktorom usklađivanja: prosjek (izmjereno ÷ procijenjeno) za posljednjih do 6 potpunih izmjerenih sati, "
        "ograničen na 0,7–1,3; bez usklađivanja ako je posljednji potpuni sat stariji od 12 h. Vazduh (izabrani grad): evropski indeks i PM2.5 za tekući sat, savjet EEA za "
        "opštu populaciju i osjetljive grupe, prognoza po satu i „najbolji vazduh do kraja dana\" (uzastopni sati sa indeksom "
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
    sirovo = sati_proizvodnje(sesija, sada - timedelta(days=DANA_ZA_PROFIL), d.iso3).get(d.iso3, {})
    serija = serija_mjera(sirovo, faktori)
    posljednji = max(serija) if serija else None
    profil = dnevni_profil({s: sirovo[s] for s in serija}, faktori, tz)
    # prognoza i za protekle sate (do 12 h unazad, i od juče), jer trebaju za usklađivanje
    prognoza = prognoza_drzave(sesija, d.iso3, min(od, pocetak_sata(sada) - NAJSTARIJI_ZA_USKLADJIVANJE), do)
    # Država „ima prognozu" ako ENTSO-E za nju objavljuje prognozu vjetra i sunca (bar za danas)
    # Danas: prognoza gdje postoji, inače dnevni profil. Sjutra: ako država ima prognozu vjetra i sunca, samo
    # sati sa prognozom (dok ne stigne, piše „Prognoza za sjutra stiže popodne"); inače dnevni profil.
    ima_vs_prognozu = any(POTROSNJA in p and any(v in IZVOR_ZA_VRSTU for v in p)
                          for t, p in prognoza.items() if t >= od)
    # Velika Britanija: prognoza cijelog miksa po gorivu (NESO)
    ima_miks = any(v.startswith(PREFIKS_MIKSA) for t, p in prognoza.items() if t >= od for v in p)
    ima_vs_prognozu = ima_vs_prognozu or ima_miks
    neuskladjene = (procijeni_sate(sati_dana(od, kraj_danas), prognoza, profil, faktori, tz)
                    + procijeni_sate(sati_dana(kraj_danas, do), prognoza, profil, faktori, tz,
                                     dozvoli_profil=not ima_vs_prognozu))
    ima_sjutra = any(p.vrijeme >= kraj_danas for p in neuskladjene)
    # Zeleni i najprljaviji sati se biraju prije usklađivanja (množenje ih ionako ne mijenja)
    zeleni = zeleni_sati(neuskladjene, tz)
    prljavi = prljavi_sati(neuskladjene, tz)
    najzeleniji = najzeleniji_sat(neuskladjene, sada)
    # najprljaviji sat cijelog današnjeg dana (i sati koji su prošli), da se razlika vidi u svako doba dana
    najprljaviji = najprljaviji_sat(neuskladjene, od, kraj_danas)

    # Usklađivanje: šta bi naša metoda dala za posljednje izmjerene sate, u odnosu na izmjereno
    nedavni = [t for t in serija if t >= sada - NAJSTARIJI_ZA_USKLADJIVANJE]
    # Bez sati iz NESO prognoze miksa: NESO za protekle sate prognozu zamjenjuje stvarnim miksom, pa bi
    # „procijenjeno" bilo jednako izmjerenom (faktor uvijek 1) i ne bi imalo smisla pisati „usklađeno"
    procijenjeno = {p.vrijeme: p.intenzitet for p in procijeni_sate(nedavni, prognoza, profil, faktori, tz)
                    if p.metoda != MIKS}
    faktor = faktor_uskladjivanja({t: m.intenzitet for t, m in serija.items()}, procijenjeno, sada)
    procjene = uskladi(neuskladjene, faktor)
    po_vremenu = {p.vrijeme: p for p in procjene}
    najzeleniji = po_vremenu[najzeleniji.vrijeme] if najzeleniji else None
    najprljaviji = po_vremenu[najprljaviji.vrijeme] if najprljaviji else None
    d_stariji = bool(serija) and stariji_podatak(posljednji)

    # Intenzitet „sada" za utičnicu: procjena za tekući sat, istom metodom kao najzeleniji i najprljaviji sat,
    # da se porede iste stvari (izmjereni sat je često star nekoliko sati, a procjena može imati stalno
    # odstupanje, pa bi poređenje izmjerenog sa procjenom dalo pogrešnu „uštedu"). Bez procjene: posljednji izmjereni.
    intenzitet_sada, je_procjena = None, False
    tekuca = next((p for p in procjene if p.vrijeme == pocetak_sata(sada)), None)
    if tekuca:
        intenzitet_sada, je_procjena = tekuca.intenzitet, True
    elif posljednji:
        intenzitet_sada = serija[posljednji].intenzitet
    razlika_mala = (intenzitet_sada is not None and najzeleniji is not None
                    and mala_razlika(intenzitet_sada, najzeleniji.intenzitet))
    # Prosjek EU iz istog sata kao vrijednost „sada" koja se prikazuje: izmjereni posljednji sat, a kad država ima
    # stariji podatak, procjena za tekući sat (za njega prosjeka EU još nema, pa se uzima najbliži raspoloživi)
    sat_sada = (pocetak_sata(sada) if d_stariji and je_procjena else posljednji) if posljednji else None
    # mjere od posljednjeg izmjerenog sata (najstariji od ta dva) pokrivaju oba sata
    po_satu = prosjeci_eu(sesija, mjere_za_poredjenje(sesija, faktori, posljednji)) if posljednji else {}
    eu = prosjek_eu_odgovor(po_satu, sat_sada) if sat_sada else None
    # Udio OIE je izmjeren (posljednji sat), pa se poredi sa prosjekom EU iz tog istog sata
    eu_izmjereni = prosjek_eu_odgovor(po_satu, posljednji) if posljednji else None

    def zaokruzi(x):
        return round(x, 1) if x is not None else None

    uticnica = []
    for u in sesija.scalars(select(Uredjaj).order_by(Uredjaj.redosljed)):
        sada_g = co2_grama(u.potrosnja_kwh, intenzitet_sada) if intenzitet_sada is not None else None
        najbolje_g = co2_grama(u.potrosnja_kwh, najzeleniji.intenzitet) if najzeleniji else None
        najgore_g = co2_grama(u.potrosnja_kwh, najprljaviji.intenzitet) if najprljaviji else None
        usteda = (usteda_ako_se_saceka(u.potrosnja_kwh, intenzitet_sada, najzeleniji.intenzitet)
                  if sada_g is not None and najzeleniji else None)
        uticnica.append(UredjajOdgovor(
            kod=u.kod, naziv=u.naziv, opis=u.opis, potrosnja_kwh=u.potrosnja_kwh, izvor=u.izvor, link=u.link,
            co2_sada_g=zaokruzi(sada_g), co2_najzeleniji_g=zaokruzi(najbolje_g),
            co2_najprljaviji_g=zaokruzi(najgore_g), usteda_g=zaokruzi(usteda),
            co2_prosjek_eu_g=zaokruzi(co2_grama(u.potrosnja_kwh, eu.intenzitet)) if eu else None))

    struja = StrujaMogDanaOdgovor(
        ima_podatke=bool(serija), ima_prognozu=ima_vs_prognozu, ima_prognozu_za_sjutra=ima_sjutra,
        napomena_sjutra=NAPOMENA_SJUTRA if serija and not ima_sjutra else None,
        sada=mjera_odgovor(posljednji, serija[posljednji]) if posljednji else None,
        stariji_podatak=d_stariji, napomena_starijeg_podatka=napomena_starijeg(d) if d_stariji else None,
        preuzeto=preuzeto_drzave(sesija, d.iso3),
        intenzitet_sada=zaokruzi(intenzitet_sada), intenzitet_sada_je_procjena=je_procjena,
        prosjek_eu=eu,
        prosjek_eu_izmjereni=eu_izmjereni,
        prognoza=[sat_odgovor(p, zeleni, prljavi, sada, serija) for p in procjene],
        zeleni_intervali=u_intervale(zeleni),
        najzeleniji_sat=sat_odgovor(najzeleniji, zeleni, prljavi, sada, serija) if najzeleniji else None,
        prljavi_intervali=u_intervale(prljavi),
        najprljaviji_sat=sat_odgovor(najprljaviji, zeleni, prljavi, sada, serija) if najprljaviji else None,
        mala_razlika=razlika_mala, napomena_razlike=NEMA_VELIKE_RAZLIKE if razlika_mala else None,
        uticnica=uticnica,
        pretpostavka=(PRETPOSTAVKA_MIKS if ima_miks else PRETPOSTAVKA_PROGNOZA if ima_vs_prognozu else PRETPOSTAVKA_PROFIL)
        + (USKLADJENO if faktor is not None else ""),
        faktor_uskladjivanja=round(faktor, 3) if faktor is not None else None,
        izvor=izvor_struje(d) + ("; prognoza miksa po gorivu (NESO, cijela Velika Britanija)" if ima_miks
                                 else "; prognoza potrošnje i vjetra/sunca za dan unaprijed (ENTSO-E)"),
        napomena=napomena_struje(d, bool(serija)),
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
        kategorije=kategorije_odgovor(savjeti), granica_starijeg_podatka_h=STARIJI_PODATAK_POSLE_SATI, azurirano=azurirano(sesija),
    )
