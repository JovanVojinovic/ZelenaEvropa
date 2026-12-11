"""Generator tragova zagonetke, izbor države dana, udaljenost i smjer (probni podaci, vidi zagonetka_probni_podaci.py)."""
from datetime import timedelta

import pytest

from app.servisi.poredjenje import ocjena_prema_eu
from app.servisi.zagonetka import (
    BROJ_TRAGOVA, EU, KRATKO_GRUPA, KRATKO_PRAGA, KRATKO_TREND, NAJVISE_KRATKO, NAZIVI_STATUSA_PUTA, POCETAK, POREDI,
    PRAG_PANELA, PUT, RANG, SLOVO, STATUS, SUSJED, TREND, UZIVO_IZVORI, UZIVO_MAPA, UZOR, VREMEPLOV, _uslovi_uzivo,
    brojevi_kandidata, broj_zagonetke, dan_zagonetke, drzava_dana, drzava_vjezbe, ispravan_plan, naziv_smjera,
    plan_igre, smjer_stepeni, trag_slovo, trag_susjed, tragovi_godisnji, tragovi_uzivo, udaljenost_km,
)
from testovi.zagonetka_probni_podaci import napravi_cinjenice

OSTRVA = {"MLT", "ISL", "CYP"}


@pytest.fixture(scope="module")
def c():
    return napravi_cinjenice(seme=7)


@pytest.fixture(scope="module")
def planovi(c):
    return {t: plan_igre(c, t, f"test-{t}")[0] for t in c.drzave}


# ---------- Država dana i vježba ----------

def test_drzava_dana_se_ne_ponavlja_dok_se_ne_prodju_sve(c):
    for ciklus in range(3):
        prvi = POCETAK + timedelta(days=ciklus * len(c.drzave))
        dani = [drzava_dana(prvi + timedelta(days=i), c.drzave) for i in range(len(c.drzave))]
        assert sorted(dani) == sorted(c.drzave)


def test_drzava_dana_je_determinisana_i_nikad_dva_dana_zaredom(c):
    dani = [drzava_dana(POCETAK + timedelta(days=i), c.drzave) for i in range(41 * 6)]
    assert dani == [drzava_dana(POCETAK + timedelta(days=i), c.drzave) for i in range(41 * 6)]
    assert all(a != b for a, b in zip(dani, dani[1:]))
    # različiti ciklusi imaju različit redosljed
    assert dani[:41] != dani[41:82]


def test_broj_zagonetke():
    assert broj_zagonetke(POCETAK) == 1
    assert dan_zagonetke(30) == POCETAK + timedelta(days=29)


def test_vjezba_je_ista_za_isti_token_i_pokriva_drzave(c):
    assert drzava_vjezbe("0123456789abcdef", c.drzave) == drzava_vjezbe("0123456789abcdef", c.drzave)
    izabrane = {drzava_vjezbe(f"{i:016x}", c.drzave) for i in range(2000)}
    assert izabrane == set(c.drzave)


# ---------- Udaljenost i smjer ----------

def test_udaljenost_i_smjer():
    podgorica, beograd, rim = (42.4411, 19.2636), (44.8040, 20.4651), (41.8919, 12.5113)
    assert 270 < udaljenost_km(podgorica, beograd) < 290
    assert naziv_smjera(smjer_stepeni(podgorica, beograd)) == "sjever"
    assert naziv_smjera(smjer_stepeni(podgorica, rim)) == "zapad"
    assert naziv_smjera(smjer_stepeni(beograd, podgorica)) == "jug"
    assert naziv_smjera(359) == "sjever" and naziv_smjera(46) == "sjeveroistok"


# ---------- Plan tragova ----------

def test_uvijek_6_tragova_sesti_je_susjed_i_posle_svih_ostaje_jedna(c, planovi):
    for t, plan in planovi.items():
        assert len(plan) == BROJ_TRAGOVA, t
        assert plan[-1].vrsta == SUSJED, t
        assert brojevi_kandidata(c, plan)[-1] == 1, t
        assert c.iz_maske(c.sve & plan[0].maska & plan[1].maska & plan[2].maska & plan[3].maska & plan[4].maska
                          & plan[5].maska) == [t]
        assert ispravan_plan(c, t, plan), t


def test_svaki_trag_je_tacan_za_trazenu_drzavu(c, planovi):
    for t, plan in planovi.items():
        for tr in plan:
            assert t in c.iz_maske(tr.maska), (t, tr.kljuc)


