# 1. Conformité aux consignes du professeur

Référence : sujet « tableau de bord d'aide à la navigation maritime », adaptation terrestre autorisée oralement. Seules
les fonctionnalités **constatées dans l'application en fonctionnement** reçoivent un statut favorable ; la documentation
seule ne compte pas.

## 1.1 Lecture de l'adaptation

L'adaptation est construite en **deux espaces séparés** :

- **un espace historique descriptif** : armée d'Alexandre, lieux Pleiades, 5 itinéraires décrits, 43 zones climatiques
  modernes ;
- **un espace expérimental abstrait** : 19 réseaux `NET-*`, véhicule générique, contraintes saisonnières.

L'optimisation ne porte que sur le second. C'est défendable scientifiquement : les données historiques ne permettent pas
de calibrer un modèle de décision. Mais cela a un coût pour la conformité : **la « carte des routes » du sujet ne montre
jamais une route optimisée**, et le « véhicule » des solveurs n'est pas l'armée décrite dans la fiche. Le jury doit
comprendre ce choix dès l'accueil, ce qui n'est pas le cas aujourd'hui (D-01).

## 1.2 Matrice de conformité

| # | Exigence du professeur | Fonctionnalité du dashboard | Preuve d'exécution | Statut | Insuffisance |
|---|---|---|---|---|---|
| 1 | Fiche du système de déplacement (« type de paquebot ») | Page « Fiche historique de l'armée » (effectifs, besoins, autonomie, sources) ; Aide à la décision : 4 indicateurs du véhicule abstrait (30 km/j, 4 j d'eau, 30 j de vivres, horizon) | `tour_11_armee_P.png`, `tour_14_decision_P.png` | Satisfait avec adaptation justifiée | Deux « véhicules » distincts ; la fiche du véhicule réellement optimisé tient en 4 indicateurs |
| 2 | Caractéristiques et ressources | Rations, eau, orge et vitesse sourcées (Fiche de l'armée) ; propriétés du `NetVehicle` lues par Cypher et utilisées pour les ressources consommées | `tour_11` ; `neo4j_etat_initial.json` | Satisfait avec adaptation justifiée | — |
| 3 | Ports d'escale (étapes) | `Place` (historique) ; `NetNode` avec eau et vivres (expérimental) ; Logistique et climat, « Étapes, eau et vivres » | `tour_12`, `t16_*` | Satisfait avec adaptation justifiée | Carte des étapes de Logistique et climat presque vide (D-19) |
| 4 | Carte des routes et des étapes | Cartographie : 24 épisodes localisés, 5 itinéraires, 14 tronçons, couches ; Contexte historique et Atlas : cartes complémentaires | `tour_13`, `t18_02`, `t18_03` ; chronologie 334 → 5 épisodes, 330 → 17 | Partiellement satisfait | Routes historiques seulement, en tirets schématiques ; aucune route calculée sur une carte (choix assumé) ; clic carte non fonctionnel (D-08) |
| 5 | Réglementation internationale et locale (`Regulation`) | `NetConstraint` (fermeture, neige, chaleur, autonomies) avec `SUBJECT_TO` et `APPLIES_TO` ; 7 `Constraint` historiques | `neo4j_etat_initial.json` (73 NetConstraint) ; tableau « Contraintes saisonnières » (Aide à la décision) | Partiellement satisfait | Contraintes physiques ou d'exploitation, pas réglementaires ; seules neige et fermeture agissent sur le modèle (D-26) ; correspondance Regulation → Constraint non montrée (D-09) |
| 6 | Conditions météorologiques et climatiques (`WeatherZone`) | 43 `WeatherZone` (normales NASA POWER) ; comparaison ERA5 ; carte de chaleur arc × mois (Logistique et climat) ; couche climat (Cartographie) ; profils synthétiques `NetZone` dans les modèles | `tour_12`, `t18_03` | Satisfait avec adaptation justifiée | Climat moderne explicitement déclaré, jamais présenté comme antique |
| 7 | Performances : consommation, temps de trajet, confort | Jour d'arrivée ; ressources consommées (t) pour 1 000 hommes et 1 000 animaux ; jours sans eau ; jours sous la neige ; attente | `interactions_p16_decision.json` | Satisfait avec adaptation justifiée | « Confort » non nommé (les jours sans eau en tiennent lieu) ; jours sous la neige affichés « 0.0 » |
| 8 | Alertes | Carte de chaleur chaleur/neige (Logistique et climat) ; couche « alertes chaleur » (Cartographie) ; explications d'infaisabilité (Aide à la décision) | `tour_12`, `t18_03`, `t16_03` | Partiellement satisfait | Aucune alerte sur le plan choisi (arc fermé emprunté, jours sans eau, ressource critique) ; une alerte d'infaisabilité est même fausse (D-03) |
| 9 | Graphe de connaissances (Ship, Port, Regulation, WeatherZone, Route, Leg) | `Leg` (14), `Route` (5), `WeatherZone` (43) ; Ship, Port et Regulation remplacés par Army, Place et Constraint, et par leurs équivalents `NetVehicle`, `NetNode`, `NetConstraint`, `NetLeg`, `NetRoute` | requête directe : Ship 0, Port 0, Regulation 0 | Satisfait avec adaptation justifiée | Correspondance seulement dans le code (`networks.py`), absente du dashboard (D-09) |
| 10 | Relations DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO | Présentes dans les deux espaces : 359, 359, 379, 982 et 80 relations | `neo4j_etat_initial.json` | Entièrement satisfait | — |
| 11 | Requêtes Cypher qui alimentent les modèles | 5 requêtes (`reseau`, `noeuds`, `zones`, `arcs`, `contraintes`) exécutées à chaque affichage ; texte visible ; tableau des étapes chronométrées | `tour_14` (section repliable) ; « 2. Requête Cypher : exécutée … 23,6 ms » | Entièrement satisfait | — |
| 12 | Requêtes qui alimentent le dashboard | 35 requêtes documentées (Graphe Neo4j) ; 5 requêtes historiques (Cartographie) ; export CSV | `t04_01_Q35_netroute_vue.png` | Entièrement satisfait | — |
| 13 | Connexion aux solveurs | Étiquetage (programmation dynamique), PLNE espace-temps (SCIP), ε-contrainte, PL (GLOP) et grand M (SCIP), recalculés en direct | 30+ interactions ; vérification indépendante 15/15 | Entièrement satisfait | PLNE bloquante et mal interprétée à la limite de temps (D-03, D-13) |
| 14 | Routage sous contraintes météorologiques | Plus court chemin sous ressources, dépendant du temps, avec neige (vitesse × s) et fermetures saisonnières | NET-SAISON : janvier 10 j / 68 j, juillet 4 j, sans K-FERM 8 j | Satisfait avec adaptation justifiée | Réseaux de 4 à 20 nœuds seulement |
| 15 | Ordonnancement des étapes | Seule la décision d'attendre aux étapes (calendrier de départ) est optimisée | front de NET-SAISON (attente de 60 j) | Partiellement satisfait | Pas de modèle d'ordonnancement des étapes ni de séquence de visites |
| 16 | Arbitrages vitesse / consommation / durée | Durée contre jours sans eau (front exact) ; ressources consommées affichées ; facteur de neige s modifiable | `t18_05_pareto_point3.png` | Partiellement satisfait | Vitesse fixe (30 km/j), jamais variable de décision ; consommation calculée mais pas optimisée |
| 17 | Optimisation multi-objectif sous contraintes | Front (arrivée, jours sans eau) par ε-contrainte ; efficacité sur 5 critères ; laboratoire P/D/C | `interactions_p16_decision.json` (NET-PARETO : 3 points) | Satisfait avec adaptation justifiée | Graphique des compromis trompeur (D-07) ; front sans lecture des compromis (D-22) |
| 18 | Fiche descriptive, indicateurs de performance | Indicateurs (Aide à la décision, Couplage, Cartographie) ; tableaux de critères | `tour_13`, `tour_14`, `tour_15` | Satisfait avec adaptation justifiée | Formats hétérogènes (D-29) |
| 19 | Scénarios d'optimisation comparables | Aide à la décision : deux scénarios côte à côte avec explication ; Cartographie : deux scénarios et avant/après ; A/B/C | `t16_01`, `t18_13` | Satisfait avec adaptation justifiée | Plan irréalisable affiché « faisable » dans le tableau (D-16) ; explication générique (D-25) |
| 20 | Mise à jour dynamique | Boutons « Ajouter la fermeture de d1 » et « Restaurer NET-DYN » ; recalcul jour 6 → 10 → 6 vérifié dans Neo4j et à l'écran | `neo4j_modification_controlee.jsonl` ; `t16_06`, `t18_13` | Entièrement satisfait | Boutons visibles seulement en mode Exploration |
| 21 | Dashboard interactif et connecté | Neo4j en direct ; repli explicite sur un export daté ; 0 exception sur 36 affichages | `neo4j_indisponible.json` | Entièrement satisfait | Port 8501 occupé le jour de l'évaluation (D-12) |
| 22 | Validation expérimentale | A/B/C (protocole figé), 100 cas de banc d'essai, exemples manuels, tests ; vérification indépendante concordante | `summary.json` ; `verification_independante_*.json` | Entièrement satisfait | Exemple 2 mal attribué à NET-SAISON (D-17) |
| 23 | Intérêt du couplage graphe – RO pour la décision | A contre B : 11 plans sur 72 irréalisables sans les contraintes du graphe ; B contre C : mêmes solutions ; mise à jour dynamique | `tour_15_couplage_P.png` | Partiellement satisfait | L'apport propre à Neo4j (et non à l'information) se limite à la provenance et à la mise à jour sans code, sur un seul réseau ; la page Neo4j ne le montre pas |
| 24 | Utilité pour la prise de décision | Choix du réseau, des paramètres et de l'information ; comparaison ; front | `06_Decision_Support_Evaluation.md` | Partiellement satisfait | Pas de recommandation argumentée ; trois résultats faux ou trompeurs (D-02, D-03, D-06) |

## 1.3 Bilan

| Statut | Nombre d'exigences |
|---|---:|
| Entièrement satisfait | 7 |
| Satisfait avec adaptation justifiée | 10 |
| Partiellement satisfait | 7 |
| Non satisfait | 0 |
| Non vérifiable | 0 |

Aucune exigence n'est ignorée. La conformité est **technique** : schéma, relations, requêtes, solveurs, mise à jour.
Elle est plus faible sur le **fond du sujet** :

- la décision de navigation (vitesse, ordonnancement, réglementation) est appauvrie ;
- les routes calculées n'apparaissent jamais sur une carte ;
- la démonstration de la valeur ajoutée propre à Neo4j reste mince.

Elle est surtout **mal racontée** : l'accueil et les conclusions s'occupent d'une autre question (D-01).
