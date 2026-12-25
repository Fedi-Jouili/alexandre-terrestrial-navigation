"""Construit Poster_Package_Definitive/ et Poster_Package_Definitive.zip (dossier documentaire, pas le poster).

    python tools/build_poster_package_definitive.py

Tous les chiffres viennent de src/evaluation/final_numbers.py ; chaque figure est copiée depuis les résultats ou les
captures réelles, avec sa source dans figures_catalog.csv. Les fichiers originaux ne sont pas déplacés. Contrôles en
fin de construction : toute ressource référencée existe ; aucun secret ; archive intègre.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import final_numbers  # noqa: E402

OUT = ROOT / "Poster_Package_Definitive"
PROB = ("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
        "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux "
        "abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?")
FIGS = [
    # source, dossier, titre, données, script, nature, priorité poster
    ("reports/final/figures/couplage.png", "couplage", "Chaîne fonctionnelle Neo4j → Cypher → solveurs → tableau de bord",
     "code (src/logistics/networks.py, coupling.py)", "tools/build_final_report.py", "schéma", "1"),
    ("results/final/figures/abc_comparaison.png", "experiences", "Expérience A/B/C : plans irréalisables, retards, temps d'extraction",
     "results/final/abc.csv", "tools/run_final_experiments.py", "expérimental abstrait (confirmatoire)", "1"),
    ("results/final/figures/banc_temps.png", "experiences", "Banc d'essai : temps selon la taille",
     "results/final/banc_rcspp.csv, banc_depots.csv", "tools/run_final_experiments.py", "expérimental abstrait", "2"),
    ("results/v3/figures/v3_abstrait_M1_reseau_front.png", "modeles", "M1 : réseau simple et front exact (ε-contrainte)",
     "results/v3/abstract/exemples_manuels.json", "tools/run_v3_results.py", "expérimental abstrait", "1"),
    ("results/v3/figures/v3_abstrait_M3_depots_dual.png", "modeles", "M2/M3 : livraisons, duaux, coût selon la capacité",
     "results/v3/abstract/exemples_manuels.json", "tools/run_v3_results.py", "expérimental abstrait", "1"),
    ("results/v3/figures/v3_abstrait_pareto.png", "modeles", "Alternatives abstraites et front de Pareto",
     "results/v3/abstract/multicritere_analyse.csv", "tools/run_v3_results.py", "expérimental abstrait", "2"),
    ("results/v3/figures/v3_abstrait_sensibilite.png", "modeles", "Sensibilité de M1 à la vitesse et à l'autonomie",
     "results/v3/abstract/sensibilite.json", "tools/run_v3_results.py", "expérimental abstrait", "3"),
    ("Poster_Package_Definitive/figures/neo4j/schema_experimental.png", "neo4j", "Schéma réel de l'espace expérimental (Neo4j)",
     "requête sur la base", "tools/build_poster_package_definitive.py", "technique", "1"),
    ("results/v3/figures/v3_neo4j_schema.png", "neo4j", "Schéma réel du volet historique (extrait)",
     "results/v3/historical/neo4j_schema_patterns.csv", "tools/run_v3_results.py", "technique", "2"),
    ("results/v3/figures/v3_historique_climat_moderne.png", "historique", "Climat MODERNE aux étapes (approximation déclarée)",
     "Data/processed/climate_monthly.csv", "tools/run_v3_results.py", "historique (contexte)", "2"),
    ("results/v3/figures/v3_historique_effectifs.png", "historique", "Effectifs rapportés par les sources",
     "Data/metadata/army_strength.csv", "tools/run_v3_results.py", "historique (descriptif)", "3"),
    ("results/v3/figures/v3_historique_resistance_smaa.png", "historique", "Résistance rapportée (SMAA-2), description",
     "Data/processed/resistance_smaa.csv", "tools/run_v3_results.py", "historique (descriptif)", "3"),
]
FIGS += [
    ("results/final/figures/alexandre_troncons.png", "alexandre",
     "Trajet le plus rapide selon le modèle pour les quatre tronçons documentés, lieux nommés par les sources",
     "Neo4j (GeoScenario, VIA, GEO_STEP, GeoSegment, GeoSolution)", "tools/figures_alexandre.py",
     "exploratoire (conditionnel au modèle)", "1"),
    ("results/final/figures/alexandre_neige.png", "alexandre",
     "Hindou Kouch : durée minimale par mois sous les deux règles de neige ; la fermeture stricte est réfutée",
     "results/alexandre/synthese.json", "tools/figures_alexandre.py", "exploratoire (conditionnel au modèle)", "1"),
    ("results/final/figures/alexandre_pareto.png", "alexandre",
     "Babylone → Suse en novembre : front exact, points supportés et non supportés, plafond de jours secs",
     "results/alexandre/synthese.json", "tools/figures_alexandre.py", "exploratoire (conditionnel au modèle)", "1"),
    ("results/final/figures/campagne_ordre.png", "alexandre",
     "Toute la campagne : ordre suivi par Alexandre et meilleurs ordres des mêmes villes (relief continu, 30 km/j)",
     "Neo4j (GeoScenario CAMP-334-323, GeoSolution CAMP:, GeoSegment CAMP-RELIEF ; tronçon A1)",
     "tools/figure_campagne_poster.py", "exploratoire (conditionnel au modèle)", "1"),
    ("results/final/figures/tableau_de_bord_campagne.png", "dashboard",
     "Tableau de bord, page « Les choix d'Alexandre » : tronçon Pella → Sestos (capture recadrée)",
     "capture du tableau de bord (Neo4j en direct)", "tools/dashboard_screenshots.py", "technique", "1"),
]
CARTO_SRC = "results/final/figures/cartographie"
FIGS += [
    (f"{CARTO_SRC}/carte_historique_complete.png", "cartographie", "Carte historique : 24 épisodes localisés, 5 itinéraires décrits (segments schématiques)",
     "Neo4j (HistoricalEvent, Place, Route, Leg) ; Natural Earth ; AWMC", "tools/export_carto_figures.py", "historique (descriptif)", "1"),
    (f"{CARTO_SRC}/carte_historique_climat.png", "cartographie", "Carte historique et climat MODERNE de juillet (alertes chaleur)",
     "Neo4j (WeatherZone, NASA POWER 2001–2025)", "tools/export_carto_figures.py", "historique (contexte)", "2"),
    (f"{CARTO_SRC}/carte_historique_hydrographie.png", "cartographie", "Carte historique et hydrographie (Natural Earth, AWMC)",
     "Natural Earth 10 m ; AWMC (Barrington Atlas)", "tools/export_carto_figures.py", "historique (contexte)", "2"),
    (f"{CARTO_SRC}/trajectoires_reseau_abstrait.png", "cartographie", "Réseau abstrait : durée minimale (rouge) et déficit minimal (vert), deux scénarios",
     "Neo4j (NET-SAISON) ; solveurs", "tools/export_carto_figures.py", "expérimental abstrait", "1"),
    (f"{CARTO_SRC}/front_pareto_solutions.png", "cartographie", "Front de Pareto et solutions correspondantes (NET-PARETO)",
     "Neo4j (NET-PARETO) ; ε-contrainte", "tools/export_carto_figures.py", "expérimental abstrait", "1"),
    (f"{CARTO_SRC}/avant_apres_neo4j.png", "cartographie", "Avant / après une fermeture écrite dans Neo4j (NET-DYN, restaurée)",
     "Neo4j (NetConstraint) ; solveur", "tools/export_carto_figures.py", "expérimental abstrait", "1"),
    # révision de la cartographie (2026-12-18) : figures ajoutées, les précédentes sont conservées
    (f"{CARTO_SRC}/carte_historique_relief.png", "cartographie",
     "Carte historique en relief : épisodes numérotés et colorés par période, ordre chronologique et itinéraires avec leur sens, chronologie",
     "Neo4j (HistoricalEvent, Place, Route, Leg, NarrativeSegment) ; Pleiades ; Natural Earth SR_50M ; AWMC",
     "tools/export_carte_poster.py", "historique (descriptif)", "1"),
    (f"{CARTO_SRC}/carte_relief_hydrographie.png", "cartographie",
     "Relief (teintes hypsométriques) et hydrographie de l'espace de la campagne, géographie physique actuelle",
     "Natural Earth HYP_50M_SR_W, fleuves et lacs 1:10 m ; AWMC (eaux intérieures, régions) ; Neo4j (épisodes, itinéraires)",
     "tools/export_carte_poster.py", "historique (contexte)", "2"),
    (f"{CARTO_SRC}/solutions_abstraites_19_reseaux.png", "cartographie",
     "Solutions calculées sur les 19 réseaux abstraits : durée minimale, déficit minimal, front de Pareto, sans contraintes, configuration A rejouée",
     "Neo4j (19 réseaux) ; étiquetage exact et ε-contrainte", "tools/export_carte_poster.py", "expérimental abstrait", "1"),
]
SHOTS = [("19_alexandre", "Les choix d'Alexandre face au modèle : verdict, solutions (a), (b), (c), simulateur « Et si ? »", "1"),
         ("18_cartographie_alexandre", "Cartographie : onglet « Transport de l'armée d'Alexandre » (cartes par tronçon, plan de marche)", "1"),
         ("18_cartographie", "Cartographie et trajectoires : carte historique en relief, épisodes numérotés, légende, fiche et chronologie (page complète)", "1"),
         ("18_cartographie_vue_ensemble", "Cartographie : onglet « Vue d'ensemble des 19 réseaux » (solutions des solveurs)", "1"),
         ("18_cartographie_climat", "Cartographie : couches climatiques (climat moderne, alertes)", "2"),
         ("18_cartographie_hydrographie", "Cartographie : relief en couleurs et hydrographie (Natural Earth, AWMC)", "2"),
         ("18_cartographie_comparaison", "Cartographie : onglet « Comparer deux scénarios » (NET-G16-2)", "2"),
         ("18_cartographie_neo4j_avant", "Cartographie : onglet « Avant / après », avant la modification dans Neo4j", "2"),
         ("18_cartographie_neo4j_apres", "Cartographie : onglet « Avant / après », après la modification dans Neo4j", "1"),
         ("16_decision", "Aide à la décision et scénarios (Neo4j → solveurs, deux scénarios, synthèse)", "1"),
         ("17_couplage", "Couplage et mise à jour dynamique (A/B/C, banc)", "1"),
         ("15_logistique", "Climat, étapes et ressources", "2"),
         ("13_armee", "Fiche du système de déplacement (armée d'Alexandre)", "2"),
         ("04_neo4j", "Neo4j et Cypher (correspondance du sujet, requête → paramètres)", "2"),
         ("01_accueil", "Accueil et problématique", "3")]
TABLES = ["results/geo/confirmatoire/comparaison.csv","results/geo/confirmatoire/hypotheses.csv",
          "results/final/summary.json", "results/final/abc.csv", "results/final/abc_summary.json", "results/final/dynamique.json",
          "results/final/banc_rcspp.csv", "results/final/banc_depots.csv", "results/final/banc_summary.json",
          "results/final/complement_non_conclus.csv", "results/final/complement_non_conclus_summary.json",
          "results/final/key_numbers_final.json", "results/v3/abstract/exemples_manuels.json",
          "results/v3/historical/retrospective_validation.json", "Data/experimental/networks/manifest.json",
          "neo4j/validation/validation_report.json", "neo4j/validation/persistence_report.json",
          "experiments/PROTOCOL_couplage_ABC.md", "experiments/PROTOCOL_couplage_ABC_SHA256.txt",
          "results/final/evidence/pytest_final.log", "results/alexandre/synthese.csv",
          "experiments/NOTE_alexandre_exploratoire.md"]
OBSOLETE = [
    ("poster/poster.pdf (dépôt)", "poster initial : problématique « conquérant optimal ? », sans auteurs ni couplage", "exclure"),
    ("Poster_Package_V3/, Poster_Package_Final/", "antérieurs au couplage Neo4j–solveurs et à l'expérience A/B/C", "exclure"),
    ("10 268 / 10 273 nœuds ; 35 552 / 35 571 relations", "comptes avant l'import des réseaux expérimentaux", "remplacer par les comptes actuels"),
    ("« 183 tests »", "compte avant les tests du couplage et du rapport", "remplacer par le compte actuel"),
    ("« démonstrations sur un réseau figé de 4 nœuds »", "la page d'aide à la décision lit 19 réseaux dans Neo4j", "remplacer"),
    ("« l'ε-contrainte atteint tout le front » ; « incertitude réaliste »", "affirmations fausses du rapport initial", "ne jamais reprendre"),
    ("tracé calculé présenté comme historique", "la géométrie des simulations civiles est hypothétique", "exclure"),
    ("T2M_MAX comme température maximale", "maximum absolu ; la moyenne des maxima journaliers est utilisée", "exclure"),
    ("poster civil du 19/12 « Voyager dans l'espace d'Alexandre le Grand »", "remplacé le 23/12 par le poster « Alexandre le Grand a-t-il choisi le bon trajet ? »", "exclure"),
    ("rapport final (reports/final/rapport_final.pdf)", "retiré le 23/12 : non demandé ; archivé dans reports/archive_rapport_final_supprime_20261223/", "ne pas citer"),
    ("transport civil présenté comme résultat principal", "annexe de validation du solveur depuis le 23/12 ; le poster porte sur l'armée d'Alexandre", "exclure du poster"),
    ("« aucun itinéraire militaire n'est optimisé »", "restriction levée le 22/12 : comparaison exploratoire, conditionnelle au modèle", "remplacer"),
    ("88 663 nœuds ; 270 628 relations", "comptes avant l'import des tronçons d'Alexandre", "remplacer par les comptes actuels"),
    ("« rythme de 36 km/j » sans précision (Hindou Kouch, 329)", "rythme de base sur route plate ; la vitesse au sol est d'environ 13 km/j", "toujours préciser les deux"),
]


def fmt(v, den=None):
    if v is None:
        return "—"
    s = f"{v:,}".replace(",", " ") if isinstance(v, int) else (str(v).replace(".", ",") if isinstance(v, float) else str(v))
    return f"{s}/{den}" if den not in (None, "") else s


def schema_experimental() -> None:
    from src.graphs.neo4j_client import connect
    with connect() as g:
        pat = g.df("MATCH (a)-[r]->(b) WHERE any(l IN labels(a) WHERE l STARTS WITH 'Net' OR l = 'Network') "
                   "RETURN labels(a)[0] AS de, type(r) AS rel, labels(b)[0] AS vers, count(*) AS n")
        cnt = g.df("MATCH (n) WHERE any(l IN labels(n) WHERE l STARTS WITH 'Net' OR l = 'Network') "
                   "RETURN labels(n)[0] AS t, count(*) AS n").set_index("t").n.to_dict()
    P = {"NetVehicle": (0, 0), "NetConstraint": (0, 2), "NetLeg": (2.6, 2), "NetNode": (5.2, 2), "NetZone": (2.6, 4),
         "Network": (2.6, -0.2), "NetRoute": (5.2, 0)}
    fig, ax = plt.subplots(figsize=(10, 5.4))
    pairs = {}
    for r in pat.itertuples():
        pairs.setdefault((r.de, r.vers), []).append(f"{r.rel} ({r.n})")
    for (a, b), labs in pairs.items():
        if a not in P or b not in P:
            continue
        (x0, y0), (x1, y1) = P[a], P[b]
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color="#6B7B8C", lw=1.2, shrinkA=32, shrinkB=32,
                                                            connectionstyle="arc3,rad=0.12"))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.15, "\n".join(labs), ha="center", fontsize=7.5, color="#142C3D",
                bbox=dict(fc="white", ec="none", alpha=0.85))
    for k, (x, y) in P.items():
        ax.scatter(x, y, s=3600, color="#B39457" if k != "Network" else "#D9E3EA", zorder=3, edgecolors="white")
        ax.text(x, y, f"{k}\n{cnt.get(k, 0)}", ha="center", va="center", fontsize=8.5, zorder=4, fontweight="bold")
    ax.set_xlim(-0.9, 6.1); ax.set_ylim(-1.1, 4.8); ax.axis("off")
    ax.set_title("Espace expérimental de Neo4j (réseaux abstraits) : comptes lus dans la base", fontsize=10)
    (OUT / "figures/neo4j").mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figures/neo4j/schema_experimental.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def write(name, text):
    (OUT / name).write_text(text.strip() + "\n", encoding="utf-8")


def docs(K):
    v = {k: x["valeur"] for k, x in K.items()}
    d = {k: x["denominateur"] for k, x in K.items()}
    S = json.loads((ROOT / "results/final/summary.json").read_text(encoding="utf-8"))
    A, Bc, Dy = S["abc"], S["banc"], S["dynamique"]
    kn_rows = "\n".join(f"| {k} | {fmt(x['valeur'], x['denominateur'])} | {x['unite']} | {x['contexte']} | {x['methode']} | "
                        f"`{x['source']}` | {x['statut']} | {x['interpretation'] or '—'} | {x['limite'] or '—'} |" for k, x in K.items())
    write("POSTER_MASTER_BRIEF.md", f"""
