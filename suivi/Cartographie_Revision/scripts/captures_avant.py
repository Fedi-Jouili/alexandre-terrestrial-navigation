"""Captures et mesures « avant » de la page Cartographie (instance Docker en service, code du 17/12).

Écrit seulement dans suivi/Cartographie_Revision/captures/avant/ et suivi/Cartographie_Revision/evidence/.
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from drv import EVID, Session, click_map_event, fiche_txt, tab  # noqa: E402

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8501"
SORTIE = sys.argv[2] if len(sys.argv) > 2 else "avant"

MESURES_JS = r"""(() => {
  const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map);
  if (!p) return JSON.stringify({carte: false});
  const m = p._fullLayout.map._subplot.map, c = m.getCanvas().getBoundingClientRect();
  const pts = [];
  for (const d of p.data) { if (!d.lon) continue; for (let i = 0; i < d.lon.length; i++) if (d.lon[i] != null) pts.push(m.project([d.lon[i], d.lat[i]])); }
  const xs = pts.map(q => q.x), ys = pts.map(q => q.y);
  const bb = pts.length ? {x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys)} : null;
  const dedans = pts.filter(q => q.x >= 0 && q.y >= 0 && q.x <= c.width && q.y <= c.height).length;
  const couvre = bb ? Math.max(0, Math.min(bb.x1, c.width) - Math.max(bb.x0, 0)) * Math.max(0, Math.min(bb.y1, c.height) - Math.max(bb.y0, 0)) / (c.width * c.height) : 0;
  let etiquettes = null;
  try { const lay = m.getStyle().layers.filter(l => l.type === 'symbol').map(l => l.id);
        etiquettes = {couches: lay.length, rendues: m.queryRenderedFeatures({layers: lay}).length}; } catch (e) { etiquettes = String(e); }
  return JSON.stringify({carte: true, largeur: Math.round(c.width), hauteur: Math.round(c.height), points: pts.length,
    points_visibles: dedans, part_cadre_occupee_par_les_donnees: Math.round(1000 * couvre) / 1000,
    zoom: Math.round(100 * m.getZoom()) / 100, centre: m.getCenter(), traces: p.data.map(d => d.name || d.type),
    etiquettes: etiquettes});
})()"""


async def une_largeur(w, h, res):
    async with Session(URL, w, h) as s:
        await s.goto("cartographie")
        inv = await s.inventory()
        res[f"{w}"] = {"exceptions": inv["exceptions"], "mesures": json.loads(await s.cdp.js(MESURES_JS))}
        await s.shot_view(f"{SORTIE}/carto_{w}_vue")
        await s.shot_el(f"{SORTIE}/carto_{w}_carte", "[...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map)", pad=4)
        await s.shot_full(f"{SORTIE}/carto_{w}_page")
        if w == 1920:
            ids = json.loads(await s.cdp.js("""JSON.stringify((() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map);
                const d = p.data.find(d => (d.name || '').startsWith('épisodes')); return d ? d.customdata.map(c => Array.isArray(c) ? c[0] : c) : []; })())"""))
            clics = []
            for eid in [x for x in ids if x in ("E05", "E10", "E15", "E20")][:3] or ids[:3]:
                try:
                    pos, _ = await click_map_event(s, eid)
                    inv = await s.inventory()
                    titres = json.loads(await s.cdp.js("JSON.stringify([...document.querySelectorAll('h5')].map(h => h.innerText))"))
                    clics.append({"episode": eid, "libelle": pos.get("label"), "exceptions": inv["exceptions"],
                                  "fiche": titres[:2]})
                except Exception as e:  # noqa: BLE001
                    clics.append({"episode": eid, "erreur": f"{type(e).__name__}: {e}"[:300]})
            res["clics_1920"] = clics
            await s.shot_view(f"{SORTIE}/carto_1920_apres_clic")
            await tab(s, "Réseau expérimental")
            await s.wait(150)
            await s.shot_view(f"{SORTIE}/reseau_1920_vue")


async def main():
    res = {"url": URL}
    for w, h in ((1280, 900), (1920, 1080)):
        await une_largeur(w, h, res)
    (EVID / f"mesures_{SORTIE}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1)[:4000])


asyncio.run(main())
