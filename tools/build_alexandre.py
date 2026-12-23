"""Comparaison rétrospective des tronçons d'Alexandre : construction, import Neo4j, calcul via Cypher, réécriture.

    python tools/build_alexandre.py                 # réseaux, import idempotent, solutions (a), (b), (c), synthèse
    python tools/build_alexandre.py --sans-import   # recalcul des solutions depuis la base déjà importée

Chaîne : réseaux géographiques (src/geonet/reseau, même construction que le protocole civil) → graphe d'étapes au
rythme de référence de 30 km/j (Scheidel 2015) → import dans Neo4j (GeoScenario « ALX-… », VIA, GEO_STEP, GeoSegment,
GeoParameters, observations antiques) → solveur alimenté UNIQUEMENT par Cypher (src/graphs/alexandre.py) → GeoSolution
(a), (b), (c) réécrites dans Neo4j. Synthèse : results/alexandre/synthese.json et synthese.csv.
Analyse exploratoire : aucun verdict n'est historique ; il est conditionnel aux hypothèses déclarées.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.geonet import modele as M, reseau as RS  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.retro import alexandre as A  # noqa: E402
from src.graphs import alexandre as GA  # noqa: E402
from src.graphs.neo4j_client import connect  # noqa: E402
from tools.run_geo_confirmatoire import coord, fractions  # noqa: E402

OUT = ROOT / "results" / "alexandre"
MARGE = 3.0
P = M.Parametres(kappa=A.KAPPA_CONSTRUCTION, h_jour=A.H_JOUR, phi_hors_route=0.8, alt_col=2200.0, reseau="N1",
                 seuil_neige=1.0)
S_NEIGE = 0.5
OBSERVATIONS = {   # extraits retrouvés mot pour mot dans les fichiers bruts (vérifiés le 2026-12-22)
    "AX01": ("A1", "arrian_gutenberg", "Arr. Anab. 1.11.5", "Data/raw/historical_texts/gutenberg_46976.txt",
             "arrived at Sestus, in twenty days altogether from the time of his starting from home"),
    "AX02": ("A2", "arrian_gutenberg", "Arr. Anab. 3.16.7", "Data/raw/historical_texts/gutenberg_46976.txt",
             "In twenty days the king arrived at Susa from Babylon"),
    "AX03": ("A3P", "diodorus_thayer", "Diod. 17.83.1", "Data/raw/historical_texts/diodorus_xvii_D_thayer.html",
             "In sixteen days he marched across this range from side to side"),
    "AX04": ("A3P", "curtius_thayer", "Curt. 7.3.22", "Data/raw/historical_texts/curtius_latin_book07_thayer.html",
             "XVII dierum spatio Caucasum superavit exercitus"),
    "AX05": ("A3E", "arrian_gutenberg", "Arr. Anab. 4.22.4", "Data/raw/historical_texts/gutenberg_46976.txt",
             "He crossed the Caucasus in ten days"),
    "AX06": ("A4", "arrian_gutenberg", "Arr. Anab. 6.24.1", "Data/raw/historical_texts/gutenberg_46976.txt",
             "he arrived there in sixty days after starting from Ora"),
}


def verifier_extraits() -> None:
    import html
    import re
    for k, (_, _, _, f, ext) in OBSERVATIONS.items():
        t = (ROOT / f).read_text(encoding="utf-8", errors="replace")
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
        t = re.sub(r"\[\d+\]", "", t)                 # appels de note de la traduction (ex. « Caucasus[596] »)
        if ext not in t:
            raise ValueError(f"extrait {k} introuvable dans {f}")


def construire(net_id: str, legs: dict) -> dict:
    d = OUT / net_id
    d.mkdir(parents=True, exist_ok=True)
    f = d / "entrees.json.gz"                         # dérivé WorldClim : local, exclu du dépôt
    if f.exists():
        with gzip.open(f, "rt", encoding="utf-8") as h:
            return json.load(h)
    oblig = []
    for t in legs.values():
        oblig += [t["o"], t["d"], *t["etapes"]]
    oblig = tuple(dict.fromkeys(oblig))
    cs = [coord(x) for x in oblig]
    e = (min(c["lon"] for c in cs) - MARGE, max(c["lon"] for c in cs) + MARGE,
         min(c["lat"] for c in cs) - MARGE, max(c["lat"] for c in cs) + MARGE)
    t0 = time.perf_counter()
    res = RS.construire(e, obligatoires=oblig, selection="protocole", points_eau_fleuves=False)
    zones = M.climat_grille()
    et = M.etapes(res, P, zones, elaguer_arcs=False)
    frac, manque = fractions(et, "worldclim")
    arcs = []
    for a in et["arcs"]:
        if a["leg_id"] not in frac:
            continue
        gue = sum(res["liens"][i].get("gue_h", 0.0) for i in a["liens"])
        arcs.append(dict(leg=a["leg_id"], u=a["de"], v=a["vers"], jours=a["jours"], hm=round(a["heures"] - gue, 4),
                         hg=round(gue, 4), alt=a["alt_max"], zone=a["zone_id"], sec=frac[a["leg_id"]],
                         liens=a["liens"]))
    liens = {i: res["liens"][i] for i in sorted({j for a in arcs for j in a["liens"]})}
    data = dict(emprise=e, comptes=res["comptes"], noeuds=et["noeuds"], zones=et["zones"], arcs=arcs,
                liens={str(i): dict(lon=[c[0] for c in x["coords"]], lat=[c[1] for c in x["coords"]],
                                    statut=x["statut_liaison"], periode=x["code_periode"], source=x["source"],
                                    km=x["km"], alt=x["alt_max"], classe=x["classe"]) for i, x in liens.items()},
                part_sans_climat=manque, secondes=round(time.perf_counter() - t0, 1))
    with gzip.open(f, "wt", encoding="utf-8") as h:
        json.dump(data, h, ensure_ascii=False)
    return data


def lots(g, q, rows, n=500, **kw):
    tot = 0
    for i in range(0, len(rows), n):
        tot += g.scalar(q, rows=rows[i:i + n], **kw) or 0
    return tot


def importer(g, net_id: str, legs: dict, data: dict) -> dict:
    places = [dict(place_id=n["node_id"], title=n.get("nom", ""), lat=n["lat"], lon=n["lon"]) for n in data["noeuds"]]
    nouveaux = lots(g, """UNWIND $rows AS r MERGE (p:Place {place_id:r.place_id})
        ON CREATE SET p.title=r.title, p.lat=r.lat, p.lon=r.lon, p.source_id='pleiades', p.geo_extension=true,
                      p.alexander_extension=true
        RETURN sum(CASE WHEN p.alexander_extension THEN 1 ELSE 0 END)""", places)
    cells = {z["zone_id"]: f'clim2deg:{z["lat"]:+.1f}:{z["lon"]:+.1f}' for z in data["zones"]}
    n_cells = g.scalar("""UNWIND $cells AS r MATCH (c:ClimateCell {cell_id:r.cell}) SET c.snow=r.snow
        RETURN count(c)""", cells=[dict(cell=cells[z["zone_id"]], snow=z["neige"]) for z in data["zones"]])
    if n_cells != len(data["zones"]):
        raise ValueError("mailles climatiques absentes de Neo4j")
    g.run("""MERGE (p:GeoParameters {uid:$id}) SET p += $params WITH p
        MATCH (src:Source) WHERE src.source_id IN ['pleiades','gmted2010','worldclim_21','nasa_power_grille','awmc',
                                                   'orbis_v2']
        MERGE (p)-[:USES_SOURCE]->(src)""", id=net_id, params=dict(
        pace_reference=A.RYTHME_REFERENCE, pace_source="Scheidel 2015 (ORBIS) : 30 km/j, « armies on the march »",
        hours=A.H_JOUR, kappa_build=A.KAPPA_CONSTRUCTION, threshold=P.seuil_neige, snow_speed=S_NEIGE,
        **{"pass": P.alt_col}, closures_default=A.FERMETURES_PAR_DEFAUT,
        snow_rule="la neige ralentit (vitesse × s) ; fermeture stricte des cols en option",
        offroad=P.phi_hors_route, ready=True, nature="paramètres de l'analyse rétrospective exploratoire"))
    segs = [dict(uid=f"{net_id}/{i}", status=x["statut"], period=x["periode"], source=x["source"], kind=x["classe"],
                 lon=x["lon"], lat=x["lat"], km=x["km"], alt=x["alt"]) for i, x in data["liens"].items()]
    ns = lots(g, "UNWIND $rows AS r MERGE (x:GeoSegment {uid:r.uid}) SET x += r RETURN count(x)", segs)
    g.run("""MATCH (p:GeoParameters {uid:$net}) MATCH (x:GeoSegment) WHERE x.uid STARTS WITH $pref
        MERGE (p)-[:USES_SEGMENT]->(x)""", net=net_id, pref=net_id + "/")
    steps = [dict(uid=f"{net_id}/{a['leg']}", u=a["u"], v=a["v"], leg=a["leg"], days=a["jours"], hours_walk=a["hm"],
                  hours_ford=a["hg"], alt=a["alt"], cell=cells[a["zone"]], dry=a["sec"],
                  segments=[f"{net_id}/{i}" for i in a["liens"]]) for a in data["arcs"]]
    na = lots(g, """UNWIND $rows AS r MATCH (a:Place {place_id:r.u}), (b:Place {place_id:r.v})
        MERGE (a)-[s:GEO_STEP {uid:r.uid}]->(b) SET s += r, s.scenario=$net RETURN count(s)""", steps, net=net_id)
    if na != len(steps):
        raise ValueError("étape sans extrémité dans Neo4j")
    for code, t in legs.items():
        sid = "ALX-" + code
        g.run("""MATCH (o:Place {place_id:$o}), (d:Place {place_id:$d}), (p:GeoParameters {uid:$net})
            MERGE (s:GeoScenario {scenario_id:$id}) SET s += $props
            MERGE (s)-[:DEPARTS_FROM]->(o) MERGE (s)-[:ARRIVES_AT]->(d) MERGE (s)-[:USES_PARAMETERS]->(p)""",
              o=t["o"], d=t["d"], net=net_id, id=sid, props=dict(
                  label=t["nom"], kind="comparaison historique (exploratoire)", network=net_id,
                  documented_days=t["jours"], documented_days_variant=t.get("jours_variante"), month=t["mois"],
                  months_test=t["mois_test"], horizon=t["horizon"], citation=t["citation"], excerpt=t["extrait"],
                  season=t["saison"], caveat=t["reserve"], distance_measurable=code != "A4",
                  variant=t.get("variante"),
                  nature="analyse rétrospective : verdict conditionnel aux hypothèses du modèle"))
        g.run("MATCH (s:GeoScenario {scenario_id:$id})-[v:VIA]->() DELETE v", id=sid)
        g.run("""MATCH (s:GeoScenario {scenario_id:$id})-[r:DEPARTS_FROM|ARRIVES_AT]->(x)
            WHERE NOT x.place_id IN [$o, $d] DELETE r""", id=sid, o=t["o"], d=t["d"])
        for k, w in enumerate(t["etapes"]):
            g.run("""MATCH (s:GeoScenario {scenario_id:$id}), (w:Place {place_id:$w})
                MERGE (s)-[v:VIA {order:$k}]->(w) SET v.source_id='arrian_gutenberg', v.name=$nom""",
                  id=sid, w=w, k=k, nom=t["etapes_noms"][k])
    obs = [dict(obs_id=k, scenario_id="ALX-" + c, source_id=s, citation=cit, file=f, excerpt=ext)
           for k, (c, s, cit, f, ext) in OBSERVATIONS.items() if c in legs]
    if obs:
        lots(g, """UNWIND $rows AS r MATCH (s:GeoScenario {scenario_id:r.scenario_id}), (src:Source {source_id:r.source_id})
            MERGE (o:TravelObservation {obs_id:r.obs_id}) SET o.citation=r.citation, o.excerpt=r.excerpt,
              o.file=r.file, o.kind='durée de marche documentée', o.uncertainty_status=1
            MERGE (o)-[f:FROM_SOURCE]->(src) SET f.source_id=r.source_id
            MERGE (o)-[d:DOCUMENTS]->(s) SET d.source_id=r.source_id
            RETURN count(o)""", obs)
    return dict(lieux_crees=nouveaux, segments=ns, etapes=na)


def solution(code, t, kind, mois, rythme, p, extra=None):
    if p is None:
        return None
    return dict(solution_id=f"ALX-{code}:{kind}:m{mois:02d}:p{int(rythme)}", scenario_id="ALX-" + code, kind=kind,
                month=mois, pace=rythme, days=p["T"], dry_exposure_days=p["E"] / 100, waiting_days=p["attente"],
                km=p["km"], legs=p["arcs"], departures=p["departs"],
                **{f"km_{k}": v for k, v in zip(("period", "undated", "other_period", "hypothetical"),
                                                 p["km_statut"].values())},
                nature="simulation calculée (modèle), pas un itinéraire attesté", **(extra or {}))


def calculer(g) -> dict:
    synth, rows = {}, []
    g.run("MATCH (x:GeoSolution) WHERE x.solution_id STARTS WITH 'ALX-' DETACH DELETE x")   # sorties régénérées
    for code, t in A.TRONCONS.items():
        charge = GA.charger(g, code)
        par_mois = {}
        for mois in range(1, 13):
            r = GA.resoudre(g, code, A.RYTHME_REFERENCE, mois, charge=charge)
            par_mois[mois] = r
            for kind in ("a", "b"):
                x = r[kind]
                if x:
                    rows.append(solution(code, t, kind, mois, A.RYTHME_REFERENCE, x["rapide"],
                                         dict(front_size=len(x["front"]), closures=A.FERMETURES_PAR_DEFAUT,
                                              min_dry_days=min(p["E"] for p in x["front"]) / 100)))
        m = t["mois"]
        base = par_mois[m]
        presets = {}
        for nom, rythme in A.PRESETS.items():
            r = GA.resoudre(g, code, rythme, m, charge=charge)
            presets[nom] = dict(rythme=rythme, a=r["a"]["rapide"]["T"] if r["a"] else None,
                                b=r["b"]["rapide"]["T"] if r["b"] else None)
            if rythme != A.RYTHME_REFERENCE:
                for kind in ("a", "b"):
                    if r[kind]:
                        rows.append(solution(code, t, kind, m, rythme, r[kind]["rapide"]))
        pstar = GA.rythme_explicatif(g, code, m, charge)
        a, b = base["a"], base["b"]
        a_r, b_r = (a["rapide"] if a else None), (b["rapide"] if b else None)
        v = A.verdict(t["jours"], a_r, b_r, a_r["km"] if a_r else None, b_r["km"] if b_r else None, pstar,
                      code != "A4")
        rows.append(dict(solution_id=f"ALX-{code}:c", scenario_id="ALX-" + code, kind="c", month=m,
                         days=t["jours"], days_variant=t.get("jours_variante"), waypoints=t["etapes_noms"],
                         citation=t["citation"], pace_explaining_duration=pstar,
                         nature="trajet documenté : durée rapportée par la source ; tracé non documenté"))
        # règle de neige stricte (col enneigé au-dessus de 2 200 m fermé) contre la règle retenue (la neige ralentit)
        strict = {}
        for mm in range(1, 13):
            r = GA.resoudre(g, code, A.RYTHME_REFERENCE, mm, fermetures=True, charge=charge)
            p = r["a"]["rapide"] if r["a"] else None
            strict[mm] = dict(T=p["T"], km=p["km"], attente=p["attente"]) if p else None
        # front de Pareto (durée, jours secs) de (a) au mois documenté : points supportés ou non par une somme pondérée
        front = []
        if a:
            sup = A.supportes(a["front"])
            F = np.array([[p["T"], p["E"] / 100] for p in a["front"]], dtype=float)
            lp = lm.supportees(F, np.ones(len(F), bool)) if len(F) > 2 else np.ones(len(F), bool)
            if list(map(bool, lp)) != sup:
                raise ValueError(f"{code} : enveloppe convexe et programme linéaire en désaccord sur les points supportés")
            front = [dict(T=p["T"], E_jours=p["E"] / 100, km=p["km"], attente=p["attente"], supporte=s_)
                     for p, s_ in zip(a["front"], sup)]
        synth[code] = dict(nom=t["nom"], mois=m, jours_documentes=t["jours"], jours_variante=t.get("jours_variante"),
                           vitesse_sol_kmj=round(a_r["km"] / t["jours"], 1) if (a_r and code != "A4") else None,
                           mois_par_mois_strict=strict, front_a_points=front,
                           etapes=t["etapes_noms"], citation=t["citation"], reserve=t["reserve"],
                           a=_resume(a_r), b=_resume(b_r), front_a=len(a["front"]) if a else 0,
                           exposition_min_a=min(p["E"] for p in a["front"]) / 100 if a else None,
                           presets=presets, rythme_explicatif=pstar, verdict=v,
                           mois_par_mois={mm: dict(a=par_mois[mm]["a"]["rapide"]["T"] if par_mois[mm]["a"] else None,
                                                   E_a=par_mois[mm]["a"]["rapide"]["E"] / 100
                                                   if par_mois[mm]["a"] else None,
                                                   b=par_mois[mm]["b"]["rapide"]["T"] if par_mois[mm]["b"] else None)
                                          for mm in range(1, 13)},
                           arcs=base["arcs"], lecture_s=base["lecture_s"], calcul_s=base["calcul_s"])
    n = GA.ecrire(g, [x for x in rows if x])
    return dict(synthese=synth, solutions_ecrites=n)


def _resume(p):
    if p is None:
        return None
    return dict(T=p["T"], E_jours=p["E"] / 100, km=p["km"], attente=p["attente"], km_statut=p["km_statut"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sans-import", action="store_true")
    a = ap.parse_args()
    verifier_extraits()
    OUT.mkdir(parents=True, exist_ok=True)
    reseaux = {}
    for code, t in A.TRONCONS.items():
        reseaux.setdefault(t["reseau"], {})[code] = t
    rapport = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), reseaux={})
    with connect() as g:
        if not a.sans_import:
            for net_id, legs in reseaux.items():
                data = construire(net_id, legs)
                rapport["reseaux"][net_id] = dict(importer(g, net_id, legs, data), emprise=data["emprise"],
                                                  arcs=len(data["arcs"]), comptes=data["comptes"],
                                                  secondes_construction=data["secondes"])
                print(net_id, rapport["reseaux"][net_id], flush=True)
        out = calculer(g)
        rapport["neo4j"] = GA.inventaire(g)
    rapport.update(out)
    (OUT / "synthese.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    lignes = []
    for code, s in out["synthese"].items():
        lignes.append(dict(troncon=code, nom=s["nom"], mois=s["mois"], jours_documentes=s["jours_documentes"],
                           a_jours=s["a"]["T"] if s["a"] else None, a_km=s["a"]["km"] if s["a"] else None,
                           a_secs=s["a"]["E_jours"] if s["a"] else None,
                           b_jours=s["b"]["T"] if s["b"] else None, b_km=s["b"]["km"] if s["b"] else None,
                           vitesse_sol_kmj=s["vitesse_sol_kmj"], rythme_base_equivalent_kmj=s["rythme_explicatif"],
                           T_strict=(s["mois_par_mois_strict"][s["mois"]] or {}).get("T"),
                           front=len(s["front_a_points"]), front_supportes=sum(p["supporte"] for p in s["front_a_points"]),
                           **{f"T_{k}": v["a"] for k, v in s["presets"].items()}))
    pd.DataFrame(lignes).to_csv(OUT / "synthese.csv", index=False)
    print(pd.DataFrame(lignes).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
