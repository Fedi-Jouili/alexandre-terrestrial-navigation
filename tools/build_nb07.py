import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 07 — Optimisation multicritère

> **Nature : expérimental (instance synthétique `syn_n12_d0.35_s2`, corrélation P–D = 0,5).** Aucune valeur historique.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous calculons **tous** les compromis optimaux (front de Pareto) entre profit, difficulté et déplacement, et comparons les méthodes qui les approchent. |
| Pourquoi ? | « Optimal » n'a pas de sens sans préférences : le front montre l'ensemble des choix défendables. |
| Concepts | Dominance de Pareto, normalisation, somme pondérée, ε-contrainte, points supportés / non supportés, hypervolume. |
| Lien avec la problématique | Une décision historique ne peut être dite « non optimale » que si elle est **dominée** ; sinon elle reflète une pondération. |
"""),
("code", SETUP + r"""
import itertools
from src.optimization.instance import generate
from src.optimization.exact import exact_front_enumeration, solve_milp, epsilon_constraint_front
from src.optimization.scalar import Scalarization
from src.optimization.pareto import to_min, nondominated_mask, hypervolume, dominates
inst = generate(12, 0.35, seed=2, correlation=0.5)
print(inst.tag, "|", inst.name, f"| n={inst.n}, m={len(inst.arcs)}")
"""),
("md", r"""
## 1. Front de Pareto exact (référence)

Sur 12 sommets, on peut **énumérer** tous les chemins élémentaires et garder les vecteurs $(P,D,C)$ non dominés.
C'est la vérité terrain qui permet de juger les autres méthodes.
"""),
("code", r"""
exact, n_paths = exact_front_enumeration(inst)
E = pd.DataFrame([dict(chemin="-".join(map(str, p)), P=v[0], D=v[1], C=v[2], longueur=len(p)) for p, v in exact])
print(f"{n_paths:,} chemins admissibles → {len(E)} vecteurs Pareto-optimaux ({100*len(E)/n_paths:.1f} %)")
pts = to_min(E[["P", "D", "C"]].values)
assert not any(dominates(pts[i], pts[j]) for i in range(len(pts)) for j in range(len(pts)))
print("✔ Vérification : aucun point du front n'en domine un autre")
display(E.sort_values("P").head(10))
"""),
("md", r"""
## 2. Table des gains (payoff table), point idéal et point nadir

Pour chaque objectif pris seul, on cherche l'optimum puis on regarde ce que valent les deux autres objectifs.
* **Idéal** : meilleure valeur atteignable de chaque objectif séparément (en général inatteignable simultanément).
* **Nadir** : pire valeur de chaque objectif **sur le front**. Idéal et nadir servent à normaliser.
"""),
("code", r"""
ideal = dict(P=E.P.max(), D=E.D.min(), C=E.C.min()); nadir = dict(P=E.P.min(), D=E.D.max(), C=E.C.max())
pay = pd.DataFrame([E.loc[E.P.idxmax(), ["P", "D", "C"]], E.loc[E.D.idxmin(), ["P", "D", "C"]], E.loc[E.C.idxmin(), ["P", "D", "C"]]],
                   index=["optimum de P seul", "optimum de D seul", "optimum de C seul"])
display(pay); display(pd.DataFrame([ideal, nadir], index=["idéal", "nadir"]))
norm = lambda df: pd.DataFrame({"P": (ideal["P"] - df.P) / (ideal["P"] - nadir["P"]), "D": (df.D - ideal["D"]) / (nadir["D"] - ideal["D"]),
                                "C": (df.C - ideal["C"]) / (nadir["C"] - ideal["C"])})
print("Normalisation : 0 = valeur idéale, 1 = valeur nadir, pour chaque objectif")
"""),
("md", r"""
**Lecture** : le chemin le plus rentable n'est **pas** le moins difficile ; les objectifs sont en conflit. C'est
pourquoi il n'existe pas de solution unique.

## 3. Somme pondérée vs ε-contrainte
"""),
("code", r"""
sp_, sd_, sc_ = ideal["P"] - nadir["P"], nadir["D"] - ideal["D"], nadir["C"] - ideal["C"]
grid = [w for w in itertools.product(np.linspace(0, 1, 11), repeat=3) if abs(sum(w) - 1) < 1e-9 and w[0] > 0]
ws = []
for w in grid:
    path, val, st, _ = solve_milp(inst, Scalarization(w[0], w[1], w[2], sp_, sd_, sc_))
    ws.append(dict(wP=w[0], wD=w[1], wC=w[2], P=val[0], D=val[1], C=val[2]))
