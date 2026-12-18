"""Analyse pré-spécifiée de E1 (protocole DM2 v1.0, §7.7, §9, §20.2). Lit results/v2/e1/e1_raw.jsonl.

Sorties dans results/v2/e1/analysis/ : tables CSV, summary.json, figures PNG.
Unité statistique : l'instance (les 10 recuits d'une instance sont résumés par instance ou traités en grappe).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.stats_utils import (bootstrap_mean_ci, holm, sign_flip_test, wilson)  # noqa: E402

E1 = ROOT / "results" / "v2" / "e1"
OUT = E1 / "analysis"
METHODS = ("glouton", "recherche_locale", "recuit")
PAIRS = (("glouton", "recherche_locale"), ("glouton", "recuit"), ("recherche_locale", "recuit"))
SESOI = 0.05


def load(path=E1 / "e1_raw.jsonl"):
    inst_rows, run_rows = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        base = {k: r[k] for k in ("block", "n", "density", "rho", "beta", "rep", "seed", "profit_dist", "n_arcs",
                                  "r_emp", "sp_P", "sp_nodes")}
        for prob in ("OP-C", "OP-CD"):
            p = r.get(prob, {})
            m = p.get("milp", {})
            row = dict(base, problem=prob, status=m.get("status", "absent"), milp_time=m.get("t_solve"),
                       milp_build=m.get("t_build"), Pstar=m.get("P"), opt_nodes=m.get("nodes"),
                       trivial=p.get("trivial"), D_active=p.get("D_active"))
            runs = p.get("runs", [])
            for mt in METHODS:
                rr = [x for x in runs if x["method"] == mt]
                if rr:
                    row[f"y_{mt}"] = float(np.mean([x["success"] for x in rr]))
                    row[f"gap_{mt}"] = float(np.mean([(row["Pstar"] - x["P"]) / max(row["Pstar"], 1e-9) for x in rr]))
                    row[f"t_{mt}"] = float(np.median([x["time"] for x in rr]))
                    if mt == "recuit":
                        row["y_recuit_best10"] = float(max(x["success"] for x in rr))
                        row["y_recuit_run0"] = float(rr[0]["success"])
                        row["recuit_disagree"] = bool(0 < sum(x["success"] for x in rr) < len(rr))
                for x in rr:
                    run_rows.append(dict(base, problem=prob, method=mt, run=x["run"], success=int(x["success"]),
                                         trivial=p.get("trivial")))
            inst_rows.append(row)
    return pd.DataFrame(inst_rows), pd.DataFrame(run_rows)


def rates_table(df, label):
    out = []
    for prob, g in df.groupby("problem"):
        for mt in METHODS:
            y = g[f"y_{mt}"].dropna()
            if mt == "recuit":
                lo, hi = bootstrap_mean_ci(y.values, seed=1)
            else:
                lo, hi = wilson(int(y.sum()), len(y))
            out.append(dict(strate=label, problem=prob, method=mt, N=len(y), taux=y.mean(), ic_bas=lo, ic_haut=hi))
        out.append(dict(strate=label, problem=prob, method="PLNE (optimum prouvé)", N=len(g), taux=1.0,
                        ic_bas=np.nan, ic_haut=np.nan))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, runs = load()
    summary = {}
    main_df = df[df.block == "principal"]
    rob_df = df[df.block == "robustesse"]

    # ---- exclusions (§11.1)
    excl = main_df[main_df.status != "Optimal"]
    summary["exclusions"] = dict(total=int(len(excl)), par_cellule=excl.groupby(["n", "problem"]).size().to_dict()
                                 if len(excl) else {})
    ok = main_df[main_df.status == "Optimal"].copy()
    summary["N_couples_analyses"] = int(len(ok))
    summary["N_instances"] = int(ok.seed.nunique())

    # ---- trivialité
    triv = ok.groupby(["problem", "n"]).trivial.mean().unstack(0)
    triv.to_csv(OUT / "trivialite_par_n.csv")
    summary["trivialite_globale"] = ok.groupby("problem").trivial.mean().round(4).to_dict()
    cd = ok[ok.problem == "OP-CD"]
    summary["D_active_OPCD"] = float(cd.D_active.mean())

    # ---- taux par méthode : global / triviales / non triviales (§20.2)
    rows = rates_table(ok, "global") + rates_table(ok[ok.trivial == True], "triviales") + \
        rates_table(ok[ok.trivial == False], "non_triviales")  # noqa: E712
    rt = pd.DataFrame(rows)
    rt.to_csv(OUT / "taux_par_methode.csv", index=False)
    summary["taux"] = rt.round(4).to_dict(orient="records")

    # ---- E1-A : 6 comparaisons appariées, Holm
    tests = []
    for prob in ("OP-C", "OP-CD"):
        g = ok[ok.problem == prob]
        for a, b in PAIRS:
            d = (g[f"y_{a}"] - g[f"y_{b}"]).dropna().values
            p = sign_flip_test(d, n_perm=200_000, seed=7)
            lo, hi = bootstrap_mean_ci(d, n_boot=10_000, seed=11)
            bin_ = a != "recuit" and b != "recuit"
            tests.append(dict(problem=prob, A=a, B=b, N=len(d), diff_moy=float(d.mean()), ic_bas=lo, ic_haut=hi,
                              p=p, discordants_A=int((d > 0).sum()), discordants_B=int((d < 0).sum()),
                              test="McNemar exact (= permutation de signes)" if bin_ else "permutation de signes",
                              equivalence_pm005=bool(lo > -SESOI and hi < SESOI)))
    for t, adj in zip(tests, holm([t["p"] for t in tests])):
        t["p_holm"] = adj
        t["significatif_holm"] = bool(adj < 0.05)
    pd.DataFrame(tests).to_csv(OUT / "E1A_comparaisons_appariees.csv", index=False)
    summary["E1A"] = tests

    # même analyse, strate non triviale (secondaire)
    sec = []
    for prob in ("OP-C", "OP-CD"):
        g = ok[(ok.problem == prob) & (ok.trivial == False)]  # noqa: E712
        for a, b in PAIRS:
            d = (g[f"y_{a}"] - g[f"y_{b}"]).dropna().values
            lo, hi = bootstrap_mean_ci(d, n_boot=10_000, seed=11)
            sec.append(dict(problem=prob, A=a, B=b, N=len(d), diff_moy=float(d.mean()), ic_bas=lo, ic_haut=hi))
    pd.DataFrame(sec).to_csv(OUT / "E1A_non_triviales_secondaire.csv", index=False)
    summary["E1A_non_triviales"] = sec

    # ---- E1-B : GEE logistique, grappe = instance
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    R = runs[(runs.block == "principal") & runs.seed.isin(ok.seed)].copy()
    R = R.merge(ok[["seed", "problem"]], on=["seed", "problem"])
    R["log2n"] = np.log2(R.n)
    R["dens"] = R.density
    R["opcd"] = (R.problem == "OP-CD").astype(int)
    res = {}
    for name, cov in (("echangeable", sm.cov_struct.Exchangeable()), ("independance", sm.cov_struct.Independence())):
        mod = smf.gee("success ~ C(method, Treatment('glouton')) + log2n + dens + rho + beta + opcd", "seed", R,
                      family=sm.families.Binomial(), cov_struct=cov)
        fit = mod.fit()
        tab = pd.DataFrame(dict(coef=fit.params, se=fit.bse, p=fit.pvalues, OR=np.exp(fit.params),
                                OR_bas=np.exp(fit.conf_int()[0]), OR_haut=np.exp(fit.conf_int()[1])))
        tab.to_csv(OUT / f"E1B_gee_{name}.csv")
        res[name] = tab
    tab = res["echangeable"]
    fam = ["log2n", "dens", "rho", "beta", "opcd"]
    adj = holm([float(tab.loc[f, "p"]) for f in fam])
    summary["E1B"] = [dict(facteur=f, OR=float(tab.loc[f, "OR"]), OR_bas=float(tab.loc[f, "OR_bas"]),
                           OR_haut=float(tab.loc[f, "OR_haut"]), p=float(tab.loc[f, "p"]), p_holm=a,
                           OR_independance=float(res["independance"].loc[f, "OR"]))
                      for f, a in zip(fam, adj)]
    # secondaire : r_emp en covariable, interaction rho × problème
    R2 = R.merge(ok[["seed", "problem", "r_emp"]].drop_duplicates(), on=["seed", "problem"], suffixes=("", "_i"))
    fit2 = smf.gee("success ~ C(method, Treatment('glouton')) + log2n + dens + r_emp*opcd + beta", "seed", R2,
                   family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
    pd.DataFrame(dict(coef=fit2.params, p=fit2.pvalues, OR=np.exp(fit2.params))).to_csv(OUT / "E1_secondaire_r_emp.csv")
    summary["secondaire_r_emp"] = {k: dict(OR=float(np.exp(fit2.params[k])), p=float(fit2.pvalues[k]))
                                   for k in fit2.params.index if "r_emp" in k}

    # ---- corrélation visée / empirique
    ce = main_df.drop_duplicates("seed").groupby(["n", "rho"]).r_emp.agg(["mean", "std", "count"]).reset_index()
    ce.to_csv(OUT / "correlation_empirique.csv", index=False)
    summary["correlation_empirique"] = ce.round(3).to_dict(orient="records")

    # ---- écarts, temps, recuit
    gaps = []
    for prob, g in ok.groupby("problem"):
        for mt in METHODS:
            v = g[f"gap_{mt}"].dropna().values
            gaps.append(dict(problem=prob, method=mt, ecart_median=float(np.median(v)), ecart_moyen=float(v.mean()),
                             q90=float(np.quantile(v, 0.9))))
    pd.DataFrame(gaps).to_csv(OUT / "ecarts_relatifs.csv", index=False)
    summary["ecarts"] = gaps
    tm = ok.groupby(["problem", "n"])[["milp_time"] + [f"t_{m}" for m in METHODS]].median()
    tm.to_csv(OUT / "temps_medians.csv")
    summary["temps_PLNE_max"] = float(ok.milp_time.max())
    summary["recuit_variabilite"] = dict(
        part_instances_desaccord=float(ok.recuit_disagree.mean()),
        taux_moyen=float(ok.y_recuit.mean()), taux_run0=float(ok.y_recuit_run0.mean()),
        taux_meilleur_des_10=float(ok.y_recuit_best10.mean()))

    # ---- étude de cas OP-CD n = 10 (§20.2)
    c10 = ok[(ok.problem == "OP-CD") & (ok.n == 10)]
    summary["cas_OPCD_n10"] = dict(
        N=int(len(c10)), trivialite=float(c10.trivial.mean()),
        taux_par_strate={str(t): {m: float(g[f"y_{m}"].mean()) for m in METHODS} for t, g in c10.groupby("trivial")},
        gain_profit_opt_vs_pcc_median=float(((c10.Pstar - c10.sp_P) / c10.sp_P.clip(lower=1e-9)).median()))

    # ---- bloc de robustesse (exponentiel)
    rk = rob_df[rob_df.status == "Optimal"]
    summary["robustesse"] = [dict(problem=p, method=m, N=int(g[f"y_{m}"].notna().sum()), taux=float(g[f"y_{m}"].mean()))
                             for p, g in rk.groupby("problem") for m in METHODS]

    # ---- comparaison v1 (archive)
    v1 = pd.read_csv(ROOT / "results" / "archive_v1" / "results" / "benchmark_raw.csv")
    v1 = v1[v1.scalarization == "orienteering_budget"]
    v1["ok"] = (v1.score >= v1.ref_score - 1e-6) & v1.feasible
    summary["v1_orienteering"] = v1[~v1.method.str.startswith("PLNE")].groupby("method").ok.mean().round(4).to_dict()

    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    _figures(ok)
    print(json.dumps({k: summary[k] for k in ("N_couples_analyses", "exclusions", "trivialite_globale")}, default=float))


def _figures(ok):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, prob in zip(axes, ("OP-C", "OP-CD")):
        g = ok[ok.problem == prob].groupby("n")
        for mt, mk in zip(METHODS, ("o", "s", "^")):
            ax.plot(g[f"y_{mt}"].mean().index, g[f"y_{mt}"].mean().values, marker=mk, label=mt)
        ax.set_title(f"{prob} : taux d'optimum (toutes instances)")
        ax.set_xlabel("n (sommets)")
        ax.grid(alpha=.3)
    axes[0].set_ylabel("part des instances")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(OUT / "e1_taux_par_n.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
