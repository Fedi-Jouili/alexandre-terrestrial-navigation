"""Reproduit l'AttributeError « cible_du_clic » : un serveur Streamlit démarré avant la modification d'un module.

    python repro_stale_run.py            # application d'origine : l'erreur apparaît
    python repro_stale_run.py corrige    # application avec dashboard/rechargement.py : plus d'erreur

Deux serveurs sur une copie minimale hors projet : surveillance des fichiers « none » (comme le conteneur Docker) et
« auto » (valeur par défaut d'une instance locale). On charge la page, on modifie cartes.py (ajout de cible_du_clic) et
la page (appel de cette fonction), puis on recharge la page dans une nouvelle session de navigateur.
"""
import asyncio
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, r"C:\Users\MSI\Desktop\RO\Cartographie_Revision\scripts")
from drv import Session  # noqa: E402

REPRO = Path(__file__).with_name("repro_stale")
PY = r"C:\Users\MSI\Desktop\RO\.venv\Scripts\python.exe"
SERVEURS = {"none": 8611, "auto": 8612}
PAGE_V1 = ('import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n'
           'import streamlit as st\nfrom dashboard.components import cartes as C\nst.title("Cartographie (reproduction)")\n'
           'st.write("PAGE VERSION 1 :", C.legende())\n')


def preparer(corrige: bool):
    d = REPRO / "dashboard"
    (d / "components/cartes.py").write_text('def legende():\n    return "version 1 de cartes.py"\n', encoding="utf-8")
    (d / "pages/p18.py").write_text(PAGE_V1, encoding="utf-8")
    app = ('import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n'
           'import streamlit as st\n'
           + ('from dashboard import rechargement\nrechargement.verifier()\n' if corrige else '')
           + 'nav = st.navigation([st.Page("pages/p18.py", title="Carte", url_path="cartographie")])\n'
           + ('try:\n    nav.run()\nfinally:\n    rechargement.enregistrer()\n' if corrige else 'nav.run()\n'))
    (d / "app.py").write_text(app, encoding="utf-8")
    r = d / "rechargement.py"
    if corrige:
        r.write_text(Path(r"C:\Users\MSI\Desktop\RO\dashboard\rechargement.py").read_text(encoding="utf-8"), encoding="utf-8")
    elif r.exists():
        r.unlink()


def attendre(port):
    for _ in range(120):
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=2).status == 200:
                return
        except Exception:
            time.sleep(0.5)
    raise SystemExit(f"serveur {port} injoignable")


async def lire(port):
    async with Session(f"http://127.0.0.1:{port}", 1280, 800) as s:
        await s.goto("cartographie")
        inv = await s.inventory()
        txt = await s.text()
        return {"exceptions": [e[:200] for e in inv["exceptions"]], "texte": txt[:200]}


def main():
    corrige = len(sys.argv) > 1 and sys.argv[1] == "corrige"
    preparer(corrige)
    procs = {}
    for w, port in SERVEURS.items():
        procs[w] = subprocess.Popen([PY, "-m", "streamlit", "run", str(REPRO / "dashboard/app.py"), "--server.port", str(port),
                                     "--server.address", "127.0.0.1", "--server.headless", "true",
                                     "--server.fileWatcherType", w, "--server.runOnSave", "false",
                                     "--browser.gatherUsageStats", "false"],
                                    cwd=str(REPRO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = {"corrige": corrige, "pids": {w: p.pid for w, p in procs.items()}}
    try:
        for port in SERVEURS.values():
            attendre(port)
        out["avant_modification"] = {w: asyncio.run(lire(p)) for w, p in SERVEURS.items()}
        # modification du module, puis de la page (comme le 17/12 : cartes.py à 17 h 24, p18 à 17 h 34)
        (REPRO / "dashboard/components/cartes.py").write_text(
            'def legende():\n    return "version 2 de cartes.py"\n\n\ndef cible_du_clic(points):\n    return "cible"\n',
            encoding="utf-8")
        time.sleep(3)
        (REPRO / "dashboard/pages/p18.py").write_text(PAGE_V1.replace(
            'st.write("PAGE VERSION 1 :", C.legende())',
            'st.write("PAGE VERSION 2 :", C.legende())\ncible = C.cible_du_clic([])\nst.write("cible :", cible)'),
            encoding="utf-8")
        time.sleep(3)
        out["apres_modification"] = {w: asyncio.run(lire(p)) for w, p in SERVEURS.items()}
    finally:
        for pr in procs.values():
            pr.terminate()
            pr.wait(timeout=20)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
