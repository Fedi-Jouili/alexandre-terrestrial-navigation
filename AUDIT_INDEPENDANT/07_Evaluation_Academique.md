# Évaluation académique indépendante

**Note proposée de 15,8/20. Fourchette prudente de 15,0 à 16,6/20.** Cette appréciation porte sur l’état local effectivement vérifié. Elle valorise une preuve négative correctement interprétée. Les quatre contre-exemples critiques affectent des fonctions identifiées, sans invalider l’ensemble des calculs. Le barème sépare les défauts d’implémentation, la validité des hypothèses et la portée de la validation.

| Critère demandé | Poids | Points | Motif déterminant |
|---|---:|---:|---|
| Conformité aux consignes | 10 % | 1,80 / 2 | Application terrestre, carte et décision directe démontrées. Contrôle réaliste encore partiel |
| Qualité scientifique | 10 % | 1,40 / 2 | Hypothèses et échecs documentés. Questions historiques et civiles difficiles à réunir dans une seule conclusion |
| Données et EDA | 10 % | 1,45 / 2 | Provenance largement contrôlable, métrologie et incertitude présentes. Biais spatial et coordonnées ORBIS à revoir |
| Théorie des graphes | 10 % | 1,55 / 2 | Orientation, états temporels et séparation des réseaux bien défendues. Coupures dépendantes de la construction |
| Modèles mathématiques | 15 % | 2,25 / 3 | Contraintes de ressources, dualité et grands M justifiés dans le domaine nominal. Dépendance au calendrier et restitution des visites à fiabiliser |
| Solveurs et optimisation multicritère | 15 % | 2,40 / 3 | 87 témoins civils retrouvés et contrôles sur petites instances. Troncature et départage contredisent deux garanties générales |
| Neo4j et Cypher | 10 % | 1,80 / 2 | Double import, persistance et effet causal d’une modification vérifiés. Coût d’extraction et références en listes |
| Validation expérimentale | 10 % | 1,60 / 2 | Recalculs statistiques concordants, grappes et sensibilité prises en compte. Validation externe étroite et écarts aux gels |
| Dashboard et cartographie | 5 % | 0,80 / 1 | 18 pages parcourues, expériences réelles à l’écran. Débordement mobile et faux dialogue à l’accès direct, calcul PLNE abouti |
| Code, Docker et reproductibilité | 5 % | 0,75 / 1 | Tests complets et services redémarrés. Reconstruction hors de la machine et diffusion encore incomplètes |
| **Total** | **100 %** | **15,80 / 20** | **Bon travail de recherche opérationnelle, dont la portée doit encore être délimitée avec précision** |

Chaque maximum est égal à 20 multiplié par le poids. La note est leur somme pondérée déjà exprimée en points. La fourchette représente une appréciation de jury, sans signification d’intervalle statistique. Sa borne basse correspond à une exigence forte de validité terrain et de reconstruction extérieure. Sa borne haute accorde davantage de poids aux preuves algorithmiques, au couplage réel et à la mise en évidence des limites.

## Potentiel sous conditions

| Situation | Estimation | Conditions pour défendre cette appréciation |
|---|---:|---|
| Niveau A terminé | **17,0/20** | Contre-exemples transformés en tests, trajectoires et statuts certifiés, causes des échecs explicites, corpus de démonstration reproductible |
| Niveaux A et B terminés | **18,2/20** | Biais et incertitudes chiffrés, gain multicritère décomposé, déploiement vérifié et navigation accessible |
| Niveau C | Possibilité de dépasser 18,5/20 | Validation prospective réellement indépendante et réplication extérieure. Une hypothèse rejetée reste acceptable si la preuve est convaincante |

Ces potentiels sont conditionnels à des résultats vérifiés. Ajouter des pages ou faire disparaître un scénario négatif ne justifierait aucun gain. La [feuille de route](06_Plan_Correction_Amelioration.md) donne les critères d’acceptation.
