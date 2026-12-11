"""Vijesti iz RSS-a: čišćenje HTML-a, skraćivanje, duplikati, filter tema i pretraga izraza (bez mreže)."""
from datetime import datetime, timedelta, timezone

from app.preuzimanje.rss import StavkaRss, procitaj
from app.servisi import vijesti as sv

UTC = timezone.utc
SADA = datetime(2026, 12, 8, 18, 0, tzinfo=UTC)


# ---------- Čišćenje teksta ----------

def test_html_slike_i_entiteti_se_uklanjaju():
    sirovo = ('<img src="https://x.me/a.jpg" /><br /><p>Te&scaron;ko je &bdquo;rje&scaron;enje&ldquo; '
              'za&nbsp;<b>vazduh</b></p>')
    assert sv.ocisti_html(sirovo) == "Teško je „rješenje“ za vazduh"


def test_wordpress_podnozje_se_uklanja_i_bez_razmaka():
    sirovo = ('Ossian is the largest project, at 3.6 GWThe post <a href="https://x.com/a/">Scotland issues '
              'green light</a> appeared first on <a href="https://x.com">Balkan Green Energy News</a>.')
    assert sv.ocisti_html(sirovo) == "Ossian is the largest project, at 3.6 GW"


def test_zagrada_nastavka_na_kraju_se_uklanja():
    assert sv.ocisti_html("Prvi dio teksta [&hellip;]") == "Prvi dio teksta"
    assert sv.ocisti_html("Prvi dio teksta […]") == "Prvi dio teksta"


def test_skracivanje_na_granici_rijeci():
    tekst = "riječ " * 60
    kratko = sv.skrati(tekst.strip())
    assert len(kratko) <= sv.DUZINA_OPISA + 1 and kratko.endswith("riječ…")
    assert sv.skrati("Kratak opis.") == "Kratak opis."


def test_naslov_koji_je_samo_datum():
    assert sv.naslov_je_datum("08.12.2026.") and sv.naslov_je_datum("07.12.2026")
    assert not sv.naslov_je_datum("Strateške karte buke 2026.")


# ---------- Duplikati ----------

def test_kljuc_naslova_bez_dijakritika_velikih_slova_i_interpunkcije():
    assert sv.kljuc_naslova("Đurđevdan: Zagađenje u Pljevljima!") == sv.kljuc_naslova("djurdjevdan zagadjenje u pljevljima")


def test_link_bez_utm_parametara_sidra_i_kose_crte():
    link = "https://Balkangreenenergynews.com/rs/clanak/?utm_source=rss&utm_medium=rss&id=5#komentari"
    assert sv.ocisti_link(link) == "https://balkangreenenergynews.com/rs/clanak?id=5"


def stavka(naslov, link="https://a.me/1", opis="", dana=0):
    return StavkaRss(naslov, link, opis, SADA - timedelta(days=dana))


def nove(stavke, opsti=False, linkovi=None, kljucevi=None, teme=("energij*", "climate")):
    return sv.nove_vijesti(stavke, izvor="Test", jezik="cnr", opsti=opsti, obrazac_teme=sv.spoji_obrasce(list(teme)),
                           poznati_linkovi=set() if linkovi is None else linkovi,
                           poznati_kljucevi=set() if kljucevi is None else kljucevi, sada=SADA)


def test_duplikat_po_linku_i_po_naslovu():
    redovi = nove([
        stavka("Nova vjetroelektrana", "https://a.me/1?utm_source=rss"),
        stavka("Druga vijest", "https://a.me/1"),  # isti link bez utm_
        stavka("NOVA vjetroelektrana!", "https://b.me/7"),  # isti naslov, drugi izvor
        stavka("Treća vijest", "https://a.me/3"),
    ])
    assert [r["naslov"] for r in redovi] == ["Nova vjetroelektrana", "Treća vijest"]


def test_vijest_koja_je_vec_u_bazi_se_preskace():
    linkovi = {"https://a.me/1"}
    assert nove([stavka("Nešto", "https://a.me/1/")], linkovi=linkovi) == []
    kljucevi = {sv.kljuc_naslova("Već viđeno")}
    assert nove([stavka("Već viđeno", "https://a.me/9")], kljucevi=kljucevi) == []


def test_opsti_izvor_uzima_samo_vijesti_iz_tema():
    redovi = nove([stavka("Cijena energije raste", "https://a.me/1"),
                   stavka("Fudbalski rezultati", "https://a.me/2"),
                   stavka("Vijest", "https://a.me/3", opis="EU climate goals")], opsti=True)
    assert [r["link"] for r in redovi] == ["https://a.me/1", "https://a.me/3"]
    # tematski izvor: uzima se sve
    assert len(nove([stavka("Fudbalski rezultati")], opsti=False)) == 1


def test_naslov_datum_stara_vijest_i_datum_iz_buducnosti():
    redovi = nove([stavka("08.12.2026.", "https://a.me/1"),
                   stavka("Stara vijest", "https://a.me/2", dana=61),
                   StavkaRss("Iz budućnosti", "https://a.me/3", "", SADA + timedelta(days=2)),
                   StavkaRss("Bez datuma", "https://a.me/4", "", None)])
    assert [(r["naslov"], r["objavljeno"]) for r in redovi] == [("Iz budućnosti", SADA), ("Bez datuma", SADA)]


