import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 08 — Expérimentations et benchmarking

> **Nature : expérimental (instances synthétiques).** Les résultats bruts sont produits par
> `python experiments/run_benchmark.py` et lus ici depuis `results/` ; ce notebook ne relance pas les calculs,
> ce qui garantit que les chiffres présentés sont exactement ceux des fichiers bruts.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous comparons PLNE, glouton, recherche locale et recuit simulé sur 120 instances, et les méthodes multicritères sur 15 instances à front exact connu. |
| Pourquoi ? | Pour mesurer qualité, temps, stabilité et passage à l'échelle avec un protocole reproductible. |
| Concepts | Plan d'expérience factoriel, écart à l'optimum, hypervolume, couverture du front. |
"""),
("code", SETUP + r"""
import json
R = ROOT / "results"
cfg = json.loads((R / "benchmark_config.json").read_text(encoding="utf-8"))
raw = pd.read_csv(R / "benchmark_raw.csv"); fq = pd.read_csv(R / "front_quality_raw.csv")
print({k: cfg[k] for k in ("sizes", "densities", "correlations", "seeds", "milp_time_limit", "sa_iters", "front_sizes", "front_seeds", "python", "started")})
print(f"{len(raw)} exécutions mono-objectif ; {raw.groupby(['n','density','correlation','seed']).ngroups} instances ; nature = {cfg['nature']}")
"""),
("md", r"""
## 1. Protocole

* **Facteurs** : taille $n\in\{10,15,20,30,40,60\}$ × densité $\{0{,}15 ; 0{,}3\}$ × corrélation P–D $\{0 ; 0{,}7\}$
  × 5 graines = **120 instances**.
* **Deux problèmes scalarisés** par instance : somme pondérée égale (normalisée) et Orienteering avec budget
  $C\le 2\times$ coût du plus court chemin.
* **Référence** : la PLNE (HiGHS, écart d'optimalité $10^{-9}$, limite 30 s). Le statut « Optimal » est vérifié.
* **Mesures** : score, admissibilité, temps (horloge murale), pic mémoire Python (`tracemalloc`).
* **Écart normalisé** : on ne dispose pas du pire chemin sur les grandes instances ; on rapporte donc l'écart
  **absolu** de score $f^* - f$ (le score est déjà sans dimension, car normalisé) et la proportion d'optimum atteint.
"""),
("code", r"""
milp = raw[raw.method.str.startswith("PLNE")]
display(milp.milp_status.value_counts().to_frame("statut PLNE"))
display(raw.groupby("method").feasible.mean().to_frame("taux d'admissibilité"))
raw["gap_abs"] = raw.ref_score - raw.score
raw["optimal_atteint"] = raw.gap_abs.abs() < 1e-6
"""),
("md", r"""
## 2. Qualité des solutions
"""),
("code", r"""
q = raw[~raw.method.str.startswith("PLNE")].groupby(["scalarization", "method"]).agg(
    écart_moyen=("gap_abs", "mean"), écart_médian=("gap_abs", "median"), écart_max=("gap_abs", "max"),
    optimum_atteint_pct=("optimal_atteint", lambda s: 100 * s.mean()))
display(q.round(4))
fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), sharey=False)
for ax, (sn, g) in zip(axes, raw[~raw.method.str.startswith("PLNE")].groupby("scalarization")):
    for m, c in zip(sorted(g.method.unique()), figs.SERIES):
        s = g[g.method == m].groupby("n").optimal_atteint.mean() * 100
        ax.plot(s.index, s.values, "o-", label=m, color=c)
    ax.set(title=sn.replace("_", " "), xlabel="nombre de sommets n", ylabel="% d'instances où l'optimum est atteint", ylim=(-5, 105))
axes[0].legend(fontsize=8)
fig.suptitle("Heuristiques : fréquence d'atteinte de l'optimum PLNE (20 instances par point)", fontweight="bold"); fig.tight_layout()
figs.save(fig, "08_benchmark", "heuristic_optimality_rate", "expérimental (synthétique)", "Taux d'optimum atteint par les heuristiques selon n"); plt.show()
"""),
("md", r"""
## 3. Temps de calcul et passage à l'échelle
"""),
("code", r"""
t = raw.groupby(["n", "method"]).time_s.agg(["median", lambda s: s.quantile(0.9)]).rename(columns={"<lambda_0>": "q90"})
display(t.unstack("method")["median"].round(4))
fig, ax = plt.subplots(figsize=(7, 4))
for m, c in zip(sorted(raw.method.unique()), figs.SERIES):
    s = raw[raw.method == m].groupby("n").time_s
    med, lo, hi = s.median(), s.quantile(0.1), s.quantile(0.9)
    ax.plot(med.index, med.values, "o-", label=m, color=c); ax.fill_between(med.index, lo, hi, alpha=0.15, color=c)
