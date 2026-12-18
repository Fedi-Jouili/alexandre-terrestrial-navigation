import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 05 — Modélisation mathématique

> **Nature du contenu : expérimental / abstrait.** Toutes les instances de ce notebook sont **fictives** ou **synthétiques**.
> Aucun paramètre numérique n'est attribué à une ville historique. Le modèle sert à *raisonner* sur des compromis ;
> il ne reproduit pas les décisions d'Alexandre.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous écrivons le problème « profit / difficulté / déplacement » sous forme d'un programme mathématique rigoureux. |
| Pourquoi ? | Sans formulation précise, on ne peut ni résoudre, ni comparer des algorithmes, ni savoir ce qu'« optimal » veut dire. |
| Concept utilisé | Théorie des graphes, programmation linéaire en nombres entiers (PLNE), optimisation multicritère. |
| Lien avec la problématique | La question « Alexandre était-il optimal ? » n'a de sens que pour un critère donné : ce notebook rend les critères explicites. |
"""),
("md", r"""
## 1. Du récit au graphe : choix de modélisation

Une campagne est vue comme un **itinéraire** : on part d'un point de départ $s$, on arrive à un point d'arrivée $t$,
et entre les deux on choisit **quels sommets visiter** et **dans quel ordre**.

* **Graphe orienté** $G=(V,A)$ : $V$ = sommets (lieux abstraits), $A$ = arcs (déplacements possibles).
* Un **chemin élémentaire** passe au plus une fois par chaque sommet (on ne « reconquiert » pas un lieu).

### Comparaison avec les problèmes classiques

| Problème | Ce qu'on choisit | Objectif | Ce qui manque pour notre question |
|---|---|---|---|
| Plus court chemin | un chemin s–t | min Σ coûts d'arcs | ignore la valeur des sommets |
| Sac à dos | un sous-ensemble d'objets | max valeur s.c. capacité | aucune notion de trajet |
| Voyageur de commerce (TSP) | un cycle passant par **tous** les sommets | min coût | impose de tout visiter |
| **Orienteering Problem (OP)** | un chemin s–t passant par **certains** sommets | max profit s.c. budget de coût | un seul critère de valeur, la difficulté n'existe pas |
| Prize-Collecting TSP | un cycle, sommets optionnels | min coût + pénalités des sommets non visités | cycle et non chemin ; agrégation fixée |
| **Notre modèle** | un chemin s–t, sommets optionnels | (max P, min D, min C) simultanément | — |

**Choix retenu** : *chemin élémentaire s–t tri-objectif* — c'est une généralisation multicritère de l'Orienteering
Problem (Vansteenwegen et al., 2011). On le retient parce qu'il est (i) le plus petit modèle contenant les trois
dimensions demandées, (ii) résoluble exactement par PLNE sur des instances pédagogiques, (iii) relié à des
problèmes classiques bien documentés, ce qui permet de le défendre.
"""),
("md", r"""
## 2. Formulation

**Ensembles et indices**
* $V=\{0,\dots,n-1\}$, sommets ; $s=0$ départ, $t=n-1$ arrivée.
* $A \subseteq V\times V$, arcs ; $\delta^+(i)$ arcs sortants de $i$, $\delta^-(i)$ arcs entrants.

**Paramètres** (tous $\ge 0$ ; $P_s=P_t=D_s=D_t=0$)
* $P_i$ profit du sommet $i$, $D_i$ difficulté du sommet $i$, $C_{ij}>0$ coût de l'arc $(i,j)$.

**Variables de décision**
* $x_{ij}\in\{0,1\}$ : 1 si l'arc $(i,j)$ est emprunté.
* $y_i\in\{0,1\}$ : 1 si le sommet $i$ est visité.
* $u_i\in[1,n]$ : rang de visite (variable auxiliaire continue, formulation MTZ).

**Objectifs**
$$\max\; P(x,y)=\sum_{i\in V} P_i y_i \qquad \min\; D(x,y)=\sum_{i\in V} D_i y_i \qquad \min\; C(x,y)=\sum_{(i,j)\in A} C_{ij}x_{ij}$$

