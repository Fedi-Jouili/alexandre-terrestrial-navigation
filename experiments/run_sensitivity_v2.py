"""Analyse de sensibilité v2 (correction de N-02 ; protocole DM2 v1.0, §5.4 et §15) — variante PROBABILISTE,
conservée uniquement pour la comparaison avec la v1 (notebook 09).

Différences avec la v1 :
- v1 : une seule pondération (1,1,1) avec la normalisation ΣP, ΣD, n·C̄, dégénérée (optimum souvent égal au plus
  court chemin) ;
- v2 : 20 pondérations w ~ Dirichlet(1,1,1) par instance, normalisation idéal–nadir FIXE (instance d'origine),
  optimum exact par énumération ; résultats stratifiés selon que l'optimum d'origine est le plus court chemin.
Mêmes instances (graines 0–9, n = 12, densité 0,35, coefficient de mélange 0,5) et même bruit multiplicatif
uniforme [1-ε, 1+ε] (30 tirages par niveau) que la v1.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.optimization import testability as T  # noqa: E402
from src.optimization.heuristics import initial_path  # noqa: E402
from src.optimization.instance import generate  # noqa: E402

OUT = ROOT / "results" / "v2" / "sensitivity"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2027)
rows = []
for seed in range(10):
    inst = generate(12, 0.35, seed, correlation=0.5)
    ps = T.enumerate_paths_r2(inst)
    P0 = np.array(inst.profit, float)
    D0 = np.array(inst.difficulty, float)
    C0 = np.array([inst.arcs[a] for a in ps.arcs], float)
    F0 = ps.objectives(P0, D0, C0)
    em0 = T.efficient_mask(F0)
    r = np.maximum(F0[em0].max(0) - F0[em0].min(0), 1e-9)
    sp = ps.index[tuple(initial_path(inst))]
    W = rng.dirichlet((1, 1, 1), 20)
    G0 = T.gains(F0, r)
    opt0 = [int(np.argmax(G0 @ w)) for w in W]
    sets0 = [set(ps.paths[k]) for k in opt0]
    for eps in (0.05, 0.1, 0.2, 0.3, 0.5):
        for k in range(30):
            P = P0 * rng.uniform(1 - eps, 1 + eps, len(P0))
            D = D0 * rng.uniform(1 - eps, 1 + eps, len(D0))
            C = C0 * rng.uniform(1 - eps, 1 + eps, len(C0))
            F = ps.objectives(P, D, C)
            G = T.gains(F, r)
            em = T.efficient_mask(F)
            surv = float(em[em0].mean())
            for j, w in enumerate(W):
                o1 = int(np.argmax(G @ w))
                s1 = set(ps.paths[o1])
                rows.append(dict(seed=seed, eps=eps, draw=k, w=j, meme_solution=o1 == opt0[j],
                                 jaccard=len(sets0[j] & s1) / len(sets0[j] | s1),
                                 optimum_origine_plus_court=opt0[j] == sp, survie_pareto=surv))
S = pd.DataFrame(rows)
S.to_csv(OUT / "sensitivity_v2_raw.csv", index=False)
tab = S.groupby(["eps", "optimum_origine_plus_court"]).agg(meme_solution=("meme_solution", "mean"),
                                                           jaccard=("jaccard", "mean"), N=("seed", "size")).unstack()
glob = S.groupby("eps").agg(meme_solution=("meme_solution", "mean"), jaccard=("jaccard", "mean"),
                            survie_pareto=("survie_pareto", "mean"))
v1 = pd.read_csv(ROOT / "results" / "archive_v1" / "results" / "sensitivity_summary.csv")
summary = dict(part_optima_origine_plus_court=float(S.drop_duplicates(["seed", "w"]).optimum_origine_plus_court.mean()),
               global_v2=glob.round(4).reset_index().to_dict(orient="records"),
               stratifie_v2={str(k): v for k, v in tab.round(4).to_dict().items()},
               v1=v1.round(2).to_dict(orient="records"))
(OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
print(json.dumps(summary, indent=1, ensure_ascii=False, default=float)[:2500])