WS = pd.DataFrame(ws)
cs = np.linspace(E.C.min(), E.C.max(), 10); ds = np.linspace(E.D.min(), E.D.max(), 10)
EPS = pd.DataFrame([dict(P=v[0], D=v[1], C=v[2]) for _, v in epsilon_constraint_front(inst, cs, ds, sp_, sd_, sc_)])
exact_set = set(map(tuple, E[["P", "D", "C"]].values))
rows = []
for name, F, nsolve in (("Somme pondérée (PLNE)", WS, len(grid)), ("ε-contrainte (PLNE)", EPS, len(cs) * len(ds))):
    U = F[["P", "D", "C"]].drop_duplicates()
    found = set(map(tuple, U.values))
    rows.append(dict(méthode=name, résolutions_PLNE=nsolve, points_distincts=len(U), dont_Pareto=len(found & exact_set),
                     couverture_pct=100 * len(found & exact_set) / len(E)))
display(pd.DataFrame(rows))
"""),
("md", r"""
**Pourquoi la somme pondérée trouve-t-elle si peu de points ?** Deux raisons, qui se cumulent (correction P2-04,
`results/v2/fronts_v1_decomposition.csv`) :
1. **la théorie** : elle ne peut atteindre que les points **supportés**, situés sur l'enveloppe convexe du front ;
   dans un problème combinatoire, la plupart des points Pareto sont **non supportés** (dans les « creux » du
   front). Sur les 15 fronts exacts, 25,7 % des points seulement sont supportés en moyenne par instance ;
2. **la grille de poids** : elle est grossière et ne trouve que 61,8 % des points supportés.

L'ε-contrainte, elle, **peut** atteindre n'importe quel point Pareto si la grille des bornes $\varepsilon$ est
assez fine (Ehrgott, 2005) ; sa couverture mesurée ici est limitée par la grille (10×10).

## 4. Visualisations du front
"""),
("code", r"""
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
for ax, (x, y) in zip(axes, [("C", "P"), ("D", "P"), ("C", "D")]):
    ax.scatter(E[x], E[y], s=14, color="#BBBBBB", label="front exact (énumération)")
    ax.scatter(EPS[x], EPS[y], s=40, facecolor="none", edgecolor=figs.PALETTE["vert"], lw=1.3, label="ε-contrainte")
    ax.scatter(WS[x], WS[y], s=30, marker="x", color=figs.PALETTE["brique"], label="somme pondérée")
    ax.set(xlabel={"C": "coût de déplacement C (unités)", "D": "difficulté D (unités)", "P": "profit P"}[x],
           ylabel={"C": "coût C", "D": "difficulté D", "P": "profit P (unités)"}[y])
axes[0].legend(fontsize=8, loc="lower right")
fig.suptitle("Projections 2D du front de Pareto tri-objectif — instance synthétique n=12", fontweight="bold")
fig.tight_layout(); figs.save(fig, "07_multiobjective", "pareto_projections", "expérimental (synthétique)",
                             "Projections 2D du front exact et des solutions trouvées par somme pondérée et ε-contrainte"); plt.show()
"""),
("md", r"""
*Attention à la lecture des projections* : un point qui semble dominé dans une projection 2D peut être non dominé
en 3D (il est meilleur sur le troisième critère). La vue 3D ci-dessous complète l'information.
"""),
("code", r"""
fig = plt.figure(figsize=(6.5, 5)); ax = fig.add_subplot(projection="3d")
sc3 = ax.scatter(E.C, E.D, E.P, c=E.P, cmap="viridis", s=18)
ax.scatter(WS.C, WS.D, WS.P, marker="x", color=figs.PALETTE["brique"], s=50, label="somme pondérée")
ax.set(xlabel="coût C", ylabel="difficulté D", zlabel="profit P", title="Front de Pareto exact (3D), n=12")
ax.legend(); figs.save(fig, "07_multiobjective", "pareto_3d", "expérimental (synthétique)", "Front tri-objectif exact en 3D"); plt.show()
"""),
("md", r"""
## 5. Influence des pondérations (analyse de sensibilité)

