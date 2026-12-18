"""Visite de toutes les pages (Présentation puis Exploration) : captures pleine page, inventaire, texte, durées."""
import asyncio, json, sys, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, SHOTS

PAGES = [("01", "accueil"), ("02", "contexte"), ("03", "atlas"), ("04", "donnees"), ("05", "neo4j"), ("06", "modele"),
         ("07", "laboratoire"), ("08", "e1"), ("09", "e2"), ("10", "incertitude"), ("11", "armee"), ("12", "logistique"),
         ("13", "cartographie"), ("14", "decision"), ("15", "couplage"), ("16", "episodes"), ("17", "testabilite"),
         ("18", "conclusions")]
modes = sys.argv[1].split(",") if len(sys.argv) > 1 else ["Présentation", "Exploration"]

async def main():
    res = {}
    async with Session() as s:
        await s.goto("accueil")          # préchauffage
        for mode in modes:
            for num, slug in PAGES:
                t0 = time.monotonic()
                try:
                    dt = await s.goto(slug)
                    if mode != "Présentation":
                        await s.set_mode(mode)
                    total = time.monotonic() - t0
                    inv = await s.inventory()
                    txt = await s.text()
                    suffix = "P" if mode == "Présentation" else "X"
                    (EVID / "texte_pages" / f"{num}_{slug}_{suffix}.txt").write_text(txt, encoding="utf-8")
                    p = await s.shot_full(f"tour_{num}_{slug}_{suffix}")
                    inv.update(secondes_chargement=round(total, 1), capture=p.name)
                    res.setdefault(mode, {})[slug] = inv
                    print(f"{mode[:5]} {slug:13s} {total:6.1f}s  h={inv['height']:6d} plots={inv['plots']} maps={inv['maps']} "
                          f"df={inv['dataframes']} alerts={[a['type'] for a in inv['alerts']]} exc={len(inv['exceptions'])} "
                          f"widgets={ {k: len(v) for k, v in inv['widgets'].items()} }", flush=True)
                except Exception as e:  # noqa: BLE001
                    res.setdefault(mode, {})[slug] = {"echec": repr(e)}
                    print(f"{mode[:5]} {slug} ÉCHEC {e!r}", flush=True)
    out = EVID / f"tour_{'_'.join(m[:5] for m in modes)}.json"
    out.write_text(json.dumps(dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), url="http://127.0.0.1:8502", largeur=1600,
                                   pages=res), ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
