"""Inspection en LECTURE SEULE de Neo4j (évaluation indépendante du dashboard)."""
import json, sys, time
sys.path.insert(0, ".")
from src.graphs.neo4j_kg import driver
out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S")}
drv = driver()
with drv.session() as s:
    out["version"] = s.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] AS v, edition").data()
    out["noeuds"] = s.run("MATCH (n) RETURN count(n) AS n").single()["n"]
    out["relations"] = s.run("MATCH ()-[r]->() RETURN count(r) AS n").single()["n"]
    out["labels"] = {r["l"]: r["n"] for r in s.run("MATCH (n) UNWIND labels(n) AS l RETURN l, count(*) AS n ORDER BY n DESC")}
    out["types_relations"] = {r["t"]: r["n"] for r in s.run("MATCH ()-[r]->() RETURN type(r) AS t, count(*) AS n ORDER BY n DESC")}
    sujet = ["Ship", "Port", "Regulation", "WeatherZone", "Route", "Leg"]
    out["labels_du_sujet"] = {l: out["labels"].get(l, 0) for l in sujet}
    out["equivalents_experimentaux"] = {l: out["labels"].get(l, 0) for l in ["Network", "NetVehicle", "NetNode", "NetLeg", "NetRoute", "NetZone", "NetConstraint"]}
    out["relations_du_sujet"] = {t: out["types_relations"].get(t, 0) for t in ["DEPARTS_FROM", "ARRIVES_AT", "CROSSES", "SUBJECT_TO", "APPLIES_TO"]}
    out["relations_du_sujet_par_paire"] = s.run(
        "MATCH (a)-[r]->(b) WHERE type(r) IN ['DEPARTS_FROM','ARRIVES_AT','CROSSES','SUBJECT_TO','APPLIES_TO'] "
        "RETURN type(r) AS rel, labels(a)[0] AS de, labels(b)[0] AS vers, count(*) AS n ORDER BY rel, n DESC").data()
    out["reseaux"] = s.run("MATCH (n:Network) OPTIONAL MATCH (x)-[:IN_NETWORK]->(n) "
                           "RETURN n.net_id AS net_id, n.nom AS nom, n.version AS version, n.topologie AS topologie, count(x) AS membres ORDER BY net_id").data()
    out["netdyn_contraintes"] = s.run("MATCH (l:NetLeg {net_id:'NET-DYN'})-[s:SUBJECT_TO]->(k:NetConstraint) RETURN l.leg_id AS arc, k.c_id AS c, s.mois AS mois").data()
    out["netroutes"] = s.run("MATCH (r:NetRoute) RETURN r.uid AS uid, r.net_id AS net ORDER BY uid").data()
    out["melange_hist_exp"] = s.run(
        "MATCH (a)-[r]-(b) WHERE any(l IN labels(a) WHERE l STARTS WITH 'Net' OR l='Network') "
        "AND NOT any(l IN labels(b) WHERE l STARTS WITH 'Net' OR l='Network') RETURN labels(a)[0] AS exp, type(r) AS rel, labels(b)[0] AS autre, count(*) AS n").data()
drv.close()
p = "suivi/Dashboard_Evaluation/evidence/neo4j_etat_initial.json"
open(p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1, default=str))
print(json.dumps({k: out[k] for k in ("version", "noeuds", "relations", "labels_du_sujet", "equivalents_experimentaux", "relations_du_sujet", "netdyn_contraintes", "melange_hist_exp")}, ensure_ascii=False, default=str))
print(len(out["reseaux"]), "réseaux ;", [(r["net_id"], r["version"]) for r in out["reseaux"]])
print("netroutes", len(out["netroutes"]))
for r in out["relations_du_sujet_par_paire"]: print(r)
