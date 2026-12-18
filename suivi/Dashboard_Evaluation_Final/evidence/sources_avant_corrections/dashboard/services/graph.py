"""Accès du dashboard à Neo4j : connexion réelle si possible, sinon repli EXPLICITE sur l'export vérifié.

Jamais de connexion simulée : l'état affiché vient d'un appel réel (verify_connectivity) ; en cas d'échec, les
pages le disent et ne montrent que les résultats de la dernière validation (neo4j/validation/), datés.
"""
from __future__ import annotations

import time

import pandas as pd
import streamlit as st

from src.graphs.neo4j_client import GraphClient, Neo4jUnavailable
from src.graphs.queries import BY_ID, QUERIES

from . import data

_RETRY_SECONDS = 20


@st.cache_resource(show_spinner=False)
def _client() -> GraphClient:
    """Client partagé entre les sessions ; une exception (base injoignable) n'est pas mise en cache."""
    g = GraphClient(timeout=3.0)
    try:
        g.verify()
    except Neo4jUnavailable:
        g.close()
        raise
    return g


def client() -> GraphClient | None:
    last = st.session_state.get("_neo4j_down_at")
    if last and time.time() - last < _RETRY_SECONDS:
        return None
    try:
        g = _client()
        g.verify()                         # la connexion mise en cache est-elle toujours valide ?
        st.session_state.pop("_neo4j_down_at", None)
        st.session_state["_neo4j_error"] = None
        return g
    except Exception as e:  # noqa: BLE001
        _client.clear()
        st.session_state["_neo4j_down_at"] = time.time()
        st.session_state["_neo4j_error"] = str(e) if isinstance(e, Neo4jUnavailable) else f"{type(e).__name__}"
        return None


def status() -> dict:
    g = client()
    if g is None:
        return dict(available=False, message=st.session_state.get("_neo4j_error") or "Neo4j injoignable")
    try:
        return dict(available=True, **_status(g.uri))
    except Exception as e:  # noqa: BLE001
        return dict(available=False, message=type(e).__name__)


@st.cache_data(ttl=60, show_spinner=False)
def _status(_uri: str) -> dict:
    return _client().status()


@st.cache_data(ttl=300, show_spinner=False)
def query(qid: str, params_items: tuple = ()) -> pd.DataFrame:
    q = BY_ID[qid]
    p = dict(q.get("params", {}))
    p.update(dict(params_items))
    return _client().df(q["cypher"], **p)


def run_query(qid: str, **params) -> tuple[pd.DataFrame | None, str]:
    """Résultat d'une requête du catalogue : base réelle si disponible ; sinon export vérifié (paramètres par
    défaut seulement). Renvoie (DataFrame ou None, provenance du résultat)."""
    g = client()
    if g is not None:
        try:
            return query(qid, tuple(sorted(params.items()))), "base Neo4j en service"
        except Exception as e:  # noqa: BLE001
            return None, f"erreur d'exécution : {type(e).__name__}"
    exp = export()
    q = BY_ID[qid]
    if exp and qid in exp["requetes"] and (not params or params == q.get("params", {})):
        return pd.DataFrame(exp["requetes"][qid]["resultat"]), f"export vérifié du {exp['date']} (base indisponible)"
    return None, "base indisponible et aucun export pour ces paramètres"


def export() -> dict | None:
    try:
        return data.json_file("neo4j_queries")
    except data.DataUnavailable:
        return None


def catalog() -> list[dict]:
    return QUERIES
