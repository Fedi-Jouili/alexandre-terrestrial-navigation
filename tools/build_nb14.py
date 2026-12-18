import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 14 — Méthodes de recherche opérationnelle sur l'exemple jouet (recentrage RO)

> **Nature : graphe FICTIF** (l'exemple jouet « toy_A » du notebook 05). Aucune donnée historique.
> Ce notebook ne crée ni modèle ni expérience nouvelle : il **montre explicitement** les méthodes de recherche
> opérationnelle qui travaillent à l'intérieur du solveur HiGHS utilisé partout ailleurs dans le projet, sur le
> modèle du projet lui-même. Calculs en **fractions exactes** (`src/optimization/simplex.py`), chaque résultat étant
> vérifié contre HiGHS, Dijkstra ou l'énumération des chemins (`tests/test_simplex.py`).

| Section | Méthode du cours | Question posée sur l'exemple |
|---|---|---|
| 1 | théorie des graphes, programmation linéaire, unimodularité totale | pourquoi le plus court chemin se résout par un simple programme linéaire ? |
| 2 | méthode du simplexe, grand M | comment le simplexe trouve-t-il le plus court chemin ? |
| 3 | dualité, écarts complémentaires | que sont les étiquettes de Dijkstra ? |
| 4 | analyse de sensibilité | de combien un coût peut-il varier sans changer le chemin optimal ? |
| 5 | simplexe + grand M, lemme de Farkas | un chemin efficace est-il optimal pour une pondération ? |
| 6 | séparation et évaluation, simplexe dual | pourquoi faut-il des variables entières pour trouver certains chemins ? |
"""),
("code", SETUP + r"""
from fractions import Fraction
from IPython.display import Image
import networkx as nx
from src.optimization.instance import toy_instance
from src.optimization import simplex as S, lp_models as L, testability as T
from src.optimization.shortest_paths import dijkstra
from src.optimization.exact import solve_milp
from src.optimization.scalar import Scalarization
OUT = ROOT / "results" / "v2" / "ro"; OUT.mkdir(parents=True, exist_ok=True)
toy = toy_instance()
paths = L.toy_paths(toy)
tab_paths = pd.DataFrame([dict(chemin=p, P=v[0], D=v[1], C=v[2]) for p, v in paths.items()]).sort_values("C")
display(tab_paths.set_index("chemin"))
fr = lambda v: S.fmt(v)
"""),
("md", r"""
Rappel (notebook 05) : 6 chemins de s = 0 à t = 4. Quatre sont **efficaces** : 0-2-4, 0-1-2-4, 0-2-3-4,
0-1-2-3-4. Le chemin 0-1-2-3-4 est à la fois le plus rentable (P = 13) et le moins cher (C = 7), mais le plus
difficile (D = 8).

## 1. Le plus court chemin est un programme linéaire

Une variable $x_{ij}\ge 0$ par arc. Un chemin de s à t est un **flot unitaire** : en chaque sommet autre que s,
ce qui entre moins ce qui sort vaut 1 en t et 0 ailleurs. La matrice de ces contraintes est la **matrice
d'incidence** du graphe (+1 si l'arc entre dans le sommet, −1 s'il en sort) :

$$\min \sum_{(i,j)} C_{ij}\,x_{ij} \quad \text{s.c.}\quad \sum_{i} x_{iv}-\sum_{j} x_{vj} = \mathbb 1[v=t]\ \ (v\neq s),\qquad x\ge 0.$$
"""),
("code", r"""
inc = pd.DataFrame(L.incidence_matrix(toy), index=[f"sommet {v}" for v in range(toy.n)], columns=L.arc_names(toy))
display(inc)
ok, cex, n_sub = S.totally_unimodular(L.incidence_matrix(toy))
print(f"Unimodularité totale : {ok} ({n_sub} sous-matrices carrées examinées, tous les déterminants valent -1, 0 ou 1)")
"""),
("md", r"""
**Unimodularité totale.** Toute sous-matrice carrée de la matrice d'incidence a un déterminant égal à −1, 0 ou 1
(vérifié ici sur les 1 286 sous-matrices). Avec un second membre entier, **tous les sommets du polyèdre sont
entiers** (règle de Cramer) : le simplexe, qui s'arrête sur un sommet, renvoie directement un chemin, sans
contrainte d'intégrité. C'est pourquoi le plus court chemin est « facile », alors que le problème du projet (avec
P et D) ne l'est pas (section 6).

## 2. Le simplexe avec la méthode du grand M

Les quatre contraintes de flot sont des **égalités** : il n'existe pas de base de départ évidente. On ajoute une
variable **artificielle** par égalité, avec un coût $M$ « arbitrairement grand » ; le simplexe les chasse de la
base s'il existe une solution. Ici $M$ est **symbolique** : un coût s'écrit $mM+k$ et se compare d'abord par $m$.
Règle de Bland (plus petit indice) contre le cyclage.
"""),
("code", r"""
lp_sp = L.shortest_path_lp(toy)
st, tab = S.solve(lp_sp)
print("Statut :", st, "; coût optimal :", fr(S.objective_value(tab)), "; itérations :", len(tab.history) - 1)
display(pd.DataFrame([dict(étape=k, pivot=h["note"], base=", ".join(h["basis"]), objectif=str(h["obj"]))
                      for k, h in enumerate(tab.history)]).set_index("étape"))
print("Tableau initial :"); display(S.frame(tab.history[0]))
print("Tableau final :"); display(S.frame(tab.history[-1]))
x = S.primal_values(tab)
path = L.path_from_flow(toy, x)
dist, pred = dijkstra(toy.n, toy.arcs, toy.source)
assert path == [0, 1, 2, 3, 4] and S.objective_value(tab) == dist[toy.target] == 7
print("Chemin :", "-".join(map(str, path)), "— identique au résultat de Dijkstra (notebook 06), coût", dist[toy.target])
"""),
("md", r"""
**Lecture.** Les cinq premiers pivots sont **dégénérés** : les seconds membres valent 0, la solution ne change pas,
mais la base se construit. Le sixième fait entrer $x_{24}$ : la solution devient le chemin 0-1-2-4 (coût 9). Le
septième remplace $x_{24}$ par $x_{34}$ : chemin 0-1-2-3-4, coût 7. Tous les coûts réduits sont alors $\ge 0$ :
c'est l'optimum, et il est **entier** sans qu'on l'ait demandé (section 1).

## 3. Dualité : les étiquettes de Dijkstra sont la solution duale

Le dual associe un **potentiel** $\pi_v$ à chaque sommet ($\pi_s=0$) :

$$\max\ \pi_t \quad\text{s.c.}\quad \pi_j-\pi_i\le C_{ij}\ \ \text{pour chaque arc }(i,j).$$

Les valeurs duales se lisent dans le tableau final ($c_B B^{-1}$).
"""),
("code", r"""
y = S.duals(tab)
pi = {toy.source: Fraction(0)} | {v: y[k].k for k, v in enumerate([v for v in range(toy.n) if v != toy.source])}
display(pd.DataFrame({"potentiel dual π_v": {v: fr(pi[v]) for v in range(toy.n)},
                      "distance de Dijkstra": {v: dist[v] for v in range(toy.n)}}).T)
assert all(pi[v] == dist[v] for v in range(toy.n))
rc = S.reduced_costs(tab)
rows = []
for k, ((i, j), c) in enumerate(toy.arcs.items()):
    rows.append({"arc": f"{i}→{j}", "C_ij": c, "π_j − π_i": fr(pi[j] - pi[i]), "coût réduit": str(rc[k]),
                 "x_ij": fr(x[k])})
display(pd.DataFrame(rows).set_index("arc"))
print("Dualité forte : π_t =", fr(pi[toy.target]), "= coût du chemin optimal =", fr(S.objective_value(tab)))
"""),
("md", r"""
**Lecture.**
- Les potentiels duaux **sont** les distances calculées par Dijkstra : l'algorithme de Dijkstra construit en fait
  une solution duale optimale.
- **Dualité forte** : la valeur duale optimale ($\pi_t=7$) égale le coût du plus court chemin.
- **Écarts complémentaires** : chaque arc emprunté ($x_{ij}=1$) a un coût réduit nul, $C_{ij}=\pi_j-\pi_i$. Un arc
  de coût réduit strictement positif n'est jamais emprunté.

## 4. Analyse de sensibilité

De combien le coût d'un arc peut-il varier sans que le chemin 0-1-2-3-4 cesse d'être optimal ? Le tableau final
répond sans rien recalculer :
- arc **hors base** : son coût peut baisser de son coût réduit ;
- arc **en base** : les bornes viennent des rapports coût réduit / coefficient sur sa ligne.
"""),
("code", r"""
rng_tab = pd.DataFrame(S.cost_ranging(tab))
rng_tab["intervalle de stabilité"] = [f"[{'-∞' if r.borne_basse == float('-inf') else fr(r.borne_basse)} ; "
                                      f"{'+∞' if r.borne_haute == float('inf') else fr(r.borne_haute)}]"
                                      for r in rng_tab.itertuples()]
rng_tab["cout"] = rng_tab.cout.map(fr); rng_tab["cout_reduit"] = rng_tab.cout_reduit.map(fr)
display(rng_tab[["variable", "cout", "base", "cout_reduit", "intervalle de stabilité"]].set_index("variable"))
"""),
("md", r"""
**Lecture.** Exemple : le coût de l'arc 0→2 (4) peut descendre jusqu'à 3 ; en dessous, 0-2-3-4 (coût 8 − 1 = 7,
puis moins) devient strictement meilleur. Le coût de 2→3 (2) peut monter jusqu'à 4 : au-delà, 0-1-2-4 ou 0-1-3-4
(coût 9) l'emportent. Ces intervalles sont vérifiés par énumération dans `tests/test_simplex.py`.

**Généralisation à trois critères : la région W(p).** Avec trois critères pondérés par $w=(w_P,w_D,w_C)$, la même
question devient : pour quelles pondérations le chemin p reste-t-il optimal ? L'ensemble de ces pondérations est la
**région compatible W(p)** d'E2. C'est l'intervalle de stabilité ci-dessus, en dimension deux (le triangle des
poids). Sur l'exemple, avec la normalisation r = (9, 7, 3) :
"""),
("code", r"""
eff = ["0-2-4", "0-1-2-4", "0-2-3-4", "0-1-2-3-4"]
g = dict(zip(eff, L.gains_exact([paths[p] for p in eff], (9, 7, 3))))
Ge = np.array([[float(v) for v in g[p]] for p in eff])
probs, polys, dims = T.ows_choice_probabilities(Ge, np.arange(len(eff)))
display(pd.DataFrame({"chemin": eff, "aire de W(p) (% du triangle)": np.round(100 * probs, 1), "forme": dims}).set_index("chemin"))
fig_path = ROOT / "Audit" / "figures" / "dm2_toy_weight_triangle.png"
if fig_path.exists():
    display(Image(filename=str(fig_path), width=520))
