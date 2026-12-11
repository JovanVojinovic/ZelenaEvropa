# Zelena Evropa

Interaktivna platforma o Zelenoj agendi sa podacima uživo (timski projekat, predmet Savremene tehnologije, UDG).

Specifikacija: [`docs/specifikacija.md`](docs/specifikacija.md) · Napredak: [`docs/napredak.md`](docs/napredak.md)

## Demo (probni deploy)

- Aplikacija: https://zelena-evropa.onrender.com
- Backend API: https://zelena-evropa-api.onrender.com (provjera: `/health`, dokumentacija: `/docs`)

Backend je na plaćenom Render planu (Starter): radi stalno, ne gasi se, pa se podaci uživo osvježavaju svaki sat i kad niko ne otvara stranicu.

## Šta treba instalirati (Windows)

- [Python 3.11+](https://www.python.org/downloads/) (pri instalaciji štikliraj „Add Python to PATH")
- [Node.js LTS](https://nodejs.org) (sadrži `npm`)
- [Git](https://git-scm.com)

## Pokretanje prvi put (PowerShell)

```powershell
git clone https://github.com/JovanVojinovic/ZelenaEvropa.git
cd ZelenaEvropa

# 1. Podešavanja: kopiraj primjer i upiši prave vrijednosti (ENTSOE_TOKEN...)
Copy-Item .env.example .env
notepad .env

# 2. Python okruženje i paketi
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# 3. Frontend paketi
cd frontend
npm install
cd ..

# 4. Godišnji podaci u bazu (OWID, World Bank, Eurostat; traje ~1 minut)
cd backend
python skripte\uvoz_godisnjih.py
cd ..
```

Uvoz godišnjih podataka ponovi kad želiš svježe podatke (izvori se ažuriraju nekoliko puta godišnje).
Za Neon bazu se `DATABASE_URL` ne mijenja: pokreni istu skriptu sa `--neon` (`python skripte\uvoz_godisnjih.py --neon`), a ona sama uzme `NEON_DATABASE_URL_DIRECT` iz `.env` (vidi „Hosting" ispod).

Dnevni ritam vazduha za gradove sa stanicom (Crna Gora, iz satnih EEA podataka) se uvozi posebnom skriptom; treba joj `pyarrow`, koji je samo u `requirements-skripte.txt` (ne ide na Render):

```powershell
cd backend
pip install -r requirements-skripte.txt
python skripte\uvoz_ritma_vazduha.py          # lokalna baza
python skripte\uvoz_ritma_vazduha.py --neon   # Neon
```

Za mjerenja stanica u „Moj dan" u `.env` treba `WAQI_TOKEN` (besplatan, aqicn.org/data-platform/token); bez njega se prikazuje samo model.

Lokalna baza je uvijek `zelena_evropa.db` u korijenu projekta. Relativna putanja iz `.env` (`sqlite:///./zelena_evropa.db`) računa se od korijena, a ne od foldera iz kog se pokreće komanda, pa `pokreni.py`, uvoz i skripte koriste istu bazu bez obzira da li ih pokrećeš iz korijena ili iz `backend\`.

Ako PowerShell ne dozvoljava aktivaciju (`Activate.ps1 cannot be loaded`), jednom pokreni:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

Ako `python pokreni.py` ispiše **„Nedostaju Python paketi"**:
- `.venv` nije aktiviran (na početku reda u terminalu nema `(.venv)`): pokreni `.venv\Scripts\Activate.ps1`, pa ponovo `python pokreni.py`;
- `.venv` je aktiviran, ali paketi nisu instalirani ili je neko dopunio `backend\requirements.txt` (npr. posle `git pull`): pokreni `pip install -r backend\requirements.txt`.

## Svakodnevno pokretanje

```powershell
.venv\Scripts\Activate.ps1
python pokreni.py
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000 (provjera: http://localhost:8000/health)
- API dokumentacija: http://localhost:8000/docs

## Testovi

```powershell
cd backend
python -m pytest
```

Frontend (pravila u `frontend/src/formati.js`, npr. prag „blizu prosjeka EU"; ugrađeni `node --test`, bez dodatnih biblioteka):

```powershell
cd frontend
npm test
```

## Probne skripte

```powershell
cd backend
python skripte\test_entsoe.py       # šta stiže sa ENTSO-E za Crnu Goru, Srbiju i Njemačku
python skripte\pripremi_granice.py  # ponovo pravi frontend/public/granice_evrope.geojson (rijetko treba)
python skripte\provjeri_boje.py     # kontrast (WCAG) i razlikovanje boja za daltoniste, iz frontend/src/index.css
```

## Hosting (Render + Neon)

Probni deploy radi od 7. 12. 2026: frontend https://zelena-evropa.onrender.com, backend https://zelena-evropa-api.onrender.com (Render, Frankfurt; backend od 11. 12. 2026 na plaćenom planu Starter, frontend besplatni Static Site). Oba servisa se automatski ponovo deploy-uju posle svakog push-a na `main`.

- Baza: **Neon** Postgres. Backend koristi pooled adresu, a uvoz direktnu.
- Backend i frontend: **Render**, opisani u `render.yaml` (Blueprint, region Frankfurt).

Godišnji podaci u Neon (sa računara tima, `.env` mora imati `NEON_DATABASE_URL_DIRECT`):

```powershell
cd backend
python skripte\uvoz_godisnjih.py --neon
```

Podaci uživo u Neon (prvo punjenje, sa računara tima). Prvih 7 dana unazad se prenesu iz lokalne baze (lokalni backend mora prethodno da ih preuzme, tj. da je `python pokreni.py` radio). Skripta pravi i tabele, proširuje kolone i upisuje ručne tabele iz `data/`; može se pokrenuti više puta:

```powershell
cd backend
python skripte\prenesi_zive_na_neon.py
```

Posle toga server na Renderu sam dopunjava sate koji fale: APScheduler u backendu svakog sata u hh:20 (struja, vazduh), struja još jednom u hh:50 ako osvježavanje u hh:20 nije uspjelo, vijesti na 3 sata, i kad stigne zahtjev, a podaci su stariji od 1 sata. Spoljni okidač nije potreban.

Slike za vijesti koje su u bazi od ranije (jednom, **posle** deploy-a koji je uveo slike; nove vijesti dobijaju sliku same). Skripta doda kolonu `vijesti.slika_url` ako je nema, upiše ručne tabele iz `data/` i za svaku vijest bez slike potraži sliku u RSS-u ili `og:image` na stranici članka. Traje oko pola minuta i može se pokrenuti više puta:

```powershell
cd backend
python skripte\dopuni_slike_vijesti.py --neon   # Neon
python skripte\dopuni_slike_vijesti.py          # lokalna baza
```

Promjenljive na Render-u:

| Servis | Promjenljiva | Vrijednost |
|---|---|---|
| `zelena-evropa-api` | `DATABASE_URL` | Neon **pooled** adresa (host sa `-pooler`) |
| `zelena-evropa-api` | `ENTSOE_TOKEN` | ENTSO-E token |
| `zelena-evropa-api` | `FRONTEND_URL` | adresa frontenda, npr. `https://zelena-evropa.onrender.com` (bez `/` na kraju) |
| `zelena-evropa-api` | `OSVJEZI_KLJUC` | Render ga sam generiše (ključ za `POST /api/osvjezi`) |
| `zelena-evropa` | `VITE_API_URL` | adresa backenda, npr. `https://zelena-evropa-api.onrender.com` (bez `/` na kraju) |

`VITE_API_URL` se ugrađuje u frontend pri build-u. Posle svake promjene te vrijednosti frontend treba ponovo deploy-ovati.

Backend je na plaćenom planu (Starter, 0,5 CPU, 512 MB), jer se besplatni gasi posle 15 minuta bez posjeta: tada raspored osvježavanja ne radi, podaci uživo zastare, a prvo učitavanje traje do jednog minuta. Frontend ostaje besplatni Static Site.

## Struktura

```
backend/   FastAPI aplikacija (app/), skripte/, testovi/
frontend/  Vite + React
data/      ručne tabele (CSV) sa izvorima; data/raw/ se ne šalje na GitHub
docs/      specifikacija i napredak
```
