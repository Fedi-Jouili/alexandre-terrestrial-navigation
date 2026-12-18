"""Comparaison DESCRIPTIVE E1 v2 ↔ benchmark v1 (suivi/Audit/11 §7). Ni test ni conclusion confirmatoire.

Sous-ensemble v2 le plus proche de la v1 : OP-C, β = 1 (budget C ≤ 2·C(pcc), identique au scénario v1
« orienteering_budget »), bloc principal, ρ ∈ {0 ; 0,9} (v1 : c ∈ {0 ; 0,7}, soit ρ ≈ 0 et ≈ 0,92).
Différences restantes, non neutralisables : graines et générateur (generate_v2 avec ρ calibré), 10 répétitions
au lieu de 5, recuit à 10 graines au lieu d'une, PLNE sans terme de départage (v1 : départage 1e-4), critère de
succès sur P (v2) et sur le score normalisé P/ΣP (v1, équivalent à constante près).
Sortie : results/v2/e1/analysis/comparaison_v1_sous_ensemble.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.analyze_e1 import load  # noqa: E402
from experiments.stats_utils import wilson  # noqa: E402

OUT = ROOT / "results" / "v2" / "e1" / "analysis"


def main():
    inst, runs = load()
    v1 = pd.read_csv(ROOT / "results" / "archive_v1" / "results" / "benchmark_raw.csv")
    v1 = v1[(v1.scalarization == "orienteering_budget") & ~v1.method.str.startswith("PLNE")].copy()
    v1["ok"] = (v1.score >= v1.ref_score - 1e-6) & v1.feasible
    name = {"Glouton": "glouton", "Recherche locale": "recherche_locale", "Recuit simulé": "recuit"}
    rows = []
    for corr_v1, rho_v2 in ((0.0, 0.0), (0.7, 0.9)):
        g1 = v1[v1.correlation == corr_v1]
        g2 = inst[(inst.block == "principal") & (inst.problem == "OP-C") & (inst.beta == 1.0) & (inst.rho == rho_v2)]
        for m1, m2 in name.items():
            o1 = g1[g1.method == m1].ok
            k1, n1 = int(o1.sum()), len(o1)
            y2 = g2[f"y_{m2}"]
            lo1, hi1 = wilson(k1, n1)
            rows.append(dict(sous_ensemble=f"v1 c={corr_v1} / v2 rho={rho_v2}", methode=m2,
                             v1_N=n1, v1_taux=round(k1 / n1, 4), v1_ic=(round(lo1, 3), round(hi1, 3)),
                             v2_N=len(y2), v2_taux_moyen=round(float(y2.mean()), 4),
                             v2_taux_recuit_graine0=(round(float(g2.y_recuit_run0.mean()), 4)
                                                     if m2 == "recuit" else None),
                             v2_trivialite=round(float(g2.trivial.mean()), 4)))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "comparaison_v1_sous_ensemble.csv", index=False)
    print(df.to_string())


if __name__ == "__main__":
    main()