# POSTER MASTER BRIEF — dossier définitif

Ce document est **autonome** : il suffit pour concevoir un poster A1 scientifiquement correct sans accéder au dépôt.
Il ne contient pas le poster. Tous les chiffres sont recalculés depuis les fichiers (`src/evaluation/final_numbers.py`).

## 1. Identité
- **Titre** : Alexandre le Grand a-t-il choisi le bon trajet ?
- **Sous-titre** : Graphe de connaissances Neo4j et recherche opérationnelle pour la navigation terrestre.
- **Auteur** : Fedi Jouili — 2e année, groupe A.
- **Établissement** : École Supérieure de la Statistique et de l'Analyse de l'Information (ESSAI) — Université de
  Carthage.
- **Encadrement** : ne rien mentionner.
- **Logos** : ESSAI et Université de Carthage à ajouter ; ils ne sont pas dans le dépôt (voir `assets/README.md`).

## 2. Problématique (formulation de travail, sous réserve de validation par l'enseignant)
> {PROB}

## 3. Message central (chaîne de preuve)
**Données → Graphe → Cypher → Modèles → Résultats → Aide à la décision.**
1. Les contraintes de navigation (neige, fermetures saisonnières, autonomies en eau et en vivres) sont des nœuds Neo4j
   reliés aux segments (SUBJECT_TO) et au véhicule (APPLIES_TO).
