"""Pilote de navigateur pour l'évaluation (Edge sans fenêtre, protocole DevTools) : vraies interactions souris/clavier.

Aucune modification du projet : ce module vit dans le dossier temporaire et n'écrit que dans suivi/Dashboard_Evaluation/.
"""
from __future__ import annotations

import asyncio
import base64
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\Users\MSI\Desktop\RO")
sys.path.insert(0, str(ROOT))
from tools.dashboard_screenshots import CDP, wait_rendered, find_browser, free_port  # noqa: E402
from tornado.websocket import websocket_connect  # noqa: E402

EVAL = ROOT / "suivi/Dashboard_Evaluation"
SHOTS = EVAL / "screenshots"
EVID = EVAL / "evidence"

INVENTORY_JS = r"""(() => {
  const main = document.querySelector('[data-testid="stMain"]') || document.body;
  const lab = e => { const l = e.querySelector('[data-testid="stWidgetLabel"]'); return l ? l.innerText.trim() : ''; };
  const types = ['stSelectbox','stMultiSelect','stSlider','stRadio','stCheckbox','stButton','stNumberInput',
                 'stTextInput','stDownloadButton','stExpander','stTabs','stToggle','stDateInput'];
  const w = {};
  for (const t of types) {
    const els = [...main.querySelectorAll(`[data-testid="${t}"]`)];
    if (els.length) w[t] = els.map(e => t === 'stButton' || t === 'stDownloadButton' ? e.innerText.trim()
                                     : t === 'stExpander' ? (e.querySelector('summary')||e).innerText.trim().split('\n')[0]
                                     : lab(e));
  }
  const alerts = [...main.querySelectorAll('[data-testid="stAlert"]')].map(a => {
     const k = a.querySelector('[data-testid^="stAlertContent"]');
     return {type: k ? k.getAttribute('data-testid').replace('stAlertContent','') : '?', text: a.innerText.trim().slice(0, 300)}; });
  return JSON.stringify({
    title: (main.querySelector('h1')||{}).innerText || null,
    widgets: w,
    plots: main.querySelectorAll('.js-plotly-plot').length,
    maps: [...main.querySelectorAll('.js-plotly-plot')].filter(p => p._fullLayout && (p._fullLayout.map || p._fullLayout.geo)).length,
    dataframes: main.querySelectorAll('[data-testid="stDataFrame"]').length,
    tables_md: main.querySelectorAll('table').length,
    kpis: main.querySelectorAll('.ro-kpi').length,
    latex: main.querySelectorAll('.katex-display').length,
    code: main.querySelectorAll('[data-testid="stCode"], pre').length,
    images: main.querySelectorAll('img').length,
    alerts: alerts,
    exceptions: [...main.querySelectorAll('[data-testid="stException"]')].map(e => e.innerText.slice(0, 500)),
    height: Math.max(main.scrollHeight, document.scrollingElement.scrollHeight),
    chars: main.innerText.length,
  });
})()"""

# Petites fonctions JS : trouver un widget par type et par libellé, le centrer, renvoyer son rectangle.
FIND_JS = r"""
window.__ev = window.__ev || {};
window.__ev.widget = (type, label, idx) => {
  const main = document.querySelector('[data-testid="stMain"]') || document;
  const els = [...main.querySelectorAll(`[data-testid="${type}"]`)].filter(e => {
     const l = e.querySelector('[data-testid="stWidgetLabel"]');
     const t = (l ? l.innerText : e.innerText).trim();
     return !label || t.includes(label); });
  return els[idx || 0] || null;
};
window.__ev.rect = (el) => {
  if (!el) return null;
  el.scrollIntoView({block: 'center', inline: 'nearest'});
  const r = el.getBoundingClientRect();
  return {x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height, left: r.left, top: r.top};
};
true;
"""


