"""Dashboard du projet « Alexandre le Grand — Le conquérant optimal ? » (cours de recherche opérationnelle).

    streamlit run dashboard/app.py          (depuis la racine du projet ; http://localhost:8501)

Les pages lisent uniquement les résultats définitifs (dashboard/services/data.py) ; aucune expérience n'est
relancée. Seules de petites démonstrations sur des graphes abstraits sont calculées à la demande.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from dashboard.components import layout, theme  # noqa: E402
from dashboard.services import graph  # noqa: E402

st.set_page_config(page_title="Aide à la navigation terrestre par la recherche opérationnelle", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(theme.CSS, unsafe_allow_html=True)

PAGES = ROOT / "dashboard" / "pages"


def page(file: str, title: str, slug: str) -> st.Page:
    return st.Page(str(PAGES / file), title=title, url_path=slug)


nav = st.navigation({
    "Le sujet": [page("p01_accueil.py", "Accueil", "accueil"),
                 page("p02_contexte_historique.py", "Contexte historique", "contexte"),
                 page("p12_atlas.py", "Atlas de la campagne", "atlas"),
                 page("p03_donnees_qualite.py", "Données et qualité", "donnees")],
    "Modèle et graphe": [page("p04_graphe_neo4j.py", "Graphe Neo4j", "neo4j"),
                         page("p05_modelisation.py", "Modélisation mathématique", "modele"),
                         page("p06_laboratoire.py", "Laboratoire d'optimisation", "laboratoire")],
    "Résultats": [page("p07_resultats_e1.py", "E1 — Algorithmes", "e1"),
                  page("p08_resultats_e2.py", "E2 — Testabilité", "e2"),
                  page("p09_incertitude.py", "Incertitude et sensibilité", "incertitude")],
    "Navigation terrestre : données et décision": [
        page("p13_fiche_armee.py", "Fiche historique de l'armée", "armee"),
        page("p15_logistique_climat.py", "Logistique et climat", "logistique"),
        page("p18_cartographie.py", "Cartographie et comparaison des trajectoires", "cartographie"),
        page("p16_scenarios.py", "Aide à la décision (réseaux expérimentaux)", "decision"),
        page("p17_validation_couplage.py", "Valeur ajoutée du couplage", "couplage"),
        page("p14_resistance.py", "Analyse documentaire des épisodes", "episodes")],
    "La réponse": [page("p10_testabilite_historique.py", "Testabilité historique", "testabilite"),
                   page("p11_conclusions.py", "Conclusions", "conclusions")],
})

with st.sidebar:
    st.markdown("**Aide à la navigation terrestre**  \npar la recherche opérationnelle")
    st.radio("Mode d'affichage", layout.MODES, key="mode", horizontal=True,
             help="Présentation : l'essentiel, pour la soutenance. Exploration : filtres, tableaux et détails.")
    s = graph.status()
    if s["available"]:
        st.caption(f"Neo4j {s['version']} en service : {layout.fr(s['nodes'], 0)} nœuds, "
                   f"{layout.fr(s['relationships'], 0)} relations.")
    else:
        st.caption(f"Neo4j indisponible ({s['message']}). Les pages utilisent l'export vérifié, daté.")
    st.caption("Instances E1/E2 et réseaux expérimentaux : abstraits. Données historiques : sources lues et "
               "vérifiées, présentées de façon descriptive. Aucun lieu réel n'est classé, aucun itinéraire n'est "
               "optimisé sur une géographie réelle.")

nav.run()
