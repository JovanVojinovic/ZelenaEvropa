# Zelena Evropa

Interaktivna platforma o Zelenoj agendi sa podacima uživo (timski projekat, predmet Savremene tehnologije, UDG).

Specifikacija: [`docs/specifikacija.md`](docs/specifikacija.md) · Napredak: [`docs/napredak.md`](docs/napredak.md)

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
Za Neon bazu: u `.env` privremeno upiši Neon `DATABASE_URL` i pokreni istu skriptu.

Ako PowerShell ne dozvoljava aktivaciju (`Activate.ps1 cannot be loaded`), jednom pokreni:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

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

## Probne skripte

```powershell
cd backend
python skripte\test_entsoe.py       # šta stiže sa ENTSO-E za Crnu Goru, Srbiju i Njemačku
python skripte\pripremi_granice.py  # ponovo pravi frontend/public/granice_evrope.geojson (rijetko treba)
```

## Struktura

```
backend/   FastAPI aplikacija (app/), skripte/, testovi/
frontend/  Vite + React
data/      ručne tabele (CSV) sa izvorima; data/raw/ se ne šalje na GitHub
docs/      specifikacija i napredak
```
