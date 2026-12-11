"""Testovi za izračune struje: satni prosjeci, intenzitet, udio OIE, potpuni sati, prosjek EU,
procjena za naredne sate, zeleni sati i „Tvoja utičnica"."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from app.preuzimanje.entsoe import Tacka
from app.servisi.struja import (
    FAKTOR_NAJMANJE, FAKTOR_NAJVISE, POTROSNJA, PROFIL, PROGNOZA, Faktor, Mjera, ProcjenaSata, co2_grama,
    dan_perioda, dnevni_profil, faktor_uskladjivanja, intervali_lokalnih_sati, objasnjenje_razlike, izracunaj_mjeru, mala_razlika, najzeleniji_sat, potpuni_sati, prljavi_sati,
    procijeni_sate, prosjeci_eu_po_satu, prosjek_eu, prosjek_eu_za_sat, serija_mjera, u_satne_prosjeke, uskladi, usteda_ako_se_saceka, zeleni_sati,
)

UTC = timezone.utc
T0 = datetime(2026, 12, 8, 10, tzinfo=UTC)
CET = ZoneInfo("Europe/Podgorica")

# Probni faktori (vrijednosti kao u data/emisioni_faktori.csv)
FAKTORI = {
    "B02": Faktor(820, True, False),   # lignit
    "B04": Faktor(490, True, False),   # gas
    "B10": Faktor(None, False, False),  # reverzibilne HE: izuzeto
    "B12": Faktor(24, True, True),     # akumulacione HE
    "B14": Faktor(12, True, False),    # nuklearna
    "B16": Faktor(48, True, True),     # sunce
    "B19": Faktor(11, True, True),     # vjetar na kopnu
    "B25": Faktor(None, False, False),  # skladištenje: izuzeto
}


def tacka(izvor, minuta, mw, trajanje=15, potrosnja=False):
    return Tacka(izvor, T0 + timedelta(minutes=minuta), timedelta(minutes=trajanje), mw, potrosnja)


# ---------- satni prosjeci ----------

def test_cetvrti_sata_daju_prosjek_sata():
    tacke = [tacka("B16", m, mw) for m, mw in [(0, 100), (15, 200), (30, 300), (45, 400)]]
    assert u_satne_prosjeke(tacke) == {("B16", T0): 250}


def test_djelimican_sat_se_preskace_dok_ne_stignu_sve_cetvrti():
    tacke = [tacka("B16", 0, 100), tacka("B16", 15, 200), tacka("B16", 60, 50, trajanje=60)]
    rezultat = u_satne_prosjeke(tacke)
    assert ("B16", T0) not in rezultat
    assert rezultat[("B16", T0 + timedelta(hours=1))] == 50
    # za prognozu se može uzeti i djelimičan sat
    assert u_satne_prosjeke(tacke, samo_puni_sati=False)[("B16", T0)] == 150


def test_pumpanje_se_ne_racuna_a_potrosnja_bez_izvora_ima_oznaku():
    tacke = [tacka("B10", 0, 80, trajanje=60, potrosnja=True), tacka(None, 0, 500, trajanje=60)]
    assert u_satne_prosjeke(tacke) == {(POTROSNJA, T0): 500}


def test_ista_tacka_poslata_dvaput_racuna_se_jednom():
    tacke = [tacka("B02", 0, 300, trajanje=60), tacka("B02", 0, 300, trajanje=60)]
    assert u_satne_prosjeke(tacke) == {("B02", T0): 300}


# ---------- intenzitet i udio OIE ----------

def test_intenzitet_je_ponderisani_prosjek_faktora():
    # 300 MW lignita (820) + 100 MW vjetra (11): (300·820 + 100·11) / 400 = 617,75 g/kWh
    m = izracunaj_mjeru({"B02": 300, "B19": 100}, FAKTORI)
    assert m.intenzitet == pytest.approx(617.75)
    assert m.udio_oie == pytest.approx(25.0)
    assert m.ukupno_mw == 400


def test_reverzibilne_he_i_skladistenje_ne_ulaze_ni_u_brojilac_ni_u_imenilac():
    sa = izracunaj_mjeru({"B02": 300, "B19": 100, "B10": 200, "B25": 50}, FAKTORI)
    bez = izracunaj_mjeru({"B02": 300, "B19": 100}, FAKTORI)
    assert sa == bez


def test_nepoznat_izvor_i_negativna_vrijednost_se_preskacu():
    m = izracunaj_mjeru({"B12": 100, "B99": 500, "B02": -5}, FAKTORI)
    assert m.intenzitet == pytest.approx(24)
    assert m.udio_oie == pytest.approx(100)


def test_bez_proizvodnje_nema_mjere():
    assert izracunaj_mjeru({}, FAKTORI) is None
    assert izracunaj_mjeru({"B10": 100}, FAKTORI) is None


# ---------- potpuni sati ----------

def sati_redom(*mikseri):
    return {T0 + timedelta(hours=i): m for i, m in enumerate(mikseri)}


def test_posljednji_sat_bez_velikog_izvora_nije_potpun():
    sati = sati_redom({"B02": 300, "B12": 200}, {"B02": 310, "B12": 190}, {"B12": 180})
    assert potpuni_sati(sati) == [T0, T0 + timedelta(hours=1)]


def test_sitan_izvor_koji_nestane_ne_cini_sat_nepotpunim():
    # sunce sa 0,5 % proizvodnje (ispod praga od 1 %) u sumrak nestane
    sati = sati_redom({"B02": 995, "B16": 5}, {"B02": 1000})
    assert len(potpuni_sati(sati)) == 2


def test_stari_sati_su_konacni_cak_i_kad_izvor_nestane():
    # sunce (10 %) nestane u 2. satu, ali to je daleko od kraja serije: sat se koristi
    sati = sati_redom({"B02": 900, "B16": 100}, {"B02": 950}, {"B02": 940}, {"B02": 930}, {"B02": 920}, {"B02": 910})
    assert len(potpuni_sati(sati)) == 6


def test_sati_sa_nulama_koje_operator_salje_unaprijed_se_preskacu():
    # kao Crna Gora 8. 12. 2026: hidro i lignit = 0 MW do dopune, stiže samo vjetar
    normalno = [{"B02": 200, "B12": 620, "B19": 90}] * 8
    nule = [{"B02": 0, "B12": 0, "B19": v} for v in (57, 22, 13, 15)]
    sati = sati_redom(*normalno, *nule)
    assert potpuni_sati(sati) == sorted(sati)[:8]


def test_djelimicna_vrijednost_u_posljednjem_satu_se_preskace():
    # kao Srbija 8. 12. u 11 h: stigao samo dio lignita i hidro (ukupno ~1370 MW, oko trećine uobičajenog)
    normalno = [{"B02": 2700, "B11": 1200, "B12": 270}] * 8  # ~4170 MW kao noću 8. 12.
    sati = sati_redom(*normalno, {"B02": 486, "B11": 744, "B12": 138})
    assert potpuni_sati(sati) == sorted(sati)[:8]


def test_sat_posle_preskocenog_se_provjerava_posebno():
    # pretposljednji sat djelimičan (100 od ~1000 MW), posljednji opet potpun
    normalno = [{"B02": 1000}] * 8
    sati = sati_redom(*normalno, {"B02": 100}, {"B02": 950})
    redom = sorted(sati)
    assert potpuni_sati(sati) == redom[:8] + [redom[9]]


def test_postepen_nocni_pad_se_ne_preskace():
    # kao Švajcarska noću: 11.000 -> 9400 -> 8400 -> 5900 MW
    zbirovi = [11000] * 10 + [9400, 8400, 5900, 5600, 5800]
    sati = sati_redom(*({"B14": z} for z in zbirovi))
    assert len(potpuni_sati(sati, FAKTORI)) == 15


def test_stvaran_nagli_pad_u_starijim_satima_se_ne_preskace():
    # kao Albanija noću: hidro 653 -> 382 MW (zbir 831 -> 479), svi izvori ostaju; podaci od juče
    sati = sati_redom({"B12": 653, "B11": 91, "B06": 83}, {"B12": 382, "B11": 72, "B06": 26},
                      {"B12": 312, "B11": 60, "B06": 1}, {"B12": 278, "B11": 56, "B06": 0},
                      {"B12": 280, "B11": 55, "B06": 0}, {"B12": 290, "B11": 55, "B06": 0})
    assert len(potpuni_sati(sati, FAKTORI)) == 6


def test_kad_veliki_izvor_nestane_sat_se_preskace():
    # kao Grčka u 21 h UTC: stigao samo vjetar, gas nestao
    sati = sati_redom({"B04": 4500, "B19": 1700}, {"B19": 1650}, {"B04": 4200, "B19": 1500},
                      {"B04": 4100, "B19": 1500}, {"B04": 4000, "B19": 1500}, {"B04": 4000, "B19": 1500})
    redom = sorted(sati)
    assert potpuni_sati(sati, FAKTORI) == [redom[0]] + redom[2:]


def test_dugotrajna_nula_se_posle_24_sata_smatra_stvarnom():
    # elektrana u remontu: lignit 0 MW 30 sati zaredom
    sati = sati_redom(*([{"B02": 200, "B12": 600}] * 3), *([{"B02": 0, "B12": 600}] * 30))
    redom = sorted(sati)
    rezultat = potpuni_sati(sati, FAKTORI)
    assert redom[3 + 23] not in rezultat and redom[3 + 24] in rezultat
    assert rezultat[-1] == redom[-1]


def test_reverzibilne_he_ne_ulaze_u_zbir_za_provjeru():
    # danju veliko pumpanje/proizvodnja iz reverzibilnih HE (B10) ne podiže medijanu
    sati = sati_redom(*([{"B14": 3000, "B12": 3000, "B10": 6000}] * 8), {"B14": 3000, "B12": 1000})
    assert len(potpuni_sati(sati, FAKTORI)) == 9


def test_normalan_dnevni_hod_proizvodnje_ne_preskace_sate():
    # noću 40 % manje nego danju: ostaje iznad polovine medijane
    zbirovi = [600] * 8 + [1000] * 12 + [600] * 8
    sati = sati_redom(*({"B02": z} for z in zbirovi))
    assert len(potpuni_sati(sati)) == 28


def test_serija_mjera_preskace_nepotpune_sate_na_kraju():
    sati = sati_redom({"B02": 300, "B12": 100}, {"B02": 300})
    serija = serija_mjera(sati, FAKTORI)
    assert list(serija) == [T0]


# ---------- prosjek EU ----------

def test_prosjek_eu_ponderisan_proizvodnjom_za_posljednji_sat_sa_dovoljno_clanica():
    mjere = {
        "AAA": {T0: Mjera(100, 50, 1000), T0 + timedelta(hours=1): Mjera(100, 50, 1000)},
        "BBB": {T0: Mjera(400, 20, 3000)},
        "CCC": {T0: Mjera(999, 0, 99999)},  # nije članica: ne ulazi
    }
    sat, m, broj = prosjek_eu(mjere, {"AAA", "BBB"}, najmanje=2)
    assert sat == T0  # u sljedećem satu podatke ima samo jedna članica
    assert broj == 2
    assert m.intenzitet == pytest.approx((100 * 1000 + 400 * 3000) / 4000)
    assert m.udio_oie == pytest.approx((50 * 1000 + 20 * 3000) / 4000)


def test_prosjek_eu_nema_rezultata_bez_dovoljno_clanica():
    assert prosjek_eu({"AAA": {T0: Mjera(100, 50, 1000)}}, {"AAA"}, najmanje=2) is None


def test_prosjek_eu_ne_ukljucuje_drzave_bez_podatka_za_taj_sat():
    # država koja kasni (npr. Bugarska) nema podatak za posljednji sat, pa ne ulazi u prosjek
    t1 = T0 + timedelta(hours=1)
    mjere = {"AAA": {T0: Mjera(100, 50, 1000), t1: Mjera(100, 50, 1000)},
             "BBB": {T0: Mjera(300, 20, 1000), t1: Mjera(300, 20, 1000)},
             "KAS": {T0: Mjera(900, 0, 5000)}}
    sat, m, broj = prosjek_eu(mjere, {"AAA", "BBB", "KAS"}, najmanje=2)
    assert sat == t1 and broj == 2 and m.intenzitet == pytest.approx(200)



# ---------- prosjek EU iz istog sata kao podatak države ----------

def test_prosjek_eu_za_sat_drzave_ne_za_najnoviji_sat():
    # Njemačka ima podatak za T0, a najnoviji prosjek EU je za T0 + 9 h: poredi se sa prosjekom iz T0
    t9 = T0 + timedelta(hours=9)
    po_satu = {T0: (Mjera(200, 40, 1000), 20), t9: (Mjera(300, 30, 1000), 20)}
    sat, m, broj = prosjek_eu_za_sat(po_satu, T0)
    assert sat == T0 and m.intenzitet == 200 and broj == 20


def test_prosjek_eu_za_sat_bez_prosjeka_uzima_najblizi():
    po_satu = {T0: (Mjera(200, 40, 1000), 20), T0 + timedelta(hours=5): (Mjera(300, 30, 1000), 20)}
    # sat posle posljednjeg prosjeka (npr. procjena za tekući sat): najnoviji
    assert prosjek_eu_za_sat(po_satu, T0 + timedelta(hours=8))[0] == T0 + timedelta(hours=5)
    # sat prije prvog prosjeka (država koja kasni): najstariji
    assert prosjek_eu_za_sat(po_satu, T0 - timedelta(hours=30))[0] == T0
    # između: bliži
    assert prosjek_eu_za_sat(po_satu, T0 + timedelta(hours=4))[0] == T0 + timedelta(hours=5)


def test_prosjek_eu_za_sat_jednako_blizu_uzima_raniji():
    po_satu = {T0: (Mjera(200, 40, 1000), 20), T0 + timedelta(hours=2): (Mjera(300, 30, 1000), 20)}
    assert prosjek_eu_za_sat(po_satu, T0 + timedelta(hours=1))[0] == T0


def test_prosjek_eu_za_sat_bez_ijednog_prosjeka():
    assert prosjek_eu_za_sat({}, T0) is None


def test_prosjek_eu_za_sat_iz_mjera_drzava():
    # Sat T0 ima 2 članice (ima prosjek), T0 + 1 h samo jednu (nema): država sa podatkom za T0 + 1 h dobija T0
    t1 = T0 + timedelta(hours=1)
    mjere = {"AAA": {T0: Mjera(100, 50, 1000), t1: Mjera(100, 50, 1000)}, "BBB": {T0: Mjera(300, 20, 1000)}}
    sat, m, _ = prosjek_eu_za_sat(prosjeci_eu_po_satu(mjere, {"AAA", "BBB"}, najmanje=2), t1)
    assert sat == T0 and m.intenzitet == pytest.approx(200)


# ---------- dnevni profil i procjena za naredne sate ----------

PONOC = datetime(2026, 12, 7, 23, tzinfo=UTC)  # ponoć 8. 12. po lokalnom vremenu (CET)


def test_dnevni_profil_prosjek_po_satu_u_danu_ponderisan_proizvodnjom():
    # isti lokalni sat (ponoć) dva dana: 100 MW lignita, pa 300 MW HE -> (100·820 + 300·24) / 400 = 223
    sati = {PONOC: {"B02": 100}, PONOC + timedelta(days=1): {"B12": 300}}
    profil = dnevni_profil(sati, FAKTORI, CET)
    assert profil.ukupno_u(0) == pytest.approx((100 * 820 + 300 * 24) / 400)


def test_dnevni_profil_ostatak_ne_racuna_vjetar_i_sunce():
    # ostatak: 300 MW lignita + 100 MW HE -> (300·820 + 100·24) / 400 = 621
    profil = dnevni_profil({PONOC: {"B02": 300, "B12": 100, "B19": 500, "B16": 50}}, FAKTORI, CET)
    assert profil.ostatak_u(0) == pytest.approx(621)
    # sat bez podataka uzima prosjek svih sati
    assert profil.ostatak_u(13) == pytest.approx(621)


def test_procjena_sata_mijesa_vjetar_i_sunce_sa_ostatkom_istog_sata_u_danu():
    # noću (ponoć) samo lignit, u 18 h lignit + HE
    profil = dnevni_profil({PONOC: {"B02": 200}, PONOC + timedelta(hours=18): {"B02": 200, "B12": 600}}, FAKTORI, CET)
    prognoza = {t: {POTROSNJA: 1000, "vjetar_kopno": 200, "sunce": 50} for t in (PONOC, PONOC + timedelta(hours=18))}
    nocu, uvece = procijeni_sate(sorted(prognoza), prognoza, profil, FAKTORI, CET)
    # udio 25 %, intenzitet vjetra i sunca = (200·11 + 50·48) / 250 = 18,4
    assert nocu.udio_vjetra_i_sunca == pytest.approx(25) and nocu.metoda == PROGNOZA
    assert nocu.intenzitet == pytest.approx(0.25 * 18.4 + 0.75 * 820)
    assert uvece.intenzitet == pytest.approx(0.25 * 18.4 + 0.75 * (200 * 820 + 600 * 24) / 800)


def test_udio_vjetra_i_sunca_najvise_100_posto():
    profil = dnevni_profil({PONOC: {"B02": 100}}, FAKTORI, CET)
    [p] = procijeni_sate([PONOC], {PONOC: {POTROSNJA: 100, "vjetar_kopno": 300}}, profil, FAKTORI, CET)
    assert p.udio_vjetra_i_sunca == 100
    assert p.intenzitet == pytest.approx(11)


def test_bez_prognoze_koristi_se_dnevni_profil():
    profil = dnevni_profil({PONOC: {"B02": 100, "B19": 100}}, FAKTORI, CET)
    [p] = procijeni_sate([PONOC], {}, profil, FAKTORI, CET)
    assert p.metoda == PROFIL and p.udio_vjetra_i_sunca is None
    assert p.intenzitet == pytest.approx((100 * 820 + 100 * 11) / 200)


def test_bez_prognoze_i_bez_dozvole_za_profil_sat_se_izostavlja():
    # npr. sjutra, prije nego što ENTSO-E objavi prognozu vjetra i sunca
    profil = dnevni_profil({PONOC: {"B02": 100}}, FAKTORI, CET)
    prognoza = {PONOC: {POTROSNJA: 500}}  # samo potrošnja
    assert procijeni_sate([PONOC], prognoza, profil, FAKTORI, CET, dozvoli_profil=False) == []


def test_bez_izmjerenih_sati_nema_procjene():
    assert dnevni_profil({}, FAKTORI, CET) is None
    assert procijeni_sate([PONOC], {PONOC: {POTROSNJA: 1000, "sunce": 100}}, None, FAKTORI, CET) == []


# ---------- zeleni sati ----------

def dan_procjena(intenziteti, pocetak=PONOC):
    return [ProcjenaSata(pocetak + timedelta(hours=i), v, None, PROFIL) for i, v in enumerate(intenziteti)]


def test_zeleni_sati_su_25_posto_najnizeg_intenziteta_dana():
    procjene = dan_procjena([400] * 18 + [300, 250, 200, 150, 100, 50])
    # 25. percentil = 400, prosjek = 354: zeleno je 6 sati sa intenzitetom ispod prosjeka (50–300)
    assert zeleni_sati(procjene, CET) == {p.vrijeme for p in procjene if p.intenzitet <= 300}


def test_dan_sa_jednakim_satima_nema_zelenih_sati():
    assert zeleni_sati(dan_procjena([300] * 24), CET) == set()


def test_dan_sa_premalo_sati_nema_zelenih_sati():
    assert zeleni_sati(dan_procjena([500, 500, 500, 100, 100]), CET) == set()


def test_zeleni_sati_se_racunaju_po_lokalnom_danu():
    procjene = dan_procjena([400] * 23 + [100] + [500] * 23 + [200])
    zeleni = zeleni_sati(procjene, CET)
    assert procjene[23].vrijeme in zeleni and procjene[47].vrijeme in zeleni


# ---------- najzeleniji sat i utičnica ----------

def test_najzeleniji_sat_trazi_samo_od_sadasnjeg_sata():
    procjene = [ProcjenaSata(T0 + timedelta(hours=i), v, 0) for i, v in enumerate([100, 300, 200, 200])]
    assert najzeleniji_sat(procjene, T0 + timedelta(minutes=30)).vrijeme == T0
    # posle 1:30 najmanji je 200 u 2:00 (raniji od dva jednaka)
    assert najzeleniji_sat(procjene, T0 + timedelta(hours=1, minutes=30)).vrijeme == T0 + timedelta(hours=2)
    assert najzeleniji_sat(procjene, T0 + timedelta(hours=9)) is None


def test_mala_razlika_ispod_10_posto():
    assert mala_razlika(200, 181)       # 9,5 % čistije: unutar greške procjene, nije vrijedno čekanja
    assert not mala_razlika(200, 179)   # 10,5 % čistije
    assert mala_razlika(200, 250)       # sada je već najbolje


# ---------- isti period za karticu „Kad uključiti" i utičnicu ----------

def test_dan_perioda_danas_dok_ima_zelenih_sati_inace_sjutra():
    sada = datetime(2026, 12, 11, 10, 30, tzinfo=UTC)  # 11:30 po lokalnom vremenu
    danas, sjutra = datetime(2026, 12, 11).date(), datetime(2026, 12, 12).date()
    zeleni_danas = {datetime(2026, 12, 11, 14, tzinfo=UTC), datetime(2026, 12, 12, 13, tzinfo=UTC)}
    assert dan_perioda(zeleni_danas, sada, CET) == danas
    # današnji zeleni sati su prošli: gleda se sjutra (kao kartica „Kad uključiti")
    assert dan_perioda({datetime(2026, 12, 11, 8, tzinfo=UTC), datetime(2026, 12, 12, 13, tzinfo=UTC)}, sada, CET) == sjutra
    # tekući sat je zelen: danas
    assert dan_perioda({datetime(2026, 12, 11, 10, tzinfo=UTC)}, sada, CET) == danas
    assert dan_perioda(set(), sada, CET) == danas


def test_intervali_lokalnih_sati():
    assert intervali_lokalnih_sati({0, 1, 2, 3, 4, 5}) == "00–06 h"
    assert intervali_lokalnih_sati({0, 1, 15, 16, 17}) == "00–02 h i 15–18 h"
    assert intervali_lokalnih_sati({1, 5, 9}) == "01–02 h, 05–06 h i 09–10 h"


def _sedam_dana(miks_za_sat):
    """7 dana izmjerenih sati (UTC); miks zavisi od lokalnog sata."""
    pocetak = datetime(2026, 12, 4, 0, tzinfo=UTC)
    return {pocetak + timedelta(hours=k): miks_za_sat((pocetak + timedelta(hours=k)).astimezone(CET).hour)
            for k in range(7 * 24)}


def test_objasnjenje_kad_ugalj_nocu_daje_vise_struje():
    # noću (00–06) lignit 800 + hidro 200 MW; popodne (15–21) lignit 500 + hidro 500 MW
    izmjereni = _sedam_dana(lambda h: {"B02": 800.0, "B12": 200.0} if h < 6 else {"B02": 500.0, "B12": 500.0})
    tekst = objasnjenje_razlike(izmjereni, set(range(0, 6)), set(range(15, 21)), FAKTORI, CET)
    assert tekst.startswith("Po izmjerenoj proizvodnji u posljednjih 7 dana, u satima 00–06 h iz uglja dolazi oko 80 %")
    assert "u satima 15–21 h oko 50 %" in tekst
    assert "više struje dolazi iz hidroelektrana (20 % → 50 %)" in tekst


def test_objasnjenje_se_ne_prikazuje_kad_podaci_ne_pokazuju_razliku():
    # isti miks u svim satima: razlika među satima nije iz sastava proizvodnje
    isti = _sedam_dana(lambda h: {"B02": 600.0, "B12": 400.0})
    assert objasnjenje_razlike(isti, set(range(0, 6)), set(range(15, 21)), FAKTORI, CET) is None
    # malo pomjeranje (5 p.p.): ispod praga od 10 p.p.
    malo = _sedam_dana(lambda h: {"B02": 650.0, "B12": 350.0} if h < 6 else {"B02": 600.0, "B12": 400.0})
    assert objasnjenje_razlike(malo, set(range(0, 6)), set(range(15, 21)), FAKTORI, CET) is None
    # premalo izmjerenih sati (samo jedan dan)
    jedan_dan = {k: v for k, v in _sedam_dana(lambda h: {"B02": 800.0, "B12": 200.0} if h < 6 else {"B02": 500.0, "B12": 500.0}).items()
                 if k < datetime(2026, 12, 5, tzinfo=UTC)}
    assert objasnjenje_razlike(jedan_dan, set(range(0, 6)), set(range(15, 21)), FAKTORI, CET) is None
    assert objasnjenje_razlike(isti, set(), {15}, FAKTORI, CET) is None


def test_co2_i_usteda_uticnice():
    # mašina za sudove 0,8 kWh: sada 500 g/kWh -> 400 g; u najzelenijem satu 300 g/kWh -> 240 g; ušteda 160 g
    assert co2_grama(0.8, 500) == pytest.approx(400)
    assert usteda_ako_se_saceka(0.8, 500, 300) == pytest.approx(160)
    assert usteda_ako_se_saceka(0.8, 300, 500) == 0


# ---------- usklađivanje procjene sa izmjerenim satima ----------

def sati_unazad(vrijednosti, sada):
    """Vrijednosti za posljednje sate, redom od najstarijeg do sata prije `sada`."""
    n = len(vrijednosti)
    return {sada - timedelta(hours=n - i): v for i, v in enumerate(vrijednosti)}


def test_faktor_je_prosjek_odnosa_posljednjih_6_sati():
    sada = T0
    # 8 sati; koriste se samo posljednjih 6 (odnosi 0,9 i 1,1 naizmjenično -> prosjek 1,0)
    izmjereno = sati_unazad([500, 500, 90, 110, 90, 110, 90, 110], sada)
    procijenjeno = sati_unazad([100] * 8, sada)
    assert faktor_uskladjivanja(izmjereno, procijenjeno, sada) == pytest.approx(1.0)
    izmjereno = sati_unazad([80, 80, 80], sada)
    assert faktor_uskladjivanja(izmjereno, procijenjeno, sada) == pytest.approx(0.8)


def test_faktor_je_u_granicama_07_do_13():
    sada = T0
    procijenjeno = sati_unazad([100] * 6, sada)
    assert faktor_uskladjivanja(sati_unazad([10] * 6, sada), procijenjeno, sada) == FAKTOR_NAJMANJE == 0.7
    assert faktor_uskladjivanja(sati_unazad([500] * 6, sada), procijenjeno, sada) == FAKTOR_NAJVISE == 1.3
    # jedan neobičan sat ne iskrivi sve: 5 × 1,0 i jednom 3,0 -> 1,33 -> ograničeno na 1,3
    assert faktor_uskladjivanja(sati_unazad([100] * 5 + [300], sada), procijenjeno, sada) == 1.3


def test_bez_uskladjivanja_ako_je_posljednji_sat_stariji_od_12_h():
    sada = T0
    izmjereno = {sada - timedelta(hours=13): 300, sada - timedelta(hours=14): 300}
    procijenjeno = {t: 200 for t in izmjereno}
    assert faktor_uskladjivanja(izmjereno, procijenjeno, sada) is None
    # posljednji sat od prije 12 h se još koristi, stariji od toga ne
    izmjereno[sada - timedelta(hours=12)] = 220
    procijenjeno[sada - timedelta(hours=12)] = 200
    assert faktor_uskladjivanja(izmjereno, procijenjeno, sada) == pytest.approx(1.1)


def test_bez_uskladjivanja_kad_nema_podataka_ili_procjene():
    assert faktor_uskladjivanja({}, {}, T0) is None
    assert faktor_uskladjivanja({T0 - timedelta(hours=1): 300}, {}, T0) is None
    assert faktor_uskladjivanja({T0 - timedelta(hours=1): 300}, {T0 - timedelta(hours=1): 0}, T0) is None


def test_uskladjivanje_mijenja_grame_ali_ne_zelene_ni_prljave_sate():
    procjene = dan_procjena([400, 380, 200, 150, 160, 300, 420, 450, 390, 250, 180, 330])
    uskladjene = uskladi(procjene, 0.85)
    assert [p.intenzitet for p in uskladjene] == pytest.approx([p.intenzitet * 0.85 for p in procjene])
    assert zeleni_sati(uskladjene, CET) == zeleni_sati(procjene, CET)
    assert prljavi_sati(uskladjene, CET) == prljavi_sati(procjene, CET)
    assert uskladi(procjene, None) == procjene
