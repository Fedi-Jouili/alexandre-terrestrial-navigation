"""Tronçons documentés d'Alexandre : Neo4j (Cypher) → solveur → Neo4j. Aucune entrée du solveur ne vient d'un fichier.

Lecture : tronçon (extrémités, étapes documentées, durée rapportée), paramètres, étapes du réseau (GEO_STEP : heures
de marche et de franchissement, altitude, fractions sèches mensuelles, maille climatique et sa neige). Le rythme de
marche, le mois, le seuil de neige, l'altitude de fermeture et l'activation des fermetures sont des réglages : les
durées d'étape sont recalculées à partir des heures stockées (src/retro/alexandre.jours_au_rythme).
Écriture : solutions (a) optimum physique, (b) optimum par les étapes documentées, (c) trajet documenté (GeoSolution,
reliées au scénario par HAS_SOLUTION).
"""
from __future__ import annotations

import time

from src.geonet import modele as M
from src.retro import alexandre as A
from src.logistics import model as lm

STATUTS = M.STATUTS
Q_TRONCON = """
MATCH (o:Place)<-[:DEPARTS_FROM]-(s:GeoScenario {scenario_id:$id})-[:ARRIVES_AT]->(d:Place),
      (s)-[:USES_PARAMETERS]->(p:GeoParameters)
OPTIONAL MATCH (s)-[v:VIA]->(w:Place)
WITH o, d, s, p, w, v ORDER BY v.order
RETURN o.place_id AS o, d.place_id AS d, s.label AS nom, s.network AS reseau, s.documented_days AS jours,
       s.month AS mois, s.horizon AS horizon, s.caveat AS reserve, s.citation AS citation, s.distance_measurable AS dist,
       [x IN collect(w.place_id) WHERE x IS NOT NULL] AS etapes, p.threshold AS seuil, p.pass AS col, p.snow_speed AS s,
       p.pace_reference AS rythme, p.hours AS h_jour
"""
# Retour en colonnes (une ligne de listes parallèles) : deux fois plus rapide à transférer que 97 000 lignes (A1).
Q_ETAPES = """
MATCH (a:Place)-[r:GEO_STEP {scenario:$net}]->(b:Place)
RETURN collect(a.place_id) AS u, collect(b.place_id) AS v, collect(r.leg) AS leg, collect(r.hours_walk) AS hm,
       collect(r.hours_ford) AS hg, collect(r.alt) AS alt, collect(r.dry) AS sec, collect(r.cell) AS cell
"""
Q_NEIGE = "MATCH (c:ClimateCell) WHERE c.cell_id IN $cells RETURN c.cell_id AS cell, c.snow AS neige"
Q_GEOMETRIE = """
UNWIND $legs AS leg
MATCH ()-[r:GEO_STEP {scenario:$net, leg:leg}]->()
UNWIND range(0, size(r.segments)-1) AS pos
MATCH (x:GeoSegment {uid:r.segments[pos]})
RETURN leg, pos, x.lon AS lon, x.lat AS lat, x.status AS statut, x.km AS km
ORDER BY leg, pos
"""


def charger(g, code: str) -> tuple[dict, list]:
    t = g.run(Q_TRONCON, id="ALX-" + code)
    if len(t) != 1:
        raise ValueError(f"tronçon ALX-{code} absent de Neo4j (lancer tools/build_alexandre.py)")
    c = g.run(Q_ETAPES, net=t[0]["reseau"])[0]
    neige = {r["cell"]: r["neige"] for r in g.run(Q_NEIGE, cells=sorted(set(c["cell"])))}
    steps = [dict(u=u, v=v, leg=k, hm=hm, hg=hg, alt=alt, sec=sec, neige=neige[cell])
             for u, v, k, hm, hg, alt, sec, cell in zip(c["u"], c["v"], c["leg"], c["hm"], c["hg"], c["alt"], c["sec"],
                                                         c["cell"], strict=True)
             if cell in neige]                         # comme la jointure : une étape sans maille climatique est exclue
    steps.sort(key=lambda r: r["leg"])                 # ordre déterministe (départage des égalités du solveur)
    return t[0], steps


