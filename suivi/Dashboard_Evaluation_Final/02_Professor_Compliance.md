# 2. Conformité aux consignes du professeur (après corrections)

**Même grille que l'audit initial** (`suivi/Dashboard_Evaluation/01_Professor_Compliance.md`), mêmes 24 exigences. Un statut ne
progresse que si la fonctionnalité a été vue fonctionner dans le navigateur après correction (`evidence/validation_*.json`,
`screenshots/`).

| # | Exigence | Statut initial | Statut final | Ce qui a changé (preuve) | Insuffisance restante |
|---|---|---|---|---|---|
| 1 | Fiche du système de déplacement | Avec adaptation | **Avec adaptation justifiée** | Page renommée « Fiche du système de déplacement » ; l'Accueil explique Ship → système de déplacement | Le véhicule optimisé (abstrait) reste distinct de l'armée décrite |
| 2 | Caractéristiques et ressources | Avec adaptation | **Avec adaptation justifiée** | Inchangé ; propriétés du véhicule visibles dans le sous-graphe Neo4j | — |
| 3 | Ports d'escale (étapes) | Avec adaptation | **Avec adaptation justifiée** | Carte des étapes lisible (`p15_logistique.png`) ; fiches d'étape au clic | — |
| 4 | Carte des routes et des étapes | Partiel | **Avec adaptation justifiée** | Carte pleine largeur, fiches au clic (épisode, étape, tronçon, point climatique), encadré « Pourquoi deux espaces séparés ? » (`c18_*`) | Les routes calculées restent sur des réseaux abstraits, jamais sur la carte réelle (choix scientifique expliqué) |
| 5 | Réglementation (`Regulation`) | Partiel | **Partiellement satisfait** | Correspondance Regulation → Constraint / NetConstraint affichée ; « contraintes physiques et saisonnières, pas des règles juridiques » ; colonne « effet dans le modèle » | Aucune règle juridique ; seules neige et fermeture agissent sur le modèle |
| 6 | Météo et climat (`WeatherZone`) | Avec adaptation | **Avec adaptation justifiée** | Inchangé ; points climatiques cliquables | Climat moderne, déclaré |
| 7 | Performances : consommation, temps, confort | Avec adaptation | **Avec adaptation justifiée** | Formats et statuts homogènes ; attente affichée | « Confort » approché par les jours sans eau |
| 8 | Alertes | Partiel | **Avec adaptation justifiée** | Alertes du plan dans la « Synthèse pour la décision » (jours sans eau, attente longue, neige, plan irréalisable) ; alertes climatiques ; statuts de résolution exacts | Pas d'alerte en temps réel (sans objet ici) |
| 9 | Graphe (Ship, Port, Regulation, WeatherZone, Route, Leg) | Avec adaptation | **Avec adaptation justifiée** | Correspondance avec comptes réels sur la page Neo4j (`p04_neo4j.png`) | Ship, Port et Regulation sont des concepts, non des étiquettes (dit explicitement) |
| 10 | Relations du sujet | Entier | **Entièrement satisfait** | Comptes par paire affichés ; deux schémas lisibles | — |
| 11 | Requêtes Cypher qui alimentent les modèles | Entier | **Entièrement satisfait** | Tableau « de la requête Cypher aux paramètres du modèle » (τ par arc et par mois) | — |
| 12 | Requêtes qui alimentent le tableau de bord | Entier | **Entièrement satisfait** | Inchangé (35 requêtes, 5 historiques, 5 expérimentales) | — |
| 13 | Connexion aux solveurs | Entier | **Entièrement satisfait** | Statuts exacts ; PLNE sur demande ; étiquetage toujours concluant | PLNE lente sur 16 à 20 nœuds (dit et géré) |
| 14 | Routage sous contraintes météo | Avec adaptation | **Avec adaptation justifiée** | Inchangé (correct, vérifié) | Petits réseaux |
| 15 | Ordonnancement des étapes | Partiel | **Partiellement satisfait** | Inchangé : seule l'attente (date de départ) est décidée | Pas de modèle d'ordonnancement |
| 16 | Arbitrages vitesse / consommation / durée | Partiel | **Partiellement satisfait** | Lecture du compromis durée / jours sans eau ; ressources affichées | Vitesse non décidée ; consommation non optimisée |
| 17 | Multi-objectif sous contraintes | Avec adaptation | **Avec adaptation justifiée** | Pareto sur les seuls itinéraires admissibles ; front avec attente ; lecture du compromis | — |
| 18 | Fiche descriptive, indicateurs | Avec adaptation | **Avec adaptation justifiée** | Formats français, statut dans les tableaux | — |
| 19 | Scénarios comparables | Avec adaptation | **Entièrement satisfait** | Rejeu dans le tableau, explication précise seulement si les résultats diffèrent, même moteur et même palette sur les deux pages | — |
| 20 | Mise à jour dynamique | Entier | **Entièrement satisfait** | Inchangé ; version expliquée | Boutons en mode Exploration |
| 21 | Tableau de bord interactif et connecté | Entier | **Entièrement satisfait** | Instance Docker identifiable (8502 le 17/12, 8501 depuis le 18/12) ; mode sans Neo4j revérifié | — (le processus tiers qui occupait 8501 n'existe plus) |
| 22 | Validation expérimentale | Entier | **Entièrement satisfait** | 45 tests de plus (statuts, parcours d'interface) | — |
| 23 | Intérêt du couplage pour la décision | Partiel | **Entièrement satisfait** | Accueil et Conclusions présentent l'effet de l'information (11/72), l'égalité B = C (76/76) et la mise à jour dynamique ; page Neo4j : de la requête aux paramètres | L'apport propre de Neo4j (par rapport à des fichiers) reste structurel, non chiffré : c'est dit |
| 24 | Utilité pour la prise de décision | Partiel | **Avec adaptation justifiée** | Plan conseillé, contraintes respectées, alertes, alternative et coût du compromis ; plus aucun résultat faux | Objectif lexicographique (budget ε seulement) ; réseaux abstraits |

## Bilan

| Statut | Avant | Après |
|---|---:|---:|
| Entièrement satisfait | 7 | 9 |
| Satisfait avec adaptation justifiée | 10 | 12 |
| Partiellement satisfait | 7 | 3 |
| Non satisfait | 0 | 0 |

Les trois exigences encore partielles (réglementation, ordonnancement, arbitrage vitesse / consommation) relèvent de la
**modélisation**, pas de l'interface. Les traiter demanderait de nouveaux modèles ou de nouvelles données, ce que la
mission excluait (« sans refaire les modèles »). Elles sont présentées comme des perspectives dans les Conclusions.
