# Zelena Evropa – specifikacija

Naziv: **Zelena Evropa – interaktivna platforma o Zelenoj agendi sa podacima uživo**

**Problem:** podaci o emisijama, energiji, zagađenju i vijesti iz oblasti Zelene agende su javni, ali rasuti po izvorima, uglavnom na engleskom i teški za tumačenje. Ljudi ne znaju gdje im je zemlja u odnosu na Evropu, ne prate dešavanja u regionu i ne znaju šta mogu da urade.

**Korisnici:** građani, učenici i studenti, posebno na Zapadnom Balkanu (i starija populacija, kojoj je koristan savjet o vazduhu).

**Zašto korisnik dolazi kod nas, a ne na izvor:** na izvornim sajtovima vidi broj. Kod nas vidi da li je taj broj dobar, u odnosu na koga, da li država stiže svoj cilj, ko je nekad bio tu gdje smo mi sada i šta to znači za njega danas.

Bez panela za nastavnike i bez korisničkih naloga: korisnik sam čita i istražuje; dnevna zagonetka ga vodi kroz podatke na mapi (vidi 1.5).

---

## 1. Funkcionalnosti

### 1.1 Interaktivna mapa Evrope (godišnji režim)
- **Izbor država (41):** sve članice EU, sve države kandidati (uključujući Zapadni Balkan), EFTA osim Lihtenštajna i Ujedinjeno Kraljevstvo. Namjerno izostavljeni: Lihtenštajn (premali, nema sopstvene podatke o struji jer je dio švajcarske zone, Eurostat ima malo podataka), Jermenija (nije kandidat, samo posmatrač u Energetskoj zajednici), Bjelorusija, Rusija i Azerbejdžan (van okvira Zelene agende, bez podataka Eurostata i ENTSO-E), Andora, Monako, San Marino i Vatikan (bez podataka).
  - **Zašto Ujedinjeno Kraljevstvo:** Velika Britanija je bila članica EU do 2020, dio je evropskog energetskog sistema, a UK i EU su 20.11.2026. završili pregovore o povezivanju sistema trgovine emisijama (dozvole važe u oba sistema od 1.1.2028). Zato je na mapi iako za nju ne važe obaveze Zelene agende; gdje Eurostat nema njene podatke, prikazana je šrafura.
- Choropleth mapa (41 evropska država) prema izabranom pokazatelju: **CO₂ po stanovniku**, **udio OIE**, **komunalni otpad po stanovniku**, **kvalitet vazduha (PM2.5)**; legenda.
- Klik na državu otvara **panel države**: ključne brojke, poređenje sa prosjekom EU (iznad/ispod, %), rang među državama, grafik trenda kroz godine (država i prosjek EU), status (članica EU / Zapadni Balkan / kandidat / van EU) sa kratkim tekstom o obavezama prema Zelenoj agendi, **najnovije 3 vijesti** o državi i dio „Put do 2030" (1.11). *(Izmijenjeno 11. 12. 2026: dugme „Kviz o ovoj državi" je uklonjeno, kviz je zamijenjen zagonetkom.)*
- **Poređenje država:** na grafiku trenda dugme **„dodaj državu za poređenje"**; na istom grafiku se pojavi linija još jedne države (najviše 2–3 uz liniju prosjeka EU). Koristi isti endpoint za pokazatelje jedne države.

### 1.2 Režim „Sada" (podaci uživo)
Prekidač **Godišnje / Sada** na mapi:
- udio OIE u trenutnoj proizvodnji struje i ugljenični intenzitet struje po državi (ENTSO-E, po satu);
- trenutni PM2.5/PM10 u **glavnim gradovima** (Open-Meteo, po satu), jedna tačka po državi;
- grafici za posljednjih 7 dana.

