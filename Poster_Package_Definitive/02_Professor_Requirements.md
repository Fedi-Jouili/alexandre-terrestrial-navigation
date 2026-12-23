# 2. Conformité au sujet

| Exigence | Adaptation | Implémentation | Preuve | Statut | Limites |
|---|---|---|---|---|---|
| Fiche descriptive du véhicule | Army (historique) ; NetVehicle (expérimental) | pages Fiche du système de déplacement et Aide à la décision (fiche du véhicule lue dans Neo4j, Q34) | captures 13_armee, 16_decision | Satisfait avec adaptation justifiée | caractéristiques historiques partiellement chiffrées |
| Étapes (ports d'escale) | Place / NetNode | Neo4j, DEPARTS_FROM / ARRIVES_AT | validation Neo4j | Satisfait avec adaptation justifiée | — |
| Contraintes (réglementation) | Constraint / NetConstraint : neige, fermeture, autonomies | SUBJECT_TO, APPLIES_TO ; lues par Cypher et appliquées par les solveurs | tests de couplage, A/B/C | Satisfait avec adaptation justifiée | contraintes physiques, pas juridiques |
| Météo et climat | normales modernes ; profils synthétiques (expérimental) | WeatherZone / NetZone ; alertes | climate_monthly.csv | Satisfait avec adaptation justifiée | climat moderne, approximation |
| Indicateurs (durée, consommation, sécurité) | durée, jours sans eau, ressources, violations | comparaison de deux scénarios | capture 16_decision | Partiellement satisfait | pas d'indicateur de confort |
| Neo4j : Ship, Port, Regulation, WeatherZone, Route, Leg | Ship → Army, GeoParameters (rythme), NetVehicle ; Port → Place, NetNode ; Route/Leg → Route, Leg, GEO_STEP, GeoSegment, NetRoute, NetLeg ; WeatherZone → WeatherZone, ClimateCell, NetZone ; Regulation → Constraint, règle de neige, NetConstraint | base Neo4j ; tableau de correspondance du poster | validation_report.json | Satisfait avec adaptation justifiée | — |
| Relations imposées | identiques | DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO | comptes et extrémités vérifiés | Satisfait | — |
| Cypher alimentant les modèles | 5 requêtes d'extraction | lire_neo4j → vers_modele → solveurs | test_coupling.py | Satisfait | — |
| Solveurs (OR-Tools, NetworkX) | SCIP, GLOP, HiGHS ; NetworkX (comparaison d'algorithmes) | src/logistics/model.py | tests | Satisfait | — |
| Routage sous contraintes météorologiques | RCSPP dépendant du temps (neige, fermetures, attente) | réseaux abstraits ; tronçons d'Alexandre ; validation civile en annexe | NET-SAISON, A/B/C, figures/alexandre | Satisfait avec adaptation justifiée | climat moderne |
| Comparaison du trajet réel et de l'optimum | tronçons documentés : optimum (a), étapes imposées (b), durée rapportée (c) | page « Les choix d'Alexandre », simulateur « Et si ? » | results/alexandre/synthese.csv | Satisfait (exploratoire) | verdicts conditionnels au modèle |
| Arbitrage vitesse / consommation / horaires | front (arrivée, jours sans eau), sensibilité, multicritère | page d'aide à la décision | front, compromis | Partiellement satisfait | la vitesse est un paramètre, pas une variable de décision |
| Vérification de conformité | rejeu d'un plan sous les contraintes complètes (violations) | coupling.rejouer | A/B/C | Satisfait | — |
| Optimisation multicritère | Pareto, ε-contrainte, somme pondérée, supportées, Proposition 1 | réseaux abstraits | tests, page | Satisfait | Proposition 1 prudente |
| Alertes | neige, chaleur, pluie, altitude ; fermetures par mois | pages Climat, étapes et ressources, Aide à la décision (alertes du plan) | captures | Satisfait | — |
| Cartes | atlas, réseaux abstraits et transport de l'armée d'Alexandre géoréférencé (plan de marche) | pages | captures | Satisfait avec adaptation justifiée | les tracés calculés restent des simulations du modèle |
| Scénarios interactifs et comparaison des décisions | deux scénarios côte à côte, résolution à la demande | page d'aide à la décision | test AppTest | Satisfait | réseaux abstraits |
| Tableau de bord connecté à Neo4j et aux solveurs | Streamlit dans Docker | étapes exécutées affichées | tests, captures | Satisfait | — |
| Validation de la valeur ajoutée du couplage | expérience A/B/C figée + mise à jour dynamique | 11/72 plans A irréalisables ; B = C 76/76 | results/final/ | Satisfait | le support n'améliore pas l'optimum ; c'est l'information qui compte |
| Durée d'un mois | — | — | — | Non vérifiable | le volume dépasse visiblement un mois |
