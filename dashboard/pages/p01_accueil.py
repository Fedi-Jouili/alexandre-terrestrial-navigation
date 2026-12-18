import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import html  # noqa: E402

import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D, graph  # noqa: E402
from src.logistics import networks as nw  # noqa: E402

L.page_header("Aide à la navigation terrestre par la recherche opérationnelle",
              "Alexandre le Grand (334–323 av. J.-C.) : graphes de connaissances, climat et optimisation multicritère · "
              "Fedi Jouili, 2e année, groupe A — ESSAI, Université de Carthage")

L.note("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
       "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin "
       "d'éclairer la prise de décision ?", "Problématique")

c1, c2, c3 = st.columns(3)
c1.markdown("**Le problème étudié**  \nChoisir un itinéraire et une date de départ pour un convoi terrestre, sous "
            "contraintes saisonnières (cols fermés, neige), de ressources (eau, vivres) et de durée, avec des données "
            "tenues dans un graphe de connaissances.")
c2.markdown("**L'objectif d'aide à la décision**  \nCalculer l'itinéraire optimal, montrer les compromis (durée contre "
            "jours sans eau), comparer des scénarios et expliquer pourquoi un plan est infaisable ou irréalisable.")
c3.markdown("**Ce que contient le graphe**  \nLe système de déplacement (l'armée, ou le véhicule d'un réseau "
            "abstrait), les étapes et leurs ressources, les itinéraires et leurs segments, les zones climatiques et les "
            "contraintes qui s'appliquent (fermetures saisonnières, neige, autonomie).")

# ------------------------------------------------------------------------------------------ chaîne
st.markdown("#### Comment fonctionne le système")
ETAPES = [("Neo4j", "graphe de connaissances : véhicule, étapes, segments, zones, contraintes"),
          ("Cypher", "5 requêtes extraient le réseau et ses contraintes"),
          ("Python", "adaptateur : données validées → modèle, aucune valeur complétée"),
          ("Solveurs", "étiquetage (exact), PLNE (SCIP), PL (GLOP), grand M"),
          ("Tableau de bord", "solutions, front de Pareto, scénarios, alertes"),
          ("Aide à la décision", "plan conseillé, compromis, causes d'infaisabilité")]
boites = "".join(
    f'<div style="flex:1;min-width:120px;background:{"#142C3D" if i in (0, 5) else theme.PARCHEMIN};'
    f'color:{"#F5F0E6" if i in (0, 5) else theme.NUIT};border:1px solid #D9CDB4;border-radius:6px;padding:8px 10px">'
    f'<b>{html.escape(n)}</b><br><span style="font-size:0.8rem">{html.escape(t)}</span></div>'
    + ('<div style="align-self:center;font-size:1.4rem;color:#973E35;padding:0 4px">→</div>' if i < len(ETAPES) - 1 else "")
    for i, (n, t) in enumerate(ETAPES))
st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 10px 0">{boites}</div>', unsafe_allow_html=True)
st.caption("La chaîne est exécutée à chaque affichage des pages « Aide à la décision » et « Cartographie » : une "
           "modification dans Neo4j change le résultat calculé, sans modifier le code.")

v1, v2 = st.columns(2)
v1.markdown("**Volet expérimental : la décision**  \nDix-neuf réseaux **abstraits** (nœuds S, A, B…, zones fictives) "
            "enregistrés dans Neo4j. Toutes leurs données sont connues : les modèles de recherche opérationnelle y "
            "calculent des solutions exactes et comparables.")
v2.markdown("**Volet historique : le contexte**  \nLes déplacements documentés d'Alexandre (lieux Pleiades, itinéraires "
            "décrits, climat moderne), présentés de façon **descriptive**. Les sources ne donnent ni les alternatives ni "
            "leurs coûts : aucune optimisation n'est faite sur la géographie réelle.")

# ------------------------------------------------------------------------------------------ modèles
st.markdown("#### Les modèles de recherche opérationnelle")
L.md_table([
    dict(modèle="M1 — plus court chemin sous contraintes de ressources, dépendant du temps",
         question="quel itinéraire, quand partir, combien de jours sans eau ?",
         méthode="étiquetage (programmation dynamique, exact) ; PLNE espace-temps (SCIP) en contrôle"),
    dict(modèle="Front de Pareto (arrivée, jours sans eau)", question="quel compromis entre vitesse et pénibilité ?",
         méthode="ε-contrainte exacte"),
    dict(modèle="M2 — programmation linéaire des dépôts et dualité", question="où et combien ravitailler un itinéraire fixé ?",
         méthode="simplexe (GLOP) ; valeurs duales = coût marginal d'un jour de besoin"),
    dict(modèle="M3 — PLNE à grand M (ouverture de dépôts)", question="combien de dépôts ouvrir, à quel coût ?",
         méthode="variables binaires et grand M (SCIP), contrôlé par énumération")])
