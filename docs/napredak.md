# Napredak

| Funkcionalnost | Status | Napomena |
|---|---|---|
| Postavljanje projekta (korak 0) | urađeno | backend kostur, Vite+React, `pokreni.py`, README |
| Provjera ENTSO-E (korak 1) | urađeno | ME, RS i DE: proizvodnja, potrošnja i prognoze stižu |
| Interaktivna mapa (godišnji režim) | urađeno | 4 pokazatelja, boje u odnosu na prosjek EU, legenda, tabela |
| Panel države i poređenje država | djelimično | brojke, prosjek EU, rang, trend, poređenje do 2 države, „Put do 2030", „Vremenska mašina"; vijesti i kviz dolaze u kasnijim koracima |
| Režim „Sada" (podaci uživo) | nije urađeno | |
| „Moj dan" (Struja, Vazduh, vijesti) | nije urađeno | |
| „Tvoja utičnica sada" | nije urađeno | |
| Vijesti (RSS) | nije urađeno | |
| Zagonetka „Pogodi državu" | nije urađeno | |
| Lekcije (5) | nije urađeno | |
| Kviz | nije urađeno | |
| „Šta ti možeš da uradiš" | nije urađeno | |
| Korisnički nalozi | nije urađeno | |
| Automatsko ažuriranje podataka | nije urađeno | |
| „Put do 2030" | urađeno | kartica u panelu + režim bojenja mape po statusu; proširenje za reciklažu (EU cilj 60 %) nije urađeno |
| „Vremenska mašina" | urađeno | za sve godišnje pokazatelje osim zbirnih; grafik sa uzornom državom pomjerenom u vremenu |
| Dizajn (`docs/dizajn.md`), tamna tema, animacije | urađeno | primijenjeno na traku, mapu, panel, grafik i poređenje; ostale stranice „uskoro" |
| Hosting (demo link) | djelimično | probni deploy radi: https://zelena-evropa.onrender.com (API: https://zelena-evropa-api.onrender.com); besplatni plan, za predaju Starter |

## Tim mora dopuniti

Trenutno ništa.

---

## Postavljanje projekta (korak 0) – urađeno (2026-12-07)
- Šta radi: kostur repozitorijuma. Backend (FastAPI) se podiže i odgovara na `GET /health`; frontend (Vite + React) prikazuje naslov i da li backend radi. `python pokreni.py` pokreće oba.
- Glavni fajlovi: `backend/app/main.py` (FastAPI, CORS, `/health`), `backend/app/config.py` (čita `.env`), `backend/app/db.py` (SQLAlchemy engine iz `DATABASE_URL`), `pokreni.py`, `.env.example`, `.gitignore`, `frontend/src/App.jsx`, `frontend/src/api.js`.
- Endpointi: `GET /health` → `{"status": "ok"}` (bez pristupa bazi).
- Odluke i zašto:
  - Jedan `.env` u korijenu repozitorijuma i za backend i za frontend (`envDir: '..'` u `vite.config.js`), da se ne održavaju dva fajla. Vite frontendu daje samo promjenljive sa prefiksom `VITE_`, pa tokeni ne dolaze do pregledača.
  - Postgres drajver je `psycopg` (verzija 3); `db.py` sam pretvara Neon adresu `postgresql://` u `postgresql+psycopg://`.
  - Za prijavu su predviđeni `bcrypt` (hash lozinke) i `pyjwt` (JWT); konačno se bira u koraku 4.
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
  - **40 država:** EU27, Zapadni Balkan (6), Ukrajina, Moldavija, Gruzija (kandidati i ugovorne strane Energetske zajednice), UK, Norveška, Švajcarska, Island.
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
  - **`SECRET_KEY` i `OSVJEZI_KLJUC` generiše Render**, pa ih niko ne mora izmišljati niti prepisivati.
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
  - `CLAUDE.md`: novi dio „Dizajn" (izgled svih stranica prema `docs/dizajn.md`).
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