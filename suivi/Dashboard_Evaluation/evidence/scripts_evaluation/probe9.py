import asyncio, sys, json
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, click_map_event
async def main():
    async with Session(url="http://127.0.0.1:8504") as s:
        await s.goto("")
        for eid in ("E07", "E07", "E16"):
            pos, st = await click_map_event(s, eid)
            await asyncio.sleep(4)
            t = await s.text(); print(eid, pos["label"], [l[:300] for l in t.splitlines() if l.startswith("DEBUGSEL")])
        # la sélection est-elle stockée côté navigateur ?
        print(await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); return JSON.stringify(p.data.map(d => d.selectedpoints === undefined ? null : d.selectedpoints)); })()"""))
asyncio.run(main())
