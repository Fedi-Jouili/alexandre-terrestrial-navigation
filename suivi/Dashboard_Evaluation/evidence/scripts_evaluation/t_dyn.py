"""Modification contrôlée de NET-DYN par les boutons du dashboard (page Couplage, mode Exploration), effets, restauration."""
import asyncio, sys, json, subprocess
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables
PY = r"C:\Users\MSI\Desktop\RO\.venv\Scripts\python.exe"
ST = r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad\netdyn_state.py"
LOG = EVID / "neo4j_modification_controlee.jsonl"
def etat(moment):
    out = subprocess.run([PY, ST, moment], capture_output=True, text=True, encoding="utf-8", cwd=r"C:\Users\MSI\Desktop\RO").stdout.strip()
    with open(LOG, "a", encoding="utf-8") as f: f.write(out + "\n")
    print("NEO4J", out)
R = {}
def show(k, v):
    R[k] = v; print("==", k, json.dumps(v, ensure_ascii=False)[:700])
def res(t):
    return [d for d in t["dataframes"] if d and ("critère" in d[0] or "indicateur" in d[0])] + t["alerts"] + [b[:300] for b in t["boxes"] if "Pourquoi" in b]

async def main():
    async with Session() as s:
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-DYN")
        show("p16_avant", res(await tables(s)))
        # 1. modification par le bouton
        await s.goto("couplage")
        await s.set_mode("Exploration")
        await s.button("Ajouter la fermeture de d1")
        show("p17_message_modification", (await tables(s))["alerts"])
        await s.shot_view("t17_01_bouton_fermeture_vue")
    etat("après clic « Ajouter la fermeture de d1 » (page Couplage)")
    async with Session() as s:
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-DYN")
        show("p16_apres", res(await tables(s)))
        await s.shot_full("t16_06_netdyn_apres_modification")
        await s.goto("cartographie", "reseau=NET-DYN")
        t = await tables(s)
        show("p18_apres", res(t) + [c for c in t["captions"] if "modification" in c.lower() or "référence" in c.lower()])
        await s.shot_full("t18_13_netdyn_avant_apres_modifie")
        # 2. NetRoute : enregistrer l'itinéraire du scénario 1 (puis vérification par la requête Q35)
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-DYN")
        await s.button("Enregistrer l'itinéraire du scénario 1")
        show("p16_netroute_message", (await tables(s))["alerts"])
        await s.goto("neo4j")
        await s.select("Requête", "Q35")
        t = await tables(s)
        show("p04_Q35", [d for d in t["dataframes"] if d][-1:] )
        await s.shot_view("t04_01_Q35_netroute_vue")
        # 3. restauration par le bouton
        await s.goto("couplage")
        await s.set_mode("Exploration")
        await s.button("Restaurer NET-DYN")
        show("p17_message_restauration", (await tables(s))["alerts"])
    etat("après clic « Restaurer NET-DYN »")
    async with Session() as s:
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-DYN")
        show("p16_apres_restauration", res(await tables(s)))
    (EVID / "interactions_modification_netdyn.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
