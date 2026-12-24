import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import html  # noqa: E402

import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import alexandre as AX, data as D  # noqa: E402

L.page_header("Aide à la navigation terrestre par la recherche opérationnelle",
              "Alexandre le Grand (334–323 av. J.-C.) : graphe de connaissances, climat et optimisation multicritère · "
              "Fedi Jouili, 2e année, groupe A — ESSAI, Université de Carthage")

L.note("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
       "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux "
       "abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?",
       "Problématique")

L.reading("Si Alexandre pouvait consulter ce tableau de bord, que lui dirait-il ? Pour quatre tronçons de sa campagne, "
          "le modèle calcule le trajet le plus rapide compte tenu du relief, des fleuves, de la neige et des mois secs, "
          "puis le compare à la durée que rapportent les sources antiques. Tous les verdicts sont **conditionnels au "
          "modèle** : ils disent ce que donnent ces hypothèses, pas ce qui s'est réellement passé.",
          title="En une phrase")

BOUTON = ('display:inline-block;padding:.6rem 1rem;margin:0 .5rem .4rem 0;border-radius:.4rem;font-weight:600;'
          'text-decoration:none;')
st.html(f'<a href="/alexandre" target="_self" style="{BOUTON}background:{theme.NUIT};color:white">'
        'Voir les choix d\'Alexandre face au modèle</a>'
        f'<a href="/cartographie" target="_self" style="{BOUTON}background:#E8E2D4;color:{theme.NUIT}">'
        'Planifier la marche de l\'armée</a>')

# ------------------------------------------------------------------------------------------ résultat 1
st.markdown("#### Résultat 1 · Les choix d'Alexandre face à l'optimum du modèle")
try:
    lignes = AX.synthese()
    st.markdown("Chaque ligne compare la durée rapportée par la source à la durée du trajet le plus rapide calculé par "
                "le modèle, au même mois et au rythme de référence de 30 km/j (ORBIS, Scheidel 2015).")
    L.md_table(AX.tableau(lignes, lien=True))
    st.caption(AX.LEGENDE)
    L.reading(AX.conclusions(lignes), title="À retenir")
    L.source("Neo4j (tronçons GeoScenario et solutions GeoSolution ALX-*), calculées par le solveur exact ; durées : Arrien, "
             "Diodore, Quinte-Curce (extraits vérifiés).")
except RuntimeError as e:
    L.unavailable("Comparaison des tronçons d'Alexandre", e)

# ------------------------------------------------------------------------------------------ résultat 2
st.markdown("#### Résultat 2 · Les contraintes du graphe changent la décision")
try:
    F = D.json_file("final_summary")
    A, B, dyn = F["abc"], F["banc"], F["dynamique"]["arrivees"]
    k = st.columns(4)
    L.kpi(k[0], f"{A['A_irrealisables']}/{A['A_faisables_annonces']}",
          "plans annoncés faisables sans les contraintes du graphe, irréalisables en réalité")
    L.kpi(k[1], f"{A['solutions_B_egales_C']}/{A['cas']}", "mêmes solutions avec les données de Neo4j ou des fichiers")
    L.kpi(k[2], " → ".join(f"j{a}" for _, a, _ in dyn),
          f"arrivée au jour {dyn[0][1]}, puis au jour {dyn[1][1]} après une fermeture écrite dans Neo4j, de nouveau "
          f"au jour {dyn[2][1]} après restauration")
    L.kpi(k[3], f"{B['accord_etiq_plne']}/{B['plne_resolus']}", "accords entre deux solveurs exacts (étiquetage, PLNE)")
    L.reading(f"**Sans les contraintes du graphe, {A['A_irrealisables']} plans sur {A['A_faisables_annonces']} annoncés "
              "faisables sont irréalisables.** À information égale, Neo4j et les fichiers donnent les mêmes solutions : "
              "le graphe ne change pas l'optimum, il rend les contraintes explicites, traçables et modifiables sans "
              f"toucher au code (jour {dyn[0][1]} → {dyn[1][1]} après une fermeture écrite dans la base).",
              title="À retenir")
    L.source("résultats de l'expérience A/B/C (protocole figé), du banc d'essai et de la mise à jour dynamique.")
except (D.DataUnavailable, KeyError) as e:
    L.unavailable("Résultats", e)

# ------------------------------------------------------------------------------------------ chaîne
st.markdown("#### Comment le système répond")
ETAPES = [("Neo4j", "lieux, routes, climat, étapes documentées, durées rapportées par les sources"),
          ("Cypher", "les requêtes extraient le réseau d'un tronçon et ses contraintes"),
          ("Python", "adaptateur : données lues → modèle, aucune valeur complétée"),
          ("Solveurs", "programmation dynamique exacte ; contrôles par Dijkstra, PLNE (SCIP) et PL (GLOP)"),
          ("Tableau de bord", "lit les solutions réécrites dans Neo4j et relance le calcul à la demande"),
          ("Aide à la décision", "trajet conseillé, compromis, verdict conditionnel au modèle")]
boites = "".join(
    f'<div style="flex:1;min-width:120px;background:{theme.NUIT if i in (0, 5) else theme.PARCHEMIN};'
    f'color:{"#F5F0E6" if i in (0, 5) else theme.NUIT};border:1px solid #D9CDB4;border-radius:6px;padding:8px 10px">'
    f'<b>{html.escape(n)}</b><br><span style="font-size:0.85rem">{html.escape(t)}</span></div>'
    + ('<div style="align-self:center;font-size:1.4rem;color:#973E35;padding:0 4px">→</div>' if i < len(ETAPES) - 1 else "")
    for i, (n, t) in enumerate(ETAPES))
st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 10px 0">{boites}</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------------------------------ parcours
st.markdown("#### Parcours recommandé")
L.md_table([
    dict(étape=2, page="[Les choix d'Alexandre](/alexandre)",
         **{"ce qu'on y voit": "le trajet optimal de chaque tronçon, le verdict et le simulateur « Et si ? »"}),
    dict(étape=3, page="[Cartographie et trajectoires](/cartographie)",
         **{"ce qu'on y voit": "le transport de l'armée tronçon par tronçon, avec un plan de marche jour par jour"}),
    dict(étape=4, page="[Climat, étapes et ressources](/logistique)",
         **{"ce qu'on y voit": "la neige et la chaleur mois par mois aux étapes"}),
    dict(étape=5, page="[Aide à la décision et scénarios](/decision)",
         **{"ce qu'on y voit": "un plan conseillé, ses compromis et les causes d'infaisabilité"}),
    dict(étape=6, page="[Neo4j et Cypher](/neo4j)",
         **{"ce qu'on y voit": "le schéma du graphe et les requêtes qui alimentent les modèles"}),
    dict(étape=7, page="[Conclusions](/conclusions)", **{"ce qu'on y voit": "la réponse à la problématique et les limites"})])
st.caption("Les numéros sont ceux du menu (1 : cette page d'accueil). Les pages de méthode (modèles mathématiques, laboratoire, sensibilité, couplage) et les études historiques "
           "complémentaires sont regroupées en annexe dans le menu.")
