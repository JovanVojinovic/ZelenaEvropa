"""Naslovi koji nisu vijesti (data/vijesti_preskoci.csv): javni pozivi, tenderi, čestitke, oglasi za posao."""
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import osvjezavanje as o
from app.db import Baza
from app.modeli import Vijest, VijestDrzava
from app.preuzimanje.rss import StavkaRss
from app.referentni_podaci import ucitaj_preskoke_vijesti_iz_csv
from app.servisi import vijesti as sv

OBRAZAC = sv.obrazac_preskoka([(r["izraz"], r["samo_na_pocetku"]) for r in ucitaj_preskoke_vijesti_iz_csv()])
OBRAZAC_NASLOVA, OBRAZAC_OPISA = sv.obrasci_preskoka(
    (r["izraz"], r["samo_na_pocetku"], r["i_u_opisu"]) for r in ucitaj_preskoke_vijesti_iz_csv())
SADA = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)


@pytest.mark.parametrize("naslov", [
    "JAVNI POZIV za angažovanje pravnog eksperta za izradu Nacrta zakona o zaštiti zemljišta",
    "Javni poziv za dodjelu sredstava NVO",
    "Srećan Svjetski dan volontera/ki",
    "SREĆNA Nova godina!",
    "Čestitka povodom Dana nezavisnosti",
    "Oglas za radno mjesto: savjetnik za kvalitet vazduha",
    "Poziv medijima da isprate regionalnu radionicu u Podgorici",
    "POZIV za učešće u LAG-u Gorska Vila",
    "Konkurs za najbolju ekološku fotografiju",
    "Tender za nabavku mjernih stanica",
    "„Tender\" – nabavka opreme",  # navodnik prije riječi na početku
    "Nabavka usluga monitoringa",
    "Call for applications: Climate Leaders 2027",
    "Vacancy: Policy Officer (Energy)",
    "Job opening at the Energy Community Secretariat",
    # dodato 12. 12. 2026 (pregled vijesti na hostingu)
    "What a successful EPR system should look like? [Promoted Content]",
    "Strong on research, short on money: EU’s fusion energy gap with US and China [Partner Content]",
    "Daily News 09 / 12 / 2026",
    "Energetska zajednica objavila konkurs za devet radnih mesta u Beču i širom Zapadnog Balkana",
    "Agencija traži kandidate za pet radnih mjesta",
])
def test_preskace_se(naslov):
    assert sv.nije_vijest(OBRAZAC, naslov)


@pytest.mark.parametrize("naslov", [
    "Clean energy technologies are driving job creation in the EU",  # „job" sam nije oglas
    "EPCG raspisala tender za solarnu elektranu Briska Gora",  # tender u sredini naslova = vijest
    "Montenegro launches tender for 250 MW solar plant",
    "NGOs call for coal exit by 2030",  # „call for" u sredini = vijest
    "Vlada uputila poziv Evropskoj komisiji",
    "Rezultati konkursa: Podgorica dobija nove autobuse",  # počinje sa „Rezultati"
    "Strateške karte buke",
    "SAOPŠTENJE ZA JAVNOST – Veoma visoke koncentracije zagađujućih materija u vazduhu u Pljevljima",
    "Srećković: nova pravila za otpad",  # „srećn*"/„srećan" su cijele riječi, ne dio prezimena
    "Former minister promoted to head the Energy Community",  # samo „promoted", bez „content"
    "EU partner countries agree on content of new climate pact",
    "Commission adopts daily news digest rules for energy markets",  # „daily news" samo na početku
])
def test_vijest_ostaje(naslov):
    assert not sv.nije_vijest(OBRAZAC, naslov)


def test_nove_vijesti_preskace_po_naslovu():
    stavke = [StavkaRss("Srećan Svjetski dan volontera/ki", "https://ozon.org.me/a", "", SADA),
              StavkaRss("Akcija čišćenja obale", "https://ozon.org.me/b", "", SADA)]
    redovi = sv.nove_vijesti(stavke, izvor="Ozon", jezik="cnr", opsti=False, obrazac_teme=None,
                             poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA, obrazac_presk=OBRAZAC)
    assert [r["naslov"] for r in redovi] == ["Akcija čišćenja obale"]


