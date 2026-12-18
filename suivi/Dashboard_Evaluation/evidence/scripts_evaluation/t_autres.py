"""Interactions sur les autres pages : laboratoire, Neo4j, logistique, E1, incertitude, contexte, atlas, épisodes, fiche."""
import asyncio, sys, json, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables, ms_add, ms_remove, ms_values

R = {}
def show(k, v):
    R[k] = v; print("==", k, json.dumps(v, ensure_ascii=False)[:600])

async def step(name, coro):
    try:
        return await coro
    except Exception as e:  # noqa: BLE001
        show("ECHEC " + name, repr(e)[:300])

async def main():
    async with Session() as s:
        # Laboratoire : règle Budgets puis budgets serrés jusqu'à l'inadmissibilité
        await s.goto("laboratoire")
        txt0 = [l for l in (await s.text()).splitlines() if l.startswith("Chemin choisi")]
        await step("lab radio", s.radio("Règle de décision", "Budgets"))
        txt1 = [l for l in (await s.text()).splitlines() if l.startswith("Chemin choisi")]
        await step("lab bd", s.slider_keys("Budget de difficulté", ["Home"]))
        await step("lab bc", s.slider_keys("Budget de coût", ["Home"]))
        t = await tables(s)
        show("lab", dict(somme_ponderee=txt0, budgets=txt1, budgets_min=[l for l in (await s.text()).splitlines() if l.startswith("Chemin choisi")], alertes=t["alerts"]))
        await s.shot_full("t06_01_laboratoire_budgets_min")
        await step("lab instance", s.select("Instance abstraite", ""))  # liste des instances
        # Neo4j : explorateur d'un événement, profondeur 2 ; requête Q33
        await s.goto("neo4j")
        await step("neo type", s.select("Type d'entité", "Lieu d'un événement"))
        await step("neo prof", s.radio("Profondeur", "2"))
        inv = await s.inventory()
        show("neo4j_explorateur", dict(captions=[c for c in (await tables(s))["captions"] if "nœuds" in c][:2], plots=inv["plots"]))
        await s.shot_full("t04_02_neo4j_explorateur_profondeur2")
        await step("neo Q31", s.select("Requête", "Q31"))
        t = await tables(s)
        show("neo4j_Q31", [d[:4] for d in t["dataframes"] if d][-1:])
        # Logistique : Gédrosie, août
        await s.goto("logistique")
        await step("log radio", s.radio("Cas d'étude", "Gédrosie"))
        await step("log mois", s.slider_keys("Mois", ["End", "ArrowLeft", "ArrowLeft", "ArrowLeft", "ArrowLeft"]))
        show("logistique_mois", await s.slider_value("Mois"))
        await s.shot_full("t12_01_logistique_gedrosie")
        # E1 : strate triviale
        await s.goto("e1")
        await step("e1 radio", s.radio("Strate", "triviales"))
        show("e1_ok", (await s.inventory())["exceptions"])
        # Incertitude : epsilon max
        await s.goto("incertitude")
        await step("inc eps", s.slider_keys("Incertitude relative", ["End"]))
        show("incertitude", [d[:8] for d in (await tables(s))["dataframes"] if d][:1])
        # Contexte : filtres
        await s.goto("contexte")
        inv = await s.inventory(); show("contexte_widgets", inv["widgets"])
        await s.shot_full("t02_01_contexte")
        # Atlas : curseur d'année
        await s.goto("atlas")
        inv = await s.inventory(); show("atlas_widgets", inv["widgets"])
        # Episodes : sélecteur de provenance
        await s.goto("episodes")
        t = await s.text()
        show("episodes_extrait", [l for l in t.splitlines() if "classement" in l.lower() or "rang" in l.lower()][:6])
        # Sidebar : menu replié « View 8 more »
        await s.goto("accueil")
        await s.shot_el("t00_sidebar_menu_replie", "document.querySelector('[data-testid=\"stSidebar\"]')", pad=0)
        nav = await s.cdp.js("JSON.stringify([...document.querySelectorAll('[data-testid=\"stSidebarNav\"] a, [data-testid=\"stSidebarNav\"] button')].map(a => a.innerText.trim()))")
        show("menu_visible_par_defaut", json.loads(nav))
    (EVID / "interactions_autres_pages.json").write_text(json.dumps(dict(resultats=R, journal=s.log), ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
