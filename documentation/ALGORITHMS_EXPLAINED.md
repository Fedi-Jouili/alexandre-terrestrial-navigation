# Les algorithmes expliqués

Référence technique : `notebooks/06_Optimization_Algorithms.ipynb` et `src/optimization/`.

## Vue d'ensemble

| Méthode | Type | Garantie | Rôle dans le projet | Fichier |
|---|---|---|---|---|
| Dijkstra | exact, polynomial | plus court chemin optimal | point extrême « coût minimal », solution de départ des heuristiques | `shortest_paths.py` |
| Bellman-Ford | exact, polynomial | idem, accepte des poids négatifs | vérification croisée | `shortest_paths.py` |
| Floyd-Warshall | exact, polynomial | toutes les paires | vérification croisée, temps cubique illustré | `shortest_paths.py` |
| Énumération | exact, exponentiel | front de Pareto **complet** | vérité terrain sur petites instances (n ≤ 13) | `exact.py` |
| PLNE + HiGHS | exact | optimum prouvé | méthode de référence, somme pondérée et ε-contrainte | `exact.py` |
| Glouton par insertion | heuristique | aucune | solution rapide | `heuristics.py` |
| Recherche locale | heuristique | optimum local | améliore le glouton | `heuristics.py` |
| Recuit simulé | métaheuristique | aucune (asymptotique) | sortir des optima locaux | `heuristics.py` |

Écartés, avec justification : A* (aucun gain, nos plus courts chemins sont déjà instantanés), algorithmes
génétiques et NSGA-II (redondants : sur nos tailles, le front exact est calculable, et l'ε-contrainte exacte suffit).

## Dijkstra
* **Idée** : on « fixe » à chaque étape le sommet non encore fixé le plus proche de la source, puis on met à jour
  ses voisins. Correct parce que, les poids étant positifs, aucun détour ultérieur ne peut raccourcir un sommet fixé.
* **Complexité** : $O((n+m)\log n)$ avec un tas binaire.

## Bellman-Ford
* **Idée** : on relâche tous les arcs $n-1$ fois ; un plus court chemin a au plus $n-1$ arcs.
* **Complexité** : $O(nm)$. Détecte les circuits de poids négatif (une $n$-ième relaxation améliore encore).

## Floyd-Warshall
* **Idée** : programmation dynamique ; $d_k(i,j)$ = plus court chemin n'utilisant que les sommets $1..k$ comme
  intermédiaires : $d_k(i,j)=\min(d_{k-1}(i,j), d_{k-1}(i,k)+d_{k-1}(k,j))$.
* **Complexité** : $O(n^3)$ — visible sur la figure des temps (notebook 06).

## PLNE avec HiGHS (séparation et évaluation)
1. Résoudre la **relaxation linéaire** (variables continues dans $[0,1]$) : on obtient une borne optimiste.
2. Si la solution est entière : terminé. Sinon, choisir une variable fractionnaire et créer deux sous-problèmes
   ($x=0$ et $x=1$).
3. Élaguer toute branche dont la borne est moins bonne que la meilleure solution entière connue.
* Réglage important : l'écart d'optimalité relatif a été fixé à $10^{-9}$. Avec la valeur par défaut ($10^{-4}$),
  nous avons constaté des solutions faiblement dominées en somme pondérée — correction documentée et testée.

## Glouton par insertion
```
chemin ← plus court chemin s–t
répéter : tester toutes les insertions (sommet k entre deux sommets consécutifs, si les deux arcs existent)
          appliquer la meilleure si elle améliore le score ; sinon s'arrêter
```

## Recherche locale
Voisinage : INSERT, REMOVE (si l'arc de court-circuit existe), SWAP. On adopte le meilleur voisin améliorant
jusqu'à un **optimum local** (aucun voisin meilleur).

## Recuit simulé (Kirkpatrick et al., 1983)
On tire un voisin au hasard ; on l'accepte toujours s'il est meilleur, et avec probabilité $e^{\Delta/T}$ s'il est
moins bon. La « température » $T$ décroît géométriquement ($T\leftarrow 0{,}998\,T$, 3 000 itérations). Accepter
des dégradations permet de sortir des optima locaux.

## Comment les méthodes ont été validées
* Plus courts chemins : identiques à NetworkX sur 20 instances.
* PLNE : identique à l'énumération exhaustive (tests `test_milp_equals_enumeration`, 4 instances × 4 scalarisations,
  et 20 instances dans le notebook 06).
* Heuristiques : chaque chemin est vérifié (départ, arrivée, élémentarité, arcs existants) et son score ne
  dépasse jamais l'optimum.
* Front exact : aucun point n'en domine un autre (test) ; exemple jouet identique au calcul manuel.

## Ce qu'il faut retenir des résultats
Voir `notebooks/08_Experiments_and_Benchmarking.ipynb` et `results/key_numbers.json` : la PLNE résout toutes les
instances testées à l'optimum ; les heuristiques sont instantanées mais n'atteignent l'optimum que dans une
fraction des cas, d'autant plus faible que le graphe est grand et creux (le voisinage exige l'existence d'arcs
précis).
