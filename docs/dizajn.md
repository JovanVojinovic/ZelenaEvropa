# Zelena Evropa – pravila dizajna

Važi za sve stranice, sadašnje i buduće. Referenca za raspored i stil: `docs/dizajn/prototip.html` (prototip sa **probnim podacima**; iz njega se uzima samo izgled, nikad podaci).

## Utisak

Uredno, moderno, prozračno. Ozbiljna informativna platforma, ne „eko" plakat. **Ne previše zeleno**: zelena je akcenat, ne pozadina svega.

## Šta preuzimamo iz prototipa

- Gornja traka: logo lijevo; meni u sredini kao „pilule" (Mapa, Moj dan, Vijesti, Zagonetka, Lekcije, Kviz), aktivna stavka sa blagom pozadinom; desno dugme za temu (svijetla/tamna) i „Prijava". Traka ostaje gore pri skrolovanju, sa blagim zamućenjem pozadine.
- Naslovi sekcija: mali natpis velikim slovima iznad (npr. „INTERAKTIVNA MAPA", „MOJ DAN"), ispod veliki naslov.
- Kartice sa zaobljenim uglovima, tankom ivicom i mekom sjenkom; unutrašnje „podkartice" sa blažom pozadinom (npr. „vs. prosjek EU", „rang").
- Segmentni prekidači kao pilule (Godišnje / Sada, filteri vijesti).
- Mapa lijevo, panel države desno; ispod „Moj dan" kao tri kartice u redu (Struja, Tvoja utičnica, Vazduh).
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
- Države bez podatka: neutralno siva sa isprekidanom ivicom i tekstom „nema podatka".
- Kontrast teksta dovoljan u obje teme (WCAG AA).

## Tamna tema

- Dugme za temu u gornjoj traci (ikonica sunce/mjesec).
- Na prvom otvaranju prati podešavanje sistema (`prefers-color-scheme`); izbor korisnika se pamti u `localStorage` (čitanje i upis u `try/catch`).
- Mapa, grafici (Chart.js), tooltipovi, padajući meniji i Leaflet kontrole moraju izgledati dobro u obje teme: boje grafika i mreže čitaju se iz CSS promjenljivih i mijenjaju pri promjeni teme.
- Bez bljeska svijetle teme pri učitavanju (tema se postavlja prije prvog prikaza).

## Oblik i raspored

- Zaobljenja: kartice 16 px, dugmad i polja 12 px, pilule i oznake potpuno zaobljene.
- Razmaci po skali 4/8/12/16/24/32/48 px; dosta praznog prostora između sekcija.
- Maksimalna širina sadržaja ~1200 px, centrirano.
- Sjenke meke i slabe u svijetloj temi; u tamnoj umjesto sjenki ivice.

## Tipografija

- Jedan moderan font za cijelu aplikaciju, preko npm paketa `@fontsource/...` (bez učitavanja sa tuđih servera). Ako je font iz prototipa dostupan kao `@fontsource` paket, koristi njega, inače **Inter**.
- Veliki naslovi krupno i podebljano; ključne brojke (npr. „44,0 %") još krupnije.
- Brojevi u našem formatu: decimalni zarez, razmak prije `%` i jedinica (`44,0 %`, `420 g CO₂/kWh`). Brojke u kolonama poravnate (`font-variant-numeric: tabular-nums`).

## Animacije (male i diskretne)

- Kartice i sekcije se pri prvom pojavljivanju na ekranu blago pojave i podignu (fade + ~8 px), jedna za drugom sa malim kašnjenjem.
- Ključne brojke „odbroje" do vrijednosti (~600 ms) kad se panel otvori ili promijeni država.
- Trake napretka („Put do 2030", utičnica) i stubići (zeleni sati) se „napune" od nule.
- Grafici koriste ugrađene animacije Chart.js-a.
- Panel države: pri promjeni države sadržaj se blago zamijeni (fade), bez skakanja rasporeda.
- Hover: kartica se blago podigne, a dugme ili stavka menija promijeni pozadinu. Država na mapi se pri prelasku istakne (deblja ivica).
- Učitavanje: „skeleton" sive trake umjesto praznog prostora ili okretnog kruga.
- Trajanje 150–400 ms, `ease-out`. Bez animacija koje se stalno ponavljaju.
- Poštovati `prefers-reduced-motion`: tada bez pokreta, samo trenutne promjene.
- Bez velikih biblioteka za animacije: CSS prelazi i `IntersectionObserver` su dovoljni.

## Ikonice

Jedan set linijskih ikonica (`lucide-react`), iste debljine svuda. Bez emodžija u interfejsu.

## Telefon

- Ispod ~900 px: panel države ide ispod mape; kartice „Moj dan" jedna ispod druge.
- Ispod ~640 px: meni u „hamburger" dugme; naslovi manji; dugmad dovoljno velika za prst.
- Mapa ne smije „hvatati" skrolovanje stranice na telefonu (zumiranje samo dugmadima ili sa dva prsta).

## Prazna i greška stanja

- Svaki blok ima izgled za: učitavanje (skeleton), nema podatka (kratka poruka zašto) i grešku („Podaci trenutno nisu dostupni", uz vrijeme posljednjeg ažuriranja ako postoji).
- Poruka „Server se pokreće…" u istom stilu kao ostatak.

## Provjera

Posle svake veće promjene izgleda pogledaj stranicu u **obje teme** i na **uskom ekranu** (širina telefona).