2. Cinq requêtes Cypher les transmettent à un adaptateur, puis aux solveurs exacts : étiquetage, PLNE (SCIP), PL
   (GLOP), grand M.
3. Le tableau de bord compare deux scénarios et explique les différences. Une modification dans Neo4j change le
   résultat affiché.
4. Expérience A/B/C (protocole figé), sur {v['abc_cases']} cas :
   - sans les contraintes du graphe, **{v['abc_a_unrealizable']} plans sur {v['abc_a_announced']}** annoncés
     faisables sont irréalisables (effet de l'information) ;
   - avec les mêmes informations, fichiers et Neo4j donnent la **même solution dans {v['abc_bc_equal']}/{v['abc_cases']}
     cas** (le support ne change pas l'optimum).

## 4. Séparation obligatoire des natures
- **Historique** : sources antiques lues, descriptif. Aucun classement de cible.
- **Comparaison des tronçons d'Alexandre** (exploratoire, conditionnelle au modèle ; `figures/alexandre/`) :
  durée documentée contre optimum du modèle à 30 km/j. Pella → Sestos : {v['alx_a1_doc']} j contre {v['alx_a1_opt']} j,
  route par les étapes à {v['alx_a1_trace_pct']} % de longueur de l'optimum. Hindou Kouch 329 : {v['alx_a3p_doc']}–{v['alx_a3p_doc_var']} j
  contre {v['alx_a3p_opt']} j ; il faut un **rythme de base** de {v['alx_a3p_base']} km/j **sur route plate**, soit
  **{v['alx_a3p_sol']} km/j au sol**. Gédrosie : {v['alx_a4_doc']} j contre {v['alx_a4_opt']} j, aucun rythme plausible.
  Deux résultats : (i) la fermeture stricte des cols ({v['alx_a3p_strict_T']} j en avril) est réfutée par la traversée
  de 329 ; (ii) sur Babylone → Suse, une somme pondérée n'atteint que {v['alx_a2_supported']} des {v['alx_a2_front']}
  compromis du front, le plafond de jours secs les atteint tous. Toujours écrire « sous les hypothèses du modèle ».
- **Climat moderne** : NASA POWER 2001–2025, approximation déclarée.
- **Expérimental abstrait** : réseaux S, A, B, N07…, sans lieu réel, pour les expériences contrôlées.
- **Transport de l'armée d'Alexandre** : durée minimale de chaque tronçon selon la charge de l'armée (troupe en
  marche 30 km/j, armée chargée 20 km/j, convoi lourd 12 km/j) ; par exemple Babylone → Suse : {v['alx_a2_opt']},
  {v['alx_a2_p20']} et {v['alx_a2_p12']} jours (source : {v['alx_a2_doc']} jours). Plan de marche jour par jour dans
  l'onglet « Transport de l'armée d'Alexandre » de la cartographie (`figures/dashboard/18_cartographie_alexandre.png`).
- **Validation du solveur (annexe, hors poster)** : trajets civils fictifs, protocole confirmatoire gelé
  (`tables/comparaison.csv`, `tables/hypotheses.csv`). Ce n'est pas un résultat sur Alexandre.
- **Synthétique** : comparaison d'algorithmes et expérience de testabilité sur instances générées (protocoles gelés).

## 5. Chiffres clés (à utiliser tels quels)
| Clé | Valeur | Unité | Contexte | Méthode | Fichier source | Statut | Interprétation | Limite |
|---|---|---|---|---|---|---|---|---|
{kn_rows}

## 6. Structure recommandée (A1 paysage, 841 × 594 mm, trois colonnes, fond blanc ou ivoire)
Le poster livré (`poster.pdf`) suit l'ordre : en-tête avec les logos officiels de l'ESSAI et de l'Université de
Carthage (`assets/`), bandeau de six chiffres clés et chaîne fonctionnelle (Neo4j → Cypher → Python → solveurs →
Streamlit) ; sections numérotées dans l'ordre de lecture : à gauche, 1 contexte, problématique et objectifs, 2 données
et sources, 3 graphe de connaissances (`figures/neo4j/schema_experimental.png`) et mise à jour dynamique ; au centre,
4 modèles M1 à M4 (`figures/modeles/v3_abstrait_M1_reseau_front.png`) et 5 validation numérique ; à droite, 6 toute la
campagne (`figures/alexandre/campagne_ordre.png` : mêmes trois traits et mêmes couleurs que la carte résumée du tableau
de bord ; légende, verdict, trois chiffres) et 7 tableau de bord (`figures/dashboard/tableau_de_bord_campagne.png`) ;
en bas, 8 conclusion et limites, références numérotées (citées [n] dans le texte, toutes dans
`references/references.bib` ou les fichiers bruts) et code QR du dépôt.
Autre organisation possible :
1. **Problématique**, avec la chaîne de preuve en bandeau (`figures/couplage/couplage.png`).
2. **Données et contraintes** : sources vérifiées, climat moderne déclaré, contraintes physiques adaptant la
   réglementation (`figures/historique/v3_historique_climat_moderne.png`).
3. **Neo4j et Cypher** : schéma réel (`figures/neo4j/schema_experimental.png`), une requête Q33, et les comptes.
4. **Modélisation** : trois blocs d'équations (`05_Mathematical_Models.md`).
5. **Couplage fonctionnel** : étapes exécutées, mise à jour dynamique.
6. **Résultats** : A/B/C (`figures/experiences/abc_comparaison.png`), front M1, PL et dual (M2), banc d'essai.
7. **Tableau de bord** : `figures/dashboard/16_decision.png` et `17_couplage.png`.
7 bis. **Cartographie** (page « Cartographie et trajectoires » du tableau de bord, en onglets) :
   - onglet « Carte historique », descriptif : carte en relief (`figures/cartographie/carte_historique_relief.png`,
     ou `carte_relief_hydrographie.png`) : {v['carto_located']} épisodes localisés sur {d['carto_located']}, numérotés
     dans l'ordre chronologique et colorés par période, {v['carto_routes']} itinéraires décrits avec le sens de leurs
     tronçons, segments **schématiques**, incertitudes de localisation ; capture `figures/dashboard/18_cartographie.png` ;
   - onglet « Vue d'ensemble des 19 réseaux » : solutions calculées par les solveurs
     (`figures/cartographie/solutions_abstraites_19_reseaux.png`, capture `18_cartographie_vue_ensemble.png`) ;
   - onglet « Réseau expérimental », les trajectoires calculées sur réseau abstrait (`figures/cartographie/trajectoires_reseau_abstrait.png`,
     `front_pareto_solutions.png`) ;
   - preuve du couplage dynamique : `figures/cartographie/avant_apres_neo4j.png`, et les captures
     `figures/dashboard/18_cartographie_neo4j_avant.png` / `18_cartographie_neo4j_apres.png` ;
   - carte historique : couleur = période (334–333 bleu nuit, 332–331 violet, 330–328 framboise, 327–326 orange,
     325–323 ocre) ; tirets foncés = itinéraires décrits ; pointillés = ordre chronologique (lien, pas un tracé) ;
   - réseaux abstraits : rouge = durée minimale ; vert = déficit minimal ; orange = point choisi du front ;
     gris = arc non sélectionné ; rouge foncé = arc fermé ; ardoise = référence (avant / après) ;
   - versions vectorielles (SVG, PDF) à côté de chaque PNG. Ne jamais superposer une trajectoire calculée à la carte
     historique.
8. **Validation** : tableau de concordance (`10_Validation.md`).
9. **Conclusion et limites** (`11_Conclusions_and_Limitations.md`) ; bibliographie compacte (`12_Bibliography.md`).

Les textes prêts à intégrer sont dans `13_Poster_Ready_Content.md`. Les éléments obsolètes à exclure sont dans
`14_Information_Verification.md`.
""")
    write("00_README.md", """
# Poster_Package_Definitive — index

| Fichier | Contenu |
|---|---|
| POSTER_MASTER_BRIEF.md | document autonome (identité, problématique, chiffres clés complets, structure) |
| 01_Project_Overview.md | vue d'ensemble et objectifs |
| 02_Professor_Requirements.md, professor_compliance.csv | matrice de conformité finale |
| 03_Data_and_Sources.md | données, sources, climat, hypothèses |
| 04_Neo4j_and_Cypher.md | schéma réel, comptes, requêtes |
| 05_Mathematical_Models.md, formulations/ | M1, M2, M3, multicritère (LaTeX) |
| 06_Neo4j_Solver_Integration.md | chaîne fonctionnelle et tests de bout en bout |
| 07_Comparative_Experiment.md | expérience A/B/C et mise à jour dynamique |
| 08_Benchmark_Results.md | banc d'essai complémentaire |
| 09_Dashboard.md | tableau de bord et captures |
| 10_Validation.md | validation scientifique et technique |
| 11_Conclusions_and_Limitations.md | conclusion, limites |
| 12_Bibliography.md, references/references.bib | bibliographie |
| 13_Poster_Ready_Content.md | textes prêts à intégrer, par section |
| 14_Information_Verification.md | table de vérification des chiffres ; éléments obsolètes |
| key_numbers.csv, figures_catalog.csv | chiffres avec leur source ; figures avec leur source |
| figures/, tables/, assets/ | ressources |
""")
    write("01_Project_Overview.md", f"""
# 1. Vue d'ensemble

**Problématique.** {PROB}

**Objectifs.**
1. Graphe Neo4j conforme au schéma du sujet, avec la provenance des données historiques.
2. Extraction par Cypher des paramètres et des contraintes.
3. Modèles exacts validés : RCSPP (programmation dynamique, PLNE), PL et dualité, grand M, multicritère.
4. Démonstration expérimentale de l'apport du couplage.
5. Tableau de bord comparant deux scénarios.
6. Comparaison exploratoire, conditionnelle au modèle, de quatre tronçons documentés avec leur optimum.

**Volets.**
- *Historique* (descriptif) : {v['observations_total']} observations vérifiées, {v['army_rows']} effectifs,
  {v['supply_rows']} ravitaillements, {v['weather_rows']} épisodes météo, {v['param_rows']} paramètres,
  {v['climate_points']} points climatiques modernes.
- *Expérimental* (abstrait) : {v['networks']} réseaux enregistrés dans Neo4j.
- *Tronçons d'Alexandre* (exploratoire) : quatre tronçons, {v['alx_steps']} étapes et {v['alx_solutions']} solutions
  dans Neo4j ; voir `experiments/NOTE_alexandre_exploratoire.md` (copie : `tables/NOTE_alexandre_exploratoire.md`).
""")
    rows = [
        ("Fiche descriptive du véhicule", "Army (historique) ; NetVehicle (expérimental)", "pages Fiche du système de déplacement et Aide à la décision (fiche du véhicule lue dans Neo4j, Q34)", "captures 13_armee, 16_decision", "Satisfait avec adaptation justifiée", "caractéristiques historiques partiellement chiffrées"),
        ("Étapes (ports d'escale)", "Place / NetNode", "Neo4j, DEPARTS_FROM / ARRIVES_AT", "validation Neo4j", "Satisfait avec adaptation justifiée", "—"),
        ("Contraintes (réglementation)", "Constraint / NetConstraint : neige, fermeture, autonomies", "SUBJECT_TO, APPLIES_TO ; lues par Cypher et appliquées par les solveurs", "tests de couplage, A/B/C", "Satisfait avec adaptation justifiée", "contraintes physiques, pas juridiques"),
        ("Météo et climat", "normales modernes ; profils synthétiques (expérimental)", "WeatherZone / NetZone ; alertes", "climate_monthly.csv", "Satisfait avec adaptation justifiée", "climat moderne, approximation"),
        ("Indicateurs (durée, consommation, sécurité)", "durée, jours sans eau, ressources, violations", "comparaison de deux scénarios", "capture 16_decision", "Partiellement satisfait", "pas d'indicateur de confort"),
        ("Neo4j : Ship, Port, Regulation, WeatherZone, Route, Leg", "Ship → Army, GeoParameters (rythme), NetVehicle ; Port → Place, NetNode ; Route/Leg → Route, Leg, GEO_STEP, GeoSegment, NetRoute, NetLeg ; WeatherZone → WeatherZone, ClimateCell, NetZone ; Regulation → Constraint, règle de neige, NetConstraint", "base Neo4j ; tableau de correspondance du poster", "validation_report.json", "Satisfait avec adaptation justifiée", "—"),
        ("Relations imposées", "identiques", "DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO", "comptes et extrémités vérifiés", "Satisfait", "—"),
        ("Cypher alimentant les modèles", "5 requêtes d'extraction", "lire_neo4j → vers_modele → solveurs", "test_coupling.py", "Satisfait", "—"),
        ("Solveurs (OR-Tools, NetworkX)", "SCIP, GLOP, HiGHS ; NetworkX (comparaison d'algorithmes)", "src/logistics/model.py", "tests", "Satisfait", "—"),
        ("Routage sous contraintes météorologiques", "RCSPP dépendant du temps (neige, fermetures, attente)", "réseaux abstraits ; tronçons d'Alexandre ; validation civile en annexe", "NET-SAISON, A/B/C, figures/alexandre", "Satisfait avec adaptation justifiée", "climat moderne"),
        ("Comparaison du trajet réel et de l'optimum", "tronçons documentés : optimum (a), étapes imposées (b), durée rapportée (c)", "page « Les choix d'Alexandre », simulateur « Et si ? »", "results/alexandre/synthese.csv", "Satisfait (exploratoire)", "verdicts conditionnels au modèle"),
        ("Arbitrage vitesse / consommation / horaires", "front (arrivée, jours sans eau), sensibilité, multicritère", "page d'aide à la décision", "front, compromis", "Partiellement satisfait", "la vitesse est un paramètre, pas une variable de décision"),
        ("Vérification de conformité", "rejeu d'un plan sous les contraintes complètes (violations)", "coupling.rejouer", "A/B/C", "Satisfait", "—"),
        ("Optimisation multicritère", "Pareto, ε-contrainte, somme pondérée, supportées, Proposition 1", "réseaux abstraits", "tests, page", "Satisfait", "Proposition 1 prudente"),
        ("Alertes", "neige, chaleur, pluie, altitude ; fermetures par mois", "pages Climat, étapes et ressources, Aide à la décision (alertes du plan)", "captures", "Satisfait", "—"),
        ("Cartes", "atlas, réseaux abstraits et transport de l'armée d'Alexandre géoréférencé (plan de marche)", "pages", "captures", "Satisfait avec adaptation justifiée", "les tracés calculés restent des simulations du modèle"),
        ("Scénarios interactifs et comparaison des décisions", "deux scénarios côte à côte, résolution à la demande", "page d'aide à la décision", "test AppTest", "Satisfait", "réseaux abstraits"),
        ("Tableau de bord connecté à Neo4j et aux solveurs", "Streamlit dans Docker", "étapes exécutées affichées", "tests, captures", "Satisfait", "—"),
        ("Validation de la valeur ajoutée du couplage", "expérience A/B/C figée + mise à jour dynamique", f"{v['abc_a_unrealizable']}/{v['abc_a_announced']} plans A irréalisables ; B = C {v['abc_bc_equal']}/{v['abc_cases']}", "results/final/", "Satisfait", "le support n'améliore pas l'optimum ; c'est l'information qui compte"),
        ("Durée d'un mois", "—", "—", "—", "Non vérifiable", "le volume dépasse visiblement un mois"),
    ]
    with (OUT / "professor_compliance.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["exigence", "adaptation_terrestre", "implementation", "preuve", "statut", "limites"])
        w.writerows(rows)
    write("02_Professor_Requirements.md", "# 2. Conformité au sujet\n\n| Exigence | Adaptation | Implémentation | Preuve | Statut | Limites |\n|---|---|---|---|---|---|\n"
          + "\n".join("| " + " | ".join(r) + " |" for r in rows))
    write("03_Data_and_Sources.md", f"""
# 3. Données et sources

- **Données brutes** : {v['raw_files']} fichiers, dont {v['raw_conformes']} empreintes conformes au journal de {v['sources_downloaded']} sources. Trois empreintes locales seules.
- **Observations historiques** : {v['observations_total']} ({v['observations_retenues']} retenues), chacune avec un
  extrait vérifié dans le chapitre cité. Auteurs : Arrien, Diodore, Plutarque, Quinte-Curce, Justin. Lieux :
  Pleiades.
- **Ressources** :
  - {v['army_rows']} effectifs ;
  - {v['supply_rows']} ravitaillements ;
  - {v['weather_rows']} épisodes météo ;
  - {v['param_rows']} paramètres : ration d'une chénice, eau OMS, cheval OMAFRA, énergie FAO, USDA, vitesse
    ORBIS de 30 km/j ;
  - autonomies : 4 jours d'eau, 30 jours de vivres.
- **Climat** : NASA POWER (MERRA-2) 2001–2025, {v['climate_points']} points, moyenne des **maxima journaliers**. Le
  maximum absolu dépasse cette moyenne de {v['tmax_gap']} °C en moyenne et n'est pas utilisé. On compte
  {v['climate_alerts']} alertes, dont {v['heat_alerts']} de chaleur. C'est une **approximation moderne**.
- **Réseaux expérimentaux** : {v['networks']} réseaux définis dans `src/logistics/networks.py` (graines fixées),
  stockés en JSON avec SHA-256.
- **Non documenté, jamais complété** : distances de route exactes, points d'eau intermédiaires, effectifs d'ensemble
  de l'armement et des bêtes de somme (seules des mentions ponctuelles existent :
  `Data/metadata/army_equipment_observations.csv`), climat antique.
