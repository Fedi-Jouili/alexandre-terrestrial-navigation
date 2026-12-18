"""Interactions réelles sur la page « Cartographie et comparaison des trajectoires » (p18)."""
import asyncio, sys, json, time
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, EVID, tables, ms_add, ms_remove, ms_values, click_map_event

R = {}
async def fiche(s):
    return await s.cdp.js("""(() => { const sb = window.__ev.widget('stSelectbox', 'fiche'); const v = sb ? sb.querySelector('input').value : null;
       const t = [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stMain"] [data-testid="stVerticalBlock"]')].map(e => e.innerText).find(x => x.includes('Lieu :')); return JSON.stringify({select: v, carte: t ? t.slice(0, 600) : null}); })()""")

def show(k, v):
    R[k] = v; print("==", k, json.dumps(v, ensure_ascii=False)[:1200])

async def main():
    async with Session() as s:
        await s.goto("cartographie")
        # 1. clic sur un épisode de la carte (Gaugamèles), lecture de la fiche
        evs = json.loads(await s.cdp.js("""JSON.stringify((() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); const d = p.data.find(d => (d.name||'').startsWith('épisodes datés')); return d.customdata.map((c, i) => [Array.isArray(c) ? c[0] : c, (d.text||[])[i], d.lon[i], d.lat[i]]); })())"""))
        show("episodes_sur_carte", evs)
        target = next((e for e in evs if "Gaugam" in str(e[1])), evs[len(evs)//2])
        show("fiche_avant", json.loads(await fiche(s)))
        pos, st = await click_map_event(s, target[0])
        show("clic", pos)
        show("fiche_apres_clic", json.loads(await fiche(s)))
        await s.shot_full("t18_01_clic_carte_fiche")
        # 2. chronologie : jusqu'à 330
        await s.goto("cartographie")
        for k in ["Home"]:
            await s.slider_keys("chronologie", [k])
        n334 = await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); const d = p.data.find(d => (d.name||'').startsWith('épisodes datés')); return d ? d.lon.length : 0; })()""")
        show("chronologie_334_nb_episodes", dict(valeur=await s.slider_value("chronologie"), episodes=n334))
        await s.slider_keys("chronologie", ["ArrowRight"] * 4)
        n330 = await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); const d = p.data.find(d => (d.name||'').startsWith('épisodes datés')); return d ? d.lon.length : 0; })()""")
        show("chronologie_330_nb_episodes", dict(valeur=await s.slider_value("chronologie"), episodes=n330))
        await s.shot_view("t18_02_chronologie_330_vue")
        # 3. couches climat + alertes + hydrographie + altitude
        await s.goto("cartographie")
        show("couches_defaut", await ms_values(s, "couches affichées"))
        for c in ("climat moderne", "alertes chaleur", "hydrographie", "altitude"):
            try:
                await ms_add(s, "couches affichées", c)
            except Exception as e:  # noqa: BLE001
                show(f"echec_couche_{c}", repr(e))
        show("couches_apres", await ms_values(s, "couches affichées"))
        await s.shot_full("t18_03_couches_climat_hydro_altitude")
        # 4. fond Internet
        try:
            await s.select("fond de carte", "Carto Positron")
            await asyncio.sleep(4)
            await s.shot_view("t18_04_fond_carto_positron_vue")
        except Exception as e:  # noqa: BLE001
            show("echec_fond", repr(e))
        # 5. NET-PARETO : choisir le point 3 du front
        await s.goto("cartographie")
        await s.select("réseau (lu dans Neo4j)", "NET-PARETO")
        show("pareto_point_initial", await s.slider_value("point du front de Pareto"))
        await s.slider_keys("point du front de Pareto", ["End"])
        show("pareto_point_final", await s.slider_value("point du front de Pareto"))
        show("pareto_tables", await tables(s))
        await s.shot_full("t18_05_pareto_point3")
        # 6. NET-SAISON : désactiver K-FERM (recalcul en mémoire)
        await s.goto("cartographie")
        await ms_remove(s, "contraintes actives", "K-FERM")
        show("saison_sans_kferm", await tables(s))
        await s.shot_full("t18_06_saison_sans_KFERM")
        # 7. NET-INCOMPATIBLE
        await s.goto("cartographie")
        await s.select("réseau (lu dans Neo4j)", "NET-INCOMPATIBLE")
        show("incompatible", await tables(s))
        await s.shot_full("t18_07_incompatible")
        # 8. NET-G20-1 en PLNE (limite 60 s dans cette page)
        await s.goto("cartographie")
        await s.select("réseau (lu dans Neo4j)", "NET-G20-1")
        show("g20_1_etiquetage", await tables(s))
        t0 = time.monotonic()
        await s.radio("méthode", "PLNE")
        show("g20_1_plne_secondes", round(time.monotonic() - t0, 1))
        show("g20_1_plne", await tables(s))
        await s.shot_full("t18_08_g20_1_plne")
    (EVID / "interactions_p18_cartographie.json").write_text(json.dumps(dict(resultats=R, journal=s.log), ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