def reseau(t: dict, etapes: list, rythme: float, mois: int, seuil: float | None = None, col: float | None = None,
           fermetures: bool = A.FERMETURES_PAR_DEFAUT) -> tuple:
    """Étapes lues → réseau du modèle, au rythme et sous les réglages donnés."""
    seuil = t["seuil"] if seuil is None else seuil
    col = t["col"] if col is None else col
    arcs, frac = [], {}
    for r in etapes:
        neige = [x / seuil for x in r["neige"]]
        ferm = tuple(m + 1 for m in range(12) if neige[m] >= lm.SEUIL_NEIGE and r["alt"] >= col) if fermetures else ()
        j = A.jours_au_rythme(r["hm"], r["hg"], rythme, t["h_jour"])
        arcs.append(lm.Arc(r["leg"], r["u"], r["v"], "étape", "tronçon d'Alexandre", float(j), float(r["alt"]), (),
                           (tuple(neige),), fermeture=ferm))
        frac[r["leg"]] = r["sec"]
    net = M.ReseauGeo("ALX-" + t["reseau"], arcs, {}, {}, {}, t["o"], t["d"], {})
    return net, frac


def geometrie(g, net_id: str, legs: list) -> dict:
    parts = {}
    for r in g.run(Q_GEOMETRIE, net=net_id, legs=sorted(set(legs))):
        parts.setdefault(r["leg"], []).append(r)
    return parts


def trace(point: dict, parts: dict) -> dict:
    km = {s: 0.0 for s in STATUTS}
    coords = []
    for k in point["arcs"]:
        for r in parts[k]:
            c = list(zip(r["lon"], r["lat"]))
            coords.extend(c[1:] if coords else c)
            km[r["statut"]] += r["km"]
    return dict(point, coords=coords, km=round(sum(km.values()), 1), km_statut={k: round(v, 1) for k, v in km.items()})


def resoudre(g, code: str, rythme: float = A.RYTHME_REFERENCE, mois: int | None = None, seuil=None, col=None,
             fermetures: bool = A.FERMETURES_PAR_DEFAUT, etapes_documentees: bool = True,
             budget_jours_secs: float | None = None, snow_speed: float | None = None, charge=None) -> dict:
    """Solutions (a) et (b) au rythme et au mois demandés, lues et calculées depuis Neo4j."""
    t0 = time.perf_counter()
    t, steps = charge if charge is not None else charger(g, code)
    mois = t["mois"] if mois is None else mois
    net, frac = reseau(t, steps, rythme, mois, seuil, col, fermetures)
    sc = M.scenario(mois, horizon=t["horizon"], s=t["s"] if snow_speed is None else snow_speed, attente=True)
    lecture = time.perf_counter() - t0
    a = A.resoudre(net, frac, sc)
    b = A.resoudre(net, frac, sc, t["etapes"]) if (t["etapes"] and etapes_documentees) else None
    legs = [k for r in (a, b) if r for p in r["points"] for k in p["arcs"]]
    parts = geometrie(g, t["reseau"], legs) if legs else {}

    def choisir(r):
        if not r or not r["points"]:
            return None
        pts = [trace(p, parts) for p in r["points"]]
        if budget_jours_secs is not None:
            ok = [p for p in pts if p["E"] / 100 <= budget_jours_secs]
            return dict(rapide=pts[0], choix=ok[0] if ok else None, front=pts)
        return dict(rapide=pts[0], choix=pts[0], front=pts)
    return dict(code=code, troncon=t, mois=mois, rythme=rythme, seuil=seuil or t["seuil"], col=col or t["col"],
                fermetures=fermetures, a=choisir(a), b=choisir(b), lecture_s=round(lecture, 2),
                calcul_s=round(time.perf_counter() - t0 - lecture, 2), arcs=len(net.arcs))