""")
    write("04_Neo4j_and_Cypher.md", f"""
# 4. Neo4j et Cypher

- **Base** : Neo4j 5.26 (Docker, 127.0.0.1), {v['neo4j_nodes']} nœuds et {v['neo4j_rels']} relations, dont
  {v['neo4j_exp_nodes']} nœuds expérimentaux. Les espaces historique et expérimental sont **séparés** : aucune
  relation ne les relie, ce que contrôle la validation.
- **Tronçons d'Alexandre** : {v['alx_neo4j_nodes']} nœuds (dont {v['alx_solutions']} solutions réécrites) et
  {v['alx_steps']} étapes GEO_STEP ; relations VIA (étape documentée) et HAS_SOLUTION.
- **Validation** : {v['neo4j_checks_ok']}/{d['neo4j_checks_ok']} contrôles. Les comptes égalent les fichiers ; ni
  doublon ni relation documentaire sans source ; inventaire des tronçons relu dans la base ; réimport idempotent ;
  persistance après redémarrage.
- **Requêtes** : {v['cypher_queries']} requêtes documentées, dont Q31–Q35 pour les réseaux expérimentaux.
- **Figures** : `figures/neo4j/schema_experimental.png` et `figures/neo4j/v3_neo4j_schema.png`.

Requête d'extraction des contraintes (Q33) :
```cypher
MATCH (l:NetLeg {{net_id: $id}})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle)
RETURN l.leg_id AS arc, k.type AS contrainte, s.mois AS mois, k.valeur AS valeur
```
""")
    write("05_Mathematical_Models.md", r"""
