"""Validation navigateur de la page Cartographie corrigée (D-02, D-03, D-08, D-11, D-13, D-14, D-15)."""
import asyncio, json, sys, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
import drv
from drv import Session, tables, ms_values, ms_remove, click_map_event, tab
from pathlib import Path

OUT = Path(r"C:\Users\MSI\Desktop\RO\Dashboard_Evaluation_Final")
drv.SHOTS = OUT / "screenshots"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8503"
R = {}

FICHE_JS = """(() => { const h = [...document.querySelectorAll('[data-testid="stMain"] h5')]; if (!h.length) return null;
  const box = h[0].closest('[data-testid="stVerticalBlock"]'); return (box ? box.innerText : h[0].innerText).slice(0, 1200); })()"""


def show(k, v):
    R[k] = v
    print("==", k, json.dumps(v, ensure_ascii=False)[:700], flush=True)


async def main():
    async with Session(url=URL, width=1600, height=1000) as s:
        await s.goto("accueil")
        await s.goto("cartographie")
        show("largeur_carte_1600", await s.cdp.js("Math.round([...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map).getBoundingClientRect().width)"))
        await s.shot_full("c18_01_carte_historique_1600")
        await s.shot_el("c18_02_legende_zoom", "[...document.querySelectorAll('[data-testid=\"stMain\"] div')].filter(d => (d.innerText || '').trim().startsWith('trajectoire historique documentée')).pop() || null", pad=4)
        await s.goto("cartographie")                       # page rechargée : aucun redimensionnement avant les clics
        await asyncio.sleep(2)
        # D-08 : clics réels sur plusieurs objets
        for eid in ("E12", "E07", "E16", "E23"):
            try:
                pos, st = await click_map_event(s, eid)
                await asyncio.sleep(2.0)
                await s.wait(60)
                show(f"clic_{eid}", dict(vise=pos.get("label"), fiche=(await s.cdp.js(FICHE_JS) or "")[:300]))
            except Exception as e:  # noqa: BLE001
                show(f"clic_{eid}", repr(e)[:200])
        await s.shot_full("c18_03_fiche_apres_clic")
        # clic sur une étape d'itinéraire (calque « étapes des itinéraires décrits »)
        js = """(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map);
           const d = p.data.find(d => (d.name || '').startsWith('étapes des itinéraires')); if (!d) return 'null';
           const k = d.customdata.findIndex(c => !p.data.find(e => (e.name||'').startsWith('épisodes datés')).lat.some((la, i) => Math.abs(la - d.lat[d.customdata.indexOf(c)]) < 0.05));
           const i = k >= 0 ? k : 0; const m = p._fullLayout.map._subplot.map; const pt = m.project([d.lon[i], d.lat[i]]);
           const c = m.getCanvas().getBoundingClientRect(); return JSON.stringify({x: c.left + pt.x, y: c.top + pt.y, cd: d.customdata[i]}); })()"""
        await s.cdp.js(js)
        await asyncio.sleep(0.5)
        pos = json.loads(await s.cdp.js(js))
        if pos:
            await s.click_xy(pos["x"], pos["y"])
            await asyncio.sleep(2.0)
            await s.wait(60)
            show("clic_etape_itineraire", dict(vise=pos["cd"], fiche=(await s.cdp.js(FICHE_JS) or "")[:400]))
            await s.shot_full("c18_04_fiche_lieu_itineraire")
        # couches climat + clic sur un point climatique
        await drv.ms_add(s, "couches affichées", "climat moderne")
        await drv.ms_add(s, "couches affichées", "hydrographie")
        await s.shot_full("c18_05_couches_climat_hydro")
        # D-02 : réseau choisi dans le menu après NET-SAISON
        await tab(s, "Réseau expérimental")
        show("contraintes_saison", await ms_values(s, "contraintes actives"))
        await s.shot_full("c18_06_reseau_saison_attente")
        await s.select("réseau (lu dans Neo4j)", "NET-INCOMPATIBLE")
        await tab(s, "Réseau expérimental")
        show("contraintes_incompatible_menu", await ms_values(s, "contraintes actives"))
        t = await tables(s)
        show("incompatible_menu_alertes", t["alerts"][:3])
        await s.shot_full("c18_07_incompatible_depuis_le_menu")
        # désactivation volontaire signalée
        await s.goto("cartographie")
        await tab(s, "Réseau expérimental")
        await ms_remove(s, "contraintes actives", "K-FERM")
        await tab(s, "Réseau expérimental")
        show("desactivation_alertes", (await tables(s))["alerts"][:3])
        await s.shot_full("c18_08_contrainte_desactivee_signalee")
        # D-03 / D-13 : PLNE sur demande (NET-SAISON puis NET-G20-1)
        await s.goto("cartographie")
        await tab(s, "Réseau expérimental")
        t0 = time.monotonic()
        await s.button("Contrôler ce scénario par la PLNE")
        await tab(s, "Réseau expérimental")
        show("plne_saison", dict(secondes=round(time.monotonic() - t0, 1), alertes=(await tables(s))["alerts"][:3]))
        await s.goto("cartographie", "reseau=NET-G20-1")
        await tab(s, "Réseau expérimental")
        t0 = time.monotonic()
        await s.button("Contrôler ce scénario par la PLNE")
        await tab(s, "Réseau expérimental")
        show("plne_g20_1", dict(secondes=round(time.monotonic() - t0, 1), alertes=(await tables(s))["alerts"][:4]))
        await s.shot_full("c18_09_g20_1_plne_limite_de_temps")
        # deux scénarios, avant/après
        await s.goto("cartographie")
        await tab(s, "Comparer deux scénarios")
        await s.shot_full("c18_10_deux_scenarios")
        await tab(s, "Avant / après")
        await s.shot_full("c18_11_avant_apres_neo4j")
    for w in (1280, 1920):
        async with Session(url=URL, width=w, height=900) as s:
            await s.goto("cartographie")
            show(f"largeur_carte_{w}", await s.cdp.js("Math.round([...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map).getBoundingClientRect().width)"))
            await s.shot_view(f"c18_12_ecran_{w}")
    (OUT / "evidence" / "validation_cartographie.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())


