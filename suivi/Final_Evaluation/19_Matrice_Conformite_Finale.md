# 19 — Matrice finale de conformité au sujet (2026-12-16)

Statuts : Satisfait ; Satisfait avec adaptation justifiée ; Partiellement satisfait ; Non satisfait ; Non applicable
avec justification ; Non vérifiable. Une exigence n'est déclarée satisfaite qu'avec une preuve présente dans le dépôt.
Les numéros reprennent ceux de `01_Professor_Requirements_Compliance.md` ; la colonne « avant » donne le statut du
dernier audit.

**Méthode et réserve.** La relecture indépendante prévue (trois agents en lecture seule) a échoué sur une limite
d'usage. Cette matrice a donc été établie par l'assistant qui a réalisé la finalisation. Chaque preuve citée a été
vérifiée comme existante. Les statuts restent à confirmer par un relecteur indépendant ou par l'enseignant.

| # | Exigence du professeur | Adaptation terrestre | Implémentation | Preuve | Avant | Statut | Limites |
|---|---|---|---|---|---|---|---|
| 1 | Système de déplacement (un navire donné) | Armée d'Alexandre (volet historique) ; véhicule générique NetVehicle (volet expérimental) | Army et NetVehicle dans Neo4j | `neo4j/validation/validation_report.json` | SA | Satisfait avec adaptation justifiée | Véhicule historique peu instrumenté ; véhicule expérimental abstrait |
| 2 | Fiche descriptive du véhicule | Fiche historique de l'armée ; fiche du véhicule expérimental | p13 ; indicateurs du véhicule en tête de p16 (vitesse, eau, vivres, horizon) | `dashboard/screenshots/13_armee.png`, `16_decision.png` | SA | Satisfait avec adaptation justifiée | Armement et bêtes de somme non chiffrés par les extraits vérifiés |
| 3 | Caractéristiques techniques, ressources | Rations, eau, orge, vitesses, autonomies | 22 paramètres sourcés ; autonomies portées par des contraintes APPLIES_TO | `Data/metadata/logistics_parameters.csv` ; p16 | SA | Satisfait avec adaptation justifiée | Besoins modernes en hypothèses déclarées |
| 4 | Ports d'escale, déplacements | Places et Leg (historique) ; NetNode et NetLeg (19 réseaux) | DEPARTS_FROM et ARRIVES_AT dans les deux espaces | `Data/experimental/networks/manifest.json` | SA | Satisfait avec adaptation justifiée | Réseau historique grossier ; réseaux expérimentaux abstraits |
| 5 | Réglementations | Contraintes physiques (neige, fermeture, chaleur, autonomies) | NetConstraint, SUBJECT_TO {mois}, APPLIES_TO ; lues par Cypher et appliquées par le solveur | `src/logistics/networks.py` ; `tests/test_coupling.py` | SA | Satisfait avec adaptation justifiée | Aucune règle juridique : contraintes physiques, adaptation déclarée |
| 6 | Conditions météorologiques | Épisodes rapportés par les sources | 15 observations à extraits vérifiés (p15) | `Data/metadata/weather_observations.csv` | PS | Partiellement satisfait | Pas de météo journalière antique |
| 7 | Conditions climatiques | Normales NASA POWER 2001–2025 ; zones synthétiques pour les réseaux | WeatherZone et NetZone, CROSSES ; correctif de la moyenne des maxima | `Data/processed/climate_monthly.csv` | SA | Satisfait avec adaptation justifiée | Climat moderne, approximation déclarée |
| 8 | Indicateurs (consommation, temps, confort) | Durée, jours sans eau, ressources (t), attente, jours sous la neige | Tableau comparatif de p16, calculé à la demande | `16_decision.png` ; `dashboard/services/logistics.py` | PS | Partiellement satisfait | Pas d'indicateur de confort ; indicateurs calculés sur réseaux abstraits seulement |
| 9 | Graphe de connaissances Neo4j | Graphe de provenance et réseaux expérimentaux séparés | 10 974 nœuds, 38 299 relations ; 15/15 contrôles ; persistance | `neo4j/validation/` | ES | Satisfait | — |
| 10 | Nœuds Ship, Port, Regulation, WeatherZone, Route, Leg | Army/NetVehicle, Place/NetNode, Constraint/NetConstraint, WeatherZone/NetZone, Route/NetRoute, Leg/NetLeg | Présents ; NetRoute = itinéraire **calculé** réécrit dans le graphe | `tests/test_coupling.py` (enregistrement NetRoute) | SA | Satisfait avec adaptation justifiée | Route historique = itinéraire décrit, jamais calculé |
| 11 | Relations DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO | Identiques | Dans les deux espaces | `validation_report.json` | ES | Satisfait | — |
| 12 | Requêtes Cypher extrayant données et contraintes | 35 requêtes documentées (Q01–Q35) | Exécutées par la validation ; 5 requêtes d'extraction pour le solveur | `src/graphs/queries.py` ; `networks.Q` | ES | Satisfait | — |
| 13 | Cypher alimente les modèles d'optimisation | Chaîne Neo4j → Cypher → adaptateur → solveurs | `networks.lire_neo4j`, `vers_modele` ; données et solutions identiques aux fichiers dans 76/76 cas | `results/final/summary.json` ; `tests/test_coupling.py` | PS | Satisfait | Réseaux abstraits seulement |
| 14 | Routage météo-optimal | RCSPP dépendant du temps (neige, fermetures, attente) | Étiquetage et PLNE espace-temps ; validés (banc et complément) | `results/final/banc_rcspp.csv`, `complement_non_conclus.csv` | PS | Satisfait avec adaptation justifiée | Jamais appliqué à la géographie réelle (décision assumée) |
| 15 | Ordonnancement des escales | Attentes aux étapes, fenêtres saisonnières | Arcs d'attente explicites | exemple de fenêtre saisonnière ; NET-SAISON | PS | Partiellement satisfait | Pas de modèle d'ordonnancement d'escales dédié |
| 16 | Arbitrage vitesse / consommation / horaires | Front (arrivée, jours sans eau) ; sensibilité à la vitesse et au mois | Front exact, ε-contrainte, sensibilité dans p16 | `16_decision.png` | PS | Partiellement satisfait | Vitesse = paramètre, pas variable de décision |
| 17 | Vérification des contraintes réglementaires | Rejeu d'un plan sous les contraintes complètes | `coupling.rejouer` : violations, jours sans vivres, retard | `results/final/abc.csv` | SA | Satisfait avec adaptation justifiée | — |
| 18 | Optimisation multi-objectif | Pareto exact, ε-contrainte, somme pondérée, supportées, Proposition 1 | Sur réseaux abstraits | `results/v3/abstract/` ; p16 | ES/PS | Satisfait avec adaptation justifiée | L'ε-contrainte n'est pas présentée comme atteignant tout le front |
| 19 | Outils OR-Tools, Gurobi, NetworkX | OR-Tools (SCIP, GLOP), HiGHS, NetworkX | Déclarés dans `requirements.txt`, installés dans le conteneur | `results/final/evidence/installation_environnement_propre.log` | ES | Satisfait | Gurobi non utilisé (licence) |
| 20 | Tableau de bord interactif | Streamlit, 17 pages | Tests AppTest de toutes les pages ; captures réelles | `pytest_final.log` ; `dashboard/screenshots/` | SA | Satisfait | Pages historiques surtout descriptives |
| 21 | Connecté à Neo4j | p16 lit la liste des réseaux et leurs données par Cypher ; modification visible | Tests « lit Neo4j », « modification visible », « sans Neo4j le dit » | `dashboard/tests/test_dashboard.py` | PS | Satisfait | — |
| 22 | Connecté aux solveurs | Étiquetage et PLNE à la demande dans p16 | Résolution en direct, deux scénarios | `16_decision.png` | PS | Satisfait | — |
| 23 | Fiche véhicule | voir n° 2 | | | SA | Satisfait avec adaptation justifiée | |
| 24 | Cartes | Atlas historique sans tracé ; graphe abstrait des itinéraires calculés | p02b ; graphe de p16 | captures | SA | Satisfait avec adaptation justifiée | Aucune carte d'itinéraire réel, par choix |
| 25 | Indicateurs de performance | voir n° 8 | | | PS | Partiellement satisfait | |
| 26 | Alertes | Neige, chaleur, pluie, altitude par arc et par mois (historique) ; contraintes lues dans le graphe (expérimental) | p15, p16 | `15_logistique.png` | SA | Satisfait avec adaptation justifiée | — |
| 27 | Scénarios d'optimisation comparables | Deux scénarios côte à côte, 19 réseaux, information complète ou incomplète | p16 : tableau comparatif et explication des écarts | `16_decision.png` ; test « compare deux scénarios » | PS | Satisfait | Réseaux abstraits |
| 28 | Validation de l'intérêt du couplage | Expérience A/B/C à protocole figé ; mise à jour dynamique | 11/72 plans A irréalisables ; B = C 76/76 ; 7/7 contrôles dynamiques | `experiments/PROTOCOL_couplage_ABC.md` ; `results/final/` | **NS** | Satisfait avec adaptation justifiée | Valeur de l'information démontrée ; aucun gain de performance (Neo4j plus lent que les fichiers) |
| 29 | Validation sur cas réalistes | Rétrospective historique descriptive | Hindou Kouch (concordance large, calage), Gédrosie (désaccord), Portes persiques (recouvrement partiel) | `results/v3/historical/retrospective_validation.json` | PS | Partiellement satisfait | Faible pouvoir discriminant ; aucune preuve d'optimalité |
| 30 | Durée d'un mois | — | — | — | NV | Non vérifiable | — |