# 5. Modèles (formulations complètes : `formulations/formulations.tex` et `.pdf`)

**M1 — plus court chemin sous contraintes de ressources** (réseau espace-temps, fermetures saisonnières, attente).
- Étiquette $(i,t,w,f,\delta)$. Transition admissible si l'arc est ouvert, $f\ge\tau$ et $\delta+(\tau-w)^+\le\varepsilon$.
- Dominance à $(i,t)$ égal : $w\ge w'$, $f\ge f'$ et $\delta\le\delta'$.
- PLNE : flot unitaire $x_a\in\{0,1\}$, ressources $W,F,\Delta$ ; $M_W=\bar W+c_{\max}$ et $M_F=\bar F+c_{\max}$ sont
  les plus petites constantes communes à tous les arcs ; $M_\Delta=\min(\varepsilon,H)+c_{\max}$ est valide sans être minimale.

**M2 — programmation linéaire et dualité** (dépôts).
- Primal : $\min\sum c_kq_k$ s.c. $y_{k-1}+q_k+r_k-y_k=\tau_{k-1}$, $y_k\le F$, $y_k\ge\tau_k$.
- Dual : $\max\sum\tau_{k-1}u_k+F\sum v_k+\sum\tau_kw_k$ s.c. $-u_k+u_{k+1}+v_k+w_k\le0$, $u_k\le c_k$.
- Valeur marginale d'un jour de besoin : $u_{k+1}+w_k$.

**M3 — PLNE et grand M.** $q_k\le F z_k$ avec $z_k\in\{0,1\}$ et $\sum z_k\le K'$ ; $M=F$ est valide
($q_k\le F-a_k\le F$) et atteint quand le convoi arrive sans stock.

*Clés du fichier `tables/exemples_manuels.json`* : « M1 » est l'exemple du réseau simple (modèle M1), « M2 » l'exemple
de fenêtre saisonnière (modèle M1 avec attente), « M3 » l'exemple des dépôts (modèles M2 et M3).

**Multicritère.** Pareto sur cinq critères, ε-contrainte, somme pondérée normalisée, test « supportée » par PL,
Proposition 1 (efficacité possible ou nécessaire). La somme pondérée n'atteint pas les points non supportés.
""")
    write("06_Neo4j_Solver_Integration.md", f"""
# 6. Couplage Neo4j – solveurs (exécuté et testé)

1. **Connexion** : authentification par `.env`.
2. **Requêtes** : 5 requêtes (`networks.Q`).
3. **Données** : réseau, véhicule, étapes, zones, arcs (DEPARTS_FROM, ARRIVES_AT, CROSSES), contraintes
   (SUBJECT_TO → APPLIES_TO).
4. **Adaptation** : `vers_modele`, qui refuse les données invalides.
5. **Résolution** : étiquetage, PLNE, PL, grand M.
6. **Résultats** : itinéraire, front, duaux ou diagnostic d'infaisabilité.
7. **Comparaison** : deux scénarios dans le tableau de bord ; route calculée réécrite (NetRoute).

**Preuves** (`tests/test_coupling.py`, `dashboard/tests/test_dashboard.py`) :
- modèle Neo4j = modèle fichier pour les {v['networks']} réseaux ;
- valeurs manuelles retrouvées depuis Neo4j ;
- infaisabilité expliquée ;
- données invalides refusées ;
- absence de connexion signalée ;
- import idempotent ;
- modification dans Neo4j visible dans le tableau de bord ;
- NetRoute enregistrée.
""")
    write("07_Comparative_Experiment.md", f"""
# 7. Expérience comparative A/B/C (protocole figé, SHA-256 `{A['protocole_sha256'][:16]}…`)

| Configuration | Le solveur reçoit | Source |
|---|---|---|
| A | topologie, distances, véhicule, ressources ; **sans** contraintes saisonnières SUBJECT_TO | fichiers |
| B | toutes les informations | fichiers JSON |
| C | toutes les informations | Neo4j (Cypher) |

**Résultats** ({v['abc_cases']} cas : {A['reseaux']} réseaux × 4 mois) :
- **B contre C** :
  - données identiques {A['donnees_B_egales_C']}/{A['cas']} ;
  - solutions identiques {v['abc_bc_equal']}/{v['abc_cases']} ;
  - extraction médiane : {v['abc_extract_cypher_ms']} ms par Cypher, contre {v['abc_extract_files_ms']} ms depuis un
    fichier.
