"""Neo4j injoignable : la page Cartographie fonctionne-t-elle (carte, relief, fiches, vue d'ensemble) ?"""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from drv import EVID, Session, tab  # noqa: E402
from valider_cartographie import MESURES_JS, clic_objet  # noqa: E402

async def main():
    out = {}
    async with Session("http://127.0.0.1:8504", 1920, 1080) as s:
        await s.goto("accueil"); await s.goto("cartographie")
        inv = await s.inventory()
        out["exceptions"] = inv["exceptions"]
        out["alertes"] = [a["text"][:160] for a in inv["alerts"]]
        side = await s.cdp.js("document.querySelector('[data-testid=\"stSidebar\"]').innerText")
        out["barre_laterale"] = [l for l in side.splitlines() if "Neo4j" in l or "Instance" in l]
        await asyncio.sleep(2)
        out["mesures"] = json.loads(await s.cdp.js(MESURES_JS))
        out["clics"] = [await clic_objet(s, "épisodes datés", e) for e in ("E07", "E20")]
        await s.shot_full("apres/hors_connexion_1920_page")
        await tab(s, "Vue d'ensemble"); await s.wait(150)
        inv = await s.inventory()
        out["vue_ensemble"] = {"exceptions": inv["exceptions"], "graphiques": inv["plots"]}
    (EVID / "validation_hors_connexion.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
asyncio.run(main())