"""),
("md", r"""
**Lien avec E2.** Une grande région signifie que le choix reste optimal pour beaucoup de pondérations : il
**identifie mal** les préférences du décideur. Sur les instances d'E2, l'aire médiane de la région du chemin choisi
vaut 57,6 % du triangle (`suivi/Audit/11` §4.5). La région de 0-2-3-4 est **vide** : aucune pondération ne le rend
optimal. La section suivante le prouve avec le simplexe.

## 5. Le test « chemin supporté » par le simplexe (grand M) et le lemme de Farkas

Un chemin p est **supporté** s'il est optimal pour une pondération strictement positive. Programme linéaire :

$$\max z\quad\text{s.c.}\quad w\cdot(g_q-g_p)\le 0\ \ \text{pour chaque autre chemin efficace }q,\qquad z\le w_k\ (k=P,D,C),
\qquad w_P+w_D+w_C=1,\qquad w,z\ge 0.$$

$z^*>0$ : p est supporté, et $w^*$ est une pondération qui le rend optimal. Programme **inadmissible** : aucune
pondération, même au bord du triangle, ne le rend optimal. L'égalité impose une variable artificielle (grand M).
"""),
("code", r"""
res = {}
for p in ("0-1-2-4", "0-2-3-4"):
    rivals = {q: g[q] for q in eff if q != p}
    lp = L.supported_lp(g[p], rivals)
    st_p, tab_p = S.solve(lp)
    res[p] = (lp, st_p, tab_p, rivals)
    sol = S.primal_values(tab_p)
    print(f"{p} : statut {st_p} ; itérations {len(tab_p.history) - 1} ; (w_P, w_D, w_C, z) = {[fr(v) for v in sol]}")
