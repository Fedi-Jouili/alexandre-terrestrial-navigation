import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 06 — Algorithmes d'optimisation

> **Nature : expérimental (instances synthétiques).** Aucune donnée historique n'est utilisée ici.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous implémentons et vérifions les algorithmes qui résolvent le modèle du notebook 05. |
| Pourquoi ? | Pour savoir quelles méthodes donnent l'optimum garanti, lesquelles sont rapides mais approchées, et à quel prix. |
| Méthodes retenues | Plus courts chemins (Dijkstra, Bellman-Ford, Floyd-Warshall), PLNE exacte (HiGHS), glouton, recherche locale, recuit simulé. |
| Méthodes écartées | A* (pas de gain : nos plus courts chemins sont des sous-problèmes rapides) ; algorithme génétique (redondant avec le recuit pour un projet de cette taille). |
"""),
("code", SETUP + r"""
import time, math
import networkx as nx
from src.optimization.instance import generate
from src.optimization.shortest_paths import dijkstra, bellman_ford, floyd_warshall, path_from_pred
from src.optimization.exact import solve_milp, enumerate_paths
from src.optimization.scalar import Scalarization
from src.optimization import heuristics as H
"""),
("md", r"""
## 1. Plus courts chemins

**Rôle dans le projet** : minimiser **seulement** $C$ (pondérations $w=(0,0,1)$) est un problème de plus court
chemin, résoluble en temps polynomial. Il fournit (i) un point extrême du front de Pareto, (ii) la solution de départ
des heuristiques, (iii) la référence « coût minimal » qui sert à fixer les budgets de l'Orienteering Problem.

| Algorithme | Principe | Complexité | Hypothèse |
|---|---|---|---|
| Dijkstra | fixe définitivement, à chaque étape, le sommet non fixé de plus petite distance (tas binaire) | $O((n+m)\log n)$ | poids $\ge 0$ |
| Bellman-Ford | relâche tous les arcs $n-1$ fois | $O(nm)$ | poids quelconques, détecte les circuits négatifs |
| Floyd-Warshall | programmation dynamique sur les sommets intermédiaires autorisés | $O(n^3)$ | toutes les paires |

```text
DIJKSTRA(G, s)
  dist[v] ← ∞ pour tout v ; dist[s] ← 0 ; tas ← {(0, s)}
  tant que tas non vide :
      (d, u) ← extraire_min(tas) ; si d > dist[u] : continuer
      pour chaque arc (u, v, w) :
          si d + w < dist[v] : dist[v] ← d + w ; pred[v] ← u ; insérer (dist[v], v)
```
Vérification : nos trois implémentations sont comparées à NetworkX sur 20 instances.
"""),
("code", r"""
ok = 0
for seed in range(20):
    inst = generate(25, 0.25, seed)
    G = nx.DiGraph(); G.add_weighted_edges_from((a, b, c) for (a, b), c in inst.arcs.items())
    ref = nx.single_source_dijkstra_path_length(G, 0)
    d1, _ = dijkstra(inst.n, inst.arcs, 0); d2, _ = bellman_ford(inst.n, inst.arcs, 0); fw = floyd_warshall(inst.n, inst.arcs)
    ok += all(math.isclose(d1[v], d) and math.isclose(d2[v], d) and math.isclose(fw[0][v], d) for v, d in ref.items())
print(f"Accord avec NetworkX sur {ok}/20 instances synthétiques")

rows = []
for n in (25, 50, 100, 200):
    inst = generate(n, 0.2, 0)
    for name, f in (("Dijkstra", lambda: dijkstra(inst.n, inst.arcs, 0)), ("Bellman-Ford", lambda: bellman_ford(inst.n, inst.arcs, 0)),
                    ("Floyd-Warshall", lambda: floyd_warshall(inst.n, inst.arcs))):
        t0 = time.perf_counter(); f(); rows.append({"n": n, "m": len(inst.arcs), "algorithme": name, "temps_ms": 1000 * (time.perf_counter() - t0)})
