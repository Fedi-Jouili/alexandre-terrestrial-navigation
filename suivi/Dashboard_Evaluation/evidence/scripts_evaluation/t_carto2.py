import asyncio, sys, json, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables, ms_values

R = {}
def show(k, v):
    R[k] = v; print("==", k, json.dumps(v, ensure_ascii=False)[:900])

def resume(t):
    return [d for d in t["dataframes"] if d and ("critère" in d[0] or "indicateur" in d[0])] + [b[:400] for b in t["alerts"]]

async def main():
    async with Session() as s:
        # A. ouverture directe : réseau incompatible dès le chargement
        await s.goto("cartographie", "reseau=NET-INCOMPATIBLE")
        show("A_direct_contraintes_actives", await ms_values(s, "contraintes actives"))
        show("A_direct_resultats", resume(await tables(s)))
        await s.shot_full("t18_10_incompatible_url_directe")
        # B. même réseau choisi dans la liste après NET-SAISON (parcours normal d'un utilisateur)
        await s.goto("cartographie")
        show("B_saison_contraintes_actives", await ms_values(s, "contraintes actives"))
        await s.select("réseau (lu dans Neo4j)", "NET-INCOMPATIBLE")
        show("B_apres_changement_contraintes_actives", await ms_values(s, "contraintes actives"))
        show("B_apres_changement_resultats", resume(await tables(s)))
        await s.shot_full("t18_11_incompatible_apres_changement_de_reseau")
        # C. NET-G20-1, PLNE (page 18 : limite 60 s par résolution)
        await s.goto("cartographie", "reseau=NET-G20-1")
        show("C_g20_etiquetage", resume(await tables(s)))
        t0 = time.monotonic()
        try:
            await s.radio("méthode", "PLNE")
        except TimeoutError as e:
            pass
        st, _ = await s.wait(900, settle=2)
        show("C_g20_plne_secondes_jusqu_au_rendu", round(time.monotonic() - t0, 1))
        show("C_g20_plne_resultats", resume(await tables(s)))
        await s.shot_full("t18_12_g20_1_plne")
    (EVID / "interactions_p18_complement.json").write_text(json.dumps(dict(resultats=R, journal=s.log), ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