def test_opis_isti_kao_naslov_se_ne_ponavlja():
    assert nove([stavka("Naslov", opis="<p>Naslov</p>")])[0]["opis"] == ""


# ---------- Pretraga izraza ----------

def test_cijele_rijeci_i_nastavak_zvjezdicom():
    o = sv.spoji_obrasce(["Austria", "Pljevlj*"])
    assert sv.sadrzi(o, "Wind in Austria.") and sv.sadrzi(o, "u Pljevljima")
    assert not sv.sadrzi(o, "Australia") and not sv.sadrzi(o, "Austrian")


def test_veliko_pocetno_slovo_trazi_se_tacno():
    o = sv.spoji_obrasce(["Malta", "EPS"])
    assert sv.sadrzi(o, "Solar na Malta otoku") and sv.sadrzi(o, "EPS gradi")
    assert not sv.sadrzi(o, "građevinska malta") and not sv.sadrzi(o, "16 eps serije")
    # izraz malim slovima: bez obzira na veličinu slova
    assert sv.sadrzi(sv.spoji_obrasce(["energij*"]), "ENERGIJA SUNCA")


def test_izraz_od_vise_rijeci_sa_padezima():
    o = sv.spoji_obrasce(["Crn* Gor*"])
    for t in ("Crna Gora", "u Crnoj  Gori", "iz Crne Gore", "Crnu Goru"):
        assert sv.sadrzi(o, t), t
    assert not sv.sadrzi(o, "crna gora")  # vlastito ime se piše velikim slovom


def test_apostrof_u_tekstu():
    assert sv.sadrzi(sv.spoji_obrasce(["Georgia's governor"]), "Georgia’s governor said")


# ---------- RSS ----------

def test_rss_se_cita_i_stavke_bez_linka_preskacu():
    xml = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>T</title>
      <item><title>Prva</title><link>https://a.me/1</link><description>&lt;p&gt;Opis&lt;/p&gt;</description>
        <pubDate>Tue, 08 Dec 2026 20:30:00 +0100</pubDate></item>
      <item><title>Bez linka</title></item></channel></rss>"""
    stavke = procitaj(xml)
    assert len(stavke) == 1 and stavke[0].naslov == "Prva"
    assert stavke[0].objavljeno == datetime(2026, 12, 8, 19, 30, tzinfo=UTC)  # pretvoreno u UTC


def test_emodzi_se_uklanjaju():
    assert sv.ocisti_html("📢 U novom broju čitajte: ✅ Završna radionica 💚") == "U novom broju čitajte: Završna radionica"
    assert sv.ocisti_html("„Ekolog“ – broj 40, 25 °C, CO₂") == "„Ekolog“ – broj 40, 25 °C, CO₂"  # obični znaci ostaju


# ---------- izuzeci tema i nove stavke liste preskoka (C13) ----------

def test_izuzetak_teme_ne_racuna_se_kao_tema():
    teme = sv.spoji_obrasce(["energet*", "solar*"])
    izuzeci = sv.spoji_obrasce(["ministarstv* energetike", "ministr* energetike"])
    # samo naziv ministarstva: nije tema
    assert not sv.sadrzi(teme, "Uputili dopis Ministarstvu energetike, MUP-u", izuzeci)
    # ministarstvo + prava tema: jeste
    assert sv.sadrzi(teme, "Ministarstvo energetike: nova solarna elektrana", izuzeci)
    assert sv.sadrzi(teme, "Energetska tranzicija u Crnoj Gori", izuzeci)
    # bez izuzetaka: staro ponašanje
    assert sv.sadrzi(teme, "Uputili dopis Ministarstvu energetike")


def test_lista_tema_iz_csv_ima_izuzetke_i_nema_cedis():
    from app.referentni_podaci import ucitaj_teme_vijesti_iz_csv
    redovi = ucitaj_teme_vijesti_iz_csv()
    izuzeci = {r["izraz"] for r in redovi if r["izuzetak"]}
    assert "ministarstv* energetike" in izuzeci
    assert "CEDIS" not in {r["izraz"] for r in redovi}


def test_preskoci_iz_csv_izbacuju_vijesti_van_teme():
    from app.referentni_podaci import ucitaj_preskoke_vijesti_iz_csv
    o = sv.obrazac_preskoka([(r["izraz"], r["samo_na_pocetku"]) for r in ucitaj_preskoke_vijesti_iz_csv()])
    for naslov in ("Uprava carina: Nismo nadležni za lokacije za markiranje goriva",
                   "Fuel marking underway in Montenegro – energy ministry",
                   "Boje jutra: Crna Gora pred vratima EU",
                   "CEDIS: Dva kabla u Zagoriču izgorjela zbog velikog opterećenja"):
        assert sv.nije_vijest(o, naslov), naslov
    # „boje jutra" samo na početku
    assert not sv.nije_vijest(o, "Vazduh u Pljevljima: boje jutra su sive")