sp = pd.DataFrame(rows)
display(sp.pivot(index=["n", "m"], columns="algorithme", values="temps_ms").round(2))
fig, ax = plt.subplots(figsize=(6, 3.5))
for name, g in sp.groupby("algorithme"):
    ax.plot(g.n, g.temps_ms, "o-", label=name)
ax.set(xscale="log", yscale="log", xlabel="nombre de sommets n (échelle log)", ylabel="temps (ms, échelle log)",
       title="Plus courts chemins : temps mesurés (1 exécution, densité 0,2)")
ax.legend(); figs.save(fig, "06_algorithms", "shortest_path_times", "expérimental (synthétique)", "Temps des algorithmes de plus court chemin selon n")
plt.show()
"""),
("md", r"""
**Lecture** : les pentes reflètent les complexités théoriques (Floyd-Warshall cubique, nettement plus lent ; Dijkstra
le plus rapide). Une seule exécution par point : ces temps sont indicatifs (bruit machine), la comparaison
rigoureuse des méthodes est faite au notebook 08 avec répétitions.

## 2. Méthode exacte : PLNE résolue par HiGHS

**Principe** : on donne la formulation du notebook 05 à un solveur de PLNE. HiGHS (Huangfu & Hall, 2018) résout la
relaxation linéaire (variables binaires remplacées par $[0,1]$) puis procède par **séparation et évaluation**
(*branch-and-bound*) : il fixe une variable fractionnaire à 0 ou 1, et élague toute branche dont la borne de
relaxation est moins bonne que la meilleure solution entière connue.

