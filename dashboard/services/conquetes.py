"""Accès du tableau de bord à l'étude complémentaire « ordre des conquêtes et détour côtier » : lecture Cypher (épisodes,
réseaux géographiques, durées de siège), calcul exact à l'affichage, résultat mis en cache. Aucune écriture."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from dashboard.services import graph
from src.graphs import conquetes as GC
from src.retro import conquetes as C

RACINE = Path(__file__).resolve().parents[2]


def _g():
    g = graph.client()
    if g is None:
        raise RuntimeError("Neo4j est indisponible : démarrer la base (docker compose up -d neo4j).")
    return g


@st.cache_resource(show_spinner=False, max_entries=4)
def _reseau(nets: tuple):
    return GC.Reseau(_g(), nets)


def _reseaux(*nets_list) -> dict:
    return {n: _reseau(n) for n in nets_list}


@st.cache_data(ttl=3600, show_spinner=False)
def phase(code: str, rythme: float = 30.0) -> dict:
    ph = C.PHASES[code]
    return GC.analyser_phase(_g(), code, rythme, reseaux=_reseaux(ph["reseaux"]))


@st.cache_data(ttl=3600, show_spinner=False)
def detour(rythme: float = 30.0) -> dict:
    return GC.analyser_detour(_g(), rythme, reseaux=_reseaux(C.DETOUR["reseaux"]))


@st.cache_data(ttl=3600, show_spinner=False)
def extraits_verifies() -> dict:
    return C.verifier_extraits(RACINE / "Data" / "raw" / "historical_texts")
