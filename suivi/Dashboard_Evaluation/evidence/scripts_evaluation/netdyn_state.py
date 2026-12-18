import json, sys, time
sys.path.insert(0, ".")
from src.graphs.neo4j_kg import driver
drv = driver()
with drv.session() as s:
    v = s.run("MATCH (n:Network {net_id:'NET-DYN'}) RETURN n.version AS v").single()["v"]
    c = s.run("MATCH (l:NetLeg {net_id:'NET-DYN'})-[s:SUBJECT_TO]->(k:NetConstraint) RETURN l.leg_id AS arc, k.c_id AS c, k.type AS type, s.mois AS mois, k.source AS source ORDER BY arc, c").data()
    r = s.run("MATCH (r:NetRoute) RETURN r.uid AS uid, r.arrivee_jour AS arr").data()
    n = s.run("MATCH (n) RETURN count(n) AS n").single()["n"]; m = s.run("MATCH ()-[r]->() RETURN count(r) AS n").single()["n"]
drv.close()
print(json.dumps(dict(moment=sys.argv[1] if len(sys.argv) > 1 else "", heure=time.strftime("%H:%M:%S"), version=v, noeuds=n, relations=m,
                      fermetures=[x for x in c if x["type"] == "fermeture"], autres_contraintes=len([x for x in c if x["type"] != "fermeture"]), netroutes=r), ensure_ascii=False))