def test_broj_kandidata_opada_i_tok_je_postepen(c, planovi):
    posle_cetvrtog = []
    for t, plan in planovi.items():
        brojevi = brojevi_kandidata(c, plan)
        assert brojevi[0] >= 10, (t, brojevi)  # prvi trag je širok
        assert brojevi[2] >= 2, (t, brojevi)   # država nije jasna prije 4. traga
        assert all(b < a for a, b in zip([len(c.drzave)] + brojevi[:3], brojevi[:4])), (t, brojevi)
        posle_cetvrtog.append(brojevi[3])
    # poželjno najviše 3 posle 4. traga: za veliku većinu država
    assert sum(1 for b in posle_cetvrtog if b <= 3) >= 0.8 * len(posle_cetvrtog)


def test_broj_kandidata_je_tacan(c, planovi):
    """Broj posle svakog traga = države koje zadovoljavaju SVE dosadašnje tragove; pogrešno pogađane se ne broje."""
    plan = planovi["PRT"]
    skup = set(c.drzave)
    for tr, broj in zip(plan, brojevi_kandidata(c, plan)):
        skup &= set(c.iz_maske(tr.maska))
        assert len(skup) == broj
    pogresni = [d for d in c.iz_maske(plan[0].maska) if d != "PRT"][:2]
    sa_pokusajima = brojevi_kandidata(c, plan[:2], iskljuci=c.maska(pogresni))
    assert sa_pokusajima[-1] == len((set(c.iz_maske(plan[0].maska)) & set(c.iz_maske(plan[1].maska))) - set(pogresni))


def test_maske_tragova_odgovaraju_podacima_sa_mape(c):
    """Nezavisna provjera: strana prosjeka EU, rang u opsegu i poređenje se računaju kao na mapi i u tabeli."""
    for t in ("MNE", "DEU", "PRT", "TUR"):
        for tr in tragovi_godisnji(c, t, ["DEU", "FRA", "MNE"]):
            p = c.pokazatelji.get(tr.pokazatelj)
            if tr.vrsta == EU:
                eu = p.eu[1]
                o = ocjena_prema_eu((p.vrijednosti[t][1] - eu) / abs(eu) * 100, p.vece_je_bolje)
                ocekivano = {d for d, (_, v) in p.vrijednosti.items()
                             if ocjena_prema_eu((v - eu) / abs(eu) * 100, p.vece_je_bolje) == o}
                assert set(c.iz_maske(tr.maska)) == ocekivano
            elif tr.vrsta == RANG:
                od, do = map(int, tr.kljuc.split(":")[2].split("-"))
                assert od <= p.rangovi[t] <= do
                assert set(c.iz_maske(tr.maska)) == {d for d, r in p.rangovi.items() if od <= r <= do}
            elif tr.vrsta == POREDI:
                vr = p.vrijednosti[tr.referenca][1]
                veca = tr.kljuc.endswith(":vece")
                assert (p.vrijednosti[t][1] > vr) == veca
                assert tr.referenca not in c.iz_maske(tr.maska)


def test_reference_se_ne_ponavljaju_i_nisu_trazena(planovi):
    for t, plan in planovi.items():
        reference = [tr.referenca for tr in plan if tr.referenca]
        assert len(reference) == len(set(reference)), t
        assert t not in reference


def test_ista_vrsta_najvise_dva_puta(planovi):
    for t, plan in planovi.items():
        vrste = [tr.vrsta for tr in plan]
        assert all(vrste.count(v) <= 2 for v in vrste), (t, vrste)


def test_tragovi_iz_panela_kandidata_tek_kad_odgovara_najvise_7(c, planovi):
    for t, plan in planovi.items():
        brojevi = [len(c.drzave)] + brojevi_kandidata(c, plan)
        for i, tr in enumerate(plan):
            if tr.iz_panela:
                assert brojevi[i] <= PRAG_PANELA, (t, tr.kljuc, brojevi)


def test_proizvodnja_po_izvorima_je_iz_panela(c):
    for t in c.drzave:
        _, iz_izvora = tragovi_uzivo(c, t, ["DEU"])
        assert all(tr.iz_panela and tr.vrsta == UZIVO_IZVORI for tr in iz_izvora)


