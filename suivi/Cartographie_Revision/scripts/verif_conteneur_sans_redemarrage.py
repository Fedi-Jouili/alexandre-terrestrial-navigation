"""Le conteneur (démarré avant les modifications, ancien cartes.py en mémoire) sert-il la nouvelle page sans erreur ?"""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from drv import EVID, Session  # noqa: E402

async def main():
    async with Session("http://127.0.0.1:8501", 1920, 1080) as s:
        await s.goto("cartographie")
        inv = await s.inventory()
        side = await s.cdp.js("document.querySelector('[data-testid=\"stSidebar\"]').innerText")
        out = dict(exceptions=inv["exceptions"], titre=inv["title"], cartes=inv["maps"],
                   barre_laterale=[l for l in side.splitlines() if "Code modifié" in l or "Instance" in l])
        await s.shot_view("apres/conteneur_8501_sans_redemarrage")
    (EVID / "verif_conteneur_sans_redemarrage.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))

asyncio.run(main())
