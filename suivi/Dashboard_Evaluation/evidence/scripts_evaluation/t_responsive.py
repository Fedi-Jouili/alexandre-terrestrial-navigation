import asyncio, sys, json
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID
R = {}
async def main():
    for w in (1280, 1024, 768):
        async with Session(width=w, height=800) as s:
            for slug in ("cartographie", "decision", "accueil"):
                await s.goto(slug)
                inv = await s.inventory()
                # débordement horizontal et largeur de la carte
                info = json.loads(await s.cdp.js("""JSON.stringify({scrollW: document.querySelector('[data-testid="stMain"]').scrollWidth, clientW: document.querySelector('[data-testid="stMain"]').clientWidth,
                    sidebar: (document.querySelector('[data-testid="stSidebar"]')||{getBoundingClientRect:()=>({width:0})}).getBoundingClientRect().width,
                    plots: [...document.querySelectorAll('.js-plotly-plot')].slice(0, 3).map(p => Math.round(p.getBoundingClientRect().width))})"""))
                R[f"{slug}_{w}"] = dict(hauteur=inv["height"], **info)
                print(slug, w, R[f"{slug}_{w}"])
                await s.shot_view(f"t_resp_{slug}_{w}")
    (EVID / "affichage_largeurs.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
asyncio.run(main())