def test_pokazatelj_bez_podatka_se_preskace(c, planovi):
    """Turska nema udio OIE: nijedan trag o tom pokazatelju; država bez podatka ne odgovara tragu o njemu."""
    assert not [tr for tr in tragovi_godisnji(c, "TUR", ["DEU", "FRA"]) if tr.pokazatelj == "udio_oie_u_bruto_potrosnji"]
    for t in ("MNE", "DEU", "PRT"):
        for tr in tragovi_godisnji(c, t, ["DEU", "FRA"]):
            if tr.pokazatelj == "udio_oie_u_bruto_potrosnji":
                assert "TUR" not in c.iz_maske(tr.maska) and "GBR" not in c.iz_maske(tr.maska), tr.kljuc


def test_drzave_bez_struje_uzivo(c):
    bez = {"ISL", "MLT", "TUR", "UKR"}
    for t in bez:
        sa_mape, iz_izvora = tragovi_uzivo(c, t, ["DEU"])
        assert sa_mape == [] and iz_izvora == []
    for t in ("DEU", "SRB", "FRA"):
        sa_mape, iz_izvora = tragovi_uzivo(c, t, ["DEU", "FRA"])
        for tr in sa_mape + iz_izvora:
            assert not bez & set(c.iz_maske(tr.maska)), tr.kljuc


def test_trag_uzivo_link_dodaje_liniju_za_poredjenje(c):
    """Trag „čistija nego Njemačka/EU u svakom satu" vodi na grafik 7 dana sa linijom te države ili EU."""
    vidjeno = set()
    for t in c.uzivo.drzave:
        sa_mape, _ = tragovi_uzivo(c, t, ["DEU"])
        for tr in sa_mape:
            if ":ref:" in tr.kljuc:
                assert tr.link["poredi"] == "DEU" and tr.link["rezim"] == "sada"
                vidjeno.add("ref")
            elif ":eu:" in tr.kljuc:
                assert tr.link["poredi"] == "EU"
                vidjeno.add("eu")
            else:
                assert "poredi" not in tr.link
    assert vidjeno == {"ref", "eu"}  # probni podaci daju obje vrste


def test_trag_uzivo_vazi_u_svakom_od_24_sata(c):
    """Uslov koji ne važi u jednom satu (od 24) ne daje trag; maska sadrži samo države za koje važi svih 24 h."""
    for t in c.uzivo.drzave:
        sa_mape, _ = tragovi_uzivo(c, t, ["DEU", "FRA"])
        for tr in sa_mape:
            mjera = tr.kljuc.split(":")[1]
            kljuc = ":".join(tr.kljuc.split(":")[2:])
            for d in c.iz_maske(tr.maska):
                assert _uslovi_uzivo(c.uzivo, d, mjera, ["DEU", "FRA"]).get(kljuc), (t, tr.kljuc, d)
    # pokvari jedan sat: država prestaje da bude „čistija od Njemačke" u svakom satu
    s, deu = c.uzivo.drzave["FRA"], c.uzivo.drzave["DEU"]
    zajednicki = [h for h in s.sati if h in deu.sati and s.posljednji - timedelta(hours=23) <= h <= s.posljednji]
    stari = {h: s.sati[h].intenzitet for h in zajednicki}
    try:
        for h in zajednicki:
            s.sati[h].intenzitet = deu.sati[h].intenzitet * 0.5
        s.mapa_intenzitet = deu.mapa_intenzitet * 0.5
        assert _uslovi_uzivo(c.uzivo, "FRA", "intenzitet", ["DEU"])["ref:DEU:bolje"]
        s.sati[zajednicki[3]].intenzitet = deu.sati[zajednicki[3]].intenzitet * 2
        assert not _uslovi_uzivo(c.uzivo, "FRA", "intenzitet", ["DEU"])["ref:DEU:bolje"]
    finally:
        for h, v in stari.items():
            s.sati[h].intenzitet = v


def test_trag_uzivo_zamjenjuje_godisnji_i_plan_ostaje_ispravan(c, planovi):
    ima_uzivo = [t for t, plan in planovi.items() if any(tr.uzivo for tr in plan)]
    assert ima_uzivo  # sa probnim podacima bar neke države dobijaju trag uživo
    for t in ima_uzivo:
        plan = planovi[t]
        assert sum(1 for tr in plan if tr.vrsta == UZIVO_MAPA) <= 1
        assert sum(1 for tr in plan if tr.vrsta == UZIVO_IZVORI) <= 1