lp, st_p, tab_p, _ = res["0-1-2-4"]
w = S.primal_values(tab_p)
k = eff.index("0-1-2-4")
assert st_p == "optimal" and w[3] > 0 and T.inside(polys[k], (float(w[1]), float(w[2])))
print("0-1-2-4 est supporté : la pondération w* trouvée par le simplexe est bien dans sa région W(p).")
print("Tableau final pour 0-2-3-4 (l'artificielle reste en base avec une valeur positive) :")
display(S.frame(res["0-2-3-4"][2].history[-1]))
"""),
("md", r"""
**Le certificat dual (lemme de Farkas).** Quand le programme est inadmissible, la **partie M** des valeurs duales
fournit une preuve : des multiplicateurs $\lambda_q\ge 0$ sur les rivaux tels que la combinaison
$\sum_q \lambda_q g_q/\sum_q\lambda_q$ soit **strictement meilleure que p sur les trois critères**. Aucune
pondération ne peut alors préférer p.
"""),
("code", r"""
lp, st_p, tab_p, rivals = res["0-2-3-4"]
yv = S.duals(tab_p)
lam = {q: yv[i].m for i, q in enumerate(rivals)}
tot = sum(lam.values())
mix = [sum(lam[q] * Fraction(paths[q][c]) for q in rivals) / tot for c in range(3)]
display(pd.DataFrame({"multiplicateur λ (partie M de la valeur duale)": {q: fr(v) for q, v in lam.items()},
                      "poids dans la combinaison": {q: fr(v / tot) for q, v in lam.items()}}))