- **A contre B** :
  - {v['abc_a_announced']} plans A annoncés faisables, dont **{v['abc_a_unrealizable']} irréalisables** sous les
    vraies contraintes ;
  - {v['abc_a_violations']} arcs fermés empruntés ; retard maximal de {v['abc_a_delay_max']} jours ;
  - {v['abc_a_food']} de ces plans comptent aussi des jours sans vivres ;
  - hors NET-INCOMPATIBLE (fermeture permanente, ignorée aussi par A : un plan irréalisable chaque mois), plans
    irréalisables : {v['abc_a_unreal_winter']}/{d['abc_a_unreal_winter']} au départ de janvier,
    {v['abc_a_unreal_other']}/{d['abc_a_unreal_other']} en avril, juillet ou octobre ;
  - {v['abc_b_infeasible_a_feasible']} cas où A annonce un plan alors que B prouve qu'il n'en existe aucun.
- **Contrôle PLNE sur B** (SCIP, limite de 120 s) :
  - conclue dans {d['abc_labeling_milp']} cas sur {v['abc_cases']} ({v['abc_milp_optimal']} optimums,
    {v['abc_milp_infeasible']} infaisabilités prouvées) ;
  - étiquetage = PLNE dans {v['abc_labeling_milp']}/{d['abc_labeling_milp']} de ces cas ({v['abc_milp_disagree']} désaccord) ;
  - {v['abc_milp_timeouts']} cas non conclus, rapportés tels quels ; repris hors protocole : étiquetage confirmé dans
    {v['compl_confirmed']}/{d['compl_confirmed']} des cas repris (exhaustif ≤ 1 000 000 d'états, PLNE ≤ 600 s).
- Les temps ont été mesurés sur une machine chargée : ils sont indicatifs.

**Mise à jour dynamique** (NET-DYN) : {v['dyn_ok']}/{d['dyn_ok']} contrôles. Itinéraires successifs :
{Dy['arrivees']}.

**Interprétation.** L'information portée par le graphe change la décision : sans elle, des plans sont faux. Le
support Neo4j ne change pas l'optimum et ralentit l'extraction. Son apport est l'intégration typée des contraintes,
la provenance et la mise à jour sans code. Neo4j n'est pas un solveur.
""")
    write("08_Benchmark_Results.md", f"""
# 8. Banc d'essai complémentaire

**RCSPP** : {v['bench_cases']} cas sur des réseaux en couches de 6 à 22 nœuds, dont {v['bench_feasible']} faisables.
- Étiquetage = PLNE : {v['bench_lab_milp']}/{d['bench_lab_milp']} cas conclus par la PLNE en 120 s
  ({v['bench_milp_timeouts']} non conclus, rapportés).
- Exploration exhaustive : exécutée sur {v['bench_exh_run']} cas, concordante sur
  {v['bench_lab_exh']}/{v['bench_exh_run']}. Les {v['bench_exh_cap']} cas restants dépassent le plafond de 400 000
  états et sont rapportés, pas exclus.
- Étiquetage confirmé par au moins une des deux méthodes : {v['bench_verified']}/{d['bench_verified']} ; aucun
  désaccord. Le cas restant a été repris hors protocole.
- Le temps médian de la PLNE ne croît pas avec le nombre de nœuds (il est le plus fort pour 10 nœuds). Temps mesurés
  sur une machine chargée : indicatifs.

**Dépôts** : {v['bench_dep_cases']} chaînes de 4 à 12 arcs, dont {v['bench_dep_feasible']} faisables.
- Grand M = énumération : {v['bench_dep_bigm']}/{v['bench_dep_feasible']}.
- Dualité forte : {v['bench_dep_dual']}/{v['bench_dep_feasible']}.

**Bancs antérieurs** :
- petits réseaux : {v['v3_rcspp_agree']}/{d['v3_rcspp_agree']} (étiquetage = PLNE = force brute) ;
- grand M : {v['v3_dep_agree']}/{d['v3_dep_agree']} ;
- contrôle indépendant de l'audit : {v['audit_rcspp']}/{d['audit_rcspp']} et {v['audit_depots']}/{d['audit_depots']}.

**Temps par taille** : {Bc['par_taille']}.
""")
    write("09_Dashboard.md", """
# 9. Tableau de bord

Streamlit dans Docker (127.0.0.1:8501 ; 8502 si ce port est occupé, voir le README), connecté à Neo4j et à
OR-Tools. Un parcours principal en sept pages (accueil et résultats, choix d'Alexandre, cartographie, climat et
étapes, aide à la décision, Neo4j et Cypher, conclusions), puis les annexes de méthode et d'études historiques ; chaque
page principale commence par « Comment lire cette page ».

La page **Les choix d'Alexandre** lit dans Neo4j les solutions (a), (b), (c) de chaque tronçon : carte, verdict
conditionnel, vitesse au sol et rythme de base équivalent (route plate), durée par mois et par rythme. Son simulateur
« Et si ? » relance le solveur à la demande (mois, rythme 12 à 30 km/j, fermeture stricte des cols, étapes imposées,
plafond de jours secs, réglages de neige), avec trois scénarios prêts à l'emploi.

La page **Aide à la décision et scénarios** :
- liste les réseaux depuis Neo4j et affiche la fiche du véhicule et les contraintes SUBJECT_TO (actives ou
  informatives) ;
- règle **deux scénarios côte à côte** : mois, information complète ou incomplète, neige, budget ε, attente ;
- résout par étiquetage (exact) et affiche le statut de la solution ; la PLNE est un contrôle lancé sur demande
  (limite interactive de 30 s) : une limite atteinte n'est jamais présentée comme une infaisabilité ;
- compare les indicateurs, rejoue un plan décidé sans les contraintes et **explique pourquoi les résultats diffèrent** ;
- propose une **synthèse pour la décision** (plan, contraintes respectées, alertes, alternative et coût du compromis) ;
- montre le front exact, les compromis des itinéraires admissibles et la sensibilité au mois ;
- n'applique le modèle des dépôts qu'aux itinéraires que seule l'autonomie en vivres rend infaisables ;
- enregistre une NetRoute (mode Exploration).

La page **Cartographie et trajectoires** sépare trois usages.
- **transport de l'armée d'Alexandre** : une carte cadrée par tronçon (trajet optimal, étapes d'Arrien, lieux
  nommés), puis un planificateur (tronçon, mois, charge de l'armée, règle de neige) qui relance le solveur depuis
  Neo4j et donne le plan de marche jour par jour ;
- **carte historique** (descriptive) : relief hors ligne (Natural Earth, reprojeté en Web Mercator), régions antiques
  (AWMC), mers, fleuves et reliefs ; épisodes numérotés dans l'ordre chronologique et colorés par période ; ordre
  chronologique et itinéraires décrits tracés en droites schématiques, avec le sens des déplacements connus, jamais
  reliés quand la base ne le permet pas ; halos d'incertitude ; cadrage automatique sur les objets affichés, quelle que
  soit la largeur de l'écran ; filtres (périodes, chronologie, itinéraires, types, régions) ; fiche au clic et
  chronologie numérotée ;
- **espace expérimental** : vue d'ensemble des 19 réseaux abstraits (solutions des solveurs : durée minimale, déficit
  minimal, front de Pareto, sans contraintes, configuration A rejouée ; un clic ouvre le réseau), réseau détaillé avec
  superposition de la référence quand une contrainte est désactivée, comparaison de deux scénarios, avant / après une
  modification dans Neo4j. Aucune solution abstraite n'est projetée sur un lieu réel.

La validation du solveur sur des trajets civils (protocole gelé) est une page d'annexe. Une autre annexe, **Ordre des
conquêtes et détour côtier**, chiffre en jours de marche l'ordre des villes prises (comparé à tous les ordres possibles,
résolution exacte) et le détour par Tyr et l'Égypte ; elle ne juge pas la valeur des villes. Les étapes réellement
exécutées sont affichées avec leur durée. La page **Valeur ajoutée du couplage** présente
l'expérience A/B/C, la mise à jour dynamique et le banc d'essai. Toutes les captures (`figures/dashboard/`) sont
prises sur l'application réelle.
""")
    write("10_Validation.md", f"""
# 10. Validation