st.caption("Formulations, hypothèses et limites : page « Modèles mathématiques ».")

# ------------------------------------------------------------------------------------------ résultats
st.markdown("#### Résultats essentiels (vérifiés)")
try:
    F = D.json_file("final_summary")
    A, B, dyn = F["abc"], F["banc"], F["dynamique"]["arrivees"]
    k = st.columns(4)
    L.kpi(k[0], f"{A['A_irrealisables']}/{A['A_faisables_annonces']}",
          "plans annoncés faisables SANS les contraintes du graphe, irréalisables en réalité")
    L.kpi(k[1], f"{A['solutions_B_egales_C']}/{A['cas']}", "mêmes solutions avec les données de Neo4j ou des fichiers")
    L.kpi(k[2], " → ".join(f"j{a}" for _, a, _ in dyn), "NET-DYN : jour d'arrivée avant, après une fermeture écrite dans Neo4j, après restauration")
    L.kpi(k[3], f"{B['accord_etiq_plne']}/{B['plne_resolus']}", "accords étiquetage = PLNE sur les cas conclus (banc d'essai)")
    k = st.columns(4)
    s = graph.status()
    if s["available"]:
        L.kpi(k[0], f"{L.fr(s['nodes'], 0)} / {L.fr(s['relationships'], 0)}", "nœuds / relations Neo4j (base en service)")
    else:
        imp = D.json_file("neo4j_import")
        L.kpi(k[0], f"{L.fr(imp['apres']['noeuds'], 0)} / {L.fr(imp['apres']['relations'], 0)}",
              f"nœuds / relations Neo4j (export du {imp['date'][:10]}, base indisponible)")
    L.kpi(k[1], f"{len(nw.manifeste())}", "réseaux expérimentaux abstraits (fichiers et Neo4j)")
    L.kpi(k[2], f"{B['accord_etiq_exhaustif']}/{B['exhaustif_execute']}", "accords étiquetage = exploration exhaustive")
    ev = D.events()
    L.kpi(k[3], f"{int(ev.localise.sum())}/{len(ev)}", "épisodes historiques localisés (Pleiades), aucun inventé")
    L.source("results/final/summary.json (protocole A/B/C figé, banc d'essai, mise à jour dynamique), Neo4j, Data/processed")
    L.reading(f"**Sans les contraintes du graphe, {A['A_irrealisables']} plans sur {A['A_faisables_annonces']} annoncés "
              "faisables sont irréalisables** : l'information portée par le graphe change la décision. **À information égale, "
              f"Neo4j et les fichiers donnent les mêmes solutions ({A['solutions_B_egales_C']}/{A['cas']})** : le graphe ne "
              "change pas l'optimum ; il rend les contraintes explicites, traçables et modifiables sans toucher au code "
              f"(NET-DYN : jour {dyn[0][1]} → {dyn[1][1]} après une fermeture écrite dans la base).", title="À retenir")
except (D.DataUnavailable, KeyError) as e:
    L.unavailable("Résultats", e)

# ------------------------------------------------------------------------------------------ parcours
st.markdown("#### Parcours recommandé")
L.md_table([
    dict(étape=1, page="[Aide à la décision et scénarios](/decision)", **{"ce qu'on y voit": "un réseau lu dans Neo4j, deux scénarios, le plan conseillé, les compromis"}),
    dict(étape=2, page="[Cartographie et trajectoires](/cartographie)", **{"ce qu'on y voit": "la carte historique descriptive ; les solutions calculées sur le réseau abstrait"}),
    dict(étape=3, page="[Neo4j et Cypher](/neo4j)", **{"ce qu'on y voit": "le schéma du graphe, les requêtes qui fournissent les paramètres des modèles"}),
    dict(étape=4, page="[Couplage et mise à jour dynamique](/couplage)", **{"ce qu'on y voit": "l'expérience A/B/C et une modification de la base en direct"}),
    dict(étape=5, page="[Modèles mathématiques](/modele)", **{"ce qu'on y voit": "les formulations M1, M2, M3"}),
    dict(étape=6, page="[Conclusions](/conclusions)", **{"ce qu'on y voit": "la réponse à la problématique et les limites"})])

with st.expander("Question complémentaire : l'optimalité de l'itinéraire historique est-elle testable ?", expanded=False):
    st.markdown("Contribution secondaire du projet (groupe « Études complémentaires ») : avec des graphes où la vérité est "
                "connue, l'expérience E2 mesure ce qu'un test d'optimalité peut conclure, puis confronte ces conditions aux "
                "sources. Réponse : avec les sources disponibles, l'optimalité de l'itinéraire d'Alexandre n'est ni "
                "confirmée ni réfutée. C'est aussi la raison pour laquelle la décision est démontrée sur des réseaux "
                "abstraits.")
