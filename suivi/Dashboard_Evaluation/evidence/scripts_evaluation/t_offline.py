import asyncio, sys, json, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables
R = {}
async def main():
    async with Session(url="http://127.0.0.1:8503") as s:
        await s.goto("accueil")
        for slug in ("accueil", "neo4j", "decision", "cartographie", "couplage"):
            t0 = time.monotonic()
            try:
                await s.goto(slug)
                inv = await s.inventory(); t = await tables(s)
                side = await s.cdp.js("(document.querySelector('[data-testid=\"stSidebar\"]')||{}).innerText")
                R[slug] = dict(secondes=round(time.monotonic() - t0, 1), alertes=t["alerts"], exceptions=inv["exceptions"],
                               widgets={k: len(v) for k, v in inv["widgets"].items()}, plots=inv["plots"],
                               barre=[l for l in side.splitlines() if "Neo4j" in l])
                await s.shot_full(f"t_offline_{slug}")
            except Exception as e:  # noqa: BLE001
                R[slug] = dict(echec=repr(e)[:300])
            print(slug, json.dumps(R[slug], ensure_ascii=False)[:700])
    (EVID / "neo4j_indisponible.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
asyncio.run(main())
