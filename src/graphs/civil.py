"""Scénarios civils. Les entrées, les contraintes et le détail des parcours viennent de Cypher."""
from __future__ import annotations

import math
import time
from types import SimpleNamespace

from src.geonet import bicritere as B, modele as M
from src.logistics import model as lm
from src.graphs.temps_civil import bilan, diagnostic

CODES = ("S1", "S2", "S3", "X1")
MOIS = (1, 4, 7, 10)
Q_PARAM = """
MATCH (o:Place)<-[:DEPARTS_FROM]-(s:GeoScenario {scenario_id:$id})-[:ARRIVES_AT]->(d:Place),
      (s)-[:USES_PARAMETERS]->(p:GeoParameters)
WHERE p.ready AND $month IN p.months
RETURN o.place_id AS o, d.place_id AS d, s.label AS nom, s.kind AS nature,
       p.horizon AS horizon, p.threshold AS seuil, p.pass AS col, p.speed AS facteur,
       p.expected AS nombre, p.fingerprint AS gel, p.hours AS heures, p.kappa AS kappa
"""
Q_ARCS = """
MATCH (a:Place)-[r:GEO_STEP {scenario:$id}]->(b:Place)
MATCH (c:ClimateCell {cell_id:r.cell})
WHERE size(c.snow)=12 AND (NOT $base OR r.active)
RETURN a.place_id, b.place_id, r.leg, r.days, r.alt, r.dry,
       [i IN range(0,11) WHERE c.snow[i] >= $threshold | i+1] AS snowy,
       [i IN range(0,11) WHERE c.snow[i] >= $threshold AND r.alt >= $pass | i+1] AS closed, r.hours
"""
# PROFILE sur les graphes de référence. Pour S1, le plan général demande moins de lectures.
Q_ARCS_INDEX = Q_ARCS.replace(
    "MATCH (c:ClimateCell",
    "USING INDEX r:GEO_STEP(scenario,leg)\nWHERE r.leg IS NOT NULL\nMATCH (c:ClimateCell",
)


def requete_arcs(code, base):
    """Conserver le plan général pour les variantes non mesurées et les gros graphes."""
    return Q_ARCS_INDEX if base and code in ("S2", "S3", "X1") else Q_ARCS


Q_GEOMETRIE = """
UNWIND $legs AS leg
MATCH ()-[r:GEO_STEP {scenario:$id,leg:leg}]->()
UNWIND range(0,size(r.segments)-1) AS pos
MATCH (x:GeoSegment {uid:r.segments[pos]})
RETURN leg,pos,x.lon AS lon,x.lat AS lat,x.status AS statut,x.source AS source,
       x.period AS periode,x.course AS trace,x.km AS km,x.alt AS alt
ORDER BY leg,pos
"""


def charger(g, code, mois, col=None, seuil=None, facteur=None):
    if code not in CODES or mois not in MOIS:
        raise ValueError("scénario ou mois hors protocole")
    ident = "GEO-" + code
    rows = g.run(Q_PARAM, id=ident, month=mois)
    if len(rows) != 1:
        raise ValueError("réseau civil absent ou import incomplet")
    p = rows[0]
    col = p["col"] if col is None else col
    seuil = p["seuil"] if seuil is None else seuil
    facteur = p["facteur"] if facteur is None else facteur
    if col not in (1800, 2200, 2600) or seuil not in (0.5, 1, 2) or facteur not in (0.3, 0.5, 0.7):
        raise ValueError("paramètres hors grille de sensibilité")
    base = seuil == p["seuil"] and col == p["col"] and facteur == p["facteur"]
    arcs, frac, horaires = [], {}, {}
    with g.driver.session(database=g.database) as session:
        result = session.run(requete_arcs(code, base), {"id": ident, "threshold": seuil, "pass": col, "base": base})
        for row in result:
            u, v, k, d, a, f, neige, ferm, heures = row.values()
            if not k or k in frac or d < 1 or len(f) != 12 or not all(0 <= x <= 1 for x in f):
                raise ValueError("étape dupliquée ou incomplète")
            frac[k] = f
            if heures is not None:
                horaires[k] = (heures, d)
            alertes = tuple(int(i in neige) for i in range(1, 13))
            arcs.append(lm.Arc(k, u, v, "étape", "simulation civile", d, a, (), (alertes,), fermeture=tuple(ferm)))
    if len(arcs) != p["nombre"][int(base)]:
        raise ValueError("effectif des étapes incohérent, vérifier l'import et les cellules de neige")
    arcs.sort(key=lambda x: int(x.leg_id[1:]))
    net = M.ReseauGeo(code, arcs, {}, {}, {}, p["o"], p["d"], {})
    net.horaires = horaires
    sc = M.scenario(mois, horizon=p["horizon"], s=facteur, attente=True)
    # Unité de M1 ici = un jour d'étape. Les besoins alimentaires ne sont pas activés.
    return p, net, sc, SimpleNamespace(vitesse=1.0), frac


def geometries(g, code, legs):
    parts = {}
    for r in g.run(Q_GEOMETRIE, id="GEO-" + code, legs=sorted(set(legs))):
        a = parts.setdefault(r.pop("leg"), [])
        if len(a) != r.pop("pos"):
            raise ValueError("séquence de segments rompue")
        a.append(r)
    if set(parts) != set(legs):
        raise ValueError("géométrie indisponible")
    return parts


def parcours(point, parts):
    km = {s: 0.0 for s in M.STATUTS}
    coords, segments = [], []
    for k in point["arcs"]:
        for r in parts[k]:
            c = list(zip(r["lon"], r["lat"], strict=True))
            if not c or (coords and coords[-1] != c[0]):
                raise ValueError("géométrie discontinue")
            coords.extend(c[1:] if coords else c)
            km[r["statut"]] += r["km"]
            segments.append(r)
    return dict(**point, coords=coords, km=round(sum(km.values()), 1), composition=km, segments=segments)


def resoudre(g, code, mois, col=None, seuil=None, facteur=None, budget=None):
    if budget is not None and (not math.isfinite(budget) or budget < 0):
        raise ValueError("budget d'exposition invalide")
    debut = time.perf_counter()
    p, net, sc, b, frac = charger(g, code, mois, col, seuil, facteur)
    t = time.perf_counter()
    front = B.front_pd(net, sc, b, frac)["points"]
    tot = B.plus_tot(net, sc, b)
    if tot != (front[0]["T"] if front else None):
        raise ValueError("désaccord entre Dijkstra et la programmation dynamique")
    calc = time.perf_counter() - t
    parts = geometries(g, code, [k for x in front for k in x["arcs"]]) if front else {}
    points = [parcours(x, parts) for x in front]
    for x in points:
        x["horaire"] = bilan(x, net.horaires, p["heures"])
    choix = next((x for x in points if budget is None or x["E"]/100 <= budget), None)
    return dict(code=code, mois=mois, param=p, arcs=len(net.arcs), lecture=t-debut, calcul=calc,
                motif=diagnostic(net, front, choix), dijkstra=tot, points=points, choix=choix, statut="optimal" if choix else "infaisable",
                col=p["col"] if col is None else col, seuil=p["seuil"] if seuil is None else seuil,
                facteur=sc.s, budget=budget)
