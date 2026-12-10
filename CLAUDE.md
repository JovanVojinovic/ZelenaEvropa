# Zelena Evropa – uputstvo za Claude Code

## O projektu

Timski projekat (2 studenta) za predmet **Savremene tehnologije** (UDG), oblast **Zelena agenda**.

**Zelena Evropa – interaktivna platforma o Zelenoj agendi sa podacima uživo**: veb-aplikacija čiji je centralni dio interaktivna mapa Evrope sa pokazateljima Zelene agende. Uz mapu: podaci uživo (struja, vazduh), lični pregled „Moj dan", vijesti, dnevna zagonetka „Pogodi državu" (sa režimom „Vježbaj"), „Put do 2030" i „Vremenska mašina". Lekcije su uklonjene, kviz je zamijenjen zagonetkom, a „Šta ti možeš" ispunjava „Moj dan" (vidi `docs/specifikacija.md`, 1.6–1.8).

Potpuna specifikacija funkcionalnosti, izvora i izračuna: **`docs/specifikacija.md`**. Ako se specifikacija i ovaj fajl razlikuju, **važi ovaj fajl**.

Uslovi predmeta koji utiču na rad:
- Projekat **mora koristiti stvarne podatke** (javni API-ji i skupovi podataka). Nikad izmišljeni podaci u aplikaciji (osim u testovima).
- Predaje se **GitHub repozitorijum** i **link ka demo verziji na hostingu**. Link koji ne radi znači 0 poena, zato aplikacija mora biti pouzdana na hostingu.
- Na kraju se pišu **Word izvještaj** (arhitektura, tehnologije, model baze, tok podataka, API dokumentacija, zahtjevi sa statusom, use case, ograničenja) i **poster**. Pišu se iz `docs/napredak.md` i koda, zato `napredak.md` mora biti ažuran.
- Na **odbrani** oba člana moraju razumjeti kod i odluke.

## Tim i okruženje

- **Windows, PowerShell.** Sve komande piši za PowerShell.
  - Python: `python` (ako ne radi, `py`). Virtuelno okruženje: `python -m venv .venv`, aktivacija `.venv\Scripts\Activate.ps1`.
  - Putanje sa `\` u komandama, a u kodu koristi `pathlib`.
- Tim radi na **više računara** (PC, laptop, kolega) preko Gita. Sve što treba za nastavak rada mora biti u repozitorijumu, osim `.env` i lokalne baze. Razgovori sa Claude Code-om se ne prenose između računara, pa su ovaj fajl i `docs/napredak.md` jedino zajedničko pamćenje.
- Tim nisu iskusni programeri: objašnjavaj jednostavno i konkretno.

## Jezik

- Sa timom komuniciraj na crnogorskom/srpskom (**ijekavica, latinica**).
- Sav tekst u aplikaciji: ijekavica, latinica.
- Nazivi u kodu (tabele, kolone, pokazatelji, funkcije, promjenljive) na našem jeziku, **bez dijakritika**: `snake_case` u Pythonu (`udio_oie_u_struji`, `preuzmi_godisnje_podatke`), `camelCase` u JavaScript-u. Ustaljeni tehnički nazivi (`id`, `iso3`, `api`, `health`) ostaju kakvi jesu.
- Komentari i commit poruke na našem jeziku, kratko.

## Tehnologije

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, APScheduler, requests, pandas, numpy, feedparser, lxml (za ENTSO-E XML).
- **Bez korisničkih naloga** (nema registracije, prijave, lozinki ni tabele korisnika). Izabrana država i grad (kasnije i niz dana zagonetke) čuvaju se u pregledaču (`localStorage`), samo preko modula `frontend/src/lib/lokalno.js`. Zahtjev „Korisnički nalozi" ima status **IZMIJENJENO**: aplikacija ne čuva lične podatke ni lozinke, podešavanja ostaju na korisnikovom uređaju; mana je što se ne prenose između uređaja.
- **Frontend:** React preko Vite-a, **obični JavaScript (bez TypeScript-a)**, Leaflet (react-leaflet), Chart.js (react-chartjs-2), React Router. Jednostavan CSS, bez velikih UI biblioteka. Prilagođeno i telefonu.
- **Baza:** lokalno **SQLite**, na hostingu **Postgres (Neon)**. Isti kod, razlika samo u `DATABASE_URL`.
- **Hosting:** konačna odluka na kraju. Vjerovatno **plaćeni Render (Starter)** za backend + **Neon** za bazu; frontend kao Render Static Site ili ga servira FastAPI. Alternativa: Vercel + Neon + spoljni okidač za osvježavanje. **Kod mora raditi na obje varijante** (vidi pravila ispod).
- **Ne koristiti:** Docker (nije potreban), TypeScript, ORM-specifične trikove koji rade samo na jednoj bazi.

## Struktura repozitorijuma (okvirno)

```
zelena-evropa/
  CLAUDE.md
  README.md                 # uputstvo za pokretanje, korak po korak (Windows)
  .env.example              # svi ključevi iz .env, bez pravih vrijednosti
  pokreni.py                # lokalno podiže backend i frontend jednom komandom
  backend/
    requirements.txt
    app/
      main.py               # FastAPI, CORS, raspored, /health
      config.py             # čita .env
      db.py                 # SQLAlchemy engine/sesija iz DATABASE_URL
      modeli.py             # tabele
      api/                  # rute po oblastima (mapa, drzave, sada, moj_dan, vijesti, zagonetka, osvjezi)
      servisi/              # izračuni: put_do_2030, vremenska_masina, struja (intenzitet, zeleni sati), vazduh, zagonetka
      preuzimanje/          # owid, worldbank, eurostat, entsoe, openmeteo, vijesti
      osvjezavanje.py       # funkcije osvježavanja (vidi pravilo 4)
    skripte/
      uvoz_godisnjih.py     # godišnji podaci -> baza iz DATABASE_URL
      test_entsoe.py
    testovi/
  frontend/                 # Vite + React
  data/
    drzave.csv              # sve varijante kodova
    ciljevi.csv  gradovi.csv  uredjaji.csv  aqi_savjeti.csv  emisioni_faktori.csv
    raw/                    # sirovi preuzeti fajlovi (u .gitignore)
  docs/
    specifikacija.md
    napredak.md
```

Ako postoji stari `preuzmi_podatke.py` (iz ranijeg planiranja), iskoristi njegovu logiku (lista 40 država, kodovi, nazivi pokazatelja, dugi format) u `preuzimanje/` i `uvoz_godisnjih.py`.

## Obavezna pravila arhitekture (zbog hostinga)

1. **Sva podešavanja iz `.env`** (preko `config.py`): `DATABASE_URL`, `ENTSOE_TOKEN`, `OSVJEZI_KLJUC`, `FRONTEND_URL` (za CORS); na frontendu `VITE_API_URL`. Ništa od toga u kodu. `.env` je u `.gitignore`; `.env.example` se održava ažurnim.
2. **Baza samo preko SQLAlchemy-ja i `DATABASE_URL`.** Bez SQL-a koji radi samo na SQLite-u. Sve mora raditi i na SQLite-u i na Postgres-u (pazi na tipove datuma i vremena, vremenske zone: čuvaj u UTC, prikazuj po lokalnom vremenu).
3. **Zahtjevi korisnika čitaju samo iz baze.** Eksterni API-ji se zovu isključivo u osvježavanju.
4. **Osvježavanje je obična funkcija** (`osvjezi_zive_podatke()`, `osvjezi_vijesti()`, `osvjezi_godisnje()`), koju mogu pozvati:
   - APScheduler, kad backend stalno radi (lokalno i na plaćenom Renderu): živi podaci jednom na sat, vijesti nekoliko puta dnevno, godišnji jednom mjesečno;
   - zaštićeni endpoint `POST /api/osvjezi` (zaglavlje sa `OSVJEZI_KLJUC`), za spoljni okidač ako se izabere Vercel;
   - provjera zastarjelosti: ako su živi podaci stariji od 1 sat kad stigne zahtjev, osvježavanje se pokreće **u pozadini**; korisnik ne čeka i dobija posljednje podatke.
   - Spriječi dvostruko istovremeno pokretanje istog osvježavanja. Osvježavanje živih podataka treba da traje ispod ~2 minuta; grupiši zahtjeve (Open-Meteo prima više koordinata u jednom pozivu).
5. **Aplikacija tokom rada ne piše fajlove na disk** (hosting briše disk). Ručne tabele iz `data/` se učitavaju u bazu pri uvozu/pokretanju.
6. **Godišnji podaci** se ubacuju skriptom `backend/skripte/uvoz_godisnjih.py`, koja puni bazu iz `DATABASE_URL`. Pokreće se sa računara tima, i za lokalnu bazu i za Neon. Na hostingu se godišnji podaci **ne preuzimaju pri svakom pokretanju** (malo memorije, spor start).
7. **Pri pokretanju**: ako u bazi nema živih podataka za proteklih 7 dana, dopuni ih u pozadini (start se ne blokira).
8. **`GET /health`** vraća `{"status": "ok"}` **bez pristupa bazi** (služi za provjeru i eventualni ping).
9. **Otpornost:** ako izvor ne radi, aplikacija radi sa posljednjim podacima i prikazuje vrijeme ažuriranja. Jedan izvor koji padne ne zaustavlja ostale. Greške se loguju, ne ruše aplikaciju.
10. **Endpointi su dokumentovani** (summary, opis, response modeli), jer se FastAPI `/docs` koristi kao API dokumentacija u izvještaju.

## Podaci – zamke

- **Kodovi država:** jedna tabela država sa svim varijantama: `iso3`, `iso2`, Eurostat (**EL** za Grčku, **UK** za Ujedinjeno Kraljevstvo), World Bank (Kosovo `XKX`), OWID (Kosovo `OWID_KOS`), Eurostat Kosovo `XK`, ENTSO-E **EIC kod**. U Natural Earth GeoJSON-u povezivati preko `ISO_A3_EH` ili `ADM0_A3`, **ne `ISO_A3`** (Francuska, Norveška i Kosovo tamo imaju -99).
- **ENTSO-E:** vraća XML; države po EIC kodovima; token iz `.env`; podaci za Balkan mogu biti nepotpuni ili kasniti. Ugljenični intenzitet se računa: proizvodnja po izvorima × emisioni faktor (`data/emisioni_faktori.csv`, medijane životnog ciklusa iz IPCC-a, sa izvorom) / ukupna proizvodnja. Bez uvoza/izvoza struje (to je ograničenje, upisati ga).
- **Open-Meteo Air Quality:** bez ključa; `pm2_5`, `pm10`, `european_aqi`; stanje i prognoza po satima. Prikazuje se kao **„procjena modela (CAMS, ~11 km)"**, ne kao mjerenje stanice.
- Svaki pokazatelj ima oznaku **`vece_je_bolje`** (OIE, reciklaža, šume: da; CO₂, ugalj, otpad, PM2.5: ne).
- **Ručne tabele** (`ciljevi.csv`, `uredjaji.csv`, `aqi_savjeti.csv`, `emisioni_faktori.csv`, `gradovi.csv`): svaka vrijednost ima izvor. **Ne izmišljaj brojeve.** Ako vrijednost nije poznata (npr. ciljevi za 2030. za Albaniju, BiH, Kosovo, Moldaviju, Gruziju), ostavi je praznu, aplikacija to prikaže kao „nema podatka", i upiši u `docs/napredak.md` pod „Tim mora dopuniti".
- **Vijesti:** Kod vijesti se prikazuju naslov, kratak opis, slika za pregled linka koju objavljuje izvor (učitava se direktno sa sajta izvora, ne kopira se, uz oznaku „Foto: izvor“) i link ka originalnom članku. Uz to izvor i datum. Nikad cijeli tekst članka. U bazi se čuva samo adresa slike (`slika_url`, samo `https://`), nikad sama slika.

## Prikaz

- Svaka procjena (zeleni sati, CO₂ uređaja, ušteda, procjena za 2030., vazduh iz modela) jasno označena kao **procjena**, uz pretpostavku.
- Uz svaki podatak: **izvor i vrijeme** na koje se odnosi; za ciljeve i naziv pravnog akta.
- Savjet o vazduhu je opšta smjernica prema EEA, ne medicinski savjet; to piše uz savjet.
- Interfejs jednostavan, razumljiv ljudima bez stručnog znanja; radi i na telefonu.

## Dizajn

- Za izgled **svih stranica** (sadašnjih i budućih) poštuje se **`docs/dizajn.md`**: boje kao CSS promjenljive, svijetla i tamna tema, font Inter, ikonice `lucide-react`, diskretne animacije uz `prefers-reduced-motion`, prilagođeno telefonu.
- `docs/dizajn/prototip.html` je referenca samo za izgled; podaci u njemu su probni i nikad se ne prenose u aplikaciju.
- Posle svake veće promjene izgleda provjeri stranicu u obje teme i na uskom ekranu.

## Redosljed rada

0. **Postavljanje:** `git init`, struktura, `.gitignore` (`.env`, `.venv`, `node_modules`, `*.db`, `data/raw/`), `.env.example`, Python okruženje, Vite projekat, `pokreni.py`, skica README-ja, prazan `docs/napredak.md`.
1. **`test_entsoe.py`:** jučerašnja proizvodnja po izvorima za Crnu Goru, Srbiju i Njemačku; izvještaj timu šta stvarno stiže.
2. **Mapa:** uvoz godišnjih podataka u bazu, endpointi, Leaflet mapa (choropleth, 4 pokazatelja, legenda), panel države, grafik trenda sa dugmetom „dodaj državu za poređenje".
3. **„Put do 2030" i „Vremenska mašina".**
4. ~~Nalozi i kviz~~ – **izmijenjeno:** nalozi su ukinuti (podešavanja u pregledaču); kviz je zamijenjen zagonetkom i režimom „Vježbaj" (korak 7); `/kviz` vodi na `/zagonetka`.
5. **Živi podaci:** režim „Sada" na mapi; „Moj dan" (blok Struja sa „Tvoja utičnica sada", blok Vazduh sa savjetima i izborom grada).
6. **Vijesti.**
7. **Zagonetka „Pogodi državu".**
8. ~~Lekcije (5) i „Šta ti možeš da uradiš"~~ – **uklonjeno** (korak 7): objašnjenja su u panelu, savjeti u „Moj dan"; `/lekcije` vodi na početnu.
9. **README, testiranje, priprema za hosting**; smanjenje JS paketa frontenda (podjela po stranicama).

Moguća proširenja (ako ostane vremena): „Put do 2030" za stopu reciklaže (EU cilj 60 %).

Kad proradi korak 2, timu predloži **probni deploy**; deploy radi samo kad tim kaže.

## Način rada

- Prije većeg dijela ukratko reci plan (3–5 rečenica), pa radi.
- Posle svakog dijela: pokreni i provjeri da radi (testovi, poziv endpointa, frontend se gradi bez grešaka) i reci timu **kako da provjere u pregledaču**.
- **Pokretanje aplikacije:** `pokreni.py` (portovi 8000 i 5173) Claude smije pokrenuti sam kad mu treba, bez čekanja tima. Ne mora je gasiti; na kraju izvještaja napiše da još radi u pozadini (portovi 8000 i 5173), da je tim ne pokrene dvaput. Gasi se samo proces koji je Claude sam pokrenuo (po PID-u ili `browser.close()`), **nikad po imenu** (`taskkill /IM node.exe`, `python.exe`, `chrome.exe`) i nikad cijelo stablo procesa u kojem bi mogao biti `pokreni.py`.
- **Provjere:**
  - testovi i build posle svake izmjene;
  - pregledač (Chrome bez ekrana) samo kad je baš potrebno: jednom na kraju koraka, samo za ono što je mijenjano i samo ako to ne može da se provjeri testom. Bez mjerenja animacija, piksela i kontrasta u pregledaču i bez prolaska kroz sve teme i širine za male izmjene;
  - kontrast i boje: skripta `python backend\skripte\provjeri_boje.py`;
  - izgled i boje provjerava tim i javlja ako nešto ne valja;
  - puna provjera (obje teme, 1536 i 375 px, sve stranice) samo na završnoj provjeri dizajna (D6) i na hostingu.
- **Testovi (pytest)** za izračune: Put do 2030, Vremenska mašina, ugljenični intenzitet, zeleni sati, „najbolji vazduh danas", generator tragova zagonetke, izbor države dana u zagonetki.
- **Commit** posle svakog završenog koraka, kratka poruka na našem jeziku.
- **Push samo kad tim kaže**, nakon što tim provjeri izmjene u pregledaču. Ne push-uj sam od sebe, ni na kraju sesije.
  - Izuzetak: kad tim kaže da prelazi na drugi računar, odmah uradi push (sve commit-ovano), da se rad može nastaviti tamo.
- **Nikad:** commit `.env`, tokena, lozinki ili baze; brisanje fajlova bez pitanja; izmišljanje podataka; ispisivanje tokena u terminal ili chat.
- Ako nešto iz specifikacije nije izvodljivo (izvor nema podatke, API ne radi), reci timu, predloži zamjenu i upiši u `napredak.md`.
- Posle svakog dijela:
  1. dopiši unos u `docs/napredak.md` (format ispod) i ažuriraj tabelu statusa na vrhu;
  2. timu kratko objasni šta je napravljeno i postavi **2–3 pitanja „da li razumiješ"** (za pripremu odbrane).
- Nikako ne dodaj Co-Authored-By u commit poruke ni „Generated with Claude Code“ u commit poruke NIKAKO 

## Format `docs/napredak.md`

Na vrhu fajla tabela: `Funkcionalnost | Status (urađeno / djelimično / nije urađeno) | Napomena`, zatim odjeljak **„Tim mora dopuniti"**, pa unosi:

```
## <Naziv dijela> – <status> (<datum>)
- Šta radi:
- Glavni fajlovi:
- Endpointi:
- Odluke i zašto:
- Ograničenja i poznati problemi:
- Za odbranu (2–3 stvari):
```
