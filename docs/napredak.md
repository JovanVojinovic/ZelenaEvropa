# Napredak

| Funkcionalnost | Status | Napomena |
|---|---|---|
| Postavljanje projekta (korak 0) | urađeno | backend kostur, Vite+React, `pokreni.py`, README |
| Provjera ENTSO-E (korak 1) | nije urađeno | |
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