| Contrôle | Résultat | Preuve |
|---|---|---|
| Tests (`pytest tests dashboard/tests`) | {v['tests_passed']} réussis, {v['tests_failed']} échecs, {v['tests_skipped']} ignorés | `tables/pytest_final.log` |
| Neo4j (validation avec réimport) | {v['neo4j_checks_ok']}/{d['neo4j_checks_ok']} | `tables/validation_report.json` |
| Couplage B = C | {v['abc_bc_equal']}/{v['abc_cases']} | `tables/abc.csv` |
| Étiquetage = PLNE (banc, cas conclus en 120 s) | {v['bench_lab_milp']}/{d['bench_lab_milp']} | `tables/banc_rcspp.csv` |
| Étiquetage confirmé par PLNE ou exhaustif (banc) | {v['bench_verified']}/{d['bench_verified']} | idem |
| Étiquetage = PLNE (A/B/C, cas conclus en 120 s) | {v['abc_labeling_milp']}/{d['abc_labeling_milp']} | `tables/abc.csv` |
| Cas non conclus repris (hors protocole) | {v['compl_confirmed']}/{d['compl_confirmed']} confirmés, {v['compl_disagree']} désaccord | `tables/complement_non_conclus.csv` |
| Étiquetage = exhaustif | {v['bench_lab_exh']}/{v['bench_exh_run']} | idem |
| Grand M = énumération | {v['bench_dep_bigm']}/{v['bench_dep_feasible']} | `tables/banc_depots.csv` |
| Dualité forte | {v['bench_dep_dual']}/{v['bench_dep_feasible']} | idem |
| Mise à jour dynamique | {v['dyn_ok']}/{d['dyn_ok']} | `tables/dynamique.json` |
| Exemple des dépôts, M2 (coût du PL) | {v['m3_cost']} jour·km = calcul manuel | `tables/exemples_manuels.json` (clé « M3 ») |
| Installation dans un environnement neuf | requirements.txt installé ; tests du cœur réussis | `results/final/evidence/` |

Des tests verts n'excluent pas toute erreur : un banc d'essai a révélé, puis fait corriger, un défaut de stock
négatif en route.
""")
    write("11_Conclusions_and_Limitations.md", f"""
# 11. Conclusion et limites

**Conclusion.** Le couplage graphe de connaissances – recherche opérationnelle fonctionne de bout en bout et
s'évalue :
- l'information structurée par le graphe change la décision : {v['abc_a_unrealizable']}/{v['abc_a_announced']} plans
  faux sans elle ;
- le support Neo4j n'améliore ni l'optimum ni le temps, mais intègre, trace et propage les contraintes.

Les modèles exacts sont validés, et le tableau de bord compare des scénarios. Volet historique :
- la question « l'itinéraire historique était-il optimal ? » est **non testable** avec les sources disponibles ;
- les durées rapportées donnent une concordance large (Hindou Kouch 327), un calibrage (329) et un désaccord
  (Gédrosie) ;
- comparaison exploratoire des tronçons, sous les hypothèses du modèle : route proche de l'optimum là où elle est
  connue (Pella → Sestos) ; écart de durée expliqué par le rythme ; la traversée de 329 ({v['alx_a3p_sol']} km/j au sol,
  rythme de base de {v['alx_a3p_base']} km/j sur route plate) réfute la fermeture stricte des cols ; en Gédrosie,
  aucun rythme plausible n'explique la durée ;
- sur un front discret, l'ε-contrainte atteint des compromis qu'aucune somme pondérée ne trouve
  ({v['alx_a2_unsupported']} sur {v['alx_a2_front']} pour Babylone → Suse).

**Limites.**
- Réseaux abstraits de 22 nœuds au plus.
- Ordres de grandeur déclarés.
- Climat moderne.
- Eau modélisée en jours.
- Critères de ressources corrélés à la durée.
- Proposition 1 prudente.
- Pas d'indicateur de confort.
- Confrontation historique descriptive ; comparaison des tronçons exploratoire et conditionnelle au modèle.
""")
    write("12_Bibliography.md", """
# 12. Bibliographie (références réellement utilisées ; DOI vérifiés par Crossref)

- Irnich & Desaulniers (2005). *Shortest Path Problems with Resource Constraints*. doi:10.1007/0-387-25486-2_2
- Ehrgott (2005). *Multicriteria Optimization*. Springer.
- Haimes, Lasdon & Wismer (1971). ε-contrainte. *IEEE Trans. SMC*.
- Miller, Tucker & Zemlin (1960). *J. ACM* 7(4).
- Lahdelma & Salminen (2001). SMAA-2. *Operations Research* 49(3). doi:10.1287/opre.49.3.444.11220
- Kendall (1938). *Biometrika* 30. doi:10.1093/biomet/30.1-2.81
- Gelaro et al. (2017). MERRA-2. *J. Climate* 30. doi:10.1175/JCLI-D-16-0758.1
- Scheidel (2015). ORBIS. doi:10.2139/ssrn.2609654
- OMS (2020) ; FAO/OMS/UNU (2004) ; OMAFRA (2023) ; USDA FoodData Central ; NASA POWER ; Smith (1890).
- Perron & Furnon. OR-Tools 9.15 ; Neo4j 5.26 ; Hagberg et al. (2008), NetworkX.
- Arrien (trad. Chinnock, 1884) ; Diodore XVII (trad. Welles, 1963) ; Plutarque (trad. Perrin, 1919) ; Pleiades.

Le fichier complet est `references/references.bib`.
""")
    write("13_Poster_Ready_Content.md", f"""
# 13. Textes prêts à intégrer

**Alexandre le Grand a-t-il choisi le bon trajet ?** (exploratoire, sous les hypothèses du modèle)
- Pella → Sestos : {v['alx_a1_doc']} j documentés, {v['alx_a1_opt']} j pour l'optimum ; la route par les étapes
  d'Arrien diffère de l'optimum de {v['alx_a1_trace_pct']} % en longueur : l'écart tient au rythme, pas au trajet.
- Hindou Kouch 329 : {v['alx_a3p_doc']}–{v['alx_a3p_doc_var']} j documentés, {v['alx_a3p_opt']} j pour l'optimum ;
  rythme de base équivalent {v['alx_a3p_base']} km/j **sur route plate**, soit {v['alx_a3p_sol']} km/j **au sol**.
- **La neige ralentit, elle ne ferme pas** : la fermeture stricte des cols donne {v['alx_a3p_strict_T']} j en avril
  et aucun trajet de janvier à mars, contre {v['alx_a3p_doc']}–{v['alx_a3p_doc_var']} j rapportés : règle réfutée.
- **Le plafond ε bat la somme pondérée** : Babylone → Suse, {v['alx_a2_front']} compromis exacts, une somme pondérée
  n'en atteint que {v['alx_a2_supported']} ; avec 0,5 jour sec, {v['alx_a2_cap_T']} j et une autre route de
  {v['alx_a2_cap_km']} km.
- Correspondance du sujet : Ship → Army / GeoParameters / NetVehicle ; Port → Place / NetNode ; Route/Leg → Route,
  Leg, GEO_STEP, GeoSegment / NetLeg ; WeatherZone → WeatherZone, ClimateCell / NetZone ; Regulation → Constraint,
  règle de neige / NetConstraint.

**Toute la campagne : l'ordre des villes** (exploratoire, relief continu, 30 km/j)
- Trajectoire documentée d'Ilion (334) à Babylone (323), {v['camp_lieux']} lieux : {v['camp_traj_j']} jours de marche,
  {v['camp_traj_km']} km.
- Meilleur ordre des mêmes villes, batailles imposées respectées : {v['camp_phases_j']} jours ; l'ordre suivi coûte
  {v['camp_prix_j']} jours de plus ({v['camp_prix_pct']} %).
- L'ordre suivi est le meilleur dans {v['camp_phases_opt']} des {v['camp_phases_var']} phases où il pouvait varier ;
  Haute-Asie : rang {v['camp_p4_rang']} sur {v['camp_p4_ordres']}, {v['camp_p4_ecart_j']} jours de plus (Hindou Kouch
  franchi deux fois).
- Sans aucune contrainte (borne) : {v['camp_libre_opt_j']} jours, {v['camp_libre_gain_j']} de moins que l'ordre suivi
  des mêmes villes ({v['camp_libre_gain_pct']} %) ; la même boucle dans l'autre sens coûte {v['camp_inverse_j']} jour
  de plus.
- Contrôles : mailles de 1′ contre 2′, écart ≤ {v['camp_res_max']} % ; déserts deux fois plus lents, même meilleur
  ordre dans {v['camp_desert_meme']} phases sur 6.