class Session:
    def __init__(self, url: str = "http://127.0.0.1:8502", width: int = 1600, height: int = 1000):
        self.url, self.width, self.height = url.rstrip("/"), width, height
        self.log: list = []

    async def __aenter__(self):
        browser = find_browser(None)
        port = free_port()
        self.profile = Path(tempfile.mkdtemp(prefix="ro_eval_edge_"))
        self.proc = subprocess.Popen([browser, "--headless=new", f"--remote-debugging-port={port}",
                                      f"--user-data-dir={self.profile}", "--no-first-run", "--no-default-browser-check",
                                      "--hide-scrollbars", "--force-device-scale-factor=1", "--force-color-profile=srgb",
                                      f"--window-size={self.width},{self.height}", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
        self.ws = await websocket_connect(targets[0]["webSocketDebuggerUrl"], max_message_size=512 * 1024 * 1024)
        self.cdp = CDP(self.ws)
        await self.cdp.call("Page.enable")
        await self.cdp.call("Runtime.enable")
        await self.viewport(self.width, self.height)
        return self

    async def __aexit__(self, *exc):
        try:
            await asyncio.wait_for(self.cdp.call("Browser.close"), timeout=5)
        except Exception:  # noqa: BLE001
            pass
        try:
            self.ws.close()
        except Exception:  # noqa: BLE001
            pass
        self.proc.terminate()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        for _ in range(10):
            r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | Where-Object { $_.CommandLine -like "
                                f"'*{self.profile.name}*' }} | Measure-Object | ForEach-Object {{ $_.Count }}"],
                               capture_output=True, text=True)
            if r.stdout.strip() in ("", "0"):
                break
            time.sleep(1)
        shutil.rmtree(self.profile, ignore_errors=True)

    # ------------------------------------------------------------------ navigation et état
    async def viewport(self, w, h):
        await self.cdp.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)

    async def wait(self, timeout=150.0, settle=1.2):
        t0 = time.monotonic()
        st = await wait_rendered(self.cdp, timeout, settle=settle)
        return st, time.monotonic() - t0

    async def goto(self, slug: str, query: str = "", timeout=150.0):
        path = "" if slug in ("", "accueil") else slug
        url = f"{self.url}/{path}" + (f"?{query}" if query else "")
        t0 = time.monotonic()
        await self.cdp.call("Page.navigate", url=url)
        await asyncio.sleep(1.0)
        st, _ = await self.wait(timeout)
        await self.cdp.js(FIND_JS)
        dt = time.monotonic() - t0
        self.log.append(dict(action="goto", slug=slug, query=query, secondes=round(dt, 1)))
        return dt

    async def inventory(self) -> dict:
        return json.loads(await self.cdp.js(INVENTORY_JS))

    async def text(self) -> str:
        return await self.cdp.js("(document.querySelector('[data-testid=\"stMain\"]')||document.body).innerText")

    async def set_mode(self, label: str):
        ok = await self.cdp.js("""((label) => { const opts = [...document.querySelectorAll('[data-testid="stSidebar"] label')];
            const t = opts.find(l => l.innerText.trim() === label); if (!t) return false; t.click(); return true; })(%s)"""
                               % json.dumps(label))
        await asyncio.sleep(1.0)
        await self.wait()
        await self.cdp.js(FIND_JS)
        return ok

    # ------------------------------------------------------------------ entrées réelles
    async def click_xy(self, x, y):
        for t in ("mouseMoved", "mousePressed", "mouseReleased"):
            await self.cdp.call("Input.dispatchMouseEvent", type=t, x=x, y=y, button="left", clickCount=1)
            await asyncio.sleep(0.05)

    async def key(self, key, code=None, vk=None, mods=0, text=None):
        p = dict(key=key, code=code or key, windowsVirtualKeyCode=vk or 0, modifiers=mods)
        await self.cdp.call("Input.dispatchKeyEvent", type="keyDown", **p, **({"text": text} if text else {}))
        await self.cdp.call("Input.dispatchKeyEvent", type="keyUp", **p)
        await asyncio.sleep(0.05)

    async def type(self, s):
        await self.cdp.call("Input.insertText", text=s)
        await asyncio.sleep(0.2)

    async def rect(self, js_el: str):
        await self.cdp.js(FIND_JS)
        r = await self.cdp.js(f"JSON.stringify(window.__ev.rect({js_el}))")
        await asyncio.sleep(0.3)
        r2 = await self.cdp.js(f"JSON.stringify(window.__ev.rect({js_el}))")   # après défilement
        return json.loads(r2) if r2 and r2 != "null" else None

    async def after(self, what, settle=1.2, timeout=150.0):
        await asyncio.sleep(0.8)
        st, dt = await self.wait(timeout, settle)
        await self.cdp.js(FIND_JS)
        self.log.append(dict(action=what, secondes=round(dt, 1), exceptions=st.get("exceptions"),
                             erreurs=st.get("errors")))
        return st

    async def select(self, label, option, idx=0, exact=False):
        sel = ("(() => { const w = window.__ev.widget('stSelectbox', " + json.dumps(label) + ", " + str(idx) +
               "); return w ? w.querySelector('[role=combobox], [data-baseweb=select]') : null; })()")
        r = await self.rect(sel)
        if not r:
            raise RuntimeError(f"selectbox « {label} » introuvable")
        await self.click_xy(r["x"], r["y"])
        await asyncio.sleep(0.5)
        await self.type(option)
        await asyncio.sleep(0.6)
        ok = await self.cdp.js("""((o, exact) => { const opts = [...document.querySelectorAll('[role="option"]')];
            const t = opts.find(e => exact ? e.innerText.trim() === o : e.innerText.trim().includes(o));
            if (!t) return JSON.stringify(opts.map(e => e.innerText.trim()).slice(0, 20));
            const r = t.getBoundingClientRect(); return JSON.stringify({x: r.left + r.width/2, y: r.top + r.height/2}); })(%s, %s)"""
                               % (json.dumps(option), "true" if exact else "false"))
        pos = json.loads(ok)
        if isinstance(pos, list):
            await self.key("Escape", vk=27)
            raise RuntimeError(f"option « {option} » absente de « {label} » : {pos}")
        await self.click_xy(pos["x"], pos["y"])
        return await self.after(f"select {label} = {option}")

    async def radio(self, label, option, idx=0):
        r = await self.rect(f"""(() => {{ const w = window.__ev.widget('stRadio', {json.dumps(label)}, {idx}); if (!w) return null;
             return [...w.querySelectorAll('label')].find(l => l.innerText.trim().includes({json.dumps(option)})) || null; }})()""")
        if not r:
            raise RuntimeError(f"radio « {label} » / « {option} » introuvable")
        await self.click_xy(r["left"] + 8, r["y"])
        return await self.after(f"radio {label} = {option}")

    async def checkbox(self, label, idx=0):
        r = await self.rect(f"""(() => {{ const w = window.__ev.widget('stCheckbox', {json.dumps(label)}, {idx}); return w ? w.querySelector('label') : null; }})()""")
        if not r:
            raise RuntimeError(f"case « {label} » introuvable")
        await self.click_xy(r["left"] + 8, r["y"])
        return await self.after(f"checkbox {label}")

    async def button(self, text, idx=0):
        r = await self.rect(f"""(() => {{ const bs = [...document.querySelectorAll('[data-testid="stMain"] button')].filter(b => b.innerText.trim().includes({json.dumps(text)})); return bs[{idx}] || null; }})()""")
        if not r:
            raise RuntimeError(f"bouton « {text} » introuvable")
        await self.click_xy(r["x"], r["y"])
        return await self.after(f"bouton {text}")

    async def expander(self, text):
        r = await self.rect(f"""(() => {{ const ex = [...document.querySelectorAll('[data-testid="stExpander"] summary')].find(s => s.innerText.includes({json.dumps(text)})); return ex || null; }})()""")
        if not r:
            raise RuntimeError(f"section repliable « {text} » introuvable")
        await self.click_xy(r["left"] + 20, r["y"])
        await asyncio.sleep(0.8)
        await self.cdp.js(FIND_JS)
        self.log.append(dict(action=f"expander {text}"))

    async def slider_keys(self, label, keys: list, idx=0, wtype="stSlider", thumb=0):
        js = f"""(() => {{ const w = window.__ev.widget({json.dumps(wtype)}, {json.dumps(label)}, {idx}); if (!w) return null;
                 const t = w.querySelectorAll('[role="slider"], input[type="range"]')[{thumb}]; if (t) t.focus(); return t || null; }})()"""
        r = await self.rect(js)
        if not r:
            raise RuntimeError(f"curseur « {label} » introuvable")
        await self.cdp.js(f"window.__ev.widget({json.dumps(wtype)}, {json.dumps(label)}, {idx}).querySelectorAll('[role=\"slider\"], input[type=\"range\"]')[{thumb}].focus()")
        VK = {"ArrowRight": 39, "ArrowLeft": 37, "Home": 36, "End": 35, "PageUp": 33, "PageDown": 34}
        for k in keys:
            await self.key(k, vk=VK.get(k, 0))
        return await self.after(f"slider {label} {keys}")

    async def slider_value(self, label, idx=0, wtype="stSlider"):
        return await self.cdp.js(f"""(() => {{ const w = window.__ev.widget({json.dumps(wtype)}, {json.dumps(label)}, {idx}); if (!w) return null;
            return [...w.querySelectorAll('[role="slider"], input[type="range"]')].map(t => t.getAttribute('aria-valuetext') || t.getAttribute('aria-valuenow')).join(' | '); }})()""")

    async def number(self, label, value, idx=0):
        r = await self.rect(f"""(() => {{ const w = window.__ev.widget('stNumberInput', {json.dumps(label)}, {idx}); return w ? w.querySelector('input') : null; }})()""")
        if not r:
            raise RuntimeError(f"champ « {label} » introuvable")
        await self.click_xy(r["x"], r["y"])
        await self.key("a", code="KeyA", vk=65, mods=2)
        await self.type(str(value))
        await self.key("Enter", vk=13)
        return await self.after(f"number {label} = {value}")

    async def multiselect_add(self, label, option, idx=0):
        r = await self.rect(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); return w ? w.querySelector('input') : null; }})()""")
        if not r:
            raise RuntimeError(f"multiselect « {label} » introuvable")
        await self.click_xy(r["x"], r["y"])
        await asyncio.sleep(0.4)
        await self.type(option)
        await asyncio.sleep(0.5)
        await self.key("Enter", vk=13)
        await self.key("Escape", vk=27)
        return await self.after(f"multiselect + {label} {option}")

    async def multiselect_remove(self, label, option, idx=0):
        r = await self.rect(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); if (!w) return null;
             const tag = [...w.querySelectorAll('[data-baseweb="tag"]')].find(t => t.innerText.trim().includes({json.dumps(option)}));
             if (!tag) return null; const x = tag.querySelector('[role="presentation"], svg'); return x || null; }})()""")
        if not r:
            raise RuntimeError(f"étiquette « {option} » introuvable dans « {label} »")
        await self.click_xy(r["x"], r["y"])
        return await self.after(f"multiselect - {label} {option}")

    async def multiselect_values(self, label, idx=0):
        return json.loads(await self.cdp.js(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); if (!w) return 'null';
            return JSON.stringify([...w.querySelectorAll('[data-baseweb="tag"]')].map(t => t.innerText.trim())); }})()"""))

    # ------------------------------------------------------------------ captures
    async def shot_full(self, name, max_h=16000):
        st = await self.inventory()
        h = min(int(st["height"]) + 60, max_h)
        await self.viewport(self.width, h)
        await asyncio.sleep(1.5)
        try:
            await self.wait(60, settle=1.0)
        except TimeoutError:
            pass
        st = await self.inventory()
        h2 = min(int(st["height"]) + 60, max_h)
        if h2 > h:
            await self.viewport(self.width, h2)
            await asyncio.sleep(1.5)
        shot = await self.cdp.call("Page.captureScreenshot", format="png")
        p = SHOTS / f"{name}.png"
        p.write_bytes(base64.b64decode(shot["data"]))
        await self.viewport(self.width, self.height)
        await asyncio.sleep(0.8)
        await self.cdp.js(FIND_JS)
        return p

    async def shot_view(self, name):
        shot = await self.cdp.call("Page.captureScreenshot", format="png")
        p = SHOTS / f"{name}.png"
        p.write_bytes(base64.b64decode(shot["data"]))
        return p

    async def shot_el(self, name, js_el, pad=10):
        r = await self.rect(js_el)
        if not r:
            raise RuntimeError(f"élément introuvable pour {name}")
        clip = dict(x=max(0, r["left"] - pad), y=max(0, r["top"] - pad), width=r["w"] + 2 * pad, height=r["h"] + 2 * pad, scale=1)
        shot = await self.cdp.call("Page.captureScreenshot", format="png", clip=clip)
        p = SHOTS / f"{name}.png"
        p.write_bytes(base64.b64decode(shot["data"]))
        return p

    async def section(self, heading_text):
        """Élément englobant d'un titre de section (h4) : utilisé pour des captures ciblées."""
        return f"""(() => {{ const h = [...document.querySelectorAll('[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4')].find(x => x.innerText.includes({json.dumps(heading_text)})); return h ? h.closest('[data-testid="stElementContainer"], div') : null; }})()"""