def test_ranije_preuzete_se_uklanjaju_iz_baze():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    with sessionmaker(engine)() as s:
        for vid, naslov in [(1, "JAVNI POZIV za pravnog eksperta"), (2, "Strateške karte buke")]:
            s.add(Vijest(id=vid, link=f"l{vid}", naslov=naslov, naslov_kljuc=f"k{vid}", opis="", izvor="Agencija",
                         jezik="cnr", objavljeno=SADA, preuzeto=SADA))
            s.add(VijestDrzava(vijest_id=vid, iso3="MNE"))
        s.commit()
        assert o.ukloni_preskocene(s, OBRAZAC) == 1
        s.commit()
        assert list(s.scalars(select(Vijest.naslov))) == ["Strateške karte buke"]
        assert list(s.scalars(select(VijestDrzava.vijest_id))) == [2]


def test_ranije_preuzete_van_teme_se_uklanjaju_samo_iz_opstih_izvora():
    from app.modeli import RssIzvor
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    teme = sv.spoji_obrasce(["energet*", "solar*"])
    izuzeci = sv.spoji_obrasce(["ministarstv* energetike"])
    with sessionmaker(engine)() as s:
        s.add(RssIzvor(naziv="Vijesti", url="u1", sajt="s1", jezik="cnr", opsti=True))
        s.add(RssIzvor(naziv="Ozon", url="u2", sajt="s2", jezik="cnr", opsti=False))
        for vid, naslov, izvor in [(1, "Dopis Ministarstvu energetike", "Vijesti"),
                                   (2, "Nova solarna elektrana", "Vijesti"),
                                   (3, "Dopis Ministarstvu energetike", "Ozon")]:  # tematski izvor: ostaje
            s.add(Vijest(id=vid, link=f"l{vid}", naslov=naslov, naslov_kljuc=f"k{vid}", opis="", izvor=izvor,
                         jezik="cnr", objavljeno=SADA, preuzeto=SADA))
        s.commit()
        assert o.ukloni_van_teme(s, teme, izuzeci) == 1
        s.commit()
        assert sorted(s.scalars(select(Vijest.id))) == [2, 3]


def test_portal_sa_temom_u_naslovu_brise_vijest_kojoj_je_tema_samo_u_opisu():
    from app.modeli import RssIzvor
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    teme = sv.spoji_obrasce(["energet*", "solar*"])
    with sessionmaker(engine)() as s:
        s.add(RssIzvor(naziv="Vijesti", url="u1", sajt="s1", jezik="cnr", opsti=True, tema_u_naslovu=True))
        s.add(RssIzvor(naziv="Evropska komisija", url="u2", sajt="s2", jezik="en", opsti=True, tema_u_naslovu=False))
        for vid, naslov, opis, izvor in [
            (1, "Osnovan Opštinski odbor u Nikšiću", "… i energetska efikasnost u programu", "Vijesti"),
            (2, "Nova solarna elektrana", "", "Vijesti"),
            (3, "EU pojačava pritisak na Rusiju", "Sankcije pogađaju energetski sektor", "Evropska komisija"),
        ]:
            s.add(Vijest(id=vid, link=f"l{vid}", naslov=naslov, naslov_kljuc=f"k{vid}", opis=opis, izvor=izvor,
                         jezik="cnr", objavljeno=SADA, preuzeto=SADA))
        s.commit()
        assert o.ukloni_van_teme(s, teme, None) == 1
        s.commit()
        # Komisija i dalje gleda naslov i opis (ostaje kako je bila)
        assert sorted(s.scalars(select(Vijest.id))) == [2, 3]


def test_nova_vijest_portala_sa_temom_samo_u_opisu_se_ne_uzima():
    teme = sv.spoji_obrasce(["energet*"])
    stavke = [StavkaRss(naslov="EU pojačava pritisak na Rusiju", link="https://a/1", opis="Pogođen energetski sektor",
                        objavljeno=SADA),
              StavkaRss(naslov="Energetska zajednica o uglju", link="https://a/2", opis="", objavljeno=SADA)]
    zajedno = dict(izvor="Vijesti", jezik="cnr", opsti=True, obrazac_teme=teme, sada=SADA)
    samo_naslov = sv.nove_vijesti(stavke, poznati_linkovi=set(), poznati_kljucevi=set(), tema_u_naslovu=True, **zajedno)
    i_opis = sv.nove_vijesti(stavke, poznati_linkovi=set(), poznati_kljucevi=set(), **zajedno)
    assert [r["link"] for r in samo_naslov] == ["https://a/2"]
    assert len(i_opis) == 2