**Contraintes**
$$
\begin{aligned}
&(1)\quad \textstyle\sum_{(s,j)\in\delta^+(s)} x_{sj}=1,\qquad \sum_{\delta^-(s)} x=0 &&\text{on quitte } s \text{ une fois, on n'y revient pas}\\
&(2)\quad \textstyle\sum_{(i,t)\in\delta^-(t)} x_{it}=1,\qquad \sum_{\delta^+(t)} x=0 &&\text{on arrive en } t \text{ une fois}\\
&(3)\quad \textstyle\sum_{\delta^-(i)} x = \sum_{\delta^+(i)} x = y_i \quad \forall i\neq s,t &&\text{conservation du flot + liaison } x\leftrightarrow y\\
&(4)\quad y_s=y_t=1\\
&(5)\quad u_s=1,\quad u_i-u_j+1\le (n-1)(1-x_{ij})\quad \forall (i,j)\in A,\ j\neq s &&\text{élimination des sous-tours (MTZ)}
\end{aligned}
$$

**Pourquoi chaque contrainte est nécessaire**
* Sans (3), on pourrait « compter » le profit d'un sommet ($y_i=1$) sans y passer : solution artificielle.
* Sans (5), la solution pourrait être un chemin $s\to t$ **plus** un cycle isolé $a\to b\to a$ qui collecte du profit
  sans être relié au trajet : (1)–(3) sont respectées mais ce n'est pas un itinéraire. MTZ impose $u_j\ge u_i+1$
  le long des arcs utilisés, ce qui est impossible sur un cycle. On le vérifie numériquement plus bas.
* Le degré entrant/sortant $\le 1$ (via $y_i\le 1$) garantit l'élémentarité.
"""),
("md", r"""
## 3. Propriétés mathématiques

* **Multicritère** : les trois objectifs sont en conflit (visiter plus de sommets augmente $P$ mais aussi $D$ et, en
  général, $C$). Il n'existe généralement **pas** de solution qui optimise les trois à la fois.
* **Dominance de Pareto** (tout en « minimisation » avec $-P$) : $a$ domine $b$ si $a$ est au moins aussi bon sur tous
  les critères et strictement meilleur sur au moins un. Le **front de Pareto** est l'ensemble des vecteurs non dominés.
* **Complexité** : avec $D\equiv 0$ et la contrainte $C\le B$, maximiser $P$ est exactement l'Orienteering Problem,
  NP-difficile (Golden, Levy & Vohra, 1987). Notre problème scalarisé est donc NP-difficile. Le nombre de chemins
  élémentaires peut croître comme $(n-2)!$ dans un graphe complet.
* **Cas particuliers** : $w=(0,0,1)$ → plus court chemin (polynomial, Dijkstra) ; $P,D$ quelconques et $C\le B$ → OP ;
  graphe complet + obligation de tout visiter → chemin hamiltonien (TSP-chemin).
* **Scalarisations étudiées**
  * Somme pondérée : $\max\; w_P\tfrac{P}{s_P}-w_D\tfrac{D}{s_D}-w_C\tfrac{C}{s_C}$ — ne trouve que les points
    **supportés** (sur l'enveloppe convexe du front).
  * $\varepsilon$-contrainte : $\max P$ s.c. $D\le\varepsilon_D$, $C\le\varepsilon_C$ — peut atteindre **tous** les points
    Pareto, y compris non supportés (Haimes et al., 1971 ; Ehrgott, 2005).
"""),
("code", SETUP + r"""
from src.optimization.instance import toy_instance, generate
from src.optimization.exact import enumerate_paths, exact_front_enumeration, solve_milp, build_milp
from src.optimization.scalar import Scalarization
from src.optimization.pareto import to_min, nondominated_mask, dominates
import networkx as nx
"""),
("md", r"""
## 4. Exemple jouet vérifiable à la main (graphe **fictif** « toy_A »)

5 sommets : $s=0$, $t=4$. Profits $P=(0,3,4,6,0)$, difficultés $D=(0,2,1,5,0)$, 8 arcs.
"""),
("code", r"""
toy = toy_instance()
print(toy.tag)
display(pd.DataFrame({"P": toy.profit, "D": toy.difficulty}).rename_axis("sommet").T)
display(pd.DataFrame([(a, b, c) for (a, b), c in toy.arcs.items()], columns=["i", "j", "C_ij"]).set_index(["i", "j"]).T)

G = nx.DiGraph(); G.add_weighted_edges_from((a, b, c) for (a, b), c in toy.arcs.items())
pos = {i: toy.coords[i] for i in range(toy.n)}
fig, ax = plt.subplots(figsize=(7.5, 3.8))
nx.draw_networkx_nodes(G, pos, node_color=[figs.PALETTE["or"] if i in (0, 4) else figs.PALETTE["nuit"] for i in G], node_size=900, ax=ax)
nx.draw_networkx_labels(G, pos, {i: (str(i) if i not in (0, 4) else ("s=0" if i == 0 else "t=4")) for i in G}, font_color="white", font_size=9, ax=ax)
for i in (1, 2, 3):   # profits et difficultés écrits sous les sommets, lisibles
    ax.annotate(f"P={toy.profit[i]:g}, D={toy.difficulty[i]:g}", pos[i], xytext=(0, 26 if i != 2 else -30), textcoords="offset points",
                ha="center", fontsize=8, color=figs.PALETTE["brique"])
nx.draw_networkx_edges(G, pos, arrowsize=15, node_size=900, connectionstyle="arc3,rad=0.12", ax=ax)
nx.draw_networkx_edge_labels(G, pos, {(a, b): f"{c:g}" for (a, b), c in toy.arcs.items()}, font_size=8, ax=ax, connectionstyle="arc3,rad=0.12")
ax.set_ylim(-0.35, 1.4); ax.set_title("Graphe fictif toy_A : profits/difficultés sur les sommets, coûts sur les arcs"); ax.axis("off")
figs.save(fig, "05_modeling", "toy_graph", "illustratif (graphe fictif)", "Graphe jouet à 5 sommets utilisé pour l'exemple résolu à la main")
plt.show()
"""),
("md", r"""
### 4.1 Résolution manuelle

Depuis 0 on peut aller en 1 ou 2 ; depuis 1 en 2, 3 ou 4 ; depuis 2 en 3 ou 4 ; depuis 3 en 4. D'où **6 chemins** :

| Chemin | P | D | C | Dominé par ? |
|---|---|---|---|---|
| 0-1-4 | 3 | 2 | 2+9 = 11 | **0-2-4** (4 ≥ 3, 1 ≤ 2, 10 ≤ 11) |
| 0-1-2-4 | 7 | 3 | 2+1+6 = 9 | — |
| 0-1-3-4 | 9 | 7 | 2+5+2 = 9 | **0-2-3-4** (10 ≥ 9, 6 ≤ 7, 8 ≤ 9) |
| 0-1-2-3-4 | 13 | 8 | 2+1+2+2 = 7 | — |
| 0-2-4 | 4 | 1 | 4+6 = 10 | — |
| 0-2-3-4 | 10 | 6 | 4+2+2 = 8 | — |

**Front de Pareto à la main** : {0-1-2-4, 0-1-2-3-4, 0-2-4, 0-2-3-4}. Remarque : 0-1-2-3-4 est à la fois le plus
rentable **et** le moins cher en déplacement, mais le plus difficile ; 0-2-4 est le moins difficile. Aucun chemin
n'est meilleur sur les trois critères → **il n'y a pas d'« optimum » unique sans préférence explicite**.
"""),
("code", r"""
rows = []
for p, (P, D, C) in enumerate_paths(toy):
    rows.append({"chemin": "-".join(map(str, p)), "P": P, "D": D, "C": C})
tab = pd.DataFrame(rows).sort_values("chemin").reset_index(drop=True)
tab["Pareto"] = nondominated_mask(to_min(tab[["P", "D", "C"]].values))
tab["dominé_par"] = [", ".join(tab.chemin[j] for j in range(len(tab)) if dominates(to_min(tab.loc[j, ["P","D","C"]].values)[0], to_min(tab.loc[i, ["P","D","C"]].values)[0])) for i in range(len(tab))]
display(tab)
assert set(tab[tab.Pareto].chemin) == {"0-1-2-4", "0-1-2-3-4", "0-2-4", "0-2-3-4"}, "désaccord avec le calcul manuel"
print("✔ L'énumération informatique retrouve exactement le front calculé à la main.")
"""),
("md", r"""
### 4.2 Le solveur PLNE retrouve-t-il le calcul manuel ?

On résout trois scalarisations et on compare au tableau ci-dessus.
"""),
("code", r"""
checks = [
    ("max P (w=(1,0,0))", Scalarization(1, 0, 0), "0-1-2-3-4"),
    ("min C (w=(0,0,1)) ≡ plus court chemin", Scalarization(0, 0, 1), "0-1-2-3-4"),
    ("max P s.c. D ≤ 6 (epsilon-contrainte)", Scalarization(1, 0, 0, d_max=6), "0-2-3-4"),
    ("max P s.c. D ≤ 3", Scalarization(1, 0, 0, d_max=3), "0-1-2-4"),
    ("max P s.c. D ≤ 1", Scalarization(1, 0, 0, d_max=1), "0-2-4"),
    ("max P s.c. D ≤ 0.5 (inadmissible)", Scalarization(1, 0, 0, d_max=0.5), None),
]
out = []
for label, sc, expected in checks:
    path, val, status, t = solve_milp(toy, sc)
    got = "-".join(map(str, path)) if path else None
    out.append({"problème": label, "attendu (main)": expected, "PLNE": got, "(P,D,C)": val, "statut": status})
    assert got == expected, (label, got, expected)
display(pd.DataFrame(out))
print("✔ Les 6 résolutions PLNE coïncident avec le raisonnement manuel.")
"""),
("md", r"""
## 5. Les contraintes excluent-elles bien les solutions artificielles ?

Expérience : on **retire** les contraintes MTZ (5) et on maximise $P$ sur une instance synthétique. Si la PLNE
renvoie des arcs formant un cycle déconnecté du chemin, la contrainte est indispensable.
"""),
("code", r"""
import pulp
sc = Scalarization(1, 0, 0)   # maximiser P
rows = []
for seed in range(30):         # 30 instances synthétiques creuses (n=12, densité 0,2)
    inst = generate(12, 0.2, seed=seed)
    m, x, y = build_milp(inst, sc, mtz=False)   # même modèle, contraintes (5) retirées
    m.solve(pulp.HiGHS(msg=False))
    H = nx.DiGraph([a for a, v in x.items() if (v.value() or 0) > 0.5])
    cyc = list(nx.simple_cycles(H))
    path, val, status, _ = solve_milp(inst, sc)
    inst.check_path(path)                       # lève une erreur si la solution MTZ est invalide
    rows.append({"seed": seed, "P_sans_MTZ": round(sum(inst.profit[i] for i in H.nodes), 2),
                 "C_sans_MTZ": round(sum(inst.arcs[a] for a in H.edges), 1),
                 "cycles_parasites": len(cyc), "P_avec_MTZ": val[0], "C_avec_MTZ": val[2], "exemple_cycle": cyc[0] if cyc else None})
res = pd.DataFrame(rows)
res.to_csv(ROOT / "results" / "mtz_ablation.csv", index=False)   # lu par src/evaluation/key_numbers.py
print(inst.tag)
print(f"Instances où la solution SANS MTZ contient un sous-tour : {(res.cycles_parasites > 0).sum()} / {len(res)}")
print(f"Solutions AVEC MTZ valides (chemin élémentaire s–t, vérifié par check_path) : {len(res)} / {len(res)}")
display(res[res.cycles_parasites > 0].head(8))
"""),
("md", r"""
**Interprétation.** Sans MTZ, le solveur « triche » dans une majorité d'instances : il collecte le même profit,
mais via des cycles isolés non reliés au trajet, ce qui fait baisser artificiellement le coût $C$ (comparer
`C_sans_MTZ` et `C_avec_MTZ`). Ces solutions ne sont pas des itinéraires : elles sont inadmissibles. Avec MTZ, la solution est un unique
chemin élémentaire. C'est la vérification demandée : **les contraintes assurent la cohérence des solutions**.

## 6. Hypothèses simplificatrices et limites

| Hypothèse | Conséquence | Lien historique |
|---|---|---|
| Paramètres $P,D,C$ connus et déterministes | pas d'incertitude dans le modèle | Les valeurs réelles sont inconnues ou estimées → étudié en analyse de sensibilité (nb 09) |
| Additivité des objectifs | pas d'effet de synergie entre sommets | Une conquête peut faciliter la suivante (non modélisé) |
| Chemin élémentaire, sommets visités une fois | pas d'allers-retours | Les campagnes réelles comportent des retours (ex. hivernages) |
| Un seul décideur, objectifs fixes | pas de jeu stratégique | Ignore l'adversaire, la logistique, la politique |
| Temps non modélisé | pas de saisonnalité | Les sources mentionnent des contraintes saisonnières |

Ce modèle **ne reproduit pas** les décisions d'Alexandre : il fournit un langage précis (dominance, compromis,
front de Pareto) pour discuter ce que « optimal » pourrait vouloir dire.

## 7. Comment l'expliquer oralement (≈ 1 min)

« Nous avons modélisé une campagne comme un chemin dans un graphe. Chaque sommet rapporte un profit et coûte une
difficulté, chaque arc coûte un déplacement. Nous avons écrit le problème en programmation linéaire en nombres
entiers avec des variables binaires d'arcs et de sommets ; la contrainte de Miller-Tucker-Zemlin empêche les
cycles parasites, nous l'avons montré expérimentalement. Le problème contient l'Orienteering Problem, il est donc
NP-difficile. Avec trois objectifs en conflit, il n'y a pas un optimum mais un ensemble de compromis, le front de
Pareto, que nous avons vérifié à la main sur un graphe de 5 sommets. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "05_Mathematical_Modeling.ipynb"), cells)
print("ok")
