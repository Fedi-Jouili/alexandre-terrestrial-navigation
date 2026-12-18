"""Vérification numérique INDÉPENDANTE des trajectoires affichées par le dashboard.

- Données lues dans Neo4j par mes propres requêtes Cypher (pas celles du projet, pas son adaptateur).
- Solveur écrit ici : exploration EXHAUSTIVE de l'espace des états (nœud, jour, eau, vivres, déficit), sans règle de
  dominance (seuls les doublons exacts sont fusionnés). Règles du protocole relues dans la documentation du modèle :
  vitesse 30 km/j, f = 1, m = 1, neige -> vitesse × s (0,5) si le mois du jour de départ est enneigé ; durée = max(1, ⌈km/v⌉) ;
  arc interdit si le mois du jour de départ est fermé ; eau emportée 4 j (déficit = jours de marche sans eau), vivres 30 j
  (contrainte dure) ; plein à l'arrivée sur une étape qui offre la ressource (« inconnu » = absente) ; attente d'un jour
  possible à une étape ; mois de 30 jours.
- Résultat : pour chaque date d'arrivée possible, le déficit minimal ; puis l'ensemble non dominé (arrivée, déficit).
"""
import json, math, sys, time
sys.path.insert(0, ".")
from src.graphs.neo4j_kg import driver

def lire(drv, nid):
    with drv.session() as s:
        n = s.run("MATCH (n:Network {net_id:$id}) RETURN n.origine AS o, n.destination AS d, n.horizon AS h, n.mois AS m", id=nid).single()
        v = s.run("MATCH (v:NetVehicle)-[:IN_NETWORK]->(:Network {net_id:$id}) RETURN v.vitesse_km_j AS v, v.autonomie_eau_j AS W, v.autonomie_vivres_j AS F", id=nid).single()
        nodes = {r["id"]: (r["eau"], r["viv"]) for r in s.run("MATCH (x:NetNode)-[:IN_NETWORK]->(:Network {net_id:$id}) RETURN x.node_id AS id, x.eau AS eau, x.vivres AS viv", id=nid)}
        arcs = s.run("MATCH (l:NetLeg)-[:IN_NETWORK]->(:Network {net_id:$id}) MATCH (l)-[:DEPARTS_FROM]->(a), (l)-[:ARRIVES_AT]->(b) RETURN l.leg_id AS leg, a.node_id AS de, b.node_id AS vers, l.km AS km", id=nid).data()
        cons = s.run("MATCH (l:NetLeg {net_id:$id})-[s:SUBJECT_TO]->(k:NetConstraint) RETURN l.leg_id AS leg, k.c_id AS c, k.type AS type, s.mois AS mois", id=nid).data()
    return dict(o=n["o"], d=n["d"], H=n["h"], mois=n["m"], v=v["v"], W=v["W"], F=v["F"], nodes=nodes, arcs=arcs, cons=cons)

def resoudre(D, mois0, s_neige=0.5, sans=(), attente=True, dcap=80):
    neige = {}; ferm = {}
    for c in D["cons"]:
        if c["c"] in sans: continue
        if c["type"] == "neige": neige.setdefault(c["leg"], set()).update(c["mois"])
        if c["type"] == "fermeture": ferm.setdefault(c["leg"], set()).update(c["mois"])
    W, F, H, v = D["W"], D["F"], D["H"], D["v"]
    mois = lambda t: (mois0 - 1 + t // 30) % 12 + 1
    eau = lambda n: D["nodes"][n][0] == "oui"; viv = lambda n: D["nodes"][n][1] == "oui"
    out = {}
    for a in D["arcs"]: out.setdefault(a["de"], []).append(a)
    layers = {0: {(D["o"], W, F, 0): None}}   # état -> (état précédent, t précédent, action)
    best = {}   # arrivée -> (déficit, chemin)
    for t in range(H + 1):
        cur = layers.pop(t, None)
        if not cur: continue
        for st, prev in cur.items():
            node, w, f, d = st
            if node == D["d"]:
                if t not in best or d < best[t][0]:
                    # reconstitution du chemin
                    legs, p, tt = [], prev, t
                    while p:
                        pst, pt, act = p
                        if act != "attente": legs.append(act)
                        p = layers_hist[pt][pst]
                    best[t] = (d, list(reversed(legs)))
                continue
            for a in out.get(node, []):
                M = mois(t)
                if M in ferm.get(a["leg"], ()): continue
                vv = v * (s_neige if M in neige.get(a["leg"], ()) else 1.0)
                tau = max(1, math.ceil(a["km"] / vv - 1e-9))
                if t + tau > H or f < tau: continue
                d2 = d + max(0, tau - w)
                if d2 > dcap: continue
                w2 = W if eau(a["vers"]) else max(0, w - tau)
                f2 = F if viv(a["vers"]) else f - tau
                layers.setdefault(t + tau, {}).setdefault((a["vers"], w2, f2, d2), (st, t, a["leg"]))
            if attente and t + 1 <= H:
                if not viv(node) and f < 1: continue
                d2 = d + (0 if eau(node) or w >= 1 else 1)
                w2 = W if eau(node) else max(0, w - 1)
                f2 = F if viv(node) else f - 1
                layers.setdefault(t + 1, {}).setdefault((node, w2, f2, d2), (st, t, "attente"))
        layers_hist[t] = cur
    front, dmin = [], math.inf
    for t in sorted(best):
        if best[t][0] < dmin:
            front.append((t, best[t][0], best[t][1])); dmin = best[t][0]
    return front

layers_hist = {}
CAS = [("NET-SIMPLE", 1, ()), ("NET-SAISON", 1, ()), ("NET-SAISON", 3, ()), ("NET-SAISON", 7, ()), ("NET-SAISON", 1, ("K-FERM",)),
       ("NET-PARETO", 1, ()), ("NET-INCOMPATIBLE", 1, ()), ("NET-INCOMPATIBLE", 1, ("K-FERM-X",)), ("NET-RESSOURCES", 1, ()),
       ("NET-DYN", 1, ()), ("NET-G16-2", 1, ()), ("NET-G16-2", 7, ()), ("NET-G20-1", 1, ()), ("NET-G20-1", 7, ())]
drv = driver(); res = []
for nid, m, sans in CAS:
    D = lire(drv, nid); layers_hist = {}
    t0 = time.perf_counter(); fr = resoudre(D, m, sans=sans); sec = time.perf_counter() - t0
    r = dict(reseau=nid, mois=m, contraintes_retirees=list(sans), front=[(a, b) for a, b, _ in fr], chemin_duree_min=fr[0][2] if fr else None,
             chemin_deficit_min=fr[-1][2] if fr else None, faisable=bool(fr), secondes=round(sec, 2))
    res.append(r); print(json.dumps(r, ensure_ascii=False))
# variante NET-DYN avec la fermeture de d1 (même modification que le bouton, simulée EN MÉMOIRE ici)
D = lire(drv, "NET-DYN"); D["cons"].append(dict(leg="d1", c="K-DYN-FERMETURE", type="fermeture", mois=list(range(1, 13)))); layers_hist = {}
fr = resoudre(D, 1); r = dict(reseau="NET-DYN + fermeture d1 (en mémoire)", mois=1, front=[(a, b) for a, b, _ in fr], chemin_duree_min=fr[0][2]); res.append(r); print(json.dumps(r, ensure_ascii=False))
drv.close()
json.dump(res, open("suivi/Dashboard_Evaluation/evidence/verification_independante_trajectoires.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
