"""Analyse pré-spécifiée de E2 (protocole DM2 v1.0, §8.1, §8.7, §8.8, §20). Lit results/v2/e2/.

Unité statistique : l'instance (le groupe pour k > 1). Sorties : results/v2/e2/analysis/.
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
from experiments.stats_utils import (bootstrap_mean_ci, bootstrap_median_ci, clopper_pearson_upper, holm,  # noqa: E402
                                     sign_flip_test, wilson)

E2 = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "v2" / "e2"
OUT = E2 / "analysis"
KR = (3, 20, 150)          # seuils de Kass et Raftery (1995)
N_SAMPLE = 1000


def load():
    rows = []
    for f in sorted((E2 / "instances").glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    groups = []
    for f in sorted((E2 / "groups").glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                groups.append(json.loads(line))
    return rows, pd.DataFrame(groups)


def flat(rows):
    out = []
    for r in rows:
        d = {k: r[k] for k in ("cell", "block", "n", "density", "q", "rho", "profit_dist", "rep", "seed", "n_paths",
                               "n_arcs", "n_eff", "n_supported", "r_emp", "mean_path_nodes", "sampled",
                               "soundness_violations", "ows_expected_area", "ows_expected_diameter", "ows_median_area",
                               "oeps_acceptance", "myope_share_efficient", "ows_prob_sum")}
        for t in ("PE", "WS"):
            for k, v in r[f"I0_{t}"].items():
                d[f"I0_{t}_{k}"] = v
        for sc, vv in r["scenarios"].items():
            for kind in ("nec", "pos"):
                for k, v in vv[kind].items():
                    d[f"{sc}_{kind}_{k}"] = v
        for k, v in r["eff_dims"].items():
            d[f"effdim_{k}"] = v
        for k, v in r["oeps_choice_dims"].items():
            d[f"epsdim_{k}"] = v
        for k, v in r.get("auc_deltaW", {}).items():
            d[f"auc_{k}"] = v
        for sc, vv in (r.get("WS_uncertain") or {}).items():
            for kind, m in vv.items():
                for k, v in m.items():
                    d[f"WSunc_{sc}_{kind}_{k}"] = v
        out.append(d)
    return pd.DataFrame(out)


def lr(beta, alpha, k=None, m=None):
    """LR_i = β/α ; α = 0 exact ⇒ β = 0 ⇒ non informatif (NaN, compté à part) ; α̂ = 0 estimé ⇒ borne inférieure."""
    if alpha > 0:
        return beta / alpha, "exact" if k is None else "estimé"
    if k is not None and m:      # estimation Monte-Carlo, aucun succès observé
        return (beta / clopper_pearson_upper(0, m) if beta > 0 else float("nan")), "borne_inf"
    return float("nan"), "non_informatif"


def lr_summary(df, beta_col, alpha_col, k_col=None):
    vals, kinds = [], []
    for _, r in df.iterrows():
        v, kd = lr(r[beta_col], r[alpha_col], r[k_col] if k_col and not pd.isna(r.get(k_col)) else None,
                   N_SAMPLE if k_col and r.get("sampled") else None)
        vals.append(v)
        kinds.append(kd)
    v = np.array(vals, float)
    ok = ~np.isnan(v)
    res = dict(N=len(v), non_informatifs=int((np.array(kinds) == "non_informatif").sum()),
               bornes_inf=int((np.array(kinds) == "borne_inf").sum()),
               mediane=float(np.median(v[ok])) if ok.any() else None)
    for t in KR:
        k = int((v[ok] >= t).sum())
        res[f"part_ge_{t}"] = k / len(v)
        res[f"ic_ge_{t}"] = wilson(k, len(v))
    return res, v


def frac_logit(y, X, names):
    import statsmodels.api as sm
    Xc = sm.add_constant(np.column_stack(X), has_constant="add")
    try:
        fit = sm.GLM(np.asarray(y, float), Xc, family=sm.families.Binomial()).fit(cov_type="HC0")
    except Exception as e:  # noqa: BLE001 — données insuffisantes ou colinéaires : signalé, pas masqué
        nan = dict(coef=float("nan"), se=float("nan"), p=float("nan"), ic=[float("nan")] * 2, erreur=repr(e))
        return {nm: dict(nan) for nm in ["const"] + names}, None
    return {nm: dict(coef=float(fit.params[i]), se=float(fit.bse[i]), p=float(fit.pvalues[i]),
                     ic=[float(a) for a in fit.conf_int()[i]]) for i, nm in enumerate(["const"] + names)}, fit


def _vif(y, X):
    """Facteur d'inflation de la variance 1/(1 − R²) de y sur les autres covariables (§8.7 (ii))."""
    A = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in X])
    yy = np.asarray(y, float)
    res = yy - A @ np.linalg.lstsq(A, yy, rcond=None)[0]
    r2 = 1 - res.var() / yy.var()
    return float(1 / (1 - r2))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, G = load()
    df = flat(rows)
    df.to_csv(OUT / "instances_flat.csv", index=False)
    S = dict(N_instances=len(df), par_bloc=df.block.value_counts().to_dict(),
             violations_coherence=int(df.soundness_violations.sum()),
             somme_probas_OWS_ecart_max=float((df.ows_prob_sum - 1).abs().max()),
             instances_echantillonnees=int(df.sampled.sum()))
    M = df[df.block == "principal"].copy()
    L = df[df.block == "couches"].copy()
    Rb = df[df.block == "robustesse"].copy()
    for d in (M, L, Rb, df):
        d["logP"] = np.log(d.n_paths)

    # ---------------- taux de base (I0)
    base = df.groupby(["block", "n", "density", "q", "rho"], dropna=False).agg(
        N=("seed", "size"), chemins_median=("n_paths", "median"), efficaces_median=("n_eff", "median"),
        alpha_R1_PE=("I0_PE_aR1", "mean"), alpha_R2_PE=("I0_PE_aR2", "mean"),
        alpha_R1_WS=("I0_WS_aR1", "mean"), alpha_R2_WS=("I0_WS_aR2", "mean"),
        beta_MY_PE=("I0_PE_bMY", "mean"), beta_EPS_WS=("I0_WS_bEPS", "mean"), beta_MY_WS=("I0_WS_bMY", "mean"),
        sd_alpha_R1_PE=("I0_PE_aR1", "std"), longueur_moyenne_chemins=("mean_path_nodes", "mean")).reset_index()
    base.to_csv(OUT / "taux_de_base_par_cellule.csv", index=False)

    # ---------------- famille E2-A
    h2a, _ = frac_logit(M.I0_PE_aR1, [M.logP], ["logP"])
    h2a_adj, _ = frac_logit(M.I0_PE_aR1, [M.logP, M.n, M.density, M.rho], ["logP", "n", "densite", "rho"])
    h2a2, _ = frac_logit(L.I0_PE_aR1, [L.logP, L.rho], ["logP", "rho"])
    d = (M.I0_PE_aR1 - M.I0_PE_aR2).values
    p_h2b = sign_flip_test(d, n_perm=200_000, seed=5)
    fam = [("H2a", h2a["logP"]["p"]), ("H2a'", h2a2["logP"]["p"]), ("H2b", p_h2b)]
    adj = holm([p for _, p in fam])
    S["E2A"] = dict(
        H2a=dict(coef_logP=h2a["logP"], ajuste=h2a_adj, p_holm=adj[0],
                 OR_par_doublement_de_P=float(math.exp(h2a["logP"]["coef"] * math.log(2)))),
        H2a_prime=dict(coef_logP=h2a2["logP"], rho=h2a2["rho"], p_holm=adj[1], N=len(L),
                       plage_chemins=[int(L.n_paths.min()), int(L.n_paths.max())]),
        H2b=dict(diff_moyenne=float(d.mean()), ic=bootstrap_mean_ci(d, seed=3), p=p_h2b, p_holm=adj[2],
                 part_R1_sup_R2=float((d > 0).mean())),
        correlation_logP_n=float(np.corrcoef(M.logP, M.n)[0, 1]),
        VIF_logP=_vif(M.logP, [M.n, M.density, M.rho]), VIF_n=_vif(M.n, [M.logP, M.density, M.rho]))

    # ---------------- condition C-A : log|𝒫| tel que α_R1 prédit ≤ 0,05
    b0, b1 = h2a["const"]["coef"], h2a["logP"]["coef"]
    S["C_A_chemins_pour_alpha_005"] = float(math.exp((math.log(0.05 / 0.95) - b0) / b1)) if b1 < 0 else None
    h2aR2, _ = frac_logit(M.I0_PE_aR2, [M.logP], ["logP"])
    c0, c1 = h2aR2["const"]["coef"], h2aR2["logP"]["coef"]
    S["C_A_R2_chemins_pour_alpha_005"] = float(math.exp((math.log(0.05 / 0.95) - c0) / c1)) if c1 < 0 else None
    S["alpha_R2_regression"] = h2aR2["logP"]

    # ---------------- rapports de vraisemblance (I0)
    lrs = {}
    for t in ("PE", "WS"):
        for mname, bcol in (("OWS", f"I0_{t}_bOWS"), ("EPS", f"I0_{t}_bEPS"), ("MY", f"I0_{t}_bMY")):
            for nname in ("R1", "R2"):
                res, _ = lr_summary(df[df.block == "principal"], bcol, f"I0_{t}_a{nname}")
                lrs[f"T-{t}_{mname}_vs_{nname}"] = res
                g = df[df.block == "principal"]
                fail = (1 - g[bcol]) / (1 - g[f"I0_{t}_a{nname}"]).replace(0, np.nan)
                res["LR_echec_mediane"] = float(np.nanmedian(fail))   # (1 − β)/(1 − α), §8.7
    S["LR_I0_principal"] = lrs
    lr_cell = []
    for key, g in M.groupby(["n", "density"]):
        res, _ = lr_summary(g, "I0_PE_bOWS", "I0_PE_aR1")
        lr_cell.append(dict(n=key[0], densite=key[1], **{k: v for k, v in res.items() if not k.startswith("ic")}))
    pd.DataFrame(lr_cell).to_csv(OUT / "LR_TPE_OWS_R1_par_cellule.csv", index=False)

    # H2c : LR(O-WS contre M-MYOPE) pour T-PE = 1/β_MY (β_OWS = 1)
    # A5 : β_MY est estimé sur N_DRAWS = 1000 tirages ; β̂_MY = 0 ⇒ LR ≥ β_OWS / borne de Clopper–Pearson (§8.7),
    # au lieu d'exclure ces instances (ce qui biaisait la médiane vers le bas, donc en faveur de H2c).
    b_my = M.I0_PE_bMY.values
    cp = clopper_pearson_upper(0, 1000)
    lr_my = M.I0_PE_bOWS.values / np.where(b_my > 0, b_my, cp)
    lo, hi = bootstrap_median_ci(lr_my, conf=0.975, seed=9)
    old = M.I0_PE_bOWS.values[b_my > 0] / b_my[b_my > 0]
    S["H2c"] = dict(mediane=float(np.median(lr_my)), ic975=[lo, hi], retenue=bool(hi < 3),
                    beta_MY_moyen=float(M.I0_PE_bMY.mean()), instances_beta_MY_nul=int((b_my == 0).sum()),
                    borne_CP_utilisee=cp,
                    variante_sans_les_nuls_mediane=float(np.median(old)) if len(old) else None)
    # H2d : part des choix O-EPS non supportés
    rej = (1 - M.I0_WS_bEPS).values
    lo, hi = bootstrap_mean_ci(rej, conf=0.975, seed=10)
    S["H2d"] = dict(moyenne=float(rej.mean()), ic975=[lo, hi], retenue=bool(lo > 0.05),
                    toutes_instances=float((1 - df.I0_WS_bEPS).mean()))

    # ---------------- régions et identifiabilité
    dims = df[[c for c in df.columns if c.startswith("effdim_")]].sum()
    S["dimensions_regions_chemins_efficaces"] = {k.replace("effdim_", ""): int(v) for k, v in dims.items()}
    S["part_efficaces_supportes"] = float(df.n_supported.sum() / df.n_eff.sum())
    S["part_choix_OEPS_par_dimension"] = {k.replace("epsdim_", ""): float(df[k].mean()) for k in df.columns
                                          if k.startswith("epsdim_")}
    S["aire_attendue_OWS"] = dict(mediane=float(M.ows_expected_area.median()),
                                  par_n=M.groupby("n").ows_expected_area.median().to_dict(),
                                  remarque="dans le référentiel de chaque cellule (descriptif, §20.1)")
    S["diametre_attendu_OWS_median"] = float(M.ows_expected_diameter.median())

    # ---------------- incertitude (I1–I3) : verdicts et LR
    unc = []
    scen = sorted({c.split("_nec_")[0] for c in df.columns
                   if "_nec_aR1" in c and c.startswith(("I1_", "I2inf_", "I2b_", "I3_"))})
    for sc in scen:
        for blk, g in df.groupby("block"):
            if f"{sc}_nec_aR1" not in g or g[f"{sc}_nec_aR1"].isna().all():
                continue
            g = g.dropna(subset=[f"{sc}_nec_aR1"])
            r_nec, v_nec = lr_summary(g, f"{sc}_nec_bOWS", f"{sc}_nec_aR1", f"{sc}_nec_kR1")
            r_pos, _ = lr_summary(g, f"{sc}_pos_bOWS", f"{sc}_pos_aR1", f"{sc}_pos_kR1")
            unc.append(dict(scenario=sc, bloc=blk, N=len(g),
                            alpha_R1_pos=g[f"{sc}_pos_aR1"].mean(), alpha_R1_nec=g[f"{sc}_nec_aR1"].mean(),
                            alpha_R2_pos=g[f"{sc}_pos_aR2"].mean(), alpha_R2_nec=g[f"{sc}_nec_aR2"].mean(),
                            beta_OWS_nec=g[f"{sc}_nec_bOWS"].mean(), beta_OWS_pos=g[f"{sc}_pos_bOWS"].mean(),
                            beta_EPS_nec=g[f"{sc}_nec_bEPS"].mean(), beta_MY_nec=g[f"{sc}_nec_bMY"].mean(),
                            beta_MY_pos=g[f"{sc}_pos_bMY"].mean(),
                            LR_nec_mediane=r_nec["mediane"], LR_nec_part_ge3=r_nec["part_ge_3"],
                            LR_nec_non_informatifs=r_nec["non_informatifs"],
                            # A6 (sensibilité) : instance non informative (α = β = 0) comptée comme LR = 1
                            LR_nec_mediane_noninf_eq1=float(np.median(np.where(np.isnan(v_nec), 1.0, v_nec))),
                            LR_pos_mediane=r_pos["mediane"], LR_pos_part_ge3=r_pos["part_ge_3"]))
    U = pd.DataFrame(unc)
    U.to_csv(OUT / "incertitude_verdicts.csv", index=False)
    S["incertitude"] = U.round(4).to_dict(orient="records")

    # conditions C-B et C-C (bloc principal)
    Up = U[U.bloc == "principal"]
    ok_eps = [float(s.split("_e")[1]) for s in Up.scenario if s.startswith("I1_")
              and Up[Up.scenario == s].beta_OWS_nec.iloc[0] >= 0.8]
    S["C_B_epsilon_max_80pct_necessaire"] = max(ok_eps) if ok_eps else "aucun ε testé"
    ok_m = [float(s.split("_m")[1]) for s in Up.scenario if s.startswith("I2inf_")
            and (Up[Up.scenario == s].LR_nec_mediane.iloc[0] or 0) >= 3]
    S["C_C_m_max_LR_median_ge3"] = max(ok_m) if ok_m else "aucun m testé"
    ok_m1 = [float(s.split("_m")[1]) for s in Up.scenario if s.startswith("I2inf_")
             and Up[Up.scenario == s].LR_nec_mediane_noninf_eq1.iloc[0] >= 3]
    S["C_C_sensibilite_noninf_eq1"] = max(ok_m1) if ok_m1 else "aucun m testé"

    # ---------------- décisions multiples
    if len(G):
        Gm = G[G.block == "principal"]
        k1 = M.groupby("cell").ows_median_area.median()
        mult = Gm.groupby("k").agg(groupes=("group", "size"), aire_mediane=("area_median", "median"),
                                   diametre_median=("diameter_median", "median"), w_dedans=("w_inside", "mean"),
                                   beta_conjoint=("beta_joint_nec", "mean"), produit_betas=("beta_product_nec", "mean"),
                                   coherence_MY=("consistent_MY", "mean"), coherence_EPS=("consistent_EPS", "mean"),
                                   coherence_R1=("consistent_R1", "mean")).reset_index()
        mult.to_csv(OUT / "decisions_multiples.csv", index=False)
        S["decisions_multiples"] = mult.round(4).to_dict(orient="records")
        S["aire_mediane_k1"] = float(M.ows_median_area.median())
        ks = [1] + list(mult.k)
        areas = [S["aire_mediane_k1"]] + list(mult.aire_mediane)
        S["C_D_k_star_aire_le_10pct"] = next((k for k, a in zip(ks, areas) if a <= 0.10), "aucun k ≤ 8")
        diff = (Gm.beta_joint_nec - Gm.beta_product_nec).values
        S["dependance_conditionnelle"] = dict(diff_moyenne=float(diff.mean()), ic=bootstrap_mean_ci(diff, seed=4),
                                              p=sign_flip_test(diff, seed=4))
        S["w_dans_intersection_min"] = float(G.w_inside.min())

    # ---------------- ROC δ_W (secondaire)
    S["AUC_deltaW"] = {c.replace("auc_", ""): float(M[c].mean()) for c in M.columns if c.startswith("auc_")}

    # ---------------- T-WS sous incertitude (secondaire)
    S["TWS_incertitude"] = {c: float(df[c].mean()) for c in df.columns if c.startswith("WSunc_")}

    # ---------------- structure : bloc en couches et robustesse
    S["couches"] = L.groupby("q").agg(chemins=("n_paths", "median"), alpha_R1=("I0_PE_aR1", "mean"),
                                      alpha_R2=("I0_PE_aR2", "mean"), alpha_WS=("I0_WS_aR1", "mean"),
                                      beta_MY=("I0_PE_bMY", "mean")).round(4).reset_index().to_dict(orient="records")
    S["robustesse_exp_vs_unif"] = dict(
        exponentiel=Rb.groupby("rho").I0_PE_aR1.mean().round(4).to_dict(),
        uniforme_n12_d035=M[(M.n == 12) & (M.density == 0.35)].groupby("rho").I0_PE_aR1.mean().round(4).to_dict())
    S["effet_rho"] = M.groupby("rho")[["I0_PE_aR1", "I0_WS_aR1", "I0_PE_bMY", "I0_WS_bEPS"]].mean().round(4).to_dict()
    S["r_emp_vs_rho"] = M.groupby(["n", "rho"]).r_emp.agg(["mean", "std"]).round(3).reset_index().to_dict(orient="records")

    (OUT / "summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    _figures(df, M, L, U, G)
    print(json.dumps({k: S[k] for k in ("N_instances", "violations_coherence", "E2A")}, indent=1, default=float,
                     ensure_ascii=False)[:3000])


def _figures(df, M, L, U, G):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for nm, col, mk in (("R1 (uniforme sur les chemins)", "I0_PE_aR1", "o"), ("R2 (marche aléatoire)", "I0_PE_aR2", "^")):
        ax.scatter(M.n_paths, M[col], s=8, alpha=.35, marker=mk, label=nm)
    ax.scatter(L.n_paths, L.I0_PE_aR1, s=10, alpha=.5, marker="s", label="R1, graphes en couches (n fixe)")
    ax.set_xscale("log")
    ax.set_xlabel(r"nombre de chemins admissibles $|\mathcal{P}|$ (échelle log)")
    ax.set_ylabel("α : part des choix aléatoires Pareto-efficaces")
    ax.set_title("E2 — taux de faux positifs du test d'efficacité (I0)")
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(OUT / "e2_alpha_vs_chemins.png", dpi=150)
    plt.close(fig)

    Up = U[U.bloc == "principal"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, pref, lab in zip(axes, ("I1_e", "I2inf_m", "I3_k"), ("ε (erreur relative)", "m (part manquante, non bornée)", "κ (C borne basse)")):
        g = Up[Up.scenario.str.startswith(pref)].copy()
        g["x"] = g.scenario.str.replace(pref, "", regex=False).astype(float)
        g = g.sort_values("x")
        ax.plot(g.x, g.beta_OWS_nec, "o-", label="optimisateur O-WS jugé N")
        ax.plot(g.x, g.alpha_R1_nec, "s--", label="hasard R1 jugé N")
        ax.plot(g.x, g.alpha_R1_pos, "s:", label="hasard R1 jugé possible")
        ax.plot(g.x, g.beta_MY_nec, "^-", label="myope jugé N")
        ax.set_xlabel(lab)
        ax.grid(alpha=.3)
    axes[0].set_ylabel("part des chemins")
    axes[0].legend(fontsize=7)
    fig.suptitle("E2 — verdicts sous incertitude (bloc principal)")
    fig.tight_layout()
    fig.savefig(OUT / "e2_verdicts_incertitude.png", dpi=150)
    plt.close(fig)

    if len(G):
        Gm = G[G.block == "principal"]
        fig, ax = plt.subplots(figsize=(6, 4))
        ks = [1] + sorted(Gm.k.unique())
        vals = [M.ows_median_area.values] + [Gm[Gm.k == k].area_median.values for k in ks[1:]]
        ax.boxplot(vals, tick_labels=[str(k) for k in ks])
        ax.set_yscale("log")
        ax.set_xlabel("nombre de décisions observées k (même décideur, mêmes préférences)")
        ax.set_ylabel("aire de la région compatible (part du simplexe)")
        ax.set_title("E2 — identification des préférences")
        ax.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(OUT / "e2_aire_vs_k.png", dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    main()