## Synthèse
- **Changements depuis le dernier audit.** Le n° 28 passe de « non satisfait » à « satisfait avec adaptation
  justifiée ». Les n° 13, 21, 22 et 27 passent de « partiellement satisfait » à « satisfait », et le n° 14 à
  « satisfait avec adaptation justifiée ». Le couplage graphe → solveur → décision est exécuté de bout en bout, testé
  et mesuré.
- **Restent partiels** :
  - météo journalière (6) ;
  - indicateurs, sans confort (8, 25) ;
  - ordonnancement (15) ;
  - arbitrage vitesse–consommation (16) ;
  - validation sur cas réels (29).
- **Choix assumé** : aucune optimisation sur la géographie réelle. Il explique la plupart des adaptations.

## Addendum — cartographie (2026-12-17)

| # | Exigence | Implémentation ajoutée | Preuve | Statut |
|---|---|---|---|---|
| 24 | Cartes (routes et étapes) | Page 18 : carte MapLibre des épisodes, des 5 itinéraires décrits et de la succession, en segments schématiques ; couches et filtres | `dashboard/screenshots/18_cartographie*.png` ; `tests/test_cartographie.py` | Satisfait avec adaptation justifiée (aucune route optimisée sur la géographie réelle) |
| 27 | Scénarios comparables | Trajectoires calculées en direct, deux scénarios, avant / après une modification dans Neo4j | captures `_comparaison`, `_neo4j_avant`, `_neo4j_apres` ; test « chemin affiché égal au solveur » | Satisfait |
