"""Accès du tableau de bord à l'étude « toute la campagne » : lecture Cypher de l'ordre documenté, des solutions
précalculées (tools/build_campagne.py), des tracés et des contrôles. Aucune écriture, aucun fichier."""
from __future__ import annotations

import streamlit as st

from dashboard.services import graph
from src.graphs import campagne as GK
from src.retro import campagne as K

Q_SOLUTIONS = """
MATCH (:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x:GeoSolution) WHERE x.pace = $p
RETURN x.variant AS variante, x.kind AS nature, properties(x) AS p
"""
Q_PARAMETRES = "MATCH (p:GeoParameters {uid:$net}) RETURN properties(p) AS p"
Q_CONTROLE_TRONCONS = """
UNWIND $rows AS r
MATCH (x:GeoSolution {solution_id:r.id})
MATCH (a:Place {place_id:r.a})-[s:GEO_STEP {scenario:$net}]->(b:Place {place_id:r.b})
RETURN r.code AS troncon, r.mois AS mois, x.days AS jours_reseau, x.km AS km_reseau, s.hours_walk AS hm,
       s.hours_ford AS hg, s.km AS km_relief
"""
Q_OBSERVATIONS = """
MATCH (o:TravelObservation)-[:DOCUMENTS]->(:GeoScenario {scenario_id:$id})
RETURN o.campaign_code AS code, o.citation AS citation, o.excerpt AS extrait ORDER BY o.obs_id
"""
# Paires communes avec les réseaux des tronçons : solution (a) au rythme de 30 km/j, un mois sans neige
TRONCONS = (("A2", "BAB", "SUS", 11), ("A3E", "DRA", "ALC", 6), ("A4", "ORA", "PUR", 10))


def _g():
    g = graph.client()
    if g is None:
        raise RuntimeError("Neo4j est indisponible : démarrer la base.")
    return g


@st.cache_data(ttl=3600, show_spinner=False)
def ordre() -> list[dict]:
    """Lieux de la campagne dans l'ordre documenté : code, nom, rôle, année, lieu, lon, lat, citation."""
    rows = _g().run(GK.Q_ORDRE, id=K.SCENARIO)
    if [r["code"] for r in rows] != K.ORDRE_DOCUMENTE:
        raise RuntimeError("étude de la campagne absente de Neo4j : lancer la construction de la campagne.")
    return [dict(r) for r in rows]


@st.cache_data(ttl=3600, show_spinner=False)
def solutions(rythme: float) -> dict:
    """{(variante, nature): propriétés} : trajectoire, phases (P1…P6), ordre libre ; documenté et optimum."""
    out = {(r["variante"], r["nature"]): dict(r["p"]) for r in _g().run(Q_SOLUTIONS, id=K.SCENARIO, p=float(rythme))}
    if ("trajectoire", "documente") not in out:
        raise RuntimeError(f"aucune solution de la campagne au rythme de {rythme:g} km/j dans Neo4j.")
    return out


@st.cache_data(ttl=3600, show_spinner=False, max_entries=32)
def trace(legs: tuple) -> list:
    return GK.trace(_g(), list(legs))


@st.cache_data(ttl=3600, show_spinner=False, max_entries=32)
def troncons(legs: tuple) -> dict:
    """Tracé (lon, lat) de chaque corridor, séparément : {leg: [(lon, lat), …]} (même requête que trace)."""
    out = {}
    for r in _g().run(GK.Q_TRACE, net=K.RESEAU, legs=list(legs)):
        out[legs[r["i"]]] = list(zip(r["lon"], r["lat"]))
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def parametres() -> dict:
    r = _g().run(Q_PARAMETRES, net=K.RESEAU)
    return dict(r[0]["p"]) if r else {}


@st.cache_data(ttl=3600, show_spinner=False)
def controle_troncons() -> list[dict]:
    """Même paire, deux modèles : optimum (a) du réseau du tronçon et corridor du relief continu (30 km/j)."""
    lieu = {r["code"]: r["lieu"] for r in ordre()}
    rows = [dict(id=f"ALX-{c}:a:m{m:02d}:p30", code=c, mois=m, a=lieu[a], b=lieu[b]) for c, a, b, m in TRONCONS]
    out = []
    for r in _g().run(Q_CONTROLE_TRONCONS, rows=rows, net=K.RESEAU):
        out.append(dict(troncon=r["troncon"], mois=r["mois"], jours_reseau=r["jours_reseau"], km_reseau=r["km_reseau"],
                        jours_relief=K.jours(r["hm"], r["hg"]), km_relief=r["km_relief"]))
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def observations() -> list[dict]:
    return [dict(r) for r in _g().run(Q_OBSERVATIONS, id=K.SCENARIO)]
