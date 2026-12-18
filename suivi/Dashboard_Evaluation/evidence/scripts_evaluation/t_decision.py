"""Scénarios réels sur la page « Aide à la décision » (p16)."""
import asyncio, sys, json, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables

R = {}
def keep(k, t):
    R[k] = t
    print("==", k); [print("  ", r) for d in t["dataframes"] for r in d if "indicateur" in d[0] or "contrainte" in d[0] or d[0].startswith("mois")]; print("   boxes:", [b[:300] for b in t["boxes"]]); print("   alerts:", t["alerts"]); print("   md:", t["md"][:3])

async def main():
    async with Session() as s:
        await s.goto("decision")
        # 1. NET-SAISON : scénario 2 en janvier avec information incomplète (configuration A)
        await s.slider_keys("mois de départ", ["Home"], idx=1)
        await s.radio("information transmise au solveur", "incomplète", idx=1)
        keep("saison_jan_complet_vs_incomplet", await tables(s))
        await s.shot_full("t16_01_saison_A_contre_B")
        # 2. NET-PARETO + budget epsilon
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-PARETO")
        keep("pareto_defaut", await tables(s))
        await s.shot_full("t16_02_pareto")
        await s.number("budget ε", 0, idx=0)
        await s.number("budget ε", 1, idx=1)
        keep("pareto_eps0_eps1", await tables(s))
        # 3. NET-INCOMPATIBLE (infaisable)
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-INCOMPATIBLE")
        keep("incompatible", await tables(s))
        await s.shot_full("t16_03_incompatible")
        # 4. NET-RESSOURCES (dépôts, dual, grand M)
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-RESSOURCES")
        keep("ressources", await tables(s))
        await s.shot_full("t16_04_ressources_depots")
        # 5. Sensibilité au mois (section repliée)
        await s.goto("decision")
        await s.expander("Sensibilité au mois de départ")
        keep("saison_sensibilite", await tables(s))
        # 6. NET-G16-2 en PLNE (scénario 1) : chronométrer et lire ce qui est affiché
        await s.goto("decision")
        await s.select("Réseau expérimental", "NET-G16-2")
        keep("g16_2_etiquetage", await tables(s))
        t0 = time.monotonic()
        await s.radio("méthode", "PLNE", idx=0)
        R["g16_2_plne_secondes"] = round(time.monotonic() - t0, 1)
        keep("g16_2_plne", await tables(s))
        await s.shot_full("t16_05_g16_2_plne")
    (EVID / "interactions_p16_decision.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    print("log", json.dumps(s.log, ensure_ascii=False)[:3000])

asyncio.run(main())
