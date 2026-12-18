import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.services import data as D, graph  # noqa: E402

L.page_header("Aide à la navigation terrestre par la recherche opérationnelle",
              "Alexandre le Grand (334–323 av. J.-C.) : graphes de connaissances, climat et optimisation multicritère · "
              "Fedi Jouili, 2e année, groupe A — ESSAI, Université de Carthage")

st.markdown("#### Problématique")
L.note("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin d'éclairer la prise de décision ?", "Problématique (formulation de travail, sous réserve de validation par l'enseignant)")
st.markdown("**Parcours conseillé** : *Fiche historique de l'armée* et *Logistique et climat* (données et contraintes) → "
            "*Graphe Neo4j* → *Aide à la décision sur réseaux expérimentaux* (Neo4j → Cypher → solveurs → scénarios "
            "comparés) → *Valeur ajoutée du couplage* (expérience A/B/C, banc d'essai). Les pages E1, E2 et Testabilité "
            "présentent les contributions complémentaires sur la testabilité d'un choix historique.")
st.markdown("#### Question complémentaire étudiée (testabilité historique)")
st.caption("À quelles conditions l'optimisation multicritère permet-elle de tester si un itinéraire historique résulte "
           "d'un compromis optimal entre valeur, difficulté et coût — et les sources satisfont-elles ces conditions ? "
           "Réponse : non testable avec les sources disponibles (pages E2 et Testabilité historique).")

cols = st.columns(4)
QUESTIONS = [("Q1", "Que documentent réellement les sources historiques ?", "Contexte historique · Données"),
             ("Q2", "Que signifie être optimal dans un problème à trois critères ?", "Modélisation · Laboratoire · E1"),
             ("Q3", "Dans quelles conditions un test d'optimalité est-il concluant ?", "E2 · Incertitude"),
             ("Q4", "Ces conditions sont-elles réunies pour la campagne ?", "Testabilité historique")]
for c, (q, text, where) in zip(cols, QUESTIONS):
    c.markdown(f'<div class="ro-question"><b>{q}</b><br>{text}<br><span class="ro-source">Pages : {where}</span></div>',
               unsafe_allow_html=True)

st.markdown("#### Les trois critères d'un itinéraire")
c1, c2, c3 = st.columns(3)
c1.markdown("**P — valeur** des lieux atteints (à maximiser) : ce qu'un lieu rapporte au décideur.")
c2.markdown("**D — difficulté** des lieux atteints (à minimiser) : résistance, pertes, obstacles.")
c3.markdown("**C — coût de déplacement** des arcs parcourus (à minimiser) : distance ou durée.")
st.caption("Un itinéraire est un chemin de s à t dans un graphe orienté ; P et D portent sur les sommets, C sur "
           "les arcs. Dans les expériences E1 et E2, ces valeurs sont synthétiques : aucune n'est attribuée à une "
           "ville réelle.")

st.markdown("#### Démarche")
st.markdown(
    "1. **Modéliser** l'itinéraire comme un chemin tri-objectif (programme linéaire en nombres entiers).\n"
    "2. **E1 — algorithmes** : avec une information parfaite, des méthodes simples atteignent-elles l'optimum ?\n"
    "3. **E2 — testabilité** (contribution principale) : sur des graphes où la vérité est connue, un test "
    "d'optimalité appliqué à un chemin observé distingue-t-il un décideur qui optimise ?\n"
    "4. **Confronter** les conditions mesurées par E2 à ce que contiennent réellement les sources.")

