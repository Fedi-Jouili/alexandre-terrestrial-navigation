"""Import local idempotent des réseaux civils et comparaison des fronts avec la référence gelée."""
from __future__ import annotations

import argparse
import gc
import gzip
import heapq
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from src.geodata import neo4j_geo as geo
from src.geonet import bicritere as B
from src.graphs import civil
from src.graphs.neo4j_client import connect
from tools.reference_geo import verifier_reference as verifier
from tools.neo4j_validate import counts as inventaire
from tools.run_geo_confirmatoire import BASE, S_NEIGE

RAPPORT = ROOT / "neo4j/validation/civil.json"
DDL = [
    "CREATE CONSTRAINT geo_parameters_id IF NOT EXISTS FOR (p:GeoParameters) REQUIRE p.uid IS UNIQUE",
    "CREATE CONSTRAINT geo_segment_id IF NOT EXISTS FOR (x:GeoSegment) REQUIRE x.uid IS UNIQUE",
    "CREATE CONSTRAINT geo_step_id IF NOT EXISTS FOR ()-[r:GEO_STEP]-() REQUIRE r.uid IS UNIQUE",
    "CREATE INDEX geo_step_scenario IF NOT EXISTS FOR ()-[r:GEO_STEP]-() ON (r.scenario,r.leg)",
]
SEG = """
UNWIND $rows AS row
MATCH (s:GeoScenario {scenario_id:$id})
MERGE (x:GeoSegment {uid:row.uid}) SET x += row
MERGE (s)-[:USES_SEGMENT]->(x)
RETURN count(*) AS n"""
STEP = """
UNWIND $rows AS row
MATCH (a:Place {place_id:row.u}), (b:Place {place_id:row.v})
MERGE (a)-[r:GEO_STEP {uid:row.uid}]->(b)
SET r += row, r.scenario=$id
RETURN count(*) AS n"""


def tables():
    t = {k: pd.read_csv(geo.DOSSIER / (k + ".csv"), keep_default_na=False) for k in geo.REQUETES}
    erreurs = geo.controler(t, set(t["nodes_source"].source_id))
    if erreurs:
        raise ValueError(erreurs)
    return t


def distance(arcs, origine, inverse=False):
    adj = {}
    for a in arcs:
        u, v = a["de"], a["vers"]
        if inverse:
            u, v = v, u
        adj.setdefault(u, []).append((v, a["jours"]))
    d, tas = {origine: 0}, [(0, origine)]
    while tas:
        t, u = heapq.heappop(tas)
        if d[u] != t:
            continue
        for v, j in adj.get(u, []):
            if t+j < d.get(v, B.INF):
                d[v] = t+j
                heapq.heappush(tas, (t+j, v))
    return d


def charger_entrees(f):
    # Le détail des coordonnées est déjà dans le graphe fin. La lecture par
    # blocs évite de le répliquer pour chacun des chemins du graphe d'étapes.
    import re
    patron = re.compile(rb'"coords": \[.*?\]\], "sources": ', re.S)
    buf, morceaux = b"", []
    with gzip.open(f, "rb") as h:
        while chunk := h.read(2**20):
            buf += chunk
            i = buf.rfind(b'}, {')
            if i > 0:
                morceaux.append(patron.sub(b'"sources": ', buf[:i]))
                buf = buf[i:]
    morceaux.append(patron.sub(b'"sources": ', buf))
    return json.loads(b"".join(morceaux))


def lots(g, query, ident, items):
    batch = []
    n = 0
    def ecrire():
        if g.scalar(query, id=ident, rows=batch) != len(batch):
            raise ValueError("extrémité de relation manquante")
    for row in items:
        batch.append(row)
        n += 1
        if len(batch) == 600:
            ecrire()
            batch.clear()
    if batch:
        ecrire()
    return n