def test_ostrvske_drzave_nemaju_kopnenu_granicu(c, planovi):
    for t in OSTRVA:
        tr = trag_susjed(c, t, c.sve)
        assert tr.kljuc == "susjed:nema"
        assert set(c.iz_maske(tr.maska)) == OSTRVA
        assert planovi[t][-1].kljuc == "susjed:nema"


def test_susjed_ostavlja_najmanje_kandidata(c, planovi):
    plan = planovi["SRB"]
    maska = c.sve
    for tr in plan[:5]:
        maska &= tr.maska
    izabrani = plan[-1].kljuc.split(":")[1]
    assert izabrani in c.susjedi["SRB"]
    def broj(s):
        return sum(1 for d in c.iz_maske(maska) if s in c.susjedi[d])
    assert broj(izabrani) == min(broj(s) for s in c.susjedi["SRB"])


def test_otkriveni_tragovi_ostaju_isti(c):
    plan, _ = plan_igre(c, "DEU", "seme-x")
    kljucevi = [tr.kljuc for tr in plan[:3]]
    ponovo, zamijenjeni = plan_igre(c, "DEU", "seme-x", otkriveni=kljucevi)
    assert [tr.kljuc for tr in ponovo[:3]] == kljucevi and zamijenjeni == {}


def test_trag_uzivo_koji_vise_ne_vazi_se_zamjenjuje(c):
    """Otkriven trag uživo koji više ne važi: na njegovom mjestu je godišnji trag, i to se javlja."""
    plan, _ = plan_igre(c, "DEU", "seme-x")
    kljucevi = [tr.kljuc for tr in plan[:2]] + ["uzivo:intenzitet:ref:XXX:bolje"]
    novi, zamijenjeni = plan_igre(c, "DEU", "seme-x", otkriveni=kljucevi)
    assert zamijenjeni == {2: "uzivo:intenzitet:ref:XXX:bolje"}
    assert not novi[2].uzivo and len(novi) == BROJ_TRAGOVA and brojevi_kandidata(c, novi)[-1] == 1


def test_isti_godisnji_tragovi_za_sve_korisnike(c):
    """Bez živih podataka plan zavisi samo od dana; izabrana država korisnika mijenja najviše jedno poređenje."""
    bez = napravi_cinjenice(seme=7, sa_uzivo=False)
    a, _ = plan_igre(bez, "PRT", "dan-2026-12-11")
    b, _ = plan_igre(bez, "PRT", "dan-2026-12-11")
    assert [tr.kljuc for tr in a] == [tr.kljuc for tr in b]
    sa_ref, _ = plan_igre(bez, "PRT", "dan-2026-12-11", ref="SVN")
    razlike = [(x.kljuc, y.kljuc) for x, y in zip(a, sa_ref) if x.kljuc != y.kljuc]
    assert len([r for r in razlike if not r[0].startswith("susjed")]) <= 1
    assert all(r[1].startswith(("poredi:", "susjed:")) for r in razlike)


def test_odnos_prema_eu_najranije_kao_treci_trag(planovi):
    from app.servisi.zagonetka import STATUS
    for t, plan in planovi.items():
        assert all(tr.vrsta != STATUS for tr in plan[:2]), (t, [tr.kljuc for tr in plan])


def test_isti_godisnji_pokazatelj_samo_jednom_osim_kad_drugacije_ne_ide(c, planovi):
    """Izuzetak (pokazatelj dvaput) samo kad plan po strogom pravilu ne postoji."""
    from app.servisi.zagonetka import (
        NAJVISE_PO_POKAZATELJU, POZNATE, OSTALE_REFERENCE, ponovljeni_pokazatelji, sastavi_plan,
    )
    izuzeci = []
    for t, plan in planovi.items():
        if ponovljeni_pokazatelji(plan):
            pool = tragovi_godisnji(c, t, list(POZNATE + OSTALE_REFERENCE))
            assert sastavi_plan(c, t, pool, f"test-{t}", None, 250, NAJVISE_PO_POKAZATELJU) is None, t
            izuzeci.append(t)
    assert len(izuzeci) <= 5, izuzeci  # rijetko: samo države sa malo pokazatelja


def test_trag_blizu_prosjeka_kaze_gdje_se_vidi(c):
    for t in c.drzave:
        for tr in tragovi_godisnji(c, t, ["DEU"]):
            if tr.kljuc.startswith("eu:") and tr.kljuc.endswith(":blizu"):
                assert "±10 %" in tr.tekst and "sredini legende" in tr.tekst
                return
    pytest.fail("nijedan trag blizu prosjeka EU u probnim podacima")


