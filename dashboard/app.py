"""Tableau de bord « Aide à la navigation terrestre par la recherche opérationnelle » (cours de recherche opérationnelle).

    streamlit run app_ro.py          (depuis la racine du projet ; http://localhost:8501)

Navigation : un parcours principal numéroté (accueil et résultats, choix d'Alexandre, cartographie, climat, aide à la
décision, Neo4j, conclusions), puis deux groupes d'annexes (méthode ; études historiques). Toutes les pages restent
accessibles dans le menu. Les pages lisent les résultats définitifs (dashboard/services/data.py) ou Neo4j ; les
tronçons d'Alexandre, les réseaux abstraits et les simulations civiles sont résolus à la demande.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

# Avant tout import du projet : si un fichier du projet a changé depuis le démarrage du serveur, les modules en mémoire
# sont rechargés, pour que la page (relue à chaque exécution) et les modules qu'elle appelle viennent du même code
# (cause de l'AttributeError « cible_du_clic » du 17/12 ; voir dashboard/rechargement.py).
from dashboard import rechargement  # noqa: E402

rechargement.verifier()

from dashboard.components import layout, theme  # noqa: E402
from dashboard.services import graph  # noqa: E402

st.set_page_config(page_title="Aide à la navigation terrestre par la recherche opérationnelle", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(theme.CSS, unsafe_allow_html=True)

PAGES = ROOT / "dashboard" / "pages"
VERSION = (ROOT / "dashboard" / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "dashboard" / "VERSION").exists() else "—"
INSTANCE = os.environ.get("RO_INSTANCE", "locale")


def page(file: str, title: str, slug: str) -> st.Page:
    return st.Page(str(PAGES / file), title=title, url_path=slug)


nav = st.navigation({
    "Parcours principal": [page("p01_accueil.py", "1. Accueil et résultats", "accueil"),
                           page("p19_alexandre.py", "2. Les choix d'Alexandre", "alexandre"),
                           page("p18_cartographie.py", "3. Cartographie et trajectoires", "cartographie"),
                           page("p15_logistique_climat.py", "4. Climat, étapes et ressources", "logistique"),
                           page("p16_scenarios.py", "5. Aide à la décision et scénarios", "decision"),
                           page("p04_graphe_neo4j.py", "6. Neo4j et Cypher", "neo4j"),
                           page("p11_conclusions.py", "7. Conclusions", "conclusions")],
    "Annexes : méthode": [page("p05_modelisation.py", "Modèles mathématiques (M1, M2, M3)", "modele"),
                          page("p06_laboratoire.py", "Optimisation multicritère (laboratoire)", "laboratoire"),
                          page("p09_incertitude.py", "Sensibilité et incertitude", "incertitude"),
                          page("p17_validation_couplage.py", "Couplage et mise à jour dynamique", "couplage"),
                          page("p07_resultats_e1.py", "Résultats expérimentaux (E1)", "e1"),
                          page("p03_donnees_qualite.py", "Données et qualité", "donnees"),
                          page("p20_validation_civile.py", "Validation du solveur (trajets civils)", "validation-civile")],
    "Annexes : études historiques": [page("p21_ordre_conquetes.py", "Ordre des conquêtes et détour côtier", "ordre-conquetes"),
                                     page("p13_fiche_armee.py", "Fiche du système de déplacement", "armee"),
                                     page("p02_contexte_historique.py", "Contexte historique", "contexte"),
                                     page("p12_atlas.py", "Atlas de la campagne", "atlas"),
                                     page("p14_resistance.py", "Analyse documentaire des épisodes", "episodes"),
                                     page("p08_resultats_e2.py", "Optimisation inverse (E2)", "e2"),
                                     page("p10_testabilite_historique.py", "Testabilité historique", "testabilite")],
}, expanded=True)

with st.sidebar:
    st.markdown("**Aide à la navigation terrestre**  \npar la recherche opérationnelle")
    st.radio("Mode d'affichage", layout.MODES, key="mode", horizontal=True,
             help="Présentation : l'essentiel. Exploration : filtres, tableaux et détails.")
    s = graph.status()
    if s["available"]:
        st.caption(f"Neo4j {s['version']} en service : {layout.fr(s['nodes'], 0)} nœuds, "
                   f"{layout.fr(s['relationships'], 0)} relations.")
    else:
        st.caption(f"Neo4j indisponible ({s['message']}). Les pages utilisent l'export vérifié, daté.")
    st.caption(f"Instance : {INSTANCE} · version {VERSION}")
    if layout.exploring() and rechargement.resume():     # message technique : mode Exploration seulement
        st.caption(rechargement.resume())
    st.caption("Les 19 réseaux abstraits (E1, E2) ne classent aucun lieu réel. Les trajets géographiques (tronçons "
               "d'Alexandre ; en annexe, validation du solveur sur des trajets civils) sont optimisés sur le réseau "
               "reconstitué, sous des hypothèses énoncées sur chaque page.")

try:
    nav.run()
finally:                      # modules importés par la page : signature relevée juste après leur chargement
    rechargement.enregistrer()
