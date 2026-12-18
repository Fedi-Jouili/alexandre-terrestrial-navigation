"""Validation réelle de la page Cartographie dans le navigateur (Edge sans fenêtre, vrais clics souris et clavier).

    python valider_cartographie.py [URL] [suffixe]

Écrit les mesures dans suivi/Cartographie_Revision/evidence/validation_navigateur{suffixe}.json et les captures dans
suivi/Cartographie_Revision/captures/apres/.
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from drv import EVID, FIND_JS, Session, tab  # noqa: E402

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8501"
SUF = sys.argv[2] if len(sys.argv) > 2 else ""
CARTE = "[...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map)"

MESURES_JS = r"""(() => {
  const p = %s; if (!p) return JSON.stringify({carte: false});
  const m = p._fullLayout.map._subplot.map, c = m.getCanvas().getBoundingClientRect();
  const pts = [], vis = [];
  for (const d of p.data) { if (!d.lon || d.mode === 'text' || !d.customdata) continue;
    for (let i = 0; i < d.lon.length; i++) { const q = m.project([d.lon[i], d.lat[i]]); pts.push(q);
      if (q.x >= 0 && q.y >= 0 && q.x <= c.width && q.y <= c.height) vis.push(q); } }
  const xs = pts.map(q => q.x), ys = pts.map(q => q.y);
  const bb = {x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys)};
  const couvre = Math.max(0, Math.min(bb.x1, c.width) - Math.max(bb.x0, 0)) * Math.max(0, Math.min(bb.y1, c.height) - Math.max(bb.y0, 0)) / (c.width * c.height);
  const sym = m.getStyle().layers.filter(l => l.type === 'symbol').map(l => l.id);
  const rendus = m.queryRenderedFeatures({layers: sym});
  const textes = p.data.filter(d => d.mode && d.mode.includes('text')).reduce((s, d) => s + (d.text || []).filter(t => t).length, 0);
  return JSON.stringify({carte: true, largeur: Math.round(c.width), hauteur: Math.round(c.height), zoom: Math.round(100 * m.getZoom()) / 100,
    objets_cliquables: pts.length, objets_cliquables_visibles: vis.length,
    part_du_cadre_occupee: Math.round(1000 * couvre) / 1000,
    etiquettes_demandees: textes, etiquettes_rendues: rendus.length,
    episodes: (p.data.find(d => (d.name || '').startsWith('épisodes datés')) || {customdata: []}).customdata.length,
    couches_image: m.getStyle().layers.filter(l => l.type === 'raster').length});
})()""" % CARTE


async def clic_objet(s, prefixe, cd):
    """Clic souris réel sur le marqueur d'une trace (nom commençant par `prefixe`, customdata `cd`)."""
    js = """((pre, cd) => { const p = %s; if (!p) return 'null'; p.scrollIntoView({block: 'center'});
      const d = p.data.find(d => (d.name || '').startsWith(pre)); if (!d) return JSON.stringify({err: 'trace absente'});
      const k = d.customdata.findIndex(c => (Array.isArray(c) ? c[0] : c) === cd); if (k < 0) return JSON.stringify({err: 'absent'});
      const m = p._fullLayout.map._subplot.map, q = m.project([d.lon[k], d.lat[k]]), c = m.getCanvas().getBoundingClientRect();
      return JSON.stringify({x: c.left + q.x, y: c.top + q.y}); })(%s, %s)""" % (CARTE, json.dumps(prefixe), json.dumps(cd))
    await asyncio.sleep(0.6)
    pos = json.loads(await s.cdp.js(js))
    if not pos or "err" in pos:
        return {"cible": cd, "erreur": pos}
    await s.click_xy(pos["x"], pos["y"])
    await s.after(f"clic {cd}", settle=1.5)
    inv = await s.inventory()
    titres = json.loads(await s.cdp.js("JSON.stringify([...document.querySelectorAll('h5')].map(h => h.innerText))"))
    return {"cible": cd, "fiche": titres[:1], "exceptions": inv["exceptions"]}


async def pill(s, libelle):
    r = await s.rect("""(() => [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stButtonGroup"] button')]
        .find(b => b.innerText.trim().startsWith(%s)) || null)()""" % json.dumps(libelle))
    if not r:
        raise RuntimeError(f"bouton « {libelle} » introuvable")
    await s.click_xy(r["x"], r["y"])
    await s.after(f"bouton {libelle}", settle=1.5)


async def molette(s, dy):
    js = """(() => { const p = %s; p.scrollIntoView({block: 'center'}); const c = p._fullLayout.map._subplot.map.getCanvas().getBoundingClientRect();
        return JSON.stringify({x: c.left + c.width / 2, y: c.top + c.height / 2}); })()""" % CARTE
    pos = json.loads(await s.cdp.js(js))
    z0 = float(await s.cdp.js(f"{CARTE}._fullLayout.map._subplot.map.getZoom()"))
    for _ in range(3):
        await s.cdp.call("Input.dispatchMouseEvent", type="mouseWheel", x=pos["x"], y=pos["y"], deltaX=0, deltaY=dy)
        await asyncio.sleep(0.4)
    await asyncio.sleep(1.2)
    z1 = float(await s.cdp.js(f"{CARTE}._fullLayout.map._subplot.map.getZoom()"))
    return {"zoom_avant": round(z0, 2), "zoom_apres": round(z1, 2)}