def test_placeni_sadrzaj_se_preskace_i_kad_je_oznaka_samo_u_opisu():
    stavke = [StavkaRss("Europe’s grid needs flexibility", "https://euractiv.com/a",
                        "Sponsored by X. [Promoted Content] Read more", SADA),
              StavkaRss("Ministers agree on ETS 2 delay", "https://euractiv.com/b", "Carbon price deal", SADA),
              StavkaRss("Farmers and energy security [Partner Content]", "https://euractiv.com/c", "", SADA)]
    redovi = sv.nove_vijesti(stavke, izvor="Euractiv", jezik="en", opsti=False, obrazac_teme=None,
                             poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA,
                             obrazac_presk=OBRAZAC_NASLOVA, obrazac_opisa=OBRAZAC_OPISA)
    assert [r["link"] for r in redovi] == ["https://euractiv.com/b"]


def test_oglas_za_posao_samo_u_opisu_ostaje():
    # Pravila za oglase gledaju samo naslov (opis vijesti često pominje radna mjesta)
    stavke = [StavkaRss("Zatvaranje rudnika do 2035.", "https://a/1", "Plan za 1.000 radnih mjesta u regionu", SADA)]
    redovi = sv.nove_vijesti(stavke, izvor="Vijesti", jezik="cnr", opsti=False, obrazac_teme=None,
                             poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA,
                             obrazac_presk=OBRAZAC_NASLOVA, obrazac_opisa=OBRAZAC_OPISA)
    assert len(redovi) == 1


def test_cirilica_se_preskace_u_svim_feedovima():
    stavke = [StavkaRss("Забрзување на енергетската транзиција", "https://p.mk/1", "", SADA),
              StavkaRss("Ubrzavanje energetske tranzicije", "https://p.mk/2", "", SADA)]
    for izvor in ("Balkan Green Energy News", "Balkan Green Energy News (srpski)", "Vijesti"):
        redovi = sv.nove_vijesti(stavke, izvor=izvor, jezik="sr", opsti=False, obrazac_teme=None,
                                 poznati_linkovi=set(), poznati_kljucevi=set(), sada=SADA)
        assert [r["naslov"] for r in redovi] == ["Ubrzavanje energetske tranzicije"]


def test_ranije_preuzete_placene_cirilicne_i_daily_news_se_uklanjaju_iz_baze():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Baza.metadata.create_all(engine)
    with sessionmaker(engine)() as s:
        for vid, naslov, opis in [
            (1, "Chinese Companies Bet on Europe [Promoted Content]", ""),
            (2, "Europe’s transition needs molecules", "[Partner Content] by Y"),  # oznaka samo u opisu
            (3, "Daily News 09 / 12 / 2026", ""),
            (4, "Забрзување на енергетската транзиција во Северна Македонија", ""),
            (5, "Energetska zajednica objavila konkurs za devet radnih mesta u Beču", ""),
            (6, "Ministers push back on reopening ETS 2", "Carbon price endgame"),
        ]:
            s.add(Vijest(id=vid, link=f"l{vid}", naslov=naslov, naslov_kljuc=f"k{vid}", opis=opis, izvor="X",
                         jezik="en", objavljeno=SADA, preuzeto=SADA))
            s.add(VijestDrzava(vijest_id=vid, iso3="MKD"))
        s.commit()
        assert o.ukloni_preskocene(s, OBRAZAC_NASLOVA, OBRAZAC_OPISA) == 5
        s.commit()
        assert list(s.scalars(select(Vijest.id))) == [6]
        assert list(s.scalars(select(VijestDrzava.vijest_id))) == [6]


def test_csv_pravila_naslov_ili_opis():
    redovi = {r["izraz"]: r for r in ucitaj_preskoke_vijesti_iz_csv()}
    assert redovi["promoted content"]["i_u_opisu"] and redovi["partner content"]["i_u_opisu"]
    assert redovi["daily news"]["samo_na_pocetku"] and not redovi["daily news"]["i_u_opisu"]
    assert not redovi["radnih mesta"]["i_u_opisu"]