P, D, C = (Fraction(v) for v in paths["0-2-3-4"])
display(pd.DataFrame({"combinaison des rivaux": [f"{fr(m)} ≈ {float(m):.2f}" for m in mix], "0-2-3-4": [P, D, C]},
                     index=["P (à maximiser)", "D (à minimiser)", "C (à minimiser)"]))
assert mix[0] > P and mix[1] < D and mix[2] < C
print("La combinaison domine strictement 0-2-3-4 : il est efficace, mais non supporté.")
"""),
("md", r"""
**Lecture.** Le simplexe ne se contente pas de dire « impossible » : la dualité donne la **raison**. La
combinaison affichée ci-dessus est meilleure que (10 ; 6 ; 8) sur les trois critères. Comme une somme pondérée est
linéaire, l'un des rivaux de la combinaison bat 0-2-3-4 pour **toute** pondération. Le certificat n'est pas unique :
13/29 · (0-1-2-4) + 16/29 · (0-1-2-3-4) ≈ (10,31 ; 5,76 ; 7,90) en est un autre, et l'argument à la main du
protocole (§2.2) utilisait le milieu de ces deux chemins, (10 ; 5,5 ; 8), qui ne gagne strictement que sur D.

## 6. Séparation et évaluation, et simplexe dual

Le décideur à budgets d'E2 (O-EPS) résout un problème du type « maximiser P sous D ≤ 6 » (ε-contrainte). C'est le
cas du notebook 05 (§4.2), où le PLNE trouve 0-2-3-4. On le résout ici à la main.

**Pourquoi des variables entières ?** La ligne de difficulté ajoutée à la matrice d'incidence **casse
l'unimodularité totale** : la relaxation linéaire n'a plus de raison d'être entière.
"""),
("code", r"""
lp_eps = L.epsilon_lp(toy, 6)
ok, cex, _ = S.totally_unimodular(lp_eps.A)
print("Unimodularité totale avec la ligne D ≤ 6 :", ok, "— contre-exemple :", cex)
st_r, tab_r = S.solve(lp_eps)
xr = S.primal_values(tab_r)
print("Relaxation linéaire :", st_r, "; P =", fr(S.objective_value(tab_r)), "=", float(S.objective_value(tab_r)))
display(pd.DataFrame({"x (relaxation)": {n: fr(v) for n, v in zip(lp_eps.var_names, xr)}}).T)
"""),
("md", r"""
La relaxation vaut 53/5 = 10,6 avec un flot **fractionnaire** : 3/5 du flot suit 0-1-2-3-4 et 2/5 suit 0-1-2-4.
Ce « chemin » n'existe pas. On sépare donc sur une variable fractionnaire, et chaque nœud enfant est réoptimisé par
le **simplexe dual** à partir du tableau de son parent : la contrainte ajoutée rend la base inadmissible, mais les
coûts réduits restent $\ge 0$. C'est ainsi que les solveurs de PLNE réoptimisent leurs nœuds.
"""),
("code", r"""
bb = S.branch_and_bound(lp_eps)
nodes = pd.DataFrame([dict(nœud=e["noeud"], parent=e["parent"], branchement=e["branchement"], statut=e["statut"],
                           borne=(fr(e["valeur"]) if e["valeur"] is not None else "—"),
                           pivots=e["iterations"], décision=e["decision"],
                           chemin=("-".join(map(str, L.path_from_flow(toy, e["x"]))) if e["x"] and L.path_from_flow(toy, e["x"]) else "fractionnaire"))
                      for e in bb["log"]]).set_index("nœud")
