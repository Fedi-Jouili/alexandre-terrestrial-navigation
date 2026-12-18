# Preuves de l'évaluation (17 décembre 2026)

Toutes les preuves proviennent de l'application **réellement exécutée** : le code actuel du projet, lancé sur
`127.0.0.1:8502`, et Neo4j 5.26.35 en service. Le navigateur est Edge sans fenêtre, piloté par le protocole DevTools
avec de vrais clics et de vraies frappes.

| Fichier | Contenu |
|---|---|
| `tour_presentation.json`, `tour_exploration.json` | Les 18 pages dans les deux modes : durée d'affichage, hauteur, widgets, graphiques, alertes, exceptions (0) |
| `texte_pages/NN_<page>_P.txt` et `_X.txt` | Texte intégral affiché par chaque page |
| `neo4j_etat_initial.json` | Version, comptes, étiquettes, types de relations, concepts du sujet, 19 réseaux, contrôle de séparation (0 relation mixte) |
| `interactions_p16_decision.json` | Page Aide à la décision : information complète contre incomplète, NET-PARETO avec ε, NET-INCOMPATIBLE, NET-RESSOURCES, sensibilité au mois, NET-G16-2 en PLNE (70 s) |
| `interactions_p16_plne_limite.json` | NET-G20-1 en PLNE : 139,5 s, puis « infaisable » avec de fausses causes (D-03) ; exécuté pendant la suite de tests |
| `interactions_p18_cartographie.md`, `interactions_p18_complement.json` | Page Cartographie : clic, chronologie, couches, fond Internet, point du front, retrait de contrainte, défaut au changement de réseau (D-02), PLNE limite de temps |
| `clic_carte_diagnostic.md` | Diagnostic du clic sur la carte, avec une application témoin |
| `interactions_modification_netdyn.json`, `neo4j_modification_controlee.jsonl` | Modification de NET-DYN par les boutons du dashboard, effets, restauration, NetRoute créée puis supprimée ; état de la base à chaque étape |
| `interactions_autres_pages.json` | Laboratoire, Neo4j (explorateur, Q31), Logistique, E1, Incertitude, Contexte, Atlas, Épisodes, menu latéral |
| `neo4j_indisponible.json` | Comportement sans Neo4j (instance pointée vers un port vide ; la base n'a pas été arrêtée) |
| `affichage_largeurs.json` | Largeurs des cartes et graphiques à 1 280, 1 024 et 768 px |
| `verification_independante_trajectoires.json` | Solveur exhaustif indépendant sur des données lues par des requêtes Cypher propres à l'évaluation (15 cas) |
| `verification_independante_depots.json` | PL des dépôts refait avec HiGHS (SciPy), duaux, énumération des dépôts |
| `pytest_evaluation.log` | `pytest tests dashboard\tests` : 255 réussis, 0 échec (5 min 42 s) |
| `scripts_evaluation/` | Scripts de l'évaluation (pilote du navigateur, scénarios, vérifications, génération du registre). Ils vivent hors du dashboard et ne le modifient pas |

**Captures** : `../screenshots/`.
- `tour_NN_<page>_P.png` et `_X.png` : pages entières, modes Présentation et Exploration, 1 600 px.
- `t16_*` : page Aide à la décision.
- `t18_*` : page Cartographie.
- `t17_*` : page Couplage.
- `t04_*` : page Graphe Neo4j.
- `t06_*`, `t12_*`, `t02_*` : Laboratoire, Logistique, Contexte.
- `t_offline_*` : sans Neo4j.
- `t_resp_*` : largeurs d'écran.
- `t00_sidebar_menu_replie.png` : menu latéral replié.
- `zoom_legende_p18.png` : pastille de légende manquante.

**Remise en état** : Neo4j est revenu à 10 974 nœuds et 38 299 relations, sans fermeture ni NetRoute ajoutée. Le
compteur de version de NET-DYN a augmenté (77 → 79 après le test de l'évaluation, 85 après la suite de tests). Les
instances Streamlit lancées pour l'évaluation (ports 8502, 8503, 8504) ont été arrêtées. Le Streamlit local du port 8501
(PID 9632), qui n'a pas été lancé par l'évaluation, n'a pas été touché.
