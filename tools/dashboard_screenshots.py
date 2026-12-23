"""Captures d'écran du dashboard, pour la vérification visuelle (dashboard/screenshots/).

Le navigateur (Microsoft Edge ou Google Chrome, sans fenêtre) est piloté par le protocole DevTools avec le client
websocket de tornado, déjà installé avec Streamlit : aucune dépendance nouvelle. Pour chaque page, l'outil attend
que Streamlit ait réellement fini d'exécuter le script (état « notRunning », plus de squelette de chargement,
titre affiché, chaque graphique Plotly dessiné, hauteur stable), agrandit la fenêtre à la hauteur du contenu,
puis capture la page entière. Une capture prise avant la fin du rendu (squelette gris) est refusée : l'outil
signale l'échec au lieu d'écrire une image trompeuse.

    python tools/dashboard_screenshots.py                       (les 19 pages, mode Présentation)
    python tools/dashboard_screenshots.py --pages laboratoire,e2 --mode Exploration
    python tools/dashboard_screenshots.py --url http://127.0.0.1:8501 --largeur 1440
    python tools/dashboard_screenshots.py --pages cartographie --query reseau=NET-DYN --onglet "Avant / après" --suffixe _neo4j_avant

Le dashboard doit déjà tourner (streamlit run dashboard/app.py, ou docker compose up -d).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from tornado.websocket import websocket_connect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dashboard" / "screenshots"

PAGES = [("01", "accueil"), ("02", "contexte"), ("02b", "atlas"), ("03", "donnees"), ("04", "neo4j"), ("05", "modele"),
         ("06", "laboratoire"), ("07", "e1"), ("08", "e2"), ("09", "incertitude"), ("10", "testabilite"),
         ("11", "conclusions"), ("13", "armee"), ("14", "episodes"), ("15", "logistique"), ("16", "decision"), ("17", "couplage"), ("18", "cartographie"),
         ("19", "alexandre"), ("20", "validation-civile"), ("21", "ordre-conquetes")]

BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome"]

STATE_JS = """(() => {
  const app = document.querySelector('[data-testid="stApp"]');
  if (!app) return JSON.stringify({app: false});
  const plots = document.querySelectorAll('.js-plotly-plot').length;
  // un graphique Plotly dessiné contient plusieurs .main-svg : on compte les graphiques, pas les calques
  const drawn = [...document.querySelectorAll('.js-plotly-plot')].filter(p => p.querySelector('.main-svg')).length;
  const h1 = document.querySelector('[data-testid="stMain"] h1, section.main h1, h1');
  const cands = [document.querySelector('[data-testid="stMain"]'),
                 document.querySelector('[data-testid="stAppViewContainer"]'), document.scrollingElement];
  let height = 0; for (const c of cands) if (c) height = Math.max(height, c.scrollHeight);
  const status = document.querySelector('[data-testid="stStatusWidget"]');
  return JSON.stringify({
    app: true,
    script: app.getAttribute('data-test-script-state'),
    connection: app.getAttribute('data-test-connection-state'),
    running: status ? status.innerText.trim() : '',
    skeleton: document.querySelectorAll('[data-testid="stSkeleton"]').length,
    title: h1 ? h1.innerText.trim() : null,
    plots: plots, drawn: drawn,
    exceptions: document.querySelectorAll('[data-testid="stException"]').length,
    page_absente: [...document.querySelectorAll('[role="dialog"]')].filter(d => d.innerText.includes('Page not found')).length,
    errors: [...document.querySelectorAll('[data-testid="stAlertContentError"]')].map(e => e.innerText.trim()),
    height: height});
})()"""

CLICK_MODE_JS = """((label) => {
  const opts = [...document.querySelectorAll('[data-testid="stSidebar"] label')];
  const target = opts.find(l => l.innerText.trim() === label);
  if (!target) return false;
  target.click(); return true;
})"""


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def find_browser(explicit: str | None) -> str:
    for cand in ([explicit] if explicit else []) + BROWSERS:
        if cand and Path(cand).exists():
            return cand
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("Aucun navigateur Edge/Chrome trouvé : préciser --navigateur.")


class CDP:
    """Client minimal du protocole DevTools (requêtes numérotées, événements ignorés)."""

    def __init__(self, ws):
        self.ws, self.n = ws, 0

    async def call(self, method: str, **params):
        self.n += 1
        mid = self.n
        await self.ws.write_message(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            raw = await self.ws.read_message()
            if raw is None:
                raise RuntimeError("connexion DevTools fermée")
            msg = json.loads(raw)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method} : {msg['error']}")
                return msg.get("result", {})

    async def js(self, expr: str):
        res = await self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in res:
            raise RuntimeError(f"erreur JavaScript : {res['exceptionDetails'].get('text')}")
        return res["result"].get("value")

    async def state(self) -> dict:
        return json.loads(await self.js(STATE_JS))


async def wait_rendered(cdp: CDP, timeout: float, settle: float = 1.5) -> dict:
    """Attend la fin de l'exécution Streamlit et un rendu stable ; lève TimeoutError sinon."""
    t0, last, stable_since = time.monotonic(), None, None
    while time.monotonic() - t0 < timeout:
        st = await cdp.state()
        ready = (st.get("app") and st.get("title") and st.get("skeleton", 1) == 0
                 and (st.get("script") in (None, "notRunning")) and not st.get("running")
                 and st.get("plots") == st.get("drawn"))
        key = (st.get("plots"), st.get("drawn"), st.get("height"), st.get("title"))
        if ready and key == last:
            stable_since = stable_since or time.monotonic()
            if time.monotonic() - stable_since >= settle:
                return st
        else:
            stable_since = None
        last = key
        await asyncio.sleep(0.5)
    raise TimeoutError(f"rendu non terminé après {timeout:.0f} s (dernier état : {last})")