async def largeur(w, h, res):
    async with Session(URL, w, h) as s:
        await s.goto("cartographie")
        inv = await s.inventory()
        side = await s.cdp.js("document.querySelector('[data-testid=\"stSidebar\"]').innerText")
        r = res.setdefault(str(w), {})
        r["exceptions"] = inv["exceptions"]
        r["neo4j"] = [l for l in side.splitlines() if l.startswith("Neo4j")]
        await asyncio.sleep(3)                      # polices des étiquettes (chargées en ligne)
        r["mesures_initiales"] = json.loads(await s.cdp.js(MESURES_JS))
        await s.shot_el(f"apres/carto{SUF}_{w}_carte", CARTE, pad=4)
        await s.shot_full(f"apres/carto{SUF}_{w}_page")
        if w != 1920:
            return
        # clics réels : plusieurs épisodes (dont le lieu double de Babylone), une étape, un tronçon
        r["clics"] = [await clic_objet(s, "épisodes datés", e) for e in ("E01", "E07", "E12", "E13", "E20", "E23")]
        r["clics"].append(await clic_objet(s, "étapes des itinéraires", "lieu:pleiades:961886"))
        r["clics"].append(await clic_objet(s, "tronçons des itinéraires", "troncon:DOC-PG-PORTES:PG-1"))
        await s.shot_view(f"apres/carto{SUF}_1920_fiche_troncon")
        # zoom à la molette (le cadre automatique autorise le zoom avant)
        r["zoom_molette"] = await molette(s, -400)
        # filtres : périodes (boutons), chronologie (curseur au clavier), itinéraire (bouton)
        await s.goto("cartographie")
        for lib in ("332–331", "330–328", "327–326", "325–323"):
            await pill(s, lib)
        r["periode_334_333"] = json.loads(await s.cdp.js(MESURES_JS))
        await s.shot_el(f"apres/carto{SUF}_1920_filtre_334_333", CARTE, pad=4)
        await s.goto("cartographie")
        await s.cdp.js(FIND_JS)
        await s.slider_keys("chronologie : épisodes jusqu'à", ["Home"] + ["ArrowRight"] * 3, wtype="stSlider")
        r["chronologie_jusqu_a_331"] = json.loads(await s.cdp.js(MESURES_JS))
        await s.goto("cartographie")
        for lib in ("route côtière", "route intérieure", "route des chariots", "par les Portes"):
            await pill(s, lib)
        r["itineraire_hindou_kouch_seul"] = json.loads(await s.cdp.js(
            "JSON.stringify((() => { const p = %s; const d = p.data.find(d => (d.name || '').startsWith('tronçons')); "
            "return d ? [...new Set(d.customdata.map(c => c.split(':')[1]))] : []; })())" % CARTE))
        await s.shot_el(f"apres/carto{SUF}_1920_itineraire_hk", CARTE, pad=4)
        # couches : climat et eaux AWMC ajoutées, fond en couleurs
        await s.goto("cartographie")
        await s.cdp.js(FIND_JS)
        await s.multiselect_add("couches affichées", "climat moderne")
        await s.multiselect_add("couches affichées", "étendue de l'empire")
        await s.select("fond de carte", "relief en couleurs")
        inv = await s.inventory()
        r["couches_climat_empire_fond_couleur"] = {"exceptions": inv["exceptions"], **json.loads(await s.cdp.js(MESURES_JS))}
        await s.shot_el(f"apres/carto{SUF}_1920_couleur_climat", CARTE, pad=4)
        # espace expérimental : vue d'ensemble, clic sur un réseau, ouverture dans l'onglet suivant
        await s.goto("cartographie")
        await tab(s, "Vue d'ensemble")
        await s.wait(150)
        await s.shot_full(f"apres/vue_ensemble{SUF}_1920")
        js = """(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p.data && p.data.some(d => d.name === 'référence : durée minimale'));
            p.scrollIntoView({block: 'center'}); const d = p.data.find(d => d.name === 'référence : durée minimale');
            const k = d.customdata.indexOf('NET-G16-2'); const xa = p._fullLayout.xaxis, ya = p._fullLayout.yaxis, r = p.getBoundingClientRect();
            return JSON.stringify({x: r.left + xa._offset + xa.l2p(d.x[k]), y: r.top + ya._offset + ya.l2p(ya.d2l(d.y[k]))}); })()"""
        await asyncio.sleep(0.8)
        pos = json.loads(await s.cdp.js(js))
        await s.click_xy(pos["x"], pos["y"])
        await s.after("clic vue d'ensemble", settle=1.5)
        await tab(s, "Réseau expérimental")
        await s.wait(150)
        r["vue_ensemble_clic_ouvre"] = await s.cdp.js(
            "(() => { const w = [...document.querySelectorAll('[data-testid=stSelectbox]')].find(e => e.innerText.includes('réseau (lu dans Neo4j)')); if (!w) return ''; const i = w.querySelector('input'); return (i && i.value) || w.querySelector('[data-baseweb=select]').textContent; })()")
        await s.shot_view(f"apres/reseau{SUF}_1920_ouvert_depuis_vue")
        inv = await s.inventory()
        r["exceptions_fin"] = inv["exceptions"]


async def main():
    res = {"url": URL}
    for w, h in ((1280, 900), (1920, 1080)):
        await largeur(w, h, res)
    (EVID / f"validation_navigateur{SUF}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


asyncio.run(main())