On fait varier $w_D$ de 0 à 1 (avec $w_P = 1-w_D$, $w_C = 0$) puis $w_C$ de la même manière, et on observe
la solution optimale. Les **paliers** montrent que la solution reste identique sur des plages entières de poids :
c'est la **stabilité** d'une décision vis-à-vis des préférences.
"""),
("code", r"""
rows = []
for which in ("wD", "wC"):
    for t in np.linspace(0, 0.95, 39):
        w = (1 - t, t, 0) if which == "wD" else (1 - t, 0, t)
        path, val, _, _ = solve_milp(inst, Scalarization(*w, sp_, sd_, sc_))
        rows.append(dict(varié=which, poids=t, P=val[0], D=val[1], C=val[2], chemin="-".join(map(str, path))))
S = pd.DataFrame(rows)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=False)
for ax, which, lab in zip(axes, ("wD", "wC"), ("poids de la difficulté w_D (w_P = 1 − w_D)", "poids du coût w_C (w_P = 1 − w_C)")):
    s = S[S.varié == which]
    for k, c in zip(("P", "D", "C"), figs.SERIES):
        ax.step(s.poids, s[k], where="post", label=k, color=c)
    ax.set(xlabel=lab, ylabel="valeur de l'objectif", title=f"{s.chemin.nunique()} solutions distinctes")
axes[0].legend(); fig.suptitle("Sensibilité de la solution optimale aux pondérations (instance synthétique n=12)", fontweight="bold")
fig.tight_layout(); figs.save(fig, "07_multiobjective", "weight_sensitivity", "expérimental (synthétique)", "Solution optimale en fonction des poids"); plt.show()
display(S.groupby(["varié", "chemin"]).poids.agg(["min", "max"]).sort_values(["varié", "min"]))
"""),
("md", r"""
## 6. Matrice de compromis

Corrélation de rang (Spearman) entre objectifs **sur le front** : un signe positif entre P et D signifie que gagner
du profit oblige, le long du front, à accepter plus de difficulté (compromis).
"""),
("code", r"""
corr = E[["P", "D", "C"]].corr(method="spearman")
fig, ax = plt.subplots(figsize=(4, 3.4))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center")
ax.set_xticks(range(3), corr.columns); ax.set_yticks(range(3), corr.index); ax.grid(False)
fig.colorbar(im, label="ρ de Spearman"); ax.set_title("Compromis entre objectifs sur le front")
figs.save(fig, "07_multiobjective", "tradeoff_matrix", "expérimental (synthétique)", "Corrélations de rang entre objectifs le long du front exact"); plt.show()
"""),
("md", r"""
## 7. Hypervolume

L'**hypervolume** est le volume de l'espace des objectifs dominé par un ensemble de points et borné par un point
de référence (ici le nadir décalé de 10 % de l'étendue). Plus il est grand, meilleur est l'ensemble (proximité au
front et étendue). Il est maximal pour le front exact ; on rapporte donc le **ratio** HV(méthode)/HV(exact).
NSGA-II n'a pas été retenu : sur ces tailles, le front exact est calculable, et l'ε-contrainte exacte suffit.
"""),
("code", r"""
Em = to_min(E[["P", "D", "C"]].values)
ref = Em.max(0) + 0.1 * (Em.max(0) - Em.min(0))
hv_e = hypervolume(Em, ref)
display(pd.DataFrame({"méthode": ["front exact", "ε-contrainte", "somme pondérée"],
                      "ratio_HV": [1.0, hypervolume(to_min(EPS.values), ref) / hv_e, hypervolume(to_min(WS[["P", "D", "C"]].values), ref) / hv_e]}).round(3))
"""),
("md", r"""
## 8. Interprétation et lien avec la problématique

* Sur cette instance, une petite fraction des chemins est Pareto-optimale (proportion affichée en section 1) : la
  majorité des itinéraires possibles sont **dominés**, donc objectivement améliorables.
* Les autres sont des compromis : **sans connaître les pondérations du décideur**, on ne peut pas dire lequel est
  « le meilleur ».
* Conséquence pour la question historique : on ne pourrait qualifier un itinéraire réel de « non optimal » que si
  l'on montrait qu'un autre est meilleur sur **tous** les critères simultanément, ce qui exige des valeurs P, D, C
  fiables ; or ces valeurs n'existent pas pour les villes réelles (notebook 03).

**À l'oral** : « Avec trois objectifs, l'optimum est un ensemble. La somme pondérée, intuitive, rate les compromis
non supportés ; l'ε-contrainte les atteint. Nous l'avons vérifié contre le front exact obtenu par énumération. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "07_Multiobjective_Optimization.ipynb"), cells)
print("ok")
