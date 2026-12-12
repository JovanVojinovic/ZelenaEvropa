# Izmjene dizajna – Zelena Evropa (09.12.2026)

Ovo su dizajnerske odluke dogovorene sa korisnikom. Radi ih po koracima D1–D6, svaki korak u manjim commit-ovima, po pravilima rada na projektu: commit posle svakog dijela, **push samo kad korisnik kaže**, unos u `docs/napredak.md` (status, fajlovi, odluke, „za odbranu") i 2–3 pitanja za odbranu posle svakog koraka. Manje odluke donosi sam i upisuje pod „Odluke".

Skice su u folderu `docs/dizajn/` (slike table 1–7). One su samo **orijentacija za raspored**. Tačne vrijednosti (boje, tekst, ponašanje) su u ovom dokumentu, i ako se slika i tekst razlikuju, važi tekst. Skice su crtane samo u tamnoj temi.

Na kraju ažuriraj `docs/dizajn.md` tako da opisuje novo stanje (boje, font, pravila).

---

## D1 – Boje i font

**Pravilo:** tirkizna (`--accent`, #2dd4bf u tamnoj temi) je **samo boja interfejsa**: dugmad, aktivni meni, linkovi, fokus. Ne koristi se za podatke.

**Boje podataka u grafikonima i karticama** (struja po satu, oznake „bolje/lošije" u panelu i Moj dan). Uvedi ih kao CSS promjenljive u obje teme:

| značenje | tamna tema | napomena |
|---|---|---|
| bolje / čisti sati (oblik: stubić, pločica) | `#4ade80` | |
| bolje – tekst | `#86efac` | |
| bolje – pozadina istaknute kartice ili čipa | `#13301f` | |
| lošije / prljavi sati (oblik) | `#e11d48` | |
| lošije – tekst | `#fda4af` | tekst je svjetliji zbog čitljivosti |
| lošije – pozadina čipa | postojeći `--losije-soft` | |
| ostali sati u grafiku | `#334155` | |

U svijetloj temi izaberi tamnije varijante istih tonova (tekst sa kontrastom bar 4,5:1 prema pozadini, oblici bar 3:1) i upiši ih pod „Odluke".

- **Žuta se izbacuje iz grafika struje.** Najprljaviji sati su crveni, najčistiji zeleni, ostali tamno sivi. Kartica „Najčistija struja" dobija zelenu pozadinu `#13301f`, ne tirkiznu.
- **Vazduh ostaje sa EEA bojama** i uvijek uz riječ (Dobar, Umjeren, Loš…).

**Boje mape ostaju plavo-crvene** (korisnik ne razlikuje crvenu i zelenu, a plavo-crvena je provjereno najčitljivija). Mijenjaju se samo dvije nijanse, i to u obje teme:

| korak | sada | novo |
|---|---|---|
| mnogo bolje (`--mapa-k1`) | `#1c5cab` | isto |
| bolje (`--mapa-k2`) | `#86b6ef` | isto |
| blizu prosjeka (`--mapa-k3`) | `#c5c4be` | **`#dedbd4`** |
| lošije (`--mapa-k4`) | `#f0a09d` | **`#e5807a`** |
| mnogo lošije (`--mapa-k5`) | `#c42f2f` | isto |

Provjereno za daltonizam: najmanja razlika između boja za crveno-zeleni daltonizam je 14,2 (ΔE OKLab, cilj ≥ 8), za normalan vid 16,7 (cilj ≥ 15). Prije su „blizu" i „lošije" bile skoro iste (4,6). Isti koraci važe svuda gdje se koristi mapa i njena legenda.

**Font:** dodaj **Space Grotesk** (lokalno, kao Inter, npr. `@fontsource/space-grotesk`, težine 500–700) za naslove (h1, h2, naziv države u panelu) i velike brojke (glavna vrijednost u panelu, u Moj dan, na početnoj). Sav ostali tekst ostaje Inter.

**Ispravka (nije dizajn):** panel trenutno za razliku od 4,7 % piše „lošije", a legenda mape do ±10 % računa kao „blizu prosjeka". Neka panel koristi isti prag ±10 % kao mapa („blizu prosjeka EU"). Pogledaj da li isto važi i za Moj dan i utičnicu, pa ujednači.

---

## D2 – Mapa: ponašanje

1. **Država bez podatka** (npr. Ukrajina, Britanija i Švajcarska za OIE, Moldavija za otpad): šrafura preko cijele površine (SVG `pattern`, dijagonalne linije, npr. `#52627a` na tamnoj površini) i deblja svijetla isprekidana ivica: `#cbd5e1`, 1,6 px, `stroke-dasharray: 5 4`, zaobljeni krajevi i spojevi. Ivica ostaje iste debljine pri zumiranju. Isti znak (šrafura + isprekidana ivica) u legendi kod „nema podatka". Na hover ostaje razlog (iz `razlozi_bez_podatka` ili `bez_podatka`).
2. **Nema praznih kvadrata pri pomjeranju i zumiranju.** Uzrok: Leaflet SVG renderer podrazumijevano crta samo vidljivi dio + 10 % (`padding: 0.1`), pa je ostatak prazan dok se miš ne pusti. Rješenje: renderer koji uvijek crta cijelu Evropu (npr. `L.svg({ padding: … })` dovoljno veliko za cijelu oblast, ili drugo rješenje koje izabereš). Za ~65 oblika to je lako. Provjeri da se pri brzom povlačenju i zumiranju ništa ne prazni.
3. **Blag prelaz pri promjeni pokazatelja ili režima.** Ne briši i ne crtaj sloj ponovo: zadrži iste oblike i promijeni im samo stil (`setStyle`), uz CSS `transition: fill .5s ease` (i opacity za šrafuru). Uz `prefers-reduced-motion: reduce` promjena je trenutna.
4. **Nikad tekst sa imenima država na mapi.** Ime i brojka idu u tooltip, karticu i panel.
5. **Izabrana država:** tirkizni obris (`--accent`) sa blagim sjajem, a ostale države malo izblijede. Bez natpisa.
6. **Dugme „Zapadni Balkan"** pored „Cijela Evropa": zumira na region (otprilike lon 13–24, lat 39,5–47).
7. **Početni pogled:** desktop malo bliže i južnije nego sada (manje Atlantika i Afrike). Telefon: srednja i jugoistočna Evropa, otprilike lon 5–33, lat 36–55, sa Crnom Gorom u vidu, ne previše zumirano.
8. **Telefon:** pokazatelji (CO₂, Obnovljivi izvori, Otpad, PM2.5, Put do 2030) u **jednom redu** koji se pomjera prstom, umjesto dva neravna reda. Kad se izabere država, na dnu mape se pojavi kratka kartica: ime države, vrijednost, razlika prema EU i dugme „Detalji", koje skroluje do panela.

---

## D3 – Panel države sa karticama

Umjesto jedne duge kolone sa sopstvenim scrollom:

- **Uvijek vidljivo gore:** oznaka grupe (npr. Zapadni Balkan), naziv države, zatvaranje, glavna vrijednost (velika, Space Grotesk), čip „X % ispod/iznad EU · bolje/lošije" u bojama iz D1 i rang.
- **Ispod četiri kartice:** **Pregled** (ostali pokazatelji kao mreža 2×2: vrijednost i „bolje/lošije od EU"), **Trend** (postojeći grafik i „Dodaj državu za poređenje"), **Vremeplov** (Vremenska mašina) i **Vijesti** (posljednje 3 i „Sve vijesti →").
- Kartice moraju biti pristupačne: `role="tablist"` / `tab` / `tabpanel`, strelice na tastaturi, vidljiv fokus.
- Panel ne smije imati svoj unutrašnji scroll na desktopu, osim ako sadržaj kartice baš ne stane.

---

## D4 – Moj dan: kartica Struja

- **Raspored:** naslov „Struja" i „Crna Gora · sada, HH–HH h", oznaka „procjena" kad je procjena. Zatim velika vrijednost g CO₂/kWh i čip prema EU, pa istaknuta kartica „Najčistija struja danas: 15–21 h" sa rečenicom koliko je puta prljavija u najgorim satima. Ispod je grafik po satu (zeleno, tamno sivo, crveno, sa legendom), pa dvije male pločice: Obnovljivi izvori (sa EU) i Posljednji izmjereni sat.
- **Svi izvori, metode i ograničenja** (zašto procjena, kašnjenje ENTSO-E, prosjek EU, IPCC faktori, bez uvoza/izvoza, reverzibilne HE…) idu iza dugmeta **„Kako računamo?"** (ikonica ⓘ), koje se otvara i zatvara. Ništa se ne briše, samo se ne prikazuje odmah. Isto uradi u kartici Vazduh i u Utičnici ako imaju sličan tekst.
- Provjeri Moj dan na širini telefona (375 px).

---

## D5 – Početna stranica

- **Rute:** mapa prelazi na `/mapa`, a nova početna je `/`. Logo vodi na `/`. U meni dodaj „Početna" kao prvu stavku. Stari linkovi tipa `/?drzava=MNE&rezim=sada` treba da i dalje rade (preusmjeri na `/mapa` sa istim parametrima). Pazi na Render Static Site (rewrite na `index.html` za sve rute, ako već nije).
- **Prvi ekran (skica 5A2):**
  - lijevo: mala oznaka „ZELENA AGENDA · 40 EVROPSKIH DRŽAVA", naslov „Gdje je tvoja država na putu ka zelenoj Evropi?" (Space Grotesk, veliki), rečenica „Uporedi emisije, obnovljive izvore, otpad i vazduh. Pogledaj koliko je struja čista baš sada i kada je najbolje uključiti veš-mašinu.", dugmad **„Otvori mapu →"** (primarno, tirkizno) i **„Moj dan"** (sekundarno), i tri brojke: 40 država · 15 pokazatelja · „svaki sat – struja i vazduh uživo" (brojeve uzmi iz podataka ako je lako, inače konstante);
  - desno: **animirana mapa Evrope** u SVG-u (isti GeoJSON, pojednostavljen, bez Leaflet-a, bez interakcije), obojena po CO₂ po stanovniku (paleta mape iz D1).
- **Animacija mape:**
  - države se boje **jedna po jedna**, od zapada ka istoku (po geografskoj dužini centra), oko 60 ms razmaka, svaka prelaz od ~0,4 s iz sive (`#243041`), ukupno oko 2,5 s;
  - **Crna Gora je posljednja.** Oboji se svojom bojom, preko nje **jednom prođe odsjaj s lijeva na desno** (bijeli prozirni gradijent, kos, ~1 s, ograničen na oblik Crne Gore preko `clipPath`), a zatim oko nje ostane blag sjaj u njenoj boji. **Bez kruga, bez pulsiranja, bez natpisa;**
  - samo CSS/SVG animacija, bez dodatnih biblioteka. Uz `prefers-reduced-motion: reduce` mapa se odmah prikaže obojena, bez animacije;
  - **početna ne smije čekati backend** (na besplatnom planu spava 30–60 s). Naslov, dugmad i siva mapa se prikažu odmah, a bojenje krene kad stignu podaci. Ako podaci ne stignu, ostaje siva mapa bez greške na ekranu.
- **Ispod:** tri kartice-ulaza: **Mapa Evrope** („Uporedi 40 država, pogledaj trend i Put do 2030."), **Moj dan** („Struja i vazduh u tvom gradu, sat po sat."), **Pogodi državu** („Nova zagonetka svakog dana, šest pokušaja."). Ako zagonetka još nije gotova, kartica vodi na postojeću stranicu.
- Bez sekcije sa „prugama" (odloženo).

---

## D6 – Provjera i kraj

- Svaki korak provjeri u **tamnoj i svijetloj temi**, na **desktopu i širini telefona (375 px)**, i u konzoli (bez grešaka). Ako nešto u svijetloj temi ne izgleda dobro, popravi i upiši odluku.
- Pokreni postojeće testove i dodaj testove gdje ima smisla (npr. prag ±10 %, preusmjeravanje starih linkova).
- **Push i provjeru na hostingu radi tek kad korisnik kaže.**
- Na kraju: kratak izvještaj šta je urađeno po koracima, šta je odstupilo od ovog dokumenta i zašto, i pitanja za odbranu (npr. zašto plavo-crvena mapa i provjera za daltoniste, zašto tirkizna samo za interfejs, `prefers-reduced-motion`, zašto početna ne čeka API, Leaflet renderer padding).