def rythme_explicatif(g, code: str, mois: int, charge, rythmes=range(6, 41),
                      fermetures: bool = A.FERMETURES_PAR_DEFAUT) -> float | None:
    """Plus grand rythme (km/j, pas de 1) pour lequel l'optimum physique dure au moins la durée documentée."""
    t, steps = charge
    garde = None
    for r in rythmes:
        net, frac = reseau(t, steps, float(r), mois, fermetures=fermetures)
        sc = M.scenario(mois, horizon=max(t["horizon"], 3 * t["jours"]), s=t["s"], attente=True)
        x = A.resoudre(net, frac, sc)
        if x["points"] and x["points"][0]["T"] >= t["jours"]:
            garde = float(r)
    return garde


Q_SOLUTION = """
UNWIND $rows AS row
MATCH (s:GeoScenario {scenario_id:row.scenario_id})
MERGE (x:GeoSolution {solution_id:row.solution_id}) SET x += row
MERGE (s)-[:HAS_SOLUTION]->(x)
RETURN count(x) AS n
"""


def ecrire(g, rows: list) -> int:
    return g.scalar(Q_SOLUTION, rows=rows) if rows else 0


INVENTAIRE = {   # éléments de cette analyse dans la base (tools/build_alexandre.py, tools/neo4j_validate.py)
    "GeoScenario": "MATCH (s:GeoScenario) WHERE s.scenario_id STARTS WITH 'ALX-' RETURN count(s)",
    "GeoParameters": "MATCH (p:GeoParameters) WHERE p.uid STARTS WITH 'ALX-' RETURN count(p)",
    "GeoSegment": "MATCH (x:GeoSegment) WHERE x.uid STARTS WITH 'ALX-' RETURN count(x)",
    "GeoSolution": "MATCH (x:GeoSolution) WHERE x.solution_id STARTS WITH 'ALX-' RETURN count(x)",
    "TravelObservation": "MATCH (o:TravelObservation) WHERE o.obs_id STARTS WITH 'AX' RETURN count(o)",
    "Place": "MATCH (p:Place) WHERE p.alexander_extension RETURN count(p)",
    "GEO_STEP": "MATCH ()-[r:GEO_STEP]->() WHERE r.scenario STARTS WITH 'ALX-' RETURN count(r)",
    "USES_SEGMENT": "MATCH (p:GeoParameters)-[r:USES_SEGMENT]->() WHERE p.uid STARTS WITH 'ALX-' RETURN count(r)",
    "USES_SOURCE": "MATCH (p:GeoParameters)-[r:USES_SOURCE]->() WHERE p.uid STARTS WITH 'ALX-' RETURN count(r)",
    "USES_PARAMETERS": "MATCH (s:GeoScenario)-[r:USES_PARAMETERS]->() WHERE s.scenario_id STARTS WITH 'ALX-' "
                       "RETURN count(r)",
    "DEPARTS_FROM": "MATCH (s:GeoScenario)-[r:DEPARTS_FROM]->() WHERE s.scenario_id STARTS WITH 'ALX-' RETURN count(r)",
    "ARRIVES_AT": "MATCH (s:GeoScenario)-[r:ARRIVES_AT]->() WHERE s.scenario_id STARTS WITH 'ALX-' RETURN count(r)",
    "VIA": "MATCH (s:GeoScenario)-[r:VIA]->() WHERE s.scenario_id STARTS WITH 'ALX-' RETURN count(r)",
    "HAS_SOLUTION": "MATCH (s:GeoScenario)-[r:HAS_SOLUTION]->() WHERE s.scenario_id STARTS WITH 'ALX-' RETURN count(r)",
    "FROM_SOURCE": "MATCH (o:TravelObservation)-[r:FROM_SOURCE]->() WHERE o.obs_id STARTS WITH 'AX' RETURN count(r)",
    "DOCUMENTS": "MATCH (o:TravelObservation)-[r:DOCUMENTS]->() WHERE o.obs_id STARTS WITH 'AX' RETURN count(r)",
}


def inventaire(g) -> dict:
    return {k: int(g.scalar(q)) for k, q in INVENTAIRE.items()}
