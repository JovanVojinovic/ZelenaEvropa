# Napredak

| Funkcionalnost | Status | Napomena |
|---|---|---|
| Postavljanje projekta (korak 0) | urađeno | backend kostur, Vite+React, `pokreni.py`, README |
| Provjera ENTSO-E (korak 1) | urađeno | ME, RS i DE: proizvodnja, potrošnja i prognoze stižu |
| Početna stranica | urađeno | naslov, „Otvori mapu" i „Moj dan", animirana SVG mapa po CO₂ po stanovniku (ne čeka backend), tri kartice-ulaza (D5) |
| Interaktivna mapa (godišnji režim) | urađeno | 41 država (Turska dodata 9. 12. 2026); na `/mapa` (stari linkovi `/?drzava=…` preusmjereni); 4 pokazatelja, boje u odnosu na prosjek EU, legenda, tabela |
| Panel države i poređenje država | djelimično | vrh sa brojkom, čipom prema EU i rangom; kartice Pregled / Trend / Vremeplov / Vijesti (D3): ostali pokazatelji 2×2, trend i poređenje do 2 države, „Put do 2030", „Vremenska mašina", posljednje 3 vijesti; dugme za kviz uklonjeno (korak 7) |
| Režim „Sada" (podaci uživo) | urađeno | prekidač Godišnje/Sada na mapi; OIE u struji, intenzitet struje i vazduh (kružić na glavnom gradu); panel sa vrijednostima, proizvodnjom po izvorima i grafikom za 7 dana; tabela; Velika Britanija preko NESO-a, Danska preko Energinet-a; za Maltu, Ukrajinu, Island i Tursku piše zašto nema podataka; od 11. 12. 2026 poređenje sa prosjekom EU iz istog sata, vrijeme preuzimanja po državi, oznaka „stariji podatak" (više od 3 h) sa stvarnim izvorom; sva vremena na mapi „Sada" po srednjoevropskom vremenu |
| „Moj dan" (Struja, Vazduh, vijesti) | urađeno | izbor države i grada (pamti se u pregledaču); od G1 tri kartice-sažeci (Struja sada, Kad uključiti, Vazduh) i izabrana kartica preko cijele širine, pamti se u linku i pregledaču; izvori i metode iza „Kako računamo?"; red „[Država]: N novih vijesti u posljednjih 7 dana →"; od 12. 12. 2026 izmjereni sat sa stvarnim datumom („izmjereno 10. 12. · 23–24 h"), uz procenat sat prosjeka EU kad nije isti sat, y-osa grafika vazduha „indeks" |
| Vazduh: mjerenja stanica (Crna Gora) | urađeno | od 11. 12. 2026: za Podgoricu, Nikšić, Pljevlja, Bijelo Polje i Bar „Moj dan" prikazuje mjerenje stanice Agencije (preko WAQI) kad nije starije od 4 h, inače model CAMS; ostali gradovi i mapa „Sada" i dalje model, uz napomenu o kotlinama; za tih 5 gradova i „uobičajeni dnevni ritam" (najbolji i najgori sati zimi / ljeti, iz satnih EEA mjerenja 2026), koji u zelenom okviru i kartici zamjenjuje prozor iz modela; grafik je isti stubičasti kao za model, sa stubićima uobičajenog dana (današnje mjerenje u oblačiću); prekidač iznad grafika „Uobičajen dan | Prognoza modela" (podrazumijevano uobičajen dan, ne pamti se) |
| „Tvoja utičnica sada" | urađeno | 6 uređaja iz `data/uredjaji.csv`: CO₂ sada, u najzelenijem i najprljavijem satu i u prosjeku EU, ušteda ako se sačeka; procjena usklađena sa posljednjim izmjerenim satima; od 11. 12. 2026 isti period kao kartica „Kad uključiti", „razlika je mala, nije vrijedno čekanja" ispod 10 %, objašnjenje razlike iz proizvodnje po izvorima i napomena da CO₂ nije cijena |
| Vijesti (RSS) | urađeno | 9 RSS izvora (4 crnogorska), preuzimanje na 3 h, duplikati (od 11. 12. i ista vijest na engleskom i srpskom: ostaje srpska), filter tema sa izuzecima (od 12. 12. za portal Vijesti tema mora biti u naslovu), označavanje po državi (ključne riječi), stranica sa filterom po državi, u panelu države i u „Moj dan"; od 10. 12. 2026 slika za pregled linka na kartici (iz RSS-a ili `og:image`, učitava se sa sajta izvora, „Foto: izvor"; Komisija i Agencija bez slike; ponovni pokušaj za vijesti bez slike iz posljednja 24 h); od 12. 12. 2026 preskaču se plaćeni sadržaj (Promoted/Partner Content), „Daily News", oglasi za posao i naslovi na ćirilici (u svim feedovima) |
| Zagonetka „Pogodi državu" | urađeno | korak 7: dnevna (ista za sve, broj 1 = 11. 12. 2026) i „Vježbaj"; 6 tragova od najšireg ka najužem iz istih podataka kao mapa (do 2 uživo), 6. uvijek susjed; listići, „Pomoć", km i smjer, „Traži na sajtu →", kartica na mapi samo kad se dođe iz igre (telefon: donji list koji se spušta u tanku traku), trag uživo vodi na grafik sa linijom za poređenje, „Danas si naučio", statistika i kolekcija u pregledaču; od 12. 12. 2026 bez ponovnog učitavanja u krug posle ponoći (jučerašnja igra se ne prikazuje, odbrojavanje tek posle potvrde servera) |
| Lekcije (5) | uklonjeno | objašnjenja su u panelu (rečenice, ⓘ, Izvori); zagonetka uči kroz podatke; `/lekcije` vodi na početnu |
| Kviz | izmijenjeno | zamijenjen zagonetkom koja vodi kroz podatke + režim „Vježbaj"; `/kviz` vodi na `/zagonetka` |
| „Šta ti možeš da uradiš" | izmijenjeno | ispunjava ga „Moj dan" („Kad uključiti" i utičnica: konkretna radnja danas), bez posebne stranice |
| Korisnički nalozi | izmijenjeno | bez naloga: država i grad se čuvaju u pregledaču (`localStorage`); nema ličnih podataka ni lozinki; mana: podešavanja se ne prenose između uređaja |
| Automatsko ažuriranje podataka | djelimično | živi podaci (struja, vazduh): jednom na sat (APScheduler u backendu; na Renderu stalno od prelaska na Starter), struja ponovo u hh:50 ako hh:20 nije uspio, pri pokretanju, provjera zastarjelosti i `POST /api/osvjezi` (radi i na Renderu); prvih 7 dana na Neon skriptom; vijesti na 3 h i pri pokretanju (isti princip); godišnji podaci ručno skriptom |
| „Put do 2030" | urađeno | kartica u panelu + režim bojenja mape po statusu; od 11. 12. rečenica sa osnovom statusa (tempo, potreban tempo, procjena) i kolona u tabeli; procjena = posljednja vrijednost + tempo × godine do 2030 (status objašnjiv iz kolone); reciklaža (EU cilj 60 %) je moguće proširenje, sada se ne radi |
| „Vremenska mašina" | urađeno | za sve godišnje pokazatelje osim zbirnih; grafik sa uzornom državom pomjerenom u vremenu |
| Dizajn (`docs/dizajn.md`), tamna tema, animacije | urađeno | primijenjeno na traku, mapu (oba režima), panel, grafik i poređenje, „Moj dan", „Vijesti" i zagonetku |
| Izmjene dizajna (D1–D6, `docs/dizajn/izmjene-dizajna.md`) | urađeno | D1 boje i font, D2 ponašanje mape, D3 panel sa karticama, D4 Moj dan (Struja, „Kako računamo?"), D5 početna stranica, D6 završna provjera (obje teme, 1536 i 375 px, sve stranice, konzola); blijeđenje mape 0,9 je prihvaćen izuzetak |
| Izmjene E1–E3 (izvori na klik, manja legenda) | urađeno | E1 Vremeplov, E2 izvori na jedan klik (`Izvori.jsx`), E3 kompaktna legenda na desktopu |
| Izmjena F1 (sitne čestice razumljivo) | urađeno | naziv „Sitne čestice" svuda u godišnjem režimu; u panelu okvir sa skalom 0–25 µg/m³ i orijentirima SZO (5), EU od 2030. (10) i prosjek EU; izvori na ⓘ |
| Izmjena G1 (Moj dan: kartice-sažeci) | urađeno | zaglavlje u jednom redu, tri kartice-sažeci, izabrana kartica vodoravno; na 1536×864 bez skrolovanja; sitne popravke posle provjere na hostingu (kratka napomena bez struje, „sličan cijeli dan") |
| Hosting (demo link) | djelimično | radi, provjereno posle D6 (9. 12. 2026): https://zelena-evropa.onrender.com (API: https://zelena-evropa-api.onrender.com); početna, /mapa i ponovno učitavanje, stari link, Moj dan, obje teme, 1536 i 375 px, konzola bez grešaka; od 11. 12. 2026 backend na plaćenom planu (Starter, 0,5 CPU, 512 MB), ne spava, pa se živi podaci osvježavaju svaki sat; frontend ostaje besplatni Static Site |

## Tim mora dopuniti

- **Koju EPA tabelu koristi WAQI (2012 ili 2024)?** Aplikacija preračunava US AQI u µg/m³ po tabeli iz 2024 (`EPA_TABELA_PM25` u `.env`, podrazumijevano 2024). Kad EEA ponovo počne da objavljuje (od 10. 12. 2026. u prekidu), uporediti za isti sat i stanicu EEA vrijednost u µg/m³ sa našim preračunom WAQI vrijednosti i po potrebi prebaciti na 2012. Razlika je mala do US AQI 100 (najviše 2,4 µg/m³), a velika iznad 150 (npr. 178: 94,0 ili 107,8 µg/m³).
- **Vremenska zona EEA satnih podataka (UTC ili UTC+1)?** Skripta `uvoz_ritma_vazduha.py` pretpostavlja UTC (`EEA_POMAK_OD_UTC_SATI = 0`), jer se EEA vrijednosti poklapaju sa OpenAQ vrijednostima pomjerenim za 1 h, a OpenAQ sat označava krajem. Kad EEA ponovo počne da objavljuje, uporediti isti sat i stanicu sa WAQI mjerenjima iz `vazduh_stanica`; ako je UTC+1, upisati 1 i ponovo pokrenuti skriptu (lokalno i `--neon`). Greška bi pomjerila ritam za 1 h.
- **Pratiti Neon mrežni promet** (Neon konzola > Usage > Network transfer; limit besplatnog plana 5 GB mjesečno): posle keša u memoriji procjena je ~0,3–0,7 GB mjesečno (vidi unos „Manje prometa iz Neon baze"). Ako dnevni rast bude veći od ~50 MB, javiti.
- **Pratiti Neon CU-sate** (Neon konzola, Usage / Compute): procjena je ~45–65 CU-sati mjesečno od 100 (vidi unos „Dnevni ritam vazduha sa stanica i štednja Neon baze"). Ako sredinom mjeseca bude preko 50, prebaciti stanice nazad na jednom na sat.
- **Na Neonu pokrenuti `python skripte\uvoz_ritma_vazduha.py --neon`** (poslije push-a i deploy-a), inače hosting nema ritam.
- **Na Renderu dodati `WAQI_TOKEN`** (Environment backenda). Bez njega hosting radi, ali prikazuje samo model.
- **Vijesti za Njemačku:** oko 22. 12. 2026. provjeriti `/api/vijesti?drzava=DEU`; ako je i dalje skoro nula, razmotriti njemačko izdanje Euractiv-a (traži njemačke riječi u filteru tema).
- **Provjeriti emisione faktore u originalnom IPCC PDF-u.** Vrijednosti u `data/emisioni_faktori.csv` (medijane životnog ciklusa) su prepisane iz reprodukcije tabele IPCC AR5 WGIII, Annex III, Tabela A.III.2 (str. 1335) na Wikipediji, jer se originalni PDF nije mogao automatski pročitati. Tim treba da uporedi brojeve sa PDF-om: https://www.ipcc.ch/site/assets/uploads/2018/02/ipcc_wg3_ar5_annex-iii.pdf

---

## Postavljanje projekta (korak 0) – urađeno (2026-12-07)
- Šta radi: kostur repozitorijuma. Backend (FastAPI) se podiže i odgovara na `GET /health`; frontend (Vite + React) prikazuje naslov i da li backend radi. `python pokreni.py` pokreće oba.
- Glavni fajlovi: `backend/app/main.py` (FastAPI, CORS, `/health`), `backend/app/config.py` (čita `.env`), `backend/app/db.py` (SQLAlchemy engine iz `DATABASE_URL`), `pokreni.py`, `.env.example`, `.gitignore`, `frontend/src/App.jsx`, `frontend/src/api.js`.
- Endpointi: `GET /health` → `{"status": "ok"}` (bez pristupa bazi).
- Odluke i zašto:
  - Jedan `.env` u korijenu repozitorijuma i za backend i za frontend (`envDir: '..'` u `vite.config.js`), da se ne održavaju dva fajla. Vite frontendu daje samo promjenljive sa prefiksom `VITE_`, pa tokeni ne dolaze do pregledača.
  - Postgres drajver je `psycopg` (verzija 3); `db.py` sam pretvara Neon adresu `postgresql://` u `postgresql+psycopg://`.
  - Za prijavu su predviđeni `bcrypt` (hash lozinke) i `pyjwt` (JWT); konačno se bira u koraku 4. *(Izmijenjeno 8. 12. 2026: nalozi su ukinuti, `bcrypt` i `pyjwt` uklonjeni; vidi korak 5, dio A.)*
  - Lokalna baza je `zelena_evropa.db` u korijenu (u `.gitignore`).
- Ograničenja i poznati problemi: na računaru na kom je rađeno Node.js nije bio na PATH-u terminala; `pokreni.py` ga sam pronalazi u `C:\Program Files\nodejs`.
- Za odbranu (2–3 stvari):
  - Zašto su sva podešavanja u `.env`, a ne u kodu (bezbjednost tokena, ista aplikacija lokalno i na hostingu).
  - Zašto `/health` ne dira bazu (hosting provjerava da li je aplikacija živa, i kad baza privremeno ne radi).
  - Kako isti kod radi i sa SQLite-om i sa Postgres-om (samo `DATABASE_URL` se mijenja).

## Provjera ENTSO-E (korak 1) – urađeno (2026-12-07)
- Šta radi: `backend/skripte/test_entsoe.py` preuzima jučerašnju proizvodnju struje po izvorima za Crnu Goru, Srbiju i Njemačku i provjerava da li postoje današnji podaci, stvarna potrošnja, prognoza potrošnje i prognoza vjetra i sunca za danas i sjutra. Ništa ne upisuje u bazu.
- Glavni fajlovi: `backend/app/preuzimanje/entsoe.py` (upit, parsiranje XML-a, šifre izvora), `backend/skripte/test_entsoe.py`, `backend/testovi/test_entsoe_parsiranje.py`.
- Endpointi: nema (samo skripta).
- Šta je stiglo (proba 7. 12. 2026, za dan 6. 12. 2026 UTC):
  | | Crna Gora | Srbija | Njemačka |
  |---|---|---|---|
  | EIC kod | `10YCS-CG-TSO---S` | `10YCS-SERBIATSOV` | `10Y1001A1001A83F` |
  | Rezolucija | 60 min | 60 min | 15 min |
  | Sati sa podacima | 24/24 | 24/24 | 24/24 |
  | Ukupna proizvodnja | 13.273 MWh | 96.998 MWh | 1.073.352 MWh |
  | Izvori | akumulacione HE 40,3 %, lignit 35,4 %, vjetar 24,3 % | lignit 69,1 %, protočne HE 20,9 %, gas 6,1 %, ... | gas 37,3 %, lignit 23,7 %, kameni ugalj 12,8 %, biomasa 10,2 %, ... (16 izvora) |
  | Kašnjenje posljednjeg podatka | ~1 h | ~1 h | ~0,5 h |
  | Stvarna potrošnja | da | da | da |
  | Prognoza potrošnje (danas+sjutra) | da (47/48 h) | da (47/48 h) | da |
  | Prognoza vjetra i sunca | sunce + vjetar | samo vjetar | sunce + vjetar na kopnu i moru |
- Odluke i zašto:
  - Vremena se šalju i čuvaju u UTC (ENTSO-E radi u UTC).
  - Kad u seriji nedostaje pozicija (ENTSO-E izostavlja ponovljene vrijednosti), uzima se prethodna vrijednost, kako propisuje ENTSO-E. Pokriveno testom.
  - Serija sa `outBiddingZone` kod proizvodnje je **potrošnja** (pumpanje vode u reverzibilnim HE u Njemačkoj); ne sabira se u proizvodnju.
  - Za Njemačku radi kod države (`10Y1001A1001A83F`); rezervni kod zone DE-LU je ostavljen u skripti.
  - Token se nikad ne ispisuje: poruke o greškama prolaze kroz funkciju koja ga sakriva.
- Ograničenja i poznati problemi:
  - Crna Gora: u stvarnoj proizvodnji nema sunca (iako ga ima u prognozi) ni protočnih HE; mali proizvođači se vjerovatno ne prijavljuju. Udio OIE za Crnu Goru je zato vjerovatno malo potcijenjen.
  - Srbija: vjetar u stvarnoj proizvodnji je bio 0 MWh cijeli dan, iako Srbija ima vjetroelektrane i postoji prognoza vjetra; vjerovatno nepotpuno prijavljivanje. Sunca nema ni u prognozi. Pratiti i navesti kao ograničenje.
  - Prognoza potrošnje za ME i RS ima 47 od 48 sati (fali jedan sat); zelene sate računati sa onim što postoji.
  - Podaci kasne oko 1 sat, pa „sada" u aplikaciji znači „posljednji dostupan sat".
  - Njemačka ima 15-minutne podatke, Balkan satne; pri upisu u bazu sve svoditi na sat (prosjek).
- Za odbranu (2–3 stvari):
  - Šta je EIC kod i zašto ENTSO-E ne koristi ISO kodove država.
  - Kako se iz MW po 15 minuta ili po satu dobija energija u MWh (MW × trajanje u satima).
  - Zašto pumpanje vode nije proizvodnja i šta bi se desilo s udjelom OIE da se pogrešno sabere.

## Mapa i panel države (korak 2) – urađeno (2026-12-07)
- Šta radi: skripta `uvoz_godisnjih.py` preuzima 15 godišnjih pokazatelja (od 2000.) za 40 država i prosjek EU i upisuje ih u bazu. Na početnoj strani je mapa Evrope obojena prema izabranom pokazatelju (CO₂ po stanovniku, udio OIE, komunalni otpad, PM2.5), sa legendom, oblačićem pri prelasku mišem i tabelom ranga. Klik na državu otvara panel: status u odnosu na EU sa kratkim tekstom o obavezama, ključne brojke (vrijednost, godina, odstupanje od prosjeka EU, bolje/lošije, rang), grafik trenda sa linijom prosjeka EU, izbor pokazatelja za grafik i dugme „dodaj državu za poređenje" (do 2 države). Izabrana država je u adresi (`/?drzava=MNE`).
- Glavni fajlovi:
  - podaci: `data/drzave.csv`, `backend/app/pokazatelji.py` (definicije pokazatelja), `backend/app/preuzimanje/owid.py`, `worldbank.py`, `eurostat.py`, `backend/skripte/uvoz_godisnjih.py`, `backend/skripte/pripremi_granice.py`;
  - backend: `backend/app/modeli.py` (tabele `drzave`, `pokazatelji`, `godisnje_vrijednosti`), `backend/app/referentni_podaci.py`, `backend/app/servisi/poredjenje.py`, `backend/app/api/pokazatelji.py`, `backend/app/api/drzave.py`, `backend/app/api/sheme.py`;
  - frontend: `frontend/src/stranice/StranicaMapa.jsx`, `frontend/src/komponente/` (`Mapa`, `Legenda`, `PanelDrzave`, `GrafikTrenda`, `TabelaRanga`), `frontend/src/formati.js`, `frontend/src/tekstovi.js`, `frontend/public/granice_evrope.geojson`.
- Endpointi:
  - `GET /api/pokazatelji` – spisak pokazatelja (jedinica, izvor, `vece_je_bolje`, `zbirni`, `na_mapi`);
  - `GET /api/mapa/{pokazatelj}` – posljednja vrijednost i godina po državi, rang, prosjek EU, države bez podatka;
  - `GET /api/drzave` – 40 država sa statusom;
  - `GET /api/drzave/{iso3}` – panel države (svi pokazatelji, poređenje sa EU, rang);
  - `GET /api/drzave/{iso3}/trend/{pokazatelj}` – vrijednosti po godinama; `iso3 = EU27` za prosjek EU.
- Model baze:
  - `drzave(iso3 PK, iso2, naziv, eurostat, worldbank, owid, ne_a3, eic, status)`;
  - `pokazatelji(kod PK, naziv, jedinica, vece_je_bolje, izvor, opis, na_mapi, zbirni, redosljed)`;
  - `godisnje_vrijednosti(id PK, iso3, godina, pokazatelj, vrijednost, jedinica, izvor)`, jedinstveno (iso3, godina, pokazatelj). Dugi format: jedan red = jedna država, godina i pokazatelj.
- Odluke i zašto:
  - **40 država:** EU27, Zapadni Balkan (6), Ukrajina, Moldavija, Gruzija (kandidati i ugovorne strane Energetske zajednice), UK, Norveška, Švajcarska, Island. *(Izmijenjeno 9. 12. 2026: 41 država, dodata Turska; vidi unos „Turska kao 41. država".)*
  - **Prosjek EU = agregat EU27 iz samog izvora** (OWID „European Union (27)", World Bank `EUU`, Eurostat `EU27_2020`), ne računamo ga sami. Agregat je ponderisan stanovništvom, a prost prosjek država ne bi bio. Poređenje je sa prosjekom EU za istu godinu kao vrijednost države (ili najbližu raniju).
  - **Udio OIE na mapi = Eurostat `nrg_ind_ren`** (bruto finalna potrošnja): ista mjera kao ciljevi za 2030. i pokriva Zapadni Balkan. OWID-ov udio OIE u primarnoj energiji nema Albaniju, BiH, Crnu Goru, Srbiju, Kosovo, Moldaviju, Gruziju ni Maltu.
  - **PM2.5 iz World Bank-a (`EN.ATM.PM25.MC.M3`)** umjesto Eurostat `sdg_11_50`: taj Eurostat skup više nije dostupan („not available for dissemination"), a u katalogu je ostao samo `sdg_11_52` (prerane smrti, ne izloženost). World Bank pokriva sve države osim Kosova, a posljednja godina je 2023.
  - **Gasovi staklene bašte:** OWID kolona `ghg_excluding_lucf_per_capita` (bez zemljišta i šuma). Kolona sa šumama davala je Crnoj Gori 1,9 t po stanovniku, manje od samog CO₂, jer šume upijaju CO₂, što zbunjuje u poređenju.
  - **Kosovo u OWID-u** nema `iso_code`, pa se povezuje po nazivu „Kosovo" i dobija kod `OWID_KOS`. U Natural Earth granicama države se povezuju preko `ADM0_A3` (Kosovo = `KOS`).
  - **Boje mape:** divergentna skala u odnosu na prosjek EU. Plava = bolje, crvena = lošije, siva = blizu prosjeka (±10 %), a pragovi su 10 % i 30 %. Uzima u obzir `vece_je_bolje`, pa je npr. manje CO₂ plavo. Plavo-crvena umjesto zeleno-crvene, jer je zeleno-crvena loša za daltoniste. Bez podatka: bijelo sa isprekidanom ivicom. Susjedi van 40 država su svijetlo sivi, bez ivica.
  - **Zbirne veličine** (ukupni CO₂, broj stanovnika) se ne porede sa agregatom EU i nemaju rang, jer to nema smisla.
  - **Rang:** 1 = najbolja država među onima sa podatkom, prema posljednjoj dostupnoj godini svake države.
  - **Granice:** Natural Earth 1:50m, filtrirane na Evropu, sa koordinatama zaokruženim na 3 decimale (426 KB). Fajl je statički u `frontend/public`, bez baze.
  - **Uvoz po izvoru u posebnoj transakciji:** ako jedan izvor padne, ostali se uvezu, a stari podaci tog izvora ostaju.
- Ograničenja i poznati problemi:
  - Nema podatka: udio OIE (Eurostat) za Švajcarsku, UK i Ukrajinu; otpad i reciklaža za UK, Gruziju, Moldaviju i Ukrajinu; PM2.5 i udio šuma za Kosovo; svi OWID pokazatelji osim udjela OIE u struji za Kosovo.
  - Države imaju različite posljednje godine (npr. otpad 2023–2024), pa rang poredi vrijednosti iz različitih godina. Godina se uvijek prikazuje uz broj.
  - PM2.5 iz World Bank-a je procjena modela izloženosti (posljednja godina 2023.), ne mjerenje stanica.
  - EIC kodovi u `drzave.csv` su provjereni samo za Crnu Goru, Srbiju i Njemačku. Ostale treba provjeriti u koraku 5.
  - Frontend paket je veći od 500 kB (Leaflet + Chart.js). Za sada radi; kasnije se može podijeliti po stranicama.
- Za odbranu (2–3 stvari):
  - Šta je dugi format i zašto je pogodniji od tabele sa kolonom za svaki pokazatelj (novi pokazatelj = novi redovi, ne nova kolona).
  - Kako `vece_je_bolje` utiče na boju, rang i oznaku „bolje/lošije".
  - Zašto se prosjek EU uzima kao agregat iz izvora, a ne kao prosjek 27 brojeva.

## Priprema probnog deploy-a (Render + Neon) – djelimično (2026-12-07)
- Šta radi: Neon baza je napunjena godišnjim podacima (8.181 + 4.071 + 2.455 redova, isto kao lokalno). Backend i frontend su opisani u `render.yaml`, pa ih Render pravi u jednom koraku („Blueprint"). Lokalno je provjereno da sve rute rade preko Neon pooled adrese.
- Glavni fajlovi: `render.yaml`, `backend/.python-version`, `backend/app/db.py`, `backend/skripte/uvoz_godisnjih.py` (opcija `--neon`), `.env.example`, README (odjeljak „Hosting").
- Endpointi: bez novih.
- Odluke i zašto:
  - **Dvije Neon adrese:**
    - pooled (preko PgBouncer-a) za backend na Render-u, jer podnosi mnogo kratkih konekcija;
    - direktna za uvoz, jer pravi tabele i upisuje mnogo redova u jednoj konekciji.
  - **Pripremljeni upiti isključeni (`prepare_threshold=None`):** pooled konekcija radi u „transaction" režimu, u kom se pripremljeni upiti mogu pomiješati između klijenata.
  - **Malo konekcija** (pool 3 + 2): Neon compute je fiksiran na 0,25 CU, a besplatni Render server ima malo memorije.
  - **Frontend je poseban Render Static Site**, a ne serviran iz FastAPI-ja: besplatan je, ide preko CDN-a i radi i kad backend spava (mapa se tada učitava čim se backend probudi).
  - **`SECRET_KEY` i `OSVJEZI_KLJUC` generiše Render**, pa ih niko ne mora izmišljati niti prepisivati. *(Izmijenjeno 8. 12. 2026: `SECRET_KEY` više ne postoji, jer nema naloga.)*
  - Na frontendu poruka „Server se pokreće..." ako učitavanje traje duže od 4 s.
- Ograničenja i poznati problemi:
  - **Besplatni Render plan** gasi backend posle 15 minuta bez posjeta. Prvo sljedeće učitavanje traje do ~1 minut, a APScheduler (korak 5) ne može raditi dok server spava. **Za predaju: plaćeni Starter**, ili spoljni okidač za `POST /api/osvjezi` i ping na `/health`.
  - Pri svakom pokretanju backend usklađuje tabele `drzave` i `pokazatelji` sa CSV-om (oko 100 malih upita), što malo produžava hladni start.
- Za odbranu (2–3 stvari):
  - Razlika između pooled i direktne adrese baze i zašto backend koristi pooled.
  - Zašto je `VITE_API_URL` „ugrađen" u frontend pri build-u, dok backend promjenljive čita pri pokretanju.
  - Šta se dešava sa prvim posjetiocem kad besplatni Render server spava i kako to rješava plaćeni plan.

## Ciljevi OIE za 2030. (`data/ciljevi.csv`) – urađeno (2026-12-07)
- Šta radi: tabela sa pojedinačnim ciljevima udjela OIE u bruto finalnoj potrošnji energije za 2030. za 9 ugovornih strana Energetske zajednice. Koristiće je „Put do 2030" (korak 3).
- Glavni fajlovi: `data/ciljevi.csv`. Kolone: `iso3, pokazatelj, ciljna_vrijednost, ciljna_godina, vrsta_cilja, izvor, link`.
- Vrijednosti (%): Albanija 52,0; BiH 43,6; Gruzija 27,4; Kosovo 32,0; Moldavija 27,0; Crna Gora 50,0; Sjeverna Makedonija 38,0; Srbija 40,7; Ukrajina 27,0.
- Odluke i zašto:
  - Izvor: Odluka Ministarskog savjeta Energetske zajednice 2022/02/MC-EnC, Aneks I, dio A. Tim je prepisao vrijednosti za Albaniju, BiH, Gruziju, Kosovo i Moldaviju. Vrijednosti za Crnu Goru, Sjevernu Makedoniju, Srbiju i Ukrajinu su iz specifikacije.
  - Provjera 7. 12. 2026: svih 9 vrijednosti se poklapa sa tabelom „2030 Renewable Energy Targets" na https://www.energy-community.org/topics/renewables/agenda.html. Ta stranica pominje Odluku 2022/02/MC-EnC, ali ne vodi na njen tekst, pa su brojevi provjereni prema tabeli na zvaničnoj stranici, a ne direktno prema tekstu Aneksa I.
  - Drugi izvor (tekst Odluke, PDF): https://caneurope.org/content/uploads/2023/06/Decision_02-2022-MC_CEP_2030targets_15122022.pdf (Aneks I, dio A). Tim je 7. 12. 2026. ručno uporedio brojke sa Aneksom I, dio A u tom PDF-u (sajt odbija automatsko preuzimanje, HTTP 403): svih 9 vrijednosti se poklapa, kao i ukupni cilj Energetske zajednice od 31,0 %. Ukupni cilj nije u `ciljevi.csv`, jer aplikacija poredi države sa njihovim pojedinačnim ciljevima.
  - Dodata kolona `link` (nije u specifikaciji) da se uz cilj u aplikaciji može prikazati link ka izvoru.
  - Zajednički cilj EU (42,5 %, Direktiva (EU) 2023/2413) još nije u tabeli; dodaje se u koraku 3.
- Ograničenja i poznati problemi: nema.
- Za odbranu (2–3 stvari):
  - Zašto države Energetske zajednice imaju pojedinačne ciljeve, a članice EU jedan zajednički.
  - Zašto se cilj poredi baš sa `udio_oie_u_bruto_potrosnji` (Eurostat `nrg_ind_ren`), a ne sa udjelom OIE u struji.

## Probni deploy (Render + Neon) – urađeno (2026-12-07)
- Šta radi: aplikacija je javno dostupna.
  - Frontend: https://zelena-evropa.onrender.com (Render Static Site)
  - Backend: https://zelena-evropa-api.onrender.com (Render Web Service, Frankfurt, besplatni plan)
  - Baza: Neon Postgres (0,25 CU)
  - Oba servisa se ponovo deploy-uju posle svakog push-a na `main`.
- Glavni fajlovi: `render.yaml`, README (odjeljci „Demo" i „Hosting").
- Endpointi: provjereni svi na hostingu (7. 12. 2026):
  - `/health`, `/docs`, `/openapi.json`, `/api/pokazatelji`, `/api/drzave`: 200;
  - `/api/mapa/{pokazatelj}`: 200 za svih 15 pokazatelja;
  - `/api/drzave/{iso3}`: 200 za svih 40 država; `/api/drzave/{iso3}/trend/{pokazatelj}` (i `EU27`): 200;
  - nepostojeća država ili pokazatelj: 404 (ne 500);
  - vrijeme odgovora ~0,3–0,5 s dok server ne spava; vrijednost za Crnu Goru (CO₂ 4,11 t) ista kao lokalno.
- Odluke i zašto:
  - **CORS** propušta samo adresu frontenda (`FRONTEND_URL`). Provjereno: zahtjev sa drugog sajta ne dobija CORS dozvolu, a preflight (OPTIONS) sa frontenda prolazi.
  - **Frontend:** adresa backenda je ugrađena u JS paket, bez kose crte na kraju i bez `localhost`. Adrese kao `/?drzava=MNE` i nepostojeće stranice vraćaju `index.html`, pa React Router radi. Granice (`granice_evrope.geojson`) se učitavaju.
  - Pregledom u headless Chrome-u: mapa obojena, panel Crne Gore i grafik isti kao lokalno.
- Ograničenja i poznati problemi:
  - Besplatni plan: posle 15 minuta bez posjeta backend se gasi i prvo učitavanje traje do ~1 minut (frontend tada prikazuje poruku). Živi podaci i APScheduler (korak 5) traže server koji stalno radi, pa za predaju treba preći na Starter.
  - Render `granice_evrope.geojson` šalje kao `binary/octet-stream`; aplikaciji to ne smeta (`fetch().json()` čita sadržaj).
- Za odbranu (2–3 stvari):
  - Kako izgleda put jednog zahtjeva: pregledač → statički frontend (Render CDN) → backend (Render, Frankfurt) → Neon pooler → baza.
  - Šta znači da CORS dozvoljava samo `FRONTEND_URL` i zašto to nije zaštita od svih napada (štiti korisnike u pregledaču, ne API od skripti).
  - Kako se nova verzija pojavi na hostingu (push na `main` → Render automatski build i deploy).

## Dizajn, tamna tema i animacije – urađeno (2026-12-08)
- Šta radi: aplikacija ima izgled iz `docs/dizajn.md`.
  - Gornja traka: ostaje gore, zamućena pozadina, meni kao pilule, dugme za temu (sunce/mjesec) i „Prijava"; na telefonu meni ide iza „hamburger" dugmeta.
  - Mapa i panel države su u karticama. Panel ima oznaku statusa, veliku brojku za pokazatelj sa mape, podkartice „vs. prosjek EU" i „rang", grafik trenda i poređenje država.
  - Svijetla i tamna tema. Na prvom otvaranju tema prati sistem, a izbor se pamti u pregledaču.
  - Animacije: kartice se pojave jedna za drugom, brojka „odbroji" do vrijednosti, panel se blago zamijeni pri promjeni države, država na mapi dobije deblju ivicu pri prelasku mišem. Za učitavanje se prikazuju sive „skeleton" trake.
  - Moj dan, Vijesti, Zagonetka, Lekcije, Kviz i Prijava imaju prazne stranice sa oznakom „uskoro". Nepostojeća adresa prikazuje „Stranica ne postoji".
- Glavni fajlovi:
  - `frontend/src/index.css` (sve boje kao CSS promjenljive, za obje teme), `frontend/src/App.css` (izgled komponenti);
  - `frontend/index.html` (tema se postavlja prije prvog prikaza);
  - `frontend/src/tema.js` (promjena i pamćenje teme, čitanje boja za mapu i grafik), `frontend/src/pokret.js` (odbrojavanje, „smanji pokret");
  - `frontend/src/komponente/GornjaTraka.jsx`, `Podnozje.jsx`, `Pojava.jsx`; `frontend/src/stranice/StranicaUskoro.jsx`;
  - prepravljeni `StranicaMapa.jsx`, `Mapa.jsx`, `Legenda.jsx`, `PanelDrzave.jsx`, `GrafikTrenda.jsx`;
  - pravila rada na projektu: novi dio „Dizajn" (izgled svih stranica prema `docs/dizajn.md`).
- Endpointi: bez promjena.
- Odluke i zašto:
  - Boje su samo u `index.css`. Tamna tema je drugi skup vrijednosti istih promjenljivih. Mapa i Chart.js ne mogu koristiti CSS promjenljive direktno, pa ih čitaju iz JS-a (`cssBoja`) i ponovo se nacrtaju pri promjeni teme.
  - Tema se postavlja malom skriptom u `index.html`, prije nego što se React učita, da nema bljeska svijetle teme. `localStorage` je u `try/catch` (privatni prozor).
  - Skala mape ostaje divergentna plava–siva–crvena, iste boje u obje teme. Bolje/lošije se uvijek piše i riječju uz ikonicu ✓/✗.
  - Boje serija na grafiku za tamnu temu su tamnije nijanse istih boja (plava, narandžasta, tirkizna). Provjerene su alatom za daltonizam i kontrast na tamnoj pozadini; svijetle nijanse na tamnoj pozadini nisu prošle provjeru svjetline.
  - Font: samo Inter (`@fontsource/inter`, bez tuđih servera). Prototip ima i drugi font za naslove (Space Grotesk), ali `dizajn.md` traži jedan font.
  - Boje akcenta i pozadina su iz `docs/dizajn.md` (prigušena tirkizna), a ne iz prototipa (koji je zeleniji), jer pravilo kaže „ne previše zeleno".
  - Na ekranu na dodir mapa se ne pomjera jednim prstom (zumiranje dugmadima ili sa dva prsta), da ne „hvata" skrolovanje stranice. Na uskom ekranu mapa počinje manje uvećana, da se vidi cijela Evropa.
  - Animacije su samo CSS prelazi i `IntersectionObserver`, bez biblioteka. Uz „smanji pokret" u sistemu nema pokreta, a grafik je bez animacije.
  - Režim „Godišnje / Sada" iz prototipa nije dodat, jer živi podaci još ne postoje (korak 5).
- Provjera (8. 12. 2026): lint i build bez grešaka, 9 backend testova prolazi. Snimci ekrana u svijetloj i tamnoj temi na 1400 px i 390 px: nema vodoravnog skrolovanja na telefonu, dugme za temu prebacuje temu, hamburger meni se otvara.
- Ograničenja i poznati problemi:
  - JS paket frontenda je ~610 kB (Vite upozorava na veličinu preko 500 kB); radi normalno, a može se podijeliti kasnije.
  - Leaflet kontrole su prilagođene temi preko CSS-a sa `!important`, jer Leaflet ima svoje stilove.
  - Pojedinačne države na mapi nisu dostupne tasterom Tab (Leaflet putanjama ne daje `tabindex`); tastaturom se fokusira cijela mapa. Pravilo za `:focus-visible` na državi postoji za slučaj da se to doda. Ni redovi tabele („Prikaži kao tabelu") za sada ne reaguju na tastaturu.
- Ispravka (8. 12. 2026), izabrana država na mapi:
  - Klik mišem više ne ostavlja fokus okvir (pravougaonik) oko države: `.leaflet-interactive:focus { outline: none }`; za tastaturu (`:focus-visible`) ivica u boji akcenta.
  - Ivica izabrane: boja `--text` (u tamnoj temi svijetla), 2,25 px, zaobljeni spojevi i krajevi (`lineJoin`/`lineCap: round`). Hover na drugim državama: 1,5 px, da se razlikuje od izabrane.
- Ispravka 2 (8. 12. 2026): posle prve ispravke klik na države nije radio, a tooltipovi su ostajali otvoreni i gomilali se.
  - Uzrok: `bringToFront()` premješta SVG putanju u DOM-u dok je miš iznad nje, pa Chrome izgubi `mouseout` i `click`. Uz to se cijeli sloj država pravio iznova pri svakom izboru države.
  - Rješenje: nijedan poziv `bringToFront()`. Ivica izabrane države je **poseban sloj** (`GeoJSON` samo sa izabranom državom, `interactive: false`, bez ispune) u posebnom pane-u `izabranaDrzava` (z-index 450: iznad država, ispod tooltipova; `pointer-events: none`, pa klik i hover idu državi ispod). Pri promjeni države ili teme taj sloj se zamijeni (`key`). Sloj država se više ne pravi iznova pri izboru države; hover samo mijenja stil (`setStyle`). Tooltip je običan (nije `permanent`), Leaflet ga zatvara na `mouseout`.
  - Provjera u Chrome-u sa prozorom, stvarnim događajima miša (DevTools protokol), u obje teme:
    - prelazak mišem preko cijele mape (728 pomjeranja): najviše 1 otvoren tooltip;
    - klik na 6 država jedna za drugom (Grčka, Norveška, Njemačka, Španija, Poljska, Italija): svaki put ispravna adresa (`?drzava=`), naslov panela i ivica u boji `--text`;
    - hover preko 10 država: najviše 1 tooltip; posle izlaska miša sa mape nijedan.
    - Isti test na prethodnoj verziji (sa `bringToFront()`) pada: posle prvog klika ostali ne rade, a ostaje 11 otvorenih tooltipova.
  - Napomena za test: zatvoreni tooltip ostaje u DOM-u još 200 ms (animacija nestajanja, `opacity: 0`), pa se pri brojanju otvorenih tooltipova moraju preskočiti oni sa `opacity: 0`.
- Za odbranu (2–3 stvari):
  - Kako jedna CSS promjenljiva (npr. `--surface`) omogućava dvije teme bez dupliranja stilova.
  - Zašto se tema postavlja u `index.html`, a ne u React komponenti (bljesak pri učitavanju).
  - Zašto se bolje/lošije ne pokazuje samo bojom (daltonizam, pristupačnost).

## „Put do 2030" i „Vremenska mašina" (korak 3) – urađeno (2026-12-08)
- Šta radi:
  - **Put do 2030** (u panelu države): udio OIE u bruto finalnoj potrošnji energije naspram cilja za 2030. Prikazuje traku napretka, preostalu razliku (p.p.), potreban i stvarni tempo (p.p./god.), procjenu za 2030. i procijenjenu godinu dostizanja cilja, grafik (stvarne vrijednosti, trend produžen do 2030, linija cilja), oznaku statusa i pravni akt sa linkom.
  - Statusi: ispunila cilj / na putu / kasni / nazaduje / premalo podataka / nema cilja / nema podatka.
  - **Mapa** ima novi režim „Put do 2030": boja po statusu (plava = ispunila / na putu, crvena = kasni / nazaduje, siva = nema cilja, isprekidano = premalo podataka ili nema podatka), legenda sa brojem država po statusu i tabela.
  - **Vremenska mašina** (u panelu, za pokazatelj izabran na grafiku trenda): koja je država već bila na današnjem nivou izabrane države, u kojoj godini, i gdje je bila 5–10 godina kasnije. Prikazuje se kao tamni istaknuti blok, sa grafikom na kojem je uzorna država pomjerena u vremenu tako da se poklopi sa današnjom vrijednošću. Navode se i još do 3 države koje su bile na tom nivou.
- Glavni fajlovi:
  - backend: `app/servisi/put_do_2030.py`, `app/servisi/vremenska_masina.py` (čisti izračuni), `app/api/put_i_masina.py` (rute), `app/api/sheme.py` (modeli odgovora), `app/modeli.py` (tabela `ciljevi`), `app/referentni_podaci.py` (učitavanje `ciljevi.csv` pri pokretanju);
  - testovi: `testovi/test_put_do_2030.py`, `testovi/test_vremenska_masina.py`;
  - frontend: `komponente/PutDo2030.jsx`, `komponente/VremenskaMasina.jsx`, `komponente/LegendaPuta.jsx`, `komponente/TabelaPuta.jsx`, `bojenjeMape.js` (bojenje mape za oba režima), `grafikStil.js` (zajednička podešavanja grafika); prepravljeni `Mapa.jsx`, `StranicaMapa.jsx`, `PanelDrzave.jsx`, `GrafikTrenda.jsx`;
  - `data/ciljevi.csv`: dodat zajednički cilj EU (EU27, 42,5 %, `zajednicki_EU`, Direktiva (EU) 2023/2413, link na EUR-Lex); kasnije i nacionalni doprinosi članica EU.
- Endpointi:
  - `GET /api/drzave/{iso3}/put-do-2030` – Put do 2030 za jednu državu;
  - `GET /api/put-do-2030` – status svih država (za mapu);
  - `GET /api/drzave/{iso3}/vremenska-masina/{pokazatelj}` – Vremenska mašina.
- Odluke i zašto:
  - **Stvarni tempo** = nagib linearne regresije (najmanji kvadrati, `numpy.polyfit`) kroz posljednjih do 10 godina; traži se bar 5 godina, inače status „premalo podataka" (Gruzija ima samo 2021–2024). Regresija je otpornija na jednu neobičnu godinu nego razlika prve i posljednje.
  - **Potreban tempo** = (cilj − posljednja vrijednost) / (2030 − posljednja godina). **Procjena za 2030.** = vrijednost prave u 2030. **Godina dostizanja** = prva godina kad prava pređe cilj (samo ako raste; dalje od 2100. se ne prikazuje).
  - Redosljed statusa: ispunila (već na cilju) → premalo podataka → nazaduje (nagib < 0) → na putu (procjena ≥ cilj) → kasni.
  - (Zamijenjeno 8. 12. 2026, vidi „Ispravka: nacionalni doprinosi članica EU") Članice EU su se prvo poredile sa zajedničkim ciljem EU od 42,5 %.
  - Države van EU i Energetske zajednice (Norveška, Island, Švajcarska, Ujedinjeno Kraljevstvo): „nema cilja".
  - Rezultati se računaju **pri svakom zahtjevu** iz podataka u bazi (ne čuvaju se u posebnoj tabeli, kako je pisalo u specifikaciji). Izračun za 40 država traje nekoliko milisekundi, a ovako je rezultat uvijek usklađen sa posljednjim uvozom i nema dupliranja podataka. Pravilo „zahtjevi čitaju samo iz baze" je ispoštovano.
  - **Vremenska mašina**: uzor mora da je nivo *prešao* (ranije bio lošiji, pa dostigao), od 2000., prije posljednje godine izabrane države, i da posle toga ima bar 5 godina podataka. Od kandidata se bira onaj koji je u narednih do 10 godina najviše napredovao (kod jednakih, skoriji). Država koja je od početka podataka bila bolja ne računa se, jer se ne zna kad je dostigla nivo.
  - Za zbirne veličine (ukupni CO₂, stanovništvo) Vremenska mašina se ne radi (status `zbirni`). Uzori su samo naših 40 država, bez agregata EU27.
  - Tekst „Na tom nivou je **država** X bila …" je napisan tako da rod glagola uvijek odgovara (Kosovo, Island, Ujedinjeno Kraljevstvo).
  - Mapa sada dobija pripremljeno bojenje (`bojenjeMape.js`), pa ista komponenta crta i pokazatelje i statuse. Države bez podatka u tooltipu imaju naš naziv (ranije engleski iz granica).
- Provjera (8. 12. 2026):
  - 25 backend testova prolazi (16 novih: statusi, potreban/stvarni tempo, godina dostizanja, prozor od 10 godina, premalo podataka; uzor u oba smjera, granica od 5–10 godina, „uvijek bolja", nivo prije 2000., najbolja država).
  - Testovi su našli grešku u zaokruživanju: prava koja tačno 2030. dostiže cilj davala je 2031. (2030,0000000001 zaokruženo naviše). Ispravljeno zaokruživanjem prije `ceil`.
  - Endpointi pozvani na stvarnim podacima: 5 država je ispunilo cilj, 4 su na putu, 22 kasne, 3 nazaduju, 1 premalo podataka (Gruzija), 1 nema podatka (Ukrajina), 4 nemaju cilj. Nepoznata država ili pokazatelj daju 404.
  - Snimci ekrana u obje teme i na 390 px: nema vodoravnog skrolovanja; u konzoli nema grešaka. Pronađena i ispravljena greška: glavna brojka i Vremenska mašina imale su isti React `key` (kod pokazatelja), pa se brojka prikazivala dvaput.
- Ograničenja i poznati problemi:
  - Ukrajina nema podatke o udjelu OIE u Eurostat-u (`nrg_ind_ren`), pa za nju „Put do 2030" pokazuje samo cilj.
  - Linearni trend je pojednostavljenje: ne uzima u obzir planirane elektrane, politike ni promjene metodologije. Zato je svaka procjena označena kao procjena, uz pretpostavku.
  - Vremenska mašina poredi samo brojeve; uzorna država je imala drugačije uslove (to piše uz rezultat).
  - Proširenje „isti princip za stopu reciklaže (EU cilj 60 %)" nije urađeno.
- Za odbranu (2–3 stvari):
  - Kako linearna regresija daje stvarni tempo, i zašto je potreban tempo nekad mnogo veći (Crna Gora: +2,0 naspram +0,1 p.p./god.).
  - Zašto se članice EU porede sa zajedničkim ciljem i šta to znači za tumačenje statusa „kasni".
  - Kako Vremenska mašina bira uzor i zašto se država koja je uvijek bila bolja ne računa.

## Ispravka: nacionalni doprinosi članica EU u „Putu do 2030" – urađeno (2026-12-08)
- Šta radi: članice EU se više ne porede sa zajedničkim ciljem EU od 42,5 % (koji važi za EU kao cjelinu), nego sa svojim **nacionalnim doprinosom** iz konačnih NECP planova. Zajednički cilj EU se prikazuje kao **poređenje za prosjek EU27** (u kartici „Put do 2030" i u legendi mape).
- U aplikaciji se jasno razlikuje vrsta cilja:
  - Zapadni Balkan, Ukrajina, Moldavija, Gruzija: „obavezujući cilj (Energetska zajednica)";
  - članice EU: „nacionalni doprinos zajedničkom cilju EU od 42,5 % (indikativno)";
  - EU27: „zajednički cilj EU (obavezujući za EU kao cjelinu)".
- Izvor: Evropska komisija, COM(2025) 274 final, Aneks, Tabela 3 „National contributions to the EU's renewable energy target", kolona „Final updated NECPs – Contribution" (https://data.consilium.europa.eu/doc/document/ST-9561-2025-ADD-1/en/pdf, str. 7–8 aneksa).
  - Svih 27 vrijednosti provjereno direktno u PDF-u (8. 12. 2026) i poklapa se sa vrijednostima koje je dao tim.
  - Fusnote iz tabele upisane u izvor: Belgija – korišćen nacrt NECP-a; Estonija i Poljska – privremene vrijednosti (konačni NECP nije podnesen, podatke dostavila država); Holandija – 39 % je rezultat formule koji je Holandija potvrdila.
  - Zbir doprinosa svih članica je 41 %, manje od zajedničkog cilja od 42,5 % (red EU-27 u istoj tabeli).
- Glavni fajlovi: `data/ciljevi.csv` (27 redova `nacionalni_doprinos_NECP`), `backend/app/api/put_i_masina.py` (`cilj_za_drzavu` više ne dodjeljuje zajednički cilj državama; novo polje `eu` u odgovorima), `backend/app/api/sheme.py` (`PoredjenjeEuOdgovor`), `backend/testovi/test_ciljevi.py`, `frontend/src/tekstovi.js` (`VRSTE_CILJA`), `PutDo2030.jsx`, `LegendaPuta.jsx`, `TabelaPuta.jsx`, `bojenjeMape.js`; u `docs/specifikacija.md` ispravljen opis ciljeva.
- Endpointi: isti; `GET /api/drzave/{iso3}/put-do-2030` i `GET /api/put-do-2030` imaju novo polje `eu` (prosjek EU27 naspram 42,5 %).
- Odluke i zašto:
  - Zajednički cilj od 42,5 % je obavezujući za EU kao cjelinu, ne za svaku državu; nacionalni doprinosi su ono što je svaka država sama planirala, pa je poređenje pravednije. Doprinosi su indikativni (nisu pravno obavezujući), što piše uz svaki cilj.
  - Statusi i boje na mapi su ostali isti; mijenjaju se samo ciljevi.
- Rezultat (stvarni podaci, 8. 12. 2026): kasni 27, na putu 4 (Albanija, BiH, Malta, Švedska), nazaduje 3, nema cilja 4, premalo podataka 1, nema podatka 1. Ranije su 5 članica „ispunile" zajednički cilj; sada nijedna nije na svom doprinosu, jer su doprinosi vodećih država visoki (npr. Finska 62 %, Danska 58 %, Estonija 65 %). Prosjek EU27: 26,2 % (2025.) naspram 42,5 % – kasni, procjena za 2030. oko 31 %.
- Provjera: 31 backend test prolazi (6 novih u `test_ciljevi.py`: svaka članica EU ima doprinos, Energetska zajednica obavezujući cilj, zajednički cilj samo za EU27, izvor i link uz svaki cilj i dužina ≤ 256 znakova, napomene za Belgiju/Estoniju/Poljsku, `cilj_za_drzavu` ne dodjeljuje zajednički cilj); lint i build bez grešaka; kartica provjerena za Njemačku i Crnu Goru u obje teme.
- Ograničenja: doprinosi Belgije, Estonije i Poljske nisu iz konačnih NECP-a (vidi gore). Na Render-u će se novi redovi upisati u Neon pri sljedećem pokretanju backenda (sinhronizacija ručnih tabela).
- Za odbranu (2–3 stvari):
  - Razlika između obavezujućeg cilja (Energetska zajednica), indikativnog nacionalnog doprinosa (NECP) i zajedničkog cilja EU.
  - Zašto bi poređenje svake članice sa 42,5 % bilo pogrešno (Švedska i Malta imaju vrlo različite polazne tačke).

## „Put do 2030": novi status „blizu cilja" – urađeno (2026-12-08)
- Šta radi: dosadašnji status „kasni" je podijeljen na dva:
  - **blizu cilja**: procjena za 2030. je najviše **3 p.p.** ispod cilja;
  - **kasni**: procjena za 2030. je više od 3 p.p. ispod cilja.
- Granica je konstanta `GRANICA_BLIZU_PP = 3.0` u `backend/app/servisi/put_do_2030.py`; API je vraća kao `granica_blizu_pp` (`GET /api/put-do-2030`), a legenda mape je ispisuje iz odgovora, pa se mijenja na jednom mjestu.
- Redosljed statusa: ispunila → premalo podataka → nazaduje (nagib < 0) → na putu (procjena ≥ cilj) → blizu cilja (procjena ≥ cilj − 3 p.p.) → kasni. „Nazaduje" ima prednost i kad je procjena blizu cilja.
- Prikaz: boja na mapi `--mapa-blizu` (#f2c94c, žuto-narandžasta), oznaka sa ikonicom (meta) i riječju „blizu cilja"; u kartici uz procjenu piše koliko je p.p. ispod cilja. Tabela ima novi red u poretku statusa.
- Odluke i zašto: boja je izabrana alatom za provjeru boja (CVD). Prema „kasni" (#f0a09d) razlika je ΔE 12,5 za daltoniste i 15,7 za normalan vid; prema sivoj „nema cilja" 14,4 i 14,1; svjetlija narandžasta #f5c27a je bila preblizu „kasni" (ΔE 8,9). Uz boju uvijek idu ikonica i riječ.
- Rezultat (stvarni podaci): na putu 4 (Albanija, BiH, Malta, Švedska), blizu cilja 4 (Belgija, Danska, Finska, Slovačka), kasni 23, nazaduje 3, nema cilja 4, premalo podataka 1, nema podatka 1.
- Provjera: 35 backend testova prolazi (4 nova: granica 3 p.p., „blizu" tačno na granici (procjena 38,0, cilj 41,0), „kasni" malo preko (cilj 41,2), redosljed statusa); lint i build bez grešaka; mapa i kartica provjereni u obje teme.
- Ograničenja: granica od 3 p.p. je izbor tima (nije iz propisa); piše u legendi.
- Za odbranu: zašto je korisno razlikovati „blizu cilja" od „kasni" i zašto je granica konstanta na jednom mjestu.

## Novi raspored mape i panela – urađeno (2026-12-08)
- Šta radi (pravila upisana i u `docs/dizajn.md`, odjeljak „Mapa i panel države"):
  - Stranica sa mapom je široka (do ~1600 px, bočni razmak 16 px); ostale stranice ostaju ~1200 px (tekst lekcija ~760 px, kad budu napravljene). Naslov i dugmad pokazatelja su u jednom redu.
  - Mapa ~2/3, panel ~1/3 (380–460 px); obje su iste visine i popunjavaju ekran ispod reda sa dugmadima (najmanje 560 px).
  - Izbor iznad mape (kratki nazivi: CO₂ po stanovniku, Obnovljivi izvori, Otpad, PM2.5, Put do 2030) je jedini izbor: određuje boje mape i sadržaj panela. Iz panela su uklonjeni padajući meni za grafik i duga lista svih pokazatelja.
  - Panel: oznaka regiona, naziv, skraćen opis statusa sa „više", velika brojka sa godinom, „vs. prosjek EU" i rang, grafik trenda (sa poređenjem država), Vremenska mašina; za Obnovljive izvore red „Put do 2030" (traka + oznaka, klik prebacuje na „Put do 2030"); za „Put do 2030" detalji i grafik cilja; na dnu pilule „Ostali pokazatelji" (vrijednost i ✓/✗, klik mijenja izbor). Naziv sa X i dugme „Kviz o ovoj državi" (vodi na stranicu „uskoro") uvijek su vidljivi; skroluje se samo sredina panela.
  - Mapa: legenda kao mala poluprozirna kartica u donjem lijevom uglu; rečenica o prosjeku EU i izvoru sitno ispod mape, uz „Prikaži kao tabelu" (tabela se otvara ispod mape).
  - Hover: ivica države pod mišem (2,75 px, `--text`) u posebnom neinteraktivnom sloju (pane `hoverDrzava`, `pointer-events: none`), bez `bringToFront()`. Izabrana država: 3,25 px u boji akcenta (pane `izabranaDrzava`).
  - Klik na državu: mapa klizi do nje (`flyToBounds`, razmak 56 px, najveći zum 5, 0,6 s); dijelovi države van Evrope (npr. Svalbard) ne računaju se u okvir. Dugme „Cijela Evropa" i zatvaranje panela vraćaju početni pogled. Uz `prefers-reduced-motion` bez animacije; učitavanje sa `?drzava=` ne zumira.
  - Telefon (< 900 px): mapa pa panel ispod, bez unutrašnjeg skrola; legenda ispod mape.
- Glavni fajlovi: `frontend/src/komponente/Mapa.jsx`, `PanelDrzave.jsx`, `Legenda.jsx`, `LegendaPuta.jsx`, `PutDo2030.jsx` (podatke sada učitava panel; novi `PutRed`), `stranice/StranicaMapa.jsx`, `App.jsx` (širina po stranici), `tekstovi.js` (`KRATKI_NAZIVI`, `PUT_DO_2030`, kratki opisi statusa), `App.css`; `docs/dizajn.md`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - Hover i izabrana ivica su posebni slojevi u svojim pane-ovima, jer premještanje putanja u DOM-u (`bringToFront`) kvari `mouseout` i klik u Chrome-u (vidi ispravku 2 gore).
  - Trend u panelu pamti kod pokazatelja, da se pri promjeni izbora ne prikažu stare serije sa jedinicom novog pokazatelja.
  - Na telefonu legenda nije preko mape, jer bi pokrila veliki dio male mape.
- Provjera (8. 12. 2026), Chrome sa prozorom, stvarni događaji miša, obje teme, na 1920×1080, 1366×768 i 390×844:
  - prelazak mišem preko cijele mape (do 3264 pomjeranja): najviše 1 tooltip i 1 hover-ivica;
  - hover pa klik na 6 država jedna za drugom (Grčka, Norveška, Crna Gora, Njemačka, Španija, Poljska): ispravna adresa, naslov panela, ivica u boji akcenta, mapa preletjela do države; Crna Gora posle zuma zauzima 4–6 % širine mape na 1920 (13 % na 390), pa se vide susjedi; „Cijela Evropa" posle svakog klika vraća početni pogled;
  - hover preko 10 država: najviše 1 tooltip; posle izlaska miša 0 tooltipa i 0 hover-ivica;
  - zatvaranje panela vraća početni pogled;
  - panel i mapa iste visine (896 px na 1920×1080, 584 px na 1366×768); lint i build bez grešaka.
- Ograničenja i poznati problemi:
  - Na 1366×768 u panel stane brojka i početak grafika; ostatak (Vremenska mašina, pilule) se skroluje unutar panela.
  - Stranica se i dalje skroluje ~130 px zbog podnožja ispod mape (ne zbog panela).
  - Dugme „Kviz o ovoj državi" vodi na stranicu „uskoro" dok kviz ne bude napravljen.
- Za odbranu: zašto se ivice crtaju u posebnim pane-ovima; kako `flyToBounds` sa `maxZoom` sprečava da mala država popuni mapu; kako jedan izbor iznad mape upravlja i mapom i panelom.
## Promjena plana: bez naloga, kviz odložen – izmijenjeno (2026-12-08)
- Šta radi: aplikacija nema registraciju, prijavu ni lozinke. Izabrana država i grad (kasnije i niz dana zagonetke) čuvaju se samo u pregledaču korisnika (`localStorage`, modul `frontend/src/lib/lokalno.js`, dolazi u dijelu C).
- Glavni fajlovi: `docs/specifikacija.md` (1.7 Kviz – ODLOŽENO, 1.9 Korisnički nalozi – IZMIJENJENO), `frontend/src/komponente/PanelDrzave.jsx` (dugme „Kviz o ovoj državi" sakriveno preko `PRIKAZI_KVIZ = false`, kod ostaje), `GornjaTraka.jsx` (uklonjena „Prijava"), `App.jsx`, `App.css`, `backend/app/config.py`, `.env.example`, `render.yaml`, `README.md` (uklonjen `SECRET_KEY`), `backend/requirements.txt` (uklonjeni `bcrypt` i `pyjwt`).
- Endpointi: nema.
- Odluke i zašto:
  - Zahtjev „Korisnički nalozi" ima status **IZMIJENJENO**: aplikacija ne čuva lične podatke ni lozinke, pa nema rizika curenja podataka; podešavanja ostaju na korisnikovom uređaju. Mana: ne prenose se između uređaja (telefon i računar imaju svaki svoja podešavanja).
  - **Kviz je odložen** do kraja projekta; tim tada odlučuje da li ostaje. Stavka „Kviz" u meniju vodi na stranicu „uskoro".
  - „Put do 2030" za stopu reciklaže (EU cilj 60 %) je moguće proširenje, sada se ne radi.
- Ograničenja i poznati problemi: podešavanja se gube ako korisnik obriše podatke pregledača.
- Za odbranu: zašto je izbacivanje naloga bolje za privatnost; šta se tačno čuva u pregledaču i kako ga korisnik briše („Obriši moje podatke" u dijelu C).

## Podaci uživo – backend (korak 5, dio A) – urađeno (2026-12-08)
- Šta radi:
  - **Struja (ENTSO-E)** za sve države sa EIC kodom: stvarna proizvodnja po izvorima po satu, prognoza potrošnje i prognoza vjetra i sunca za danas i sjutra. Iz toga po satu: **ugljenični intenzitet** (g CO₂e/kWh) = Σ(proizvodnja × emisioni faktor) / ukupna proizvodnja i **udio OIE** (%).
  - **Vazduh (Open-Meteo, CAMS Europe)** za 67 gradova iz `data/gradovi.csv` (Zapadni Balkan 5–6 gradova po državi, ostale države glavni grad): evropski indeks kvaliteta vazduha (EAQI), PM2.5 i PM10 po satu, stanje + prognoza za danas i sjutra.
  - **Osvježavanje:** jednom na sat (20 min posle punog sata) preko APScheduler-a i jednom odmah posle pokretanja; ako u bazi nema podataka za proteklih 7 dana, dopune se u pozadini. Svaki zahtjev provjerava zastarjelost (> 1 h) i tada pokreće osvježavanje u pozadini, a korisnik odmah dobija posljednje podatke. Čuva se ~10 dana podataka po satu; starije se briše.
  - **„Moj dan"** (izračun): zeleni sati, najzeleniji sat, „Tvoja utičnica sada" (CO₂ radnje sada, u najzelenijem satu i ušteda ako se sačeka), kategorija vazduha sa savjetom EEA i „najbolji vazduh danas".
- Glavni fajlovi:
  - `backend/app/preuzimanje/entsoe.py` (ponovni pokušaji na mrežne greške, 429 i 5xx; `NemaPodataka` za „No matching data found"), `backend/app/preuzimanje/openmeteo.py` (više gradova u jednom pozivu);
  - `backend/app/osvjezavanje.py` (`osvjezi_struju()`, `osvjezi_vazduh()`, `osvjezi_zive_podatke()`, brava protiv dvostrukog pokretanja, tabela `osvjezavanje` sa vremenom posljednjeg pokušaja i uspjeha);
  - `backend/app/servisi/struja.py` (intenzitet, udio OIE, potpuni sati, prosjek EU, procjena za buduće sate, zeleni sati, ušteda), `backend/app/servisi/vazduh.py` (kategorija, najbolji vazduh);
  - `backend/app/citanje_zivih.py` (čitanje iz baze za endpointe), `backend/app/vrijeme.py` (UTC i lokalno vrijeme države);
  - `backend/app/api/sada.py`, `moj_dan.py`, `osvjezi.py`, `sheme.py`; `backend/app/main.py` (raspored), `modeli.py` (tabele `struja_proizvodnja`, `struja_prognoza`, `vazduh_po_satu`, `osvjezavanje`, `gradovi`, `emisioni_faktori`, `uredjaji`, `aqi_savjeti`; kolona `drzave.vremenska_zona`);
  - ručne tabele: `data/emisioni_faktori.csv`, `data/gradovi.csv`, `data/uredjaji.csv`, `data/aqi_savjeti.csv`, nova kolona `vremenska_zona` u `data/drzave.csv`;
  - skripte: `backend/skripte/provjeri_eic.py` (šta ENTSO-E vraća za svaku državu), `backend/skripte/pripremi_gradove.py` (koordinate gradova iz GeoNames preko Open-Meteo Geocoding API-ja);
  - testovi: `test_struja.py`, `test_vazduh.py`, `test_gradovi.py`, `test_emisioni_faktori.py`, `test_osvjezi.py` (ukupno 155 testova u projektu, svi prolaze).
- Endpointi:
  - `GET /api/sada/mapa?pokazatelj=oie|intenzitet|vazduh` – vrijednost za svaku državu (posljednji potpun sat, oznaka „zastarjelo"), prosjek EU, države bez podatka; za `vazduh` tačke glavnih gradova sa kategorijom.
  - `GET /api/sada/drzava/{iso3}` – posljednji sat po izvorima, serija za 7 dana po satu, prosjek EU, vazduh glavnog grada za 7 dana.
  - `GET /api/moj-dan?drzava=MNE&grad=Pljevlja` – struja i vazduh za izabranu državu i grad (bez `grad` uzima se glavni grad; nepoznat grad → 404).
  - `GET /api/gradovi?drzava=MNE` – lista gradova (za izbor grada).
  - `GET /api/sada/stanje` – kada je koji izvor posljednji put osvježen i da li je uspio.
  - `POST /api/osvjezi?sta=zivi|struja|vazduh` – zaštićeno zaglavljem `X-Osvjezi-Kljuc` (= `OSVJEZI_KLJUC`), vraća 202 odmah, osvježava u pozadini; pogrešan ili prazan ključ → 403.
  - Svi endpointi samo čitaju iz baze; lokalno odgovaraju za 2–90 ms.
- Odluke i zašto:
  - **Emisioni faktori** (`data/emisioni_faktori.csv`): medijane životnog ciklusa iz IPCC AR5 (vjetar 11–12, nuklearna 12, hidro 24, sunce 48, biomasa 230, gas 490, ugalj 820 g CO₂e/kWh); nafta 650 i otpad 700 (IPCC ih nema; izvor upisan u CSV). Lignit, treset i uljni škriljac = 820 kao kameni ugalj (pretpostavka upisana u CSV). **Reverzibilne HE i baterije ne ulaze ni u brojilac ni u imenilac**, ni za intenzitet ni za udio OIE, da struja ne bi bila brojana dvaput (prvo se pumpa, pa ponovo proizvodi).
  - **Udio OIE** = biomasa, geotermalna, hidro (protočne i akumulacione), more, ostali obnovljivi, sunce, vjetar. Nuklearna je niskougljenična, ali nije OIE.
  - **Potpuni sati:** ENTSO-E šalje posljednje sate djelimično, pa se takvi sati preskaču, da „sada" ne bi pokazivao pogrešnu brojku. Pravila (`potpuni_sati`): (A) izvor koji je dao bar 10 % proizvodnje pao je na nulu ili nestao (npr. Crna Gora unaprijed šalje 0 MW za hidro i lignit dok ne dopuni podatke, Grčka u 21 h UTC šalje samo vjetar); posle 24 sata zaredom promjena se smatra stvarnom (npr. remont); sunce se ne gleda, jer svako veče padne na nulu; (B) u posljednja 3 sata nedostaje izvor sa bar 1 %; (C) u posljednja 3 sata zbir je pao ispod 60 % prethodnog sata (Srbija: stigao dio lignita). Stariji sati su konačni, pa stvaran noćni pad (Albanija) ne prekida seriju. Na stvarnim podacima za 7 dana preskače se 0–14 sati po državi.
  - *(Preimenovano u „kasni", vidi ispod.)* **Podatak je „zastario"** ako je posljednji potpun sat stariji od 6 sati (Albanija i Sjeverna Makedonija objavljuju jednom dnevno); i tada se prikazuje, ali sa oznakom i vremenom.
  - **Prosjek EU „sada"**: za posljednji sat za koji podatke ima bar 20 članica EU, ponderisan proizvodnjom (velika država utiče više), kao i godišnji prosjek.
  - *(Izmijenjeno, vidi „Ispravke posle provjere dijela A": dnevni ritam umjesto posljednjih 6 sati, zeleni sati po intenzitetu.)* **Procjena intenziteta za buduće sate (za zelene sate i utičnicu):** dio miksa bez vjetra i sunca (voda, ugalj, gas, nuklearna…) zadržava sastav iz posljednjih 6 izmjerenih sati (intenzitet `I_ostatak`); udio vjetra i sunca = (prognoza vjetra + sunca) / prognoza potrošnje (najviše 100 %); procijenjeni intenzitet = udio × intenzitet vjetra i sunca + (1 − udio) × `I_ostatak`. Sve se prikazuje kao **procjena**, sa pretpostavkom u odgovoru (`pretpostavka`).
  - **Zeleni sati:** po lokalnom danu države, sati u kojima je prognozirani udio vjetra i sunca među 25 % najvećih tog dana i iznad dnevnog prosjeka (dan mora imati bar 6 sati prognoze). Uzastopni zeleni sati se spajaju u intervale.
  - **Intenzitet „sada" za utičnicu:** izmjeren ako je svjež; ako je zastario (npr. Crna Gora, Albanija), uzima se procjena za tekući sat i to se označi (`intenzitet_sada_je_procjena`).
  - **Uređaji** (`data/uredjaji.csv`, svaki sa izvorom): pranje veša 0,55 kWh (EK), mašina za sudove 0,8 kWh (EK), punjenje auta za 50 km 9,55 kWh (EV Database, 191 Wh/km), sat grijanja klimom 0,62 kWh (Topten, SCOP 5,2), grijalica 2 kWh, punjenje telefona 0,005 kWh (EnergySage).
  - **Vazduh:** granice kategorija EAQI iz Open-Meteo dokumentacije (0–20 dobar, 20–40 prihvatljiv, 40–60 umjeren, 60–80 loš, 80–100 veoma loš, > 100 izuzetno loš); savjeti iz tabele EEA (`data/aqi_savjeti.csv`, prevod naš, izvor https://airindex.eea.europa.eu/AQI). Uz savjet: „Preporuke: Evropska agencija za životnu sredinu (EEA), prevod naš. Opšta smjernica, ne medicinski savjet." Osjetljive grupe: odrasli i djeca sa problemima disanja i odrasli sa srčanim oboljenjima.
  - **„Najbolji vazduh danas"**: od tekućeg sata do kraja lokalnog dana, najduži niz uzastopnih sati sa indeksom najviše 5 iznad najnižeg; kod jednakih nizova uzima se raniji.
  - **Gradovi:** koordinate iz GeoNames (preko Open-Meteo Geocoding API-ja), sa filterom po kodu države, da „Mitrovica" ne vrati Sremsku Mitrovicu, a „Bar" drugo mjesto. Test provjerava da je svaki grad unutar granica svoje države (najviše 10 km van, zbog obale).
  - *(Izmijenjeno: 5 niti i prekidač, vidi ispod.)* **Brzina osvježavanja:** ENTSO-E odgovara sporo (~20–25 s po upitu na strani servera), pa se upiti šalju paralelno (20 niti, granica ENTSO-E je 400 upita u minuti), a prognoze se ne preuzimaju ponovo ako pokrivaju sjutra i preuzete su u posljednjih 6 sati. Rezultat: osvježavanje svakog sata ~80–130 s (cilj < 2 min); prvo punjenje 7 dana ~6 min, jednom, u pozadini. Open-Meteo: svih 67 gradova u jednom pozivu, ~1 s.
  - **Upisivanje u bazu:** obriši pa upiši za isti vremenski opseg (radi i na SQLite-u i na Postgres-u, bez posebnog SQL-a). Sva vremena u UTC; lokalni dan se računa po vremenskoj zoni države (`drzave.vremenska_zona`).
  - Nova postavka `OSVJEZAVANJE_U_POZADINI` (`da`/`ne`, podrazumijevano `da`): na Vercel varijanti se isključuje, pa osvježava samo spoljni okidač preko `POST /api/osvjezi`.
- Provjera EIC kodova (8. 12. 2026, `backend/skripte/provjeri_eic.py`):
  | Država | Šta stiže |
  |---|---|
  | većina EU, CHE, NOR, SRB, BIH, MNE, MDA, GEO, XKX | proizvodnja po satu, kašnjenje ~2–3 h |
  | **Danska** | **nema proizvodnje** (ni za DK1/DK2), iako prognoze postoje → „nema podatka" |
  | **Malta** | ništa |
  | **Ukrajina** | ništa (ni UA-IPS, ni UA-BEI) |
  | **Ujedinjeno Kraljevstvo** | ništa od Brexita (Sjeverna Irska samo djelimično) |
  | **Island** | nema EIC kod (nije u ENTSO-E) |
  | Albanija, Sjeverna Makedonija | objavljuju jednom dnevno, kašnjenje ~14–38 h → oznaka „zastarjelo" |
  | Kosovo | samo lignit (pa je intenzitet uvijek 820, udio OIE 0 %); nema prognoze vjetra i sunca |
  | Moldavija | nema prognoze vjetra i sunca |
  | Srbija, Irska, Gruzija | prognoza samo za vjetar; Slovenija samo za sunce; Srbija ni u proizvodnji ne prijavljuje sunce |
  | Crna Gora | u proizvodnji nema sunca; hidro i lignit stižu sa ~15 h kašnjenja (do tada 0 MW, pa se ti sati preskaču) |
  | Bugarska | kašnjenje ~4–6 h |
- Ograničenja i poznati problemi:
  - Intenzitet računa samo proizvodnju u državi, **bez uvoza i izvoza** struje (npr. Crna Gora uvozi, a to se ne vidi).
  - Podaci za Balkan su nepotpuni: Crna Gora i Srbija bez sunca (Srbija prijavljuje vjetar, ali ne i sunce), Kosovo samo lignit; Danska, Malta, Ukrajina, Ujedinjeno Kraljevstvo i Island nemaju podatke o struji uživo.
  - Lignit, treset i uljni škriljac imaju faktor 820 (kao kameni ugalj), što je **donja procjena**: u stvarnosti emituju više, pa Estonija (uljni škriljac) i države sa lignitom izgledaju nešto bolje nego što jesu.
  - Procjena za buduće sate pretpostavlja da ostatak miksa ne mijenja sastav; prognoza vjetra i sunca za sjutra stiže tek popodne (ENTSO-E, dan unaprijed), pa do tada „Moj dan" ima samo današnje sate.
  - Kod uređaja: klima je računata sa sezonskim SCOP-om (prosjek sezone, ne jednog sata); auto bez gubitaka pri punjenju (~10–15 % više u stvarnosti).
  - Vazduh je **procjena modela** (CAMS, ~11 km), ne mjerenje stanice; lokalno zagađenje (npr. grijanje u Pljevljima) može biti potcijenjeno.
  - Na besplatnom Render planu server se uspava, pa raspored ne radi dok spava; tada osvježavanje pokreće prvi zahtjev (provjera zastarjelosti) ili spoljni okidač.
- Za odbranu (2–3 stvari):
  - Kako se računa ugljenični intenzitet i zašto reverzibilne HE ne ulaze u račun.
  - Zašto endpointi nikad ne zovu ENTSO-E/Open-Meteo direktno (brzina, pouzdanost, ograničenje broja upita), i kako provjera zastarjelosti pokreće osvježavanje u pozadini.
  - Zašto se posljednji sati provjeravaju („potpuni sati") i šta bi korisnik vidio bez te provjere (npr. Crna Gora 100 % OIE jer stiže samo vjetar).

## Ispravke posle provjere dijela A – urađeno (2026-12-08)
- Šta radi:
  - **Nova procjena budućih sati** (zeleni sati i „Tvoja utičnica"). Za svaki budući sat dio miksa BEZ vjetra i sunca ima **prosječan sastav istog sata u danu** (lokalno vrijeme države) iz posljednjih 7 dana; udio vjetra i sunca je i dalje iz prognoze ENTSO-E. Država bez prognoze vjetra i sunca (Kosovo, Moldavija) koristi samo prosječan dnevni profil intenziteta. Tekst na stranici: „Procjena na osnovu uobičajenog dnevnog ritma elektrana u posljednjih 7 dana i prognoze vjetra i sunca."
  - **Zeleni sati** su sada sati sa **najnižim procijenjenim intenzitetom**: među 25 % najnižih tog dana i ispod dnevnog prosjeka. Ranije su bili sati sa najvećim udjelom vjetra i sunca, što za Crnu Goru daje ponoć–6 h, a to su baš najprljaviji sati (lignit radi, hidroelektrane ne).
  - **Najzeleniji sat** se traži od sadašnjeg sata do kraja današnjeg dana, a i u sjutrašnjem danu ako za sjutra postoji procjena.
  - **Utičnica:** ako je najzeleniji sat manje od 5 % čistiji od „sada", umjesto uštede u gramima piše „Danas nema velike razlike između sati". Uz svaki uređaj je i poređenje sa prosjekom EU (npr. pranje veša u Crnoj Gori sada 134,8 g; u prosjeku EU 143,4 g).
  - **Država koja kasni** nije greška: polje `zastarjelo` je preimenovano u `kasni`, uz tekst „ENTSO-E za ovu državu objavljuje podatke sa zakašnjenjem." Na stranici (dio B i C) piše „Posljednji potpuni podaci: juče u 23:00" po lokalnom vremenu države (svaka vrijednost na mapi sada ima i `vremenska_zona`).
  - **Sjutrašnja prognoza:** dok ENTSO-E ne objavi prognozu vjetra i sunca za sjutra, `/api/moj-dan` vraća `ima_prognozu_za_sjutra=false` i tekst „Prognoza za sjutra stiže popodne."
  - **`/api/sada/stanje`:** polje `radi` je preimenovano u `u_toku` (osvježavanje upravo traje), a dodato je `uspjesno` (posljednji završeni pokušaj je uspio).
  - **Osvježavanje:** najviše 5 istovremenih upita ka ENTSO-E (bilo 20), pauza između ponovnih pokušaja 2 s pa 4 s, i **prekidač**: ako prvih 6 upita zaredom padne na privremenoj grešci (HTTP 599/5xx/429, mrežna greška), a nijedan ne uspije, preostali upiti se otkazuju i pokušava se ponovo za 10 minuta. Izvještaj u tabeli `osvjezavanja` je skraćen (prvih 5 grešaka i broj ostalih).
  - **`pokreni.py`:** prije pokretanja provjerava da li su instalirani svi paketi iz `backend/requirements.txt`; ako nisu, ispiše da treba aktivirati `.venv` ili pokrenuti `pip install -r backend\requirements.txt` (isto objašnjeno u README-u). Ako se backend ili frontend ugasi, to jasno ispiše.
- Glavni fajlovi: `backend/app/servisi/struja.py` (`dnevni_profil`, `procijeni_sate`, `zeleni_sati`, `mala_razlika`), `backend/app/api/moj_dan.py`, `backend/app/api/sada.py`, `backend/app/api/sheme.py`, `backend/app/citanje_zivih.py` (`kasni`), `backend/app/osvjezavanje.py` (`treba_osvjeziti`, `u_toku`, prekidač), `backend/app/preuzimanje/entsoe.py` (`PrivremenaGreska`), `pokreni.py`, `README.md`; testovi `test_struja.py`, `test_procjena_stvarni_podaci.py` (sa snimkom stvarnih podataka u `backend/testovi/podaci/`), `test_osvjezavanje.py` (ukupno 170 testova, svi prolaze).
- Endpointi: isti kao u dijelu A; izmijenjena polja: `kasni`, `napomena_kasnjenja`, `granica_kasnjenja_h`, `vremenska_zona` (mapa), `ima_prognozu_za_sjutra`, `napomena_sjutra`, `prosjek_eu`, `mala_razlika`, `napomena_razlike`, `co2_prosjek_eu_g`, `metoda` i `izmjereno` po satu (Moj dan), `u_toku` i `uspjesno` (stanje).
- Odluke i zašto:
  - Uslov za osvježavanje pri zahtjevu (stariji od 1 h) se gleda po vremenu **posljednjeg uspješnog preuzimanja**, ne po posljednjem izmjerenom satu; tako je bilo i u dijelu A, sada je izdvojeno u funkciju `treba_osvjeziti` i testirano. Zato Crna Gora, koja kasni ~15 h, ne pokreće osvježavanje pri svakom zahtjevu.
  - Profil se računa ponderisano proizvodnjom: MW istog izvora se saberu za svih 7 dana u tom satu, pa se iz zbira računa intenzitet (Σ emisija / Σ proizvodnja), isto kao za jedan sat.
  - Lokalni sat bez izmjerenih podataka uzima prosjek svih sati.
  - Za sjutra: država sa prognozom vjetra i sunca dobija procjenu tek kad prognoza stigne; država bez te prognoze (Kosovo, Moldavija) dobija procjenu iz profila i za sjutra.
  - Intenzitet „sada" za utičnicu ostaje izmjeren kad država ne kasni (kao u dijelu A); kad kasni, uzima se procjena za tekući sat (označena kao procjena).
  - Prosjek EU za poređenje u utičnici je isti kao na mapi: posljednji sat sa podacima bar 20 članica, ponderisan proizvodnjom (Σ emisija / Σ proizvodnja). Država koja kasni za taj sat nema podatak, pa ne ulazi u prosjek (test `test_prosjek_eu_ne_ukljucuje_drzave_bez_podatka_za_taj_sat`).
  - Prekidač poslije 6 grešaka zaredom: tolika serija grešaka na početku znači da ENTSO-E ne radi, pa nema smisla slati još ~100 upita po 3 puta.
  - Testovi na stvarnim podacima koriste snimak iz baze (8. 12. 2026), jer lokalna baza nije u repozitorijumu, a testovi moraju raditi na svakom računaru.
- Provjera na stvarnim podacima (8. 12. 2026):
  - Crna Gora, prosjek po lokalnom satu za 7 dana: noću (1–5 h) ~410–420 g/kWh, 16–20 h ~210 g/kWh. Nova procjena: zeleni sati 15–21 h; najprljavije 2–5 h (~500 g/kWh).
  - Njemačka: zeleni sati 1–7 h, kad je prognoza vjetra najveća (~60 % potrošnje); procjena i udio vjetra i sunca imaju korelaciju < −0,95.
  - **Tačnost procjene** (procjena za posljednjih 36 h iz profila prethodnih dana i prognoze, poređena sa izmjerenim): medijana greške po državi 7,7 %; ispod 5 % za CZE, NLD, SVK, BEL, NOR, CHE, ROU, ITA, BGR, MDA; najveća odstupanja LTU 62 %, AUT 43 %, PRT 31 %, SWE 30 %, GRC 26 %, ALB 23 %. Velika odstupanja su kod država sa velikim uvozom/izvozom ili pumpanjem (udio vjetra i sunca se dijeli sa potrošnjom, a ne sa proizvodnjom) i kod država sa niskim intenzitetom, gdje mala razlika u gramima daje veliki procenat.
  - ENTSO-E od ~14:05 UTC ne radi: svaki upit (i bez tokena) vraća HTTP 599 `connectTimeout` posle ~5 s, i kad se šalje jedan po jedan. Dakle greške iz osvježavanja u 14:08 nisu bile zbog broja paralelnih upita, već zbog prekida na strani ENTSO-E. Mjerenje sa 5 niti treba ponoviti kad ENTSO-E proradi.
- Ograničenja i poznati problemi:
  - Procjena ne zna za neplanirane promjene (ispad elektrane, drugačiji rad hidroelektrana nego prethodnih 7 dana) ni za uvoz/izvoz.
  - Razlika od 5 % između sati je manja od tipične greške procjene (medijana 7,7 %), pa i „ušteda" od nekoliko procenata treba da se čita kao gruba procjena.
  - Sa 5 niti i ~20 s po upitu, osvježavanje svakog sata (35 upita proizvodnje + prognoze kad treba) može trajati duže od 2 minuta; izmjeriti kad ENTSO-E proradi.
- Za odbranu (2–3 stvari):
  - **Zašto je u Crnoj Gori struja čistija uveče nego noću?** Lignit (TE Pljevlja, ~200 MW) radi stalno, a akumulacione hidroelektrane (Piva, Perućica) se uključuju u vršnim satima, kad je potrošnja i cijena najveća (popodne i uveče). Noću je potrošnja mala, pa hidro stoji (čuva vodu), i skoro sva proizvodnja je iz lignita.
  - Zašto zeleni sati po intenzitetu, a ne po udjelu vjetra i sunca (hidro i nuklearna su takođe čisti; udio vjetra i sunca ne govori ništa o tome da li radi ugalj).
  - Šta je prekidač i zašto ne šaljemo 117 upita kad servis ne radi.

## Režim „Sada" na mapi (korak 5, dio B) – urađeno (2026-12-08)
- Šta radi:
  - Iznad mape je prekidač **Godišnje / Sada** (isti stil kao izbor pokazatelja). Izbor se pamti u adresi (`?rezim=sada`), pa se link može poslati.
  - U režimu „Sada" tri pokazatelja: **OIE u struji** (udio obnovljivih u proizvodnji), **Intenzitet struje** (g CO₂/kWh) i **Vazduh**. Struja se boji istom logikom kao godišnji podaci (mnogo bolje – bolje – blizu prosjeka – lošije – mnogo lošije u odnosu na prosjek EU); država bez podataka je siva sa „nema podatka".
  - **Vazduh:** države su neutralno sive, a na glavnom gradu je kružić u boji kategorije evropskog indeksa kvaliteta vazduha (EEA: dobar, prihvatljiv, umjeren, loš, veoma loš, izuzetno loš). Tooltip: grad, kategorija, indeks i PM2.5.
  - **Panel države u režimu „Sada":** velika brojka, poređenje sa prosjekom EU, udio OIE, proizvodnja po izvorima (trake, obnovljivi označeni „OIE"), grafik po satu za posljednjih 7 dana, izvor i vrijeme preuzimanja; dole „Ostalo uživo" (vrijednosti druga dva pokazatelja, klik prebacuje pokazatelj). Za vazduh: indeks, kategorija, PM2.5, PM10 i oznaka **„Procjena"** (model CAMS, ~11 km, ne mjerenje stanice).
  - **Država koja kasni** (npr. Crna Gora, Albanija): nije greška nego informacija „Posljednji potpuni podaci: **juče u 23:00**. ENTSO-E za ovu državu objavljuje podatke sa zakašnjenjem." Na mapi je obojena po posljednjim potpunim podacima, a tooltip to kaže.
  - **Vremena:** u panelu i tooltipu po lokalnom vremenu države; u opisu ispod mape (prosjek EU za cijelu Evropu) po srednjoevropskom vremenu, što je tamo i napisano.
  - Ispod mape: prosjek EU (broj članica, ponderisan proizvodnjom), izvor, vrijeme ažuriranja i „Prikaži kao tabelu" (rang država za struju, odnosno tabela gradova za vazduh).
  - Stranica ponovo učitava žive podatke iz backenda svakih 10 minuta (backend ih čita iz baze, ne zove ENTSO-E).
  - **Popravljen skrol stranice zbog podnožja:** stranica sa mapom sada tačno popunjava ekran (mapa se rasteže između zaglavlja i zbijenog podnožja); provjereno: visina stranice = visina prozora.
  - U podnožju su dodati izvori ENTSO-E i Open-Meteo / CAMS.
- Glavni fajlovi: `frontend/src/stranice/StranicaMapa.jsx`, `frontend/src/komponente/PanelSada.jsx`, `GrafikSata.jsx`, `TabelaSada.jsx`, `Legenda.jsx` (`LegendaSada`, `OpisSada`), `Mapa.jsx` (kružići), `frontend/src/bojenjeMape.js` (`bojenjeSada`, `bojenjeVazduha`), `frontend/src/formati.js` (vremena po zoni: `satMinut`, `kadaJe`, `nazivDana`, `oznakaDana`), `frontend/src/tekstovi.js`, `index.css` (boje `--aqi-1…6`), `App.css`.
- Endpointi: koristi postojeće `GET /api/sada/mapa`, `GET /api/sada/drzava/{iso3}` (bez izmjena backenda).
- Odluke i zašto:
  - Za vazduh se ne boji cijela država, nego samo kružić na glavnom gradu: vrijednost iz modela važi za jednu tačku (~11 km), a ne za cijelu državu. Bojenje cijele države bi navodilo na pogrešan zaključak.
  - Boje kategorija vazduha su zvanične boje EEA (iste u obje teme, da se poklapaju sa evropskim indeksom); kružić ima tamnu ivicu da se svijetle boje (tirkizna, žuta) vide na svijetloj podlozi.
  - Pokazatelj koji se prvi prikaže u režimu „Sada" je intenzitet struje, jer je to glavna brojka „koliko je struja čista sada".
  - Država koja kasni je obojena po posljednjim potpunim podacima (uz napomenu), umjesto da bude siva: podatak postoji, samo je stariji. Prosjek EU se i dalje računa samo od država koje imaju podatak za taj sat.
  - Indeks vazduha se prikazuje kao cijeli broj (decimale modela nemaju smisla za čitaoca).
  - Na osi grafika su samo dani („sri 2."), a u tooltipu puno vrijeme; na uskom ekranu Chart.js sam preskače oznake koje se ne stanu. Skraćenice dana su napisane ručno, jer pregledač za naš jezik daje ekavsko „sre".
  - Skrol stranice je popravljen rasporedom (flex) umjesto računanja visine u pikselima: radi bez obzira na visinu podnožja.
- Provjera u pregledaču (Chrome, 8. 12. 2026): svijetla i tamna tema; sva tri pokazatelja; Crna Gora i Albanija (kasne), Danska (nema podataka o struji, vazduh ima), Kosovo u godišnjem režimu; uski ekran 375 px (prozor pregledača se nije mogao suziti, pa je stranica provjerena u okviru te širine): nema bočnog skrola, dugmad se prelamaju, panel ide ispod mape; konzola bez grešaka.
- Ograničenja i poznati problemi:
  - Vazduh je samo za glavni grad (procjena modela), ne za cijelu državu; izbor grada dolazi u „Moj dan" (dio C).
  - ENTSO-E od ~14:05 UTC i dalje ne odgovara (HTTP 599). Prekidač je pri osvježavanju u 14:34 UTC otkazao 106 od 117 upita posle 11 grešaka (trajanje 63 s umjesto nekoliko minuta); mapa prikazuje posljednje preuzete podatke i vrijeme ažuriranja. Mjerenje sa 5 niti tek kad ENTSO-E proradi.
  - JS paket frontenda je ~650 kB (upozorenje Vite-a); podjela po stranicama je u koraku 9.
- Za odbranu (2–3 stvari):
  - Zašto je vazduh prikazan kružićem na glavnom gradu, a struja bojom cijele države?
  - Zašto je Crna Gora obojena iako kasni, i zašto ipak ne ulazi u prosjek EU za posljednji sat?
  - Odakle frontend dobija podatke kad korisnik otvori režim „Sada" (baza ili ENTSO-E) i koliko često se oni mijenjaju?

## Stranica „Moj dan" (korak 5, dio C) – urađeno (2026-12-08)
- Dokle se stiglo:
  - [x] Korak 1: lokalna podešavanja (`lokalno.js`), izbor države i grada, „Obriši moje podatke"
  - [x] Korak 2: blok „Struja" i „Tvoja utičnica"
  - [x] Korak 3: blok „Vazduh"
  - [x] Korak 4: završna provjera u pregledaču
- Šta radi (korak 1):
  - Stranica `/moj-dan` (više nije „uskoro"): izbor države (samo države sa gradom na listi, abecedno) i grada (samo gradovi te države iz `/api/gradovi`; glavni grad prvi). Podrazumijevano Crna Gora / Podgorica; pri promjeni države bira se njen glavni grad.
  - Izbor se pamti u pregledaču. **`frontend/src/lib/lokalno.js` je jedini modul koji čita i piše `localStorage`**: jedan ključ sa verzijom `ze_v1` (JSON `{drzava, grad}`; kasnije i zagonetka), sve u `try/catch`, provjera vrijednosti. Oštećen JSON, nepoznata država ili grad iz druge države → podrazumijevano (provjereno u pregledaču).
  - Dugme **„Obriši moje podatke"** briše sve što aplikacija čuva u pregledaču (mjesto i temu) i vraća Crnu Goru / Podgoricu, bez iskačućeg prozora; ispod piše šta je obrisano.
  - Stranica ponovo učitava `/api/moj-dan` svakih 10 minuta.
- Glavni fajlovi: `frontend/src/lib/lokalno.js`, `frontend/src/stranice/StranicaMojDan.jsx`, `frontend/src/tema.js`, `frontend/src/App.jsx`, `frontend/src/App.css`.
- Odluke i zašto:
  - Tema se sada takođe čita i piše preko `lokalno.js`, ali pod svojim ključem `tema`: mala skripta u `index.html` mora da je pročita prije učitavanja aplikacije (da nema bljeska svijetle teme), a ta skripta ne može da uveze modul. To je jedino drugo mjesto koje čita `localStorage` (samo čitanje).
  - „Obriši moje podatke" briše i temu, jer je i to podatak koji aplikacija čuva o korisniku; posle brisanja tema prati podešavanje sistema.
  - Bez potvrde u iskačućem prozoru: brisanje je bezopasno (samo izbor grada i tema) i lako se ponovo izabere.
- Šta radi (korak 2):
  - **Blok „Struja"** (nivo države): ugljenični intenzitet posljednjeg izmjerenog sata sa vremenom; kad država kasni, procjena za tekući sat (oznaka „procjena") i „Posljednji potpuni podaci: juče u 23:00 …". Poređenje sa prosjekom EU (✓/✗), udio OIE i udio OIE u EU.
  - Istaknuto: **„Najčistija struja: 15–21 h · Najprljavija: 00–06 h (oko duplo više CO₂ po kWh)"** za izabrani dan; odnos je prosjek najprljavijih / prosjek zelenih sati, opisan riječima („skoro duplo više", „oko 2,3 puta više", „27 % više"). Vidi se i kad korisnik otvori stranicu usred zelenih sati.
  - Grafik po satu (stubići) za danas, a „Danas / Sjutra" kad stigne sjutrašnja prognoza; zeleni sati u boji akcenta, najprljaviji narandžasto, prošli sati blijeđi, tekući sat sa ivicom; tooltip sa izmjerenom vrijednošću za prošle sate. Ispod: „Prognoza za sjutra stiže popodne." (dok ne stigne), oznaka „procjena" + tekst pretpostavke iz API-ja, izvor i vrijeme preuzimanja.
  - Država bez podataka (npr. Danska): poruka iz API-ja umjesto grafika + „Blok ‚Vazduh' za izabrani grad i dalje radi".
  - **„Tvoja utičnica"**: padajući meni sa 6 uređaja; CO₂ sada, u najzelenijem satu („u 17 h" ili „sjutra u 03 h"), u najprljavijem satu današnjeg dana i u prosjeku EU, kao trake; poruka: „Ako sačekaš do 17 h, uštedićeš X g CO₂", ili „Danas nema velike razlike između sati" (razlika < 5 %), ili „Sada je zeleni sat …"; izvor potrošnje uređaja sa linkom.
  - Backend: dodati **najprljaviji sati** (simetrično zelenim: među 25 % najviših tog dana i iznad dnevnog prosjeka; `prljavi_intervali`, `prljavi` po satu), `najprljaviji_sat` (cijeli današnji dan) i `co2_najprljaviji_g` po uređaju; test na stvarnim podacima: u Crnoj Gori su najprljaviji sati noću (0–6 h), oko 1,7–2,5 puta prljaviji od zelenih.
  - Zajednički dijelovi prikaza uživo (poređenje sa EU, velika brojka, napomena o kašnjenju) izdvojeni u `komponente/Uzivo.jsx` (koriste ih panel na mapi i „Moj dan").
- Odluke (korak 2):
  - **Utičnica „sada" je procjena za tekući sat** (ranije: izmjereni sat kad država ne kasni). Izmjereni sat je često star nekoliko sati, a procjena može imati stalno odstupanje; poređenje izmjerenog „sada" sa procijenjenim najzelenijim satom je za Srbiju davalo „sada 216 g, najzeleniji 271 g" i poruku da je sada najbolje. Sada se porede iste stvari. Velika brojka u bloku „Struja" i dalje je izmjereni sat (sa vremenom).
  - Najprljaviji sat za utičnicu je iz cijelog današnjeg dana (i prošli sati), da se vidi raspon dana; najzeleniji je od sada nadalje (to je ono što korisnik još može da iskoristi).
  - Kad je tekući sat zeleni i razlika do najzelenijeg je ispod 5 %, piše „Sada je zeleni sat: dobro vrijeme za uključivanje; čekanjem se ne bi mnogo uštedjelo", a ne „Danas nema velike razlike između sati", jer bi to bilo u suprotnosti sa istaknutim „Najprljavija: … (oko duplo više)" odmah pored. „Danas nema velike razlike…" ostaje kad tekući sat nije zelen.
  - Tekući sat se određuje iz odgovora servera (prvi sat koji nije prošao), ne iz sata na uređaju korisnika.
  - Prosjek EU u utičnici je plava traka (neutralno), da ne izgleda kao „loše".
- Šta radi (korak 3):
  - **Blok „Vazduh"** za izabrani grad: evropski indeks kvaliteta vazduha za tekući sat (cijeli broj), kategorija sa zvaničnom bojom EEA, PM2.5 i PM10; oznaka „procjena" i tekst „Procjena modela (CAMS, ~11 km), ne mjerenje stanice; lokalno zagađenje, npr. od grijanja, može biti potcijenjeno."
  - Savjet EEA posebno za opštu populaciju i za osjetljive grupe, sa objašnjenjem ko su osjetljive grupe (po EEA) i izvorom „Preporuke: Evropska agencija za životnu sredinu (EEA), prevod naš. Opšta smjernica, ne medicinski savjet." sa linkom ka EEA (link se čita iz izvora u `data/aqi_savjeti.csv`).
  - „Najbolji vazduh danas: 16–17 h (indeks oko 29)" i grafik indeksa po satu za danas (stubići u boji kategorije, prošli sati blijeđi, tekući sa ivicom, tooltip sa kategorijom i PM2.5); legenda kategorija; izvor i vrijeme preuzimanja.
- Glavni fajlovi (korak 3): `frontend/src/komponente/MojDanVazduh.jsx` (`BlokVazduh`), `GrafikDana.jsx` (isti grafik kao za struju), `App.css`.
- Odluke (korak 3):
  - Grafik vazduha prikazuje samo današnji dan (kao i „najbolji vazduh danas"); prognoza za sjutra postoji u API-ju, ali bi grafik od 48 sati u uskoj kartici bio nečitljiv.
  - Prošli i tekući sat se određuju po vremenu iz podataka (`sada.vrijeme`), ne po satu na uređaju.
- ~~Otvoreno pitanje za tim (korak 2)~~ **riješeno:** procjena za Srbiju je preko dana precjenjivala ~25 % (npr. 9 h: procjena 495, izmjereno 361 g/kWh), jer je hidroelektrana bilo više nego prosječno u prethodnih 7 dana. Tim je odlučio da se uvede usklađivanje, vidi „Usklađivanje procjene struje" ispod.
- Popravka usput: test prekidača (`test_kad_entsoe_ne_odgovara_preostali_upiti_se_otkazuju`) je povremeno padao (12 upita umjesto najviše 11): greške su se brojale u glavnoj niti, pa su slobodne niti stizale da pošalju nove upite. Brojanje je premješteno u same niti (pod bravom), pa se prekidač uključi odmah posle 6. greške; test prolazi 25/25 puta sa strožom granicom (najviše 10 upita).
- Šta radi (korak 4):
  - Red „Nove vijesti za [državu] →" postoji, ali je sakriven (konstanta `VIJESTI_SPREMNE = false` u `StranicaMojDan.jsx`); uključuje se kad budu gotove vijesti (korak 6).
  - Sva vremena na stranici su po lokalnom vremenu izabrane države (iz `vremenska_zona`), uz svaki podatak izvor i vrijeme preuzimanja.
- Endpointi: `GET /api/moj-dan?drzava=&grad=`, `GET /api/gradovi`, `GET /api/drzave`. Novo u `/api/moj-dan`: `prljavi_intervali`, `najprljaviji_sat`, `prljavi` po satu, `co2_najprljaviji_g` po uređaju; `intenzitet_sada` je sada procjena za tekući sat.
- Provjera u pregledaču (Chrome, 8. 12. 2026): Crna Gora / Pljevlja, Srbija / Beograd, Danska (bez struje, vazduh radi), Kosovo (samo profil, „Danas/Sjutra"), Njemačka; svih 6 uređaja; obje teme; uski prikaz 375 px (u okviru te širine, jer se prozor pregledača nije mogao suziti, a DevTools režim uređaja nije dostupan iz ekstenzije): blokovi jedan ispod drugog, bez bočnog skrola; konzola bez grešaka; `localStorage`: oštećen JSON, nepoznata država i grad iz druge države → podrazumijevano.
- Ograničenja i poznati problemi:
  - Struja je na nivou cijele države (ENTSO-E), vazduh na nivou grada (model CAMS); vazduh je procjena modela i lokalno zagađenje od grijanja (npr. Pljevlja zimi) može biti potcijenjeno.
  - Procjena budućih sati može imati stalno odstupanje u danu (Srbija 8. 12.: ~25 % iznad izmjerenog); smanjeno usklađivanjem, vidi „Usklađivanje procjene struje" ispod.
  - ENTSO-E od ~14:05 UTC ne odgovara, pa su podaci o struji iz posljednjeg uspješnog preuzimanja (13:45 UTC); stranica to pokazuje vremenom preuzimanja.
  - Izbor uređaja u utičnici se ne pamti (pamti se samo država i grad).
  - Pri razvoju: kad se backend fajl izmijeni dok traje osvježavanje sa ENTSO-E (koji ne odgovara), automatsko ponovno pokretanje (`--reload`) jednom je zastalo, a jednom se ugasilo; tada pomaže ponovno `python pokreni.py`. Na hostingu nema `--reload`.
- Za odbranu (2–3 stvari):
  - Zašto je u Crnoj Gori struja čistija uveče nego noću? (Termoelektrana Pljevlja na lignit radi stalno, ~200 MW, a hidroelektrane (Perućica, Piva) rade najviše u vršnim satima popodne i uveče, kad je potrošnja i cijena najveća. Noću je udio lignita u proizvodnji najveći, pa je CO₂ po kWh skoro duplo veći.)
  - Zašto utičnica za „sada" koristi procjenu, a ne izmjereni sat, i zašto se najprljaviji sat traži u cijelom današnjem danu, a najzeleniji samo od sada nadalje?
  - Gdje aplikacija čuva izabrani grad, šta tačno briše „Obriši moje podatke" i zašto nam za to nije trebao nalog ni baza?

## Usklađivanje procjene struje sa izmjerenim satima – urađeno (2026-12-08)
- Šta radi: procjena intenziteta po satu (grafik, „sada" u utičnici, najzeleniji i najprljaviji sat, grami CO₂) množi se **faktorom usklađivanja**, da bude bliža onome što je stvarno izmjereno danas.
  - Faktor = prosjek (izmjereno ÷ procijenjeno) za **posljednjih do 6 potpunih izmjerenih sati**, gdje je „procijenjeno" ono što bi naša metoda (dnevni ritam 7 dana + prognoza vjetra i sunca) dala za te iste sate.
  - Faktor je ograničen na **0,7–1,3**, da jedan neobičan sat ne iskrivi sve.
  - Ako je posljednji potpuni sat **stariji od 12 h** (npr. Crna Gora, gdje ENTSO-E unaprijed šalje nule pa je posljednji potpuni sat od prethodne večeri), **nema usklađivanja** (faktor 1): ti sati su iz drugog dijela dana. Sati stariji od 12 h se ne koriste ni kad postoji noviji.
  - Uz grafik, u tekstu pretpostavke piše: „… Usklađeno sa posljednjim izmjerenim satima." (samo kad je usklađivanje primijenjeno).
- Primjer (Srbija, 8. 12. 2026, 16:34 UTC): faktor 0,85. Za posljednjih 6 sati prosječna greška procjene pala je sa ~77 na ~31 g/kWh (npr. 14 h UTC: izmjereno 344, procjena 502, usklađeno 426). Njemačka 0,93, Poljska 0,96, Francuska 1,10; Crna Gora bez usklađivanja.
- Glavni fajlovi: `backend/app/servisi/struja.py` (`faktor_uskladjivanja`, `uskladi`, konstante `SATI_ZA_USKLADJIVANJE`, `NAJSTARIJI_ZA_USKLADJIVANJE`, `FAKTOR_NAJMANJE`, `FAKTOR_NAJVISE`), `backend/app/api/moj_dan.py`, `backend/app/api/sheme.py`, testovi `testovi/test_struja.py`, `testovi/test_procjena_stvarni_podaci.py`, novi snimak stvarnih podataka `testovi/podaci/struja_SRB_2026-12-08.json` (iz lokalne baze, ENTSO-E).
- Endpointi: `GET /api/moj-dan`: novo polje `struja.faktor_uskladjivanja` (null = bez usklađivanja); `intenzitet` po satu, `intenzitet_sada`, `najzeleniji_sat`, `najprljaviji_sat` i grami u utičnici su usklađeni; `izmjereno` po satu ostaje kako je izmjereno.
- Odluke i zašto:
  - **Množenje, a ne sabiranje razlike**: množenje pozitivnim brojem ne mijenja redosljed sati, pa **zeleni i najprljaviji sati ostaju isti**, kao i odnos „najprljavija je skoro duplo više"; mijenjaju se samo grami. Zeleni i najprljaviji sati se svejedno biraju iz neusklađene procjene, da ni zaokruživanje ne može ništa da promijeni.
  - Prosjek odnosa iz više sati (do 6), a ne samo posljednji sat, jer pojedinačan sat može biti neobičan; granice 0,7–1,3 iz istog razloga.
  - Granica od 12 h: usklađivanje ima smisla samo ako su izmjereni sati iz istog dijela dana kao procjena; stari sati (npr. noćni) imaju drugačiji miks.
  - Faktor važi za cijeli prikazani period (i za sjutra, ako ima procjenu); to je pretpostavka da odstupanje potraje, pa se prikazuje uz oznaku „procjena".
- Testovi: faktor je prosjek posljednjih 6 sati; granice 0,7 i 1,3 (i jedan neobičan sat); bez usklađivanja kad je posljednji sat stariji od 12 h ili nema podataka; usklađivanje ne mijenja zelene ni prljave sate; na stvarnim podacima: Crna Gora bez usklađivanja, Srbija sa faktorom ispod 0,95 i procjenom bližom izmjerenom (i za posljednji sat), zeleni i prljavi sati u Srbiji isti. Ukupno 179 testova prolazi.
- Ograničenja i poznati problemi: faktor je isti za sve sate, a stvarno odstupanje se tokom dana mijenja (npr. hidroelektrane se uključe samo uveče); za države koje kasne više od 12 h (Crna Gora) procjena ostaje neusklađena.
- Za odbranu (2–3 stvari):
  - Zašto usklađivanje ne mijenja koji su sati zeleni? (Svaki sat se množi istim pozitivnim brojem, pa redosljed sati i odnos najprljavijih prema zelenim ostaju isti; mijenjaju se samo grami.)
  - Zašto je faktor ograničen na 0,7–1,3 i zašto se ne usklađuje kad je posljednji izmjereni sat stariji od 12 h?
  - Kako se računa „procijenjeno" za sate koji su već izmjereni? (Istom metodom kao za buduće sate: dnevni ritam iz 7 dana + prognoza vjetra i sunca za taj sat.)

## Provjera dijela C prije hostinga – urađeno (2026-12-08)
- Provjereno u kodu i u pregledaču (Srbija / Beograd):
  - Blok „Vazduh": oznaka „procjena" i „Procjena modela (CAMS, ~11 km), ne mjerenje stanice; lokalno zagađenje, npr. od grijanja, može biti potcijenjeno." – bilo urađeno.
  - „Prognoza za sjutra stiže popodne." ispod grafika struje kad sjutrašnja prognoza još nije stigla – bilo urađeno.
  - Sva vremena na stranici su po lokalnom vremenu države (`formati.js` formatira sa `timeZone` države iz API-ja) – bilo urađeno.
- Dopunjeno: **prosjek EU nije imao vrijeme**. Prosjek EU je za posljednji sat za koji podatke ima bar 20 članica, pa može biti sat-dva stariji od podatka za državu. Sada ispod poređenja piše „Prosjek EU: danas 14:00–15:00, izmjereno (20 od 27 članica sa podacima za taj sat, ponderisano proizvodnjom)", a u utičnici red „U prosjeku EU" ima oznaku sata (npr. „14–15 h") umjesto netačnog „sada".
- Glavni fajlovi: `frontend/src/komponente/MojDanStruja.jsx`.
- Za odbranu: zašto prosjek EU može biti iz ranijeg sata nego podatak za izabranu državu?

## Hosting sa podacima uživo – urađeno (2026-12-08)
- Šta radi: backend na Renderu (besplatni plan) čita i osvježava žive podatke u Neon bazi; frontend prikazuje mapu „Sada" i „Moj dan" sa hostinga.
- Koraci:
  1. Render (`zelena-evropa-api` → Environment): `ENTSOE_TOKEN` i `OSVJEZI_KLJUC` su već postojali (provjerio tim); `DATABASE_URL` i `FRONTEND_URL` iz probnog deploy-a. `OSVJEZAVANJE_U_POZADINI` nije potrebna (podrazumijevano „da").
  2. Neon: skripta `backend/skripte/prenesi_zive_na_neon.py` (sa računara tima, direktna Neon adresa) pravi tabele, dodaje i proširuje kolone, upisuje ručne tabele iz `data/` i provjerava da svaka kolona iz modela postoji.
  3. Ista skripta prenosi žive podatke iz lokalne baze za posljednjih 7 dana: 56.084 sata proizvodnje (35 država), 7.055 sati prognoza, vazduh za 67 gradova, stanje osvježavanja. Server na Renderu posle toga samo dopunjava sate koji fale.
  4. Push na `main` (16:57 UTC); Render je završio deploy za ~1 minut.
- Greška nađena usput (samo na hostingu): kolona `ciljevi.vrsta_cilja` je bila `VARCHAR(20)`, a vrijednost `nacionalni_doprinos_NECP` ima 24 znaka. SQLite ne provjerava dužinu teksta, Postgres provjerava, pa je server na Renderu od commit-a sa NECP ciljevima pri pokretanju padao na upisu ciljeva (greška se samo logovala) i sajt je imao 10 starih ciljeva umjesto 37. Popravka: šire kolone u modelu (`vrsta_cilja` 32, `izvor` 512), `prosiri_tekstualne_kolone()` u `napravi_tabele()` (na Postgres-u proširi užu kolonu), test `testovi/test_duzine_kolona.py` (svaka vrijednost iz `data/` staje u svoju kolonu).
- Dodato: „Moj dan" posle 4 s čekanja prikazuje „Server se pokreće, prvo učitavanje može trajati do jednog minuta…" (kao mapa), jer prvi posjetilac može ući direktno na tu stranicu.
- Provjera na hostingu (Chrome, 8. 12. 2026, 16:58–17:06 UTC):
  - mapa „Godišnje" (CO₂ po stanovniku, „Put do 2030" sa NECP ciljevima) i „Sada": OIE u struji, intenzitet struje, vazduh (kružići) – radi;
  - panel za Crnu Goru u oba režima (godišnji: brojka, rang, trend; uživo: proizvodnja po izvorima, grafik 7 dana) – radi;
  - „Moj dan": Crna Gora / Pljevlja (bez usklađivanja, „Posljednji potpuni podaci: juče u 23:00") i Srbija / Beograd (sa „Usklađeno sa posljednjim izmjerenim satima.") – radi;
  - svijetla i tamna tema – radi; konzola bez grešaka i upozorenja;
  - `/api/sada/stanje`: prvo osvježavanje na Renderu uspjelo – vazduh 3 s; struja 117 upita, 0 grešaka, 396 s, novi podaci za 35 država (bez podataka: DNK, GBR, MLT, UKR, kao i lokalno). Posle toga stranica pokazuje „Preuzeto danas u 17:58" i sjutrašnju prognozu.
- Ograničenja i poznati problemi:
  - Besplatni plan: backend spava posle 15 minuta bez posjeta; prvo buđenje ~30–60 s; sati dok spava stižu tek pri sljedećem buđenju (dopuna od posljednjeg sačuvanog sata). Za predaju preći na Starter.
  - Osvježavanje struje na Renderu traje ~6,5 min (lokalno ~4,5 min), duže od cilja „ispod ~2 minuta", jer ENTSO-E na pojedinačan upit odgovara i do 20 s. Ne smeta korisniku (radi u pozadini), ali ako server zaspi usred osvježavanja, dopuna se nastavlja pri sljedećem buđenju.
  - Ako lokalna baza nije svježa kad se pokrene prenos, na Neonu ostaje rupa koju Render sam dopuni (najviše 7 dana unazad).
- Za odbranu (2–3 stvari):
  - Zašto je predugačka vrijednost prošla na SQLite-u, a pala na Postgres-u, i kako test sada to hvata prije deploy-a?
  - Zašto 7 dana prenosimo sa našeg računara, a ne preuzima ih server na Renderu?
  - Šta vidi prvi posjetilac kad besplatni server spava i šta se dešava ako ENTSO-E ne radi?

## Dopuna struje: Velika Britanija (NESO), razlozi bez podataka, Eurostat i UK – urađeno (2026-12-08)
- Šta radi:
  - **Velika Britanija** ima struju uživo iz **NESO Carbon Intensity API** (bez ključa, CC BY 4.0): stvarni miks proizvodnje po gorivu (`/generation`) i prognoza miksa za 48 h (`/regional/intensity`, region 18 „GB"). Podaci su po pola sata i svode se na sat (sat se prihvata tek kad stignu obje polovine). Gorivo se prevodi u ENTSO-E šifru, pa intenzitet, udio OIE, potpuni sati, zeleni i najprljaviji sati idu istim kodom kao za ostale države; intenzitet računamo **našim IPCC faktorima i bez uvoza** (NESO-ov intenzitet se ne koristi), da bude uporediv. Na mapi, u panelu i na „Moj dan": izvor „NESO Carbon Intensity API (CC BY 4.0)" i napomena „Velika Britanija, bez Sjeverne Irske".
  - **Danska, Malta, Ukrajina, Island**: umjesto praznog polja piše zašto nema podataka (panel „Sada", „Moj dan", tabela ispod mape i tooltip na mapi).
  - **Godišnji panel, UK i Eurostat** (udio OIE u bruto potrošnji, otpad, reciklaža): „Eurostat ne objavljuje podatke za UK od 2020".
- Šta je provjereno prije izmjena:
  - Danska: ENTSO-E (A75) nema proizvodnju od **4. 11. 2026. u 07:00 UTC**, ni za cijelu Dansku ni za zone DK1 (`10YDK-1--------W`) i DK2 (`10YDK-2--------M`); ranije (npr. 1. 6. 2026) obje zone imaju sve izvore. Sabiranje zona zato sada ne bi ništa donijelo, pa Danska ne ulazi u prosjek EU. Prognoze potrošnje i vjetra/sunca za Dansku stižu.
  - Malta: ENTSO-E nema proizvodnju ni za jednu provjerenu godinu (2021, 2023, 2025, 2026). Ukrajina: ima podatke za januar 2022, posle toga nema. Velika Britanija: na ENTSO-E samo do 2021. Island nema EIC kod.
  - Eurostat: u tabelama `nrg_ind_ren`, `env_wasmun` i `cei_wm011` nema nijednog reda za UK (ni za godine prije 2020), pa naš uvoz tu nije kriv.
- Glavni fajlovi: `backend/app/preuzimanje/neso.py` (novo), `backend/app/osvjezavanje.py` (`_osvjezi_neso`, ENTSO-E samo za `izvor_struje = entsoe`), `backend/app/servisi/struja.py` (metoda `MIKS`), `backend/app/api/sada.py` (`izvor_struje`, `napomena_struje`, razlozi), `backend/app/api/moj_dan.py`, `backend/app/api/drzave.py` (`napomena_bez_podatka`), `backend/app/referentni_podaci.py` (`dodaj_nove_kolone`), `backend/app/modeli.py`, `data/drzave.csv` (kolone `izvor_struje`, `razlog_bez_struje`), frontend: `PanelSada.jsx`, `PanelDrzave.jsx`, `TabelaSada.jsx`, `MojDanStruja.jsx`, `bojenjeMape.js`.
- Endpointi (izmjene): `/api/sada/mapa`: `razlozi_bez_podatka` (iso3, naziv, razlog) i `napomena` uz vrijednost; `/api/sada/drzava/{iso3}`: `mw` je `null` za NESO (samo udjeli), napomena = razlog kad nema podataka; `/api/moj-dan`: metoda `miks` po satu, izvor i pretpostavka za NESO; `/api/drzave/{iso3}`: `napomena` po pokazatelju.
- Odluke i zašto:
  - **Buduće sate za Veliku Britaniju računamo iz NESO prognoze miksa** (API je daje po gorivu, 48 h unaprijed), a ne iz dnevnog profila: prognoza cijelog miksa je bolja od profila + vjetra/sunca. Tekst pretpostavke: „Procjena iz NESO prognoze miksa proizvodnje po gorivu (do 48 h unaprijed); intenzitet računamo našim emisionim faktorima, bez uvoza."
  - **Bez usklađivanja za Veliku Britaniju:** NESO za protekle sate prognozu zamjenjuje stvarnim miksom (provjereno: 12–16 h UTC identično), pa bi faktor uvijek bio 1 i tekst „usklađeno" bi bio netačan. Sati iz NESO miksa se ne koriste za faktor.
  - Goriva -> faktori: biomasa B01, ugalj B05, gas B04, nuklearna B14, hidro B11, sunce B16, vjetar B18, ostalo B20; uvoz se izostavlja. NESO ne razdvaja vjetar na kopnu i moru: koristimo faktor za vjetar na moru (12 g; na kopnu 11 g), uz naziv „vjetar (na kopnu i moru)".
  - NESO daje **udjele u %, ne MW**: čuvaju se u istoj tabeli (polje `mw`), jer intenzitet i udio OIE zavise samo od odnosa izvora; panel za Veliku Britaniju prikazuje samo udjele. Velika Britanija nije u EU, pa ne ulazi u prosjek EU (gdje se ponderiše sa MW).
  - Izvor struje i razlog bez podataka su kolone u `data/drzave.csv` (tim ih može mijenjati bez koda). Nove kolone se na Neonu dodaju same pri pokretanju (`dodaj_nove_kolone`, opšte za svaku novu kolonu koja smije biti prazna).
  - NESO je poseban korak u osvježavanju struje (posle ENTSO-E): dva brza poziva; greška NESO-a se bilježi u izvještaju, a ne zaustavlja ENTSO-E (i obrnuto). Dopuna 7 dana je jedan poziv, pa radi i na besplatnom Renderu.
- Testovi: `testovi/test_neso.py` (pola sata -> sat, uvoz izostavljen, nepotpun sat preskočen, svako gorivo ima naš faktor, intenzitet našim faktorima, region GB, procjena iz miksa, Velika Britanija ne ide na ENTSO-E, upis proizvodnje i prognoze, NESO greška ne zaustavlja ostalo), `testovi/test_razlozi_bez_podataka.py`. Ukupno 200 testova prolazi.
- Provjera lokalno (Chrome): mapa „Sada" (Velika Britanija obojena, tooltip „Velika Britanija, bez Sjeverne Irske."), tabela sa razlozima za 4 države, panel „Sada" za Veliku Britaniju (samo udjeli, izvor NESO) i Maltu (razlog), godišnji panel UK za otpad („Eurostat ne objavljuje podatke za UK od 2020."), „Moj dan" za UK / London (danas i sjutra iz NESO miksa); konzola bez grešaka.
- Ograničenja i poznati problemi:
  - Velika Britanija bez Sjeverne Irske (ona je u irskom sistemu); mapa boji cijelo Ujedinjeno Kraljevstvo vrijednošću za Veliku Britaniju (piše u tooltipu i napomeni).
  - NESO „ostalo" (8 % miksa u provjeri) računamo sa našim faktorom za „ostalo" (700 g/kWh), jer NESO ne kaže šta je unutra.
  - Danska ostaje bez podataka (vidi „Tim mora dopuniti").
  - Zeleni interval koji prelazi ponoć prikazuje se kao „18–06 h".
- Za odbranu (2–3 stvari):
  - Zašto intenzitet za Veliku Britaniju računamo sami, a ne uzimamo NESO-ov broj? (uporedivost: isti IPCC faktori i bez uvoza kao za ostale države)
  - Kako se dvije polovine sata svode na jedan sat i zašto se sat sa samo jednom polovinom preskače?
  - Zašto za Veliku Britaniju nema usklađivanja procjene?

## Popravka: prazna mapa na drugom računaru (putanja lokalne baze) – urađeno (2026-12-08)
- Šta je bilo: na laptopu (novi klon) mapa nije prikazivala godišnje podatke, iako je uvoz upisao 14.707 redova i backend vraćao 200. Odgovori su bili prazni (`vrijednosti: []`, sve države „bez podatka"). Uzrok: u `.env` je `DATABASE_URL=sqlite:///./zelena_evropa.db`, a to je **relativna** putanja, pa zavisi od foldera iz kog se program pokrene. Uvoz je pokrenut iz korijena repozitorijuma i upisao je podatke u `zelena_evropa.db`, a `pokreni.py` podiže backend iz `backend\`, pa je backend koristio drugu bazu, `backend\zelena_evropa.db`, u kojoj nije bilo godišnjih podataka.
- Šta radi sada: `config.py` relativnu SQLite putanju uvijek veže za korijen repozitorijuma, pa backend, uvoz i skripte koriste istu bazu iz koje god fascikle se pokrenu. Apsolutne putanje i Postgres (Neon) ostaju neizmijenjeni.
- Glavni fajlovi: `backend/app/config.py` (`_sqlite_od_korijena`), `backend/testovi/test_config.py`.
- Endpointi: bez izmjena.
- Provjera „petlje" na frontendu: Chrome bez ekrana, `http://localhost:5173/?drzava=BIH`, 60 sekundi. Svih 15 zahtjeva poslato je u prvoj sekundi i svi su vratili 200, a posle toga nije bilo nijednog. U konzoli nema grešaka. Petlje nema. Duplirani zahtjevi (npr. `/api/drzave/BIH` dvaput) dolaze od React `StrictMode`-a, koji u razvojnom režimu namjerno pokreće efekte dvaput; u verziji za hosting toga nema. Svaki klik na pokazatelj šalje nove zahtjeve za trend i „Vremensku mašinu", pa se dok se klika po praznoj mapi u logu skupi mnogo zahtjeva za istu državu.
- Ograničenja i poznati problemi: stari fajl `backend\zelena_evropa.db` je na laptopu obrisan uz saglasnost tima. Živi podaci za 7 dana dopunili su se u bazu u korijenu sami pri pokretanju: struja za 36 država, vazduh za 67 gradova u 40 država. Ta prva dopuna je trajala 399 s, a uobičajeno osvježavanje jednom na sat je kraće.
- Testovi: `test_config.py` (relativna putanja ide u korijen; apsolutna, `:memory:` i Postgres ostaju isti). Ukupno 202 testa prolaze.
- Za odbranu (2–3 stvari):
  - Zašto relativna putanja u `DATABASE_URL` zavisi od foldera iz kog se pokreće program (trenutni radni direktorijum)?
  - Zašto je backend vraćao 200 iako podataka nije bilo (prazna lista je ispravan odgovor, a ne greška)?
  - Zašto React u razvojnom režimu šalje isti zahtjev dvaput (`StrictMode`) i zašto to nije petlja?

## Danska preko Energinet-a (struja uživo) – urađeno (2026-12-08)
- Šta radi: Danska ima struju uživo iz **Energinet, Energi Data Service** (javni API, bez ključa, licenca **CC BY 4.0**). Skup „Generation per Production Type and Exchange" (`GenerationProdTypeExchange`) daje stvarnu proizvodnju po gorivu, po satu, za zone DK1 i DK2; zone se sabiraju u Dansku. Gorivo se prevodi u ENTSO-E šifru, pa intenzitet, udio OIE, zeleni sati i „Moj dan" idu istim kodom kao za ostale države. Danska je sada obojena na mapi „Sada" i **ulazi u prosjek EU** (22 države umjesto 21).
- Glavni fajlovi: `backend/app/preuzimanje/energinet.py` (novo), `backend/app/osvjezavanje.py` (`_osvjezi_energinet`; za Dansku se ENTSO-E pita samo za prognoze), `backend/app/api/sada.py` (izvor i napomena za Dansku), `data/drzave.csv` (Danska: `izvor_struje = energinet`, bez razloga), `backend/testovi/test_energinet.py`, `backend/testovi/test_razlozi_bez_podataka.py`.
- Endpointi: bez novih. `/api/sada/drzava/DNK` i `/api/moj-dan` za Dansku: izvor „Energinet, Energi Data Service (CC BY 4.0, www.energidataservice.dk)" i napomena; izvor mape navodi i Dansku.
- Odluke i zašto:
  - **Samo proizvodnja od Energinet-a, prognoze i dalje sa ENTSO-E.** ENTSO-E za Dansku od 4. 11. 2026. ne daje proizvodnju, ali prognoze potrošnje i vjetra/sunca daje. Zato je procjena za „Moj dan" ista kao za ostale države (dnevni ritam + prognoza vjetra i sunca, usklađena sa posljednjim izmjerenim satima).
  - Stari Energinet skup `ElectricityBalanceNonv` je ugašen 6. 1. 2026, pa se koristi njegova zamjena.
  - Kolone -> šifre: biomasa i biogas B01, gas B04, kameni ugalj B05, nafta B06, hidro B11, sunce B16, otpad B17, vjetar na moru B18, vjetar na kopnu B19. Izostavljeno: razmjena sa susjedima (uvoz/izvoz), potrošnja, `SolarPowerSelfCon` (procjena sunca koje se ne isporučuje u mrežu) i Energinet-ov intenzitet `CO2PerkWh`. Intenzitet računamo **našim IPCC faktorima i bez uvoza**, kao za ostale države.
  - Energinet daje MWh po satu = prosječna snaga u MW (kao ENTSO-E), pa panel prikazuje i MW. Sat se upisuje samo kad stignu obje zone.
  - Biogas povremeno ima malo negativnu vrijednost (sopstvena potrošnja elektrane, npr. −5 MW): računa se kao 0.
  - Dopuna 7 dana je jedan poziv (336 redova), pa radi i na besplatnom Renderu.
- Provjera (8. 12. 2026, lokalno): 166 sati za 7 dana; 17:00 UTC: 266 g CO₂/kWh, OIE 79,2 % (biomasa i biogas 53 %, vjetar na moru 19 %, kameni ugalj 8 %); prosjek EU 313 g, Danska 15,1 % ispod. Panel „Sada" u Chrome-u bez ekrana, konzola bez grešaka. „Moj dan" za Dansku: procjena 48 sati.
- Ograničenja i poznati problemi:
  - Energinet upozorava da sunce ponekad pogrešno prijavljuje proizvodnju noću (piše u napomeni uz Dansku). Ne ispravljamo to.
  - Najnovija verzija podataka je „Initial" (iz SCADA sistema, greške se ne ispravljaju); tačniji podaci („Preliminary") stižu tek posle 8–10 dana.
  - Energinet ima ograničenje broja zahtjeva (HTTP 429 posle nekoliko brzih poziva). Aplikacija zove jednom na sat, a greška se bilježi u izvještaju osvježavanja i ne zaustavlja ostale izvore.
  - Danska ima mnogo razmjene struje sa susjedima; bez uvoza intenzitet pokazuje samo domaću proizvodnju (isto ograničenje kao za sve države).
- Testovi: `test_energinet.py` (zbir zona bez razmjene, biogas u biomasu i negativno = 0, sat sa jednom zonom se preskače, prazne vrijednosti i sopstveno sunce se preskaču, sve kolone imaju naš faktor, intenzitet našim faktorima, proizvodnja za Dansku ne ide na ENTSO-E a prognoze idu, upis 7 dana, greška 429 se bilježi). Ukupno 211 testova prolazi.
- Za odbranu (2–3 stvari):
  - Zašto za Dansku proizvodnju uzimamo od Energinet-a, a prognoze i dalje sa ENTSO-E?
  - Zašto se DK1 i DK2 sabiraju i zašto se sat sa samo jednom zonom preskače?
  - Zašto ne koristimo Energinet-ov broj `CO2PerkWh`, nego intenzitet računamo sami?

## Provjera hostinga posle izmjena (baza, README, Danska) – urađeno (2026-12-08)
- Šta je urađeno: push na `main` (popravka putanje baze, README, Danska preko Energinet-a, poruka bez podataka po izvoru, podnožje sa izvorima NESO i Energinet). Render je sam deploy-ovao oba servisa; prvo osvježavanje posle pokretanja: struja za 37 država, bez grešaka (298 s).
- Provjera na https://zelena-evropa.onrender.com (Chrome bez ekrana, 8. 12. 2026, oko 19:15 UTC):
  - „Moj dan", Ujedinjeno Kraljevstvo / London, tamna tema: oznaka PROCJENA sa tekstom „Procjena iz NESO prognoze miksa proizvodnje po gorivu (do 48 h unaprijed); intenzitet računamo našim emisionim faktorima, bez uvoza."; izvor „NESO Carbon Intensity API (CC BY 4.0) …" sa vremenom preuzimanja; napomena „Velika Britanija, bez Sjeverne Irske."; vazduh sa oznakom procjene (CAMS) i EEA savjetom („Opšta smjernica, ne medicinski savjet"). Vremena po londonskom vremenu.
  - Tamna tema: tamna pozadina i svijetao tekst na svim provjerenim stranicama, čitljivo (snimci ekrana); svijetla tema na „Moj dan" za Srbiju / Beograd.
  - Danska („Sada"): 266 g CO₂/kWh, OIE 79,2 %, proizvodnja po izvorima u MW, izvor Energinet (CC BY 4.0) i napomena; obojena na mapi; ulazi u prosjek EU (25 članica sa podacima za taj sat).
  - Crna Gora i Srbija rade („Sada" i godišnji panel; Crna Gora sa napomenom o kašnjenju ENTSO-E).
  - Konzola bez grešaka i bez neuspjelih zahtjeva na svim stranicama.
- Ograničenja i poznati problemi: kad se aplikacija lokalno pokrene u pozadini, bez prozora terminala, uvicorn `--reload` posle izmjene koda može da ostane na „Reloading..." i nastavi da radi sa starim kodom (na Windows-u gasi stari proces signalom Ctrl+C). Tada treba ugasiti `pokreni.py` i pokrenuti ga ponovo. U običnom terminalu to radi kako treba.

## Vijesti (korak 6) – urađeno (2026-12-08)

### Korak 1: izvori i preuzimanje
- Šta radi: backend preuzima vijesti iz 9 RSS feedova (bez API ključeva) na 3 sata i 10 s posle pokretanja, čuva naslov, kratak opis iz RSS-a, link, izvor, jezik i datum (nikad cijeli tekst članka), uklanja duplikate i briše vijesti starije od 60 dana.
- Konačna lista izvora (`data/rss_izvori.csv`, provjereno 8. 12. 2026):
  | Izvor | Feed | Jezik | Opšti (filter tema) |
  |---|---|---|---|
  | Balkan Green Energy News | balkangreenenergynews.com/feed/ | en | ne |
  | Balkan Green Energy News (srpski) | balkangreenenergynews.com/rs/feed/ | sr | ne |
  | Evropska komisija (press-centar) | ec.europa.eu/commission/presscorner/api/rss?language=en&pagesize=50 | en | da |
  | Evropska agencija za životnu sredinu (EEA) | eea.europa.eu/en/newsroom/news/rss.xml | en | ne |
  | Euractiv | euractiv.com/feed/ | en | da |
  | Vijesti (Crna Gora) | vijesti.me/rss | cnr | da |
  | Green Home (Crna Gora) | greenhome.co.me/feed/ | cnr | ne |
  | Agencija za zaštitu životne sredine (Crna Gora) | epa.org.me/feed/ | cnr | ne |
  | Ozon (Crna Gora) | ozon.org.me/feed/ | cnr | ne |
- Provjereno, a ne koristi se: **Energetska zajednica** (nema RSS feed; na sajtu nema ni oznake za feed), **Euractiv tematski feedovi** (HTTP 403 za automatske zahtjeve; opšti feed radi), **tematski feedovi Komisije** `ec.europa.eu/newsroom/clima|ener|env/feed` (rade, ali su uglavnom događaji, pozivi i objave sa LinkedIn-a), stranice Komisije za klimu/energiju/okolinu (HTTP 403), **CdM** (HTTP 403), **RTCG** (`rtcg.me/rss.html` je TV i radio program, ne vijesti), Portal Analitika (prazan feed).
- Prvo preuzimanje (lokalno): 9/9 izvora, 76 vijesti, 4 s.
- Glavni fajlovi: `data/rss_izvori.csv`, `data/vijesti_teme.csv`, `backend/app/preuzimanje/rss.py`, `backend/app/servisi/vijesti.py` (čišćenje, duplikati, filter tema, pretraga izraza), `backend/app/osvjezavanje.py` (`osvjezi_vijesti`), `backend/app/api/vijesti.py`, `backend/app/modeli.py` (`RssIzvor`, `VijestTema`, `Vijest`), `backend/app/main.py` (raspored), `backend/app/api/osvjezi.py` (`?sta=vijesti`).
- Endpointi: `GET /api/vijesti` (lista od najnovije, `limit`, `offset`; ukupno, broj u posljednjih 7 dana, vrijeme ažuriranja, napomena), `GET /api/vijesti/izvori`; `POST /api/osvjezi?sta=vijesti`; `GET /api/sada/stanje` sada prikazuje i vijesti.
- Odluke:
  - Isti princip kao živi podaci: `osvjezi_vijesti()` ima svoju bravu (ne pokreće se dvaput), poziva je APScheduler (na 3 h, u :40, i 10 s posle pokretanja), `POST /api/osvjezi?sta=vijesti` i provjera zastarjelosti (vijesti su zastarjele posle **3 h**, živi podaci posle 1 h). Endpointi čitaju samo iz baze.
  - Feedovi se preuzimaju paralelno (5 niti, rok 20 s po feedu). Izvor koji ne radi se upiše u izvještaj, a ostali se obrade; ako nijedan ne odgovori, ništa se ne briše.
  - **Opšti portali** (Vijesti, Euractiv, press-centar Komisije) prolaze kroz filter tema (`data/vijesti_teme.csv`). Izbjegnute su riječi sa dva značenja: „emisija" (i TV emisija), „vjetar" (vremenska prognoza), „klima" (i klima-uređaj), „struja" (i politička struja), „Pljevlja" (sve vijesti iz Pljevalja); umjesto njih `klimatsk*`, `vjetroelektran*`, `TE Pljevlj*` i slično.
  - Pravila za izraze (teme i, u koraku 2, države): cijele riječi; `*` na kraju = bilo koji nastavak (padeži); izraz koji počinje velikim slovom traži se tačno tako (`Malta` ≠ „malta", `EPS` ≠ „eps"), izraz malim slovima bez obzira na veličinu slova.
  - **Duplikati:** isti link (bez `utm_` parametara, sidra i kose crte na kraju) ili isti naslov (bez velikih slova, dijakritika i interpunkcije), iz bilo kog izvora i u odnosu na sve vijesti u bazi. Kod duplikata ostaje vijest izvora koji je ranije u CSV-u.
  - Opis: HTML se uklanja (lxml), uklanja se WordPress dodatak „The post … appeared first on …" i „[…]"; u bazi do 1000 znakova (za označavanje po državi), u odgovoru skraćen na ~200 znakova na granici riječi. Opis isti kao naslov se ne prikazuje.
  - Objave Agencije za zaštitu životne sredine čiji je naslov samo datum (pravna obavještenja o procjeni uticaja) se preskaču. Vijest bez datuma dobija vrijeme preuzimanja; datum iz budućnosti se svodi na sada.
  - Klijent se predstavlja pošteno („ZelenaEvropa/1.0 (studentski projekat; RSS citac)"), bez lažnog predstavljanja kao pregledač; zato se ne koriste feedovi koji takve zahtjeve odbijaju.
- Ograničenja: Vijesti.me u feedu ponekad skraćuje naslove („…"); feed opšteg portala daje samo posljednjih 30 vijesti, pa između dva preuzimanja (3 h) neka vijest može promaći; filter tema radi po ključnim riječima i nije savršen.

### Korak 2: označavanje po državi
- Šta radi: svaka vijest dobija države koje pominje u naslovu ili opisu (jedna vijest može imati više država), po ključnim riječima iz `data/vijesti_kljucne_rijeci.csv`. Vijest sa crnogorskog izvora (kolona `drzava_izvora` u `rss_izvori.csv`) bez ijedne pogođene države pripisuje se Crnoj Gori. `GET /api/vijesti?drzava=MNE` vraća vijesti te države od najnovije; bez `drzava` redosljed je Crna Gora → ostatak Zapadnog Balkana → ostala Evropa (i vijesti bez države), unutar grupe od najnovije.
- Prvi rezultat (lokalno, 76 vijesti): Crna Gora 26, Srbija 5, Njemačka 0; grupe za „sve": Crna Gora 26, Zapadni Balkan 2, Evropa 48.
- Glavni fajlovi: `data/vijesti_kljucne_rijeci.csv`, `backend/app/servisi/vijesti.py` (`Oznacivac`, `drzave_vijesti`, `grupa_vijesti`, `sortiraj`), `backend/app/osvjezavanje.py` (`oznaci_vijesti`), `backend/app/api/vijesti.py`, `backend/app/modeli.py` (`VijestKljucnaRijec`, `VijestDrzava`), `backend/testovi/test_vijesti_oznacavanje.py`.
- Endpointi: `GET /api/vijesti?drzava=ISO3` (404 za nepoznatu državu); u svakoj vijesti `drzave` i `grupa`.
- Odluke:
  - CSV ima kolonu `vrsta`: `pojam` (pogodak za državu) ili `izuzetak` (fraza koja se prije pretrage briše iz teksta, samo za tu državu). Izuzeci: „Georgia Power", „Atlanta, Georgia", „US state of Georgia" i slično za Gruziju; „Northern Ireland" za Irsku; „Copenhagen Offshore Partners" (investitor koji radi svuda) za Dansku; „Western/Central Macedonia" (grčke regije) za Sjevernu Makedoniju.
  - Za sve države: ime na engleskom i našem jeziku (padeži preko `*`, i ekavski oblici: „nemačk*"), pridjev. Gradovi i firme samo za Zapadni Balkan, Ukrajinu, Moldaviju i Gruziju, plus nekoliko jasnih energetskih pojmova (npr. Kozloduy, Paks, Krško). Glavni gradovi članica EU se uglavnom ne koriste jer znače nešto drugo: „Brussels" = institucije EU, „Paris" = Pariski sporazum, „Vienna" = sjedište Energetske zajednice.
  - Riječi sa dva značenja se izbjegavaju ili pišu velikim slovom (traže se tačno): „Malta" (≠ malta), „Bar" se ne koristi (≠ bar), „Island" na našem se ne koristi (≠ engleski „island"), „slovensk*" se ne koristi (= slovenski narodi), za Poljsku samo oblici imena države („Poljska, Poljske, …"), jer je „Poljski" na početku rečenice i pridjev od „polje".
  - Označavanje se radi **iznova za sve vijesti** pri svakom osvježavanju (nekoliko stotina do nekoliko hiljada vijesti, brzo), pa izmjena ključnih riječi važi i za ranije preuzete vijesti. Ključne riječi se u bazu upisuju pri pokretanju.
  - Kad je izabrana država, vijesti idu samo po datumu (sve su o toj državi); redosljed po grupama važi za „sve države".
  - Označavanje po oblasti Zelene agende se ne radi (moguće proširenje).
- Ograničenja: označavanje gleda da li se država **pominje**, ne o čemu je vijest (npr. „wars in Iran and Ukraine" u opisu vijesti o Grčkoj označi i Ukrajinu; „IMO u Londonu" označi Ujedinjeno Kraljevstvo); vlastito ime napisano SVIM VELIKIM SLOVIMA ili riječ na početku rečenice može promaći ili se pogrešno prepoznati; feed sa skraćenim naslovom daje manje teksta za pretragu.
- Testovi: `test_vijesti_oznacavanje.py` (14 primjera prepoznavanja, 14 lažnih pogodaka: Georgia Power, Atlanta, US state of Georgia, Australia, Copenhagen Offshore Partners, Northern Ireland, Brussels, Paris Agreement, Western Macedonia, malta, island, slovenski, poljski radovi; crnogorski izvor bez države; redosljed grupa; ponovno označavanje u bazi) i `test_vijesti_obrada.py`. Ukupno 265 testova prolazi.

### Korak 3: prikaz (stranica „Vijesti", panel države, „Moj dan")
- Šta radi:
  - Stranica **„Vijesti"** (`/vijesti`, umjesto „uskoro"): filter po državi (padajuća lista sa „Sve države" i 40 država). Podrazumijevano je država izabrana u „Moj dan" (iz `lib/lokalno.js`, inače Crna Gora); izbor se upisuje u adresu (`/vijesti?drzava=SRB`, `?drzava=sve`), pa se link može podijeliti. Za „Sve države" vijesti su pod naslovima „Crna Gora", „Ostatak Zapadnog Balkana", „Evropa". Po 30 vijesti, dugme „Prikaži još".
  - Svaka vijest prikazuje **samo**: izvor, datum („prije 3 h" ili „7. 12. 2026."), naslov (link), kratak opis (~200 znakova, bez HTML-a), oznaku jezika (EN / SR / CG) i „Pročitaj na sajtu izvora" (nova kartica). Bez slika i punog teksta. Za „Sve države" uz izvor stoje i države iz vijesti.
  - Na dnu: „Prikazujemo samo naslov i kratak opis; cijela vijest je na sajtu izvora.", lista izvora sa linkovima, napomena da se država određuje automatski i vrijeme ažuriranja.
  - Prazna stanja: „Za državu Njemačka nema vijesti u posljednjih 60 dana…" sa dugmetom „Prikaži sve države"; nepoznata država u adresi; server ne odgovara; kostur (skeleton) dok se učitava; „Server se pokreće…" posle 4 s.
  - **Panel države** (mapa): na dnu sekcija „Vijesti" sa posljednje 3 vijesti (naslov, izvor, datum, jezik) i „Sve vijesti →" (stranica filtrirana na tu državu); ako nema: „Nema vijesti o ovoj državi u posljednjih 60 dana."
  - **„Moj dan"**: red „Crna Gora: 9 novih vijesti u posljednjih 7 dana →" (ili „nema novih vijesti"), vodi na `/vijesti?drzava=MNE`. Množina: 1 nova vijest, 2–4 nove vijesti, 5+ novih vijesti (11–14 novih).
- Glavni fajlovi: `frontend/src/stranice/StranicaVijesti.jsx`, `frontend/src/komponente/Vijesti.jsx` (`KarticaVijesti`, `RedVijesti`, `VijestiDrzave`, `RedNovihVijesti`, `OznakaJezika`), `frontend/src/lib/vijesti.js` (datum, množina, napomena), `frontend/src/komponente/PanelDrzave.jsx`, `frontend/src/stranice/StranicaMojDan.jsx`, `frontend/src/App.jsx`, `frontend/src/App.css` (odjeljak „Vijesti").
- Endpointi: koriste se `GET /api/vijesti` (`limit=3` za panel, `limit=1` za broj u „Moj dan": dovoljno je polje `novih_7_dana`) i `GET /api/vijesti/izvori`.
- Odluke:
  - Naziv države je u nominativu (iz baze), pa red u „Moj dan" glasi „Crna Gora: 9 novih vijesti…" umjesto „… za Crnu Goru" (bez padeža nema gramatičke greške).
  - Red u „Moj dan" se učitava posebno od struje i vazduha (ne usporava ih); ako vijesti nisu dostupne, red se ne prikazuje.
  - Emodži iz opisa izvora (📢 ✅ 💚 kod nekih crnogorskih portala) uklanjaju se pri čišćenju teksta, jer je interfejs bez emodžija (`docs/dizajn.md`).
  - Vijesti nemaju oznaku oblasti (energija, vazduh…) jer se to za sada ne radi (vidi korak 2); umjesto oblasti, uz izvor stoje države.
  - Oznaka jezika „CG" za crnogorski (kod `cnr`); puni naziv („na crnogorskom") je u opisu za čitač ekrana i u oblačiću.
- Ograničenja: „prije 3 h" se računa po satu na računaru korisnika; neki izvori (EEA, Agencija) objavljuju samo datum, pa je vrijeme ponoć; grupa „Evropa" uključuje i vijesti bez ijedne države (opšte vijesti o EU).

### Dopuna: naslovi koji nisu vijesti
- Šta radi: specijalizovani izvori (Ozon, Agencija, Green Home) objavljuju i javne pozive, čestitke i oglase. Naslovi koji odgovaraju obrascima iz `data/vijesti_preskoci.csv` se preskaču za sve izvore, bez razlike velikih i malih slova. Pri osvježavanju se iz baze brišu i ranije preuzete vijesti sa takvim naslovom, pa dopuna liste važi odmah.
- Lista: javni poziv, srećan/srećn*, čestitk*, čestita*, radno mjesto (i padeži), vacancy, job offer, job opening, we are hiring (bilo gdje u naslovu); poziv, konkurs, tender, oglas, nabavka, call for, invitation to tender (**samo na početku naslova**, kolona `gdje = pocetak`).
- Odluke:
  - „job" sam nije na listi: izbacio bi EEA vijest „Clean energy technologies are driving job creation in the EU". Umjesto toga „job offer", „job opening", „vacancy".
  - „tender", „konkurs", „poziv", „call for" samo na početku naslova: oglas izgleda kao „Tender za nabavku…", „POZIV za učešće…", a vijest kao „EPCG raspisala tender za solarnu elektranu", „Montenegro launches tender for solar plant", „NGOs call for coal exit".
  - Obrasci se gledaju samo u naslovu (u opisu vijesti često piše „poziv" ili „tender" i kad je to prava vijest).
- Rezultat lokalno (8. 12. 2026): uklonjene 4 vijesti, sve crnogorske; ukupno 76 → 72, Crna Gora 26 → 22:
  - Ozon: „Srećan Svjetski dan volontera/ki"
  - Agencija: „JAVNI POZIV za angažovanje pravnog eksperta za izradu Nacrta zakona o zaštiti zemljišta…"
  - Ozon: „Poziv medijima da isprate regionalnu radionicu u Podgorici…" (najava događaja; izvještaj sa radionice „Budući pravnici iz tri zemlje u Podgorici…" ostaje)
  - Ozon: „POZIV za učešće u LAG-u Gorska Vila"
- Glavni fajlovi: `data/vijesti_preskoci.csv`, `backend/app/servisi/vijesti.py` (`obrazac_preskoka`, `nije_vijest`), `backend/app/osvjezavanje.py` (`ukloni_preskocene`), `backend/app/modeli.py` (`VijestPreskok`), `backend/testovi/test_vijesti_preskoci.py` (15 naslova koji se preskaču, 9 koji ostaju, preskakanje pri preuzimanju i brisanje iz baze).
- Njemačka: 0 vijesti je posljedica izvora (EK i EEA pišu o cijeloj EU; Euractiv-ove vijesti o Njemačkoj u prvim danima nisu bile o temi), feedovi rade. Clean Energy Wire je provjeren kao zamjena i odbijen (1 vijest u 60 dana). **Provjeriti broj vijesti za Njemačku za 1–2 sedmice** (oko 22. 12. 2026).

### Provjera na hostingu (8. 12. 2026, posle push-a)
- Deploy za ~40 s; prvo preuzimanje vijesti na hostingu (baza vijesti kreće od nule): 9/9 izvora, 72 vijesti za 8 s. Javni pozivi i čestitke nisu ni upisani (Agencija 5, Ozon 6).
- U pregledaču (https://zelena-evropa.onrender.com): „Vijesti" bez izbora → Crna Gora (22); Srbija (4); Njemačka (0, poruka); „Sve države" u tamnoj temi (grupe Crna Gora / Zapadni Balkan / Evropa, „Prikaži još" 30 → 60); panel Crne Gore i Njemačke; „Moj dan" Crna Gora (7 novih), Srbija (1), Njemačka (nema novih); telefon bez vodoravnog prelivanja. Konzola bez grešaka (osim namjernog 404 za nepoznatu državu XYZ).

### Korak 4: provjera
- Testovi (pytest, ukupno 296 posle dopune):
  - `test_vijesti_oznacavanje.py`: prepoznavanje država (14 primjera) i lažni pogoci (14: Georgia Power, Atlanta, Australia, Brussels, Paris Agreement, Western Macedonia, malta, poljski…), crnogorski izvor bez države → Crna Gora, redosljed grupa, ponovno označavanje u bazi.
  - `test_vijesti_obrada.py`: čišćenje HTML-a i WordPress podnožja, emodži, skraćivanje, duplikati po linku i po naslovu (i protiv vijesti u bazi), filter tema, datumi.
  - `test_vijesti_api.py` (novo): `GET /api/vijesti` na probnoj bazi u memoriji: redosljed Crna Gora → Zapadni Balkan → Evropa i po datumu, filter po državi, `novih_7_dana`, stranice (`limit`/`offset`), država bez vijesti, 404 za nepoznatu državu.
- U pregledaču (Chrome bez ekrana, lokalno, 76 stvarnih vijesti): „Vijesti" bez izbora → Crna Gora (26); Srbija (5); Njemačka (0, poruka i dugme „Prikaži sve države"); „Sve države" u tamnoj temi (grupe Crna Gora 26 / Zapadni Balkan 2 / Evropa 48, „Prikaži još" 30 → 60); korisnik sa izabranom Srbijom → podrazumijevano Srbija; panel Crne Gore i Njemačke; „Moj dan" za Crnu Goru (9), Srbiju (1), Njemačku (nema novih); telefon (390 px) bez vodoravnog prelivanja. Konzola bez grešaka (jedini 404 je namjerna provjera nepoznate države).
- Za odbranu (2–3 stvari):
  - Tok vijesti: APScheduler (na 3 h) → `osvjezi_vijesti()` → RSS (feedparser) → čišćenje i skraćivanje → duplikati → baza → označavanje po državi → `GET /api/vijesti` čita samo iz baze. Korisnik nikad ne čeka RSS izvor.
  - Zašto „cijele riječi" i izuzeci: „Georgia" je i američka savezna država, „Austria" je dio „Australia", „malta" je i građevinski materijal. Primjeri su u testovima.
  - Zašto samo naslov i kratak opis: autorska prava izvora; cijela vijest ostaje na sajtu izvora, a mi samo upućujemo na nju (link, izvor, datum). *(Izmijenjeno 10. 12. 2026: dodata je i slika za pregled linka, koja se ne kopira; vidi unos „Slike uz vijesti".)*

## Izmjene dizajna, D1: boje i font – urađeno (2026-12-09)
- Šta radi:
  - **Tirkizna (`--accent`) je samo boja interfejsa** (dugmad, aktivni meni, linkovi, fokus, obris izabrane države). Podaci imaju svoje boje, kao CSS promjenljive u obje teme: `--podatak-bolje` / `--tekst-bolje` / `--bolje-soft` (zeleno), `--podatak-losije` / `--tekst-losije` / `--losije-soft` (crveno), `--sati-ostali` (sivo).
  - **Grafik struje u „Moj dan"**: zeleni (najčistiji) sati zeleno, najprljaviji crveno, ostali tamno sivo; žuta je izbačena. Kartica „Najčistija struja" i poruka o uštedi u utičnici imaju zelenu pozadinu (`.istaknuto-zeleno`), sa satima u zelenoj i crvenoj boji teksta.
  - **Čipovi bolje/lošije** u panelu i „Moj dan" su zeleni/crveni. Trake obnovljivih izvora i oznaka „OIE" u panelu „Sada" su zelene (ranije tirkizne).
  - **Mapa** ostaje plavo-crvena; promijenjene su dvije nijanse u obje teme: „blizu prosjeka" `#c5c4be` → `#dedbd4`, „lošije" `#f0a09d` → `#e5807a`.
  - **Font Space Grotesk** (`@fontsource/space-grotesk`, 500–700, lokalno) za h1, h2 (i naziv države), velike brojke i logo; ostalo je Inter. Fontovi su promjenljive `--font-tekst` i `--font-naslov`.
  - **Prag ±10 % za poređenje sa prosjekom EU**: do 10 % razlike piše „blizu prosjeka" (ikonica =), kao siva boja na mapi. Ranije je panel za Estoniju (4,8 % iznad) pisao „lošije", a mapa je bila siva. Važi za panel države, pilule „Ostali pokazatelji", panel „Sada" i „Moj dan" (ranije prag 0,5 %). **Pravilo utičnice „ispod 5 % nema velike razlike"** (ušteda između sati) je drugo pravilo i nije mijenjano.
- Glavni fajlovi: `frontend/src/index.css` (boje, fontovi), `frontend/src/App.css`, `frontend/src/main.jsx`, `frontend/src/formati.js` (`PRAG_BLIZU_EU`, `PRAG_MNOGO_EU`, `ocjenaPremaEu`), `frontend/src/komponente/OcjenaEu.jsx` (novo: jedno mjesto za „X % iznad · bolje / blizu prosjeka / lošije"), `Uzivo.jsx`, `PanelDrzave.jsx`, `MojDanStruja.jsx`; backend `app/servisi/poredjenje.py` (`PRAG_BLIZU_EU_POSTO`, `ocjena_prema_eu`), `app/api/sheme.py`, `app/api/drzave.py`; `backend/skripte/provjeri_boje.py` (novo); testovi `backend/testovi/test_poredjenje.py`, `frontend/testovi/formati.test.js` (novo, `npm test`); README.
- Endpointi: `GET /api/drzave/{iso3}`: novo polje `ocjena` po pokazatelju (`bolje` / `blizu` / `losije`, prag ±10 %). Polje `bolje_od_prosjeka` ostaje (smjer odstupanja bez praga), da se API ne lomi.
- Odluke i zašto:
  - **Svijetla tema** (tamnije varijante, izabrane računom u `provjeri_boje.py`): zelena za oblike `#16a34a` (3,3:1 prema bijeloj), zeleni tekst `#166534`, zelena pozadina `#e3f5e8`; crvena za oblike **`#9f1239`** (8,0:1), crveni tekst `#be123c`, crvena pozadina `#fdecea`; ostali sati `#cbd5e1`. Crvena iz skice (`#e11d48`) u svijetloj temi za deuteranopiju je skoro ista kao zelena (ΔE 2,7), jer su obje srednje svjetline; zato je u svijetloj temi crvena tamnija. U tamnoj temi `#e11d48` radi (ΔE 19,9), jer je zelena tamo mnogo svjetlija.
  - **Oznake statusa „Put do 2030"** i traka napretka ostaju u bojama mape (plava/crvena, promjenljive `--status-*`), jer odgovaraju legendi mape u režimu „Put do 2030".
  - **„Blizu cilja"** na mapi: `#f2c94c` → `#f5c43d` (razlika ΔE 1,3, okom se ne vidi). Sa novom sivom „nema cilja" (`#dedbd4`) stara žuta je za normalan vid imala ΔE 14,3 (cilj 15); nova ima 15,2, a za daltoniste 15,0 / 16,9 / 10,1.
  - **Istaknuti blok** (Vremenska mašina, „Najbolji vazduh danas") je tamnoplav `#14243a` umjesto tamno tirkiznog, jer tirkizna nije za podatke (kao u skici 2).
  - Prag je na dva mjesta (backend za panel, `formati.js` za mapu i podatke uživo), sa komentarom koji upućuje na drugo mjesto; testovi u oba jezika provjeravaju da je 10. Granica je uključiva: tačno 10 % je „blizu", kao i ranije na mapi.
  - Frontend testovi su na ugrađenom `node --test` (Node 26), bez nove biblioteke.
- Provjera boja (`python backend\skripte\provjeri_boje.py`, ΔE OKLab × 100, simulacija Machado 2009; cilj ≥ 15 normalan vid, ≥ 8 daltonizam; kontrast tekst ≥ 4,5, oblici ≥ 3) – sve prolazi u obje teme:
  | Grupa | normalan | deuteranopija | protanopija | tritanopija |
  |---|---|---|---|---|
  | Mapa, 5 koraka (prije: 10,1 / 4,6 / 7,8 / 11,6) | 16,7 | 16,2 | 14,2 | 16,8 |
  | Statusi „Put do 2030" (6 boja) | 15,2 | 15,0 | 14,2 | 10,1 |
  | Grafik struje, tamna tema | 32,5 | 19,9 | 10,8 | 37,6 |
  | Grafik struje, svijetla tema | 29,9 | 16,3 | 24,3 | 25,4 |
- Provjera u pregledaču (Chrome bez ekrana, lokalno, 9. 12. 2026): mapa i panel (Estonija „4,8 % iznad = blizu prosjeka", Crna Gora), režim „Put do 2030" u svijetloj temi, panel „Sada" za Njemačku u tamnoj, „Moj dan" u obje teme na 1400 px i 375 px (sve tri kartice, bez bočnog skrola); konzola bez grešaka. 307 backend testova i 5 frontend testova prolazi; lint i build bez grešaka.
- Ograničenja i poznati problemi: Space Grotesk nema znak „₂", pa se u „CO₂" u naslovima taj znak prikazuje Inter-om (ne vidi se razlika). Simulacija daltonizma je model (Machado 2009), ne zamjena za provjeru sa stvarnim korisnikom.
- Za odbranu (2–3 stvari):
  - Zašto je tirkizna samo za interfejs, a podaci imaju zelenu i crvenu (korisnik ne miješa „dugme" i „dobar podatak"; ista boja uvijek znači isto).
  - Šta mjeri ΔE i zašto je crvena u svijetloj temi tamnija nego u tamnoj (daltonisti razlikuju zelenu i crvenu uglavnom po svjetlini).
  - Zašto panel za 4,8 % razlike piše „blizu prosjeka" i zašto je isti prag (±10 %) i u backendu i na mapi.

## Izmjene dizajna, D2: ponašanje mape – urađeno (2026-12-09)
- Šta radi:
  - Država bez podatka ima **šrafuru** (dijagonalne linije, SVG `pattern`) i deblju isprekidanu ivicu (1,6 px, `5 4`, zaobljeno; svijetla tema `#6b6a66`, tamna `#cbd5e1`). Isti znak je u legendi kod „nema podatka". Tooltip daje razlog (npr. „Eurostat ne objavljuje podatke za UK od 2020.").
  - Pri povlačenju i zumiranju **nema praznih kvadrata**: mapa uvijek crta cijelu oblast oko Evrope, ne samo vidljivi dio.
  - Promjena pokazatelja ili režima: oblici ostaju, **boje se pretapaju** 0,5 s (uz „smanji pokret" odmah). Dok se učitavaju novi podaci, stare boje ostaju i gore piše „Učitavam…".
  - Izabrana država: tirkizni obris sa blagim sjajem, ostale malo izblijede (neprozirnost 0,8; prije 0,6). Na mapi nema natpisa sa imenima.
  - Dugme **„Zapadni Balkan"** pored „Cijela Evropa". Novi početni pogled: desktop bliže i južnije, telefon srednja i jugoistočna Evropa (lon 5–33, lat 36–55).
  - Telefon: pokazatelji u jednom redu koji se pomjera prstom; izabrana država dobija **kratku karticu** na dnu mape (ime, vrijednost, razlika prema EU sa istim pragom ±10 % kao panel – „blizu prosjeka" do 10 % uključivo; u „Put do 2030" umjesto toga status prema cilju, npr. „kasni · cilj 50 %"; država bez podatka: „nema podatka" i razlog, nikad 0 % ili prazno; dugme „Detalji" skroluje do panela).
- Glavni fajlovi: `frontend/src/komponente/Mapa.jsx` (prepisana), `frontend/src/bojenjeMape.js` (razlozi, podaci za karticu), `frontend/src/stranice/StranicaMapa.jsx`, `frontend/src/App.css`, `frontend/src/index.css` (`--srafura-pozadina`, `--srafura-linija`), `backend/app/api/pokazatelji.py`, `frontend/testovi/bojenjeMape.test.js`.
- Endpointi: `GET /api/mapa/{pokazatelj}` sada vraća i `razlozi_bez_podatka` (iso3, naziv, razlog), kao `/api/sada/mapa`. Funkcija `napomena_bez_podatka` je premještena iz `api/drzave.py` u `api/pokazatelji.py` (koriste je panel i mapa).
- Odluke i zašto:
  - **Slojevi se prave jednom** (Leaflet direktno, bez `<GeoJSON key=…>` iz react-leaflet-a koji je pri svakoj promjeni brisao i crtao mapu iznova). Promjena boja je samo `setStyle`, pa CSS `transition: fill .5s` može da pretopi boje.
  - **Renderer cijele Evrope:** Leaflet-ov SVG renderer podrazumijevano crta vidljivi dio + 10 % (`padding: 0.1`). Naš renderer prije svakog crtanja izračuna koliki razmak treba da stane oblast lat 26–75, lon −35–65, uz gornju granicu od 8000 px (na najvećem zumu se ne crta cijela oblast, da SVG ne bude ogroman). Za ~65 oblika to je brzo.
  - Šrafura je **poseban sloj iznad država** (isti oblici, ne prima miš); za države sa podatkom je providna. Tako i šrafura ima prelaz (providnost), a hover i klik idu državi ispod.
  - Debljina ivice ne zavisi od zuma: Leaflet putanje crta u pikselima ekrana (ne treba `vector-effect`).
  - Sjaj izabrane države je CSS `drop-shadow` na njenom sloju; Leaflet kontrole su zatvorene u mapu (`isolation: isolate`), da pri skrolovanju na telefonu ne idu preko gornje trake.
  - Kratka kartica se prikazuje samo kad je panel ispod mape (≤ 900 px); na širem ekranu panel je pored mape.
  - **Kontrast šrafure (ispravka posle pregleda):** linije šrafure su bile preblijede (`#a3b1c2` na bijelom = 2,2:1; u tamnoj `#52627a` = 2,9:1). Sada svijetla `#6b7a90` (4,4:1 na bijeloj pozadini šrafure, 3,7:1 na moru `#e8eef4`), tamna `#66768c` (3,9:1 na `#121821`, 4,0:1 na moru). Isprekidana ivica je već imala dovoljan kontrast: svijetla `#6b6a66` 5,4:1 na bijelom, tamna `#cbd5e1` 12:1. Cilj: bar 3:1 (WCAG za grafičke elemente).
  - **Renderer na najvećem zumu:** `maxZoom` mape je 7. Razmak (`padding`) se računa za svako crtanje; na zumu 7 granica od 8000 px daje SVG 8000 × 5101 px, tj. oko 4 širine mape sa svake strane. Leaflet crta ponovo tek kad se miš pusti, pa bi prazno bilo tek ako se jednim potezom (bez puštanja) mapa povuče dalje od ~4 širine (~3500 px). Provjereno: tri brza povlačenja zaredom na zumu 7 bez praznih dijelova; okvir medijana 16,7 ms (60 fps), najduži 50 ms (Chrome bez ekrana i bez grafičke kartice).
  - **Šrafura se pojavljuje i nestaje postepeno:** prelaz je na `fill-opacity` i `stroke-opacity` (0,5 s), kao boje. Izmjereno: 0 → 1 za ~0,5 s.
  - **Trzanje granica pri centriranju (ispravka posle drugog pregleda).** Uzrok: obrisi izabrane države i hovera su se pravili kao nove putanje u trenutku klika, a mapa je tada već počela da leti (`flyToBounds`). Leaflet tokom leta ne crta ponovo, nego samo uveća i pomjeri već nacrtanu SVG sliku. Nova putanja je izračunata za trenutni (međuzum), a onda je uvećana još jednom zajedno sa slikom. Zato je obris odstupao od države do 42 px i „skočio" na mjesto kad se let završi. Uz to se hover obris palio na državama koje prolaze ispod nepomjerenog miša. Izmjereno po okvirima u Chrome-u bez ekrana: odstupanje obrisa do 42 px, a hover u 14–86 okvira jednog leta. Ispravka: obrisi (hover i izabrana) se prave unaprijed za svih 40 država, kao šrafura, i samo se pale i gase (`opacity`). Dok se mapa pomjera, hover se ne prikazuje. Posle ispravke: odstupanje 0 px u svim okvirima (5 država, blizu i daleko od centra, obje teme i telefon).
  - Provjerene i odbačene sumnje: CSS prelaz važi samo za `fill`, `fill-opacity` i `stroke-opacity` (nema `transition: all`, oblik `d` se ne animira). Šrafura se pomjera zajedno sa državama (njen SVG ima isti okvir kao SVG država u svakom okviru, odstupanje 0 px). Sjaj nije uzrok.
  - **Debljina ivica tokom leta i zuma:** zbog istog uvećanja SVG slike ivice su tokom leta bile do ~1,7 puta deblje, pa su se na kraju naglo stanjile. CSS promjenljiva `--k-poteza` (Mapa.jsx je računa na događaju `zoom`, a na `moveend` vraća na 1) poništava uvećanje u `stroke-width` i u sjaju. Izmjereno: obris 3 px i ivica 1 px na ekranu u svim okvirima, dok se SVG uvećava do 1,66 puta. `vector-effect: non-scaling-stroke` ne pomaže, jer Chrome ne računa CSS transformaciju same SVG slike. Isto važi za animaciju zuma dugmadima +/−, dvoklikom i sa dva prsta (Leaflet `zoomanim`, CSS prelaz `transform 0.25s`). Na `zoomanim` se `--k-poteza` postavi na ciljnu vrijednost, a pošto je registrovana preko `@property`, mijenja se istim CSS prelazom kao uvećanje slike. Promjenljiva je zato na `mapPane`, koji tokom animacije ima klasu `leaflet-zoom-anim`. Izmjereno pri +/− (slika se uveća 2 puta ili umanji na pola): ivica 1–1,12 px, a obris 3–3,37 px. Bez ispravke bi bile 2 px i 6 px; malo odstupanje je zato što uvećanje i promjenljiva nisu tačno obrnuto proporcionalni usred prelaza. Točkić na mapi je namjerno isključen (`scrollWheelZoom={false}`), da točkić skroluje stranicu.
  - **Blijeđenje ostalih država:** neprozirnost 0,6 → **0,8**, tj. zatamnjenje je upola manje. Izabrana se izdvaja prvenstveno tirkiznim obrisom i sjajem. Koraci legende se i dalje razlikuju: najmanja razlika susjednih koraka (ΔE, CIELAB) je 26,7 u svijetloj i 27,5 u tamnoj temi (pri 0,6 je bila 20,0 i 21,4); „blizu prosjeka" i „lošije" 37,5 i 39,2.
  - **Poruke pri učitavanju:** „Server se pokreće…" se ranije palilo 4 s posle otvaranja stranice i ostajalo uključeno, pa je bljesnulo pri svakoj promjeni pokazatelja. Sada je tu kuka `useKasnjenje` (`frontend/src/kasnjenje.js`): „Učitavam…" na mapi se pojavi tek kad podaci kasne duže od 1 s, a „Server se pokreće…" tek posle 4 s neprekidnog čekanja. Kad zahtjev ne uspije, prikazuje se samo greška. Odgovori se čuvaju po pokazatelju i režimu. **Rok keša:** godišnji podaci ostaju u kešu do osvježavanja stranice (mijenjaju se jednom godišnje). Podaci „Sada" (struja i vazduh) važe **najviše 5 minuta**: mlađi od 5 min se prikažu odmah bez zahtjeva, a stariji se ne prikazuju nego se traže ponovo. Izabrani pokazatelj se na otvorenoj stranici osvježava svakih 5 min (ranije 10). Zašto 5 minuta: backend živi podaci se osvježavaju jednom na sat, pa se tako prikazani podaci nikad ne razilaze od baze više od nekoliko minuta, a brzo prebacivanje pokazatelja ne pravi nove zahtjeve. Provjereno brojanjem zahtjeva: povratak na viđeni pokazatelj ne šalje zahtjev, a posle pomjeranja sata stranice za 6 min šalje. Dok se novi pokazatelj učitava, mapa zadržava stare boje. Provjereno simulacijom u Chrome-u bez ekrana: brz odgovor – bez ijedne poruke, a pet promjena pokazatelja napravi samo tri zahtjeva; odgovor od 2 s – „Učitavam…" posle 1 s, bez poruke o serveru; čekanje od 7 s – „Server se pokreće…" posle ~4 s, nestaje kad stignu podaci; blokiran backend – samo poruka o grešci.
- Ograničenja i poznati problemi: „premalo podataka" i „nema podatka" u „Put do 2030" imaju isti znak (šrafura), razlikuju se nazivom u legendi i tooltipu. Pri animaciji zuma (+/−) ivice usred prelaza odstupaju do ~12 % od svoje debljine (ranije do 100 %). Pregledač bez `@property` (stariji Firefox/Safari) preskače prelaz promjenljive, pa se ivica na početku zuma stanji, a ne podeblja. **Zastoj pri lokalnom ponovnom učitavanju:** kad se fajl backenda izmijeni dok traje osvježavanje struje, uvicorn `--reload` ostane na „Reloading..." (čeka da se stari proces ugasi, a on čeka odgovore izvora) i nastavi sa starim kodom. Tiče se **samo lokalnog pokretanja** (`pokreni.py` koristi `--reload` zbog razvoja); na hostingu nema `--reload` (`render.yaml`: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`), pa ni ovog zastoja. Rješenje lokalno: ugasiti i ponovo pokrenuti `pokreni.py`.
- Provjera (9. 12. 2026, lokalno): Chrome bez ekrana na 1400 px i 375 px, obje teme: šrafura (UK, Švajcarska, Ukrajina za OIE) i tooltip sa razlogom; povlačenje mape bez praznih dijelova; prelaz boja mjeren (≈ 0,5 s; uz „smanji pokret" trenutno); izabrana država sa sjajem; Zapadni Balkan; režim „Sada" (vazduh, 40 kružića) i „Put do 2030"; telefon bez bočnog skrola (375 px), kartica na dnu mape, „Detalji" dovodi panel ispod gornje trake; konzola bez grešaka. U Chrome-u tima stranica radi bez grešaka u konzoli (snimak ekrana nije uspio jer prozor nije bio vidljiv). 308 backend i 8 frontend testova prolazi; build bez grešaka. Posle pregleda tima (ispravke): 309 backend testova (novi `test_mapa_api.py`: `/api/mapa` vraća razlog za svaku državu bez podatka, za UK napomenu o Eurostatu) i 11 frontend testova (kartica bez podatka, prag ±10 %, kartica u „Put do 2030"); ponovo provjereno na 1400 px i 375 px u obje teme.
- Za odbranu (2–3 stvari):
  - Zašto mapa više ne koristi `key` za ponovno crtanje i kako to omogućava pretapanje boja (`setStyle` + CSS `transition`).
  - Šta je `padding` SVG renderera i zašto su ranije pri povlačenju bili prazni kvadrati.
  - Zašto je šrafura poseban sloj koji ne prima miš (i kako tooltip ipak dobije razlog iz backenda).

## Izmjene dizajna, D3: panel države sa karticama – urađeno (2026-12-09)
- Šta radi:
  - **Vrh panela je uvijek vidljiv:** oznaka grupe (npr. Zapadni Balkan), naziv države, dugme za zatvaranje, naziv pokazatelja i godina, velika brojka (Space Grotesk, „odbrojava"), **čip „23,4 % ispod EU · bolje"** u bojama iz D1 (zelena, crvena ili siva, uz ikonicu i riječ) i „rang 15. od 40 država". Zbirni pokazatelji nemaju čip, jer se ne porede sa EU.
  - **Četiri kartice ispod vrha:**
    - **Pregled:** opis statusa države (jedna rečenica, „više") i „Ostali pokazatelji naspram prosjeka EU" kao mreža 2×2. Svaka ćelija ima vrijednost i „bolje / lošije od EU" ili „blizu prosjeka EU" i klikom bira taj pokazatelj iznad mape. Četvrta ćelija je „Put do 2030" sa statusom i ciljem.
    - **Trend:** grafik kroz godine, „Dodaj državu za poređenje" (do 2) i izvor.
    - **Vremeplov:** Vremenska mašina za izabrani pokazatelj.
    - **Vijesti:** posljednje 3 vijesti o državi i „Sve vijesti →".
  - **„Put do 2030"** (prema odgovoru tima):
    - kad je izabran iznad mape, vrh pokazuje udio OIE, oznaku statusa (npr. „kasni") i cilj;
    - Pregled pokazuje traku do cilja, preostalo, potreban i stvarni tempo, vrstu cilja sa pravnim aktom i ostale pokazatelje;
    - Trend pokazuje procjenu (označenu kao procjena), grafik prema cilju, pretpostavku i poređenje sa EU kao cjelinom;
    - kad su izabrani Obnovljivi izvori, traka „Put do 2030" je u Pregledu, a klik na nju prebacuje na „Put do 2030".
  - **Pristupačnost:** `role="tablist"`, `role="tab"` (`aria-selected`, `aria-controls`) i `role="tabpanel"` (`aria-labelledby`). Strelice lijevo/desno idu na susjednu karticu u krug, Home i End na prvu i posljednju. Fokus je samo na izabranoj kartici („roving tabindex"), pa Tab prelazi pravo na sadržaj. Fokus je vidljiv (tirkizni obris).
- Glavni fajlovi: `frontend/src/komponente/PanelDrzave.jsx` (vrh, kartice, mreža 2×2), `frontend/src/komponente/Kartice.jsx` (nove pristupačne kartice), `frontend/src/tastaturaKartica.js` (pravilo za tastaturu), `frontend/src/komponente/PutDo2030.jsx` (podijeljeno na `PutPregled` i `PutTrend`), `frontend/src/komponente/OcjenaEu.jsx` (`CipEu`), `frontend/src/stranice/StranicaMapa.jsx` (pamti izabranu karticu), `frontend/src/App.css`, `frontend/testovi/kartice.test.js`.
- Endpointi: bez izmjena (koriste se postojeći `/api/drzave/{iso3}`, `/put-do-2030`, `/trend/{pokazatelj}`, `/vremenska-masina/{pokazatelj}` i `/api/vijesti?drzava=`).
- Odluke i zašto:
  - Izabrana kartica se čuva na stranici, ne u panelu: kad se klikne druga država, ostaje ista kartica (npr. Trend), pa je lakše porediti države.
  - Grafik trenda se učitava tek kad se otvori kartica Trend (manje zahtjeva pri svakom kliku na državu).
  - Prikazuje se samo sadržaj izabrane kartice (ostale se ne crtaju). Zato Vremeplov i vijesti šalju zahtjev tek kad se otvore.
  - U režimu puta opis grupe države se ne ponavlja u Pregledu, jer vrsta cilja (npr. „obavezujući cilj (Energetska zajednica)") kaže isto. „EU kao cjelina" je prešla u Trend, uz procjenu, jer se tiče tempa prema cilju.
  - Panel nema svoj skrol. Skroluje se samo sadržaj kartice, i to samo kad baš ne stane, dok vrh i kartice ostaju na mjestu. Da bi sadržaj stao, u panelu su grafici niži (170 px trend, 160 px vremeplov i put), Vremenska mašina zbijenija, a brojka 2,5rem. Izmjereno (sadržaj / prostor u px):
    - na 1920×1080 sve kartice staju bez skrola (prostor 574 px);
    - na 1400×900 staju Pregled, Trend i Vijesti (prostor 345 px), a skroluju se Vremeplov (493), Pregled sa trakom puta (383), Pregled „Put do 2030" (439) i Trend „Put do 2030" (551).
  - Na telefonu (≤ 900 px) panel je ispod mape bez ikakvog unutrašnjeg skrola; kartice staju u jedan red i na 375 px.
  - **Dorada za laptop (odbrana):** panel je provjeren na 1366×768 i 1536×864 (Windows laptop sa uvećanjem 125 %) i zbijen, bez sitnijeg teksta:
    - vrh panela je sa ~197 px spušten na 144 px: oznaka grupe stoji u redu sa nazivom, a čip prema EU i rang (ili status i cilj puta) stoje desno od velike brojke;
    - kartice su malo niže, a razmaci manji;
    - traka „Put do 2030" u Pregledu ima strelicu u gornjem redu, umjesto posebnog reda „Detalji";
    - u Pregledu puta je „preostalo" u redu ispod trake, a tempo je u dvije šire podkartice (ranije tri uske, sa prelomom);
    - u Trendu puta je „EU kao cjelina" jedna rečenica sa izvorom, a pretpostavka procjene je iza „Kako je procijenjeno?" (procjena je i dalje označena kao procjena);
    - grafik puta i vremeplova je visok 150 px.
  - **Šta se još skroluje** (sadržaj / prostor u px, mjereno u Chrome-u bez ekrana, pri prozoru te veličine):

    | Veličina | Skroluje se |
    |---|---|
    | 1920×1080 | ništa (prostor 642) |
    | 1536×864 | samo Vremeplov (479 / 426) |
    | 1366×768 | Vremeplov (479 / 372), Pregled „Put do 2030" (408 / 373), Trend „Put do 2030" (419 / 373) |

    Na 1366×768 staju Pregled (i sa trakom puta), Trend i Vijesti. Pravi prozor pregledača je niži od ekrana (traka sa karticama, adresa, Windows traka), pa je na laptopu bolje prikazivati preko cijelog ekrana (F11).
  - Ispravka uz put: pravilo za debljinu ivica iz D2 (`--k-poteza`) je bilo jače od deblje ivice za fokus države tastaturom; dodato je jače pravilo, pa fokus opet ima ivicu 2,5 px.
- Ograničenja i poznati problemi: Vremeplov ima skrol unutar kartice kad je prozor niži od ~1000 px; kartice „Put do 2030" na prozoru 1366×768 (vidi tabelu gore). Panel režima „Sada" nema kartice (odluka tima), samo nove boje i font.
- Provjera (9. 12. 2026, lokalno, Chrome bez ekrana): 1400×900 i 1920×1080, obje teme, i 375 px u obje teme. Pregledane su sve četiri kartice, Obnovljivi izvori (traka puta u Pregledu), „Put do 2030" (Pregled i Trend), tastatura (strelice u krug, Home, End, fokus na izabranoj kartici) i vidljiv fokus. Na 375 px nema bočnog skrola, a konzola je bez grešaka. 309 backend i 13 frontend testova prolazi (novi: tastatura kartica); build bez grešaka.
- Za odbranu (2–3 stvari):
  - Šta znače `role="tablist"`, `tab` i `tabpanel`, `aria-selected` i `aria-controls` i zašto samo izabrana kartica ima `tabIndex=0` („roving tabindex").
  - Zašto je izabrana kartica stanje stranice (`StranicaMapa`), a ne panela (panel se ponovo montira za svaku državu preko `key`).
  - Kako panel zna da „Put do 2030" prikaže drugačije (vrh sa statusom, Trend sa procjenom) i zašto je procjena uvijek označena kao procjena.

## Izmjene dizajna, D4: Moj dan, kartica Struja – urađeno (2026-12-09)
- Šta radi:
  - Kartica „Struja" ima raspored iz D4 (skica `3-moj-dan-struja`):
    - zaglavlje „Struja" i „Crna Gora · sada, 13–14 h"; oznaka „procjena" desno kad država kasni;
    - velika vrijednost g CO₂/kWh, čip prema EU („18,8 % iznad EU · lošije", ikonica i riječ, ne samo boja) i prosjek EU ispod čipa;
    - istaknuta zelena kartica „Najčistija struja danas: 15–21 h" sa rečenicom „U najprljavijim satima (00–06 h) nastaje oko 2,3 puta više CO₂ po kWh.";
    - grafik po satu (zeleno, tamno sivo, crveno) sa legendom i izborom Danas/Sjutra;
    - dvije male pločice: Obnovljivi izvori (sa EU) i Posljednji izmjereni sat („juče 23–24 h · ENTSO-E kasni").
  - Svi izvori, metode i ograničenja su iza dugmeta **„Kako računamo?"** (ikonica ⓘ), koje se otvara i zatvara („Sakrij objašnjenje"):
    - **Struja:** zašto procjena (kašnjenje ENTSO-E, pretpostavka), kako se računa ugljenični intenzitet, prosjek EU (sat, broj članica, ponderisanje), izvori i vrijeme preuzimanja, ograničenja (bez uvoza/izvoza, reverzibilne HE, države koje ne prijavljuju sve izvore);
    - **Tvoja utičnica:** formula CO₂ i uštede, izvor potrošnje uređaja; oznaka „procjena" je ostala uz poruku o uštedi;
    - **Vazduh:** puna napomena o modelu CAMS, kako se bira „najbolji vazduh danas" (najduži niz uzastopnih sati sa indeksom do 5 iznad najnižeg, `TOLERANCIJA_AQI`), izvor i vrijeme preuzimanja. Vidljivo je ostalo „procjena modela (CAMS, ~11 km), ne mjerenje stanice" i napomena uz savjet (EEA, „ne medicinski savjet"), jer to pravila projekta traže uz podatak.
  - Panel države (Put do 2030, Trend) koristi isto dugme za pretpostavku procjene („Kako je procijenjeno?"), umjesto ranijeg `<details>`.
- **Ispravka: period koji je prošao.** Ranije je kartica u 22 h i dalje pisala „danas 15–21 h". Sada (`frontend/src/najcistijiSati.js`, `najcistijiPeriod`):
  - pokazuje **sljedeći** najčistiji period od tekućeg sata u podacima koje imamo: „danas 15–21 h", „sjutra 13–17 h", a ako je u toku „sada, do 21 h"; ostali periodi istog dana idu iza „· zatim 20–24 h";
  - rečenica o najprljavijim satima je za isti dan kao najčistiji period: najprljaviji sati koji tek dolaze („nastaje…", u toku „sada, do 06 h"), a ako su prošli, „ranije danas (00–06 h) bilo je…";
  - ako su današnji najčistiji sati prošli, a za sjutra još nema procjene: „Najčistiji sati danas (15–21 h) su prošli. Za sjutra još nema procjene.";
  - ako su svi sati u podacima prošli: „Za naredne sate još nema procjene";
  - kartica „Sjutra" ispod grafika i dalje pokazuje cijeli sjutrašnji dan;
  - „sada" je tekući sat po vremenu servera (isti sat koji je istaknut na grafiku), ne sat uređaja;
  - intervali se dijele u ponoć (backend spaja npr. 22–02 h u jedan interval, a najčistiji sati se biraju po danu).
  - Provjereno pomjeranjem sata: 10 testova sa zadatim „sada" (3 h, 14 h, 17 h, 22 h, sa i bez sjutrašnjih podataka, ponoć, kartica „Sjutra", svi sati prošli) i u pregledaču, gdje su sat stranice i oznake „prošlo" u odgovoru postavljeni na 17 h i 22 h (Crna Gora i Njemačka).
- Glavni fajlovi: `frontend/src/komponente/MojDanStruja.jsx`, `MojDanVazduh.jsx`, `KakoRacunamo.jsx` (novo), `PutDo2030.jsx`, `frontend/src/najcistijiSati.js` (novo), `frontend/src/App.css`, `frontend/testovi/najcistijiSati.test.js`.
- Endpointi: bez izmjena (`GET /api/moj-dan`).
- Odluke i zašto:
  - Ništa nije obrisano, samo je premješteno iza klika: na odbrani sve objašnjenje i dalje postoji, a stranica se lakše čita.
  - „Kako računamo?" je obično dugme sa `aria-expanded` i `aria-controls`; sadržaj je skriven atributom `hidden` (čitač ekrana ga ne čita dok je zatvoren). Strelica se okreće, a tekst se blago pojavljuje; uz `prefers-reduced-motion` bez animacije.
  - Rečenica o najprljavijim satima koristi postojeći `opisOdnosa` („oko 2,3 puta više", „oko duplo više", „44 % više"), pa važi i kad je razlika mala. Umjesto „Noću je…" iz skice piše „U najprljavijim satima (00–06 h)…", jer najprljaviji sati nisu uvijek noću (npr. Njemačka 00–04 h i 07–09 h).
  - Kašnjenje ENTSO-E više nije poseban okvir ispod brojke: vidi se u oznaci „procjena", u pločici „Posljednji izmjereni sat" (sa „ENTSO-E kasni") i potpuno u „Kako računamo?".
  - Čip prema EU koristi isti prag ±10 % kao mapa (`ocjenaPremaEu`, manje CO₂ je bolje).
  - U panelu države na desktopu dugme nema dodatnu visinu, da „Put do 2030" i dalje stane bez skrola na 1536×864; na telefonu ima visinu 32 px zbog dodira.
- Ograničenja i poznati problemi:
  - Otvoreno „Kako računamo?" produži karticu Struja za oko 600 px (na 1536 px širine), jer ima 5 pasusa; zatvoreno je podrazumijevano.
  - Ako dan nema izdvojene najčistije sate (svi sati slični), piše „nema velike razlike između sati".
- Provjera: obje teme, 1536×864 i 375 px (bez bočnog skrola), Crna Gora (kasni, procjena) i Njemačka (izmjereno), dugme otvoreno i zatvoreno, konzola bez grešaka; 15 frontend testova prolazi (2 nova za rečenicu), build bez grešaka.
- Za odbranu (2–3 stvari):
  - Zašto je objašnjenje skriveno atributom `hidden`, a ne obrisano iz koda, i šta znači `aria-expanded`.
  - Kako se dobija „oko 2,3 puta više": prosjek intenziteta u najprljavijim satima podijeljen prosjekom u najčistijim satima istog dana.
  - Zašto se Crna Gora prikazuje kao procjena (ENTSO-E kasni), a Njemačka kao izmjereni sat.

## Boje grafika bez blijeđenja (daltonizam) – urađeno (2026-12-09)
- Šta radi:
  - Grafici po satu u „Moj dan" (Struja i Vazduh): nijedan stubić nije providan; svi sati su u punoj boji kategorije (zelena / crvena / siva; kod vazduha EEA boje).
  - Prošlost se odvaja bez boje stubića: okomita linija „sada" između prošlog i tekućeg sata (natpis iznad grafika, ne preko stubića), blaga sjenka u pozadini prošlih sati, obris tekućeg sata ostaje; tooltip prošlog sata kaže „sat je prošao".
  - Legenda: umjesto „blijeđe = sati koji su prošli" sada „prošli sati" (sličica sjenke) i „sada (tekući sat uokviren)" (crtica), u obje kartice.
  - Mapa: kad je država izabrana, ostale države više ne blijede (bilo `fillOpacity` 0,8); izabrana se izdvaja tirkiznim obrisom i sjajem.
  - Ostali grafici (trend u panelu, „Put do 2030", grafik u panelu „Sada") nemaju blijeđenja; to su pune linije.
- Glavni fajlovi: `frontend/src/komponente/GrafikDana.jsx` (dodatak `sadaLinija` za Chart.js, `LegendaProslosti`), `MojDanStruja.jsx`, `MojDanVazduh.jsx`, `Mapa.jsx`, `frontend/src/index.css`, `frontend/src/App.css`, `backend/skripte/provjeri_boje.py`, `docs/dizajn.md`.
- Endpointi: bez izmjena.
- Odluke i zašto:
  - **Bez blijeđenja boja podataka** (pravilo upisano u `docs/dizajn.md`): izblijeđena crvena postaje mutno smeđa, žuta maslinasta, a siva skoro nestaje; daltonisti te nijanse najteže razlikuju.
  - **Nova siva za „ostale sate"** (`--sati-ostali`), provjerena skriptom `provjeri_boje.py` (ΔE u OKLab × 100, simulacija Machado 2009, iste mjere kao validator boja):

    | Tema | Bilo | Sada | Kontrast prema kartici | Najmanja ΔE, daltonizam | Najmanja ΔE, normalan vid |
    |---|---|---|---|---|---|
    | svijetla | `#cbd5e1` (1,5:1) | `#64748b` | 4,8:1 | 11,4 (tritanopija) | 20,0 |
    | tamna | `#334155` (ispod 3:1) | `#7b8799` | 4,9:1 | 11,7 (deuteranopija) | 24,1 |

    Svjetlije sive u tamnoj temi bi bile upadljivije od crvene, a „ostali" sati treba da budu u drugom planu.
  - **Sjenka prošlih sati** (`--grafik-proslo`): svijetla `#f3f5f8`, tamna `#1b2431`; svi stubići na njoj imaju bar 3:1. Tamnija sjenka u svijetloj temi bi spustila zelenu `#16a34a` ispod 3:1, zato je blaga, a glavna granica je linija „sada" (`--grafik-sada`: `#475569` / `#cbd5e1`, 6,7:1 i više).
  - Skripta `provjeri_boje.py` sada provjerava i sivu, sve stubiće na sjenci i liniju „sada" u obje teme; sve prolazi.
  - Mapa bez blijeđenja poništava raniju odluku (0,6 → 0,8 u D2); tim će je pogledati.
- Ograničenja i poznati problemi:
  - EEA boje vazduha (npr. tirkizna „Dobar" `#50f0e6`) su propisane i nisu mijenjane; na bijeloj kartici imaju slab kontrast, zato je kategorija uvijek napisana i u oznaci i u tooltipu.
- Provjera: obje teme, 1536×864 i 375 px (bez bočnog skrola), Moj dan i mapa; u pikselima grafika nema poluprovidnih površina (samo zaglađene ivice), na mapi sve države imaju `fill-opacity` 1; konzola bez grešaka.
- Za odbranu (2–3 stvari):
  - Zašto se prošlost ne pokazuje blijeđenjem boje i kako je sad pokazana.
  - Šta mjeri ΔE i zašto se provjerava i sa simulacijom daltonizma, a ne samo za normalan vid.
  - Zašto kontrast 3:1 za stubiće (grafički oblici), a 4,5:1 za tekst.

## Izmjene dizajna, D5: početna stranica – urađeno (2026-12-09)
- Šta radi:
  - **Rute:** nova početna je `/`, mapa je na `/mapa`. Logo vodi na `/`; meni ima 7 stavki u jednom redu: Početna, Mapa, Moj dan, Vijesti, Zagonetka, Lekcije, Kviz. „Uskoro" stranice i 404 vode „Nazad na početnu".
  - **Stari linkovi** (`/?drzava=MNE&rezim=sada`, `/?drzava=MNE`, `/?rezim=sada`) se preusmjeravaju na `/mapa` sa potpuno istim upitom (`frontend/src/staraAdresa.js`, `<Navigate replace>`, pa dugme „nazad" ne vraća na staru adresu). Adresa `/` bez parametara mape ostaje početna.
  - **Prvi ekran (skica 5A2):** lijevo oznaka „Zelena agenda · 40 evropskih država", naslov (Space Grotesk), rečenica, dugmad „Otvori mapu →" (tirkizno) i „Moj dan", tri brojke (40 država · 15 pokazatelja · svaki sat struja i vazduh uživo); desno animirana mapa Evrope u SVG-u; ispod natpis „CO₂ po stanovniku, 2025. · plavo bolje, crveno lošije od prosjeka EU (5,36 t). Izvor: …".
  - **Animacija mape:** države se boje jedna po jedna od zapada ka istoku (po centru najvećeg dijela države), 55 ms razmaka, svaka 0,4 s iz sive (`--mapa-neutralno`, u tamnoj temi `#243041`), ukupno oko 2,5 s; Crna Gora posljednja: oboji se, preko nje jednom prođe kos bijeli odsjaj s lijeva na desno (~1 s, `clipPath` u obliku Crne Gore), zatim ostane blag sjaj u njenoj boji. Bez kruga, pulsiranja i natpisa. Samo CSS/SVG.
  - **Ispod:** tri kartice-ulaza: Mapa Evrope, Moj dan, Pogodi državu (vodi na postojeću stranicu „uskoro").
- Glavni fajlovi: `frontend/src/stranice/StranicaPocetna.jsx`, `frontend/src/komponente/MapaPocetne.jsx`, `frontend/src/mapaPocetne.js` (projekcija i pojednostavljenje), `frontend/src/staraAdresa.js`, `frontend/src/App.jsx`, `frontend/src/komponente/GornjaTraka.jsx`, `frontend/src/App.css`, `frontend/testovi/pocetna.test.js`.
- Endpointi: bez novih; početna koristi `GET /api/mapa/co2_po_stanovniku` i statički `granice_evrope.geojson`.
- Odluke i zašto:
  - **Početna ne čeka backend** (na besplatnom planu spava 30–60 s): tekst, dugmad i kartice su u samom JS paketu; siva mapa se crta iz statičkog GeoJSON-a (isti fajl kao velika mapa, keširan u pregledaču); bojenje krene kad stigne `/api/mapa/co2_po_stanovniku`. Ako zahtjev ne uspije, mapa ostaje siva sa natpisom „40 evropskih država", bez poruke o grešci.
  - **Brojke 40 i 15 su konstante** (provjereno: `/api/drzave` vraća 40 država, `/api/pokazatelji` 15 pokazatelja), da se ne čeka backend.
  - **Mapa bez Leaflet-a:** Merkatorova projekcija u SVG putanje; izbačene tačke bliže od 1,4 jedinice (oko 1 px na ekranu), ~70 KB putanja umjesto 13.700 tačaka; dijelovi država čiji je centar van okvira Evrope (Svalbard, Jan Majen, Kanari, Azori, Madeira, Francuska Gvajana) se ne crtaju.
  - **`prefers-reduced-motion`:** CSS isključuje sve animacije mape; države su odmah obojene, sjaj oko Crne Gore odmah vidljiv, odsjaj se ne prikazuje. Pomjeranje kartica-ulaza na hover je takođe isključeno.
  - **Hosting:** `render.yaml` već ima rewrite `/*` → `/index.html` za Render Static Site, pa `/mapa`, `/mapa?drzava=MNE` i stari linkovi rade i posle osvježavanja stranice.
  - Iz skice nije preuzeto dugme „Ponovi animaciju" (tekst D5 ga ne traži), a meni ima i „Kviz" (odluka iz D1).
- Ograničenja i poznati problemi:
  - Crna Gora je na ovoj mapi mala (~10 px), pa je odsjaj kratak i diskretan.
  - Ako podaci stignu kasno (backend se budi), animacija krene tada.
- Provjera: obje teme, 1536×864 i 375 px (bez bočnog skrola); tok animacije mjeren bojama država svakih ~0,45 s (≈15 država u sekundi, Crna Gora posljednja, sjaj na kraju); blokiran backend (siva mapa, bez greške); `prefers-reduced-motion` (sve obojeno odmah, bez animacija); `/?drzava=MNE&rezim=sada` → `/mapa?drzava=MNE&rezim=sada` sa panelom Crne Gore i režimom „uživo"; `/mapa?drzava=SRB` direktno; meni u jednom redu; konzola bez grešaka. Frontend testovi: 29 (6 novih za početnu).
- Za odbranu (2–3 stvari):
  - Kako početna radi kad backend spava i zašto se ne prikazuje greška.
  - Kako stari link `/?drzava=MNE` dolazi do mape (React Router `Navigate` + rewrite na `index.html` na Renderu).
  - Kako je napravljena animacija bez biblioteke (CSS `animation-delay` po državi, `clipPath` za odsjaj) i šta se dešava uz `prefers-reduced-motion`.

## Dorada mape i početne prije D6 – urađeno (2026-12-09)
- Šta radi:
  - **Blijeđenje ostalih država** kad je jedna izabrana vraćeno je na vrlo blago: neprozirnost **0,9** (bilo 0,6 → 0,8 u D2, pa bez blijeđenja). Hatch država bez podatka blijedi isto.
  - **„Cijela Evropa"** poništava izabranu državu: nema obrisa, panel se zatvara, kartica na telefonu nestaje, `?drzava` se uklanja iz adrese; pogled ide na cijelu Evropu. **„Zapadni Balkan"** zadržava izabranu državu ako je u regionu (ALB, BIH, MNE, MKD, SRB, XKX), a inače poništava izbor kao gore; pogled ide na Zapadni Balkan (ne skače na početni pogled kao pri zatvaranju panela).
  - **Početna:** uklonjen natpis ispod animirane mape; veličina mape ista. Godina, značenje boja i izvor su u `<title>` SVG-a (čitač ekrana i oblačić pri prelasku mišem), da podatak i dalje ima izvor.
- Glavni fajlovi: `frontend/src/komponente/Mapa.jsx`, `frontend/src/pogledMape.js` (novo), `frontend/testovi/pogledMape.test.js` (novo), `frontend/src/komponente/MapaPocetne.jsx`, `frontend/src/App.css`, `backend/skripte/provjeri_boje.py`, `docs/dizajn.md`.
- Endpointi: bez izmjena.
- Odluke i zašto:
  - **Blijeđenje 0,9 je jedini izuzetak** od pravila „boje podataka se nikad ne blijede" (`docs/dizajn.md`). `provjeri_boje.py` čita `IZBLIJEDJELO` iz `Mapa.jsx` i provjerava boje mape pomiješane sa bojom mora (kao što ih SVG crta):

    | Provjera (ostale države, 0,9) | Svijetla | Tamna | Cilj |
    |---|---|---|---|
    | daltonizam, najmanja ΔE (sve grupe mape) | 9,9 | 9,5 | ≥ 8 – prolazi |
    | normalan vid, „bolje" / „blizu prosjeka" | 15,0 | 15,2 | ≥ 15 – granica |
    | normalan vid, „blizu cilja" / „nema cilja" (Put do 2030) | 14,4 | 14,2 | ≥ 15 – malo ispod |
    | „blizu prosjeka" / „lošije", normalan vid / deuteranopija | 19,9 / 16,7 | 20,2 / 16,7 | prolazi |

    Par „blizu cilja" / „nema cilja" je i bez blijeđenja samo 15,2, pa ga svaka vidljiva neprozirnost (i 0,95) spusti ispod 15; druga žuta za „blizu cilja" nije našla rješenje bez mijenjanja više boja palete. **Tim je prihvatio** mali manjak za normalan vid jer za daltoniste sve prolazi; paleta se ne mijenja. Skripta ga prijavljuje kao **upozorenje** (izlazni kod i dalje 0), uslov za daltoniste ostaje obavezan.
  - Pravilo „šta ostaje izabrano" je u čistoj funkciji `izborPoslePogleda` (4 testa), a Leaflet dio samo zove nju.
  - Nova pravila rada (pokretanje aplikacije, kada pregledač) upisana su u pravila rada na projektu.
- Ograničenja i poznati problemi:
  - **Aplikacija (`pokreni.py`) se tokom rada tri puta ugasila.** Uzrok koliko smo utvrdili:
    - prvi put je ugašena jer je računaru ponestalo memorije (zvanična poruka);
    - Chrome bez ekrana za provjere se pokreće iz skripte i gasi **samo po svom PID-u** (`chrome.kill()` na procesu koji je skripta pokrenula); ništa se ne gasi po imenu. Provjereno: posle pokretanja i gašenja Chrome-a aplikacija radi dalje;
    - izmjena fajla u `backend/` (npr. `skripte/provjeri_boje.py` ili njegov `__pycache__`) pokreće `uvicorn --reload`; to se zaglavi (poznato, vidi D2), ali backend nije pao u probi;
    - najvjerovatniji uzrok je **manjak memorije**: svaki Chrome bez ekrana sa mapom troši nekoliko stotina MB, a zaglavljeni reload ostavlja dva procesa backenda. Kad jedan dio (backend ili Vite) padne, `pokreni.py` namjerno gasi i drugi („… se ugasio (kod N)"), pa ne rade oba porta.
    - Mjere: pregledač samo kad je potrebno i jedan po jedan; aplikacija se sada pokreće sa logom, pa se sljedeći put vidi tačan kod i poruka.
- Provjera: 33 frontend testa (4 nova), build bez grešaka, `provjeri_boje.py` (prolazi, 3 upozorenja za normalan vid kod blijeđenja); u pregledaču: Njemačka → „Zapadni Balkan" poništava izbor, Crna Gora → „Zapadni Balkan" ostaje, „Cijela Evropa" poništava (i na telefonu), ostale države 0,9, izabrana 1; početna bez natpisa; konzola bez grešaka.
- Za odbranu (2–3 stvari):
  - Zašto je blijeđenje 0,9 izuzetak i šta pokazuju brojke ΔE za normalan vid i za daltoniste.
  - Šta radi „Zapadni Balkan" sa izabranom državom van regiona i zašto mapa tada ne skače na početni pogled.

## Izmjene dizajna, D6: provjera i kraj – urađeno (2026-12-09)
- Šta radi:
  - **Puna provjera** svih stranica (Početna, Mapa godišnje, Mapa „Put do 2030", Mapa „Sada", Moj dan, Vijesti, Zagonetka, Lekcije, Kviz, 404) u **tamnoj i svijetloj temi**, na **1536×864 i 375×800**: 40 kombinacija, nigdje vodoravni skrol, nema grešaka u konzoli ni poruka o grešci na ekranu.
  - **Ispravka nađena u provjeri:** u panelu „Sada" dugme za zatvaranje (X) je bilo ispod naziva države; sada zaglavlje izgleda kao panel države iz D3 (naziv i oznaka „Uživo" u redu, X desno), pa je i panel niži za jedan red.
  - **`docs/dizajn.md`** opisuje novo stanje: boje podataka (tabela za obje teme), koraci mape, tirkizna samo za interfejs, Space Grotesk, šrafura, renderer, kartice panela, „Kako računamo?", početna, blijeđenje 0,9 kao izuzetak, nova pravila provjere; uklonjeni zastarjeli dijelovi (dugme „Prijava", „neutralno siva" za države bez podatka, uvijek vidljiv „Kviz o ovoj državi").
- Glavni fajlovi: `frontend/src/komponente/PanelSada.jsx`, `docs/dizajn.md`, `docs/napredak.md`.
- Endpointi: bez izmjena.
- Odluke i zašto – šta je odstupilo od `izmjene-dizajna.md`:
  - **D1:** istaknuti blok (Vremenska mašina, „Najbolji vazduh danas") je tamnoplav, ne tirkizni (tirkizna nije za podatke). Crvena za oblike u svijetloj temi je `#9F1239`, tamnija od tražene nijanse, jer je `#E11D48` za deuteranopiju skoro ista kao zelena.
  - **D2:** blijeđenje ostalih država je na kraju **0,9** (D2 je tražio „malo izblijede"; prvo 0,8, pa bez blijeđenja, pa 0,9). Dva para legende su za normalan vid malo ispod 15 (14,2–15,0), tim je to prihvatio. „Premalo podataka" i „nema podatka" u „Put do 2030" imaju isti znak (šrafura), razlikuju se tekstom.
  - **D3:** Vremeplov smije da se skroluje u panelu na manjim ekranima (dogovoreno uz doradu za 1366×768).
  - **D4:** umjesto „Noću je…" iz skice piše „U najprljavijim satima (…)…", jer najprljaviji sati nisu uvijek noću; kartica pokazuje najčistiji period od sadašnjeg sata (sada / danas / sjutra), što D4 nije tražio, ali je tim tražio posle pregleda. Prošli sati na grafiku nisu izblijeđeni (linija „sada" i sjenka), po zahtjevu tima zbog daltonizma.
  - **D5:** bez dugmeta „Ponovi animaciju" (tekst ga ne traži) i bez natpisa ispod mape početne (tim tražio); meni ima 7 stavki sa „Kviz" na kraju.
  - **D6:** dokument kaže „push tek kad korisnik kaže" – tim je to rekao u istoj poruci kao D6.
- Ograničenja i poznati problemi: provjera izgleda je urađena snimcima iz pregledača bez ekrana; boje i kontrast su provjereni skriptom, a ne okom. Animacije nisu mjerene u D6 (provjerene u D5).
- Provjera: backend 309 testova, frontend 33 testa, build bez grešaka, `provjeri_boje.py` prolazi (3 prihvaćena upozorenja).
- Provjera na hostingu (posle push-a, nova verzija objavljena za ~30 s): sve rute (`/`, `/mapa`, `/moj-dan`, nepostojeća) vraćaju 200 (rewrite na `index.html`); ponovno učitavanje na `/mapa` radi; `/?drzava=MNE&rezim=sada` vodi na `/mapa?drzava=MNE&rezim=sada` sa otvorenim panelom; početna se oboji (CO₂, 2025.); Moj dan sa podacima; obje teme, 1536 i 375 px, bez vodoravnog skrola i grešaka u konzoli. API je u trenutku provjere bio budan (0,4 s), pa je buđenje simulirano: dok zahtjevi ka API-ju čekaju (9 s) i kad su blokirani, početna ostaje siva, bez poruke o grešci i bez greške u konzoli.
- Za odbranu (2–3 stvari):
  - Zašto plavo-crvena mapa i kako `provjeri_boje.py` provjerava daltonizam (simulacija Machado, ΔE OKLab).
  - Zašto tirkizna samo za interfejs, a zelena/crvena za podatke.
  - Zašto početna ne čeka API, šta je `prefers-reduced-motion` i zašto Leaflet renderer crta cijelu Evropu (padding).

## Turska kao 41. država – urađeno (2026-12-09)
- Šta radi: Turska je nova država na mapi (svi režimi), u panelu, „Put do 2030", „Vremenskoj mašini", „Moj dan" (Ankara), vijestima i na animiranoj mapi početne. Svi tekstovi koji su pisali 40 država sada pišu 41.
- **Kriterijum za izbor država** (upisan i u `docs/specifikacija.md`, 1.1): sve članice EU, sve države kandidati (uključujući Zapadni Balkan), EFTA osim Lihtenštajna i Ujedinjeno Kraljevstvo. Turska je kandidat i nedostajala je. UK je na mapi jer je bila članica EU do 2020, dio je evropskog energetskog sistema i povezuje sistem trgovine emisijama sa EU (vidi „Za odbranu"). Namjerno izostavljeni: Lihtenštajn (premali, nema sopstvene podatke o struji jer je dio švajcarske zone, Eurostat ima malo podataka), Jermenija (nije kandidat, samo posmatrač u Energetskoj zajednici), Bjelorusija, Rusija i Azerbejdžan (van okvira Zelene agende, bez podataka Eurostata i ENTSO-E), Andora, Monako, San Marino i Vatikan (bez podataka).
- Glavni fajlovi: `data/drzave.csv` (Turska: `TR` za Eurostat, `TUR` za World Bank, OWID i Natural Earth, EIC `10YTR-TEIAS----W`, status kandidat, zona `Europe/Istanbul`), `data/gradovi.csv` (Ankara, GeoNames 323786), `data/vijesti_kljucne_rijeci.csv`, `frontend/public/granice_evrope.geojson` (Turska dobila `iso3`), `backend/skripte/pripremi_granice.py` i `pripremi_gradove.py` (Turska više nije sivi susjed; Ankara na listi), `backend/app/api/pokazatelji.py` (razlog bez podatka), tekstovi početne (`StranicaPocetna.jsx`, `MapaPocetne.jsx`), testovi.
- Endpointi: bez novih; `/api/drzave` vraća 41 državu, `/api/mapa/udio_oie_u_bruto_potrosnji` za Tursku vraća razlog „Eurostat ne objavljuje ovaj pokazatelj za Tursku.".
- Provjera ENTSO-E (kao `provjeri_eic.py`, samo za EIC `10YTR-TEIAS----W`, 9. 12. 2026): **nema ništa** – ni proizvodnje po izvorima (ni juče, ni prije 30 ni 365 dana), ni prognoze potrošnje, ni prognoze vjetra i sunca („No matching data found"). Zato je `izvor_struje` prazan, a razlog „ENTSO-E ne objavljuje proizvodnju struje po izvorima za Tursku." (kao Island; Malta i Ukrajina imaju isti mehanizam). EIC kod ostaje upisan u tabeli, ali se ENTSO-E za Tursku ne pita (pita se samo za `izvor_struje = entsoe`).
- Godišnji podaci za Tursku (lokalni uvoz 9. 12. 2026): **14 od 15 pokazatelja**.
  - OWID: CO₂ po stanovniku i ukupno, udio OIE/uglja/fosilnih u struji, ugljenični intenzitet struje (2000–2025), gasovi staklene bašte po stanovniku i udio OIE u energiji (2000–2024);
  - World Bank: stanovništvo, BDP po stanovniku (2000–2025), šume (2000–2024), PM2.5 (2000–2023);
  - Eurostat: komunalni otpad po stanovniku (2000–2024, ne samo od 2010), stopa reciklaže samo **2016–2021**; **udio OIE u bruto finalnoj potrošnji (`nrg_ind_ren`) nema uopšte**.
- Odluke i zašto:
  - **Šrafura za udio OIE:** isti mehanizam kao za UK, ali samo za taj jedan pokazatelj (`EUROSTAT_BEZ_POKAZATELJA` u `pokazatelji.py`), jer ostale Eurostat tabele Turska ima.
  - **„Put do 2030":** bez cilja u `ciljevi.csv` (Turska je u Energetskoj zajednici samo posmatrač, a cilj EU je samo za članice), pa status „nema cilja" i tekst „Turska nema obavezujući cilj obnovljivih izvora u okviru EU ili Energetske zajednice" – tekst odgovara i kandidatu. Kako Turska nema ni Eurostat udio OIE, broj se ne prikazuje.
  - **GeoJSON nije ponovo preuzet:** Turska je u fajlu već bila (kao sivi susjed), pa joj je samo upisan `iso3 = TUR`; ostale granice su bajt po bajt iste. Povezivanje preko `ADM0_A3 = TUR` (skripta).
  - **Okvir mape nije mijenjan.** Početna (SVG): okvir je isti (600 × 556), Turska staje cijela. Velika mapa: na računaru se početni pogled i „Cijela Evropa" prilagođavaju visini, pa se vidi i cijela Turska; na telefonu (uzak ekran) „Cijela Evropa" ide do 42° istočno, pa je krajnji istok Turske (oko 3°, kod jezera Van) odsječen, isto kao Gruzija od ranije; početni pogled na telefonu (5–33° istočno) pokazuje samo zapad Turske. Tim odlučuje da li to treba mijenjati.
  - **Klase boja:** ne računaju se iz podataka nego prema prosjeku EU (agregat EU27 iz izvora) sa fiksnim pragovima ±10 % i ±30 %, pa ih Turska nije pomjerila. Rang („X. od N") se računa iz broja država sa podatkom, pa je N sada do 41.
  - **Moj dan, Ankara:** `Europe/Istanbul` je UTC+3 cijele godine (bez ljetnjeg računanja), pa lokalna ponoć pada u 21:00 UTC i svaki dan ima 24 sata (test `test_vrijeme.py`). Blok „Struja" piše razlog (nema ENTSO-E), vazduh radi (Open-Meteo, 68 gradova).
  - **Vijesti:** pojmovi Turkey, Türkiye, Turkiye, Turkish, Ankar*, Istanbul*, Tursk*/tursk*. „Turkey" sa velikim slovom ne pogađa „turkey" (ćurka); izuzetak „Istanbul Convention" / „Istanbulsk* konvencij*" (konvencija Savjeta Evrope). U lokalnoj bazi (102 vijesti posle osvježavanja 9. 12.) nijedna nije označena kao Turska, ni lažno, pa `vijesti_preskoci.csv` nije mijenjan.
  - **Zagonetka** još ne postoji (nema redosljeda), pa nema problema sa determinisanošću; Turska će biti u skupu, a za „Pomoć" status je kandidat. Napomena za taj korak: nagovještaj „udio OIE" za Tursku mora biti iz OWID-a (u struji ili u energiji), jer Eurostat udio nema.
- Ograničenja i poznati problemi: za Tursku nema struje uživo (ni režim „Sada" za OIE/intenzitet, ni „Tvoja utičnica"). Reciklaža se prikazuje za 2021. (posljednja godina). Na hostingu Turska ima godišnje podatke tek posle `uvoz_godisnjih.py --neon` (tabele iz `data/` se same sinhronizuju pri pokretanju).
- Provjera: backend 321 test (bilo 309; novi: razlozi za Tursku, kandidat bez struje, vremenska zona, ključne riječi), frontend 33 testa (početna mapa: 41 država, Turska između Kipra i Gruzije), build bez grešaka; endpointi pozvani na lokalnoj bazi. Izgled u pregledaču provjerava tim.
- Provjera na hostingu (9. 12. 2026, posle push-a i `uvoz_godisnjih.py --neon`): `/api/drzave` vraća 41; Turska na mapi CO₂ 5,54 t (2025), rang 27. od 41; za udio OIE razlog „Eurostat ne objavljuje ovaj pokazatelj za Tursku."; „Put do 2030" `nema_cilja`; „Moj dan" vraća Ankaru (Europe/Istanbul), razlog za struju i vazduh (EAQI 58, umjeren); GeoJSON na frontendu ima 41 državu. Okvir mape ostaje (tim prihvatio odsječen istok Turske na telefonu, kao Gruziju).
- Za odbranu (2–3 stvari):
  - Zašto nema Bjelorusije, a ima Turske (kriterijum: EU + kandidati + EFTA bez Lihtenštajna + UK).
  - Zašto je UK na mapi: Velika Britanija je bila članica EU do 2020, dio je evropskog energetskog sistema, a UK i EU su 20.11.2026. završili pregovore o povezivanju sistema trgovine emisijama (dozvole važe u oba sistema od 1.1.2028). Zato je na mapi iako za nju ne važe obaveze Zelene agende; gdje Eurostat nema njene podatke, prikazana je šrafura.
  - Zašto Turska nema podatak za udio OIE u bruto potrošnji (Eurostat ga ne objavljuje za Tursku), kako se to vidi na mapi (šrafura sa razlogom) i zašto „Put do 2030" za Tursku piše „nema cilja".
  - Zašto je za Tursku `izvor_struje` prazan iako ima EIC kod, i kako se računa ponoć u Ankari (UTC+3, bez ljetnjeg računanja).

## Gornja traka bez prozirnosti – urađeno (2026-12-09)
- Šta radi: gornja traka (logo, meni Početna, Mapa, Moj dan, Vijesti…, dugme za temu) pri skrolovanju ima punu boju pozadine stranice, pa se sadržaj više ne nazire kroz nju.
- Glavni fajlovi: `frontend/src/App.css` (`.gornja-traka`: `background: var(--bg)`, uklonjen `backdrop-filter: blur`), `docs/dizajn.md`.
- Endpointi: bez izmjena.
- Odluke i zašto: tim je tražio punu boju umjesto poluprozirne (82 % / 80 %) sa zamućenjem. Uzeta je `--bg` (ista kao pozadina stranice) u obje teme, da traka izgleda isto kao prije kad je stranica na vrhu. Promjenljiva `--traka-pozadina` ostaje samo za natpis izvora na mapi (Leaflet), koji je i dalje blago proziran.
- Ograničenja i poznati problemi: nema.
- Provjera: frontend 33 testa, build bez grešaka, `provjeri_boje.py` prolazi. Izgled provjerava tim (obje teme).
- Za odbranu (2–3 stvari):
  - Šta je `position: sticky` i zašto traka ostaje gore pri skrolovanju.
  - Zašto je boja trake CSS promjenljiva (`--bg`) i kako se time sama mijenja u tamnoj temi.

## Izmjene E1–E3: izvori na jedan klik, manja legenda – urađeno (2026-12-09)
- Šta radi: manje teksta na ekranu, a ništa se ne briše. Izvori, kodovi skupova, metode i ograničenja su iza dugmeta „Izvori ⓘ", koje otvara mali prozorčić (popover) uz dugme. Vrijeme podatka (godina, „Ažurirano …", „Preuzeto …") ostaje vidljivo uz brojke.
  - **E1 – Vremeplov:** pasus „Ilustracija, ne predviđanje … Izvor: Our World in Data …" prešao je u „Izvori ⓘ" na dnu kartice. Vidljivi su okvir „Vremenska mašina" sa rečenicom o uzoru, grafik i red „Na tom nivou bile su i države: …".
  - **E2 – jedno dugme „Izvori ⓘ" po bloku:**
    1. Ispod mape, godišnji pokazatelji: vidljivo „Prosjek EU (EU27): 5,36 t (2025)" + „Izvori ⓘ" + „Prikaži kao tabelu" (u istom redu kad stane). U prozorčiću: posljednja dostupna godina po državama, pragovi boja, izvor.
    2. Ispod mape, Put do 2030: vidljivo „EU27: 26,2 % (2025.) naspram cilja 42,5 % – kasni". U prozorčiću: blizu cilja/kasni (3 p.p.), vrste ciljeva, pretpostavka o tempu, izvor i link ka pravnom aktu za cilj EU.
    3. Ispod mape, Sada (struja): vidljivo „Prosjek EU: 264 g CO₂/kWh (21–22 h) · ažurirano danas u 23:01". U prozorčiću: broj članica, ponderisanje proizvodnjom, posljednji potpuni sat, države koje kasne, izvori i licence, vremenska zona.
    4. Ispod mape, Sada (vazduh): vidljivo „Ažurirano danas u 23:01". U prozorčiću: tekući sat u glavnom gradu, procjena modela CAMS ~11 km, izvor, vremenska zona.
    5. Panel, Trend: definicija pokazatelja i izvor u prozorčiću.
    6. Panel, Pregled u režimu Put do 2030: vidljivo „Cilj: obavezujući cilj (Energetska zajednica)". Pravni akt (link) i objašnjenje NECP doprinosa su u prozorčiću.
    7. Panel, Sada (struja): napomena o kašnjenju uz brojku i „Preuzeto danas u 23:01" ostaju vidljivi. Izvor i „Računa se samo proizvodnja u državi…" su u prozorčiću.
    8. Panel, Sada (vazduh): oznaka „procjena" uz brojku i „Preuzeto …" ostaju vidljivi; izvor je u prozorčiću.
  - **E3 – manja legenda na desktopu:**
    - Godišnji pokazatelji i struja u režimu „Sada": naslov u jednom redu („CO₂ po stanovniku · prema prosjeku EU"), jedan red od pet kvadratića, „bolje"/„lošije" na krajevima, a u istom redu šrafura + „nema podatka".
    - Put do 2030 i vazduh: riječi ostaju, ali u dvije kolone, sitnijim fontom i bez podnaslova.
    - Na telefonu legenda ostaje ispod mape kao ranije.
- Glavni fajlovi: `frontend/src/komponente/Izvori.jsx` (zajednička komponenta), `frontend/src/prozorcic.js` (položaj prozorčića, čista funkcija), `frontend/testovi/prozorcic.test.js`, `frontend/src/komponente/VremenskaMasina.jsx`, `frontend/src/App.css` (`.dugme-izvori`, `.prozorcic-izvori`, `.red-izvori`, `.mapa-opis`); E2: `Legenda.jsx` (`OpisMape`/`IzvoriMape`, `OpisSada`/`IzvoriSada`), `LegendaPuta.jsx` (`OpisPuta`/`IzvoriPuta`), `StranicaMapa.jsx`, `PanelDrzave.jsx`, `PutDo2030.jsx`, `PanelSada.jsx`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - Dugme se zove „Izvori" sa ikonicom ⓘ (kraće od „Izvori i napomene"); naslov u prozorčiću je „Izvori i napomene". Dugme ima isti stil kao „Kako računamo?" (ista ikonica `Info`, boja i debljina), ali se sadržaj otvara u prozorčiću, a ne ispod dugmeta, da ne pomjera ostatak bloka. „Moj dan" i njegov „Kako računamo?" nisu dirani.
  - Otvara se klikom, ne prelazom mišem (telefon nema prelaz mišem). Zatvara se klikom van njega, ponovnim klikom na dugme, dugmetom X i tasterom Esc.
  - Pristupačnost: `<button aria-expanded aria-controls>`; fokus ide u prozorčić i vraća se na dugme pri zatvaranju. Tab sa posljednjeg elementa u prozorčiću ga zatvara i nastavlja na element posle dugmeta.
  - Prozorčić se crta na kraju stranice (React portal, `position: fixed`). Kartice i animacija pojave imaju CSS `transform`, a unutar njega `fixed` ne radi kako treba. Panel ima i svoj skrol, koji bi odsjekao prozorčić.
  - Položaj računa `prozorcic.js`: ispod dugmeta, a iznad samo ako ispod nema mjesta. Do 600 px širine prozorčić je pune širine ekrana (8 px margine), pa na 375 px ne može izaći van ekrana. Na širem ekranu je širok do 340 px. Pri skrolu i promjeni veličine prozora položaj se ponovo računa.
  - Linkovi u prozorčiću (`LinkIzvora`) otvaraju se u novoj kartici sa `rel="noopener noreferrer"`.
  - U Vremeplovu je dugme vidljivo za svaki odgovor (i kad uzor nije nađen), jer izvor važi uvijek; napomena „Ilustracija, ne predviđanje" je samo kad postoji uzor, kao i do sada.
  - Dodatna mjesta (E2):
    - Panel, Sada (struja) kad država nema podatke („Izvor: …" ispod razloga) – izvor je u prozorčiću.
    - Kartica Trend u režimu Put do 2030: link ka pravnom aktu cilja EU iz rečenice „EU kao cjelina …" i dugme „Kako je procijenjeno?" spojeni su u jedno „Izvori ⓘ" (pretpostavka, izvor podataka, pravni akt), po pravilu „jedno dugme po bloku".
  - Mapa na početnoj stranici ima izvor samo u SVG naslovu (`<title>`, vidi se pri prelazu mišem), ne kao tekst na ekranu, pa nije dirana.
  - Red ispod mape sada se prelama (`flex-wrap`) i na telefonu, umjesto da ide u kolonu; „Prikaži kao tabelu" je uvijek desno.
  - U prozorčiću „Put do 2030" ispod mape umjesto kratke rečenice „Procjena uz pretpostavku da se tempo nastavlja" stoji puna pretpostavka iz API-ja (prozor do 10 godina, linearni trend, najmanje 5 godina podataka).
  - E3:
    - Pragovi (± 10 %, 10–30 %, > 30 %) su u `title` i `aria-label` svakog kvadratića, sa smjerom („bolje: 10–30 % ispod prosjeka EU" za CO₂, „iznad" za OIE). Tekst pravi `opisKlase` u `formati.js`, iz istih pragova kao bojenje, i ima test.
    - „Manje je bolje" / „veće je bolje" je u `title` naslova i u `aria-label` legende, ne kao vidljiv tekst. „Bolje"/„lošije" na krajevima skale već kažu smjer.
    - Legenda ima dvije varijante u istom elementu (`.legenda-telefon` i `.legenda-desktop`), a CSS bira jednu na granici od 900 px (ista granica na kojoj legenda prelazi ispod mape). Tako telefon ostaje nepromijenjen.
    - Kod vazduha je „procjena modela" u naslovu legende umjesto u podnaslovu, jer procjena mora biti označena.
    - Napomena „Blizu cilja: do 3 p.p. …; kasni: više od 3 p.p." izašla je iz legende Put do 2030, i na telefonu. Sada je u `title` kategorija „blizu cilja" i „kasni" i u „Izvori ⓘ" ispod mape.
    - Legenda ostaje preko mape, u donjem lijevom uglu (tražena varijanta).
- Provjera (9. 12. 2026): Chrome bez ekrana, samo mjerenja, bez snimaka. Obje teme, 1536 i 375 px, svih 8 režima mape (4 godišnja, Put do 2030, Sada: OIE, intenzitet, vazduh) i sve kartice panela (za CO₂ i za Put do 2030, i panel „Sada").
  - Za svako dugme „Izvori": prozorčić se otvara, fokus je u njemu, cijeli je u ekranu (na 375 px 359 px širok, od x = 8), Esc ga zatvara i vraća fokus na dugme, klik van njega ga zatvara, linkovi imaju `target="_blank"` i `noopener`.
  - Legenda na desktopu je 220–350 × 60 px (skala) i 260–303 × 100 px (kategorije), ranije oko 240 × 150 px. Prelaz mišem preko njene površine: u početnom pogledu ispod nje nije nijedna država, a u pogledu „Zapadni Balkan" samo Italija.
  - Konzola bez grešaka.
  - Provjera je našla grešku: fokus nije ulazio u prozorčić, jer je pozvan dok je prozorčić još bio nevidljiv (prije mjerenja položaja). Popravljeno: fokus ide u prozorčić kad dobije položaj.
- Ograničenja i poznati problemi: prozorčić nije modalan (ostatak stranice radi dok je otvoren). Legenda za „Udio OIE u bruto finalnoj potrošnji energije" je najšira (350 px), jer je naslov u jednom redu.
- Za odbranu (2–3 stvari):
  - Zahtjev „uz svaki podatak izvor i vrijeme" i dalje važi: vrijeme je uvijek vidljivo, izvor je na jedan klik u istom bloku.
  - Zašto klik, a ne prelaz mišem (telefon), i zašto portal (`transform` na roditelju i skrol panela).
  - Zašto legenda ne smije izgubiti „nema podatka": bijela država bi inače izgledala kao „blizu prosjeka" ili kao greška; šrafura i isprekidana ivica su isti znak kao na mapi.
  - Zašto riječi ostaju u legendi vazduha i „Put do 2030": to su kategorije sa značenjem (EEA indeks, status cilja), a ne skala bolje/lošije prema EU; boja bez riječi ne bi bila dovoljna (pravilo iz D1, i zbog daltonista).

## Izmjena F1: „Sitne čestice (PM2.5)" razumljivo korisniku – urađeno (2026-12-10)
- Šta radi: korisnik ranije nije znao šta je PM2.5, šta znači µg/m³ ni da li je 18,5 mnogo, a jedino poređenje je bilo sa prosjekom EU, koji se u panelu nije vidio.
  - **Naziv:** dugme iznad mape i pločica u Pregledu „Sitne čestice"; legenda „Sitne čestice (PM2.5) · prema prosjeku EU"; tabela „Sitne čestice (PM2.5) (µg/m³)"; grafik u kartici Trend „Sitne čestice (PM2.5) kroz godine, µg/m³"; u panelu iznad brojke „Sitne čestice u vazduhu (PM2.5) · 2023.". Tooltip mape pokazuje samo državu i vrijednost (bez naziva pokazatelja), pa tamo nije bilo šta da se mijenja. Režim „Sada" i Moj dan nisu dirani („Vazduh").
  - **Okvir u zaglavlju panela** (samo za Sitne čestice i samo kad država ima podatak; Kosovo nema, pa nema ni okvira): rečenica „Sitna prašina i čađ u vazduhu koji udišemo. Najviše dolazi od grijanja na drva i ugalj i od saobraćaja." sa dugmetom ⓘ desno; skala od 0 do 25 µg/m³ sa crticama na 5 (preporuka SZO) i 10 (granica EU od 2030.), isprekidanom linijom prosjeka EU i tačkom države u boji poređenja sa EU (kao čip); ispod skale brojevi 0, 5, 10 i vrijednost države; zatim tri reda objašnjenja („5 – zdrav vazduh …", „10 – najviše dozvoljeno u EU od 2030.", „11,0 – prosjek EU (2023.)").
  - **ⓘ → „Izvori i napomene":** podatak (World Bank, link na indikator `EN.ATM.PM25.MC.M3`, prosjek države ponderisan brojem stanovnika, procjena modela), orijentiri (SZO 2021: 5 µg/m³; Direktiva (EU) 2024/2881: 10 µg/m³ od 2030, do tada 25; poređenje okvirno), napomena da se procenat računa iz nezaokruženih vrijednosti i, ispod crte, „Ovo je godišnji prosjek. Vazduh danas u tvom gradu: Moj dan →".
- Glavni fajlovi: `frontend/src/komponente/OkvirPm25.jsx` (okvir), `frontend/src/skalaPm25.js` (kraj skale, položaji, sakrivanje brojeva koji se preklapaju; čiste funkcije) i `frontend/testovi/skalaPm25.test.js`, `frontend/src/komponente/Izvori.jsx` (nova opcija `samoIkona`), `PanelDrzave.jsx`, `tekstovi.js` (`KRATKI_NAZIVI`, `NAZIVI_U_PANELU`), `backend/app/pokazatelji.py` (naziv „Sitne čestice (PM2.5)"; u bazu ide pri pokretanju backenda, `sinhronizuj_referentne_tabele`), `App.css`, `index.css` (`--skala-*`), `backend/skripte/provjeri_boje.py` (8 novih provjera), `docs/dizajn.md`.
- Endpointi: bez novih; `GET /api/pokazatelji`, `/api/mapa/izlozenost_pm25` i `/api/drzave/{iso3}` vraćaju novi naziv. Kod pokazatelja (`izlozenost_pm25`) je isti.
- Odluke i zašto:
  - **Rečenica „Sitna prašina i čađ …" je vidljiva u okviru, a kartica Pregled se zato malo skroluje** (odluka tima, 10. 12. 2026). Izmjereno na 1536×864: okvir je 156 px, a kartica Pregled treba 274 px (247 px sadržaja + 26 px unutrašnje margine), pa skroluje 16 px kod Crne Gore i 38 px kod države sa dugim nazivom (Bosna i Hercegovina, gdje oznaka „Zapadni Balkan" prelazi u drugi red). Prvo je rečenica bila prebačena u „Izvori i napomene" (tada je okvir bio 114 px i Pregled je stao bez skrola), ali tim je ocijenio da je rečenica za korisnika najvažnija, pa je vraćena. Ovo je prihvaćen izuzetak od pravila iz `docs/dizajn.md` da panel na desktopu nema skrol.
  - Skala do 25 jer je to dosadašnja granica EU (do 2030.) i pokriva skoro sve države. Ako je vrijednost veća od 23, skala se produži za 5 (Turska 26,4 i BiH 26,1 → do 30), da tačka nikad nije na samom kraju.
  - Broj orijentira („5" ili „10") koji bi se preklopio sa brojem države se ne crta; objašnjenje ispod skale ostaje. Širina brojeva se procjenjuje (cifra ~7,2 px), a provjera u pregledaču je potvrdila da se nijedan broj ne preklapa. Primjer: Finska 4,57, Island 4,93 i Švedska 5,26 nemaju „5".
  - Skala se crta u stvarnoj širini okvira (mjeri se `ResizeObserver`-om), a ne rastezanjem SVG-a, da se brojevi ne razvuku na telefonu.
  - Tačka „lošije"/„bolje" ima svoje promjenljive (`--skala-losije`, `--skala-bolje`): u svijetloj temi su tamnije od boja na grafiku struje, jer je okvir na sivoj podlozi (`--surface-2`), a zelena `#16A34A` tamo ima manje od 3:1. U tamnoj temi su iste kao u skici (`#E11D48`, `#4ADE80`).
  - Broj „0" je u boji sporednog teksta (`--text-muted`), a ne `#64748B` iz skice, jer `#64748B` na tamnoj podlozi ima manje od 4,5:1.
  - Zona za klik oko ⓘ je pseudo-element oko dugmeta. Provjera je našla dvije sitnice: `place-items: center` dugmeta ga je skupljao na sredinu (riješeno sa `place-self: stretch`), a mjeri se od unutrašnje ivice obruba, pa je za 44×44 potrebno `inset: -7px`, ne `-6px`. Izmjereno posle ispravke: 44×44, klik 5 px van sva četiri ugla dugmeta pogađa dugme.
  - Naslov grafika u kartici Trend je za sve pokazatelje u obliku „… kroz godine, jedinica" (ranije „(jedinica)"), da kod sitnih čestica ne budu dvije zagrade zaredom.
- Provjera (10. 12. 2026, lokalno, Chrome bez ekrana, samo mjerenja, bez snimaka), obje teme:
  - 1536×864: Pregled se skroluje 16 px (Crna Gora, Finska, Švedska, Island, Turska) i 38 px (BiH) – prihvaćeno; Kosovo nema podatak, pa nema ni okvira;
  - 1366×768: Pregled se skroluje (294 px sadržaja na 203 px prostora);
  - 375 px: okvir pune širine (305 px u panelu od 343 px, visok 192 px), bez bočnog skrola, brojevi se ne preklapaju, tačka uvijek unutar skale;
  - `aria-label` skale, npr. „Skala od 0 do 30 µg/m³: zdrav vazduh do 5, dozvoljeno u EU od 2030. do 10, prosjek EU 11,0, Turska 26,4";
  - ⓘ otvara prozorčić u ekranu, fokus ide u njega, link na World Bank u novoj kartici, „Moj dan →" vodi na `/moj-dan`; konzola bez grešaka;
  - boje: `provjeri_boje.py` prolazi (tačke, crtice i linija prosjeka EU bar 3:1, brojevi bar 4,5:1, u obje teme). 321 backend i 42 frontend testa prolaze, lint i build bez grešaka.
- Ograničenja i poznati problemi: kad su izabrane Sitne čestice, kartica Pregled se na desktopu malo skroluje (prihvaćeno). Poređenje sa granicom EU je okvirno (vidi ispod).
- Za odbranu (2–3 stvari):
  - **Zašto orijentiri SZO i EU, a ne samo prosjek EU:** prosjek EU kaže samo da li je država bolja ili lošija od drugih, ne da li je vazduh zdrav. I sam prosjek EU (11,0) je dvaput iznad preporuke SZO (5) i iznad buduće granice EU (10). Zato skala pokazuje šta je zdravo (5), šta će biti dozvoljeno (10) i gdje je EU (11,0).
  - **Zašto je poređenje sa EU granicom „okvirno":** naš podatak (World Bank) je prosjek za cijelu državu, ponderisan brojem stanovnika i procijenjen modelom. Granica iz Direktive (EU) 2024/2881 se provjerava na mjernim stanicama, svaka za svoje mjesto. Država može imati prosjek ispod 10, a pojedine stanice (npr. u gradu sa mnogo grijanja na drva) iznad.
  - **Zašto 18,5 u panelu, a npr. 54,8 u Moj dan:** 18,5 je godišnji prosjek za cijelu državu (2023.). Moj dan pokazuje trenutnu vrijednost za jedan grad, za tekući sat (Open-Meteo, CAMS). Zimi, uveče, uz grijanje i bez vjetra, satna vrijednost u gradu može biti nekoliko puta veća od godišnjeg prosjeka.

## Izmjena G1: Moj dan – kartice-sažeci, izabrana kartica vodoravno – urađeno (2026-12-10)
- Šta radi: ranije su Struja, Tvoja utičnica i Vazduh bili tri uske kolone (~330 px), stranica je bila ~1720 px visoka na 1536×864, a grafici po satu stisnuti. Sada:
  - **Zaglavlje u jednom redu:** lijevo „MOJ DAN" i naslov „{grad}, {država}"; desno izbor Država i Grad i dugme ⓘ. Raniji naslov „Struja i vazduh u tvom gradu", podnaslov i poseban red sa gradom su uklonjeni. ⓘ otvara „Tvoji podaci" sa rečenicom o čuvanju u pregledaču i dugmetom „Obriši moje podatke".
  - **Tri kartice-sažeci** (glavna brojka svake teme se vidi uvijek): „Struja sada" (intenzitet + „… % iznad/ispod EU · lošije/bolje"), „Kad uključiti" (najčistiji period, npr. „15–21 h", + „najčistija struja danas"), „Vazduh · {grad}" (indeks, EEA kategorija, „najbolji vazduh danas 11–16 h").
  - **Izabrana kartica preko cijele širine**, sadržaj u kolonama: Struja (340 px | grafik), Kad uključiti (340 px | četiri trake), Vazduh (280 px | 330 px | grafik). Ništa nije obrisano: PROCJENA, „Kako računamo?", Danas/Sjutra, prošli sati sa linijom „sada", napomena o sjutrašnjoj prognozi, napomena EEA, osjetljive grupe – sve je tu, samo preraspoređeno. Pločica „PM2.5 (sitne čestice)" se sada zove „Sitne čestice PM2.5" (kao u F1).
  - **Izabrana kartica se pamti** u pregledaču (`ze_v1`) i u linku (`/moj-dan?kartica=uticnica`). Link ima prednost (može se poslati nekome); bez linka važi sačuvana, a bez nje „struja". Stari link `/moj-dan` radi.
  - **Države bez struje uživo** (Island, Turska, Malta, Ukrajina): bez trake sa karticama, iznad okvira napomena zašto nema struje (razlog i izvor iz API-ja), a okvir prikazuje Vazduh; i za `?kartica=struja`.
  - **Telefon:** naslov, ispod u jednom redu Država, Grad i ⓘ; tri kompaktne kartice u jednom redu (kratak naziv i vrijednost); kolone okvira jedna ispod druge.
- Glavni fajlovi: `frontend/src/stranice/StranicaMojDan.jsx` (zaglavlje, izbor kartice, okvir), `frontend/src/komponente/KarticeMojDan.jsx` (kartice-sažeci, tastatura), `frontend/src/mojDanKartice.js` (izbor kartice, država bez struje, tekstovi sažetaka; čiste funkcije) i `frontend/testovi/mojDanKartice.test.js`, `MojDanStruja.jsx` (`PanelStruja`, `PanelUticnica`, `NapomenaBezStruje`), `MojDanVazduh.jsx` (`PanelVazduh`), `lib/lokalno.js` (`procitajKarticuMojDan`, `sacuvajKarticuMojDan`), `najcistijiSati.js` (vraća i `naziv`, `period`, `doSata` za karticu), `formati.js` (`tekstPremaEu`, isti tekst za čip u panelu i karticu), `Izvori.jsx` (opcije `naslovProzora`, `oznaka`, `klasa`), `App.css`, `provjeri_boje.py` (4 nove provjere), `docs/dizajn.md`.
- Endpointi: bez promjena (`GET /api/moj-dan`, `/api/drzave`, `/api/gradovi`).
- Odluke i zašto:
  - Izabrana kartica je dio linka (`useSearchParams`, sa `replace`, da svaki klik ne pravi novi korak u istoriji pregledača) i pregledača (`localStorage`, preko `lokalno.js`, kao država i grad). „Obriši moje podatke" briše i nju.
  - Tekstovi na karticama se računaju istim funkcijama kao sadržaj kartica (`najcistijiPeriod`, `tekstPremaEu`), pa kartica i sadržaj nikad ne kažu različito.
  - Visina grafika zavisi od visine ekrana (`clamp(240px, 100vh − 520px, 340px)`): na 1536×864 340 px, na nižem ekranu manje, umjesto da se briše sadržaj.
  - Na telefonu je puni naziv kartice („Vazduh · Podgorica") i dalje u dugmetu za čitače ekrana, a vidi se kratak („Vazduh").
  - Dok podaci ne stignu, pretpostavlja se da država ima struju (prikazuju se kartice sa „…"); kad stigne odgovor bez struje, traka nestaje.
- Provjera (10. 12. 2026, lokalno, Chrome bez ekrana, samo mjerenja, bez snimaka), obje teme, Crna Gora, Velika Britanija (NESO), Danska (Energinet) i Island (bez struje):
  - 1536×864: dno reda sa vijestima najviše na 820 px (Struja), 802 px (Vazduh), 708 px (Kad uključiti) – nijedna kartica ne pravi skrolovanje; grafik Struje 734×340 px (ranije ~290×180);
  - 1366×768: skroluje Struja 13 px (dno 781 px) i Vazduh do 19 px (Danska, 787 px); Kad uključiti i Island staju. Tu grafik već ima najmanju visinu (248 px), a skrol prave lijeva kolona Struje i savjeti kod Vazduha;
  - 375 px: bez bočnog skrola, kartice 109 px široke, tekst ne izlazi iz kartica;
  - tastatura: strelice lijevo/desno u krug, Home, End; `aria-selected`, `aria-controls` ↔ `tabpanel`, fokus prati izabranu; link (`?kartica=…`) i `ze_v1` se mijenjaju; ponovno otvaranje `/moj-dan` bez parametra vraća sačuvanu karticu;
  - Island: bez `tablist`, napomena „Struja: nema podatka. ENTSO-E ne objavljuje podatke o struji za Island. …", okvir sa Vazduhom, i za `?kartica=struja`;
  - ⓘ: prozorčić „Tvoji podaci", fokus u njemu, dugme 40×40; „Obriši moje podatke" briše `ze_v1` i prikazuje potvrdu;
  - `provjeri_boje.py` prolazi (tekst na izabranoj kartici bar 4,5:1, okvir izabrane bar 3:1); 321 backend i 48 frontend testova prolazi, build bez grešaka, konzola bez grešaka.
- Ograničenja i poznati problemi: na 1366×768 stranica se malo skroluje (13–19 px) kod Struje i Vazduha. Ako se otvori „Kako računamo?", okvir postaje viši i stranica se skroluje (namjerno, tekst se ne skraćuje). (Bljesak trake kod država bez struje je ispravljen, vidi sljedeći unos.)
- Za odbranu (2–3 stvari):
  - **Zašto kartice-sažeci umjesto tri kolone:** na jedan pogled se vide tri glavne brojke (struja sada, kad uključiti, vazduh), a detalji su samo za temu koja te zanima. Izabrana kartica dobija cijelu širinu, pa su grafici po satu oko 2,5 puta širi i čitljivi, a stranica staje na jedan ekran.
  - **Zašto se izabrana kartica čuva u linku i u localStorage:** link se može podijeliti ili sačuvati („pogledaj kad je najbolje uključiti veš": `/moj-dan?kartica=uticnica`) i ima prednost; `localStorage` pamti posljednji izbor kad se stranica otvori bez parametra. Na server se ništa ne šalje, nema naloga.
  - **Pristupačnost kartica:** obrazac WAI-ARIA „tabs": `role="tablist"`, svaka kartica je `<button role="tab">` sa `aria-selected` i `aria-controls`, sadržaj je `role="tabpanel"` sa `aria-labelledby`. Strelice lijevo/desno idu u krug, Home/End na prvu/posljednju (ista funkcija `indeksPoTipki` kao u panelu države), fokus je samo na izabranoj (`tabIndex` 0, ostale -1), pa Tab odmah ide na sadržaj. Vidljiv fokus (obrub u boji akcenta).

## G1 – popravka: bez bljeska trake kod država bez struje – urađeno (2026-12-10)
- Šta radi: za Island, Tursku, Maltu i Ukrajinu traka sa karticama (Struja sada, Kad uključiti, Vazduh) se ne prikazuje ni nakratko. Ranije se, dok podaci o struji ne stignu, vidjela sa „…" i onda nestala. Za države sa strujom „…" ostaje kao do sada. Ako država inače ima struju, a podaci trenutno ne stignu, ponašanje je isto kao prije (Vazduh sa napomenom).
- Glavni fajlovi: `backend/app/modeli.py` (svojstvo `Drzava.ima_struju_uzivo`), `backend/app/api/sheme.py` (`DrzavaOdgovor.ima_struju_uzivo`), `backend/testovi/test_drzave_api.py`, `frontend/src/mojDanKartice.js` (`prikaziKartice`), `frontend/testovi/mojDanKartice.test.js`, `frontend/src/stranice/StranicaMojDan.jsx`.
- Endpointi: `GET /api/drzave` (i `drzava` u `/api/drzave/{iso3}` i `/api/moj-dan`) ima novo polje `ima_struju_uzivo` (false za ISL, TUR, MLT, UKR).
- Odluke i zašto:
  - Iskorišćeno je ono što već postoji: kolona `razlog_bez_struje` iz `data/drzave.csv` (već se koristi za napomenu „ENTSO-E ne objavljuje …"). `ima_struju_uzivo` = nema razloga. Zato nema nove liste država na frontendu koja bi se mogla razići sa backendom.
  - Spisak država stiže prije podataka o struji (stranica ga traži prva), pa se odluka donosi prije. Dok ni spisak nije stigao, traka se ne prikazuje (ne zna se).
  - Odluka je u čistoj funkciji `prikaziKartice(drzava, podaci)`, da se može testirati bez pregledača.
- Provjera (10. 12. 2026, lokalno): test `prikaziKartice` (Island u stanju učitavanja → bez trake; Crna Gora → traka sa „…"; bez spiska → bez trake; podaci odlučuju kad stignu) i backend test `/api/drzave` (tačno ISL, TUR, MLT, UKR bez struje; GBR, DNK, MNE sa strujom). U Chrome-u bez ekrana odgovor `/api/moj-dan` je zadržan 2,5 s (CDP `Fetch`): za Island (i sa `?kartica=struja`) u ~120 provjera na 20 ms traka se nijednom nije pojavila, a posle odgovora su napomena i Vazduh (`role="region"`); za Crnu Goru traka sa „…" se vidi tokom učitavanja. Konzola bez grešaka. 322 backend i 49 frontend testova prolaze, build bez grešaka.
  - Usput: tokom provjere `uvicorn --reload` se zaglavio na jednom ponovnom učitavanju (poruka „Reloading…" bez novog starta), pa je backend radio sa starim kodom; ponovo je pokrenut `pokreni.py`.
- Kompatibilnost pri deploy-u: Render osvježava frontend i backend odvojeno. Ako novi frontend dobije državu bez polja `ima_struju_uzivo` (stari backend), traka se prikazuje sa „…" i odlučuju podaci o struji, kao prije ove popravke; sakriva se samo kad je polje izričito `false` (test „stari backend bez polja").
- Ograničenja i poznati problemi: test je na čistoj funkciji, ne na renderovanju komponente (frontend testovi rade u Node-u bez JSX-a i bez biblioteke za renderovanje); renderovanje je provjereno u pregledaču, kako je opisano gore.
- Za odbranu:
  - Zašto se odluka donosi iz spiska država, a ne iz podataka o struji (spisak stiže prije, pa nema bljeska), i zašto se ne pravi posebna lista na frontendu (jedan izvor istine: `data/drzave.csv`).

## Sitne popravke posle provjere na hostingu – urađeno (2026-12-10)
- **Odluka (PM2.5 panel):** skrolovanje kartice Pregled od ~16–19 px na 1536×864 kad su izabrane Sitne čestice tim je svjesno prihvatio, da rečenica „Sitna prašina i čađ …" ostane vidljiva u okviru (vidi unos F1). Tamo se ništa ne mijenja.
- Šta radi:
  1. **Moj dan, država bez struje (Island, Turska, Malta, Ukrajina):** napomena iznad Vazduha je kratka, u jednom redu: „Struja: nema podataka – ENTSO-E ne objavljuje podatke o struji za Island." Tekst razloga je isti kao do sada (`razlog_bez_struje` iz `data/drzave.csv`, po državi). Ostalo (da vazduh i dalje radi, izvor ENTSO-E, emisioni faktori IPCC, prognoze) je u ⓘ pored nje (`Izvori.jsx`, prozorčić „Struja: izvori i napomene").
  2. **Moj dan, Vazduh:** kad najbolji period pokriva cijeli dan (00–24 h), umjesto „Najbolji vazduh danas: 00–24 h" piše „Vazduh je danas sličan cijeli dan (indeks oko 29).", a na kartici-sažetku „sličan cijeli dan". Na grafiku se tada nijedan sat ne označava kao „najbolji vazduh danas".
- Glavni fajlovi: `frontend/src/komponente/MojDanStruja.jsx` (`NapomenaBezStruje`), `frontend/src/formati.js` (`obuhvatNajboljeg`, `TEKST_OBUHVATA`), `frontend/src/mojDanKartice.js` (`sazetakVazduha`), `frontend/src/komponente/MojDanVazduh.jsx`, `frontend/src/App.css`, `frontend/testovi/mojDanKartice.test.js`, `docs/dizajn.md`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - **Proširenje na „do kraja dana" (odstupanje od zahtjeva):** backend računa najbolji vazduh za *ostatak* dana, od tekućeg sata. Zato se „00–24 h" vidi samo između ponoći i 01 h; već u 01 h isti slučaj izgleda kao „01–24 h", u 15 h kao „15–24 h" (viđeno lokalno za Rejkjavik: „01–24 h"). Kad najbolji period pokriva sve sate od sada do ponoći, piše „Vazduh je sličan do kraja dana (indeks oko N)." / „sličan do kraja dana". „Cijeli dan" se piše samo kad period zaista počinje u ponoć, jer raniji sati nisu ni računati. Pravi periodi (npr. „11–16 h", „15–24 h" kad je sada 9 h) ostaju sa satima.
  - Odluka je u čistoj funkciji `obuhvatNajboljeg(najbolji, sada, zona)`, koju koriste i kartica i okvir, pa uvijek kažu isto.
- Provjera (10. 12. 2026, lokalno): novi test (ponoć–ponoć → „sličan cijeli dan"; od tekućeg sata do ponoći → „sličan do kraja dana"; 15–24 h kad je 9 h i 00–09 h → sa satima). U Chrome-u bez ekrana, Island na 1536 i 375 px: napomena u jednom redu (visoka 48 px, na telefonu 53 px), ⓘ (32×32, zona za klik 44×44) otvara prozorčić sa izvorom i fokus ide u njega; Vazduh: „Vazduh je sličan do kraja dana (indeks oko 29)."; bez bočnog skrola, konzola bez grešaka. 51 frontend test prolazi, build bez grešaka.
- Ograničenja i poznati problemi: tekst „sličan cijeli dan" na hostingu se vidi samo u satu posle ponoći (tada period počinje u 00 h); ostatak dana isti slučaj piše „sličan do kraja dana".
- Za odbranu: zašto je „najbolji vazduh danas" za ostatak dana, a ne za cijeli dan (prošli sati korisniku ne koriste), i zašto se zato razlikuju „cijeli dan" i „do kraja dana".

## Slike uz vijesti – urađeno (2026-12-10)
- Šta radi: kartica na stranici „Vijesti" ima na vrhu sliku za pregled linka koju objavljuje izvor, a preko donjeg desnog ugla oznaku „Foto: <izvor>". Slika je i link ka članku. Pregledač je učitava **direktno sa sajta izvora**: mi je ne preuzimamo i ne kopiramo, u bazi je samo njena adresa. Vijest bez slike ima istu karticu kao ranije. Kratki redovi u panelu države nemaju sliku (tamo nema mjesta).
- Odakle je slika (redom):
  1. **Iz RSS-a**, ako je feed ima: `media:content`, `media:thumbnail`, `enclosure` tipa `image/*`, pa prva `<img>` u opisu ili sadržaju. Emodži, brojači i slike manje od 100 px se preskaču. Ovako dolaze slike sa Euractiv-a, EEA, Vijesti i (dijelom) Green Home-a.
  2. **`og:image` sa stranice članka**, za vijesti bez slike u RSS-u (Balkan Green Energy News, Ozon, ostatak Green Home-a). Čita se samo zaglavlje stranice (`<head>`, najviše 512 KB). Tekst članka se ne čita i ne čuva. Rezerva je `twitter:image`.
- Pravila za adresu (`adresa_slike` u `backend/app/servisi/vijesti.py`):
  - čuva se samo adresa koja počinje sa `https://`; `http://`, `data:`, `javascript:` i adrese sa razmakom se odbacuju;
  - relativna adresa (`/slike/a.jpg`, `//cdn…/a.jpg`) pretvara se u punu prema adresi članka (posle preusmjeravanja);
  - najviše 1000 znakova (dužina kolone).
- Izvori bez slike: **Evropska komisija** i **Agencija za zaštitu životne sredine**. Njihov `og:image` je uvijek logo, pa bi sve njihove vijesti imale istu sliku. Određeno je kolonom `slike` (da/ne) u `data/rss_izvori.csv`; za te izvore se stranica članka ni ne otvara.
- **Logo koji se ponavlja:** adresa slike koja se javlja u **3 ili više vijesti** (`PRAG_LOGOA`) se ne prikazuje, jer je to logo ili opšta slika sajta. Provjerava se pri svakom zahtjevu, iz baze, pa važi i za vijesti koje stignu kasnije.
- Glavni fajlovi: `backend/app/preuzimanje/rss.py` (`slika_stavke`), `backend/app/preuzimanje/slike.py` (novo: `og_slika`, `og_iz_html`), `backend/app/servisi/vijesti.py` (`adresa_slike`, `ponovljene_slike`, `nove_vijesti`), `backend/app/osvjezavanje.py` (`dopuni_og_slike`, `dopuni_slike_postojecih`, izmijenjen `osvjezi_vijesti`), `backend/app/api/vijesti.py` (`SkriveneSlike`, polje `slika_url`), `backend/app/api/sheme.py`, `backend/app/modeli.py` (`Vijest.slika_url`, `RssIzvor.slike`), `backend/app/referentni_podaci.py`, `data/rss_izvori.csv` (kolona `slike`), `backend/skripte/dopuni_slike_vijesti.py` (novo), `backend/testovi/test_vijesti_slike.py` (novo), `frontend/src/komponente/Vijesti.jsx` (`SlikaVijesti`), `frontend/src/App.css`, `frontend/src/index.css` (`--foto-oznaka-bg`, `--foto-oznaka-tekst`), `frontend/src/lib/vijesti.js`.
- Endpointi: `GET /api/vijesti` ima novo polje `slika_url` (može biti `null`); napomena u odgovoru pominje sliku. Drugih promjena nema.
- Baza (migracija): nove kolone `vijesti.slika_url` (VARCHAR(1000), može biti prazna) i `rss_izvori.slike` (BOOLEAN, prazno = da). Dodaje ih postojeća funkcija `dodaj_nove_kolone()` (`ALTER TABLE … ADD COLUMN`, ista naredba za SQLite i Postgres) pri pokretanju backenda i u skripti za dopunu.
- Dopuna postojećih vijesti: `python skripte\dopuni_slike_vijesti.py` (lokalno) ili `… --neon` (Neon, sa računara tima, **posle deploy-a**; vidi README, „Hosting"). Prvo uzme slike iz RSS-a za vijesti koje su još u feedu, pa `og:image` za ostale. Može se pokrenuti više puta.
  - Lokalno (10. 12. 2026): Balkan Green Energy News 13/14 i 11/12 (srpski), EEA 15/15, Euractiv 19/31, Vijesti 4/4, Green Home 10/10, Ozon 6/6; Komisija 0/5 i Agencija 0/5 (namjerno). Nijedna adresa se ne ponavlja 3 puta. Trajanje ~30 s.
- Odluke i zašto:
  - **Ne kopiramo slike** (autorska prava, i pravilo 5: aplikacija ne piše fajlove na disk). Prikazujemo ih sa sajta izvora, uz oznaku „Foto: izvor" i link na članak, kao pregled linka na društvenim mrežama.
  - **`og:image`** zato što je to slika koju je sajt sam izabrao i objavio baš za pregled linka. Ne biramo mi nasumičnu sliku iz teksta.
  - **Preuzimanje samo u osvježavanju** (pravilo 3): `GET /api/vijesti` čita adresu iz baze, korisnik nikad ne čeka sajt izvora.
  - **Ograničenja zahtjeva ka sajtovima:** najviše 4 stranice istovremeno (`NAJVISE_NITI_SLIKE`), rok 5 s po stranici (cijeli zahtjev), a posle 90 s ukupno se nove stranice više ne otvaraju. Neuspio zahtjev (timeout, 403, nije HTML, nema `og:image`) = vijest se svejedno sačuva, bez slike (pravilo 9). Stranica se otvara samo za **nove** vijesti, pa redovno osvježavanje (na 3 h) otvara nekoliko stranica.
  - **Na frontendu:** `loading="lazy"` (slika se učitava tek kad se približi ekranu), `referrerPolicy="no-referrer"` (sajtu izvora ne šaljemo adresu naše stranice; neki sajtovi tada blokiraju sliku), `onError` sakriva cijeli okvir (kartica izgleda kao kartica bez slike), fiksna razmjera 16:9 (stranica se ne pomjera dok se slike učitavaju), `alt=""` (naslov je odmah ispod, čitač ekrana ga ne bi čitao dvaput). Slika-link je van redosljeda tastature (`tabIndex=-1`), jer isti link već ima naslov.
  - Oznaka „Foto: izvor" je bijela na 62 % crne (promjenljive `--foto-oznaka-*`, iste u obje teme jer leže na fotografiji). Kontrast je ≥ 6:1 i preko potpuno bijele fotografije (izračunato ručno: skripta `provjeri_boje.py` čita samo hex boje).
- Ograničenja i poznati problemi:
  - **Privatnost:** pregledač korisnika učitava sliku direktno sa sajta izvora, pa taj sajt vidi korisnikovu IP adresu i vrijeme posjete (kao kod svake slike sa drugog sajta). Adresu naše stranice ne šaljemo (`no-referrer`), a kolačiće ne postavljamo mi.
  - Starije Euractiv vijesti (koje više nisu u feedu) ostaju bez slike: Euractiv odbija automatske zahtjeve za stranice članaka (HTTP 403), a sliku daje samo u RSS-u.
  - *(Riješeno istog dana, vidi „Slike uz vijesti: ponovni pokušaj")* Vijest sačuvana bez slike zbog privremene greške sajta više se nije pokušavala.
  - Sajt izvora može kasnije obrisati ili zamijeniti sliku. Tada se okvir sakrije (`onError`), a kartica ostaje bez slike.
  - Slike su originalne veličine sa sajta izvora (često 100–400 KB, ponekad i više). Na telefonu se učitavaju samo one blizu ekrana (`lazy`).
  - Ponekad je `og:image` opšta fotografija (npr. ista slika policije na Vijestima uz više vijesti). Kad se ponovi 3 puta, sakrije se; do tada se prikazuje.
- Provjera (10. 12. 2026): 32 nova testa u `test_vijesti_slike.py`: slika iz `media:content`, `enclosure`, opisa i sadržaja (bez emodžija i sitnih slika), feed bez slike, relativna adresa (`/a.jpg`, `a.jpg`, `//cdn…`), `http://` se odbija (i kad je članak na http-u), `data:`/`javascript:`/predugačka adresa, `og:image` sa stranice i posle preusmjeravanja, `twitter:image` kao https rezerva, neuspio zahtjev (timeout, greška veze, 403, PDF umjesto HTML-a), neuspjeh jedne stranice ne zaustavlja ostale, ukupni rok, logo koji se ponavlja i izvor bez slika (preko API-ja). Ukupno 354 testa prolaze; frontend build bez grešaka; `provjeri_boje.py` prolazi. U Chrome-u bez ekrana (1536 px, tamna tema): kartice Vijesti sa slikom i oznakom „Foto: Vijesti", kartice Agencije bez slike uredne, „Foto: Ozon". Snimak na 375 px je odsječen desno i na dijelovima koji nisu mijenjani (ograničenje Chrome-a bez ekrana), pa **uski ekran i svijetlu temu provjerava tim** na telefonu.
- Za odbranu (2–3 stvari):
  - Zašto ne kopiramo slike: autorska prava pripadaju izdavaču i fotografu, a pravilo 5 kaže da aplikacija ne piše fajlove na disk. Čuvamo samo adresu, a pregledač učitava sliku sa sajta izvora, uz „Foto: izvor" i link na članak.
  - Zašto `og:image`: to je slika koju je sajt sam objavio baš za pregled linka (Facebook, Viber), pa je izvor želi u pregledu. Iz stranice čitamo samo `<head>`, ne tekst članka.
  - Zašto Komisija i Agencija nemaju sliku: njihov `og:image` je uvijek logo, pa bi sve vijesti imale isti logo. Isključeni su kolonom `slike = ne` u `data/rss_izvori.csv`, a za ostale izvore adresa koja se javi u 3 ili više vijesti se tretira kao logo i ne prikazuje.

## Slike uz vijesti: ponovni pokušaj – urađeno (2026-12-10)
- Šta radi: dvije vijesti Balkan Green Energy News-a ostale su bez slike, iako njihove stranice imaju `og:image`. Sajt je bio spor (duže od 5 s) baš kad su vijesti preuzete, a vijest bez slike se više nikad nije pokušavala. Sada:
  1. **Ponovni pokušaj:** pri svakom osvježavanju vijesti (na 3 h) ponovo se traži `og:image` za vijesti bez slike, ali samo:
     - za izvore sa `slike = da`;
     - za vijesti preuzete u posljednja 24 h, ali ne u tom istom osvježavanju (njih je upravo pokušalo prvo preuzimanje);
     - najviše 20 po osvježavanju, najnovije prve.

     Isti rok od 5 s po stranici, najviše 4 stranice istovremeno.
  2. **Sajt koji nas odbija:** ako stranica članka vrati **HTTP 403** (zabranjeno) ili **429** (previše zahtjeva), `og_slika` baca `Odbijeno`. Taj izvor se upisuje u skup `odbijeni`, a stranice ostalih vijesti tog izvora se do sljedećeg osvježavanja ne otvaraju. Skup je zajednički za prvo preuzimanje i ponovni pokušaj u istom osvježavanju. Ne pravimo poseban spisak u CSV-u (sajt se sam „prijavi" sa 403/429 i sljedeći put se opet proba) i ne zaobilazimo blokadu: isti pošten User-Agent, bez ponavljanja.
- Glavni fajlovi: `backend/app/preuzimanje/slike.py` (`Odbijeno`, `ODBIJANJE`), `backend/app/osvjezavanje.py` (`dopuni_og_slike` sa skupom `odbijeni`, nova `ponovi_slike`, `PONOVI_SLIKE_ZA`, `PONOVI_SLIKE_NAJVISE`, poziv u `osvjezi_vijesti` i u skripti za dopunu), `backend/testovi/test_vijesti_slike.py`.
- Endpointi: bez promjena. Izvještaj osvježavanja (`/api/osvjezi`, log) sada piše i „ponovni pokušaj N" i koji su izvori odbili zahtjeve.
- Odluke i zašto:
  - **24 h i 20 vijesti:** privremena greška sajta (sporost, kratak prekid) obično prođe za nekoliko sati, pa 24 h daje ~8 pokušaja. Vijest koja ni tada ne dobije sliku najvjerovatnije je nema, pa je dalje ne pokušavamo. Ograničenje od 20 drži broj zahtjeva ka sajtovima malim i kad mnogo vijesti ostane bez slike.
  - **Vijesti iz istog osvježavanja se ne pokušavaju dvaput** (`preuzeto < sada`), da ne otvaramo istu stranicu dvaput u nekoliko sekundi.
  - **403/429 po izvoru, ne po vijesti:** ako sajt odbije jednu stranicu, odbiće i ostale, pa bi svaki novi zahtjev bio uzaludan i nepristojan prema sajtu. Zbog paralelnog rada mogu proći najviše 4 zahtjeva (one koji su već započeti) prije nego što se izvor preskoči.
  - Greška u ponovnom pokušaju se loguje i ne ruši osvježavanje vijesti (pravilo 9).
- Ograničenja i poznati problemi: vijest koja je starija od 24 h i nema sliku ostaje bez nje (može se ručno pokrenuti `skripte\dopuni_slike_vijesti.py`, koja nema ograničenje od 24 h). Euractiv i dalje odbija stranice članaka (403), pa njegove stare vijesti ostaju bez slike. Nove dobijaju sliku iz RSS-a.
- Provjera (10. 12. 2026):
  - 8 novih testova u `test_vijesti_slike.py`:
    - 403 i 429 bacaju `Odbijeno` (404 i dalje samo vrati None);
    - posle 403 ostale vijesti tog izvora se ne otvaraju, a drugi izvor radi;
    - isti skup važi i za sljedeći poziv;
    - paralelno se otvori najviše 4 stranice;
    - vijest bez slike iz posljednja 24 h dobija sliku; starija vijest, vijest izvora sa `slike = ne`, vijest koja već ima sliku i vijest iz istog osvježavanja se ne diraju;
    - najviše 20 (od 25) najnovijih;
    - izvor koji je odbio se preskače;
    - neuspio zahtjev ostavlja vijest bez slike.
  - Ukupno 362 testa prolaze, frontend build bez grešaka (frontend nije mijenjan).
  - Pravo osvježavanje lokalno: „ponovni pokušaj 1" (jedna ranija vijest dobila sliku), 6 s. Skripta za dopunu: Balkan Green Energy News dobio i drugu sliku. Kod Euractiv-a posle prvog 403 piše „Euractiv odbija zahtjeve … ostale stranice tog izvora se preskaču". Bez slike su ostale samo stare Euractiv vijesti (12) i, namjerno, Komisija i Agencija.
- Za odbranu:
  - Zašto posle 403 ili 429 prestajemo da otvaramo stranice tog izvora, umjesto da probamo sa drugim User-Agent-om: sajt je jasno rekao da ne želi automatske zahtjeve (403) ili da usporimo (429). Zaobilaženje bi bilo nepošteno prema sajtu i moglo bi dovesti do blokade i RSS-a, od kog zavise vijesti. Slika nije bitna koliko sama vijest, pa je tada jednostavno nema.

## Korak 7: Zagonetka „Pogodi državu" + uklanjanje Kviza i Lekcija – urađeno (2026-12-11)
- Šta radi:
  - **Uklonjeno:** Kviz, Lekcije i „Šta ti možeš" više nisu u meniju; stare stranice „uskoro" su obrisane, `/kviz` vodi na `/zagonetka`, `/lekcije` na početnu; dugme za kviz u panelu države je uklonjeno. Statusi u tabeli: Kviz **izmijenjeno** (zamijenjen zagonetkom + „Vježbaj"), Lekcije **uklonjeno** (objašnjenja su u panelu: rečenice, ⓘ, „Izvori"; zagonetka uči kroz podatke), „Šta ti možeš" **izmijenjeno** (ispunjava ga „Moj dan": „Kad uključiti" i utičnica).
  - **Dnevna zagonetka** (`/zagonetka`): svaki dan jedna od 41 države, ista za sve. Igrač počinje sa 6 listića i prvim tragom. Pogrešan pokušaj (−1 listić) pokaže udaljenost i strelicu smjera od pogođene ka traženoj državi i otkrije sljedeći trag; „Pomoć" (−1 listić) otkrije sljedeći trag bez pokušaja (nije moguća sa 1 listićem ili kad su svi tragovi otkriveni). 0 listića je kraj. Uz igru: „Odgovara X od 41", odbrojavanje do ponoći u Podgorici, „Istraživanje mape i tabela ne košta ništa.", pretraga država sa prijedlozima (samo naših 41, bez kvačica i velikih slova, bez već pogađanih).
  - **Šest tragova**, od najšireg ka najužem: 1–5 iz podataka sa sajta i opšti (odnos prema EU), 6. uvijek susjed (ili „Nema kopnenu granicu…"). Vrste: strana prosjeka EU na mapi, opseg mjesta u tabeli (~10, kasnije ~5), poređenje sa imenovanom državom, Vremeplov imenovane države, status „Put do 2030", odnos prema EU, uživo sa mape „Sada", a kad odgovara ≤ 7 država i iz panela kandidata (Trend, uzor u Vremeplovu, proizvodnja po izvorima). Prvo slovo samo kao rezerva.
  - **„Traži na sajtu →"** uz svaki trag otvara tačno mjesto: mapu sa tim pokazateljem (i tabelom za trag o mjestu), „Put do 2030", mapu „Sada" sa pokazateljem, panel imenovane države sa karticom Vremeplov/Pregled. Za to su na `/mapa` dodati parametri `pokazatelj`, `kartica` (`trend`, `vremeplov`, `vijesti`) i `tabela=1`; stari linkovi (`?drzava=`, `?rezim=sada`, `/?…`) rade kao ranije. Izbor pokazatelja, kartice i tabele se sada upisuje i u adresu (bez novog unosa u istoriji pregledača). Nijedan parametar ne otkriva traženu državu.
  - **Traka na mapi** dok je igra u toku (dnevna ili vježba): trenutni trag (skraćen, klik ga otvara), listići, „Odgovara X od 41", pogađanje, „← Nazad na zagonetku". Stoji ispod mape (ne prekriva legendu, tabelu ni dugmad); na telefonu se lijepi za dno ekrana i počinje skupljena. Napredak se ne gubi između stranica ni pri osvježavanju.
  - **Kraj:** mala mapa bez imena sa „letom" do rješenja, „Otvori panel države →", „Danas si naučio" (svaki trag sa stvarnom vrijednošću tražene države, npr. „CO₂ po stanovniku: 6,82 t (2025.); 36. od 41 u tabeli", i link na njen panel sa tim pokazateljem), „Podijeli" (kopira tekst bez imena države: broj, listići, strelica + km po pokušaju, 🎯 za pogodak, bez obojenih kvadrata), odbrojavanje.
  - **Statistika** (samo dnevne): odigrano, % pogođenih, niz, najduži niz, raspodjela po preostalim listićima, kolekcija pogođenih država na maloj mapi („N od 41"). Sve u `ze_v1`; „Obriši moje podatke" (i na stranici zagonetke) briše sve.
  - **„Vježbaj"** (`/zagonetka?rezim=vjezba`): nasumična država, ista pravila, neograničeno; ne utiče na niz, statistiku ni kolekciju.
- Glavni fajlovi:
  - backend: `app/servisi/zagonetka.py` (čiste funkcije: izbor države dana, tragovi, broj kandidata, sastavljanje plana, udaljenost i smjer), `app/citanje_zagonetke.py` (čita bazu istim funkcijama kao mapa, keš u memoriji), `app/citanje_godisnjih.py` (zajedničko čitanje za mapu, „Put do 2030" i zagonetku), `app/api/zagonetka.py`, `app/api/sheme.py`, `app/modeli.py` (tabela `susjedi`), `app/referentni_podaci.py`, `app/servisi/struja.py` (`prosjeci_eu_po_satu`), `skripte/pripremi_susjede.py`, `data/susjedi.csv`, `testovi/test_zagonetka.py`, `testovi/test_zagonetka_api.py`, `testovi/zagonetka_probni_podaci.py`;
  - frontend: `src/stranice/StranicaZagonetka.jsx`, `src/komponente/TrakaZagonetke.jsx`, `DijeloviZagonetke.jsx`, `PoljePogadjanja.jsx`, `MapeZagonetke.jsx`, `src/useIgra.js`, `src/zagonetka.js` (bez Reacta, testovi u `testovi/zagonetka.test.js`), `src/lib/lokalno.js`, `src/stranice/StranicaMapa.jsx` (parametri adrese), `src/staraAdresa.js`.
- Endpointi:
  - `POST /api/zagonetka/stanje` – stanje igre: otkriveni tragovi, listići, „odgovara", kraj; rješenje samo na kraju. Tijelo: `broj` (podrazumijevano današnja; jučerašnja se još može završiti, starija → 410, buduća → 422) ili `vjezba` (token), `ref`, `otkriveni`, `pogresni`, `pomoci`, `pogodjena`.
  - `POST /api/zagonetka/pokusaj` – isto + `pokusaj` (ISO3); vraća tačno/netačno, km, smjer i novo stanje; ponovljen pokušaj ili pokušaj posle kraja → 409.
  - `POST /api/zagonetka/vjezba` – token nove igre „Vježbaj".
- Odluke i zašto:
  - **Država dana:** za svaki ciklus od 41 dana pravi se nasumična permutacija iz sjemena `zagonetka-ciklus-{N}`; dan u ciklusu bira državu. Tako se nijedna ne ponavlja dok ne prođu sve, a nikad nije ista dva dana zaredom (ako bi prva novog ciklusa bila jednaka posljednjoj prethodnog, zamijene se prve dvije). Dan se računa po vremenu u Podgorici. **Bez tajnog ključa:** ko pročita kod može izračunati državu dana; za školski projekat bez nagrada to je prihvatljivo, a izbjegava se još jedna tajna u `.env`.
  - **Rješenje ne ide u pregledač prije kraja:** frontend dobija samo tekst tragova, broj „odgovara" i ključeve tragova (npr. `rang:otpad_po_stanovniku:31-40`), koji ne otkrivaju državu. „Vježbaj": server pravi nasumičan token, a država se iz njega izvodi na serveru (SHA-256 mod 41), pa ni token ne otkriva državu.
  - **Server ne pamti igre (bez naloga):** svaki zahtjev nosi otkrivene tragove, pogrešne pokušaje i broj pomoći; server iz toga izračuna stanje. Igra se čuva u pregledaču (`ze_v1`). Mana: igrač koji ručno mijenja zahtjeve ili obriše podatke može igrati ponovo ili „probati" države bez gubitka listića. Rješenje se ipak ne može dobiti bez pogađanja, a nema rang-liste, pa je to prihvatljivo.
  - **Udaljenost i smjer** računaju se između **glavnih gradova** (`data/gradovi.csv`, `glavni_grad = da`), ne centroida: centroid Norveške ili Hrvatske pada daleko od mjesta koje ljudi zamišljaju, a glavni grad je jasan i već postoji u bazi. Haversine (km, zaokruženo na 10) i početni azimut, 8 smjerova.
  - **Susjedi** (`data/susjedi.csv`): skripta `pripremi_susjede.py` iz istog Natural Earth GeoJSON-a kao mapa traži parove naših država koje imaju bar 2 zajedničke tačke granice (koordinate zaokružene na 3 decimale); upisuju se oba smjera. Ručno provjereno sa stvarnim granicama 11. 12. 2026: 70 granica, sve tačne. Samo kopnene granice i samo među našim 41 (Rusija, Bjelorusija, Lihtenštajn, Andora, Monako, Jermenija… se ne računaju). Kipar, Island i Malta nemaju susjeda sa mape.
  - **Isti izračuni kao na sajtu:** strana prosjeka EU je ista podjela kao boja mape (±10 %), mjesto je rang iz tabele (dijeljeni rangovi), Vremeplov koristi istu funkciju kao `/api/drzave/{iso}/vremenska-masina/{pokazatelj}`, uživo isti prosjek EU po satu kao mapa „Sada" (`prosjeci_eu_po_satu`). Država bez podatka za pokazatelj ne odgovara tragu o njemu; trag o pokazatelju koji tražena država nema se ne pravi (npr. Turska nema udio OIE).
  - **Izbor tragova:** svaki mogući trag je skup država za koje važi (bitovi). Pretraga „beam" bira 5 tragova tako da broj kandidata pada postepeno (ciljevi ~24, 13, 7, 3, 2; prvi trag ostavlja bar 10, prije 4. traga bar 2), 6. je susjed koji ostavlja najmanje kandidata, a posle 6. ostaje tačno jedna država. Pravila: ista vrsta najviše dvaput, isti pokazatelj najviše dvaput, imenovana država se ne ponavlja i nikad nije tražena, tragovi iz panela kandidata tek kad odgovara ≤ 7. Sjeme je dan (`dan-YYYY-MM-DD`), pa su godišnji tragovi isti za sve. Prvo slovo samo ako bez njega ne ide (na probnim i na pravim podacima nije trebalo).
  - **Država korisnika (`ref`):** ako je korisnik u „Moj dan" izabrao državu, ona može zamijeniti imenovanu državu u jednom poređenju (samo ako plan ostaje ispravan). Zato se tragovi korisnika razlikuju samo u tom poređenju i u tragovima uživo.
  - **Tragovi uživo:** samo države sa strujom uživo (ne Island, Malta, Turska, Ukrajina). Uslov mora važiti u **svakom** od posljednja 24 potpuna sata te države, zaključno sa satom koji prikazuje mapa „Sada" (i za Crnu Goru, Albaniju i Sjevernu Makedoniju, koje kasne), i na samoj mapi; ako u tom prozoru ima manje od 18 sati podataka, trag uživo se ne pravi. Najviše jedan sa mape „Sada" (među 10 najčistijih/najprljavijih, čistija/prljavija od prosjeka EU, od imenovane države – intenzitet ili OIE) i jedan iz proizvodnje po izvorima (najveći izvor, udio izvora veći od 10/25/50 %, bez nekog izvora; samo kad odgovara ≤ 7). Trag uživo zamjenjuje godišnji samo ako plan ostaje dobar. Grupa „ugalj" je zbir onoga što panel prikazuje posebno: lignit, kameni ugalj, gas iz uglja, uljni škriljac i treset (tekst traga to i nabraja; ispravljeno posle provjere na Estoniji, koja gori uljni škriljac).
  - **Kad trag uživo prestane da važi** (struja se promijeni tokom dana): pri svakom zahtjevu tragovi uživo se ponovo provjeravaju. Već **otkriven** trag koji više ne važi zamjenjuje se godišnjim tragom sa istog mjesta iz osnovnog plana (bez živih podataka) i uz njega piše „Raniji trag uživo više ne važi…" (polje `zamjenjuje`); ako je potrebno, ostatak plana se ponovo sastavi od otkrivenih tragova. Neotkriveni tragovi se tiho zamijene. Tako ono što je na ekranu uvijek važi.
  - **Male mape** su SVG (projekcija iz `mapaPocetne.js`), ne druga Leaflet mapa: lakše, bez oblačića sa imenima (mapa ne smije otkriti ime), a „let" je ista ideja kao na velikoj mapi (animiran pogled, uz `prefers-reduced-motion` odmah).
  - **Boje:** tačno/netačno nije zeleno/crveno nego ikonica + riječ; listići, rješenje i kolekcija su u boji akcenta (izbor korisnika, ne podatak). Nove kombinacije dodate u `provjeri_boje.py`, sve prolaze u obje teme.
- Ograničenja i poznati problemi:
  - Statistika i niz su samo u ovom pregledaču (nema naloga); brisanje podataka ih briše.
  - Igra se može „prevariti" ručnim zahtjevima (vidi gore); rješenje se ipak ne može dobiti bez pogađanja.
  - Tragovi uživo zavise od ENTSO-E; kad izvor kasni ili ne radi, ostaju godišnji tragovi.
  - Glavni JS paket je i dalje veći od 500 kB (podjela po stranicama je u koraku 9).
- Provjera (11. 12. 2026):
  - backend: 399 testova (37 novih za zagonetku): svaki trag važi za traženu, uvijek 6 tragova i 6. je susjed, posle 6. ostaje 1, broj kandidata tačan i opada, maske iste kao boja mape/rang/poređenje, iz panela tek na ≤ 7, proizvodnja po izvorima samo iz panela, uživo važi u svakom od 24 sata (i prestaje kad jedan sat ne važi), države bez struje, ostrva, preskakanje pokazatelja bez podatka, reference se ne ponavljaju, otkriveni tragovi ostaju isti, zamjena traga uživo koji više ne važi, država dana bez ponavljanja u ciklusu; API: tok listića, pomoć, 409/410/422, kraj sa rješenjem, rješenje se ne šalje prije kraja (7 država), vježba, cijeli put kroz bazu u memoriji;
  - frontend: 62 testa (11 novih: zapis igre, statistika i niz, tekst za dijeljenje, strelice, pretraga, adrese „Traži na sajtu", stari linkovi), build bez grešaka, `provjeri_boje.py` prolazi;
  - pregledač (Chrome bez ekrana): `/kviz` → `/zagonetka`, `/lekcije` → `/`; pokušaj, pomoć, „Traži na sajtu →" otvara Italiju sa „Obnovljivi izvori" i traku na mapi; vježba do kraja (let do rješenja, „Danas si naučio"); telefon 375 px; konzola bez grešaka;
  - generator na lokalnoj bazi: svih 41 država dobija ispravan plan (0,1–0,3 s po državi).
- Za odbranu:
  - Kako znamo da je svaki trag tačan i provjerljiv: trag je skup država za koje važi, izračunat istim funkcijama i podacima kao mapa, tabela, Trend i Vremeplov; testovi provjeravaju da je tražena uvijek u skupu i da su skupovi isti kao boje mape i rangovi u tabeli.
  - Zašto server ne šalje rješenje i ne pamti igru: bez naloga nema gdje da se igra čuva na serveru, pa pregledač šalje svoje stanje; server računa sve iz toga, a ime države vraća tek na kraju.
  - Zašto su Kviz i Lekcije zamijenjeni: zagonetka tjera korisnika da sam pronađe podatak na mapi i u panelu (uči kroz podatke), a objašnjenja su već tamo gdje se podatak gleda (panel, ⓘ, „Izvori"); „Šta ti možeš" je konkretno u „Moj dan" (kad uključiti uređaj).

## Zagonetka – dopuna: pravila tragova, listići i animacije – urađeno (2026-12-11)
- Šta radi:
  - **Odnos prema EU** (članica / kandidat …) nikad kao 1. ili 2. trag, najranije kao 3. (prvi tragovi šalju korisnika na sajt).
  - **Isti godišnji pokazatelj najviše jednom** među tragovima (ranije do dva puta, npr. Crna Gora: „Sitne čestice lošija od EU" pa „Sitne čestice 31.–40. mjesto"). Tragovi uživo (`sada_*`) i „Put do 2030" (posebna mapa) se ne računaju kao isti pokazatelj.
  - Trag „blizu prosjeka EU" kaže gdje se vidi: „… blizu prosjeka EU (±10 % – svijetla boja u sredini legende)" (na računaru se natpis u legendi vidi tek na hover).
  - **Listići:** uvijek 6 ikonica lista, i na stranici i u traci na mapi (tamo manje). Izgubljen list je prazan obris, nagnut i spušten; pri gubitku kratka animacija venuća (~0,7 s), pri učitavanju odmah obris.
  - **Pogodak iz trake na mapi:** mapa leti do države (isti let kao klik), obris pulsira ~1 s, rasprši se 9 listova (~1,3 s), a traka tek tada pokaže „Pogođeno!" i link na rezultat („Danas si naučio", „Podijeli").
- Glavni fajlovi: `backend/app/servisi/zagonetka.py` (`NAJRANIJE_STATUS`, `NAJVISE_PO_POKAZATELJU` = 1, `NAJVISE_PO_POKAZATELJU_IZUZETAK` = 2, `ponovljeni_pokazatelji`, redosljed u `sastavi_sigurno`), `backend/testovi/test_zagonetka.py`, `frontend/src/komponente/DijeloviZagonetke.jsx` (`Listici`), `TrakaZagonetke.jsx`, `Mapa.jsx` (prop `proslava`), `StranicaMapa.jsx`, `App.css`, `backend/skripte/provjeri_boje.py`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - **Izuzetak „isti pokazatelj dvaput":** redosljed pokušaja je: sva pravila → izuzetak (isti godišnji pokazatelj dvaput) → tek onda prvo slovo. Izuzetak se dešava samo kod država koje imaju manje od 5 različitih godišnjih tragova za 5 mjesta:
    - **Ukrajina** (uvijek): ima samo CO₂ po stanovniku i sitne čestice (Eurostat je nema), nema „Put do 2030" ni struju uživo, a odnos prema EU smije tek od 3. mjesta;
    - **Gruzija** i **Ujedinjeno Kraljevstvo** (rijetko): 3 pokazatelja + odnos prema EU, odnosno 2 pokazatelja + „Put do 2030" + odnos prema EU. Izuzetak nestaje kad trag uživo zauzme to mjesto; zato zamjena tragom uživo ima prednost ako uklanja ponovljeni pokazatelj.
    - Provjera na 12 dana × 41 država (lokalna baza, 11. 12. 2026): izuzetak kod Ukrajine 12 puta, Gruzije 2, UK 1, ostale države nijednom; odnos prema EU nijednom kao 1. ili 2. trag; prvo slovo nijednom. Kad se izuzetak desi, backend to upiše u log.
  - **Listići bez promjene boje:** korisnik razlikuje list po obliku i ispuni (pun / prazan obris, uspravan / nagnut), jer je zeleno → crveno nečitljivo za daltoniste. Oba stanja su u boji akcenta; kontrast obrisa provjeren u `provjeri_boje.py` (na kartici, podkartici i pozadini stranice, obje teme ≥ 4,9 : 1).
  - **Animacija samo pri gubitku:** komponenta pamti koliko je listova bilo kad se pojavila; samo listovi izgubljeni posle toga dobijaju klasu `vene` (CSS animacija se pusti jednom). Bez efekata i tajmera u Reactu.
  - **Pogodak sa mape bez izbora države:** izbor države bi blago izblijedio ostale države (izuzetak 0,9), a pravilo kaže da se boje pri slavlju ne mijenjaju; zato se samo pali obris (isti sloj kao obris izabrane države, klasa `puls`) i crtaju listovi u sloju iznad mape.
- Ograničenja i poznati problemi: kod Ukrajine se isti pokazatelj uvijek javlja dvaput (nema dovoljno podataka za strožije pravilo).
- Provjera (11. 12. 2026): backend 402 testa (novi: odnos prema EU nikad 1./2., isti pokazatelj samo kad strogi plan ne postoji, tekst „blizu prosjeka"); frontend 62 testa i build; `provjeri_boje.py` prolazi; pregledač: 6 listova na početku, posle pogrešnog pokušaja posljednji dobija animaciju, posle osvježavanja je obris bez animacije, u traci 6 listova, pogodak iz trake (let do Estonije, puls, listovi, pa „Pogođeno!"), uz smanjen pokret bez animacija, konzola bez grešaka.
- Za odbranu:
  - Zašto Ukrajina ponekad dobije dva traga o istom pokazatelju: ima samo dva godišnja pokazatelja, nema struju uživo ni cilj za 2030, pa bez ponavljanja posle 6 tragova ne bi ostala jedna država.
  - Kako se izgubljen list razlikuje od punog bez boje: oblikom i ispunom (prazan, nagnut obris), što radi i za ljude koji ne razlikuju crvenu i zelenu.

## Zagonetka – tragovi iz izvora, prvi trag po danima, veća animacija pogotka – urađeno (2026-12-11)
- Šta radi:
  - **Tragovi iz proizvodnje po izvorima** (panel „Sada"): prednost imaju tragovi o onome što država ima („najviše struje iz hidroelektrana", „iz uglja … više od trećine proizvedene struje"). Za udio izvora bira se **najveći prag** koji važi u svakom od 24 sata (sa rezervom 2 p.p.): tri četvrtine, dvije trećine, polovina, trećina, četvrtina, petina, desetina. Tragovi o odsustvu („nije bilo nuklearnih elektrana", „… uglja") samo ako nijedan trag o prisustvu ne može ući u plan.
  - **Prvi trag dnevne zagonetke** nikad nije o istom pokazatelju kao prvi trag prethodnog dana. „Vježbaj" nema ovo pravilo.
  - **Trag uživo nikad nije prvi** (ranije je trag sa mape „Sada" mogao zamijeniti 1. trag).
  - **Animacija pogotka sa mape:** puls obrisa i 20 većih listova kreću zajedno, čim let stigne; listovi brzo izlete (~0,3 s) pa polako padaju i nestaju (~1,4 s); „Pogođeno!" se pojavi dok listovi još padaju.
- Glavni fajlovi: `backend/app/servisi/zagonetka.py` (`PRAGOVI_IZVORA`, `GRUPE_PRVOG_TRAGA`, `pokazatelji_prvog_traga`, `umetni_uzivo`, `sastavi_sigurno`), `backend/app/citanje_zagonetke.py`, `backend/app/api/zagonetka.py`, `backend/testovi/test_zagonetka.py`, `frontend/src/komponente/Mapa.jsx`, `TrakaZagonetke.jsx`, `App.css`.
- Endpointi: bez promjena (`GET /api/zagonetka` za dnevnu igru prosljeđuje grupu pokazatelja dana).
- Odluke i zašto:
  - **Prvi trag po grupama, ne „pogledaj juče":** pokazatelji su podijeljeni u dvije grupe koje se smjenjuju po danima: (CO₂, otpad) i (obnovljivi izvori, sitne čestice, Put do 2030). Dva uzastopna dana zato nikad nemaju prvi trag o istom pokazatelju, pa ni iste vrste i o istom pokazatelju. Da plan zavisi od plana prethodnog dana, taj bi zavisio od prekjučerašnjeg i tako unazad (sporo i krhko, a plan se mijenja i kad se baza osvježi). Ako za neku državu nijedan prvi trag iz grupe ne ide, pravilo se popušta i to se upiše u log. Na provjeri (12 dana × 41 država) to se nije desilo nijednom.
  - **Najveći prag udjela:** „više od trećine" kaže više o državi i jače sužava izbor nego „više od 10 %". Rezerva od 2 p.p. je tu da uslov jasno važi i kad se podaci za posljednji sat malo promijene.
  - **Prisustvo prije odsustva:** „bez nuklearnih" važi za većinu država i korisnika ne uči ništa o tome šta država ima. Na 12 dana × 41 država: 181 trag „najviše iz …", 235 tragova „više od … iz …", samo 14 o odsustvu.
  - **Prvi trag nikad uživo:** podaci uživo se mijenjaju svakog sata, pa bi se prvi trag mogao razlikovati među korisnicima i ne bi se mogao porediti sa jučerašnjim.
- Ograničenja i poznati problemi: kod države koja nema struju uživo (npr. Turska, Ukrajina) tragova iz izvora nema, pa ostaju samo godišnji tragovi.
- Provjera (11. 12. 2026): backend 406 testova (novi: grupe prvog traga se smjenjuju i plan ih poštuje, trag uživo nikad prvi, najveći prag udjela, prednost traga o prisustvu); frontend 62 testa i build; pregledač: listovi (20) i puls kreću u istom trenutku (~0,8 s posle Enter, uz let i odgovor servera), „Pogođeno!" posle ~1,3 s dok listovi još padaju, listovi nestaju posle ~2,3 s; uz smanjen pokret bez animacija; konzola bez grešaka.
- Za odbranu:
  - Zašto pravilo o prvom tragu ne gleda jučerašnji plan, nego grupe pokazatelja po danima.
  - Zašto je trag „iz uglja više od polovine struje" bolji od traga „bez nuklearnih elektrana".

## Zagonetka na mapi – kompaktna kartica sa svim tragovima – urađeno (2026-12-11)
- Šta radi:
  - **Računar:** dok je zagonetka u toku (dnevna ili „Vježbaj"), na `/mapa` umjesto trake ispod mape stoji **kartica gore lijevo preko mape** (14 px od ivica, 290 px). U njoj: zaglavlje („Zagonetka", „Odgovara X od 41", dugme za skupljanje), 6 listića (18 px), **6 redova tragova** u jednom redu (broj u krugu, ikonica vrste, kratka verzija traga, „…" ako je duža), pogrešni pokušaji (strelica + km), polje „Upiši državu…", „Pogodi" i „Pomoć".
  - Ikonice vrste: mapa (godišnji pokazatelj, Put do 2030), munja (uživo), tabela (rang), panel države (Trend, Vremeplov, poređenje sa imenovanom državom), globus (odnos prema EU, prvo slovo), pribadača (susjed); neotkriven trag: katanac, isprekidan okvir i tekst „posle promašaja ili Pomoći" (6.: „susjed – posljednji trag"). Najnoviji trag ima tirkiznu ivicu.
  - **Klik na red** ga otvori: cijela rečenica i „Traži na sajtu →" (ista odredišta kao ranije); otvoren je najviše jedan red, drugi klik ga zatvara.
  - **Skupljanje:** kartica postane pilula „Zagonetka · trag N/6 · K listića"; klik je otvara. Stanje se pamti u pregledaču (`zagonetka_skupljena` u `ze_v1`, samo preko `lib/lokalno.js`).
  - Kartica **nikad ne prelazi legendu**: mapa mjeri gornju ivicu legende (`--vrh-legende`), a lista tragova dobija svoj skrol kad ne staje (npr. 1366×768 uz legendu „Put do 2030").
  - **Mapa računa karticu:** „Cijela Evropa", „Zapadni Balkan", let do države (klik) i let pri pogotku koriste `paddingTopLeft` = 14 + 290 + 16 = 320 px, pa ništa važno ne završi ispod kartice. Pri otvaranju i skupljanju kartice mapa se glatko pomjeri (0,6 s), **isti zum**; uz smanjen pokret odmah.
  - **Zum (+/−)** je sada desno, ispod „Cijela Evropa" / „Zapadni Balkan" (uvijek, ne samo u zagonetki); ranije su bili Leaflet-ovi gore lijevo.
  - **Telefon (do 768 px):** donji list umjesto kartice. Skupljen: ručka, listići i „Odgovara X od 41", posljednji trag punom rečenicom, polje i „Pogodi", dugme „Svi tragovi (N) i pokušaji". Izvučen (ručkom, povlačenjem gore ili dugmetom, ~70 % visine): svi tragovi punom rečenicom sa meta-redom (vrsta · odgovara · Traži →), zaključani tragovi, pokušaji; polje (i „Pomoć") ostaje dolje. Povlačenje dolje ili dodir na mapu ga skuplja. Pri izvlačenju se stranica pomjeri tako da je mapa odmah ispod gornje trake, pa ostaje vidljiva iznad lista.
  - **Backend: kratka verzija traga.** Uz svaki trag generator vraća i `kratko` (najviše 32 znaka), npr. „Više OIE nego Italija", „Prljavija nego Švedska", „Sitne čestice: 11.–20. mjesto", „Trend: CO₂ pao > 25 %", „Put do 2030: kasni", „Iz uglja > ½ struje", „Članica EU", „Susjedna država: Španija", „Bez kopnene granice".
- Glavni fajlovi: `frontend/src/komponente/ZagonetkaNaMapi.jsx` (kartica i donji list), `Mapa.jsx` (razmak za karticu, pomjeranje, zum, mjerenje legende, let pri pogotku), `stranice/StranicaMapa.jsx`, `pogledMape.js` (`RAZMAK_KARTICE_ZAGONETKE`, `pomakZaKarticu`), `zagonetka.js` (`grupaTraga`, `brojListica`, `kratkiTrag`), `useIgra.js` (`igraUToku`), `lib/lokalno.js`, `App.css`, `index.css` (`--ivica-jaca`); `backend/app/servisi/zagonetka.py` (`kratko`), `app/api/sheme.py`, `app/api/zagonetka.py`; testovi `test_zagonetka.py`, `pogledMape.test.js`, `zagonetka.test.js`; `backend/skripte/provjeri_boje.py`. Skice: `docs/dizajn/skice/zagonetka-mapa-kartica.html`, `zagonetka-telefon.html`.
- Endpointi: `POST /api/zagonetka/stanje` i `/pokusaj` – svaki trag ima novo polje `kratko`.
- Odluke i zašto:
  - **Koliko se mapa pomjeri:** pri otvaranju kartice mapa se pomjeri udesno samo onoliko koliko treba da zapadna ivica Evrope (Island) ne bude ispod kartice: pomak = 320 px − udaljenost Islanda od lijeve ivice (ništa ako je već dalje od 320 px). Ako je korisnik zumirao pa je Evropa odsječena s lijeva, pomak je cijelih 320 px: ono što se vidjelo uz lijevu ivicu ode desno od kartice. Zum se ne mijenja. Pri skupljanju mapa se vrati za isti pomak; ako je kartica bila otvorena od učitavanja (ili posle novog pogleda), Evropa se vrati na sredinu. Na hostingu je izmjereno ~200 px slobodno lijevo od Islanda (pomak ~120 px); lokalno, u „Cijela Evropa" bez kartice, Island je na ~287 px, pa je pomak 33 px. Pravilo je isto, a broj zavisi od veličine mape.
  - **Novi pogled sa otvorenom karticom** („Cijela Evropa", država, pogodak) koristi `paddingTopLeft`, pa Leaflet sam smjesti Evropu ili državu u slobodan dio mape.
  - **Let pri pogotku** ide do najvećeg dijela države (kopna), ne do okvira sa ostrvima: Portugal sa Azorima je ranije završavao u okeanu, a listići su izlijetali iz mora. Klik na državu ostaje kao ranije.
  - **Kratka verzija bez padeža:** „nego Italija" (nominativ) umjesto „od Italije", jer tabela država nema padeže. Za dugačke nazive (Ujedinjeno Kraljevstvo, Bosna i Hercegovina, Sjeverna Makedonija) koriste se „UK", „BiH", „S. Makedonija". Uz munju „Prljavija nego X" ne ponavlja „struja".
  - **Stari zapis u pregledaču** (igra započeta prije ove izmjene) nema `kratko`: tada se prikazuje puna rečenica, skraćena sa „…".
  - **Lista prijedloga pri upisu države** (dopuna na zahtjev tima): kartica zagonetke stoji u istom sloju kao legenda, a iznad nje (z-index 810 prema 800), pa legenda nikad ne prekriva ponuđene države. Ranije je kartica bila unutar sloja mape (`.mapa-povrsina`, `isolation: isolate`), pa je lista bila ispod legende. Lista se otvara ispod polja ako tamo ima mjesta, inače iznad (preko tragova), a visina joj je najviše koliko ima prostora. Tako je ne siječe ivica mape (`.mapa-kartica` ima `overflow: hidden`) ni ekran. Isto važi u donjem listu na telefonu i na `/zagonetka`. U kartici je lista široka kao cijeli red (polje i dugmad), pa i „Sjeverna Makedonija" stane u jedan red.
  - **Boje:** samo postojeće promjenljive i nova `--ivica-jaca` (okvir kartice i pilule, isprekidani zaključani tragovi), provjereno u `provjeri_boje.py` u obje teme.
- Ograničenja i poznati problemi:
  - `TrakaZagonetke.jsx` i stilovi `.traka-zagonetke` se više ne koriste. Nisu obrisani jer se fajlovi ne brišu bez pitanja tima.
  - Između 769 i 900 px kartica stoji preko mape, a panel države je ispod mape.
- Provjera (11. 12. 2026):
  - Backend: 407 testova (novi: svaka vrsta traga ima `kratko` do 32 znaka, i sa svim državama kao imenovanim). Na pravim podacima je 9129 kratkih tragova, najduži ima 32 znaka.
  - Frontend: 64 testa i build.
  - `provjeri_boje.py`: sve prolazi u obje teme.
  - Pregledač 1536×864 i 1366×768, obje teme: kartica ne prelazi legendu (i uz „Put do 2030"), Leaflet-ovog zuma nema, a zum je desno. Otvoren je najviše jedan red, skupljanje se pamti. Pomak mape je 33 px tamo i nazad. Uz smanjen pokret se mapa pomjeri odmah. Vježbaj do kraja: listići izlijeću na x = 673 px, u sredini slobodnog dijela desno od kartice (provjereno za Portugal, Španiju, Norvešku, Grčku i Crnu Goru).
  - Pregledač 375 px: skupljen list, izvlačenje, dodir na mapu ga skuplja, povlačenje ručke gore ga izvlači. Konzola bez grešaka.
- Za odbranu:
  - Zašto mapa pri otvaranju kartice ne mijenja zum, nego se pomjeri samo onoliko koliko treba, i kako se to računa.
  - Zašto backend šalje i kratku i punu verziju traga, umjesto da frontend skraćuje rečenicu.
  - Zašto pogodak leti do najvećeg dijela države, a ne do cijelog okvira države.

## Hosting: backend na plaćenom planu – urađeno (2026-12-11)
- Šta radi: backend `zelena-evropa-api` je na Renderu prebačen sa besplatnog na plaćeni plan (Starter, 0,5 CPU, 512 MB). Prebacio ga je tim preko Dashboarda; `render.yaml` je usklađen (`plan: starter`). Frontend (`zelena-evropa`, Static Site) ostaje besplatan.
- Glavni fajlovi: `render.yaml`.
- Endpointi: bez izmjena.
- Odluke i zašto:
  - **Besplatni backend spava** posle 15 minuta bez posjeta. Dok spava, APScheduler ne radi, pa se struja i vazduh ne osvježavaju. Mapa „Sada" je zato pokazivala podatke stare i po 10 sati.
  - **Posle buđenja države su imale različite sate.** Prvi zahtjev pokreće osvježavanje u pozadini (provjera zastarjelosti), ali korisnik odmah dobija stare podatke. Upiti ka ENTSO-E traju (najviše 5 istovremeno, jedan upit i do ~20 s), pa su neke države već bile osvježene, a neke još nisu.
  - **Plaćeni backend ne spava**, pa APScheduler u samom FastAPI procesu (`app/main.py`) radi stalno: živi podaci svakog sata u hh:20 UTC (ENTSO-E kasni ~1 h), vijesti na 3 sata u hh:40, i jednom odmah posle svakog pokretanja ili deploy-a. Spoljni okidač (cron servis, GitHub Actions) nije potreban; `POST /api/osvjezi` ostaje za ručno pokretanje i za Vercel varijantu.
  - Starter je dovoljan: osvježavanje struje traje oko minut, a uvicorn radi sa jednim procesom, pa postoji tačno jedan raspored (nema dvostrukog osvježavanja).
- Ograničenja i poznati problemi:
  - Države i dalje mogu imati različit posljednji sat jer izvori kasne različito (npr. ENTSO-E za Crnu Goru ~15 h, ostali Balkan ponekad više). To je osobina izvora, ne hostinga. Razlika zbog spavanja servera nestaje.
  - Ako ENTSO-E ne radi baš u hh:20, sljedeći automatski pokušaj je za sat (ili ranije, ako neko otvori stranicu: provjera zastarjelosti, najranije 10 min posle neuspjelog pokušaja). Propušteni sati se dopune sami jer se preuzima od posljednjeg sačuvanog sata (uz 6 h preklapanja).
  - Godišnji podaci se i dalje ubacuju ručno skriptom `uvoz_godisnjih.py` (namjerno, pravilo 6).
  - Plan se plaća mjesečno; posle predaje i ocjene tim odlučuje da li ga vraća na besplatni.
- Za odbranu:
  - Zašto je na besplatnom planu „Sada" pokazivao stare podatke i različite sate po državama.
  - Gdje se nalazi raspored osvježavanja i zašto mu na plaćenom planu ne treba spoljni okidač.
  - Zašto države i na plaćenom planu mogu imati različit posljednji sat.

## Režim „Sada": ponovni pokušaj, prosjek EU iz istog sata, vrijeme preuzimanja, „stariji podatak" – urađeno (2026-12-11)
- Šta radi (ispravke posle pregleda na hostingu 11. 12. oko 13:30):
  1. **Ponovni pokušaj u hh:50:** ako osvježavanje struje u hh:20 nije uspjelo, raspored ga ponavlja u hh:50. Ako je uspjelo ili još traje, ne radi ništa.
  2. **README:** backend je na plaćenom planu i ne gasi se.
  3. **Prosjek EU iz istog sata:** svaka država se poredi sa prosjekom EU iz sata kome pripada njen podatak: boja na mapi, oblačić (tooltip), kartica na telefonu, panel i „Moj dan" („x % iznad EU", utičnica). Ranije je Njemačka (11–12 h) poređena sa prosjekom iz 02–03 h. Ako za taj sat prosjek ne postoji (ima ga tek kad podatke ima bar 20 članica), uzima se najbliži raspoloživi i piše iz kog je sata. Legenda ispod mape i dalje pokazuje najnoviji prosjek EU.
  4. **Vrijeme preuzimanja:** nova tabela `struja_preuzimanja` (država, kad je njena proizvodnja posljednji put upisana). „Preuzeto …" u panelu i u „Moj dan" pokazuje vrijeme za tu državu, a „ažurirano …" ispod mape vrijeme kad je posljednja država dobila podatke.
  5. **„Stariji podatak" umjesto „kasni":** oznaka stoji tek kad se posljednji potpuni sat završio prije više od 3 sata (ranije: 6 h od početka sata). Kad je podatak stariji od 24 h (npr. Crna Gora), panel umjesto „Uživo" pokazuje „Stariji podatak" (ikonica sata), a napomena ispod brojke kaže od kada je podatak.
  6. **Napomena sa stvarnim izvorom:** za Ujedinjeno Kraljevstvo piše NESO, za Dansku Energinet, a ne ENTSO-E.
- Glavni fajlovi: `backend/app/main.py`, `backend/app/osvjezavanje.py` (`treba_ponoviti_struju`, `ponovi_struju_ako_nije_uspjela`, upis u `struja_preuzimanja` u `_upisi`), `backend/app/modeli.py` (`StrujaPreuzimanje`), `backend/app/servisi/struja.py` (`prosjek_eu_za_sat`), `backend/app/citanje_zivih.py` (`stariji_podatak`, `stariji_od_dana`), `backend/app/api/sada.py`, `backend/app/api/moj_dan.py`, `backend/app/api/sheme.py`, `backend/skripte/prenesi_zive_na_neon.py`; frontend `bojenjeMape.js`, `PanelSada.jsx`, `TabelaSada.jsx`, `Uzivo.jsx`, `MojDanStruja.jsx`, `mojDanKartice.js`, `Legenda.jsx`; `README.md`.
- Endpointi (izmjene u odgovorima):
  - `GET /api/sada/mapa`: svaka vrijednost ima `prosjek_eu` (sat, intenzitet, udio OIE, `isti_sat`), `stariji_podatak` i `napomena_starijeg_podatka`; `kasni` → `stariji_podatak`, `granica_kasnjenja_h` → `granica_starijeg_podatka_h`. `azurirano.struja` je posljednje preuzimanje.
  - `GET /api/sada/drzava/{iso3}`: `struja.prosjek_eu` iz sata države, `struja.preuzeto`, `struja.stariji_podatak`, `struja.stariji_od_dana`, `struja.napomena_starijeg_podatka`.
  - `GET /api/moj-dan`: `struja.prosjek_eu` iz sata vrijednosti „sada", `struja.preuzeto`, `struja.stariji_podatak`.
- Odluke i zašto:
  - **Zašto natpis nije pratio podatke:** na hostingu osvježavanje struje traje 5–7 minuta (113 upita, ENTSO-E sporo odgovara). Svaka država se upisuje čim stigne, ali „posljednji uspjeh" se upisuje tek na kraju, i to sa vremenom početka. Dok traje (a na besplatnom planu se server gasio i usred osvježavanja), mapa je imala nove sate, a natpis staro vrijeme. Sada se vrijeme bilježi po državi, u istoj transakciji kao njeni podaci.
  - **Uspjeh struje:** osvježavanje je uspjelo samo ako je bar jedna država dobila novu proizvodnju **i** ENTSO-E je odgovarao (prekidač nije uključen). Ako ENTSO-E ne radi, a NESO i Energinet rade, to nije uspjeh, pa se ponavlja u hh:50 (i na zahtjev, posle 10 min).
  - **Ponovni pokušaj po stanju iz baze:** gleda se posljednji pokušaj i posljednji uspjeh (`osvjezavanja`), a ne promjenljiva u memoriji, pa radi i posle restarta. Ako je u međuvremenu zahtjev pokrenuo uspješno osvježavanje, hh:50 ne radi ništa.
  - **Prosjek EU za stariji sat:** panel i „Moj dan" čitaju sve države od sata svoje države (najviše 7 dana), a ne samo posljednjih 48 h, da bi prosjek postojao i za Crnu Goru i Sj. Makedoniju. Kad su dva sata jednako blizu, uzima se raniji, jer za njega stigne više država.
  - **„Moj dan" kad je podatak stariji:** tada je „sada" procjena za tekući sat. Za njega prosjek EU još ne postoji, pa se uzima najnoviji i piše iz kog je sata.
  - **Prag 3 h od kraja sata:** ENTSO-E objavi sat ~1 h posle kraja, a osvježavamo u hh:20, pa je posljednji sat uobičajeno najviše ~2,5 h star (od kraja). Granica od 3 h zato označava samo države za koje izvor stvarno kasni. Riječ „kasni" je izbačena jer u „Put do 2030" znači da država kasni za ciljem.
  - **Napomena za NESO i Energinet** ne kaže „objavljuje sa zakašnjenjem" (oni objavljuju odmah), nego „novije još nije objavio ili ih još nismo preuzeli", jer ne znamo koje je od to dvoje.
- Ograničenja i poznati problemi:
  - „Preuzeto" za državu znači kad smo posljednji put dobili njene podatke, a ne kad je izvor objavio novi sat. Za Crnu Goru se svakog sata ponovo preuzima posljednjih 6 h (preklapanje), pa „Preuzeto" bude svjež, a posljednji sat i dalje star; zato uz takav podatak stoji „stariji podatak" i vrijeme posljednjeg sata.
  - Za državu bez zapisa u `struja_preuzimanja` (podaci od prije ove izmjene, do prvog sljedećeg osvježavanja) panel pokazuje opšte vrijeme ažuriranja.
  - Promijenjeni su nazivi polja u API odgovorima (`kasni` → `stariji_podatak`). Frontend i backend se deploy-uju zajedno, pa to nije problem, ali stari frontend sa novim backendom ne bi prikazao oznaku.
  - Osvježavanje struje traje 5–7 minuta (lokalno 439 s, na Renderu 326 s), više od ~2 minuta iz pravila 4; uzrok je spori ENTSO-E (najviše 5 istovremenih upita).
- Provjera (11. 12. 2026):
  - Backend: 425 testova (novi: ponovni pokušaj i kad se ne pokreće, „samo NESO nije uspjeh", zapis preuzimanja po državi, prosjek EU za sat i najbliži sat, `test_sada_api.py` na probnoj bazi: mapa, panel i „Moj dan").
  - Frontend: 67 testova i build.
  - Lokalno na pravim podacima, posle osvježavanja: „stariji podatak" ima 5 od 37 država (BGR, IRL, ALB, MNE, MKD); Njemačka 11–12 h UTC poređena sa prosjekom EU iz istog sata; samo Velika Britanija (12–13 h UTC) dobija prosjek iz prethodnog sata, uz oznaku; „ažurirano" ispod mape prati posljednje preuzimanje.
- Za odbranu:
  - Zašto natpis „ažurirano" ispod mape nije pratio podatke na mapi i kako ga sada pratimo.
  - Kako se bira prosjek EU za poređenje kad za sat države još nema dovoljno članica sa podacima.
  - Kada se pokreće ponovni pokušaj u hh:50 i zašto se gleda baza, a ne promjenljiva u memoriji.

## Pregled sa hostinga: 20 ispravki (tekstovi, brojevi, vijesti, zagonetka, sitnice) – urađeno (2026-12-11)
- Šta radi (po grupama, svaka tačka poseban commit):
  - **Tekstovi:** svuda „Vremeplov"; početna kaže „8 prikaza na mapi" (4 godišnja pokazatelja, Put do 2030 i 3 uživo), ne „15 pokazatelja"; „od 41 države" i „1 listić"; tačan status prema EU (Crna Gora, Srbija, Albanija, Sjeverna Makedonija, BiH, Moldavija, Ukrajina, Gruzija i Turska su kandidati, Kosovo potencijalni kandidat; Turska je u Energetskoj zajednici samo posmatrač), uz izvor; Vremeplov ne piše „na tom nivou je Malta bila 2015. (3,82 t)" kad se vrijednost razlikuje više od 3 %, nego „taj nivo je prešla 2015.: sa A na B"; oznaka traga kaže gdje se trag stvarno provjerava; „najbolji vazduh do kraja dana"; tabele sa istim brojem decimala u koloni i godinom u istom obliku („2023.").
  - **Brojevi:** udjeli (OIE godišnje, OIE u struji, Put do 2030) se porede kao dvije vrijednosti („39,8 % · EU 26,2 % · bolje"), bez „p.p." i bez „51,9 % iznad EU"; legenda sa stvarnim rasponima; procjene u „Moj dan" počinju sa „Procjena:", a kartica „Struja sada" piše „procjena" kad je vrijednost procjena; ⓘ za otpad: mala prijavljena količina može značiti i neprikupljen otpad; Put do 2030: rečenica sa osnovom statusa u panelu, kolona „Tempo udjela" u tabeli, legenda objašnjava „premalo podataka" i „nema podatka".
  - **Vijesti:** izuzeci tema (npr. „Ministarstvo energetike" samo po sebi nije tema), preskakanje markiranja goriva, kvarova („izgorjela"), najava „Boje jutra"; CEDIS izbačen iz liste tema; ranije vijesti koje više ne prolaze filter se brišu. Ista vijest na engleskom i srpskom (BGEN) se prikazuje jednom, na srpskom; naslovi na ćirilici se preskaču samo u BGEN srpskom feedu (makedonske verzije; vidi sljedeći unos). Podnožje navodi i izvore vijesti.
  - **Zagonetka i mapa:** trag uživo „čistija nego Njemačka / EU u svakom od 24 sata" vodi na mapu „Sada" sa `?poredi=DEU` (ili `EU`), pa grafik 7 dana svake otvorene države ima isprekidanu liniju za poređenje (dugme „Ukloni liniju"). Kartica zagonetke na mapi postoji samo kad se dođe iz igre (`?zagonetka=dnevna|vjezba`), ostaje dok se kreće po mapi, nestaje posle kraja (pri sljedećem izboru) ili na „Zatvori"; iz menija, sa početne ili direktnim linkom je nema. Telefon: „Cijela Evropa", početni pogled i zum računaju dio mape ispod donjeg lista; list se spušta u tanku traku.
  - **Sitnice:** viši grafik trenda (270 px); vazduh kaže koji zagađivač određuje indeks kad to nije PM2.5 (npr. Pariz: indeks 51, PM2.5 nizak, a NO₂ visok).
- Glavni fajlovi: `frontend/src/formati.js` (`odDrzava`, `decimaleZaKolonu`, `tekstPremaEuUdio`, `rasponKlase`), `frontend/src/tekstovi.js` (`statusDrzave`, `tekstGlavnogZagadjivaca`), `backend/app/servisi/vremenska_masina.py` (`isti_nivo`), `backend/app/servisi/put_do_2030.py` (`osnova_statusa`, `osnova_kratko`), `backend/app/servisi/vijesti.py` (izuzeci tema, `link_drugog_jezika_iz_html`, `je_cirilica`), `backend/app/preuzimanje/prevodi.py`, `backend/app/osvjezavanje.py` (`povezi_prevode`, `ukloni_van_teme`), `data/vijesti_teme.csv` (kolona `vrsta`), `data/vijesti_preskoci.csv`, `data/rss_izvori.csv` (kolona `prevod_od`), `backend/app/api/sada.py` (`/api/sada/eu`), `backend/app/preuzimanje/openmeteo.py` (podindeksi), `backend/app/servisi/vazduh.py` (`glavni_zagadjivac`), `frontend/src/komponente/GrafikSata.jsx`, `PanelSada.jsx`, `ZagonetkaNaMapi.jsx`, `Mapa.jsx`, `frontend/src/pogledMape.js` (`pokrivenoListom`), `frontend/src/stranice/StranicaMapa.jsx`.
- Endpointi: novi `GET /api/sada/eu` (prosjek EU po satu, 7 dana); `GET /api/drzave/{iso3}/put-do-2030` ima polje `osnova`; `GET /api/put-do-2030` ima `osnova_kratko` po državi; vazduh u odgovorima ima `glavni_zagadjivac`; link traga zagonetke ima `poredi`.
- Odluke i zašto:
  - Udio se ne poredi u procentima razlike („51,9 % iznad EU" zvuči kao 51,9 procentnih poena), nego kao dvije vrijednosti; „% godišnje" u Put do 2030 je promjena samog udjela (20 % → 21 % = 1 % godišnje), što piše u ⓘ.
  - Rečenica o statusu pominje kad je posljednja vrijednost daleko od linije trenda (npr. Slovačka 2025: 16,3 %, linija 18,6 %), jer se procjena računa sa linije, ne od posljednje vrijednosti.
  - Par EN/SR se prepoznaje iz prekidača jezika na stranici članka (čita se samo početak stranice, do 256 KB), u oba smjera, jer sajt ponekad poveže samo jedan. Link engleske verzije se pamti uz srpsku, pa se engleska u sljedećim osvježavanjima preskače bez novog čitanja stranice.
  - Kartica zagonetke ide preko parametra u adresi, ne preko „igra je u toku": tako je kartica tamo gdje je korisnik traži, a ne na svakoj posjeti mape.
  - Glavni zagađivač je najveći podindeks (EEA indeks je po definiciji najveći od podindeksa PM2.5, PM10, NO₂, O₃, SO₂), iz istog Open-Meteo poziva (bez dodatnih zahtjeva).
- Ograničenja i poznati problemi:
  - Par vijesti EN/SR se ne prepozna ako sajt ne poveže verzije ni u jednom smjeru; tada se vide obje.
  - `glavni_zagadjivac` postoji samo za sate preuzete posle ove izmjene (stariji redovi imaju prazno, pa se rečenica ne prikazuje).
  - Linija za poređenje se crta samo za struju (OIE, intenzitet), ne za vazduh.
  - `frontend/src/komponente/TrakaZagonetke.jsx` (stara traka zagonetke) se više nigdje nije koristila; obrisana uz odobrenje tima (vidi sljedeći unos).
  - Commit `c33c24c` (Vremeplov u zagonetki) je imao sintaksnu grešku (zagrada); popravljeno odmah u `0ce6347`.
- Za odbranu (2–3 stvari):
  - Zašto „39,8 % · EU 26,2 %" umjesto „51,9 % iznad EU" (procenti razlike i procentni poeni zvuče isto, a nisu).
  - Kako aplikacija prepoznaje istu vijest na dva jezika i zašto se link pamti (manje zahtjeva prema sajtu izvora).
  - Zašto indeks vazduha može biti „umjeren" iako je PM2.5 nizak (indeks je najveći podindeks, ovdje NO₂).

## Dopuna pregleda: vrijeme na mapi „Sada", ćirilica, jezik vijesti, sitnice – urađeno (2026-12-11)
- Šta radi:
  - **Vrijeme na mapi „Sada"** (panel, oblačić, tabela, grafik 7 dana): sva vremena po srednjoevropskom vremenu, uz oznaku „(srednjoevropsko vrijeme)". Ranije je svaka država prikazivala svoje lokalno vrijeme, pa je Ujedinjeno Kraljevstvo izgledalo sat iza („Preuzeto 13:40" dok natpis ispod mape kaže 14:40), a Grčka, Finska i baltičke države sat ispred. Podaci su bili ispravni (backend sve čuva i računa u UTC; NESO i Energinet se čitaju kao UTC), pogrešan je bio samo prikaz. Prosjek EU „iz 11:00–12:00" za UK je bio 12:00–13:00 po našem vremenu, isti koji je u legendi. UK zaista ima sat noviji podatak od većine država: NESO objavljuje brže od ENTSO-E, pa za taj sat prosjek EU još ne postoji. „Moj dan" ostaje po vremenu izabrane države (lični pregled).
  - „24 članice" (padež prema broju, `brojClanica`).
  - Ćirilica se preskače samo u BGEN srpskom feedu (nova kolona `preskoci_cirilicu` u `data/rss_izvori.csv`); vijesti na ćirilici iz drugih izvora ostaju.
  - Početna: „8 pokazatelja na mapi".
  - Obrisana stara traka zagonetke (`TrakaZagonetke.jsx`) i njeni stilovi.
  - Jezik vijesti se ne prikazuje nigdje (oznake EN/SR/CG i „Jezik: …" uklonjene); polje `jezik` ostaje u bazi i API-ju.
- Glavni fajlovi: `frontend/src/formati.js` (`ZONA_MAPE`, `OZNAKA_ZONE_MAPE`, `brojClanica`), `frontend/src/bojenjeMape.js`, `komponente/PanelSada.jsx`, `komponente/TabelaSada.jsx`, `komponente/Legenda.jsx`, `komponente/Vijesti.jsx`, `backend/app/servisi/vijesti.py`, `backend/app/osvjezavanje.py`, `data/rss_izvori.csv`.
- Endpointi: bez izmjena.
- Odluke i zašto: na mapi se države porede međusobno, pa vrijeme mora biti u jednoj zoni (ista kao natpis „ažurirano" ispod mape i legenda). U „Moj dan" korisnik gleda svoj grad, pa je tamo bolje vrijeme te države.
- Ograničenja i poznati problemi: korisnik van srednjoevropske zone na mapi vidi srednjoevropsko vrijeme, a ne svoje (piše uz vrijeme).
- Za odbranu (2–3 stvari):
  - Zašto je UK izgledao „sat iza" iako su podaci bili tačni (UTC u bazi, prikaz po zoni države).
  - Zašto je UK često sat ispred drugih država po posljednjem satu (NESO objavljuje brže od ENTSO-E) i šta tada piše za prosjek EU.
  - Zašto se ćirilica preskače samo u jednom izvoru (makedonske verzije istih vijesti), a ne svuda.

## Druga provjera na hostingu: Put do 2030, Vremeplov, panel, zagonetka na telefonu, Moj dan – urađeno (2026-12-11)
- Šta radi:
  - **Put do 2030 – nova procjena:** vrijednost 2030. = posljednja vrijednost + stvarni tempo × broj godina od posljednje godine do 2030. Ranije je procjena bila vrijednost linije trenda u 2030., pa se status nije slagao sa kolonom „Tempo udjela" (Slovačka: „raste 0,7 %, treba 1,7 %" bila je „blizu cilja", jer je posljednja vrijednost 2025. bila ispod linije). Pragovi su isti: „na putu" kad procjena dostiže cilj, „blizu cilja" kad je najviše 3 % ispod. Tempo između −0,05 i 0,05 piše se „ne raste" i ne računa se kao nazadovanje. Rečenica u panelu je kraća: „Od 2016. raste oko 0,7 % godišnje, a do cilja treba 1,7 % godišnje. Tim tempom bi 2030. bio oko 19,7 % – kasni." Na grafiku isprekidana linija ide od posljednje vrijednosti do 2030. („Procjena (dosadašnji tempo)"). U legendi nema duplih zagrada.
  - **Promjene statusa** (lokalna baza, ista kao Neon): **Slovačka** blizu cilja → **kasni**; **Hrvatska** nazaduje → **kasni** (tempo −0,02 je sada „ne raste"). Ostale države su zadržale status (Belgija ostaje „blizu cilja": 0,8/1,4, procjena 18,8 %).
  - Vremeplov: razmak između rečenica („…na 3,82 t. Za 10 godina…").
  - Panel države uz Obnovljive izvore: „Put do 2030" se prikazuje samo jednom (ispod brojke); ćelija u „Ostali pokazatelji" se tada ne ponavlja.
  - Zagonetka na telefonu: kad se dođe sa izabranom državom (npr. `?drzava=ITA&zagonetka=vjezba`), mapa se pri otvaranju pomjeri (bez zuma) da država bude u vidljivom dijelu iznad donjeg lista. Čip u listu je kratak („9 od 41"; riječ „Odgovara" ostaje za čitač ekrana) i ne lomi se.
  - Vijesti: naziv izvora bez oznake jezika („Balkan Green Energy News", ne „… (srpski)") uz vijest, u „Foto: …" i u spisku izvora (`naziv_za_prikaz`); oznaka ostaje samo u bazi, da se razlikuju dva BGEN feeda.
  - Moj dan, struja: udio OIE (iz posljednjeg izmjerenog sata) se poredi sa prosjekom EU iz istog sata (novo polje `prosjek_eu_izmjereni`); ako za taj sat nema prosjeka, uz „EU" piše sat. Npr. Crna Gora juče 23 h: 59,1 % naspram EU 42,8 % iz istog sata (ranije 48,6 % iz tekućeg sata).
- Glavni fajlovi: `backend/app/servisi/put_do_2030.py`, `backend/app/api/put_i_masina.py`, `backend/app/api/moj_dan.py`, `backend/app/api/sheme.py`, `frontend/src/komponente/LegendaPuta.jsx`, `PutDo2030.jsx`, `VremenskaMasina.jsx`, `PanelDrzave.jsx`, `Mapa.jsx`, `DijeloviZagonetke.jsx`, `ZagonetkaNaMapi.jsx`, `MojDanStruja.jsx`.
- Endpointi: `GET /api/moj-dan` ima novo polje `struja.prosjek_eu_izmjereni`; ostali bez izmjena u obliku.
- Odluke i zašto: procjena od posljednje vrijednosti je jednostavna za objasniti (dva broja u tabeli daju status) i ne zavisi od toga koliko je posljednja godina iznad ili ispod linije. Tempo ostaje nagib regresije za do 10 godina, da jedna neobična godina ne odredi tempo. Poređenje sa EU uvijek iz istog sata, jer se udio OIE mijenja tokom dana (noću nema sunca).
- Ograničenja i poznati problemi: procjena sada jače zavisi od posljednje godine (ako je ona neobično loša ili dobra, procjena je niža ili viša); pretpostavka „tempo se nastavlja" ostaje.
- Za odbranu (2–3 stvari):
  - Kako se računa procjena za 2030. i zašto je status sada uvijek objašnjiv iz kolone „Tempo udjela" (primjer Slovačke).
  - Zašto tempo oko nule nije „nazaduje" (Hrvatska).
  - Zašto se udio OIE države poredi sa EU iz istog sata, a ne sa najnovijim prosjekom.

## Četiri sitnice: padež u tragu, detalj traga uživo, Kosovo, zaključani tragovi – urađeno (2026-12-11)
- Šta radi:
  - Trag o granici u instrumentalu: „Graniči se sa Finskom", „… sa Bosnom i Hercegovinom", „… sa Ujedinjenim Kraljevstvom". Oblici za svih 41 država su u `backend/app/padezi.py` (test provjerava da nijedna država iz `data/drzave.csv` ne fali; za nepoznatu državu ostaje „sa državom X").
  - Kraj zagonetke („Danas si naučio"), trag uživo „u svakom od posljednja 24 sata čistija/prljavija nego X": umjesto posljednjeg sata prikazuje najgoru vrijednost tražene države i najbolju države X u tih 24 h (npr. „Švedska: u posljednja 24 sata najviše 53 g CO₂/kWh, Njemačka najmanje 250 g CO₂/kWh"; za OIE obrnuto). Uslov se provjerava sat po sat, pa se rasponi mogu preklapati; tada se prikazuju oba raspona uz „(poređeno sat po sat)".
  - **Kosovo:** provjereno 11. 12. 2026. ENTSO-E (EIC 10Y1001C--00100H) u posljednjih 30 dana šalje samo B02 (lignit), 718 satnih tačaka, bez vjetra, hidro i sunca. Zato je intenzitet uvijek faktor lignita (820 g CO₂/kWh), a OIE 0 %. Dodata napomena „Podaci za Kosovo možda nisu potpuni…" u oblačiću mape „Sada", u ⓘ panela i u „Ograničenja" u „Moj dan" (`NAPOMENA_NEPOTPUNIH` u `backend/app/api/sada.py`).
  - /zagonetka na telefonu (do 640 px): zaključani tragovi u jednom tankom redu („Tragovi 2–6: posle pokušaja ili pomoći"), pa je polje za odgovor bliže vrhu; na računaru kao ranije.
- Glavni fajlovi: `backend/app/padezi.py`, `backend/app/servisi/zagonetka.py` (`detalj_poredjenja_24h`), `backend/app/api/sada.py`, `frontend/src/komponente/DijeloviZagonetke.jsx` (`ZakljucaniTragovi`), `frontend/src/stranice/StranicaZagonetka.jsx`, `frontend/src/App.css`; testovi `test_padezi.py`, `test_zagonetka.py`, `test_sada_api.py`.
- Endpointi: bez izmjena u obliku (mijenjaju se tekstovi `detalj` i `napomena`).
- Odluke i zašto: padeži u kodu (mala, stalna tabela), a ne u bazi. Za Kosovo ne izmišljamo proizvodnju vjetroelektrana: prikazujemo šta izvor šalje, uz jasnu napomenu.
- Ograničenja i poznati problemi: intenzitet i OIE za Kosovo i dalje odražavaju samo lignit (dok ENTSO-E ne počne da objavljuje ostale izvore).
- Za odbranu (2–3 stvari):
  - Zašto Kosovo uvijek ima 820 g i 0 % OIE i kako smo to provjerili (šta stiže od ENTSO-E).
  - Zašto se uz trag „u svakom od 24 sata čistija" prikazuju najgora vrijednost tražene i najbolja vrijednost druge države.
  - Gdje su padežni oblici država i kako test osigurava da nijedna ne fali.

## Vazduh: mjerenja stanica u Crnoj Gori (WAQI) uz model – urađeno (2026-12-11)
- Šta radi:
  - Povod: model CAMS (~11 km) je Podgorici stalno davao lošiji vazduh nego Pljevljima. Kod je bio ispravan (baza = Open-Meteo), ali model ne vidi inverziju u kotlini i lokalne izvore (termoelektrana, grijanje na ugalj i drva). Stanica u Pljevljima je 10. 12. u 09–10 h izmjerila 333 µg/m³ PM2.5, a model je istog jutra davao 20–70.
  - Za 5 crnogorskih gradova sa stanicom Agencije za zaštitu životne sredine (Podgorica UB, Nikšić, Pljevlja, Bijelo Polje, Bar) backend **svakih 20 minuta** (hh:00 i hh:40 poseban posao u APScheduler-u, hh:20 uz osvježavanje vazduha) preuzima posljednje mjerenje PM2.5 preko WAQI-ja i čuva ga u bazi (tabela `vazduh_stanica`, odvojeno od modela, `izvor = 'stanica'`, vrijeme mjerenja u UTC). Tako se skuplja niz po satu (WAQI daje samo posljednje mjerenje).
  - „Moj dan" > Vazduh: ako je mjerenje staro najviše 4 h, prikazuje se mjerenje (indeks, kategorija, PM2.5, prosjek 24 h, „Mjerenje: Agencija za zaštitu životne sredine CG, preko WAQI (aqicn.org), prije 3 h") i savjet prema kategoriji stanice; ispod sitno „Procjena modela za ovaj sat: …". Inače se prikazuje model sa napomenom da je procjena i da ne prikazuje dobro zagađenje u kotlinama (i rečenica da stanica trenutno nema svježe mjerenje).
  - „Najbolji vazduh do kraja dana" za grad sa svježim mjerenjem: samo vremenski prozor iz prognoze modela (npr. „13–16 h"), bez indeksa modela, uz napomenu „Najbolji sati po prognozi modela. Model dobro prati kad se vazduh popravlja tokom dana, ali može potcijeniti nivo zagađenja." Grafik po satu je označen kao model. Za gradove bez stanice sve ostaje kao ranije.
  - Herceg Novi nema stanicu (najbliži je privatni senzor u Donjoj Lastvi, 12 km, s druge strane zaliva): model + napomena.
- Preračun (sve u `backend/app/servisi/vazduh.py`):
  1. WAQI za PM2.5 objavljuje **US AQI** (`iaqi.pm25`), ne µg/m³. Čita se samo `iaqi.pm25`, ne ukupni indeks (`aqi`), jer ukupni može biti od drugog zagađivača (Bar 11. 12.: ukupni 17 od ozona, PM2.5 21).
  2. US AQI -> µg/m³: linearno unutar pojasa EPA tabele prelomnih tačaka. Koristi se tabela iz **2024** (granica „Good" 9,0 umjesto 12,0); tabela iz 2012 je u kodu iza podešavanja `EPA_TABELA_PM25`. Koju koristi WAQI nije potvrđeno (vidi „Tim mora dopuniti").
  3. µg/m³ -> evropski indeks 0–100: **iste granice kao Open-Meteo** za `european_aqi_pm2_5` (EEA pojasevi iz 2024: 0–5–15–50–90–140 µg/m³ -> 0–20–40–60–80–100, linearno; iznad 140 nagib 0,4 po µg/m³). Izvor: https://open-meteo.com/en/docs/air-quality-api. Zato savjeti, kategorije i boje rade bez izmjena, a stanica i model su uporedivi.
  4. Indeks stanice je iz **posljednjeg sata**, kao kod modela. Prosjek 24 h se prikazuje samo kao dodatni podatak, kad ima bar 18 od 24 sata.
- **Ispravka ranije pretpostavke:** mislili smo da Open-Meteo indeks za PM računa iz prosjeka 24 h. Provjera 11. 12. 2026: za Pljevlja i Podgoricu, 144 sata (72 + 72), indeks izračunat iz **satne** koncentracije po granicama iznad odstupa od `european_aqi_pm2_5` najviše 0,5 (zaokruživanje), a iz prosjeka 24 h i do 30. Nagib iznad 140 µg/m³ provjeren na 6 sati iz baze (Sarajevo, Priština, 144–176 µg/m³). Dokumentacija Open-Meteo to i kaže („hourly concentrations"); prosjek 24 h je kod njih samo za US AQI.
- Model vs. stanica, 11. 12. 2026, isti sat (mjerenje 16:00 UTC = 17 h po našem vremenu; WAQI ne kaže da li je to početak ili kraj sata, pa poređenje može biti pomjereno za 1 h):

  | Grad | Model: PM2.5 (µg/m³) | Model: indeks | Stanica: US AQI | Stanica: PM2.5 (µg/m³, EPA 2024) | Stanica: indeks |
  |---|---|---|---|---|---|
  | Podgorica | 27,9 | 47 (Umjeren) | 85 | 27,3 | 47 (Umjeren) |
  | Nikšić | 13,3 | 37 (Prihvatljiv) | 63 | 15,5 | 40 (Umjeren) |
  | Pljevlja | 7,2 | 24 (Prihvatljiv) | 73 | 20,9 | 43 (Umjeren) |
  | Bijelo Polje | 13,2 | 36 (Prihvatljiv) | 222 | 146,7 | 103 (Izuzetno loš) |
  | Bar | 3,3 | 27 (Prihvatljiv, od ozona) | 21 | 3,8 | 15 (Dobar, samo PM2.5) |

  Popodne je razlika manja nego ujutru (Pljevlja 10. 12. u 9 h: stanica 333 µg/m³), ali Bijelo Polje pokazuje isti problem: model 13, stanica 147 µg/m³.
- Kako smo izabrali izvor (provjera 11. 12. 2026): OpenAQ (v3) ima iste stanice, ali posljednje mjerenje im je 12.–23. 11. (zastao dotok iz EEA za cijeli region), pa je izbačen. EEA direktno (servis za preuzimanje, parquet) ima podatke do 10. 12. u 10 h, objavljuje sa 12–25 h kašnjenja i trenutno je u prekidu („Temporary disruption"); nije implementiran (traži i `pyarrow`). WAQI ima mjerenja Agencije stara ~2,5 h. Kodovi stanica su potvrđeni poređenjem vrijednosti (na 4 decimale) između EEA i OpenAQ.
- Glavni fajlovi: `backend/app/preuzimanje/waqi.py`, `backend/app/servisi/vazduh.py` (`us_aqi_u_pm25`, `pm25_u_indeks`, `stanje_stanice`), `backend/app/osvjezavanje.py` (`osvjezi_stanice`), `backend/app/modeli.py` (`VazduhStanica`, `Grad.waqi_stanica`), `backend/app/api/moj_dan.py`, `backend/app/api/sada.py` (napomene), `data/gradovi.csv` (kolone `waqi_stanica`, `stanica`), `frontend/src/komponente/MojDanVazduh.jsx`, `frontend/src/mojDanKartice.js`; testovi `backend/testovi/test_stanice.py` (26), `frontend/testovi/mojDanKartice.test.js` (4 nova).
- Endpointi: `GET /api/moj-dan` – u `vazduh` nova polja `izvor_sada` (`stanica`/`model`), `stanica` (mjerenje, starost, PM2.5, US AQI, indeks, kategorija, prosjek 24 h, EPA tabela, izvor), `ima_stanicu`, `najbolji_samo_prozor`, `napomena_najboljeg`. `sada` i `prognoza` su i dalje model.
- Odluke i zašto:
  - Stanice su **ručno uparene** po WAQI ID-u u `data/gradovi.csv`, ne „najbliža": stanica u drugoj dolini ne valja. Senzori građana (sensor.community) se ne koriste.
  - Granica svježine **4 h** (ne 3): Agencija kasni ~2,5 h, a sa osvježavanjem jednom na sat prikaz bi skakao između stanice i modela.
  - Mjerenja u **posebnoj tabeli**: postojeća `vazduh_po_satu` ima jedinstvenost (grad, sat), pa stanica i model ne mogu u isti red; nova tabela se na Neonu pravi sama pri pokretanju (bez ručne migracije).
  - Stanice na **20 minuta**, a ne jednom na sat: Agencija objavljuje jednom na sat, ali ne uvijek u isto vrijeme, pa bi preuzimanje jednom na sat moglo propustiti poneki sat (a niz po satu nam treba za dnevni ritam). Isto mjerenje stigne 2–3 puta, ali se upisuje samo jednom (provjera stanica + vrijeme mjerenja i jedinstveni ključ u bazi); dva preuzimanja stanica ne rade istovremeno (brava). To ima smisla jer je **backend na Renderu od 11. 12. 2026. na plaćenom planu (Starter)** i ne spava, pa APScheduler stvarno radi svakih 20 minuta (na besplatnom planu bi backend spavao).
  - Tihi povratak na model: bez tokena se stanice preskaču; greška jedne stanice ne zaustavlja ostale; greška Open-Meteo ne zaustavlja stanice i obrnuto. Token se nikad ne upisuje u log ni u poruke grešaka.
- Ograničenja i poznati problemi:
  - Indeks stanice je **samo iz PM2.5**; indeks modela je najveći od 5 zagađivača (ozon, NO₂…), pa stanica može pokazati bolji indeks od modela kad indeks modela određuje gas (Bar).
  - Preračun US AQI -> µg/m³ zavisi od EPA tabele koju WAQI koristi (otvoreno pitanje); WAQI objavljuje cijele brojeve, pa je preračun približan (oko ±0,5 µg/m³ u nižim pojasevima, više u višim).
  - Podaci stanica nisu provjereni (objavljuju se uživo). Stanica nema prognozu, pa je „najbolji vazduh" i dalje iz modela.
  - Mapa „Sada", panel države i zagonetka i dalje koriste model (za glavni grad); stanice su samo u „Moj dan".
  - WAQI besplatni token je za nekomercijalnu upotrebu, uz navođenje izvora (WAQI i Agencija).
- Za odbranu (2–3 stvari):
  - Zašto je model za Pljevlja davao bolji vazduh od Podgorice i kako smo dokazali da greška nije u kodu (baza = API, oba CAMS modela isto, mjerenja stanica drugačije).
  - Lanac preračuna US AQI -> µg/m³ -> evropski indeks i kako smo provjerili da računamo isto kao Open-Meteo (144 sata, odstupanje do 0,5; ranija pretpostavka o 24 h je bila pogrešna).
  - Zašto 4 h, zašto ručno uparivanje i šta se dešava kad WAQI ne radi.

## Dnevni ritam vazduha sa stanica i štednja Neon baze – urađeno (2026-12-11)
- Šta radi:
  - „Moj dan" > Vazduh, za 5 gradova sa stanicom (Podgorica, Nikšić, Pljevlja, Bijelo Polje, Bar): red „Uobičajeno zimi (mjerenja stanice): najbolji vazduh 13–16 h, najgori 21–24 h." (Pljevlja), bez dodatnog teksta ispod (napomena „Neprovjereni podaci, jedna zima (jan–feb i nov 2026)." i izvor su u „Kako računamo?"). Ljeti, kad se sati malo razlikuju: „nema velike razlike između sati". U prelaznim mjesecima (mar–maj, sep–okt) ritam se ne prikazuje.
  - Ritam = **medijana PM2.5 po satu u danu** (lokalno vrijeme), po sezoni: zima nov–feb, ljeto jun–avg. Najbolji / najgori prozor = 3 uzastopna sata sa najnižim / najvišim prosjekom medijana, traži se **u svim satima 0–23** (i noću; npr. Nikšić zimi 04–07 h). „Nema velike razlike": najbolji i najgori sat se razlikuju za manje od 10 bodova evropskog indeksa. Mjesec ulazi u ritam samo ako ima bar 7 dana mjerenja (zato decembar 2026 nije u ritmu).
  - Ritam pravi jednokratna skripta `backend/skripte/uvoz_ritma_vazduha.py` (kao `uvoz_godisnjih.py`, i sa `--neon`). U bazu ide samo gotov ritam: tabela `vazduh_ritam`, 5 gradova × 2 sezone × 24 sata = 240 redova, sa medijanom, brojem sati, periodom, EEA kodom stanice i izvorom. `pyarrow` (za parquet fajlove) je samo u `backend/requirements-skripte.txt`, ne instalira se na Renderu.
  - Rezultat uvoza (11. 12. 2026), zima: Podgorica najbolje 14–17 h / najgore 21–24 h (1473 sata), Nikšić 04–07 / 20–23 (1850), Pljevlja 13–16 / 21–24 (1945), Bijelo Polje 13–16 / 20–23 (1951), Bar bez velike razlike (1847). Ljeto (jun–avg 2026): Pljevlja 16–19 / 09–12 (2190 sati), ostali bez velike razlike.
- Izvor: EEA Air Quality Download Service (https://eeadmz1-downloads-api-appservice.azurewebsites.net/), skup „Up-To-Date" (UTD): **neprovjereni** satni podaci za 2026 (1. 1. – 10. 12.). Provjereni podaci (E1a, 2020–2025) za Crnu Goru imaju **samo dnevne** vrijednosti (PM2.5 i PM10), a 2023. i 2024. potpuno fale, pa za ritam unutar dana ne služe. Starije satne istorije za ove stanice nema. EEA kodovi stanica su u `data/gradovi.csv` (kolona `eea_stanica`), potvrđeni poređenjem vrijednosti sa OpenAQ.
- Štednja Neon baze (besplatni plan: 100 CU-sati mjesečno, uspavljuje se posle 5 min bez aktivnosti; ako se limit pređe, baza staje do sljedećeg mjeseca):
  - Stanice (na 20 min) **ne diraju bazu** kad WAQI vrati isto vrijeme mjerenja kao prošli put: posljednje vrijeme po stanici i spisak stanica drže se u memoriji procesa. Baza se budi samo kad stigne novo mjerenje (~jednom na sat, sve stanice obično zajedno).
  - SQLAlchemy pool ne drži bazu budnom: po Neon dokumentaciji (Scale to zero) budnom je drži samo konekcija „idle in transaction", a pool pri vraćanju konekcije radi rollback. Provjereno da nijedno osvježavanje ne drži sesiju otvorenu dok čeka eksterni API. (Probali smo i `NullPool`: radi, ali bi svaki zahtjev otvarao novu konekciju, ~0,7 s sa našeg računara; vraćeno, jer nije potrebno.)
  - `GET /health` ne dira bazu (Renderova provjera ne budi Neon).
  - **Procjena CU-sati** (računato sa 0,25 CU; trajanja izmjerena 11. 12.: struja ~155 s, vazduh ~5 s, vijesti ~5 s; posle posljednjeg upita baza ostaje budna 5 min):

    | Posao | Budno po satu (prosjek) |
    |---|---|
    | hh:20 vazduh + struja (~3 min + 5) | ~8 min |
    | stanice: novo mjerenje u hh:00 ili hh:40 (u hh:20 je baza ionako budna; 2/3 × ~5 min) | ~3,3 min |
    | vijesti na 3 h ((~1 min + 5) / 3) | ~2 min |
    | ponovni pokušaj struje u hh:50 (samo kad hh:20 ne uspije) | ~1 min |
    | **Ukupno bez posjetilaca** | **~14 min/h, tj. ~175 h budno, tj. ~44 CU-sata mjesečno** |

    Bez stanica bi bilo ~33 CU-sata, a stanice na 20 min bez provjere u memoriji ~64. Posjetioci dodaju ~5 min po posjeti kad baza spava (npr. 30 razbacanih posjeta dnevno ≈ +19 CU-sati). Očekivano **~45–65 od 100 CU-sati**; ako Neon poveća compute iznad 0,25 CU, potrošnja raste srazmjerno. Pratiti u Neon konzoli (Usage, Compute) i krajem mjeseca upisati stvarnu potrošnju.
- Glavni fajlovi: `backend/skripte/uvoz_ritma_vazduha.py`, `backend/requirements-skripte.txt`, `backend/app/servisi/vazduh.py` (`izracunaj_ritam`, `prozor_ritma`, `mala_razlika_ritma`, `opis_perioda`), `backend/app/modeli.py` (`VazduhRitam`), `backend/app/api/moj_dan.py` (`ritam_odgovor`), `backend/app/osvjezavanje.py` (`_posljednje_mjerenje`, `_uparene_stanice`), `backend/app/db.py` (komentar o pool-u), `data/gradovi.csv` (`eea_stanica`), `frontend/src/mojDanKartice.js` (`tekstRitma`), `frontend/src/komponente/MojDanVazduh.jsx`; testovi `backend/testovi/test_stanice.py` (38), `frontend/testovi/mojDanKartice.test.js`.
- Endpointi: `GET /api/moj-dan` – novo polje `vazduh.ritam` (sezona, najbolji i najgori prozor, `mala_razlika`, 24 sata sa medijanom i indeksom, period, stanica, izvor, napomena). Sirova WAQI istorija nema endpoint.
- Odluke i zašto:
  - EEA satni podaci 2026 umjesto čekanja 2 sedmice na WAQI: ritam odmah, iz ~1500–2200 sati po sezoni i gradu. Medijana, a ne prosjek: jedna večer sa 300 µg/m³ ne pomjera „uobičajeno".
  - U bazi gotov ritam, ne sirovi sati (240 redova umjesto ~39.000; manje za Neon).
  - WAQI mjerenja (`vazduh_stanica`) se **više ne brišu posle 10 dana**, da kasnije možemo dopunjavati ritam (~44.000 redova godišnje za 5 stanica).
  - Najbolji prozor u svim satima, i noću: to je podatak o vazduhu, a ne savjet za aktivnost.
- Ograničenja i poznati problemi:
  - **Jedna zima** (jan–feb i nov 2026) i jedno ljeto; **neprovjereni podaci**; **samo 5 gradova sa stanicom**.
  - Vremenska zona EEA podataka nije potvrđena (pretpostavka UTC; vidi „Tim mora dopuniti"); greška bi pomjerila ritam za 1 h.
  - Ritam je „uobičajeno", ne prognoza za danas: vjetar ili kiša mogu promijeniti dan. Zato ostaje i prozor iz prognoze modela.
  - **WAQI podaci se koriste samo interno**: pravila WAQI-ja ne dozvoljavaju dijeljenje arhiviranih podataka, pa sirova istorija mjerenja (`vazduh_stanica`) nema endpoint ni tabelu na sajtu. Prikazuje se samo posljednje mjerenje (uz navođenje WAQI-ja i Agencije) i iz njega izveden prosjek 24 h. Ritam na sajtu je iz EEA podataka. (Dopuna 11. 12.: na grafiku su i današnja mjerenja, od lokalne ponoći do sada – samo tekući dan, kao na samom WAQI-ju, ne arhiva; vidi sljedeći unos.)
- Za odbranu (2–3 stvari):
  - Zašto medijana po satu i zašto zima i ljeto posebno (zimi grijanje i inverzija: Pljevlja ~14 µg/m³ u 13 h, ~62 u 22 h; ljeti skoro ravno).
  - Zašto EEA provjereni podaci (2020–2025) nisu mogli da se iskoriste (samo dnevne vrijednosti) i šta znači „neprovjereni podaci".
  - Kako preuzimanje na 20 minuta ne troši Neon limit (memorija posljednjeg mjerenja, baza se budi samo za novo mjerenje) i kako smo procijenili ~45–65 CU-sati mjesečno.

## „Moj dan" posle provjere kao korisnik: ritam umjesto modela, isti period za struju – urađeno (2026-12-11)
- Šta radi:
  - **Vazduh, gradovi sa stanicom** (Podgorica, Nikšić, Pljevlja, Bijelo Polje, Bar): zeleni okvir i kartica gore prikazuju uobičajeni ritam iz mjerenja za sezonu tekućeg mjeseca („Zimi je vazduh obično najbolji 14–17 h, a najgori 21–24 h." / kartica „stanica · zimi obično najbolji 14–17 h"). Prozor iz modela se ne prikazuje. Kad ritam kaže da nema velike razlike (npr. ljeto), okvir piše „Ljeti obično nema velike razlike između sati" i ne vraća se na model. U prelaznim mjesecima (mar–maj, sep–okt) ritma nema, pa ostaje prozor iz modela. Gradovi bez stanice: kao ranije.
  - **Jedan broj za „sada"**: kod mjerenja stanice „Procjena modela za ovaj sat" je premještena u „Kako računamo?"; pločica „PM2.5, prosjek 24 h" se ne prikazuje dok nema 18 od 24 sata.
  - **Grafik za grad sa stanicom**: linija = uobičajen dan (medijana po satu, tekuća sezona, kao evropski indeks iz PM2.5), tačke = današnja mjerenja stanice do sada. Model se na tom grafiku ne prikazuje. Linija i tačke se razlikuju oblikom i natpisom u legendi („uobičajen dan zimi (linija)", „danas, mjerenja stanice (tačke)"). Tačke imaju posebnu boju `--vazduh-mjerenje` (svijetla tema #c2410c), jer narandžasta `--serija-2` u sjenci prošlih sati ima kontrast 2,9:1 (cilj 3:1). `provjeri_boje.py` sada provjerava i ove boje (obje teme, kontrast i daltonizam: ΔE 27–32).
  - **„Kad uključiti" i utičnica gledaju isti period** (`dan_perioda`): dan prvog zelenog sata od tekućeg sata – danas dok ima zelenih sati, inače sjutra. Najzeleniji sat je iz tog dana (od sada), najprljaviji iz cijelog tog dana. Ranije je kartica govorila „najčistija struja je sada", a utičnica „sačekaj sjutra do 19 h".
  - **„Razlika je mala, nije vrijedno čekanja"**: kad je najzeleniji sat manje od **10 %** čistiji od sadašnjeg (ranije 5 %, a i tada se prikazivala ušteda). Utičnica tada piše „Razlika među satima je mala (manje od 10 %), pa nije vrijedno čekanja.", a kartica „bilo kad · razlika među satima je mala". Kad se ušteda prikazuje, uz grame piše i procenat („uštedićeš 24,6 g CO₂ (20 % manje)").
  - **Zašto su neki sati prljaviji**: rečenica iz izmjerene proizvodnje po izvorima (ENTSO-E) te države, zbir posljednjih 7 dana u istim satima u danu. Primjer, Crna Gora 11. 12.: „Po izmjerenoj proizvodnji u posljednjih 7 dana, u satima 00–06 h iz uglja dolazi oko 50 % struje, a u satima 15–21 h oko 25 %. U čistijim satima više struje dolazi iz hidroelektrana (17 % → 63 %)." Prikazuje se **samo kad podaci to pokazuju**: udio glavnog izvora se razlikuje bar 10 procentnih poena, najprljaviji sati su i u izmjerenim podacima bar 10 % prljaviji, i ima bar 12 izmjerenih sati u svakoj grupi. Uzrok (npr. „hidro radi kad je potrošnja veća") ne pišemo, jer ga iz podataka ne znamo; pišemo samo koji izvor se mijenja.
  - Uz utičnicu: „Ovo je CO₂, ne cijena: jeftinija tarifa (npr. noćna) ne znači da je struja u tim satima čistija."
  - Podnožje: dodati WAQI i Agencija za zaštitu životne sredine CG (mjerenja vazduha) i EEA (dnevni ritam vazduha).
- Glavni fajlovi: `backend/app/servisi/struja.py` (`PRAG_MALE_RAZLIKE`, `dan_perioda`, `objasnjenje_razlike`, `intervali_lokalnih_sati`), `backend/app/api/moj_dan.py`, `backend/app/api/sheme.py`, `frontend/src/komponente/GrafikRitma.jsx` (novo), `MojDanVazduh.jsx`, `MojDanStruja.jsx`, `Podnozje.jsx`, `frontend/src/mojDanKartice.js` (`prozorRitma`, `sazetakKadUkljuciti`), `frontend/src/index.css` (`--vazduh-mjerenje`), `App.css` (legenda linija/krug), `backend/skripte/provjeri_boje.py`; testovi `test_struja.py`, `test_sada_api.py`, `test_stanice.py`, `mojDanKartice.test.js`.
- Endpointi: `GET /api/moj-dan` – nova polja `struja.dan_perioda`, `struja.objasnjenje_razlike`, `struja.napomena_cijene`, `vazduh.mjerenja_danas` (vrijeme, PM2.5, indeks; samo od lokalne ponoći). `struja.mala_razlika` sada znači „manje od 10 %"; `vazduh.napomena_najboljeg` je prazna kad postoji ritam.
- Odluke i zašto:
  - **Granica 10 % (procenat, ne grami):** medijana greške naše procjene po državi je ~8 % (vidi „Tačnost procjene"). Razlika manja od toga je unutar greške, pa ne tvrdimo da je čekanje bolje. Procenat ne zavisi od uređaja, pa kartica i utičnica daju isti zaključak; grami se i dalje prikazuju uz procenat.
  - **Ritam ima prednost nad modelom za gradove sa stanicom:** model ne vidi večernje zagađenje od grijanja u kotlinama (zbog toga su i uvedene stanice), pa je davao „najbolji vazduh 22–24 h" baš u satima koji su po mjerenjima najgori.
  - **Isti dan kao kartica**, a ne „do kraja procjene": čekanje do sjutra uveče nije realan savjet, a kartica i utičnica su ranije protivrječile jedna drugoj.
  - **Objašnjenje samo iz izmjerenih podataka**, iz istih sati u danu (posljednjih 7 dana), jer je to i osnova procjene; za države sa prognozom vjetra i sunca današnji raspored može zavisiti od vjetra, pa se rečenica tada često ne prikaže (pragovi nisu ispunjeni).
- Ograničenja i poznati problemi:
  - Današnja mjerenja na grafiku postoje samo za sate u kojima je backend radio (WAQI daje samo posljednje mjerenje, bez istorije dana). Na Renderu (stalno uključen) dan je pun; lokalno, posle pokretanja, tačke postoje tek od pokretanja.
  - API sada daje i današnja mjerenja stanice (od ponoći), ali ne arhivu: to je isto što WAQI sam prikazuje za tekući dan. Starija mjerenja ostaju samo interna.
  - U prelaznim mjesecima grad sa stanicom nema ritam, pa se vraća prozor iz modela (sa napomenom da model može potcijeniti zagađenje).
  - Objašnjenje razlike je opis (koji izvor raste), ne uzrok; uvoz i izvoz struje nisu uračunati (isto ograničenje kao intenzitet).
- Za odbranu (2–3 stvari):
  - Zašto je granica „nije vrijedno čekanja" 10 % i kako je vezana za grešku procjene.
  - Kako kartica i utičnica biraju isti dan (`dan_perioda`) i zašto je ranije bilo „sada" i „sjutra u 19 h" u isto vrijeme.
  - Kada se rečenica „zašto su neki sati prljaviji" ne prikazuje i zašto ne pišemo uzrok.

## Vazduh: isti grafik za sve gradove – urađeno (2026-12-11)
- Šta radi: grafik sa linijom (uobičajen dan) i tačkama (današnja mjerenja) iz prethodnog unosa je **zamijenjen**. Svi gradovi sada imaju isti stubičasti grafik dana (stubići obojeni po EEA kategoriji, sjenka prošlih sati, linija „sada", ista legenda). Za gradove sa ritmom (5 gradova sa stanicom, zima i ljeto) stubići pokazuju **uobičajen dan** (medijana po satu, tekuća sezona), naslov je „Uobičajen dan zimi (mjerenja stanice)", a oblačić za sat pokazuje kategoriju, uobičajeni PM2.5 i, ako postoji, današnje mjerenje („danas izmjereno: 47 (PM2.5 27,3 µg/m³)"). Ostali gradovi i prelazni mjeseci: stubići iz modela, kao ranije.
- Glavni fajlovi: `backend/app/api/moj_dan.py` (`ritam_odgovor`, `_sat_ritma`), `backend/app/api/sheme.py` (`SatRitmaOdgovor`: `kategorija`, `naziv_kategorije`, `vrijeme`), `frontend/src/komponente/MojDanVazduh.jsx`. Obrisano: `GrafikRitma.jsx`, boja `--vazduh-mjerenje`, legenda linija/krug i njihove provjere u `provjeri_boje.py`.
- Endpointi: `GET /api/moj-dan` – svaki sat u `vazduh.ritam.sati` ima i EEA kategoriju i početak tog lokalnog sata danas (UTC). `vazduh.mjerenja_danas` ostaje (za oblačić).
- Odluke i zašto: tim je tražio isti izgled grafika svuda; linija i tačke su bili drugačiji grafik samo za 5 gradova. Model se za gradove sa ritmom i dalje ne crta, jer bi protivrječio zelenom okviru (model kaže da je veče najčistije, mjerenja da je najgore). Današnja mjerenja nisu stubići, da se na jednom grafiku ne miješa „izmjereno danas" i „obično".
- Ograničenja: na grafiku se iz izgleda ne vidi razlika između uobičajenog dana i prognoze (vidi se samo iz naslova i oblačića).
- Za odbranu: zašto su stubići za gradove sa stanicom „uobičajen dan", a ne današnja mjerenja ili model.

## Manje prometa iz Neon baze (keš u memoriji) – urađeno (2026-12-11)
- Problem: Neon (besplatni plan) je od 7. 12. pokazao 650 MB mrežnog prometa (Network transfer), oko 145 MB dnevno; limit je 5 GB mjesečno, a posle njega baza staje do sljedećeg mjeseca. Mrežni promet je ono što baza **šalje** backendu (rezultati upita); upisi su mali.
- Kako smo mjerili: skripta (van repozitorijuma) je na lokalnoj bazi (ista šema i slična količina podataka kao Neon) za svaki endpoint i zakazani posao brojala upite, redove i bajtove rezultata u Postgres formatu (procjena, bez TLS-a i zaglavlja protokola, pa je stvarni promet ~10–20 % veći).
- Šta je čitalo najviše (KB iz baze po jednom pozivu, prije izmjene):

  | Zahtjev | Prije | Posle (keš pun) | Šta je čitao |
  |---|---|---|---|
  | `GET /api/sada/eu` | 3.319 | 0,4 | proizvodnja svih država za 7 dana (58.000 redova) |
  | `POST /api/zagonetka/stanje` (kad istekne keš zagonetke, 5 min) | 2.623 | ~50 | proizvodnja svih država 48 h + godišnje vrijednosti |
  | `GET /api/sada/drzava/{iso3}` | ~1.000 | 18 | proizvodnja svih država (za prosjek EU) |
  | `GET /api/moj-dan` | ~1.000 | 24 | isto (prosjek EU) |
  | `GET /api/sada/mapa?pokazatelj=intenzitet` | 918 | 8 | proizvodnja svih država 48 h |
  | `GET /api/drzave/{iso3}` (panel) | 828 | 4 | cijela tabela godišnjih vrijednosti (15.000 redova) |
  | `GET /api/vijesti` | 91 | 29 | sve vijesti sa punim opisom, a prikazuje se 30 |
  | `GET /api/mapa/{pokazatelj}`, Vremeplov | 39 | 6 | godišnje vrijednosti pokazatelja |

  Zakazani poslovi čitaju malo: struja ~11 KB po pokretanju (najnoviji sat po državi), vazduh ~4 KB, stanice 0 (posljednje mjerenje u memoriji), vijesti ~150 KB na 3 h.
  Najvjerovatniji uzrok 145 MB dnevno: otvoren tab. „Moj dan" se sam osvježava na 10 min (~1 MB svaki put = ~144 MB dnevno), mapa „Sada" na 5 min (~0,9 MB), a jedan obilazak sajta je bio 5–10 MB.
- Šta je urađeno:
  - **Proizvodnja struje svih država (7 dana) u memoriji** (`citanje_zivih.py`): pri prvom zahtjevu se pročita jednom (~3,3 MB), a posle toga svaki zahtjev čita samo jedan red (najnovije vrijeme preuzimanja, tabela `struja_preuzimanja`). Kad osvježavanje upiše nove sate, dopune se samo države čije se vrijeme preuzimanja promijenilo, i to od njihovog posljednjeg sata u kešu − 7 h (osvježavanje upisuje od posljednjeg sata − 6 h), ~160 KB na sat. Jednom dnevno sve se čita iznova (npr. posle skripte koja puni Neon). Mjere (intenzitet, OIE) za sve države računaju se jednom po promjeni keša. Svi postojeći pozivi (`sati_proizvodnje`, `mjere_svih`) rade isto kao ranije, pa se endpointi nisu mijenjali.
  - **Godišnje vrijednosti u memoriji** (`citanje_godisnjih.sve_godisnje`): mapa, panel, „Put do 2030", Vremeplov i zagonetka čitaju iz memorije; iz baze se čita samo provjera (broj redova i najveći id, jedan red). Uvoz godišnjih podataka briše i ponovo upisuje redove, pa se najveći id promijeni i keš se sam pročita iznova (ne treba restart).
  - **Emisioni faktori** u memoriji (najviše 1 h).
  - **Vijesti:** za redosljed se čitaju samo id i datum; naslov i opis samo za prikazanu stranicu.
  - `testovi/conftest.py` briše keševe prije svakog testa; `testovi/test_kes.py` (5 testova): bez promjene se čita samo jedan mali upit, posle osvježavanja se dopuni samo promijenjena država (i stariji sati ostaju), keš daje iste mjere kao baza, period stariji od 7 dana se čita iz baze, godišnji keš se obnovi posle uvoza.
- **Procjena mjesečnog prometa posle izmjene:**

  | Dio | Dnevno | Mjesečno |
  |---|---|---|
  | Zakazani poslovi (struja 24–26×, vazduh 24×, vijesti 8×) | ~1,6 MB | ~50 MB |
  | Održavanje keša (samo kad ima posjeta): dopuna struje ≤ 0,16 MB/h, sve iznova jednom dnevno 3,3 MB, godišnji 0,8 MB pri pokretanju | ≤ ~7 MB | ≤ ~220 MB |
  | Posjete: jedan obilazak svih stranica ≤ ~150 KB (Mapa ~50, Sada ~27, Moj dan ~35, Vijesti ~30, Zagonetka ≤ 50); 100 posjeta dnevno | ~15 MB | ~450 MB |
  | Tab ostavljen otvoren cijeli dan: Moj dan (na 10 min) / mapa Sada (na 5 min) | 3,5 / 2,3 MB | ~100 / ~70 MB |
  | **Ukupno** | **~10–25 MB** | **~0,3–0,7 GB od 5 GB** |

  Ranije: ~145 MB dnevno (~4,4 GB mjesečno). Za decembar: 650 MB do 11. 12. + ~20 dana × 10–25 MB ≈ 0,9–1,2 GB.
- **Gdje se prati:** Neon konzola > projekat > **Usage** > **Network transfer** (prikaz za tekući mjesec). Posle deploya bi dnevni rast trebalo da padne sa ~145 MB na ~10–25 MB; provjeriti dan posle deploya i sredinom mjeseca.
- Glavni fajlovi: `backend/app/citanje_zivih.py` (`_azuriran_kes`, `sati_proizvodnje`, `mjere_svih`, `ucitaj_faktore`, `obrisi_kes`), `backend/app/citanje_godisnjih.py` (`sve_godisnje`, `obrisi_kes`), `backend/app/api/drzave.py`, `backend/app/api/vijesti.py`, `backend/testovi/conftest.py`, `backend/testovi/test_kes.py`.
- Endpointi: bez promjena u odgovorima.
- Odluke i zašto:
  - Keš se dopunjava po vremenu preuzimanja države, a ne po isteku vremena: tako je uvijek tačan odmah posle osvježavanja, a bez promjene ne čita ništa osim jednog reda. Rok (npr. „čitaj iznova svakih sat vremena") bi i dalje čitao 3,3 MB na sat.
  - Keš je u memoriji jednog procesa (Render pokreće jedan uvicorn proces); posle restarta ili deploya se jednom napuni iz baze (~4 MB).
  - Memorija: ~60.000 vrijednosti proizvodnje i ~15.000 godišnjih, nekoliko desetina MB od 512 MB na Starter planu.
- Ograničenja i poznati problemi:
  - Procjena bajtova je iz lokalne baze; Neon prikazuje i zaglavlja protokola i TLS, pa stvarni broj može biti nešto veći. Pravi broj se vidi na Neon konzoli.
  - Skripta koja puni Neon (`prenesi_zive_na_neon.py`) ne mijenja vrijeme preuzimanja, pa backend te podatke vidi najkasnije posle 24 h (ili posle restarta). Uvoz godišnjih podataka se vidi odmah.
  - Vijesti pri osvježavanju (na 3 h) i dalje čitaju sve vijesti sa tekstom (~150 KB), jer se po tekstu traže ključne riječi i teme; to je ~35 MB mjesečno.
- Za odbranu (2–3 stvari):
  - Zašto je Moj dan čitao ~1 MB po pozivu (prosjek EU iz proizvodnje svih država) i kako keš to svodi na ~24 KB.
  - Kako keš zna šta da dopuni (vrijeme preuzimanja po državi, preklapanje od 6 h u osvježavanju) i zašto to nije obični keš sa rokom trajanja.
  - Šta je Neon „network transfer" i kako smo procijenili ~0,3–0,7 GB mjesečno.

## Vazduh: prekidač „Uobičajen dan | Prognoza modela" – urađeno (2026-12-11)
- Šta radi: za gradove sa stanicom (Podgorica, Nikšić, Pljevlja, Bijelo Polje, Bar) iznad grafika vazduha u „Moj dan" stoje dva dugmeta: „Uobičajen dan" (stubići iz ritma mjerenja stanice) i „Prognoza modela" (stubići iz prognoze CAMS za danas). Isti stubičasti grafik; mijenjaju se samo podaci i naslov („Uobičajen dan zimi (mjerenja stanice)" / „Prognoza modela po satu (procjena), danas"). Ispod prikaza modela piše „Prognoza modela – može potcijeniti zagađenje u kotlinama." Zeleni okvir i kartica gore se ne mijenjaju: uvijek su iz ritma mjerenja. Gradovi bez stanice nemaju prekidač (grafik iz modela kao ranije).
- Glavni fajlovi: `frontend/src/mojDanKartice.js` (`izborGrafikaVazduha`, `PRIKAZ_RITMA`, `PRIKAZ_MODELA`), `frontend/src/komponente/MojDanVazduh.jsx`, `frontend/testovi/mojDanKartice.test.js`.
- Endpointi: bez promjena (podaci su već bili u `/api/moj-dan`: `vazduh.ritam` i `vazduh.prognoza`).
- Odluke i zašto:
  - Prekidač se prikazuje samo kad postoje oba prikaza (ritam za tekuću sezonu i prognoza modela za danas); inače nema šta da se bira.
  - Podrazumijevano „Uobičajen dan" i izbor se ne pamti (ni u pregledaču, ni pri promjeni grada): mjerenja su pouzdanija od modela u kotlinama, pa je to prvi prikaz; model je dodatna informacija na zahtjev.
  - Zeleni okvir ostaje iz ritma i kad je izabran model, da preporuka ne zavisi od toga koje je dugme kliknuto. Zato oblačić na stubiću modela piše „najbolji do kraja dana po modelu", a ne „najbolji vazduh".
  - Isti stil dugmadi kao „Danas | Sjutra" kod struje (`segmenti segmenti-mali`), dugmad sa `aria-pressed`, grupa sa `aria-label`; obična dugmad, pa rade tastaturom (Tab, Enter/razmak).
- Ograničenja i poznati problemi: prognoza modela za kotline (Pljevlja, Bijelo Polje) često je niža od mjerenja; zato napomena ispod grafika.
- Dopuna (isti dan): rečenica „Preporuke: Evropska agencija za životnu sredinu (EEA), prevod naš. Opšta smjernica, ne medicinski savjet." (sa linkom ka EEA) ispod savjeta premještena je u „Kako računamo?" (pasus „Savjeti"), na zahtjev tima, da kolona sa savjetima bude kraća. Pravila projekta traže da napomena „opšta smjernica, ne medicinski savjet" stoji uz savjet; sada je jedan klik dalje.
- Provjera: testovi (86 frontend), build, `provjeri_boje.py` (nove boje nisu dodate); u pregledaču Podgorica: prekidač, tastatura (Tab + Enter mijenja prikaz i `aria-pressed`), zeleni okvir isti posle promjene, na 375 px dugmad u ekranu ispod naslova.
- Za odbranu (2–3 stvari):
  - Zašto prekidač mijenja samo grafik, a ne i zeleni okvir.
  - Kako komponenta zna da li da prikaže prekidač (`izborGrafikaVazduha`) i zašto se izbor ne pamti.
  - Zašto model može potcijeniti zagađenje u kotlinama (rezolucija ~11 km, inverzija, lokalno grijanje).

## Ispravke posle pregleda hostovane verzije – urađeno (2026-12-12)
- Šta radi:
  - **Vijesti van teme:** za opšti portal Vijesti vijest prolazi samo ako je ključna riječ teme (energija, klima, vazduh, otpad, priroda…, data/vijesti_teme.csv) u **naslovu**; samo u opisu nije dovoljno. Ranije su prolazile npr. „Osnovan Opštinski odbor Preokreta u Nikšiću…" i „EU pojačava pritisak na Rusiju" (opis usput pominje energetiku). Ostali izvori rade kao ranije: tematski (BGEN, EEA, Agencija, Green Home, Ozon) bez filtera, a Evropska komisija i Euractiv sa filterom na naslovu i opisu. Postojeće takve vijesti se brišu same pri osvježavanju vijesti (`ukloni_van_teme`); u lokalnoj bazi je obrisano 11 od 14 vijesti portala Vijesti, na Neonu će biti posle deploya (prvo osvježavanje vijesti pri pokretanju).
  - **Grafik struje, „Danas":** stubići prošlih sati su prigušeno sivi (`--sati-prosli`), a zelena i crvena (najčistiji / najprljaviji) samo za sate koji tek dolaze. Oblačić prošlog sata i dalje kaže „sat je prošao" (bez „najčistiji sat"). U legendi kvadratić „prošli sati" ima tu boju.
  - **Mapa, „Put do 2030" (desktop):** legenda u dvije kolone je prekrivala Portugaliju i Španiju. Pri uklapanju pogleda na cijelu Evropu (početni pogled, „Cijela Evropa", zatvaranje panela) dolje se ostavlja prostor visine legende (`idiNa`, parametar `legenda`). Kad se legenda pojavi ili promijeni visinu (drugi pokazatelj), mapa se ponovo uklopi – ali samo dok je korisnik nije pomjerao (povlačenje, +/−, klik na državu).
  - Sitnice: početna, kartica Moj dan „Struja u tvojoj državi i vazduh u tvom gradu, sat po sat."; panel Sada „vs. prosjek EU (228 g CO₂/kWh, isti sat)" (dodatak „isti sat" samo kad prosjek jeste iz istog sata, inače ostaje napomena iz kog je sata); naslovi grafika vazduha bez duplih zagrada („Uobičajen dan zimi · mjerenja stanice · lokalno vrijeme", „Prognoza modela po satu, danas · procjena · lokalno vrijeme"); tabela Put do 2030 „Tempo udjela (posljednjih do 10 godina)".
- Glavni fajlovi: `data/rss_izvori.csv` (kolona `tema_u_naslovu`), `backend/app/modeli.py` (`RssIzvor.tema_u_naslovu`, kolona se sama dodaje u postojeću tabelu), `backend/app/referentni_podaci.py`, `backend/app/servisi/vijesti.py` (`prolazi_temu`), `backend/app/osvjezavanje.py` (`ukloni_van_teme`), `frontend/src/komponente/MojDanStruja.jsx`, `GrafikDana.jsx` (`LegendaProslosti`), `frontend/src/index.css` (`--sati-prosli`), `backend/skripte/provjeri_boje.py`, `frontend/src/komponente/Mapa.jsx`, `PanelSada.jsx`, `TabelaPuta.jsx`, `MojDanVazduh.jsx`, `stranice/StranicaPocetna.jsx`.
- Endpointi: bez promjena u odgovorima (`/api/vijesti` vraća manje vijesti portala Vijesti).
- Odluke i zašto:
  - Pravilo „tema u naslovu" je kolona u `rss_izvori.csv`, a ne poseban kod za jedan izvor: ako se isti problem pojavi kod drugog opšteg izvora (npr. Euractiv), mijenja se samo CSV.
  - Prošli sati na grafiku struje nisu u grupi boja koje se moraju razlikovati od „ostalih" (dvije sive sa kontrastom 3:1 ne mogu biti dovoljno različite); prošlost odvajaju i sjenka i linija „sada". Kontrast 3:1 prema sjenci i kartici je provjeren (`provjeri_boje.py`). Grafik vazduha nije mijenjan (tamo boje prošlih sati nose kategoriju).
  - Mapa: izabran razmak za legendu umjesto manje legende, jer je legenda „Put do 2030" i u dvije kolone visoka ~100 px i u donjem lijevom uglu bi svakako pokrila jug Evrope. Ponovno uklapanje se ne radi posle korisnikovog pomjeranja, da mapa ne „skače" ispod ruke.
- Ograničenja i poznati problemi:
  - Neke vijesti na temu, čiji naslov ne sadrži ključnu riječ, više ne prolaze (lokalno npr. „Za „Možuru" kupuju još 24.000 kvadrata…" – vjetroelektrana, i „Na gradilištu postrojenja u Botunu…" – prečistač). Ako tim želi takve, treba dodati pojmove u `data/vijesti_teme.csv` (npr. „Možur*", „prečistač*").
  - Uz legendu je početni pogled na desktopu malo sitniji (Evropa staje iznad legende).
- Provjera: testovi (backend 507, od toga 2 nova za vijesti; frontend 86), build, `provjeri_boje.py`; u pregledaču mapa 1536×864 sa „Put do 2030" bez kartice i sa karticom zagonetke (Pirinejsko poluostrvo iznad legende), prelazak CO₂ → Put do 2030 (mapa se uklopi) i posle ručnog zuma (ne pomjera se).
- Za odbranu (2–3 stvari):
  - Zašto kod opšteg portala tema mora biti u naslovu i kako se brišu ranije preuzete vijesti (`ukloni_van_teme` pri svakom osvježavanju).
  - Kako mapa zna visinu legende (ResizeObserver, `--vrh-legende`) i zašto se ponovo uklapa samo dok je korisnik nije pomjerao.
  - Zašto prošli sati nisu u boji najčistijih/najprljavijih (preporuka važi samo za sate koji dolaze).

## Zagonetka: bez ponovnog učitavanja u krug posle ponoći – urađeno (2026-12-12)
- Šta radi: ko je igrao dnevnu zagonetku prethodnog dana i otvori `/zagonetka` posle ponoći, dobija današnju zagonetku. Ranije se stranica učitavala u krug (i na hostingu) i blokirala prelazak na drugu stranicu.
- Uzrok: hook `useIgra` je odmah prikazivao jučerašnje stanje iz pregledača, sa jučerašnjim vremenom sljedeće zagonetke (ponoć koja je prošla). `Odbrojavanje` je na prvom prikazu vidjelo da je ostalo ≤ 0 i zvalo `window.location.reload()` prije nego što server pošalje današnje stanje, pa je sve kretalo iz početka.
- Glavni fajlovi: `frontend/src/zagonetka.js` (`zapisZaPrikaz`, `prikaziOdbrojavanje`, `smijeTrazitiNoviDan`, `istiDanNaServeru`), `frontend/src/useIgra.js` (`potvrdjeno`, `noviDan`), `frontend/src/stranice/StranicaZagonetka.jsx`, `frontend/testovi/zagonetka.test.js`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - Sačuvana dnevna igra čiji je broj manji od današnjeg se na stranici `/zagonetka` ne prikazuje (ni njeno odbrojavanje); stranica čeka današnje stanje od servera. Statistika (istorija) ostaje. Kartica zagonetke na mapi radi kao ranije (nema odbrojavanje).
  - Odbrojavanje se prikazuje tek kad server potvrdi stanje u ovoj posjeti (`potvrdjeno`), jer samo server zna pravo vrijeme sljedeće zagonetke.
  - Kad odbrojavanje istekne, nema više `reload()`: današnje stanje se traži od servera (`noviDan`), najviše jednom za isto vrijeme (zaštita ako sat pregledača ne odgovara serveru). Ako server i dalje šalje istu zagonetku (sat pregledača žuri), igra se nastavlja bez gubitka napretka.
- Ograničenja i poznati problemi: ako sat pregledača žuri, posle isteka odbrojavanje pokazuje 00:00:00 do prave ponoći (bez novog zahtjeva).
- Provjera: frontend testovi (91, od toga 5 novih: jučerašnja igra posle ponoći, današnja igra, Vježbaj, najviše jedan zahtjev, isti dan na serveru), build; u pregledaču sa sačuvanom igrom br. 1 (11. 12.) 12. 12. posle ponoći: stranica se učita jednom, prikazuje zagonetku br. 2, odbrojavanje do sljedeće ponoći, statistika zadržala br. 1.
- Za odbranu (2–3 stvari):
  - Zašto je keširano stanje iz pregledača dovelo do petlje i zašto odbrojavanje čeka potvrdu servera.
  - Zašto je `reload()` zamijenjen novim zahtjevom ka serveru i kako `smijeTrazitiNoviDan` sprječava ponavljanje.
  - Šta se desi kad sat korisnikovog računara ne odgovara satu servera.

## Vijesti: plaćeni sadržaj, „Daily News", oglasi i ćirilica se preskaču – urađeno (2026-12-12)
- Šta radi: nova pravila u `data/vijesti_preskoci.csv`:
  - „promoted content" i „partner content" (plaćeni članci Euractiv-a) u naslovu **ili opisu** (nova vrijednost `gdje` = `naslov_ili_opis`);
  - „daily news" na početku naslova (dnevni pregled svih saopštenja Komisije);
  - oglasi za posao: „radnih mesta", „radnih mjesta", „konkurs za" bilo gdje u naslovu („vacanc*" je već postojalo).
  - Naslovi na ćirilici se preskaču **u svim feedovima** (ranije samo u BGEN srpskom). Kolona `preskoci_cirilicu` u `data/rss_izvori.csv` i modelu je ukinuta (u postojećoj bazi ostaje prazna).
  - Postojeće takve vijesti se brišu pri svakom osvježavanju vijesti (`ukloni_preskocene` sada gleda i opis i ćirilicu). Lokalno je obrisano 9 (6 plaćenih, 1 „Daily News", 1 oglas, 1 na ćirilici); na Neonu pri prvom osvježavanju vijesti posle deploya.
- Glavni fajlovi: `data/vijesti_preskoci.csv`, `data/rss_izvori.csv`, `backend/app/modeli.py` (`VijestPreskok.i_u_opisu`, nova kolona se sama dodaje), `backend/app/referentni_podaci.py`, `backend/app/servisi/vijesti.py` (`nije_vijest` sa opisom, `obrasci_preskoka`, `je_cirilica` u svim feedovima), `backend/app/osvjezavanje.py`, `backend/testovi/test_vijesti_preskoci.py`, `backend/testovi/test_vijesti_prevodi.py`.
- Endpointi: bez promjena u odgovorima (`/api/vijesti` vraća manje vijesti).
- Odluke i zašto:
  - Pravilo je „promoted content", a ne samo „promoted", da ne ispadnu prave vijesti („…promoted to head of…").
  - Samo pravila za plaćeni sadržaj važe i za opis; pravila za oglase gledaju samo naslov, jer opisi pravih vijesti često pominju radna mjesta (npr. zatvaranje rudnika).
  - Pravila su u CSV-u, kao ostala, da ih tim mijenja bez koda.
- Ograničenja i poznati problemi: „radnih mjesta" i „konkurs za" bilo gdje u naslovu mogu ukloniti i pravu vijest (npr. „Zatvaranje rudnika ugrožava 1.000 radnih mjesta", „EPCG raspisala konkurs za izgradnju…"). Na sadašnjim vijestima uklanjaju samo oglas Energetske zajednice. Ako se to desi, izraz se može suziti u CSV-u.
- Provjera: backend testovi (519, od toga 12 novih/izmijenjenih za vijesti), u lokalnoj bazi `/api/vijesti` posle osvježavanja bez ijedne sporne vijesti, 109 ostalih netaknuto.
- Za odbranu (2–3 stvari):
  - Kako jedno pravilo iz CSV-a postaje regularni izraz i zašto neka pravila važe samo na početku naslova.
  - Zašto se pravila primjenjuju i na vijesti koje su već u bazi (`ukloni_preskocene` pri svakom osvježavanju).
  - Zašto je ćirilica preskočena svuda (aplikacija je na latinici; makedonske verzije BGEN vijesti postoje i latinicom).

## Moj dan, Struja: stvarni datum mjerenja i sat prosjeka EU uz procenat – urađeno (2026-12-12)
- Šta radi (samo oznake, računi isti):
  - Pločica „Obnovljivi izvori" ima red „izmjereno 10. 12. · 23–24 h", a pločica „Posljednji izmjereni sat" piše „10. 12. · 23–24 h" umjesto „juče 23–24 h". Kad je podatak stariji (Crna Gora, Albanija, Sj. Makedonija), odmah se vidi da udio OIE nije iz ovog sata.
  - Uz procenat poređenja sa EU stoji sat prosjeka EU kad nije isti sat kao vrijednost (uvijek kad je „sada" procjena): „procjena · 91,1 % iznad EU (EU 23–24 h) · lošije", i u kartici-sažetku i u čipu u panelu. Broj „EU: 243" pored čipa više ne ponavlja sat (pun datum je u oblačiću).
- Glavni fajlovi: `frontend/src/formati.js` (`datumISat`, `tekstPremaEu` sa satom EU), `frontend/src/mojDanKartice.js` (`satEuZaPoredjenje`, `sazetakStruje(struja, zona)`), `frontend/src/komponente/MojDanStruja.jsx`, `OcjenaEu.jsx` (`CipEu` sa `satEu`), `KarticeMojDan.jsx`, testovi `formati.test.js` i `mojDanKartice.test.js`.
- Endpointi: bez promjena.
- Odluke i zašto:
  - Datum umjesto „juče": izmjereni sat može biti i prekjuče (ENTSO-E za Crnu Goru zna da kasni ~26 h), a „juče" posle ponoći zbunjuje.
  - Sat prosjeka EU je samo sat („23–24 h"), bez datuma, da red u kartici-sažetku ostane kratak; pun datum je u oblačiću i u „Kako računamo?".
  - U datumu i satu su tvrdi razmak i spajač iza crtice, pa se u uskoj pločici red lomi samo iza „·", ne usred „23–24 h".
- Ograničenja i poznati problemi: pločica „Obnovljivi izvori" i „Posljednji izmjereni sat" sada oba pokazuju isti datum (namjerno, jer je OIE pločica ono što korisnik poredi sa „sada").
- Provjera: frontend testovi (94, od toga 4 nova/izmijenjena), build; u pregledaču Podgorica 12. 12. u 01 h: kartica „procjena · 91,1 % iznad EU (EU 23–24 h) · lošije", čip isto, OIE „izmjereno 10. 12. · 23–24 h".
- Za odbranu (2–3 stvari):
  - Zašto je „sada" procjena a udio OIE izmjeren, i kako oznake to sada razlikuju.
  - Kad se uz procenat piše sat prosjeka EU (`satEuZaPoredjenje`).
  - Zašto stvarni datum umjesto „juče".

## Moj dan, Vazduh: oznaka y-ose „indeks" – urađeno (2026-12-12)
- Šta radi: y-osa grafika vazduha u „Moj dan" ima oznaku „indeks" (ranije bez oznake). Grafik u oba prikaza („Uobičajen dan" i „Prognoza modela") pokazuje evropski indeks kvaliteta vazduha (`european_aqi`), koji nema jedinicu; PM2.5 u µg/m³ je u oblačiću.
- Glavni fajlovi: `frontend/src/komponente/MojDanVazduh.jsx`, `frontend/src/grafikStil.js` (naslov ose se spaja polje po polje, pa grafik mijenja samo tekst, a boja ostaje iz stila; ostali grafici rade isto kao ranije).
- Endpointi: bez promjena.
- Provjera: frontend testovi (94), build; u pregledaču Podgorica, „Uobičajen dan": na osi „indeks".
- Za odbranu: zašto indeks nema jedinicu i gdje se vidi PM2.5 u µg/m³ (oblačić, pločica lijevo).


## Početna: novi podnaslov (zagonetka umjesto veš-mašine) – urađeno (2026-12-12)
- Šta radi: druga rečenica podnaslova glasi „Pogledaj koliko je struja čista baš sada, a u dnevnoj zagonetki pogodi državu istražujući mapu." (ranije „…i kada je najbolje uključiti veš-mašinu."). Prva rečenica ista.
- Glavni fajlovi: `frontend/src/stranice/StranicaPocetna.jsx`, `frontend/src/App.css` (`.pocetna-uvod`).
- Odluke i zašto: tvrdi razmak iza predloga „u" (ne ostaje sam na kraju reda) i `text-wrap: pretty` (bez jedne riječi same u posljednjem redu; stariji pregledači prelamaju obično).
- Provjera: frontend testovi (94), build; u pregledaču 375 i 320 px (bez horizontalnog skrolovanja, bez „u" i „mapu." samih u redu) i desktop.

## Moj dan: uvodna rečenica u „Kad uključiti" i objašnjenje intenziteta u „Struja sada" – urađeno (2026-12-12)
- Šta radi: na vrhu panela „Kad uključiti" naglašena rečenica „Isti uređaj, ista struja, manje CO₂: samo ga uključi u čistijem satu." U „Struja sada", ispod natpisa „Ugljenični intenzitet struje", sitnim sivim tekstom „koliko grama CO₂ nastane za 1 kWh struje". Ostalo u panelima isto.
- Glavni fajlovi: `frontend/src/komponente/MojDanStruja.jsx`, `frontend/src/App.css` (`.md-uvod-uticnice`, `.md-objasnjenje`, mreža `.panel-md-uticnica`).
- Odluke i zašto: na desktopu rečenica stoji na vrhu desne kolone (gdje je ranije bio prazan prostor iznad traka), a lijeva kolona se proteže preko oba reda, pa se panel ne produžava; na telefonu (jedna kolona) rečenica je prva, iznad izbora uređaja. `text-wrap: pretty`, da riječ ne ostane sama u posljednjem redu.
- Provjera (1366×768, mjereno u pregledaču): „Kad uključiti" panel 456 px prije i posle (stranica 1126 px, skrol isti); „Struja sada" 453 → 473 px (+20 px, jedan red teksta). Posle izmjene: objašnjenje iste veličine kao natpis (0,85rem) i sa tačkom „•" kao znakom nabrajanja; na 320 px se prelama u 2 reda, drugi red poravnat sa tekstom. Telefon 375 i 320 px: bez horizontalnog skrolovanja, rečenica u 2 odnosno 3 reda. Frontend testovi (94), build.

## Podnožje: izvori na klik – urađeno (2026-12-12)
- Šta radi: u podnožju su samo naziv projekta i dugme „Izvori podataka ⓘ". Klik otvara prozorčić sa svim izvorima, grupisano: godišnji podaci, struja uživo, vazduh, granice država, vijesti. Nijedan izvor nije izbačen.
- Glavni fajlovi: `frontend/src/komponente/Podnozje.jsx`, `frontend/src/App.css` (podnožje niže i poravnato po sredini).
- Endpointi: bez promjena.
- Odluke i zašto: koristi se postojeća komponenta `Izvori.jsx` (isto ponašanje kao „Izvori ⓘ" na mapi i u panelu: Esc, klik van, X, fokus), pa nema novog koda za prozorčić. Prozorčić se otvara iznad dugmeta, jer ispod nema mjesta.
- Ograničenja i poznati problemi: izvori su nazivi bez linkova (kao i ranije).
- Provjera: frontend testovi (94), build; u pregledaču 1366×768, mapa 1536×864 i telefon 375 px: prozorčić cio na ekranu, bez horizontalnog skrolovanja.
- Za odbranu: zašto izvori moraju ostati dostupni (licenca CC BY 4.0 traži navođenje izvora) i zašto je ista komponenta upotrijebljena na više mjesta.

## Moj dan, Vazduh: objašnjenje skale indeksa – urađeno (2026-12-12)
- Šta radi: ispod natpisa „Evropski indeks…", a iznad velikog broja, sitnim sivim tekstom piše „što niže, to bolje: do 20 je dobar vazduh, preko 100 izuzetno loš". Prikazuje se i za gradove sa mjerenjem stanice i za gradove sa procjenom modela (ista skala).
- Glavni fajlovi: `frontend/src/komponente/MojDanVazduh.jsx` (`ObjasnjenjeIndeksa`); stil `.md-objasnjenje` je isti kao u „Struja sada", samo je razmak od natpisa iznad veći (6 px), jer je natpis često u dva reda.
- Endpointi: bez promjena.
- Odluke i zašto: ne piše „od 0 do 100", jer indeks nema gornju granicu (posljednja kategorija EEA važi za sve preko 100). Granice su iz `data/aqi_savjeti.csv`.
- Ograničenja i poznati problemi: u tabeli granica pripada lošijoj kategoriji, pa je indeks tačno 20 već „Prihvatljiv".
- Provjera: frontend testovi (94), build; u pregledaču 1366×768 Podgorica (stanica; panel 378 px prije i posle) i Berlin (model; 331 → 380 px), telefon 375 px: tekst u 2 reda, bez horizontalnog skrolovanja.
- Za odbranu: zašto skala nema gornju granicu i zašto je niži indeks bolji.

## Zagonetka na mapi: dugme X u kartici – urađeno (2026-12-12)
- Šta radi: dugme X za zatvaranje više ne izlazi iz kartice zagonetke na mapi. „Odgovara X od 41" je prebačeno iz zaglavlja u red sa listićima, pa su u zaglavlju samo naslov, strelica i X.
- Glavni fajlovi: `frontend/src/komponente/ZagonetkaNaMapi.jsx`, `frontend/src/App.css` (`.zk-stanje`, `.lz-vrh` do 360 px).
- Endpointi: bez promjena.
- Odluke i zašto: uzrok je bio što su naslov, „Odgovara…" i dva dugmeta zajedno širi (300 px) od prostora u kartici (264 px). Kartica nije proširena, da ne prekriva više mape; zato je 8 px viša. Na telefonima do 360 px razmaci u redu su manji, jer je i tamo red bio 11 px preširok.
- Provjera: frontend testovi (94), build; u pregledaču dnevna i „Vježbaj" na 1366, 1536, 800, 375 i 320 px: X je 13 px (računar) odnosno 16 px (telefon) od ivice, a prije je na računaru izlazio 23 px.
- Za odbranu: zašto je sadržaj izlazio iz kartice (dugmad i oznaka se ne skupljaju, pa red postane širi od kartice).

## Zagonetka na mapi: traka za skrolovanje samo uz otvoren trag – urađeno (2026-12-12)
- Šta radi: u kartici zagonetke na mapi (računar) traka za skrolovanje se više ne vidi stalno. Pojavljuje se samo dok je neki trag otvoren (klik na red) i samo ako sadržaj ne staje; tanja je nego ranije.
- Glavni fajlovi: `frontend/src/App.css` (`.zk-tragovi`, `.zk-red`), `frontend/src/komponente/ZagonetkaNaMapi.jsx` (klasa `ima-otvoren`).
- Endpointi: bez promjena.
- Odluke i zašto: traka se pojavljivala kad promašaji zauzmu više redova, pa listi tragova fali ~33 px. Nije samo sakrivena: redovi se skupe sa 34 na najmanje 26 px, pa svi tragovi stanu bez skrolovanja.
- Ograničenja i poznati problemi: ako ni sa 26 px ne stanu svi redovi (npr. mnogo promašaja sa dugim nazivima), lista se i dalje pomjera točkićem, ali bez vidljive trake.
- Provjera: frontend testovi (94), build; u pregledaču na početku igre i sa 4 promašaja (1366×600, 1366×650, 1366×768, 1536×730, 1920×950): bez otvorenog traga sve staje; sa otvorenim tragom i 4 promašaja traka se vidi.
- Za odbranu: zašto se redovi skupljaju (`flex-shrink`) umjesto da se traka samo sakrije.

## Zagonetka: uklonjeno „Podijeli" – urađeno (2026-12-12)
- Šta radi: na kraju zagonetke (dnevna i „Vježbaj") više nema dugmeta „Podijeli" koje je kopiralo rezultat. Ostaju „Otvori panel države →", „Nova država" (samo „Vježbaj"), odbrojavanje i „Danas si naučio".
- Glavni fajlovi: `frontend/src/stranice/StranicaZagonetka.jsx`, `frontend/src/zagonetka.js` (uklonjeni `tekstZaDijeljenje` i `strelicaZa`), `frontend/src/App.css`.
- Endpointi: bez promjena.
- Odluke i zašto: tim je odlučio da dijeljenje rezultata nema smisla u ovoj aplikaciji. Raniji unosi u ovom fajlu ga pominju jer je tada postojalo.
- Ograničenja i poznati problemi: nema.
- Provjera: frontend testovi (92; uklonjena 2 testa za tekst i strelice), build bez grešaka. Nije gledano u pregledaču.
- Za odbranu: uklonjeni su dugme, funkcije, stil i testovi, da u kodu ne ostane ništa što se ne koristi.

## Vazduh: neispravno pokretanje modela (sve nule) – urađeno (2026-12-14)
- Šta se desilo: pokretanje modela CAMS od 14. 12. 2026 (00 UTC) stiglo je u Open-Meteo prazno, pa je API za sve gradove i sve sate vraćao 0 (indeks, PM2.5, PM10). Osvježavanje u 13:20 je te nule upisalo preko dobre prognoze: grafik „Prognoza modela" je bio prazan posle 01 h, a gradovi bez stanice su pokazivali indeks 0, „Dobar".
- Šta radi: sat u kojem su indeks, PM2.5 i PM10 svi tačno 0 smatra se neispravnim i uzima se iz posljednjeg ispravnog ranijeg pokretanja istog modela (juče, pa do 3 dana unazad). Ako ni toga nema, sat se ne upisuje i ostaje ranije sačuvana prognoza. Ranije upisane nule se brišu iz baze pri osvježavanju.
- Glavni fajlovi: `backend/app/preuzimanje/openmeteo.py` (`neispravan`, `_dopuni_ranijim`), `backend/app/osvjezavanje.py` (`_osvjezi_model_vazduha`), `backend/testovi/test_openmeteo_neispravno.py`.
- Endpointi: bez promjena. U poruci osvježavanja (`/api/sada/stanje`) piše koliko je sati iz ranijeg pokretanja.
- Odluke i zašto: ranije pokretanje istog modela (Open-Meteo Single Runs API, bez ključa), a ne globalni CAMS, jer je globalni grublji i u kotlinama daje znatno niže vrijednosti.
- Ograničenja i poznati problemi: prognoza iz ranijeg pokretanja je dan starija, pa je malo manje tačna; na stranici to nije posebno označeno. Kad izvor proradi, sledeće osvježavanje samo vraća redovne podatke.
- Za odbranu: zašto 0 za sve zagađivače istovremeno nije „čist vazduh", i zašto se podaci iz spoljnog izvora provjeravaju prije upisa.