def run(coro):
    return asyncio.run(coro)


TABLES_JS = r"""JSON.stringify({
  dataframes: [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stDataFrame"]')].map(d => [...d.querySelectorAll('[role="row"]')].map(r => [...r.querySelectorAll('[role="gridcell"],[role="columnheader"]')].map(c => c.innerText.trim()).join(' | '))),
  md: [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stMarkdownContainer"] table')].map(t => [...t.querySelectorAll('tr')].map(r => [...r.children].map(c => c.innerText.trim()).join(' | '))),
  boxes: [...document.querySelectorAll('[data-testid="stMain"] .ro-box')].map(b => b.innerText.trim().slice(0, 700)),
  alerts: [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stAlert"]')].map(a => a.innerText.trim().slice(0, 700)),
  captions: [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stCaptionContainer"]')].map(a => a.innerText.trim().slice(0, 400)),
})"""


async def tables(s):
    return json.loads(await s.cdp.js(TABLES_JS))


async def ms_remove(s, label, option, idx=0):
    r = await s.rect(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); if (!w) return null;
         return [...w.querySelectorAll('button')].find(b => (b.getAttribute('aria-label') || '').startsWith('Remove ' + {json.dumps(option)})) || null; }})()""")
    if not r:
        raise RuntimeError(f"étiquette « {option} » introuvable dans « {label} »")
    await s.click_xy(r["x"], r["y"])
    return await s.after(f"multiselect - {label} {option}")


async def ms_add(s, label, option, idx=0):
    r = await s.rect(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); return w ? w.querySelector('input[role=combobox], input') : null; }})()""")
    if not r:
        raise RuntimeError(f"multiselect « {label} » introuvable")
    await s.click_xy(r["x"], r["y"])
    await asyncio.sleep(0.5)
    await s.type(option)
    await asyncio.sleep(0.6)
    pos = json.loads(await s.cdp.js("""((o) => { const opts = [...document.querySelectorAll('[role="option"]')];
        const t = opts.find(e => e.innerText.trim().includes(o));
        if (!t) return JSON.stringify(opts.map(e => e.innerText.trim()).slice(0, 30));
        const r = t.getBoundingClientRect(); return JSON.stringify({x: r.left + r.width/2, y: r.top + r.height/2}); })(%s)""" % json.dumps(option)))
    if isinstance(pos, list):
        await s.key("Escape", vk=27)
        raise RuntimeError(f"option « {option} » absente : {pos}")
    await s.click_xy(pos["x"], pos["y"])
    await asyncio.sleep(0.3)
    await s.key("Escape", vk=27)
    return await s.after(f"multiselect + {label} {option}")