ax.set(yscale="log", xlabel="nombre de sommets n", ylabel="temps (s, échelle log)", title="Temps de calcul : médiane et intervalle 10–90 %")
ax.legend(fontsize=8); figs.save(fig, "08_benchmark", "runtime_scaling", "expérimental (synthétique)", "Temps de calcul selon n (médiane, déciles)"); plt.show()
display(raw.groupby("method").peak_mem_kb.median().round(0).to_frame("pic mémoire médian (Ko)"))
"""),
("md", r"""
## 4. Effet de la densité et de la corrélation (facteurs du plan)
"""),
("code", r"""
eff = raw[~raw.method.str.startswith("PLNE")].groupby(["density", "correlation", "method"]).optimal_atteint.mean().unstack("method") * 100
display(eff.round(1))
"""),
("md", r"""
## 5. Stabilité du recuit simulé

Le recuit est aléatoire ; on mesure la dispersion de son écart à l'optimum entre graines (une graine = une
instance différente ici, ce qui mesure la variabilité **inter-instances**). La variabilité **intra-instance**
(10 graines par instance) est mesurée par l'expérience E1 v2, notebook 11 — correction P2-02 : l'ancien renvoi au
notebook 09 était faux.
"""),
("code", r"""
sa = raw[raw.method == "Recuit simulé"].groupby(["n", "scalarization"]).gap_abs.agg(["mean", "std", "max"])
display(sa.round(4))
"""),
("md", r"""
## 6. Qualité des fronts de Pareto (instances à front exact connu)

15 instances ($n\in\{9,11,13\}$ × 5 graines). Pour chaque méthode :
* **couverture** = part des points du front exact retrouvés ;
* **ratio d'hypervolume** = HV(méthode)/HV(front exact) ;
* **espacement** (Schott, 1995) = régularité de la répartition (0 = parfaitement régulier) ; il n'est comparable
  qu'entre ensembles de taille voisine.
"""),
("code", r"""
summ = fq.groupby("method").agg(points=("n_points", "mean"), couverture_pct=("coverage", lambda s: 100 * s.mean()),
                                couverture_min=("coverage", lambda s: 100 * s.min()), ratio_HV=("hv_ratio", "mean"),
                                ratio_HV_min=("hv_ratio", "min"), temps_s=("time_s", "median"))
display(summ.round(3))
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
order = ["Énumération exacte", "Epsilon-contrainte (PLNE)", "Somme pondérée (PLNE)", "Somme pondérée (recherche locale)"]
fq.boxplot(column="hv_ratio", by="method", ax=axes[0], positions=None); axes[0].set(title="Ratio d'hypervolume", xlabel="", ylabel="HV / HV exact")
fq.boxplot(column="coverage", by="method", ax=axes[1]); axes[1].set(title="Couverture du front exact", xlabel="", ylabel="part des points exacts trouvés")
for ax in axes:
    ax.tick_params(axis="x", rotation=20, labelsize=7)
fig.suptitle("Qualité des fronts approchés (15 instances synthétiques)", fontweight="bold"); fig.tight_layout()
figs.save(fig, "08_benchmark", "front_quality", "expérimental (synthétique)", "Hypervolume et couverture des fronts approchés"); plt.show()
assert (fq[fq.method == "Énumération exacte"].coverage == 1).all(), "le front exact doit se couvrir lui-même"
print("✔ contrôle : couverture du front exact = 100 % sur toutes les instances")
"""),
("md", r"""
## 7. Interprétation

Les valeurs sont lues dans les tableaux ci-dessus (aucune n'est saisie à la main). Points saillants attendus et
vérifiés par les tableaux :
1. La PLNE résout **toutes** les instances jusqu'à 60 sommets à l'optimum prouvé, en quelques secondes au plus ;
   le temps croît rapidement avec $n$ (problème NP-difficile).
2. Les heuristiques sont admissibles (taux 100 %) et très rapides, mais la fréquence d'atteinte de l'optimum
   **diminue globalement** avec $n$ (tendance non monotone, cf. figure ; à $n=60$, aucune heuristique n'atteint
   l'optimum de l'Orienteering). Le recuit simulé est le meilleur **en moyenne**, pas à chaque taille. L'écart
   absolu de score, lui, ne croît pas avec $n$, car le score est normalisé par $\sum_i P_i$.
   De plus, les heuristiques réussissent mieux quand P et D sont corrélés (0,7) : le conflit entre objectifs est alors plus
   faible et le paysage de recherche plus simple (tableau de la section 4).
3. En multicritère, l'ε-contrainte domine la somme pondérée en couverture et en hypervolume, conformément à la
   théorie (points non supportés) ; la somme pondérée heuristique est la moins bonne.

**Limites** : instances géométriques aléatoires uniquement ; temps mesurés sur une seule machine (Windows,
Python indiqué plus haut) ; pas de benchmark public de l'OP utilisé (les instances de Tsiligirides sont des
problèmes de tournée mono-objectif sans difficulté de sommet, donc pas directement comparables).
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "08_Experiments_and_Benchmarking.ipynb"), cells)
print("ok")