def test_prvi_trag_nije_o_istom_pokazatelju_kao_juce(c):
    """Grupe pokazatelja prvog traga se smjenjuju po danima (nikad ista vrsta i isti pokazatelj dva dana zaredom)."""
    from app.citanje_zagonetke import osnovni_plan  # noqa: F401 (isti put kao API)
    from app.servisi.zagonetka import pokazatelji_prvog_traga
    assert pokazatelji_prvog_traga(None) is None
    for k in range(6):
        danas = pokazatelji_prvog_traga(POCETAK + timedelta(days=k))
        sutra = pokazatelji_prvog_traga(POCETAK + timedelta(days=k + 1))
        assert danas and sutra and not danas & sutra
    for k in range(3):
        dan = POCETAK + timedelta(days=k)
        prvi = pokazatelji_prvog_traga(dan)
        for t in c.drzave:
            plan, _ = plan_igre(c, t, f"dan-{dan}", prvi=prvi)
            assert plan[0].pokazatelj in prvi, (dan, t, plan[0].kljuc)
            assert not plan[0].uzivo


def test_trag_uzivo_nikad_prvi(planovi):
    for t, plan in planovi.items():
        assert not plan[0].uzivo, (t, plan[0].kljuc)


def test_udio_izvora_najveci_prag_koji_vazi(c):
    from app.servisi.zagonetka import PRAGOVI_IZVORA, REZERVA_PRAGA, _uslovi_izvora
    pragovi = {k: v for k, v, _ in PRAGOVI_IZVORA}
    nadjeno = 0
    for t in c.uzivo.drzave:
        _, iz_izvora = tragovi_uzivo(c, t, ["DEU"])
        uslovi = _uslovi_izvora(c.uzivo, t)
        po_grupi = {}
        for tr in iz_izvora:
            if tr.kljuc.startswith("izvori:udio:"):
                _, _, g, k = tr.kljuc.split(":")
                assert g not in po_grupi  # najviše jedan prag po izvoru
                po_grupi[g] = k
                najmanji = uslovi[f"najmanji:{g}"]
                assert najmanji >= pragovi[k] + REZERVA_PRAGA
                vise = [v for v in pragovi.values() if v > pragovi[k]]
                assert all(najmanji < v + REZERVA_PRAGA for v in vise), (t, g, k, najmanji)
                nadjeno += 1
    assert nadjeno


def test_trag_o_odsustvu_samo_kad_nijedan_o_prisustvu_ne_ide(c):
    """umetni_uzivo: trag o onome što država ima ima prednost; „bez …" samo kad nijedan takav ne može u plan."""
    from app.servisi.zagonetka import (
        POZNATE, OSTALE_REFERENCE, _najbolja_zamjena, sastavi_sigurno, umetni_uzivo,
    )
    provjereno = 0
    for t in c.uzivo.drzave:
        _, iz_izvora = tragovi_uzivo(c, t, ["DEU"])
        ima = [tr for tr in iz_izvora if not tr.kljuc.startswith("izvori:bez:")]
        nema = [tr for tr in iz_izvora if tr.kljuc.startswith("izvori:bez:")]
        if not nema:
            continue
        osnovni = sastavi_sigurno(c, t, tragovi_godisnji(c, t, list(POZNATE + OSTALE_REFERENCE)), f"test-{t}")
        plan = umetni_uzivo(c, t, osnovni, [], iz_izvora)
        izabran = [tr.kljuc for tr in plan if tr.uzivo]
        moze_ima = _najbolja_zamjena(c, t, osnovni, ima, (5, 4, 3, 2), 0) is not None
        if moze_ima:
            assert izabran and not izabran[0].startswith("izvori:bez:"), (t, izabran)
        elif izabran:
            assert izabran[0].startswith("izvori:bez:")
        provjereno += 1
    assert provjereno


