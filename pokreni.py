"""Lokalno pokreće backend (FastAPI, port 8000) i frontend (Vite, port 5173) jednom komandom.

Upotreba (iz korijena repozitorijuma, sa aktiviranim .venv):
    python pokreni.py
Zaustavljanje: Ctrl+C
"""
import os
import re
import shutil
import subprocess
import sys
import time
from importlib import metadata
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


def u_venv() -> bool:
    return sys.prefix != sys.base_prefix


def provjeri_python_pakete() -> None:
    """Ako nedostaju paketi iz backend/requirements.txt, ispiši jasno šta treba uraditi (umjesto da se
    backend samo ugasi sa greškom „No module named uvicorn")."""
    nedostaju = []
    for red in (BACKEND / "requirements.txt").read_text(encoding="utf-8").splitlines():
        red = red.split("#")[0].strip()
        if not red:
            continue
        naziv = re.split(r"[\[<>=!~; ]", red, maxsplit=1)[0]
        try:
            metadata.version(naziv)
        except metadata.PackageNotFoundError:
            nedostaju.append(naziv)
    if not nedostaju:
        return
    print(f"\nNedostaju Python paketi: {', '.join(nedostaju)}\n")
    if not u_venv() and (KORIJEN / ".venv").exists():
        print("Virtuelno okruženje (.venv) postoji, ali nije aktivirano. Aktiviraj ga pa pokreni ponovo:")
        print(r"    .venv\Scripts\Activate.ps1")
        print("    python pokreni.py\n")
    elif not u_venv():
        print("Napravi virtuelno okruženje, aktiviraj ga i instaliraj pakete:")
        print("    python -m venv .venv")
        print(r"    .venv\Scripts\Activate.ps1")
        print(r"    pip install -r backend\requirements.txt")
    else:
        print("Okruženje je aktivno, ali paketi nisu instalirani (ili je requirements.txt dopunjen). Pokreni:")
        print(r"    pip install -r backend\requirements.txt")
    sys.exit(1)


def main() -> None:
    provjeri_python_pakete()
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
        for naziv, p in zip(("Backend", "Frontend"), procesi):
            if p.poll() is not None:
                print(f"\n{naziv} se ugasio (kod {p.returncode}). Grešku vidiš iznad; zaustavljam i drugi dio.")
    except KeyboardInterrupt:
        pass
    finally:
        for p in procesi:
            if p.poll() is None:
                p.terminate()
        print("Zaustavljeno.")


if __name__ == "__main__":
    main()