CLICK_TAB_JS = """((label) => {
  const tabs = [...document.querySelectorAll('[data-testid="stMain"] [role="tab"]')];
  const t = tabs.find(x => x.innerText.trim().startsWith(label));
  if (!t) return false;
  t.click(); return true;
})"""


async def capture(cdp: CDP, url: str, out: Path, width: int, mode: str, timeout: float, max_h: int,
                  onglet: str = "") -> dict:
    await cdp.call("Emulation.setDeviceMetricsOverride", width=width, height=1000, deviceScaleFactor=1,
                   mobile=False)
    await cdp.call("Page.navigate", url=url)
    await asyncio.sleep(1.0)
    st = await wait_rendered(cdp, timeout)
    if mode != "Présentation":
        if not await cdp.js(f"({CLICK_MODE_JS})({json.dumps(mode)})"):
            raise RuntimeError(f"bouton de mode « {mode} » introuvable")
        await asyncio.sleep(1.0)
        st = await wait_rendered(cdp, timeout)
    if onglet:                       # page à onglets (st.tabs) : activer l'onglet demandé avant la capture
        if not await cdp.js(f"({CLICK_TAB_JS})({json.dumps(onglet)})"):
            raise RuntimeError(f"onglet « {onglet} » introuvable")
        await asyncio.sleep(1.5)
        st = await wait_rendered(cdp, timeout)
    # Agrandir la fenêtre à la hauteur du contenu (le défilement de Streamlit est interne au conteneur).
    for _ in range(3):
        h = min(int(st["height"]) + 40, max_h)
        await cdp.call("Emulation.setDeviceMetricsOverride", width=width, height=h, deviceScaleFactor=1,
                       mobile=False)
        await asyncio.sleep(1.5)
        st = await wait_rendered(cdp, timeout, settle=1.0)
        if int(st["height"]) + 40 <= h or h == max_h:
            break
    shot = await cdp.call("Page.captureScreenshot", format="png")
    out.write_bytes(base64.b64decode(shot["data"]))
    return {**st, "fichier": out.relative_to(ROOT).as_posix() if out.is_relative_to(ROOT) else str(out),
            "largeur": width, "hauteur_capture": h}


