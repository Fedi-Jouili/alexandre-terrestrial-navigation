"""Validation navigateur des autres corrections : navigation, accueil, conclusions, modèles, Neo4j, décision, couplage."""
import asyncio, json, sys, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
import drv
from drv import Session, tables, tab
from pathlib import Path

OUT = Path(r"C:\Users\MSI\Desktop\RO\Dashboard_Evaluation_Final")
drv.SHOTS = OUT / "screenshots"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8503"
R = {}


def show(k, v):
    R[k] = v
    print("==", k, json.dumps(v, ensure_ascii=False)[:600], flush=True)


async def main():
    async with Session(url=URL, width=1600, height=1000) as s:
        await s.goto("accueil")
        nav = json.loads(await s.cdp.js("JSON.stringify([...document.querySelectorAll('[data-testid=\"stSidebarNav\"] a, [data-testid=\"stSidebarNav\"] button, [data-testid=\"stSidebarNav\"] header, [data-testid=\"stNavSectionHeader\"]')].map(a => a.innerText.trim()).filter(Boolean))"))
        show("menu", nav)
        side = await s.cdp.js("(document.querySelector('[data-testid=\"stSidebar\"]')||{}).innerText")
        show("barre_laterale_instance", [l for l in side.splitlines() if l.startswith("Instance") or "Neo4j" in l])
        await s.shot_el("p00_menu_complet", "document.querySelector('[data-testid=\"stSidebar\"]')", pad=0)
        await s.shot_full("p01_accueil")
        await s.goto("conclusions")
        await s.shot_full("p11_conclusions")
        await s.goto("modele")
        await s.shot_full("p05_modeles_M1")
        for lab, nom in (("M2", "p05_modeles_M2"), ("M3", "p05_modeles_M3"), ("Front", "p05_modeles_front")):
            await tab(s, lab)
            await s.shot_full(nom)
        await s.goto("neo4j")
        await s.shot_full("p04_neo4j")
        await s.goto("decision")
        await s.shot_full("p16_decision_saison")
        await s.select("Réseau expérimental", "NET-INCOMPATIBLE")
        t = await tables(s)
        show("decision_incompatible", dict(md=[m for m in t["md"] if m and "modèle des dépôts" in m[0]], alertes=t["alerts"][:3]))
        await s.shot_full("p16_decision_incompatible")
        await s.select("Réseau expérimental", "NET-RESSOURCES")
        t = await tables(s)
        show("decision_ressources", [m for m in t["md"] if m and ("coût marginal" in m[0] or "dépôts autorisés" in m[0] or "modèle des dépôts" in m[0])])
        await s.shot_full("p16_decision_ressources_M2_M3")
        await s.goto("decision")
        await s.slider_keys("mois de départ", ["Home"], idx=1)
        await s.radio("information transmise au solveur", "incomplète", idx=1)
        t = await tables(s)
        show("decision_A_contre_B", [d for d in t["dataframes"] if d and "indicateur" in d[0]])
        await s.shot_full("p16_decision_A_contre_B")
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-G20-1")
        t0 = time.monotonic()
        await s.button("Contrôler les deux scénarios par la PLNE")
        t = await tables(s)
        show("decision_g20_plne", dict(secondes=round(time.monotonic() - t0, 1),
                                       tableau=[d for d in t["dataframes"] if d and "statut de la PLNE" in d[0]],
                                       alertes=t["alerts"][:3]))
        await s.shot_full("p16_decision_g20_plne")
        await s.goto("couplage")
        await s.shot_full("p17_couplage")
        await s.goto("logistique")
        await s.shot_full("p15_logistique")
        await s.goto("armee")
        show("fiche_renvoi", [b[:200] for b in (await tables(s))["boxes"] if "Aide à la décision" in b])
        await s.goto("testabilite")
        await s.shot_el("p10_matrice_libelles", "[...document.querySelectorAll('.js-plotly-plot')][0]", pad=4)
    (OUT / "evidence" / "validation_pages.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