* **Avantage** : optimum **garanti** (preuve d'optimalité), contraintes $C\le B$, $D\le\Delta$ gérées naturellement.
* **Limite** : temps exponentiel dans le pire cas ; la relaxation MTZ est faible, ce qui ralentit les grandes instances.
* **Choix de l'outil** : PuLP (modélisation lisible) + HiGHS (libre, installé par `pip`, performant). OR-Tools et
  Pyomo auraient convenu ; PuLP+HiGHS minimise les dépendances.

Validation : sur 20 instances de 10 sommets, l'optimum PLNE est comparé à l'optimum obtenu par **énumération
exhaustive** de tous les chemins (méthode de référence indiscutable mais exponentielle).
"""),
("code", r"""
rows = []
for seed in range(20):
    inst = generate(10, 0.35, seed)
    allp = enumerate_paths(inst)
    sp_, sd_, sc_ = sum(inst.profit), sum(inst.difficulty), inst.n * np.mean(list(inst.arcs.values()))
    sc = Scalarization(1, 1, 1, sp_, sd_, sc_)
    best = max(sc.score(*v) for _, v in allp)
    path, val, status, t = solve_milp(inst, sc)
    rows.append({"seed": seed, "nb_chemins": len(allp), "opt_enumeration": best, "opt_PLNE": sc.score(*val), "statut": status, "temps_s": t})
val_df = pd.DataFrame(rows)
val_df["écart_abs"] = (val_df.opt_enumeration - val_df.opt_PLNE).abs()
display(val_df.round(5).head(8))
print(f"Écart absolu maximal PLNE / énumération : {val_df['écart_abs'].max():.2e} (tolérance numérique du départage 1e-4)")
"""),
("md", r"""
## 3. Heuristiques

Toutes utilisent le même **voisinage** d'un chemin : INSERT (ajouter un sommet entre deux sommets consécutifs si
les deux arcs existent), REMOVE (retirer un sommet si l'arc qui le court-circuite existe), SWAP (remplacer un sommet).

```text
GLOUTON_INSERTION                         RECHERCHE_LOCALE(départ)
  chemin ← plus court chemin s–t            chemin ← départ
  répéter :                                 répéter :
    meilleure insertion (k, position)         meilleur voisin (INSERT/REMOVE/SWAP)
    si elle améliore le score : l'appliquer   s'il améliore : l'adopter
    sinon : arrêter                           sinon : arrêter (optimum local)

RECUIT_SIMULÉ(T0, α, itérations)
  courant ← plus court chemin ; T ← T0
  répéter : voisin aléatoire v ; Δ ← score(v) − score(courant)
            si Δ ≥ 0 ou hasard < exp(Δ/T) : courant ← v   (accepte parfois une dégradation)
            T ← α·T ; mémoriser la meilleure solution
```

| Méthode | Coût d'une itération | Garantie | Intérêt |
|---|---|---|---|
| Glouton | $O(n\cdot L)$ insertions testées ($L$ = longueur du chemin) | aucune | très rapide, solution initiale |
| Recherche locale | $O(n\cdot L)$ voisins | optimum **local** | améliore le glouton |
| Recuit simulé (Kirkpatrick et al., 1983) | $O(n\cdot L)$ (génération du voisinage) | convergence asymptotique seulement | peut sortir des optima locaux |

Écart à l'optimum mesuré sur 20 instances de 10 sommets (optimum connu par énumération).

**Choix de la métrique** : le score scalarisé peut être négatif ou proche de 0, ce qui rend l'écart relatif
classique $(f^*-f)/|f^*|$ instable et trompeur. On utilise l'**écart normalisé**
$100\cdot(f^*-f)/(f^*-f_{	ext{pire}})$ : 0 % = optimum, 100 % = pire chemin admissible de l'instance.
"""),
("code", r"""
rows = []
for seed in range(20):
    inst = generate(10, 0.35, seed)
    sp_, sd_, sc_ = sum(inst.profit), sum(inst.difficulty), inst.n * np.mean(list(inst.arcs.values()))
    sc = Scalarization(1, 1, 1, sp_, sd_, sc_)
    scores = [sc.score(*v) for _, v in enumerate_paths(inst)]
    best, worst = max(scores), min(scores)
    for name, f in (("Glouton", lambda: H.greedy_insertion(inst, sc)), ("Recherche locale", lambda: H.local_search(inst, sc)),
                    ("Recuit simulé", lambda: H.simulated_annealing(inst, sc, seed=seed))):
        p = f(); inst.check_path(p)
        rows.append({"seed": seed, "méthode": name, "écart_normalisé_%": 100 * (best - sc.score(*inst.evaluate(p))) / (best - worst)})
gap = pd.DataFrame(rows)
summary = gap.groupby("méthode")["écart_normalisé_%"].agg(["mean", "median", "max", lambda s: (s < 1e-6).mean() * 100]).rename(columns={"<lambda_0>": "% optimum atteint"})
display(summary.round(2))
fig, ax = plt.subplots(figsize=(6, 3.5))
gap.boxplot(column="écart_normalisé_%", by="méthode", ax=ax, grid=False)
ax.set(title="Écart à l'optimum (20 instances synthétiques, n=10)", xlabel="", ylabel="écart normalisé (% de l'étendue meilleur–pire)"); fig.suptitle("")
figs.save(fig, "06_algorithms", "heuristic_gap_n10", "expérimental (synthétique)", "Écart des heuristiques à l'optimum exact, n=10")
plt.show()
"""),
("md", r"""
## 4. Interprétation et limites

* La PLNE retrouve l'optimum de l'énumération sur toutes les instances testées : c'est notre **référence exacte**.
* Les heuristiques sont admissibles par construction (les tests vérifient chaque chemin) mais leur qualité dépend
  fortement du **voisinage** : dans un graphe creux, insérer un sommet exige que deux arcs précis existent, ce qui
  bloque souvent la recherche. Le recuit simulé compense partiellement en acceptant des dégradations.
* Les valeurs exactes sont lues dans le tableau ci-dessus ; la comparaison à plus grande échelle (n jusqu'à 60,
  5 graines, 2 densités) est faite au notebook 08.

**À dire au professeur** : « Le plus court chemin est un cas particulier polynomial de notre problème. Le cas
général est NP-difficile ; nous le résolvons exactement par PLNE sur les petites et moyennes instances, ce que nous
avons validé par énumération exhaustive, et nous mesurons ce qu'on perd avec des heuristiques. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "06_Optimization_Algorithms.ipynb"), cells)
print("ok")