display(nodes)
best_path = L.path_from_flow(toy, bb["x"])
ref_path, ref_val, _, _ = solve_milp(toy, Scalarization(1, 0, 0, d_max=6), tie_break=0)
assert best_path == ref_path == [0, 2, 3, 4] and bb["valeur"] == ref_val[0] == 10
print("Optimum entier :", "-".join(map(str, best_path)), "P =", fr(bb["valeur"]), "— identique au PLNE HiGHS du notebook 05")

G = nx.DiGraph()
lab = {}
for e in bb["log"]:
    G.add_node(e["noeud"])
    lab[e["noeud"]] = (f"{e['branchement']}\nborne {fr(e['valeur']) if e['valeur'] is not None else '—'}\n"
                       f"{e['decision'].split(' :')[0]}")
    if e["parent"] is not None:
        G.add_edge(e["parent"], e["noeud"])
pos = {0: (0, 0)} | {e["noeud"]: ((-1 if "≤" in e["branchement"] else 1), -1) for e in bb["log"] if e["parent"] == 0}
fig, ax = plt.subplots(figsize=(7.5, 3.6))
nx.draw_networkx_edges(G, pos, ax=ax, arrows=False)
for n_, (px, py) in pos.items():
    ax.text(px, py, lab[n_], ha="center", va="center", fontsize=9,
            bbox=dict(boxstyle="round", fc="#F5F0E6", ec="#142C3D"))
ax.set_xlim(-2, 2); ax.set_ylim(-1.6, 0.6); ax.axis("off")
ax.set_title("Séparation et évaluation : max P s.c. D ≤ 6 (graphe fictif)")
fig.savefig(OUT / "nb14_arbre_separation_evaluation.png", dpi=150, bbox_inches="tight")
plt.show()
"""),
("md", r"""
**Lecture.**
- Racine : borne 10,6 (fractionnaire). Séparation sur $x_{23}$ = 3/5.
- Enfant $x_{23}\ge 1$ : un pivot de simplexe dual donne 10, entier : le chemin 0-2-3-4. Nouvelle meilleure solution.
- Enfant $x_{23}\le 0$ : un pivot de simplexe dual donne 8,5 < 10 : **élagué par la borne**, sans l'explorer.
- L'optimum entier, 0-2-3-4, est le chemin **non supporté** de la section 5. La relaxation proposait un mélange de
  deux chemins supportés (0-1-2-4 et 0-1-2-3-4, l'un des certificats de la section 5) : une somme pondérée optimise,
  elle aussi, sur l'enveloppe convexe des chemins, et ne peut donc s'arrêter que sur un chemin supporté. Seules les
  contraintes d'intégrité (ou l'énumération) atteignent un chemin non supporté.

**Conséquence pour E2.** Le décideur à budgets (O-EPS) choisit souvent des chemins non supportés : 38,3 % de ses
choix sur les instances d'E2 (hypothèse H2d). Un test fondé sur les sommes pondérées le déclarerait à tort
« non optimal ». Cette section en donne le mécanisme.

## 7. Synthèse pour le cours de recherche opérationnelle

| Méthode | Ce qu'elle montre sur l'exemple | Où elle agit dans le projet |
|---|---|---|
| Matrice d'incidence, unimodularité totale | le plus court chemin est un PL à solutions entières | Dijkstra et PLNE (notebooks 05, 06) ; budgets d'E1 |
| Simplexe, grand M | 7 pivots dont 5 dégénérés ; optimum 0-1-2-3-4 | à l'intérieur de HiGHS, pour tous les PL et PLNE |
| Dualité, écarts complémentaires | potentiels duaux = étiquettes de Dijkstra | interprétation des plus courts chemins |
| Analyse de sensibilité | intervalles de stabilité des coûts ; W(p) en trois critères | région compatible W(p) d'E2 |
| Grand M + Farkas | certificat de non-support de 0-2-3-4 | test T-WS d'E2 (chemins supportés) |
| Séparation et évaluation, simplexe dual | 3 nœuds ; optimum 0-2-3-4 non supporté | PLNE d'E1 (OP-C, OP-CD) ; décideur O-EPS d'E2 |

**Limites.** Exemple minuscule et sans circuit : sur un graphe avec circuits, il faut en plus les contraintes MTZ
(notebook 05), qui ne sont pas unimodulaires. Le simplexe de ce notebook est pédagogique (fractions exactes, petite
taille) ; les calculs du projet utilisent HiGHS.
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "14_RO_Methods_Toy_Example.ipynb"), cells)
print("ok")