### 1.3 „Moj dan" (lični pregled)
Korisnik izabere svoju državu i **jedan grad** (čuva se u pregledaču, `localStorage`; dugme „Obriši moje podatke"). Dva bloka i jedan red za vijesti:
- **Blok „Struja"** (uključuje „Tvoja utičnica sada", 1.13):
  - trenutni ugljenični intenzitet (g CO₂/kWh) i udio OIE u državi;
  - **zeleni sati** danas i sjutra i grafik po satima sa označenim zelenim satima; računaju se na nivou države iz ENTSO-E prognoze (vjetar + sunce u odnosu na prognozu potrošnje); prikaz **kao procjena**;
  - padajući meni sa radnjom (pranje veša, punjenje auta…): CO₂ sada, CO₂ u najzelenijem satu i ušteda ako se sačeka.
- **Blok „Vazduh"** za izabrani grad:
  - **evropski indeks kvaliteta vazduha** (kategorija od „dobro" do „izuzetno loše") i PM2.5;
  - **savjet** po kategoriji, posebno za opštu populaciju i za **osjetljive grupe** (starije osobe, djeca, srčani i plućni bolesnici), preveden iz preporuka EEA, uz izvor;
  - **„najbolji vazduh danas: od–do"** iz prognoze po satima;
  - oznaka **„procjena modela"** (CAMS, ~11 km; lokalno zagađenje, npr. od grijanja, može biti potcijenjeno).
- **Izbor grada:** za države Zapadnog Balkana fiksna lista od **4–6 većih gradova** (npr. Crna Gora: Podgorica, Nikšić, Pljevlja, Bijelo Polje, Bar, Herceg Novi); ostale države samo glavni grad. Nema unosa proizvoljnog grada.
- Na dnu jedan red **„3 nove vijesti za [državu] →"** koji vodi na stranicu vijesti filtriranu za tu državu.

### 1.4 Vijesti
- Izvori: **RSS feedovi** (bez API ključeva): Balkan Green Energy News, Energetska zajednica, Evropska komisija, EEA, Euractiv; po mogućnosti i neki crnogorski izvor sa RSS-om.
- Redosljed: **Crna Gora na vrhu**, zatim ostatak Zapadnog Balkana, pa Evropa; unutar grupe po datumu.
- Automatsko označavanje države **ključnim riječima** (npr. „Montenegro", „Pljevlja" → Crna Gora); uklanjanje duplikata po linku.
- Prikaz: stranica sa **filterom po državi**, posljednje 3 vijesti u panelu države, link u „Moj dan".
- Kod vijesti se prikazuju naslov, kratak opis, slika za pregled linka koju objavljuje izvor (učitava se direktno sa sajta izvora, ne kopira se, uz oznaku „Foto: izvor“) i link ka originalnom članku. *(Izmijenjeno 10. 12. 2026; ranije: samo naslov, kratak opis iz RSS-a i link.)* Cijeli tekst članka se nikad ne preuzima ni prikazuje (autorska prava).
- Filter po oblasti Zelene agende samo ako ostane vremena.