async def main_async(args) -> int:
    browser = find_browser(args.navigateur)
    port = free_port()
    profile = Path(tempfile.mkdtemp(prefix="ro_dashboard_edge_"))
    proc = subprocess.Popen([browser, "--headless=new", f"--remote-debugging-port={port}",
                             f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
                             "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                             "--force-color-profile=srgb", f"--window-size={args.largeur},1000", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    report, failures = [], 0
    out_dir = Path(args.dossier).resolve()
    try:
        targets = None
        for _ in range(60):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as r:
                    targets = [t for t in json.load(r) if t.get("type") == "page"
                               and not t.get("url", "").startswith(("edge://", "chrome://"))]
                if targets:
                    break
            except OSError:
                pass
            await asyncio.sleep(0.5)
        if not targets:
            raise SystemExit("Le navigateur n'a pas ouvert de page DevTools.")
        ws = await websocket_connect(targets[0]["webSocketDebuggerUrl"], max_message_size=512 * 1024 * 1024)
        cdp = CDP(ws)
        await cdp.call("Page.enable")
        await cdp.call("Runtime.enable")
        out_dir.mkdir(parents=True, exist_ok=True)
        # Préchauffage : juste après un démarrage, une page demandée directement par son URL peut afficher
        # « Page not found » tant que la navigation n'a pas été exécutée une première fois.
        await cdp.call("Page.navigate", url=args.url.rstrip("/") + "/")
        await asyncio.sleep(1.0)
        await wait_rendered(cdp, args.delai)
        wanted = set(args.pages.split(",")) if args.pages else None
        suffix = "" if args.mode == "Présentation" else "_" + args.mode.lower()
        for num, slug in PAGES:
            if wanted and slug not in wanted:
                continue
            out = out_dir / f"{num}_{slug}{suffix}{args.suffixe}.png"
            try:
                # La page par défaut (Accueil) est servie à la racine : Streamlit ignore son url_path.
                path = "" if slug == PAGES[0][1] else slug
                info = await capture(cdp, f"{args.url.rstrip('/')}/{path}" + (f"?{args.query}" if args.query else ""),
                                     out, args.largeur, args.mode,
                                     args.delai, args.hauteur_max, onglet=args.onglet)
                flag = "ERREUR AFFICHÉE" if info["exceptions"] or info["page_absente"] or info["errors"] else "ok"
                failures += int(flag != "ok")
                print(f"{slug:12s} {flag:16s} {info['hauteur_capture']:6d} px  graphiques {info['drawn']}/"
                      f"{info['plots']}  « {info['title']} »")
                report.append(info)
            except Exception as exc:  # noqa: BLE001 - chaque page est signalée, aucune image partielle écrite
                failures += 1
                print(f"{slug:12s} ÉCHEC : {exc}")
                report.append({"page": slug, "echec": str(exc)})
        try:                                # fermeture propre du navigateur (le lanceur d'Edge se relance lui-même)
            await asyncio.wait_for(cdp.call("Browser.close"), timeout=5)
        except Exception:  # noqa: BLE001 - la connexion se ferme avec le navigateur
            pass
        ws.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        if sys.platform == "win32":     # attendre la fin des processus du profil temporaire, puis forcer s'il le faut
            for attempt in range(12):
                stop = "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" \
                    if attempt == 11 else "Measure-Object | ForEach-Object { $_.Count }"
                r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                    "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe' OR Name='chrome.exe'\" | "
                                    f"Where-Object {{ $_.CommandLine -like '*{profile.name}*' }} | {stop}"],
                                   capture_output=True, text=True)
                if attempt < 11 and r.stdout.strip() in ("", "0"):
                    break
                time.sleep(1.0)
        shutil.rmtree(profile, ignore_errors=True)
    (out_dir / f"captures{suffix}{args.suffixe}.json").write_text(
        json.dumps({"date": time.strftime("%Y-%m-%dT%H:%M:%S"), "url": args.url, "mode": args.mode,
                    "navigateur": Path(browser).name, "pages": report}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return 1 if failures else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="http://127.0.0.1:8501")
    p.add_argument("--pages", help="slugs séparés par des virgules (défaut : toutes)")
    p.add_argument("--mode", default="Présentation", choices=["Présentation", "Exploration"])
    p.add_argument("--largeur", type=int, default=1600)
    p.add_argument("--hauteur-max", dest="hauteur_max", type=int, default=16000)
    p.add_argument("--delai", type=float, default=90.0, help="attente maximale du rendu, en secondes")
    p.add_argument("--navigateur", help="chemin d'un exécutable Edge/Chrome")
    p.add_argument("--dossier", default=str(OUT), help="dossier des captures (défaut : dashboard/screenshots)")
    p.add_argument("--query", default="", help="paramètres d'URL de la page (ex. reseau=NET-DYN&mois=1)")
    p.add_argument("--suffixe", default="", help="suffixe du nom de fichier (ex. _avant)")
    p.add_argument("--onglet", default="", help="onglet à activer avant la capture (début de son libellé)")
    return asyncio.run(main_async(p.parse_args()))


if __name__ == "__main__":
    sys.exit(main())
