import asyncio, sys, json
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, click_map_event
async def main():
    async with Session() as s:
        await s.goto("cartographie")
        await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map);
           window.__evts = []; ['plotly_click','plotly_selected','plotly_hover','plotly_selecting'].forEach(n => p.on(n, e => window.__evts.push([n, e && e.points ? e.points.map(q => q.customdata).slice(0,3) : null]))); 
           return true; })()""")
        info = await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); return JSON.stringify({dragmode: p._fullLayout.dragmode, clickmode: p._fullLayout.clickmode, hovermode: p._fullLayout.hovermode}); })()""")
        print("layout", info)
        pos, st = await click_map_event(s, "E14") if False else (None, None)
        evs = json.loads(await s.cdp.js("""JSON.stringify((() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); const d = p.data.find(d => (d.name||'').startsWith('épisodes datés')); return d.customdata.map((c, i) => [Array.isArray(c) ? c[0] : c, (d.text||[])[i]]); })())"""))
        print(evs[:30])
        tgt = [e for e in evs if "Gaugam" in str(e[1])][0][0]
        # survol puis clic
        pos, st = await click_map_event(s, tgt)
        print("pos", pos)
        await asyncio.sleep(2)
        print("events", await s.cdp.js("JSON.stringify(window.__evts || 'page rechargée')"))
        print("fiche", await s.cdp.js("""(() => { const w = window.__ev.widget('stSelectbox','fiche'); return w ? w.querySelector('input').value : null; })()"""))
        await s.shot_el("t18_09_clic_carte_zoom", """(() => [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map))()""")
asyncio.run(main())