**Transport de l'armée : la charge compte.** Durée minimale à 30, 20 et 12 km/j (mois documenté) : A1
{v['alx_a1_opt']}, {v['alx_a1_p20']}, {v['alx_a1_p12']} j ; A2 {v['alx_a2_opt']}, {v['alx_a2_p20']}, {v['alx_a2_p12']} j ;
A3 (329) {v['alx_a3p_opt']}, {v['alx_a3p_p20']}, {v['alx_a3p_p12']} j ; A3 (327) {v['alx_a3e_opt']}, {v['alx_a3e_p20']},
{v['alx_a3e_p12']} j ; A4 {v['alx_a4_opt']}, {v['alx_a4_p20']}, {v['alx_a4_p12']} j.

**1. Problématique.** {PROB}

**2. Données et contraintes.**
- Sources antiques vérifiées : {v['observations_total']} observations, chacune avec son extrait.
- Climat moderne NASA POWER 2001–2025 ({v['climate_points']} points, moyenne des maxima journaliers ; approximation
  déclarée).
- Contraintes physiques : neige, fermetures saisonnières, 4 jours d'eau, 30 jours de vivres.

**3. Neo4j et Cypher.**
- {v['neo4j_nodes']} nœuds et {v['neo4j_rels']} relations.
- Relations du sujet : DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO.
- {v['networks']} réseaux expérimentaux, séparés du volet historique.
- {v['neo4j_checks_ok']}/{d['neo4j_checks_ok']} contrôles.

**4. Modèles.**
- RCSPP : programmation dynamique et PLNE sur réseau espace-temps.
- PL des dépôts et son dual.
- Ouverture des dépôts par grand M.
- Pareto, ε-contrainte, somme pondérée.

**5. Couplage.** Contraintes Neo4j → 5 requêtes Cypher → adaptateur → solveurs → deux scénarios comparés → route
réécrite dans le graphe. Une modification dans le graphe change le résultat (mise à jour dynamique).

**6. Résultats.**
- Sans les contraintes du graphe, {v['abc_a_unrealizable']} plans sur {v['abc_a_announced']} annoncés faisables sont
  irréalisables.
- Fichiers et Neo4j donnent la même solution ({v['abc_bc_equal']}/{v['abc_cases']}).
- Exemple manuel des dépôts (M2, PL) : {v['m3_cost']} jour·km ; duaux 300 / 750.
- Étiquetage = PLNE sur {v['bench_lab_milp']}/{d['bench_lab_milp']} cas du banc conclus par la PLNE ; aucun désaccord.

**7. Validation.**
- Calculs manuels, énumération, formulation indépendante, dual explicite.
- {v['tests_passed']} tests réussis.

**8. Conclusion.** Le graphe n'est pas un solveur ; il rend les contraintes explicites, traçables et à jour, et
c'est cette information qui fiabilise la décision.

**9. Limites.** Réseaux abstraits ; climat moderne ; ordres de grandeur déclarés ; confrontation historique
descriptive ; comparaison des tronçons exploratoire, conditionnelle au rythme de référence et au réseau reconstitué.
""")
    ver = "\n".join(f"| {k} | {fmt(x['valeur'], x['denominateur'])} | `{x['source']}` | {x['statut']} |" for k, x in K.items())
    obs = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in OBSOLETE)
    write("14_Information_Verification.md", f"""
# 14. Vérification des chiffres et éléments obsolètes

Chaque valeur est recalculée par `src/evaluation/final_numbers.py` au moment de la construction ; le test
`tests/test_poster_package.py` vérifie que `key_numbers.csv` correspond au recalcul.

| Clé | Valeur | Source | Statut |
|---|---|---|---|
{ver}

## Éléments obsolètes à exclure
| Élément | Raison | Action |
|---|---|---|
{obs}
""")


def main() -> int:
    OUT.mkdir(exist_ok=True)
    K = final_numbers.write()             # results/final/key_numbers_final.json (le rapport final a été retiré)
    schema_experimental()
    cat = []
    for src, dst, titre, donnees, script, nature, prio in FIGS:
        p = ROOT / src
        if not p.exists():
            raise SystemExit(f"figure absente : {src}")
        (OUT / "figures" / dst).mkdir(parents=True, exist_ok=True)
        if p.parent != OUT / "figures" / dst:
            shutil.copy2(p, OUT / "figures" / dst / p.name)
        cat.append(dict(fichier=f"figures/{dst}/{p.name}", titre=titre, donnees_source=donnees, produite_par=script,
                        nature=nature, priorite_poster=prio, origine=src))
        for ext in (".svg", ".pdf"):                                   # versions vectorielles, si elles existent
            v = p.with_suffix(ext)
            if v.exists() and p.parent != OUT / "figures" / dst:
                shutil.copy2(v, OUT / "figures" / dst / v.name)
                cat.append(dict(fichier=f"figures/{dst}/{v.name}", titre=f"{titre} (vectoriel)", donnees_source=donnees,
                                produite_par=script, nature=nature, priorite_poster=prio, origine=str(Path(src).with_suffix(ext))))
    (OUT / "figures/dashboard").mkdir(parents=True, exist_ok=True)
    for s, titre, prio in SHOTS:
        p = ROOT / "dashboard/screenshots" / f"{s}.png"
        if not p.exists():
            raise SystemExit(f"capture absente : {p}")
        shutil.copy2(p, OUT / "figures/dashboard" / p.name)
        cat.append(dict(fichier=f"figures/dashboard/{p.name}", titre=f"Capture réelle : {titre}", donnees_source="application réelle (Docker)",
                        produite_par="tools/dashboard_screenshots.py", nature="capture", priorite_poster=prio, origine=f"dashboard/screenshots/{p.name}"))
    (OUT / "tables").mkdir(exist_ok=True)
    for t in TABLES:
        shutil.copy2(ROOT / t, OUT / "tables" / Path(t).name)
    (OUT / "references").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "references/references.bib", OUT / "references/references.bib")
    (OUT / "formulations").mkdir(exist_ok=True)
    for f in ("formulations.tex", "formulations.pdf"):
        shutil.copy2(ROOT / "reports/final/formulations" / f, OUT / "formulations" / f)
    (OUT / "assets").mkdir(exist_ok=True)
    # logos officiels du poster (origine et traitement : poster/assets/LOGOS_SOURCES.md) ; poster/ n'est pas versionné
    logos = [ROOT / "poster/assets" / n for n in ("logo_essai.png", "logo_carthage.png", "LOGOS_SOURCES.md")]
    for f in logos:
        if f.exists():
            shutil.copy2(f, OUT / "assets" / f.name)
    (OUT / "assets/README.md").write_text(
        "# Logos\n\n" + ("Logos officiels de l'ESSAI et de l'Université de Carthage, utilisés dans l'en-tête du poster ; "
                         "origine et traitement : `assets/LOGOS_SOURCES.md`.\n" if all(f.exists() for f in logos) else
                         "Les logos de l'ESSAI et de l'Université de Carthage ne sont pas dans le dépôt : les ajouter ici "
                         "depuis les sources officielles de l'établissement si une version avec logos est souhaitée.\n"),
        encoding="utf-8")
    with (OUT / "figures_catalog.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cat[0])); w.writeheader(); w.writerows(cat)
    with (OUT / "key_numbers.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cle", "valeur", "unite", "denominateur", "contexte", "methode", "fichier_source", "statut", "interpretation", "limite"])
        for k, x in K.items():
            w.writerow([k, x["valeur"], x["unite"], x["denominateur"], x["contexte"], x["methode"], x["source"], x["statut"],
                        x["interpretation"], x["limite"]])
    docs(K)
    shutil.copy2(ROOT/"poster/poster.pdf", OUT/"poster.pdf")
    # contrôles : ressources référencées existantes ; aucun secret
    missing = []
    for md in OUT.glob("*.md"):
        for ref in re.findall(r"`((?:figures|tables|formulations|references|assets)/[^`]+)`", md.read_text(encoding="utf-8")):
            if not (OUT / ref).exists():
                missing.append((md.name, ref))
    secret = [p for p in OUT.rglob("*") if p.is_file() and p.suffix in (".md", ".csv", ".json", ".log", ".txt", ".tex")
              and re.search(r"NEO4J_PASSWORD\s*=|password\s*[:=]\s*\S{6,}", p.read_text(encoding="utf-8", errors="ignore"), re.I)]
    if missing or secret:
        print("références manquantes :", missing, "secrets :", secret)
        return 2
    z = ROOT / "Poster_Package_Definitive.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(z) as zf:
        bad = zf.testzip()
        n = len(zf.namelist())
    print(f"{n} fichiers ; archive {z.name} ({z.stat().st_size / 1e6:.1f} Mo) ; intégrité : {'OK' if bad is None else bad}")
    return 0 if bad is None else 2


if __name__ == "__main__":
    sys.exit(main())
