# Le modèle mathématique expliqué simplement

Document de préparation à la soutenance. Référence technique : `notebooks/05_Mathematical_Modeling.ipynb`.

## 1. L'idée en une phrase

Une campagne est représentée comme un **chemin** dans un **graphe** : on part d'un sommet $s$, on arrive à un
sommet $t$, et l'on choisit quels sommets visiter entre les deux. Chaque sommet rapporte un **profit** $P_i$ et
coûte une **difficulté** $D_i$ ; chaque arc coûte un **déplacement** $C_{ij}$.

## 2. Vocabulaire

| Terme | Définition |
|---|---|
| Graphe orienté $G=(V,A)$ | ensemble de sommets $V$ et d'arcs $A$ (flèches) entre sommets |
| Chemin élémentaire | suite d'arcs consécutifs qui ne repasse jamais par le même sommet |
| Variable binaire | variable qui vaut 0 ou 1 (« oui / non ») |
| PLNE | Programmation Linéaire en Nombres Entiers : objectif et contraintes linéaires, certaines variables entières |
| Relaxation linéaire | même problème où l'on autorise $x\in[0,1]$ au lieu de $\{0,1\}$ ; elle donne une borne |
| NP-difficile | aucun algorithme polynomial connu ; le temps de calcul peut exploser avec la taille |

## 3. Variables de décision

* $x_{ij}=1$ si l'on emprunte l'arc $(i,j)$, 0 sinon.
* $y_i=1$ si l'on visite le sommet $i$, 0 sinon.
* $u_i$ : rang de visite du sommet $i$ (variable auxiliaire, sert uniquement à interdire les cycles).

## 4. Les trois objectifs

$$\max P=\sum_i P_i y_i,\qquad \min D=\sum_i D_i y_i,\qquad \min C=\sum_{(i,j)} C_{ij}x_{ij}$$

Ils sont **en conflit** : visiter plus de sommets augmente le profit mais aussi la difficulté et, en général, le
déplacement.

## 5. Les contraintes et leur rôle

| Contrainte | Rôle | Ce qui arriverait sans elle |
|---|---|---|
| Un arc sort de $s$, aucun n'y entre | départ unique | plusieurs départs ou retour à $s$ |
| Un arc entre en $t$, aucun n'en sort | arrivée unique | le chemin continuerait après $t$ |
| Entrées = sorties = $y_i$ pour $i\ne s,t$ | conservation du flot, lien entre arcs et sommets | on compterait le profit d'un sommet sans y passer |
| MTZ : $u_i-u_j+1\le(n-1)(1-x_{ij})$ | interdit les cycles détachés du chemin | **vérifié** : sans MTZ, 18 instances sur 30 contiennent un sous-tour |

Pourquoi MTZ fonctionne : si $x_{ij}=1$, la contrainte devient $u_j\ge u_i+1$, donc les rangs augmentent le long
du chemin. Sur un cycle $a\to b\to a$, on aurait $u_b\ge u_a+1$ et $u_a\ge u_b+1$, ce qui est impossible.

## 6. Lien avec les problèmes classiques

| Cas particulier | Problème obtenu | Complexité |
|---|---|---|
| on ne minimise que $C$ | plus court chemin | polynomial (Dijkstra) |
| $\max P$ sous $C\le B$ | **Orienteering Problem** (Golden et al., 1987) | NP-difficile |
| cycle, pénalité des sommets non visités | Prize-Collecting TSP (Balas, 1989) | NP-difficile |
| obligation de tout visiter | chemin hamiltonien / TSP | NP-difficile |

Notre problème contient l'Orienteering Problem, il est donc **NP-difficile**.

## 7. Plusieurs objectifs : le front de Pareto

* Une solution $a$ **domine** $b$ si elle est au moins aussi bonne sur les trois critères et strictement meilleure
  sur au moins un.
* Le **front de Pareto** est l'ensemble des solutions qu'aucune autre ne domine. C'est l'ensemble des
  « compromis défendables ».
* **Somme pondérée** : on maximise $w_P P - w_D D - w_C C$ (après normalisation). Simple, mais elle ne trouve que
  les points **supportés** (sur l'enveloppe convexe du front).
* **ε-contrainte** : on maximise $P$ sous $D\le\varepsilon_D$ et $C\le\varepsilon_C$. Elle peut atteindre
  **tous** les points du front en faisant varier les $\varepsilon$.

## 8. Exemple à refaire au tableau (graphe fictif toy_A)

Profits $P=(0,3,4,6,0)$, difficultés $D=(0,2,1,5,0)$, arcs : $0\to1$ (2), $0\to2$ (4), $1\to2$ (1), $1\to3$ (5),
$1\to4$ (9), $2\to3$ (2), $2\to4$ (6), $3\to4$ (2).

| Chemin | P | D | C | Statut |
|---|---|---|---|---|
| 0-1-4 | 3 | 2 | 11 | dominé par 0-2-4 |
| 0-1-2-4 | 7 | 3 | 9 | Pareto |
| 0-1-3-4 | 9 | 7 | 9 | dominé par 0-2-3-4 |
| 0-1-2-3-4 | 13 | 8 | 7 | Pareto |
| 0-2-4 | 4 | 1 | 10 | Pareto |
| 0-2-3-4 | 10 | 6 | 8 | Pareto |

Le solveur retrouve exactement ce tableau (test automatique `test_toy_pareto_front_by_hand`).

## 9. Limites à assumer

Paramètres supposés connus et fixes, objectifs additifs, pas de temps ni de saisons, un seul décideur, pas
d'adversaire. Le modèle **ne reproduit pas** les décisions d'Alexandre : il donne un langage précis pour discuter
de ce que « optimal » voudrait dire.
