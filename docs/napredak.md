# Napredak

| Funkcionalnost | Status | Napomena |
|---|---|---|
| Postavljanje projekta (korak 0) | urađeno | backend kostur, Vite+React, `pokreni.py`, README |
| Provjera ENTSO-E (korak 1) | urađeno | ME, RS i DE: proizvodnja, potrošnja i prognoze stižu |
| Interaktivna mapa (godišnji režim) | nije urađeno | |
| Panel države i poređenje država | nije urađeno | |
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
| „Put do 2030" | nije urađeno | |
| „Vremenska mašina" | nije urađeno | |
| Hosting (demo link) | nije urađeno | |

## Tim mora dopuniti

- Ciljevi OIE za 2030. iz Odluke Ministarskog savjeta Energetske zajednice 2022/02/MC-EnC (Aneks I, dio A) za: Albaniju, BiH, Kosovo, Moldaviju, Gruziju (`data/ciljevi.csv`).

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