st.markdown("#### Le projet en chiffres")
try:
    e1, e2 = D.json_file("e1_summary"), D.json_file("e2_summary")
    runs = D.e1_runs()
    inv = D.csv("inventory", required=("statut",))
    men, cross = D.csv("mentions", required=("portee",)), D.csv("cross", required=("portee", "document"))
    events = D.events()
    places = D.csv("places", required=("place_id",), usecols=("place_id",))
    groups = D.csv("e2_groups", required=("groupes",))
    obtained = inv.statut.isin(["Déjà disponible localement", "Téléchargé et validé"]).sum()
    authors = 1 + cross.document.str.startswith("diodore").any() + cross.document.str.startswith("plutarque").any()
    k = st.columns(4)
    L.kpi(k[0], f"{authors}", "auteurs antiques lus (Arrien, Diodore, Plutarque)")
    L.kpi(k[1], f"{obtained} / {len(inv)}", "sources de données obtenues / inventoriées")
    L.kpi(k[2], L.fr(len(men) + len(cross), 0), "mentions chiffrées lues et vérifiées une à une")
    L.kpi(k[3], f"{int(events.localise.sum())} / {len(events)}", "événements du corpus localisés dans Pleiades")
    k = st.columns(4)
    L.kpi(k[0], L.fr(len(places), 0), "lieux Pleiades de contexte (emprise et dates compatibles, filtre large)")
    s = graph.status()
    if s["available"]:
        L.kpi(k[1], f"{L.fr(s['nodes'], 0)} / {L.fr(s['relationships'], 0)}", "nœuds / relations Neo4j (base en service)")
    else:
        imp = D.json_file("neo4j_import")
        L.kpi(k[1], f"{L.fr(imp['apres']['noeuds'], 0)} / {L.fr(imp['apres']['relations'], 0)}",
              f"nœuds / relations Neo4j (export du {imp['date'][:10]}, base indisponible)")
    n_e1 = runs[["seed", "problem"]].drop_duplicates()
    L.kpi(k[2], f"{L.fr(runs.seed.nunique(), 0)} · {L.fr(len(n_e1), 0)} PLNE",
          f"instances E1 · résolutions exactes ({L.fr(int(runs.runs.sum()), 0)} exécutions d'heuristiques)")
    L.kpi(k[3], f"{L.fr(e2['N_instances'], 0)} · {L.fr(int(groups.groupes.sum()), 0)}",
          "instances E2 · groupes de décisions multiples (bloc principal)")
    L.source("results/v2/e1/e1_raw.jsonl, results/v2/e2/analysis/summary.json, Data/metadata, Data/processed, Neo4j")
except D.DataUnavailable as e:
    L.unavailable("Indicateurs", e)

st.markdown("#### Principaux résultats vérifiés")
try:
    lr = e2["LR_I0_principal"]
    mat = D.csv("availability", required=("statut",))
    st.markdown(
        f"- **Un chemin efficace est un indice faible d'optimisation.** Observer qu'un chemin est Pareto-efficace "
        f"multiplie la cote « optimisateur » par {L.fr(lr['T-PE_OWS_vs_R1']['mediane'], 1)} en médiane contre un "
        f"tirage au hasard, et par seulement {L.fr(lr['T-PE_OWS_vs_R2']['mediane'], 1)} contre une marche au hasard.\n"
        f"- **L'efficacité ne distingue pas un optimisateur d'une règle myope** : rapport de vraisemblance médian "
        f"{L.fr(e2['H2c']['mediane'], 2)} (hypothèse H2c {'retenue' if e2['H2c']['retenue'] else 'non retenue'}).\n"
        f"- **Le test « somme pondérée » rejette à tort un vrai optimisateur sous budgets** : "
        f"{L.pct(e2['H2d']['moyenne'])} de ses choix ne sont pas supportés (H2d {'retenue' if e2['H2d']['retenue'] else 'non retenue'}).\n"
        f"- **Conditions d'un test concluant** : au moins ≈ {L.fr(e2['C_A_chemins_pour_alpha_005'], 0)} alternatives "
        f"connues (contre un tirage uniforme), des mesures à ±{L.pct(e2['C_B_epsilon_max_80pct_necessaire'], 0)} près, "
        f"au moins {e2['C_D_k_star_aire_le_10pct']} décisions indépendantes de mêmes préférences.\n"
        f"- **Dans les sources lues, aucune de ces conditions n'est disponible** "
        f"({int((mat.statut == 'disponible').sum())} condition « disponible » sur {len(mat)}) : l'optimalité de "
        f"l'itinéraire n'est **ni confirmée ni réfutée** ; elle n'est pas testable avec ces données.")
    L.source("results/v2/e2/analysis/summary.json, Data/processed/availability_matrix.csv")
except (D.DataUnavailable, KeyError, NameError) as e:
    L.unavailable("Résultats", e)

st.markdown("#### Contributions")
st.markdown("- Les tests d'optimalité évalués comme des **tests statistiques** (fausses alarmes, puissance, rapport "
            "de vraisemblance) sur des graphes dont on connaît la vérité.\n"
            "- Une **Proposition** sur les intervalles (efficacité possible et nécessaire par deux scénarios extrêmes), "
            "adaptée de résultats classiques et vérifiée numériquement.\n"
            "- Un **inventaire vérifié** des informations chiffrées des sources, consultable avec sa provenance dans "
            "Neo4j.\n"
            "- Une **comparaison rigoureuse** des algorithmes (protocole gelé, tests corrigés, intervalles).")
if not L.exploring():
    st.caption("Parcours de soutenance conseillé : Contexte → Données → Modélisation → Laboratoire → E1 → E2 → "
               "Incertitude → Testabilité historique → Conclusions.")
