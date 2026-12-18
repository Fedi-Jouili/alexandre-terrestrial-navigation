"""Analyse EXPLORATOIRE (non pré-spécifiée) d'E1 : modèle E1-B ajusté séparément pour OP-C et OP-CD.

Motif (constaté après l'analyse confirmatoire, consigné dans suivi/Audit/11 §3) : le générateur tire D = c·P + (1−c)·U
après P, C et le graphe, avec le même flux aléatoire. À graine fixée, ρ ne modifie donc QUE D. OP-C (max P sous
C ≤ B_C) est par construction invariant en ρ : l'effet de ρ sur OP-C doit être nul. C'est un contrôle placebo.
La covariable r_emp dépend en revanche des P réalisés : son lien avec OP-C ne peut pas venir de la corrélation P–D.

Sortie : results/v2/e1/analysis/exploratoire_gee_par_probleme.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.analyze_e1 import load  # noqa: E402
from src.optimization.instance import generate_v2  # noqa: E402

OUT = ROOT / "results" / "v2" / "e1" / "analysis"


def main():
    inst, runs = load()
    R = runs[runs.block == "principal"].copy()
    R["log2n"] = np.log2(R.n)
    R["dens"] = R.density
    rows = []
    for prob in ("OP-C", "OP-CD"):
        g = R[R.problem == prob]
        for cov in ("rho", "r_emp"):
            fit = smf.gee(f"success ~ C(method, Treatment('glouton')) + log2n + dens + {cov} + beta", "seed", g,
                          family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
            ci = fit.conf_int()
            for f in ("log2n", "dens", cov, "beta"):
                rows.append(dict(probleme=prob, modele=f"avec {cov}", facteur=f, OR=float(np.exp(fit.params[f])),
                                 OR_bas=float(np.exp(ci.loc[f, 0])), OR_haut=float(np.exp(ci.loc[f, 1])),
                                 p=float(fit.pvalues[f])))
    # invariance : à graine fixée, le graphe, les coûts C (dans arcs) et P ne dépendent pas de ρ
    inv = 0
    for seed in range(1_000_000, 1_000_020):
        a, b = generate_v2(20, 0.3, seed, 0.0), generate_v2(20, 0.3, seed, 0.9)
        inv += int(a.arcs == b.arcs and np.allclose(a.profit, b.profit))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "exploratoire_gee_par_probleme.csv", index=False)
    print(df.round(4).to_string())
    print(f"invariance de (graphe, P, C) en ρ à graine fixée : {inv}/20")


if __name__ == "__main__":
    main()