def importer_reseau(g, code, gel):
    ident = "GEO-" + code
    dossier = geo.CONF / code
    r = json.loads((dossier/"resultats.json").read_text(encoding="utf-8"))
    with gzip.open(dossier/"reseau.json.gz", "rt", encoding="utf-8") as h:
        res = json.load(h)
    if r["gel"] != gel or res["gel"] != gel or res["comptes"]["points_eau"]:
        raise ValueError("réseau incompatible avec le gel")
    data = charger_entrees(dossier/"entrees.json.gz")
    et, fr = data["et"], data["fractions"]
    actifs = {a["leg_id"] for a in B.elaguer(et, BASE.seuil_neige, fr)["arcs"]}
    # La neige ne réduit jamais la durée. Cette borne préserve tout chemin
    # réalisable sous les réglages interactifs, y compris les attentes.
    amont = distance(et["arcs"], r["o"])
    aval = distance(et["arcs"], r["d"], True)
    arcs = [a for a in et["arcs"] if amont.get(a["de"], B.INF) + a["jours"]
            + aval.get(a["vers"], B.INF) <= r["horizon"]]
    if not arcs:
        # Garder les deux composantes pour que le solveur constate la coupure.
        arcs = et["arcs"]
    zones = {z["zone_id"]: f'clim2deg:{z["lat"]:+.1f}:{z["lon"]:+.1f}' for z in et["zones"]}
    cellules = [dict(cell=zones[z["zone_id"]], snow=z["neige"]) for z in et["zones"]]
    if g.scalar("UNWIND $cells AS row MATCH (c:ClimateCell {cell_id:row.cell}) SET c.snow=row.snow RETURN count(c)",
                cells=cellules) != len(cellules):
        raise ValueError("cellules POWER incomplètes")
    params = dict(horizon=r["horizon"], months=list(civil.MOIS), threshold=BASE.seuil_neige,
                  speed=S_NEIGE, hours=BASE.h_jour, kappa=BASE.kappa, fingerprint=gel,
                  expected=[len(arcs), sum(a["leg_id"] in actifs for a in arcs)])
    params["pass"] = BASE.alt_col
    g.run("""MATCH (s:GeoScenario {scenario_id:$id}) MERGE (p:GeoParameters {uid:$id})
        SET p += $params, p.ready=false MERGE (s)-[:USES_PARAMETERS]->(p)
        WITH p MATCH (src:Source) WHERE src.source_id IN $sources
        MERGE (p)-[:USES_SOURCE]->(src)""", id=ident, params=params,
          sources=["pleiades", "gmted2010", "worldclim_21", "nasa_power_grille", "awmc"])
    def segments():
        for i in sorted({j for a in arcs for j in a["liens"]}):
            x = res["liens"][i]
            lon, lat = zip(*x["coords"])
            yield dict(uid=f"{ident}/{i}", status=x["statut_liaison"], period=x["code_periode"],
                       source=x["source"], course=x["sous_classe"], lon=list(lon), lat=list(lat),
                       km=x["km"], alt=x["alt_max"], kind=x["classe"])

    def etapes():
        for a in arcs:
            k = a["leg_id"]
            yield dict(uid=ident+"/"+k, u=a["de"], v=a["vers"], leg=k, days=a["jours"], hours=a["heures"], alt=a["alt_max"],
                       active=k in actifs, cell=zones[a["zone_id"]], dry=fr[k],
                       segments=[f"{ident}/{j}" for j in a["liens"]])
    ns = lots(g, SEG, ident, segments())
    na = lots(g, STEP, ident, etapes())
    parcours = [dict(uid=f"{ident}:base:m{int(m):02d}:r{i}", legs=p["arcs"], dates=p["departs"])
                for m, front in r["base"]["mois"].items() for i,p in enumerate(front["points"])]
    lots(g, """UNWIND $rows AS row MATCH (x:GeoSolution {solution_id:row.uid,scenario_id:$id})
        SET x.legs=row.legs, x.departures=row.dates RETURN count(x)""", ident, parcours)
    g.run("MATCH (p:GeoParameters {uid:$id}) SET p.ready=true", id=ident)
    return dict(etapes=na, segments=ns, admissibles_base=params["expected"][1])


def controler(g, code):
    dossier = geo.CONF / code
    r = json.loads((dossier/"resultats.json").read_text(encoding="utf-8"))
    features = json.loads((dossier/"itineraires.geojson").read_text(encoding="utf-8"))["features"]
    check = {}
    for m in civil.MOIS:
        x = civil.resoudre(g, code, m)
        expected = r["base"]["mois"][str(m)]["points"]
        pts = x["points"]
        for p, q in zip(pts, expected, strict=True):
            for k in ("T", "E", "arcs", "departs", "attente"):
                if p[k] != q[k]:
                    raise ValueError((code, m, k, p[k], q[k]))
        coords = [f["geometry"]["coordinates"] for f in features if f["properties"]["mois"] == m]
        if [list(map(list, p["coords"])) for p in pts] != coords:
            raise ValueError("tracés discordants")
        check[str(m)] = dict(points=len(pts), statut=x["statut"], lecture_s=round(x["lecture"], 3),
                             calcul_s=round(x["calcul"], 3), identique=True)
    return check


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true", help="relecture seule après redémarrage")
    ap.add_argument("--double", action="store_true", help="tester l'idempotence")
    ap.add_argument("codes", nargs="*")
    a = ap.parse_args()
    gel = verifier()
    if not a.verifier:
        # Réexporter seulement les quatre tables dépendantes des sorties.
        scen, sols = geo.scenarios_et_solutions()
        pd.DataFrame(scen).to_csv(geo.DOSSIER / "nodes_scenario.csv", index=False)
        pd.DataFrame(sols).to_csv(geo.DOSSIER / "nodes_solution.csv", index=False)
        pd.DataFrame([dict(scenario_id=x["scenario_id"], code=h[0])
                      for x in scen for h in geo.HYPOTHESES]).to_csv(
                          geo.DOSSIER / "rels_scenario_hypothesis.csv", index=False)
        ids = {x["scenario_id"] for x in scen}
        pd.DataFrame([dict(obs_id=o, scenario_id="GEO-"+k) for o,k in geo.VALIDE.items()
                      if "GEO-"+k in ids]).to_csv(geo.DOSSIER / "rels_observation_scenario.csv", index=False)
    t = tables()
    codes = a.codes or list(civil.CODES)
    if not set(codes) <= set(civil.CODES):
        raise ValueError("code non autorisé")
    rapport = dict(gel=gel, reseaux={}, comparaisons={})
    with connect() as g:
        if not a.verifier:
            for tour in range(2 if a.double else 1):
                for q in DDL:
                    g.run(q)
                geo.importer(g.driver, t)
                for code in codes:
                    print("Import", tour+1, code, flush=True)
                    rapport["reseaux"][code] = importer_reseau(g, code, gel)
                    gc.collect()
                counts = g.status()
                detail = inventaire(g)
                if tour and (counts != rapport["comptes"] or detail != rapport["inventaire"]):
                    raise ValueError("réimport non idempotent")
                rapport["inventaire"] = detail
                rapport["comptes"] = counts
                print(counts, flush=True)
            rapport["double_import"] = a.double
        for code in codes:
            rapport["comparaisons"][code] = controler(g, code)
            print(code, rapport["comparaisons"][code], flush=True)
    nom = "civil_persistance.json" if a.verifier else "civil.json"
    path = RAPPORT.with_name(nom if not a.codes else "essai_" + nom)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
