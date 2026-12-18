import asyncio, sys, json
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, click_map_event
async def main():
    async with Session(url="http://127.0.0.1:8504") as s:
        await s.goto("")
        t = await s.text(); print("avant", [l[:700] for l in t.splitlines() if l.startswith("DEBUGSEL")])
        pos, st = await click_map_event(s, "E12")
        await asyncio.sleep(3)
        t = await s.text(); print("apres", [l[:700] for l in t.splitlines() if l.startswith("DEBUGSEL")])
        print("fiche", await s.cdp.js("""(() => { const w = window.__ev.widget('stSelectbox','fiche'); return w ? w.querySelector('input').value : null; })()"""))
asyncio.run(main())
