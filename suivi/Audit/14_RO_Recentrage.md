# 14 — Recentrage du projet sur la recherche opérationnelle (DM-RO)

> **Décision** (2026-12-12, validée par vous) : le projet relève d'un **cours de recherche opérationnelle**, pas
> d'un projet d'histoire ou de science des données. Les méthodes de RO passent au premier plan ; l'histoire et les
> statistiques deviennent du contexte. **Règle suivie** : aucun concept ni algorithme ajouté pour la seule
> complexité ; chaque ajout découle du modèle existant et de l'exemple jouet du notebook 05.

---

## 1. Constat de départ

| Méthode du cours | Avant le recentrage |
|---|---|
| Simplexe (primal) | utilisé seulement à l'intérieur du solveur HiGHS ; jamais montré |
| Méthode du grand M | présente seulement comme technique de modélisation (contraintes MTZ) |
| Dualité | non exploitée |
| Analyse de sensibilité | présente sous une forme statistique (v1) et géométrique (région W(p) d'E2), sans lien avec le simplexe |
| Séparation et évaluation | citée dans le notebook 06, jamais illustrée |
| Théorie des graphes | algorithmes de plus courts chemins validés ; peu de théorie (note d'audit : 11/20) |

## 2. Ce qui a été réalisé (partie 1)

| Élément | Fichier | Rôle |
|---|---|---|
| Simplexe pédagogique en fractions exactes : tableau, grand M symbolique, règle de Bland, valeurs duales, simplexe dual, analyse de sensibilité, séparation et évaluation, test d'unimodularité totale | `src/optimization/simplex.py` | montrer les méthodes, pas remplacer HiGHS |
| Programmes linéaires du modèle du projet (graphe sans circuit) : plus court chemin, ε-contrainte, test « chemin supporté » | `src/optimization/lp_models.py` | même modèle que les notebooks 05 et 07 et qu'E2 |
| 10 tests : 300 programmes aléatoires comparés à HiGHS (statut et valeur), dualité forte et signes des valeurs duales, simplexe dual contre résolution complète, séparation et évaluation contre `scipy.optimize.milp`, et l'exemple jouet contre Dijkstra, l'énumération et le PLNE | `tests/test_simplex.py` | 88 tests du projet réussis (`results/v2/validation/pytest_recentrage_ro.log`) |
| Notebook 14, exécuté sans erreur dans un noyau neuf | `notebooks/14_RO_Methods_Toy_Example.ipynb` (source : `tools/build_nb14.py`) | support de cours et de soutenance |
| Figure de l'arbre de séparation et évaluation | `results/v2/ro/nb14_arbre_separation_evaluation.png` | — |

## 3. Résultats sur l'exemple jouet (5 sommets, 8 arcs, 6 chemins)

| Méthode | Résultat | Vérification |
|---|---|---|
| Unimodularité totale | les 1 286 sous-matrices carrées de la matrice d'incidence ont un déterminant −1, 0 ou 1 : le plus court chemin est un PL à solutions entières | exhaustive |
| Simplexe + grand M | 7 pivots, dont 5 dégénérés ; 0-1-2-4 (coût 9), puis 0-1-2-3-4 (coût 7, optimal) | = Dijkstra |
| Dualité | potentiels duaux (0, 2, 3, 5, 7) = étiquettes de Dijkstra ; dualité forte (7 = 7) ; arcs empruntés à coût réduit nul | test |
| Analyse de sensibilité | ex. coût de 0→2 stable sur [3 ; +∞), de 2→3 sur (−∞ ; 4] ; W(p) en est la version à trois critères (aires 21,3 / 5,5 / 0 / 73,2 %) | énumération |
| Test « supporté » par le grand M | 0-1-2-4 : optimum z* = 15/58 > 0, w* dans W(p) ; 0-2-3-4 : programme **inadmissible** | région géométrique |
| Lemme de Farkas | la partie M des valeurs duales donne une combinaison de rivaux strictement meilleure que 0-2-3-4 sur les trois critères (certificat non unique) | test |
| Séparation et évaluation + simplexe dual | « max P s.c. D ≤ 6 » : la ligne D casse l'unimodularité ; relaxation 53/5 fractionnaire ; 3 nœuds, un pivot dual par enfant ; optimum 10 = 0-2-3-4 | = PLNE HiGHS (notebook 05) |

## 4. Ce que cela apporte au projet

- **Lisibilité RO** : les résultats d'E1 et d'E2 s'expliquent par des mécanismes du cours.
  - Un chemin **non supporté** (efficace mais optimal pour aucune pondération) ne peut être atteint que par des
    contraintes d'intégrité, car toute somme pondérée optimise sur l'enveloppe convexe des chemins.
  - C'est pourquoi le décideur à budgets (O-EPS) choisit des chemins que le test T-WS rejette (H2d).
- **Lien explicite** entre la région W(p) d'E2 et l'analyse de sensibilité classique.
- **Théorie des graphes** : unimodularité de la matrice d'incidence, dualité des plus courts chemins.
- **Aucun changement** des résultats d'E1 et d'E2, ni des conclusions.

## 5. Proposition de structure pour le futur rapport (à valider, rien n'est rédigé)

| Partie | Contenu | Poids indicatif |
|---|---|---|
| 1. Problème et modèle | graphe orienté, chemin tri-objectif, PLNE avec MTZ (grand M), cas particuliers (plus court chemin, Orienteering), difficulté | 20 % |
| 2. Méthodes de RO | plus courts chemins et dualité, simplexe et grand M, sensibilité, séparation et évaluation, heuristiques, multicritère (Pareto, somme pondérée, ε-contrainte, supporté / non supporté) | 30 % |
| 3. Expériences | E1 (exact contre heuristiques) ; E2 (optimisation inverse et multicritère sous incertitude : quand un test d'optimalité est-il concluant ?) | 30 % |
| 4. Application à la campagne | données disponibles, matrice des conditions, conclusion « non testable avec les sources » | 10–15 % |
| 5. Limites et perspectives | — | 5–10 % |

Les statistiques (LR, GEE, Holm) restent les outils d'évaluation d'E1 et d'E2, avec le détail en annexe.

## 6. Suite possible (non engagée)

- Revue pas à pas du notebook 14 avec vous.
- Si votre cours l'attend : variante sur un graphe **avec circuit**, pour montrer pourquoi les contraintes MTZ sont
  nécessaires et ce qu'elles font à la relaxation. Le notebook 05 en contient déjà une démonstration (§5). À
  décider avec vous.
- Rédaction du rapport selon la structure du §5, après vos décisions (`suivi/Audit/11` §12).
