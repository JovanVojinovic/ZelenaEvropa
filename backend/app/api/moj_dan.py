"""Ruta „Moj dan": struja (sada, zeleni sati, Tvoja utičnica) i vazduh (indeks, savjet, najbolji vazduh do kraja dana)
za izabranu državu i grad. Država i grad dolaze iz pregledača (nema naloga); sve se čita iz baze.
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.drzave import nadji_drzavu
from app.api.sada import (
    IZVOR_VAZDUHA, NAPOMENA_NAJBOLJEG_STANICA, NAPOMENA_RITMA, NAPOMENA_STANICE, NAPOMENA_VAZDUHA, OPERATER_STANICA, azurirano, izvor_struje, kategorije_odgovor, mjera_odgovor, mjere_za_poredjenje,
    napomena_starijeg, napomena_struje, preuzeto_drzave, prosjeci_eu, prosjek_eu_odgovor, vazduh_odgovor,
)
from app.api.sheme import (
    DrzavaOdgovor, GradOdgovor, IntervalOdgovor, MjerenjeDanasOdgovor, MjerenjeStaniceOdgovor, MojDanOdgovor, RitamOdgovor, SatRitmaOdgovor, NajboljiVazduhOdgovor, SatPrognozeStrujeOdgovor,
    SavjetOdgovor, StrujaMogDanaOdgovor, UredjajOdgovor, VazduhMogDanaOdgovor,
)
from app.citanje_zivih import (
    STARIJI_PODATAK_POSLE_SATI, prognoza_drzave, stariji_podatak, sati_proizvodnje, u_kategorije,
    mjerenja_stanice, ritam_grada, ucitaj_faktore, ucitaj_kategorije, vazduh_grada,
)
from app.db import daj_sesiju
from app.modeli import Grad, Uredjaj
from app.osvjezavanje import pokreni_ako_zastarjelo
from app.servisi.struja import (
    DANA_ZA_PROFIL, IZVOR_ZA_VRSTU, MIKS, NAJSTARIJI_ZA_USKLADJIVANJE, PREFIKS_MIKSA, POTROSNJA, ProcjenaSata, co2_grama, dnevni_profil,
    dan_perioda, faktor_uskladjivanja, mala_razlika, najprljaviji_sat, objasnjenje_razlike, najzeleniji_sat, prljavi_sati, procijeni_sate, serija_mjera,
    uskladi, usteda_ako_se_saceka, zeleni_sati,
)
from app import config
from app.servisi.vazduh import (
    PROZOR_PROSJEKA, TOLERANCIJA_AQI, kategorija_za, mala_razlika_ritma, najbolji_vazduh, pm25_u_indeks, prozor_ritma,
    sezona_za_mjesec, stanje_stanice,
)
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
NEMA_VELIKE_RAZLIKE = "Razlika među satima je mala (manje od 10 %), pa nije vrijedno čekanja."
NAPOMENA_CIJENE = ("Ovo je CO₂, ne cijena: jeftinija tarifa (npr. noćna) ne znači da je struja u tim satima "
                   "čistija.")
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


def ritam_odgovor(redovi, kategorije=(), sati_danas: dict | None = None) -> RitamOdgovor | None:
    """Ritam iz baze (24 reda jedne sezone) -> odgovor sa najboljim i najgorim prozorom od 3 sata (svi sati 0–23).
    Uz svaki sat: EEA kategorija (boja stubića) i početak tog lokalnog sata danas (UTC), da se ritam crta istim
    grafikom dana kao model."""
    if len(redovi) != 24:
        return None
    medijane = {r.sat: r.medijana_pm2_5 for r in redovi}
    najbolji, najgori = prozor_ritma(medijane), prozor_ritma(medijane, najbolji=False)
    r0 = redovi[0]
    return RitamOdgovor(
        sezona=r0.sezona, najbolji_od=najbolji[0] if najbolji else None, najbolji_do=najbolji[1] if najbolji else None,
        najgori_od=najgori[0] if najgori else None, najgori_do=najgori[1] if najgori else None,
        mala_razlika=mala_razlika_ritma(medijane),
        sati=[_sat_ritma(r, kategorije, (sati_danas or {}).get(r.sat)) for r in redovi],
        opis_perioda=r0.opis_perioda, stanica=r0.stanica, izvor=r0.izvor,
        napomena=NAPOMENA_RITMA.get(r0.sezona, "Neprovjereni podaci ({period}).").format(period=r0.opis_perioda))


def _sat_ritma(r, kategorije, vrijeme) -> SatRitmaOdgovor:
    indeks = pm25_u_indeks(r.medijana_pm2_5)
    k = kategorija_za(indeks, kategorije)
    return SatRitmaOdgovor(sat=r.sat, medijana_pm2_5=r.medijana_pm2_5, european_aqi=indeks,
                           kategorija=k.broj if k else None, naziv_kategorije=k.naziv if k else None, vrijeme=vrijeme)


@ruter.get(
    "/moj-dan",
    response_model=MojDanOdgovor,
    summary="Moj dan: struja i vazduh za izabranu državu i grad",
    description=(
        "Struja (nivo države): posljednji potpuni izmjereni sat (intenzitet, udio OIE), procjena intenziteta po satu "
        "za danas i sjutra (po lokalnom vremenu države; sjutra tek kad ENTSO-E objavi prognozu vjetra i sunca) sa "
        "zelenim satima (25 % najnižeg intenziteta u danu) i najprljavijim satima (25 % najvišeg), najzeleniji i "
        "najprljaviji sat u istom danu koji gleda kartica „Kad uključiti\" (`dan_perioda`: danas dok ima zelenih sati "
        "od sada, inače sjutra), „Tvoja utičnica\" (CO₂ radnje sada, u najzelenijem i najprljavijem satu, ušteda i "
        "poređenje sa prosjekom EU; razlika ispod 10 % = „nije vrijedno čekanja\") i objašnjenje razlike iz izmjerene "
        "proizvodnje po izvorima. Procjena: dio miksa bez vjetra i sunca ima prosječan "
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
    # Period koji gledaju i kartica „Kad uključiti" i utičnica: dan prvog zelenog sata od sada (danas dok ima
    # zelenih sati, inače sjutra). Najzeleniji sat je u tom danu od sadašnjeg sata, a najprljaviji u cijelom tom
    # danu (i sati koji su prošli), da se razlika vidi u svako doba dana.
    dan_p = dan_perioda(zeleni, sada, tz)
    od_p, do_p = granice_dana(dan_p, tz)
    najzeleniji = najzeleniji_sat([p for p in neuskladjene if p.vrijeme < do_p], max(sada, od_p))
    najprljaviji = najprljaviji_sat(neuskladjene, od_p, do_p)
    # Zašto su najprljaviji sati tog dana prljaviji: iz izmjerene proizvodnje po izvorima u istim satima u danu
    objasnjenje = objasnjenje_razlike(
        {s: sirovo[s] for s in serija},
        {t.astimezone(tz).hour for t in prljavi if od_p <= t < do_p},
        {t.astimezone(tz).hour for t in zeleni if od_p <= t < do_p}, faktori, tz)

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
        zeleni_intervali=u_intervale(zeleni), dan_perioda=dan_p,
        najzeleniji_sat=sat_odgovor(najzeleniji, zeleni, prljavi, sada, serija) if najzeleniji else None,
        prljavi_intervali=u_intervale(prljavi),
        najprljaviji_sat=sat_odgovor(najprljaviji, zeleni, prljavi, sada, serija) if najprljaviji else None,
        mala_razlika=razlika_mala, napomena_razlike=NEMA_VELIKE_RAZLIKE if razlika_mala else None,
        objasnjenje_razlike=objasnjenje, napomena_cijene=NAPOMENA_CIJENE,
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
    # Stanica (WAQI) ako grad ima uparenu stanicu i mjerenje nije starije od 4 h; inače model
    st = (stanje_stanice(mjerenja_stanice(sesija, d.iso3, izabrani.naziv, sada - 2 * PROZOR_PROSJEKA), sada)
          if izabrani.waqi_stanica else None)
    k_st = kategorija_za(st.indeks, kategorije) if st else None
    k = k_st if st else (kategorija_za(tekuci.european_aqi, kategorije) if tekuci else None)
    savjet = next((s for s in savjeti if k and s.kategorija == k.broj), None)
    najbolji = najbolji_vazduh([(s.vrijeme, s.european_aqi) for s in sati
                                if pocetak_sata(sada) <= s.vrijeme < kraj_danas])
    # Uobičajeni dnevni ritam sa stanice (tekuća sezona po mjesecu): za te gradove zamjenjuje prozor iz modela
    # lokalni sat -> početak tog sata danas (UTC); kod promjene vremena ponovljeni sat uzima prvi
    sati_danas: dict[int, object] = {}
    for t in sati_dana(od, kraj_danas):
        sati_danas.setdefault(t.astimezone(tz).hour, t)
    ritam = ritam_odgovor(ritam_grada(sesija, d.iso3, izabrani.naziv, sezona_za_mjesec(danas.month) or ""),
                          kategorije, sati_danas)
    vazduh = VazduhMogDanaOdgovor(
        ritam=ritam,
        ima_podatke=st is not None or any(s.european_aqi is not None for s in sati),
        izvor_sada="stanica" if st else "model",
        sada=vazduh_odgovor(tekuci, kategorije),
        stanica=MjerenjeStaniceOdgovor(
            stanica=izabrani.stanica or izabrani.naziv, stanica_id=izabrani.waqi_stanica, vrijeme=st.vrijeme,
            starost_h=st.starost_h, pm2_5=st.pm2_5, us_aqi_pm2_5=st.us_aqi_pm2_5, european_aqi=st.indeks,
            kategorija=k_st.broj if k_st else None, naziv_kategorije=k_st.naziv if k_st else None,
            prosjek_24h_pm2_5=st.prosjek_24h, sati_u_prosjeku=st.sati_u_prosjeku, epa_tabela=config.EPA_TABELA_PM25,
            izvor=f"Mjerenje: {OPERATER_STANICA.get(d.iso3, 'operater stanice')}, preko WAQI (aqicn.org)",
            napomena=NAPOMENA_STANICE) if st else None,
        ima_stanicu=bool(izabrani.waqi_stanica),
        najbolji_samo_prozor=st is not None,
        napomena_najboljeg=NAPOMENA_NAJBOLJEG_STANICA if st and ritam is None else None,
        mjerenja_danas=[MjerenjeDanasOdgovor(vrijeme=t, pm2_5=pm25, european_aqi=pm25_u_indeks(pm25))
                        for t, pm25, _ in mjerenja_stanice(sesija, d.iso3, izabrani.naziv, od) if t <= sada]
        if izabrani.waqi_stanica else [],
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
