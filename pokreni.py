"""Lokalno pokreće backend (FastAPI, port 8000) i frontend (Vite, port 5173) jednom komandom.

Upotreba (iz korijena repozitorijuma, sa aktiviranim .venv):
    python pokreni.py
Zaustavljanje: Ctrl+C
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

KORIJEN = Path(__file__).resolve().parent
BACKEND = KORIJEN / "backend"
FRONTEND = KORIJEN / "frontend"


def nadji_npm() -> str:
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if npm:
        return npm
    # Na Windows-u Node je često instaliran, ali nije na PATH-u
    moguca = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs" / "npm.cmd"
    if moguca.exists():
        return str(moguca)
    sys.exit("Nije pronađen npm. Instaliraj Node.js (https://nodejs.org) pa pokušaj ponovo.")


def main() -> None:
    npm = nadji_npm()
    okruzenje = os.environ.copy()
    # npm.cmd poziva node, pa folder sa Node-om mora biti na PATH-u
    okruzenje["PATH"] = str(Path(npm).parent) + os.pathsep + okruzenje.get("PATH", "")

    if not (FRONTEND / "node_modules").exists():
        print("Instaliram frontend pakete (samo prvi put)...")
        subprocess.run([npm, "install"], cwd=FRONTEND, env=okruzenje, check=True)

    procesi = [
        subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--port", "8000"],
            cwd=BACKEND,
        ),
        subprocess.Popen([npm, "run", "dev"], cwd=FRONTEND, env=okruzenje),
    ]
    print("\nBackend:  http://localhost:8000  (API dokumentacija: http://localhost:8000/docs)")
    print("Frontend: http://localhost:5173")
    print("Zaustavljanje: Ctrl+C\n")

    try:
        while all(p.poll() is None for p in procesi):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        for p in procesi:
            if p.poll() is None:
                p.terminate()
        print("Zaustavljeno.")


if __name__ == "__main__":
    main()
