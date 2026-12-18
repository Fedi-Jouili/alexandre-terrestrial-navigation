import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from drv import Session, tab  # noqa: E402

async def main():
    async with Session("http://127.0.0.1:8501", 1920, 1080) as s:
        await s.goto("cartographie")
        inv = await s.inventory(); print("exceptions", inv["exceptions"])
        await s.shot_full("essai/page_complete_1920")
        await tab(s, "Vue d'ensemble"); await s.wait(150)
        inv = await s.inventory(); print("exceptions vue", inv["exceptions"])
        await s.shot_full("essai/vue_ensemble_1920")
        await tab(s, "Réseau expérimental"); await s.wait(150)
        await s.shot_view("essai/reseau_1920")
asyncio.run(main())
