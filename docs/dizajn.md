# Zelena Evropa – pravila dizajna

Važi za sve stranice, sadašnje i buduće. Referenca za raspored i stil: `docs/dizajn/prototip.html` (prototip sa **probnim podacima**; iz njega se uzima samo izgled, nikad podaci).

## Utisak

Uredno, moderno, prozračno. Ozbiljna informativna platforma, ne „eko" plakat. **Ne previše zeleno**: zelena je akcenat, ne pozadina svega.

## Šta preuzimamo iz prototipa

- Gornja traka: logo lijevo (vodi na početnu); meni u sredini kao „pilule" (Početna, Mapa, Moj dan, Vijesti, Zagonetka; Lekcije i Kviz uklonjeni u koraku 7), aktivna stavka sa blagom pozadinom; desno dugme za temu (svijetla/tamna). Nema prijave (aplikacija nema korisničke naloge). Traka ostaje gore pri skrolovanju, sa punom bojom pozadine (`--bg`), bez prozirnosti i zamućenja (izmijenjeno 9. 12. 2026 na zahtjev tima: kroz poluprozirnu traku se vidio sadržaj).
- Naslovi sekcija: mali natpis velikim slovima iznad (npr. „INTERAKTIVNA MAPA", „MOJ DAN"), ispod veliki naslov.
- Kartice sa zaobljenim uglovima, tankom ivicom i mekom sjenkom; unutrašnje „podkartice" sa blažom pozadinom (npr. „vs. prosjek EU", „rang").
- Segmentni prekidači kao pilule (Godišnje / Sada, filteri vijesti).
- Mapa lijevo, panel države desno (detalji u „Mapa i panel države"); ispod „Moj dan" kao tri kartice u redu (Struja, Tvoja utičnica, Vazduh). *(Izmijenjeno 10. 12. 2026, G1:* tri kartice-sažeci i izabrana kartica preko cijele širine, vidi „Moj dan (G1)".)
- Oznake (badge) kao male pilule: status („kasni", „ispunila cilj"), kategorija vazduha, region.
- Istaknuti blok (npr. „Vremenska mašina") kao tamna kartica sa svijetlim tekstom.
- Podnožje sa izvorima podataka.

## Boje

Sve boje kao **CSS promjenljive** (`--bg`, `--surface`, `--surface-2`, `--border`, `--text`, `--text-muted`, `--accent`, `--accent-soft`, `--danger`, `--warning`, `--success`), da tamna tema bude samo drugi skup vrijednosti. Nigdje boje upisane direktno u komponente.

Svijetla tema (okvirno):
- pozadina `#F6F7F9`, kartice `#FFFFFF`, druga površina `#F1F3F5`, ivice `#E4E7EB`
- tekst `#111827`, sporedni tekst `#6B7280`
- akcenat: prigušena tirkizno-zelena `#0F766E`, blagi akcenat `#E6F2F1`

Tamna tema (okvirno):
- pozadina `#0B0F14`, kartice `#121821`, druga površina `#18202B`, ivice `#243041`
- tekst `#E6EAF0`, sporedni tekst `#94A3B8`
- akcenat `#2DD4BF`, blagi akcenat `#12302E`

Pravila:
- Akcenat samo za: aktivnu stavku menija, glavna dugmad, linkove, ključne brojke i istaknute blokove. Velike površine su neutralne.
- **Mapa:** boje prema odstupanju od prosjeka EU ostaju divergentne, **plava (bolje) – siva (blizu prosjeka) – narandžasta/crvena (lošije)**. Takva skala je razumljiva i ljudima koji ne razlikuju crvenu i zelenu. Bolje/lošije se uvijek pokazuje i tekstom ili ikonom (✓/✗), ne samo bojom.
- Države bez podatka: šrafura (SVG `pattern`, dijagonalne linije) i deblja svijetla isprekidana ivica (1,6 px, `5 4`, iste debljine pri zumu); isti znak u legendi kod „nema podatka", a razlog u tooltipu.
- **Tirkizna (`--accent`) je samo boja interfejsa** (dugmad, aktivni meni, linkovi, fokus, obris izabrane države), nikad boja podatka.
- **Boje podataka** (bolje/lošije od EU, čisti/prljavi sati), CSS promjenljive u `index.css`:

  | značenje | svijetla | tamna |
  |---|---|---|
  | bolje – oblik (`--podatak-bolje`) | `#16A34A` | `#4ADE80` |
  | bolje – tekst (`--tekst-bolje`) | `#166534` | `#86EFAC` |
  | bolje – pozadina (`--bolje-soft`) | `#E3F5E8` | `#13301F` |
  | lošije – oblik (`--podatak-losije`) | `#9F1239` | `#E11D48` |
  | lošije – tekst (`--tekst-losije`) | `#BE123C` | `#FDA4AF` |

  Crvena je u svijetloj temi tamnija jer je `#E11D48` za deuteranopiju skoro ista kao zelena. Žuta se ne koristi u grafiku struje; vazduh ostaje u EEA bojama, uvijek uz riječ (Dobar, Umjeren…). Bolje/lošije uvijek i riječju ili ✓/✗. Prag „blizu prosjeka EU" je ±10 % svuda (mapa, panel, Moj dan).
- **Mapa (koraci legende, obje teme):** `--mapa-k1` `#1C5CAB`, `--mapa-k2` `#86B6EF`, `--mapa-k3` `#DEDBD4`, `--mapa-k4` `#E5807A`, `--mapa-k5` `#C42F2F`. Provjera: `python backend\skripte\provjeri_boje.py` (ΔE OKLab × 100: daltonizam ≥ 8, normalan vid ≥ 15; tekst 4,5:1, oblici 3:1).
- **Boje podataka se nikad ne blijede preko providnosti** (opacity/rgba), ni na grafiku ni na mapi: izblijeđene nijanse su za daltoniste najteže za razlikovanje. Prošlo/sadašnje, izabrano/ostalo se pokazuje drugim sredstvom (linija, sjenka u pozadini, obris, sjaj).
  - **Jedini izuzetak:** na mapi, kad je država izabrana, ostale države imaju neprozirnost **0,9** (`IZBLIJEDJELO` u `Mapa.jsx`), a izabrana se izdvaja i tirkiznim obrisom i sjajem. Provjereno skriptom `provjeri_boje.py` (boje pomiješane sa bojom mora, kao u SVG-u): za daltoniste svi koraci legende ostaju razdvojeni (najmanja ΔE 9,5, cilj 8); za normalan vid dva para padaju malo ispod cilja 15 – „blizu cilja" / „nema cilja" (Put do 2030) 14,4 u svijetloj i 14,2 u tamnoj temi, „bolje" / „blizu prosjeka" 15,0 u svijetloj temi. Tim je to prihvatio; skripta ih prijavljuje kao upozorenje. „Blizu prosjeka" / „lošije": 19,9 (normalan vid), 16,7 (deuteranopija).
- **Grafik po satu** (Moj dan, struja i vazduh): svi stubići u punoj boji kategorije; prošli sati imaju blagu sjenku u pozadini (`--grafik-proslo`), a između prošlog i tekućeg sata je okomita linija sa natpisom „sada" (`--grafik-sada`); tekući sat ima obris. Legenda: „prošli sati" i „sada (tekući sat uokviren)".
- **„Ostali sati"** (`--sati-ostali`): svijetla tema `#64748B`, tamna `#7B8799`. Uslovi: kontrast bar 3:1 prema kartici i sjenci prošlih sati; ΔE (OKLab × 100) bar 15 prema zelenoj i crvenoj za normalan vid i bar 8 za deuteranopiju, protanopiju i tritanopiju. Provjera: `python backend\skripte\provjeri_boje.py`.
- Sjenka prošlih sati je u svijetloj temi vrlo blaga (`#F3F5F8`), jer bi tamnija spustila zelenu (`#16A34A`) ispod 3:1; glavna granica je linija „sada".
- **Skala sitnih čestica u panelu (F1):** `--skala-traka` (svijetla `#DDE2E8`, tamna `#243041`), `--skala-ispuna` (`#8A94A3` / `#4B5A6E`), `--skala-crtica` (`#5F6673` / `#94A3B8`), tačka `--skala-bolje` (`#15803D` / `#4ADE80`) i `--skala-losije` (`#BE123C` / `#E11D48`). U svijetloj temi su tačke tamnije od `--podatak-*`, jer je okvir na `--surface-2`, a `#16A34A` tamo ima manje od 3:1. Ispuna je ukras (vrijednost nose tačka i broj), pa se od nje traži samo da se razlikuje od prazne trake.
- Kontrast teksta dovoljan u obje teme (WCAG AA).

## Tamna tema

- Dugme za temu u gornjoj traci (ikonica sunce/mjesec).
- Na prvom otvaranju prati podešavanje sistema (`prefers-color-scheme`); izbor korisnika se pamti u `localStorage` (čitanje i upis u `try/catch`).
- Mapa, grafici (Chart.js), tooltipovi, padajući meniji i Leaflet kontrole moraju izgledati dobro u obje teme: boje grafika i mreže čitaju se iz CSS promjenljivih i mijenjaju pri promjeni teme.
- Bez bljeska svijetle teme pri učitavanju (tema se postavlja prije prvog prikaza).

## Oblik i raspored

- Zaobljenja: kartice 16 px, dugmad i polja 12 px, pilule i oznake potpuno zaobljene.
- Razmaci po skali 4/8/12/16/24/32/48 px; dosta praznog prostora između sekcija.
- Širina sadržaja, centrirano: stranica sa mapom je široka, **do ~1600 px**, sa malim bočnim razmakom (16 px); stranice za čitanje (Vijesti) ostaju uže, **~1200 px**, a zagonetka **~880 px**.
- Sjenke meke i slabe u svijetloj temi; u tamnoj umjesto sjenki ivice.

## Početna stranica (D5)

- Adrese: početna je `/`, mapa je `/mapa`; stari linkovi `/?drzava=…&rezim=…` se preusmjeravaju na `/mapa` sa istim parametrima. Logo vodi na `/`. Meni: Početna, Mapa, Moj dan, Vijesti, Zagonetka (u jednom redu na desktopu; Lekcije i Kviz uklonjeni u koraku 7).
- Prvi ekran: lijevo oznaka, veliki naslov (Space Grotesk), rečenica, dugmad „Otvori mapu →" (glavno) i „Moj dan" (sekundarno), tri brojke; desno animirana SVG mapa po CO₂ po stanovniku (paleta mape), bez natpisa ispod (brojke su u tekstu lijevo); godina, značenje boja i izvor su u `<title>` slike (čitač ekrana, oblačić). Ispod tri kartice-ulaza (Mapa Evrope, Moj dan, Pogodi državu). Na telefonu sve u jednoj koloni.
- Animacija: države se boje jedna po jedna od zapada ka istoku (55 ms razmaka, 0,4 s po državi, iz `--mapa-neutralno`), Crna Gora posljednja sa jednim odsjajem i blagim sjajem. Samo CSS/SVG; uz `prefers-reduced-motion` odmah obojeno.
- Početna ne čeka backend: sve osim boja mape se prikazuje odmah; ako podaci ne stignu, mapa ostaje siva bez poruke o grešci.

## Mapa i panel države

Raspored:
- Mapa ~2/3 širine, panel ~1/3 (najmanje ~380, najviše ~460 px). Visina mape popunjava ekran ispod gornje trake i reda sa dugmadima pokazatelja (`calc(100vh − traka − red sa dugmadima)`, najmanje ~560 px). Naslov stranice i dugmad pokazatelja su u jednom redu.

Panel prikazuje samo izabrani pokazatelj:
- Panel je iste visine kao mapa i nikad duži od nje; stranica se ne skroluje zbog panela. Ako sadržaj ne stane, skroluje se samo unutrašnjost kartice; naziv države sa zatvaranjem (X) je uvijek vidljiv (dugme „Kviz o ovoj državi" je uklonjeno u koraku 7).
- Vodoravni izbor iznad mape (CO₂ po stanovniku, Obnovljivi izvori, Otpad, Sitne čestice, Put do 2030) je **jedini izbor** i određuje i boje mape i sadržaj panela. U panelu nema posebnih kartica ni padajućeg menija za pokazatelj.
- Sadržaj panela: oznaka regiona, naziv države, opis statusa prema EU skraćen na 1–2 rečenice sa „više", velika brojka sa godinom, „vs. prosjek EU" i „rang", grafik trenda tog pokazatelja (sa „dodaj državu za poređenje") i Vremenska mašina za taj pokazatelj.
  - Za „Obnovljivi izvori" ispod brojke ide jedan red sa statusom „Put do 2030" (traka + oznaka); klik prebacuje izbor na „Put do 2030".
  - Za „Put do 2030" panel prikazuje detalje i grafik cilja.
- Na dnu panela mali red „Ostali pokazatelji": kompaktne pilule sa vrijednošću i ✓/✗; klik prebacuje izbor iznad mape. Bez dugačke liste svih pokazatelja.

Mapa:
- Legenda je mala zaobljena kartica u donjem lijevom uglu mape, poluprozirna i čitljiva u obje teme. *(Izmijenjeno 9. 12. 2026, E3:)* na desktopu je kompaktna:
  - **skala bolje → lošije** (godišnji pokazatelji, struja u režimu „Sada"): naslov u jednom redu („CO₂ po stanovniku · prema prosjeku EU"), jedan red od pet kvadratića sa „bolje"/„lošije" samo na krajevima i u istom redu šrafura + „nema podatka". Pragovi (± 10 %, 10–30 %, > 30 %) su u `title` i `aria-label` svakog kvadratića; „manje/veće je bolje" u `title` naslova;
  - **kategorije** (Put do 2030, vazduh): riječi ostaju (nisu skala bolje/lošije), u dvije kolone, sitniji font, bez podnaslova; kod vazduha je „procjena modela" u naslovu;
  - na telefonu (do 900 px) legenda je ispod mape kao ranije (puna lista).
- Ispod mape je jedan kratak red: prosjek EU sa godinom (ili satom i „ažurirano …" u režimu „Sada"), dugme „Izvori ⓘ" i „Prikaži kao tabelu" (*izmijenjeno 9. 12. 2026, E2*).
- **„Izvori ⓘ" (E2, `Izvori.jsx`):** izvori, kodovi skupova, metode i ograničenja na mapi i u panelu su u malom prozorčiću (popover) uz dugme; vrijeme podatka ostaje vidljivo uz brojke. Dugme je u stilu „Kako računamo?" (ikonica `Info`, boja akcenta). Prozorčić se otvara klikom (ne prelazom mišem), zatvara klikom van njega, ponovnim klikom, dugmetom X i tasterom Esc; fokus ide u prozorčić i vraća se na dugme; linkovi u novoj kartici. Do 600 px širine je pune širine ekrana ispod dugmeta, šire do 340 px; iznad dugmeta samo ako ispod nema mjesta.
- Na dugmadima pokazatelja kratki nazivi („CO₂ po stanovniku", „Obnovljivi izvori", „Otpad", „Sitne čestice", „Put do 2030"); puni naziv u legendi i panelu. *(F1, 10. 12. 2026:)* PM2.5 se svuda zove razumljivo: dugme i pločica u Pregledu „Sitne čestice", legenda, tabela, grafik trenda i `title` dugmeta „Sitne čestice (PM2.5)" (naziv iz baze), a naslov iznad velike brojke u panelu „Sitne čestice u vazduhu (PM2.5) · 2023." (`NAZIVI_U_PANELU` u `tekstovi.js`). Režim „Sada" i Moj dan ostaju „Vazduh".
- Hover: granica države pod mišem jasno podebljana (~2,5–3 px, boja `--text`), crtana kao poseban neinteraktivni sloj u pane-u sa `pointer-events: none`, **bez `bringToFront()`** (premještanje putanja u DOM-u kvari klik i zatvaranje tooltipa). Izabrana država ima drugačiju ivicu od hover-a (deblja, u boji akcenta).
- Dugmad za pogled: „Cijela Evropa" poništava izabranu državu (obris, panel, kartica na telefonu, `?drzava` u adresi) i vraća pogled na cijelu Evropu; „Zapadni Balkan" zadržava izabranu državu ako je u regionu (ALB, BIH, MNE, MKD, SRB, XKX), a inače poništava izbor.
- Klik na državu: mapa animirano klizi do države (`flyToBounds` sa razmakom, ~0,6 s), sa ograničenim zumom da se vide i susjedi (male države kao Crna Gora ne popunjavaju mapu). Dugme „Cijela Evropa" na mapi i zatvaranje panela vraćaju početni pogled. Uz `prefers-reduced-motion` bez animacije. Učitavanje sa `?drzava=` ne zumira.
- Najviše jedan otvoren tooltip; klikovi moraju raditi i posle hovera.
- Nema praznih kvadrata pri pomjeranju i zumiranju: poseban SVG renderer (`RendererEvrope` u `Mapa.jsx`) uvijek crta cijelu oblast oko Evrope, a ne samo vidljivi dio + 10 % kao Leaflet podrazumijevano.
- Promjena pokazatelja ili režima ne crta sloj ponovo: isti oblici dobijaju novi stil (`setStyle`) uz CSS prelaz boje 0,5 s (bez prelaza uz `prefers-reduced-motion`).
- Nikad tekst sa imenima država na mapi; ime i brojka su u tooltipu, kartici i panelu.
- Telefon: pokazatelji u jednom redu koji se pomjera prstom; kad je država izabrana, na dnu mape kratka kartica (ime, vrijednost, razlika prema EU, dugme „Detalji" koje skroluje do panela).

Panel države (D3):
- Uvijek vidljivo gore: oznaka grupe i naziv države u jednom redu, zatvaranje (X) desno, velika vrijednost (Space Grotesk) i desno od nje čip „X % ispod/iznad EU · bolje/lošije" i rang. Isto zaglavlje ima i panel „Sada" (oznaka „Uživo").
- Ispod četiri kartice: **Pregled**, **Trend**, **Vremeplov** (Vremenska mašina), **Vijesti**; pristupačne (`role="tablist"` / `tab` / `tabpanel`, strelice na tastaturi, vidljiv fokus) u `Kartice.jsx`.
- Na desktopu panel nema svoj skrol osim ako sadržaj kartice baš ne stane (Vremeplov smije da se skroluje).
- **Okvir „Sitne čestice" (F1, `OkvirPm25.jsx`, skica `docs/dizajn/skice/pm25-panel.html`):** samo kad je izabran pokazatelj Sitne čestice i država ima podatak; stoji u zaglavlju između reda sa brojkom i trake kartica. Pozadina `--surface-2` (kao pločice u Pregledu), zaobljenje 12 px, unutrašnja margina 12/14 px. Sadržaj:
  - prvi red: rečenica „Sitna prašina i čađ u vazduhu koji udišemo. Najviše dolazi od grijanja na drva i ugalj i od saobraćaja." (13 px) lijevo i dugme ⓘ desno;
  - skala (SVG pune širine, visina 34 px) od 0 do 25 µg/m³: traka `--skala-traka`, ispuna do vrijednosti države `--skala-ispuna`, kratke pune crtice na 5 i 10 (`--skala-crtica`), duža isprekidana linija prosjeka EU (`--text`, `3 2`) bez broja, tačka države (r 7, obrub 3 px u boji pozadine okvira) u boji poređenja sa EU: `--skala-losije` / `--skala-bolje` / `--text` (blizu prosjeka ili bez prosjeka EU);
  - brojevi samo ispod trake: „0" (sitno, `--text-muted`), „5", „10" i vrijednost države ispod tačke u boji teksta poređenja (`--tekst-losije` / `--tekst-bolje`). Broj orijentira koji bi se preklopio sa brojem države se ne crta (npr. „5" kod Finske 4,57);
  - kraj skale je 25; ako je vrijednost veća od 23, skala se produži za korak od 5 (Turska 26,4 i BiH 26,1 → 30), da tačka nikad nije na kraju. Geometrija je u `src/skalaPm25.js` (testovi u `testovi/skalaPm25.test.js`);
  - ispod skale, sa razmakom 14 px, tri reda (11 px): „5 – zdrav vazduh (Svjetska zdravstvena organizacija)", „10 – najviše dozvoljeno u EU od 2030.", isprekidana crtica + „11,0 – prosjek EU (2023.)" (jedna decimala, isti podatak iz kojeg se računa procenat u čipu);
  - ⓘ (`Izvori` sa `samoIkona`): vidljivo 32×32, obrub i ikonica u boji akcenta, zona za klik 44×44 (pseudo-element); otvara „Izvori i napomene": podatak (World Bank, link na indikator), orijentiri SZO i EU, napomena o zaokruživanju i, ispod crte, „Moj dan →";
  - okvir je 156 px na desktopu, pa se kartica Pregled kod Sitnih čestica malo skroluje (1536×864: 16 px, 38 px kod država sa dugim nazivom; 1366×768: 91 px). To je **prihvaćen izuzetak** od pravila „panel bez skrola" (odluka tima 10. 12. 2026): rečenica o tome šta su sitne čestice je korisniku važnija od toga da sve stane bez skrola;
  - `aria-label` na SVG-u ima sve vrijednosti („Skala od 0 do 25 µg/m³: zdrav vazduh do 5, dozvoljeno u EU od 2030. do 10, prosjek EU 11,0, Crna Gora 18,5").

Objašnjenja metoda (D4):
- Izvori, formule i ograničenja su iza dugmeta „Kako računamo?" (`KakoRacunamo.jsx`, `aria-expanded`), da kartica ostane kratka; na kartici ostaje samo oznaka „procjena" i kratka pretpostavka.

## Moj dan (G1)

Skica: `docs/dizajn/skice/moj-dan-kartice.html`. Cilj: sve na jedan ekran (na 1536×864 bez skrolovanja), široki grafici, ništa se ne briše.

- **Zaglavlje u jednom redu:** lijevo oznaka „MOJ DAN" i h1 „{grad}, {država}" (Space Grotesk, 30 px); desno izbor Država i Grad (sa labelama, polja 40 px) i dugme ⓘ (40×40, neutralno, zona za klik 44×44). ⓘ otvara prozorčić „Tvoji podaci" (`Izvori.jsx`): „Država, grad i izabrana kartica pamte se samo u ovom pregledaču (bez naloga); ništa se ne čuva na serveru." i dugme „Obriši moje podatke".
- **Tri kartice-sažeci** (`KarticeMojDan.jsx`, `role="tablist"`, mreža 3 kolone, razmak 12 px): svaka je dugme (`role="tab"`) sa ikonicom i nazivom (13 px, sivo), velikom vrijednošću (Space Grotesk 28 px) i jednim redom ispod (12 px):
  - „Struja sada": intenzitet + „66 % iznad EU · lošije" u boji poređenja (isti tekst kao čip, `tekstPremaEu` u `formati.js`);
  - „Kad uključiti": sljedeći najčistiji period (npr. „15–21 h") + „najčistija struja danas/sjutra" (zeleno), isti izračun kao kartica „Najčistija struja" (`najcistijiPeriod`);
  - „Vazduh · {grad}": indeks + EEA kružić i kategorija + „najbolji vazduh danas 11–16 h"; kad najbolji period pokriva cijeli dan (00–24 h) „sličan cijeli dan", a kad pokriva sve sate od sada do ponoći „sličan do kraja dana" (isto u okviru Vazduh: „Vazduh je danas sličan cijeli dan (indeks oko 29)."; tada se na grafiku nijedan sat ne ističe kao „najbolji").
  - Izabrana: okvir 2 px `--accent`, pozadina `--accent-soft`; ostale: okvir 2 px `--border`. Tastatura kao kartice u panelu (strelice u krug, Home/End, fokus samo na izabranoj, vidljiv fokus).
  - Dok se podaci učitavaju, vrijednosti su „…". Logika je u `src/mojDanKartice.js` (testovi u `testovi/mojDanKartice.test.js`).
- **Izabrana kartica se pamti** u `localStorage` (`ze_v1`, ključ `kartica_moj_dan`) i u linku `/moj-dan?kartica=struja|uticnica|vazduh` (link ima prednost). Podrazumijevano „struja"; stari link `/moj-dan` radi.
- **Okvir izabrane kartice** (`role="tabpanel"`, `.okvir-md`, unutrašnja margina 20/24 px) preko cijele širine, sadržaj u kolonama (razmak 28 px):
  - Struja: `340 px | ostatak`. Lijevo „Država · sada, HH–HH h" + PROCJENA, velika vrijednost, čip prema EU i „EU: 258", zelena kartica „Najčistija struja …" sa rečenicom o najprljavijim satima, dvije pločice (Obnovljivi izvori, Posljednji izmjereni sat), „Kako računamo?". Desno grafik po satu („Po satu (lokalno vrijeme) · g CO₂/kWh", Danas/Sjutra desno od naslova, legenda ispod).
  - Kad uključiti (ranije „Tvoja utičnica"): `340 px | ostatak`. Lijevo opis, izbor uređaja, potrošnja, zelena kartica sa uštedom (PROCJENA, 18 px podebljano, iznos zeleno) i „Kako računamo?". Desno četiri trake (14 px visine, naziv i vrijeme lijevo, grami desno).
  - Vazduh: `280 px | 330 px | ostatak`. Lijevo indeks, EEA kategorija, PROCJENA, pločice „Sitne čestice PM2.5" i PM10, „Kako računamo?". Sredina savjeti u dvije kutije, zelena kartica „Najbolji vazduh danas", sitno napomena EEA. Desno grafik indeksa po satu sa legendom kategorija.
  - Visina grafika prati visinu ekrana: `clamp(240px, 100vh − 520px, 340px)` (340 px na 1536×864, 248 px na 1366×768).
- **Država bez struje uživo** (Island, Turska, Malta, Ukrajina): nema trake sa karticama; iznad okvira je kratka napomena u jednom redu „Struja: nema podataka – {razlog iz drzave.csv}" sa ⓘ (`Izvori`, „Struja: izvori i napomene": razlog, da vazduh i dalje radi, izvor ENTSO-E, IPCC faktori i prognoze), a okvir prikazuje Vazduh (`role="region"`). `?kartica=struja` za takvu državu prikazuje Vazduh. Odluka se donosi iz spiska država (`/api/drzave`, polje `ima_struju_uzivo`), prije nego što stignu podaci o struji, pa se traka za te države ne prikaže ni nakratko; „…" se prikazuje samo za države sa strujom.
- Ispod okvira red „{Država}: N novih vijesti u posljednjih 7 dana →".
- **Telefon (do 640 px):** naslov 24 px, ispod u jednom redu Država, Grad i ⓘ; tri kartice u jednom redu, kompaktne (kratak naziv „Struja"/„Kad uključiti"/„Vazduh", vrijednost 20 px; red ispod se ne prikazuje; puni naziv ostaje za čitače ekrana). Do 900 px kolone okvira idu jedna ispod druge, grafik pune širine (220 px).

## Zagonetka (korak 7)

- Stranica `/zagonetka` je uska (~880 px): naslov i prekidač Dnevna / Vježbaj u jednom redu, kartica igre, ispod statistika.
- Listići su uvijek **6 ikonica `Leaf`** (lucide), i na stranici i u kartici na mapi (tamo 18 px). Pun list: ispunjen, uspravan; izgubljen („uvenuo"): prazan obris, nagnut ~38° i spušten ~3 px. Razlika je u **obliku i ispuni, ne u boji** (oba u boji akcenta; nikad zeleno → crveno). U interfejsu nema emodžija; 🍃 i 🎯 su samo u tekstu za dijeljenje.
- Gubitak lista: animacija ~0,7 s (list se nagne, malo padne i ostane prazan obris), samo u trenutku gubitka; pri učitavanju stranice izgubljeni listovi su odmah obrisi. Ista komponenta (`Listici`) na stranici, u kartici i u donjem listu.
- Pogodak iz kartice na mapi: mapa leti do najvećeg dijela države (kopna, bez udaljenih ostrva), desno od kartice; čim stigne, istovremeno obris pulsira ~1 s (deblja ivica u boji akcenta) i iz države se rasprši 20 punih listova (28–36 px, do ~200 px od centra, preko granica): brzo izlete (~0,3 s), pa polako padaju i nestaju (ukupno ~1,4 s). „Pogođeno!" sa linkom na rezultat se pojavi dok listovi još padaju (~0,5 s posle dolaska). Država se ne bira i boje država se ne mijenjaju ni ne blijede.
- Uz `prefers-reduced-motion` nijedna od ovih animacija: stanje se samo promijeni (mapa skoči na državu).
- Tačno / netačno: nikad samo boja i nikad zeleno/crveno. Netačno: ikonica ✗ u krugu + „Nije {država}", strelica smjera i km; tačno: ✓ u krugu + „Tačno:", obrub u boji akcenta.
- Tragovi su podkartice (`--surface-2`) sa brojem u krugu; neotkriveni su isprekidan okvir sa katancem.
- Male mape (kraj igre, kolekcija) su SVG iz istog GeoJSON-a kao početna: države `--mapa-neutralno`, rješenje i pogođene u boji akcenta (izbor korisnika, ne boja podatka). „Let" do rješenja ~0,9 s, uz `prefers-reduced-motion` odmah.
- Na `/mapa` (računar) zagonetka u toku je **kartica gore lijevo preko mape**: 14 px od ivica, 290 px, `--surface`, okvir `--ivica-jaca`, zaobljeno 14 px, sjenka. Odozgo: zaglavlje („Zagonetka", „Odgovara X od 41", skupljanje), 6 listića (18 px), 6 redova tragova (jedan red ~32 px: broj u krugu, ikonica vrste, kratka verzija sa „…"), pokušaji (strelica + km, sitno), polje + „Pogodi" + „Pomoć" (sa tekstom). Najnoviji trag: ivica `--accent`, pozadina `--accent-soft`; ostali otkriveni: `--surface-2`; neotkriveni: isprekidan okvir `--ivica-jaca`, sivi tekst i katanac. Klik na red otvara cijelu rečenicu i „Traži na sajtu →" (najviše jedan red). Skupljena kartica je pilula „Zagonetka · trag N/6 · K listića". Kartica nikad ne prelazi legendu (lista tragova dobija svoj skrol).
- Ikonice vrste traga (lucide, ista boja `--text-muted`): `Map` (godišnji pokazatelj na mapi), `Zap` (uživo), `Table2` (rang u tabeli), `PanelRight` (panel države: Trend, Vremeplov, poređenje), `Globe` (odnos prema EU), `MapPin` (susjed), `Lock` (neotkriven).
- Dok je kartica otvorena, mapa ne računa 320 px s lijeva (`paddingTopLeft`) i pri otvaranju/skupljanju se glatko pomjeri (~0,6 s), isti zum; uz `prefers-reduced-motion` odmah. Dugmad za zum (+/−) su desno, ispod „Cijela Evropa" / „Zapadni Balkan".
- Telefon (do 768 px): **donji list** (zaobljen gore 20 px, ručka). Skupljen: listići i „Odgovara", posljednji trag punom rečenicom, polje + „Pogodi", „Svi tragovi (N) i pokušaji". Izvučen (~70 % visine): svi tragovi sa meta-redom (vrsta · odgovara · Traži →), pokušaji, polje dolje; povlačenje dolje ili dodir na mapu ga skuplja.

## Tipografija

- Fontovi preko npm paketa `@fontsource/...` (bez učitavanja sa tuđih servera): **Inter** za sav tekst, **Space Grotesk** (500–700, `--font-naslov`) za naslove (h1, h2, naziv države) i velike brojke (panel, Moj dan, početna).
- Veliki naslovi krupno i podebljano; ključne brojke (npr. „44,0 %") još krupnije.
- Brojevi u našem formatu: decimalni zarez, razmak prije `%` i jedinica (`44,0 %`, `420 g CO₂/kWh`). Brojke u kolonama poravnate (`font-variant-numeric: tabular-nums`).

## Animacije (male i diskretne)

- Kartice i sekcije se pri prvom pojavljivanju na ekranu blago pojave i podignu (fade + ~8 px), jedna za drugom sa malim kašnjenjem.
- Ključne brojke „odbroje" do vrijednosti (~600 ms) kad se panel otvori ili promijeni država.
- Trake napretka („Put do 2030", utičnica) i stubići (zeleni sati) se „napune" od nule.
- Grafici koriste ugrađene animacije Chart.js-a.
- Panel države: pri promjeni države sadržaj se blago zamijeni (fade), bez skakanja rasporeda.
- Hover: kartica se blago podigne, a dugme ili stavka menija promijeni pozadinu. Država na mapi se pri prelasku istakne (deblja ivica u posebnom sloju, vidi „Mapa i panel države").
- Klik na državu: mapa klizi do nje (~0,6 s).
- Učitavanje: „skeleton" sive trake umjesto praznog prostora ili okretnog kruga.
- Trajanje 150–400 ms, `ease-out`. Bez animacija koje se stalno ponavljaju.
- Poštovati `prefers-reduced-motion`: tada bez pokreta, samo trenutne promjene.
- Bez velikih biblioteka za animacije: CSS prelazi i `IntersectionObserver` su dovoljni.

## Ikonice

Jedan set linijskih ikonica (`lucide-react`), iste debljine svuda. Bez emodžija u interfejsu.

## Telefon

- Ispod ~900 px: panel države ide ispod mape, bez unutrašnjeg skrola (skroluje se stranica); legenda ide ispod mape umjesto preko nje; u „Moj dan" kolone izabrane kartice jedna ispod druge (kartice-sažeci ostaju u jednom redu, G1).
- Ispod ~640 px: meni u „hamburger" dugme; naslovi manji; dugmad dovoljno velika za prst.
- Mapa ne smije „hvatati" skrolovanje stranice na telefonu (zumiranje samo dugmadima ili sa dva prsta).

## Prazna i greška stanja

- Svaki blok ima izgled za: učitavanje (skeleton), nema podatka (kratka poruka zašto) i grešku („Podaci trenutno nisu dostupni", uz vrijeme posljednjeg ažuriranja ako postoji).
- Poruka „Server se pokreće…" u istom stilu kao ostatak.

## Provjera

- Boje i kontrast: `python backend\skripte\provjeri_boje.py` (ne mjeri se u pregledaču).
- Posle veće promjene izgleda tim pogleda stranicu u **obje teme** i na **uskom ekranu**; puna provjera (obje teme, 1536 i 375 px, sve stranice, konzola) na kraju dizajna (D6) i na hostingu.