async def ms_values(s, label, idx=0):
    return json.loads(await s.cdp.js(f"""(() => {{ const w = window.__ev.widget('stMultiSelect', {json.dumps(label)}, {idx}); if (!w) return 'null';
        return JSON.stringify([...w.querySelectorAll('button')].map(b => b.getAttribute('aria-label') || '').filter(a => a.startsWith('Remove ')).map(a => a.slice(7))); }})()"""))


async def click_map_event(s, event_id):
    """Clic souris réel sur le marqueur d'un épisode de la carte MapLibre (coordonnées projetées par la carte)."""
    js = """((eid) => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map);
      if (!p) return 'null'; p.scrollIntoView({block: 'center'});
      const tr = p.data.findIndex(d => (d.name || '').startsWith('épisodes datés'));
      const d = p.data[tr]; const k = d.customdata.findIndex(c => (Array.isArray(c) ? c[0] : c) === eid);
      if (k < 0) return JSON.stringify({err: 'absent', ids: d.customdata.slice(0, 40)});
      const m = p._fullLayout.map._subplot.map; const pt = m.project([d.lon[k], d.lat[k]]);
      const c = m.getCanvas().getBoundingClientRect();
      return JSON.stringify({x: c.left + pt.x, y: c.top + pt.y, lon: d.lon[k], lat: d.lat[k], label: (d.text || [])[k]}); })(%s)""" % json.dumps(event_id)
    pos = json.loads(await s.cdp.js(js))
    await asyncio.sleep(0.5)
    pos = json.loads(await s.cdp.js(js))
    if not pos or "err" in pos:
        raise RuntimeError(f"épisode {event_id} non trouvé sur la carte : {pos}")
    await s.click_xy(pos["x"], pos["y"])
    st = await s.after(f"clic carte {event_id}", settle=1.5)
    return pos, st


async def tab(s, label):
    """Clic souris réel sur un onglet st.tabs."""
    r = await s.rect(f"""(() => [...document.querySelectorAll('[data-testid="stMain"] [role="tab"]')].find(t => t.innerText.trim().startsWith({json.dumps(label)})) || null)()""")
    if not r:
        raise RuntimeError(f"onglet « {label} » introuvable")
    await s.click_xy(r["x"], r["y"])
    await asyncio.sleep(1.2)
    await s.cdp.js(FIND_JS)
    return r


async def panel_shot(s, name, label=None):
    """Capture pleine page (l'onglet actif est celui qui est visible)."""
    return await s.shot_full(name)


async def fiche_txt(s):
    return await s.cdp.js("""(() => { const c = [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]')].map(e => e.innerText).find(x => x.includes('#####') || x.includes('Lieu') || x.includes('Coordonnées') || x.includes('Point climatique') || x.includes('tronçon')); return c ? c.slice(0, 900) : null; })()""")