### 1.5 Dnevna zagonetka „Pogodi državu" (korak 7, izmijenjeno 11. 12. 2026)
- Svaki dan nova država (jedna od 41), ista za sve; bira se determinisano iz datuma po vremenu u Podgorici i ne ponavlja se dok ne prođu sve. Broj 1 je 11. 12. 2026. Nova zagonetka počinje u ponoć (odbrojavanje na stranici).
- **Uvijek 6 tragova, od najšireg ka najužem.** Tragovi 1–5 su iz podataka sa sajta (do dva uživo) i opšti (odnos prema EU); 6. je uvijek „Graniči se sa {država}" (samo kopnene granice, samo među našim državama; Malta, Island i Kipar: „Nema kopnenu granicu ni sa jednom državom sa mape"). Posle 6. traga ostaje samo tražena država, posle 4. poželjno najviše 3.
- Svaki trag se može provjeriti na sajtu (dugme „Traži na sajtu →" otvara tačno mjesto): boja na mapi prema prosjeku EU, mjesto u tabeli, poređenje sa imenovanom državom, Vremeplov imenovane države, status „Put do 2030", mapa „Sada". Tek kad odgovara najviše 7 država, trag smije doći iz panela kandidata (Trend, Vremeplov, proizvodnja po izvorima u „Sada"). Koriste se isti brojevi, godine, rangovi i prosjeci EU kao na mapi.
- **Tragovi uživo:** samo za države sa strujom uživo; uslov mora važiti u svakom od posljednja 24 potpuna sata te države (i na mapi „Sada"). Ako takvog uslova nema, koristi se godišnji trag.
- „Odgovara X od 41": broj država koje odgovaraju svim otkrivenim tragovima, bez već pogrešno pogađanih (server šalje samo broj).
- **Listići:** početak sa 6 listića i prvim tragom. Pogrešan pokušaj (−1 listić) daje udaljenost i smjer od pogođene ka traženoj državi (glavni gradovi) i sljedeći trag; „Pomoć" (−1 listić) daje sljedeći trag bez pokušaja. 0 listića je kraj. Rezultat = preostali listići.
- **Kraj:** mala mapa bez imena sa „letom" do rješenja, link na panel, „Danas si naučio" (svaki trag sa stvarnom vrijednošću tražene države), „Podijeli" (tekst bez imena države: broj, listići, strelica i km po pokušaju, 🎯).
- **Statistika** (samo u pregledaču, `ze_v1`): odigrano, % pogođenih, niz i najduži niz, raspodjela po listićima, kolekcija pogođenih država na maloj mapi. „Obriši moje podatke" briše sve.
- **„Vježbaj":** nasumična država, ista pravila, neograničeno; ne utiče na niz, statistiku ni kolekciju.
- Dok je igra u toku, na `/mapa` je traka sa trenutnim tragom, listićima, brojem i pogađanjem.
- *Izmjena u odnosu na prvobitni plan:* tragovi nisu „od najtežeg ka najlakšem" sa opštim podacima (broj stanovnika, region) u pomoći, nego od najšireg ka najužem iz podataka sa sajta, uz susjeda kao 6. trag; „Pomoć" otkriva sljedeći trag. Razlog: zagonetka treba da vodi korisnika kroz mapu i panel (zamjenjuje kviz i lekcije), a podaci koji nisu na sajtu se ne mogu provjeriti. Prvo slovo naziva je samo rezerva, ako bez njega ne bi ostala jedna država.

### 1.6 Lekcije – UKLONJENE
*(Izmijenjeno 11. 12. 2026.)* Prvobitno: 5 lekcija o oblastima Zelene agende (dekarbonizacija, cirkularna ekonomija, smanjenje zagađenja, biodiverzitet, održiva poljoprivreda), svaka sa živim grafikom iz baze, „šta ti možeš da uradiš" i kvizom.

**Izmjena:** posebne stranice sa lekcijama nema. Objašnjenja su tamo gdje korisnik gleda podatke: rečenice u panelu države (status prema EU, poređenje sa prosjekom, „Put do 2030", Vremeplov), oznake ⓘ i „Izvori" uz svaki podatak. Zagonetka (1.5) uči kroz podatke: svaki trag vodi korisnika na mapu, u tabelu ili panel, gdje sam nađe i pročita podatak.
**Obrazloženje:** dug tekst lekcija ljudi rijetko čitaju do kraja, a isti sadržaj je već na sajtu uz same podatke; tekst lekcija bi tim morao stručno pregledati, a vrijeme je bolje uloženo u zagonetku koja tjera na istraživanje.

### 1.7 Kviz – IZMIJENJEN
*(Izmijenjeno 11. 12. 2026.)* Prvobitno: ručna pitanja i pitanja iz baze po šablonima („Koja država ima veći X: A ili B?", „Da li je vrijednost iznad ili ispod prosjeka EU?" …), rezultat i preporuka šta ponoviti.

**Izmjena:** kviz je zamijenjen zagonetkom „Pogodi državu" (1.5), koja koristi iste šablone (strana prosjeka EU, rang, poređenje dvije države, „Put do 2030", Vremeplov), ali kao tragove koje korisnik provjerava na mapi, i režimom **„Vježbaj"** (nasumična država, neograničeno igara). Stavka „Kviz" je izbačena iz menija; stari link `/kviz` vodi na `/zagonetka`.
**Obrazloženje:** u kvizu korisnik bira odgovor i ide dalje; u zagonetki mora otići do podatka, pročitati ga i uporediti, pa nauči više, a sve brojke se poklapaju sa onim što vidi na mapi.

### 1.8 „Šta ti možeš da uradiš" – ISPUNJENO KROZ „MOJ DAN"
*(Izmijenjeno 11. 12. 2026.)* Prvobitno: posebna stranica sa ličnim akcijama poređanim po procijenjenoj uštedi CO₂.

**Izmjena:** posebne stranice nema. Zahtjev „savjeti kako korisnik lično može da doprinese" ispunjava „Moj dan": kartica „Kad uključiti" (zeleni sati) i „Tvoja utičnica sada" daju konkretnu radnju za danas (npr. „ako sačekaš do 13 h, uštedićeš X g CO₂"), a blok „Vazduh" savjet prema EEA.
**Obrazloženje:** savjet vezan za današnje podatke korisnikove države je konkretniji od opšte liste; opšte liste ušteda bi zahtijevale nove procjene sa izvorima.

### 1.9 Korisnički nalozi – IZMIJENJENO
Prvobitno: registracija i prijava; izabrana država i grad; rezultati kvizova; streak zagonetke; lozinke kao hash.

**Izmjena:** nema registracije ni prijave. Izabrana država i grad (i niz dana zagonetke) čuvaju se u pregledaču (`localStorage`, jedan ključ sa verzijom `ze_v1`, modul `frontend/src/lib/lokalno.js`), uz dugme „Obriši moje podatke".
**Obrazloženje:** aplikacija ne čuva lične podatke ni lozinke, podešavanja ostaju na korisnikovom uređaju. **Mana:** podešavanja se ne prenose između uređaja (ni između pregledača na istom uređaju).

### 1.10 Automatsko ažuriranje podataka
Godišnji podaci jednom mjesečno, živi jednom na sat, vijesti nekoliko puta dnevno (vidi pravila u `CLAUDE.md`).

### 1.11 „Put do 2030"
- Za svaku državu: koliko je daleko od **svog** cilja za 2030. i da li će ga stići ako nastavi dosadašnjim tempom.
- Pokazatelj: **udio OIE u bruto finalnoj potrošnji energije** (Eurostat `nrg_ind_ren`, kod nas `udio_oie_u_bruto_potrosnji`), ista mjera u kojoj su ciljevi definisani.
- Ciljevi (`data/ciljevi.csv`):
  - ugovorne strane **Energetske zajednice** imaju pojedinačne ciljeve (Odluka Ministarskog savjeta **2022/02/MC-EnC**, Aneks I, dio A). Vrijednosti za svih 9 ugovornih strana (Albanija, BiH, Gruzija, Kosovo, Moldavija, Crna Gora, Sjeverna Makedonija, Srbija, Ukrajina) su upisane u `data/ciljevi.csv`, sa izvorom i linkom; provjera je opisana u `docs/napredak.md`;
  - članice EU se porede sa svojim **nacionalnim doprinosom** zajedničkom cilju EU iz konačnih NECP planova (indikativno; COM(2025) 274 final, Aneks, Tabela 3), u `data/ciljevi.csv` kao `nacionalni_doprinos_NECP`; **zajednički cilj EU od 42,5%** (Direktiva (EU) 2023/2413, RED III) se prikazuje kao poređenje za prosjek EU27;
  - države bez obavezujućeg cilja (npr. Švajcarska, Norveška, UK): „nema cilj u okviru EU/Energetske zajednice".
- Prikaz u panelu države: trenutna vrijednost i godina, cilj, preostala razlika (p.p.), **potreban tempo** naspram **stvarnog tempa**, **procijenjena godina dostizanja cilja**, grafik (stvarne vrijednosti, trend produžen do 2030, horizontalna linija cilja).
- Status: **ispunila cilj / na putu / blizu cilja (procjena za 2030. najviše 3 p.p. ispod cilja) / kasni / nazaduje**. Novi režim bojenja mape prema statusu.
- Sve procjene označene (pretpostavka: tempo ostaje kao posljednjih 10 godina).
- Moguće proširenje (nije u planu, samo ako ostane vremena): isti princip za stopu reciklaže (EU cilj 60% do 2030).

### 1.12 „Vremenska mašina"
- Za izabranu državu i pokazatelj: **koje su države imale današnju vrijednost te države i u kojoj godini** („Crna Gora danas ima udio OIE kakav je Portugal imao 2012.") i **šta je ta država postigla u narednih 5–10 godina**.
- Grafik: kriva izabrane države i kriva „uzorne" države pomjerena u vremenu tako da se poklope u tački današnje vrijednosti.
- Radi za godišnje pokazatelje (OIE, CO₂ po stanovniku, udio uglja u struji, otpad, reciklaža); koristi `vece_je_bolje`.
- Ako je država bolja od svih ili niko nije bio na tom nivou od 2000.: odgovarajuća poruka.

### 1.13 „Tvoja utičnica sada" (dio bloka „Struja")
- CO₂ izabrane radnje **sada** = potrošnja uređaja (kWh, `data/uredjaji.csv`) × trenutni ugljenični intenzitet (g CO₂/kWh).
- Isto za **najzeleniji sat danas/sjutra** i razlika („ako sačekaš do 13h, uštedićeš X g CO₂"). Prikaz kao procjena.

---

## 2. Izvori podataka

**Godišnji:**
- **Our World in Data** (CSV na GitHub-u): `owid-co2-data.csv` (CO₂ po stanovniku, ukupno, GHG po stanovniku), `owid-energy-data.csv` (udio OIE u energiji i struji, udio fosilnih i uglja u struji, ugljenični intenzitet struje).
- **World Bank API:** stanovništvo (`SP.POP.TOTL`), BDP po stanovniku (`NY.GDP.PCAP.CD`), udio šuma (`AG.LND.FRST.ZS`).
- **Eurostat API** (SDMX-CSV): otpad po stanovniku (`env_wasmun`), stopa reciklaže komunalnog otpada (`cei_wm011`), udio OIE u bruto potrošnji (`nrg_ind_ren`), izloženost PM2.5 (`sdg_11_50`). Za Zapadni Balkan ima manje podataka (očekivano; ograničenje).
- **Natural Earth:** granice država (`ne_50m_admin_0_countries.geojson`).
- Period: od 2000. do danas.

**Nazivi pokazatelja** (dugi format `iso3, godina, pokazatelj, vrijednost, jedinica, izvor`): `co2_po_stanovniku`, `co2_ukupno`, `ghg_po_stanovniku`, `udio_oie_u_energiji`, `udio_oie_u_struji`, `udio_fosilnih_u_struji`, `udio_uglja_u_struji`, `ugljenicni_intenzitet_struje`, `stanovnistvo`, `bdp_po_stanovniku`, `udio_suma`, `otpad_po_stanovniku`, `stopa_reciklaze_komunalnog_otpada`, `udio_oie_u_bruto_potrosnji`, `izlozenost_pm25`.

**Uživo (jednom na sat):**
- **ENTSO-E Transparency Platform:** proizvodnja struje po izvorima, potrošnja, prognoza vjetra i sunca, prognoza potrošnje. Token u `.env` (`ENTSOE_TOKEN`). XML, EIC kodovi oblasti. Podržava upite za prošle datume (popunjavanje 7 dana).
- **Open-Meteo Air Quality API:** bez ključa; `pm2_5`, `pm10`, `european_aqi`; stanje i prognoza po satima (~5 dana); CAMS (~11 km). Podržava prošle datume.

**Vijesti (nekoliko puta dnevno):** RSS (vidi 1.4).

**Ručne tabele (`data/`), svaka sa kolonom izvora:**
- `ciljevi.csv`: `iso3, pokazatelj, ciljna_vrijednost, ciljna_godina, vrsta_cilja (pojedinacni / nacionalni_doprinos_NECP / zajednicki_EU), izvor, link`.
- `uredjaji.csv`: `uredjaj, potrosnja_kwh, opis (npr. "jedan ciklus pranja na 40°C"), izvor`.
- `gradovi.csv`: `iso3, grad, lat, lon, glavni_grad (da/ne)`. Svi glavni gradovi + 4–6 većih gradova po državi Zapadnog Balkana.
- `aqi_savjeti.csv`: `kategorija (1–6), naziv, savjet_opsta_populacija, savjet_osjetljive_grupe, izvor` (prevedeno iz EEA preporuka).
- `emisioni_faktori.csv`: `izvor_energije (ENTSO-E tip), naziv, g_co2_po_kwh, ukljucen, obnovljiv, izvor, pretpostavka` (IPCC AR5 medijane životnog ciklusa; reverzibilne HE i baterije imaju `ukljucen = ne`).

**Korisnički unosi** (samo u pregledaču, ne u bazi): država i grad, odgovori u zagonetki, streak, korišćena pomoć.

**Tip podataka:** strukturirani (pokazatelji, vremenske serije, ciljevi) i nestrukturirani (tekst vijesti).

---

## 3. Obrada i izračuni

- **Čišćenje:** nedostajuće vrijednosti, jedinice, ujednačavanje kodova država, vrijednosti po stanovniku, trendovi, rang, odstupanje od prosjeka EU.
- **Ugljenični intenzitet po satu:** Σ(proizvodnja po izvoru × emisioni faktor) / ukupna proizvodnja. Reverzibilne HE i baterije ne ulaze ni u brojilac ni u imenilac (ni za udio OIE), da struja ne bi bila brojana dvaput. Ograničenje: samo proizvodnja u državi, bez uvoza/izvoza.
- **Udio OIE po satu:** iz proizvodnje po izvorima.
- **Zeleni sati:** iz prognoze za danas/sjutra (vjetar + sunce u odnosu na prognozu potrošnje); sati sa najvećim udjelom.
- **Vazduh:** za svaki grad vrijednosti po satu (stanje + prognoza). Kategorija indeksa se povezuje sa `aqi_savjeti.csv`. „Najbolji vazduh danas" = uzastopni sati sa najnižim indeksom u ostatku dana.
- **Put do 2030:** posljednjih do 10 godina `udio_oie_u_bruto_potrosnji`; linearna regresija daje stvarni tempo (p.p./godišnje). Potreban tempo = (cilj − posljednja vrijednost) / (2030 − posljednja godina). Procjena za 2030 = posljednja vrijednost + stvarni tempo × (2030 − posljednja godina) (izmijenjeno 11. 12. 2026; ranije vrijednost prave u 2030). Procijenjena godina dostizanja = kada ta linija pređe cilj (samo ako je tempo pozitivan). Status: ispunila / na putu (procjena ≥ cilj) / blizu cilja (najviše 3 ispod) / kasni / nazaduje (tempo ≤ −0,05). Rezultat se čuva u bazi i preračunava pri svakom ažuriranju godišnjih podataka.
- **Vremenska mašina:** za državu A i pokazatelj P uzme se posljednja vrijednost V. Za svaku drugu državu B traži se godina kada je B prvi put dostigla nivo V idući u „boljem" smjeru. Bira se država koja je to uradila najskorije ili koja je od tada najviše napredovala; prikazuje se i njena vrijednost 5–10 godina kasnije.
- **Tvoja utičnica:** g CO₂ = kWh × g CO₂/kWh, sada i u najzelenijem satu; razlika.
- **Vijesti:** ključne riječi po državi, duplikati po linku, sortiranje Crna Gora → Zapadni Balkan → Evropa. Označavanje nije savršeno (ograničenje).
- **Zagonetka** se generiše iz baze istim izračunima kao mapa, tabela, Trend i Vremeplov (vidi 1.5 i `docs/napredak.md`, korak 7).
- **Prosjek EU:** računati iz članica EU (EU27) ili uzeti agregat iz izvora ako postoji; navesti u `napredak.md` šta je izabrano.