def test_svaki_trag_ima_kratku_verziju_do_32_znaka(c):
    """Kartica na mapi prikazuje svaki trag u jednom redu: `kratko` postoji za svaku vrstu i nije duže od 32
    znaka, i kad je imenovana država bilo koja država sa mape (najduži nazivi se skraćuju: UK, BiH …)."""
    vrste = set()
    sve = list(c.drzave)
    for t in c.drzave:
        sa_mape, iz_izvora = tragovi_uzivo(c, t, sve)
        tragovi = tragovi_godisnji(c, t, sve) + sa_mape + iz_izvora + [trag_susjed(c, t, c.sve), trag_slovo(c, t)]
        for tr in tragovi:
            vrste.add(tr.vrsta)
            assert tr.kratko and tr.kratko == tr.kratko.strip(), tr.kljuc
            assert len(tr.kratko) <= NAJVISE_KRATKO, (tr.kljuc, tr.kratko, len(tr.kratko))
    assert vrste == {EU, RANG, POREDI, VREMEPLOV, PUT, STATUS, TREND, UZOR, UZIVO_MAPA, UZIVO_IZVORI, SUSJED, SLOVO}
    # najduže moguće varijante (svi pragovi, grupe izvora i statusi Puta) i kad ih probni podaci ne daju
    for g in KRATKO_GRUPA:
        assert len(f"Najviše struje iz {KRATKO_GRUPA[g]}") <= NAJVISE_KRATKO
        for k in KRATKO_PRAGA.values():
            assert len(f"Iz {KRATKO_GRUPA[g]} > {k} struje") <= NAJVISE_KRATKO
    for s in NAZIVI_STATUSA_PUTA.values():
        assert len(f"Put do 2030: {s}") <= NAJVISE_KRATKO
    for kod, (naziv, rast, _) in KRATKO_TREND.items():
        assert len(f"Trend: {naziv} {rast} > 33 %") <= NAJVISE_KRATKO


# ---------- detalj traga „u svakom od posljednja 24 sata čistija nego X" ----------

def _uzivo_dvije(moje, njene, mjera="intenzitet"):
    from datetime import datetime, timezone
    from app.servisi.zagonetka import PodaciUzivo, SatStruje, StrujaDrzave
    pocetak = datetime(2026, 12, 10, tzinfo=timezone.utc)

    def drzava(vrijednosti):
        sati = {pocetak + timedelta(hours=i): SatStruje(intenzitet=v, udio_oie=v, udjeli={})
                for i, v in enumerate(vrijednosti)}
        posljednji = max(sati)
        return StrujaDrzave(sati=sati, posljednji=posljednji, mapa_intenzitet=vrijednosti[-1], mapa_oie=vrijednosti[-1])
    return PodaciUzivo(drzave={"SWE": drzava(moje), "DEU": drzava(njene)}, eu_po_satu={}, eu_mapa=None)


def test_detalj_cistija_najvise_trazene_najmanje_reference():
    from app.servisi.zagonetka import detalj_poredjenja_24h
    u = _uzivo_dvije([30 + i for i in range(24)], [250 + 10 * i for i in range(24)])
    assert detalj_poredjenja_24h(u, "SWE", "DEU", "intenzitet", True, "Njemačka") == \
        "u posljednja 24 sata najviše 53 g CO₂/kWh, Njemačka najmanje 250 g CO₂/kWh."
    # OIE, „više OIE": tražena država najmanje, referenca najviše
    u = _uzivo_dvije([60 + i for i in range(24)], [20 + i for i in range(24)])
    assert detalj_poredjenja_24h(u, "SWE", "DEU", "oie", True, "Njemačka") == \
        "u posljednja 24 sata najmanje 60 %, Njemačka najviše 43 %."
    # „prljavija": tražena država najmanje, referenca najviše
    u = _uzivo_dvije([400 + i for i in range(24)], [100 + i for i in range(24)])
    assert detalj_poredjenja_24h(u, "SWE", "DEU", "intenzitet", False, "Njemačka") == \
        "u posljednja 24 sata najmanje 400 g CO₂/kWh, Njemačka najviše 123 g CO₂/kWh."


def test_detalj_rasponi_kad_se_preklapaju():
    from app.servisi.zagonetka import detalj_poredjenja_24h
    # svaki sat čistija, ali najgori sat tražene (300) je iznad najboljeg sata reference (250)
    u = _uzivo_dvije([100] * 23 + [300], [250] * 23 + [400])
    assert detalj_poredjenja_24h(u, "SWE", "DEU", "intenzitet", True, "Njemačka") == \
        "u posljednja 24 sata od 100 do 300 g CO₂/kWh, Njemačka od 250 do 400 g CO₂/kWh (poređeno sat po sat)."
