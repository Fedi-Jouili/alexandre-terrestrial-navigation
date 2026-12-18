"""E2 — testabilité de l'optimalité (protocole DM2 v1.0 gelé : experiments/PROTOCOL_v2.md). Instances ABSTRAITES.

Usage : python experiments/run_e2.py [--workers 10] [--cells clé1,clé2] [--replicates 30] [--out results/v2/e2]

Sorties (une ligne JSON par unité, écrite et vidée immédiatement) :
  <out>/instances/<cellule>.jsonl   une ligne par instance (α, β, verdicts, régions, …)
  <out>/groups/<cellule>.jsonl      une ligne par groupe de k décisions (k = 2, 4, 8)
  <out>/done/<cellule>.ok           marqueur de cellule terminée
  <out>/run_log.jsonl               journal (début/fin de cellule, durée, mémoire, erreurs)
Reprise : une cellule terminée est sautée ; dans une cellule partielle, les instances déjà écrites ne sont pas
recalculées (seules leurs données légères, nécessaires aux groupes, sont reconstruites).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.e2_design import REPLICATES, cells, confirm_seed, make_instance  # noqa: E402
from src.optimization import testability as T  # noqa: E402
from src.optimization.instance import empirical_rho  # noqa: E402

EPS = (0.05, 0.1, 0.2, 0.3, 0.5)
MISS = (0.25, 0.5, 0.75, 1.0)
KAPPA = (1.0, 1.25, 1.5, 2.0)
N_DRAWS = 1000          # tirages Monte-Carlo par instance pour O-EPS et M-MYOPE
SAMPLE_THRESHOLD = 5000  # au-delà : α sous I1–I3 estimé sur un échantillon
N_SAMPLE = 1000          # taille de l'échantillon par modèle nul
WS_UNC_MAX_PATHS = 5000  # T-WS sous incertitude (secondaire) : seulement si |𝒫| ≤ 5000
WS_UNC_EPS = (0.1, 0.3)
WS_UNC_SAMPLE = 100
AUC_SAMPLE = 300
GROUP_K = (2, 4, 8)
GROUP_DRAWS = 200
GROUP_EPS = 0.2          # T-PE-nec sous I1(0,2) pour les décisions multiples


def rng_for(*keys) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence([int(k) for k in keys]))


# ------------------------------------------------------------------------------------------------- boîtes
def scenario_boxes(ps: T.PathSet, profit_dist: str, rng: np.random.Generator) -> dict:
    inst = ps.inst
    P = np.array(inst.profit, float)
    D = np.array(inst.difficulty, float)
    C = np.array([inst.arcs[a] for a in ps.arcs], float)
    n, m = inst.n, len(C)
    vP, vD, vC = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n), rng.uniform(-1, 1, m)   # erreurs (communes aux ε)
    mid = np.array([i for i in range(n) if i not in (inst.source, inst.target)])
    perm = rng.permutation(mid)                                                     # ordre des manques (emboîté)
    z = rng.uniform(0, 1, m)                                                         # bornes basses de C (I3)
    boxes = {"I0": T.Box(P, P.copy(), D, D.copy(), C, C.copy())}
    for e in EPS:
        Ph, Dh, Ch = P * (1 + e * vP), D * (1 + e * vD), C * (1 + e * vC)
        boxes[f"I1_e{e}"] = T.Box(Ph / (1 + e), Ph / (1 - e), Dh / (1 + e), Dh / (1 - e), Ch / (1 + e), Ch / (1 - e))
    for mm in MISS:
        miss = np.zeros(n, bool)
        miss[perm[:math.ceil(mm * len(mid))]] = True
        M = T.unbounded_M(P[~miss].sum() + D[~miss].sum() + C.sum())
        boxes[f"I2inf_m{mm}"] = T.Box(np.where(miss, 0, P), np.where(miss, M, P), np.where(miss, 0, D),
                                      np.where(miss, M, D), C, C.copy())
        if profit_dist == "uniform":   # domaine [1, 10] défini seulement pour la loi uniforme
            boxes[f"I2b_m{mm}"] = T.Box(np.where(miss, 1, P), np.where(miss, 10, P), np.where(miss, 1, D),
                                        np.where(miss, 10, D), C, C.copy())
    for k in KAPPA:
        L = C / (1 + (k - 1) * z)
        top = np.zeros(n)
        top[mid] = 1000.0     # P, D totalement inconnus : tout M > 0 donne les mêmes verdicts (Cor. 4)
        boxes[f"I3_k{k}"] = T.Box(np.zeros(n), top, np.zeros(n), top.copy(), L, k * L)
    return boxes


# ------------------------------------------------------------------------------------------------- instance
def light_data(cell, rep, r):
    seed = confirm_seed(cell, rep)
    inst = make_instance(cell, seed)
    ps = T.enumerate_paths_r2(inst)
    F = ps.true_objectives()
    emask = T.efficient_mask(F)
    eff = np.flatnonzero(emask)
    Ge = T.gains(F[eff], r)
    rank_e = T.lex_rank([ps.paths[i] for i in eff])   # départage O-WS entre jumeaux (§8.3, amendement A7)
    return dict(seed=seed, inst=inst, ps=ps, F=F, emask=emask, eff=eff, Ge=Ge, rank_e=rank_e)


def process_instance(cell, rep, r):
    t0 = time.perf_counter()
    L = light_data(cell, rep, r)
    inst, ps, F, emask, eff, Ge = L["inst"], L["ps"], L["F"], L["emask"], L["eff"], L["Ge"]
    seed = L["seed"]
    rng = rng_for(seed, 7)
    nP = ps.size
    row = dict(cell=cell["key"], block=cell["block"], n=inst.n, density=cell.get("density"), q=cell.get("q"),
               rho=cell["rho"], profit_dist=cell["profit_dist"], rep=rep, seed=seed, n_paths=nP,
               n_arcs=len(ps.arcs), n_eff=len(eff), r_emp=empirical_rho(inst),
               mean_path_nodes=float(np.mean([len(p) - 2 for p in ps.paths])),
               r_cell=list(map(float, r)))

    # --- O-WS : probabilités exactes, régions des chemins efficaces
    probs, polys, dims = T.ows_choice_probabilities(Ge, eff, L["rank_e"])
    supp = np.array([T.is_supported(np.delete(Ge, k, axis=0), Ge[k]) for k in range(len(eff))])
    diam = np.array([T.diameter(p) for p in polys])
    row.update(n_supported=int(supp.sum()), ows_prob_sum=float(probs.sum()),
               eff_dims={d: dims.count(d) for d in ("vide", "point", "segment", "surface")},
               ows_expected_area=float((probs ** 2).sum()), ows_expected_diameter=float((probs * diam).sum()),
               ows_median_area=float(_weighted_median(probs, probs)) if probs.sum() > 0 else None)
    ows_dist = {int(eff[k]): float(probs[k]) for k in range(len(eff)) if probs[k] > 0}

    # --- O-EPS (Monte-Carlo) ; acceptation des budgets
    Fe = F[eff]
    eps_dist, tries = {}, 0
    for _ in range(N_DRAWS):
        while True:
            tries += 1
            c = T.oeps_choose(Fe, eff, *rng.random(2))
            if c is not None:
                break
        eps_dist[c] = eps_dist.get(c, 0) + 1 / N_DRAWS
    row["oeps_acceptance"] = N_DRAWS / tries
    pos_in_eff = {int(e): k for k, e in enumerate(eff)}
    row["oeps_choice_dims"] = {d: float(sum(w for c, w in eps_dist.items() if dims[pos_in_eff[c]] == d))
                               for d in ("vide", "point", "segment", "surface")}

    # --- M-MYOPE (Monte-Carlo)
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    kc: dict = {}
    my_dist = {}
    for w in rng.dirichlet((1, 1, 1), N_DRAWS):
        k = ps.index[T.myopic_path(inst, w, r, succ, kc)]
        my_dist[k] = my_dist.get(k, 0) + 1 / N_DRAWS
    row["myope_share_efficient"] = float(sum(v for k, v in my_dist.items() if emask[k]))

    # --- ensembles à évaluer
    sampled = nP > SAMPLE_THRESHOLD
    if sampled:
        r1_idx = rng.integers(0, nP, N_SAMPLE)
        r2_idx = rng.choice(nP, N_SAMPLE, p=ps.pi_r2 / ps.pi_r2.sum())
        need = set(r1_idx.tolist()) | set(r2_idx.tolist())
    else:
        need = set(range(nP))
    need |= set(eff.tolist()) | set(my_dist)
    need = sorted(need)
    row["sampled"] = sampled

    # --- I0 : T-PE et T-WS, toujours exacts (tous les chemins)
    pe = {i: bool(emask[i]) for i in range(nP)}
    sup_full = dict.fromkeys(range(nP), False)
    for k, e in enumerate(eff):
        sup_full[int(e)] = bool(supp[k])
    row["I0_PE"] = _exact_rates(ps, pe, ows_dist, eps_dist, my_dist)
    row["I0_WS"] = _exact_rates(ps, sup_full, ows_dist, eps_dist, my_dist)

    # --- scénarios d'incertitude : verdicts N / P / D
    boxes = scenario_boxes(ps, cell["profit_dist"], rng_for(seed, 11))
    soundness_viol = 0
    scen = {}
    nec_g = {}
    for name, box in boxes.items():
        if name == "I0":
            continue
        ev = T.BoxEvaluator(ps, box)
        verd = {i: ev.verdict(i) for i in need}
        for i in need:  # la vérité est dans la boîte : N ⇒ efficace, D ⇒ dominé (Cor. 1, contrôle interne)
            soundness_viol += int((verd[i] == "N" and not emask[i]) or (verd[i] == "D" and emask[i]))
        nec = {i: verd[i] == "N" for i in need}
        pos = {i: verd[i] != "D" for i in need}
        scen[name] = dict(nec=_rates_subset(ps, nec, sampled, r1_idx if sampled else None,
                                            r2_idx if sampled else None, ows_dist, eps_dist, my_dist),
                          pos=_rates_subset(ps, pos, sampled, r1_idx if sampled else None,
                                            r2_idx if sampled else None, ows_dist, eps_dist, my_dist))
        if name == f"I1_e{GROUP_EPS}":
            nec_g = {int(e): bool(nec[int(e)]) for e in eff}
    row["scenarios"] = scen
    row["soundness_violations"] = soundness_viol

    # --- T-WS sous incertitude (secondaire ; |𝒫| ≤ 5000)
    if nP <= WS_UNC_MAX_PATHS:
        ws = {}
        sub_r1 = rng.integers(0, nP, WS_UNC_SAMPLE)
        sub_r2 = rng.choice(nP, WS_UNC_SAMPLE, p=ps.pi_r2 / ps.pi_r2.sum())
        tgt = sorted(set(sub_r1.tolist()) | set(sub_r2.tolist()) | set(ows_dist) | set(eps_dist))
        for e in WS_UNC_EPS:
            ev = T.BoxEvaluator(ps, boxes[f"I1_e{e}"])
            res = {}
            for i in tgt:
                out = []
                for fav in (True, False):
                    Fs = ev.scenario(i, fav)
                    Gs = T.gains(Fs[T.efficient_mask(Fs)], r)
                    out.append(T.is_supported(Gs, T.gains(Fs[i:i + 1], r)[0]))
                res[i] = out
            ws[f"I1_e{e}"] = {lab: dict(aR1=float(np.mean([res[i][j] for i in sub_r1])),
                                        aR2=float(np.mean([res[i][j] for i in sub_r2])),
                                        bOWS=float(sum(p * res[k][j] for k, p in ows_dist.items())),
                                        bEPS=float(sum(p * res[k][j] for k, p in eps_dist.items())))
                              for j, lab in ((0, "pos"), (1, "nec"))}
        row["WS_uncertain"] = ws

    # --- δ_W et aires sous la courbe ROC (secondaire)
    def dW(i):
        if emask[i]:
            k = pos_in_eff[i]
            return T.delta_w(np.delete(Ge, k, axis=0), Ge[k])
        return T.delta_w(Ge, T.gains(F[i:i + 1], r)[0])
    s1 = rng.integers(0, nP, AUC_SAMPLE)
    s2 = rng.choice(nP, AUC_SAMPLE, p=ps.pi_r2 / ps.pi_r2.sum())
    cache_d = {}
    for i in set(s1.tolist()) | set(s2.tolist()) | set(eps_dist) | set(my_dist) | set(ows_dist):
        cache_d[i] = dW(i)
    auc = {}
    for mname, dist in (("OWS", ows_dist), ("EPS", eps_dist), ("MY", my_dist)):
        for nname, smp in (("R1", s1), ("R2", s2)):
            auc[f"{mname}_vs_{nname}"] = _auc([cache_d[i] for i in smp], dist, cache_d)
    row["auc_deltaW"] = auc
    row["seconds"] = time.perf_counter() - t0
    group_data = dict(seed=seed, inst=inst, ps_index=ps.index, F=F, eff=eff, Ge=Ge, rank_e=L["rank_e"], emask=emask,
                      nec=nec_g, beta_nec=float(sum(p * nec_g.get(k, False) for k, p in ows_dist.items())),
                      nP=nP)
    return row, group_data


def _exact_rates(ps, pass_vec, ows_dist, eps_dist, my_dist):
    v = np.array([pass_vec[i] for i in range(ps.size)], float)
    return dict(aR1=float(v.mean()), aR2=float((ps.pi_r2 * v).sum()),
                bOWS=float(sum(p * pass_vec[k] for k, p in ows_dist.items())),
                bEPS=float(sum(p * pass_vec[k] for k, p in eps_dist.items())),
                bMY=float(sum(p * pass_vec[k] for k, p in my_dist.items())))


def _rates_subset(ps, pv, sampled, r1_idx, r2_idx, ows_dist, eps_dist, my_dist):
    if sampled:
        a1 = float(np.mean([pv[i] for i in r1_idx]))
        a2 = float(np.mean([pv[i] for i in r2_idx]))
        k1, k2 = int(sum(pv[i] for i in r1_idx)), int(sum(pv[i] for i in r2_idx))
    else:
        v = np.array([pv[i] for i in range(ps.size)], float)
        a1, a2, k1, k2 = float(v.mean()), float((ps.pi_r2 * v).sum()), None, None
    return dict(aR1=a1, aR2=a2, kR1=k1, kR2=k2,
                bOWS=float(sum(p * pv[k] for k, p in ows_dist.items())),
                bEPS=float(sum(p * pv[k] for k, p in eps_dist.items())),
                bMY=float(sum(p * pv[k] for k, p in my_dist.items())))


def _weighted_median(x, w):
    o = np.argsort(x)
    c = np.cumsum(np.asarray(w)[o])
    return np.asarray(x)[o][np.searchsorted(c, c[-1] / 2)]


def _auc(null_scores, model_dist, cache):
    """AUC = P(δ_nul > δ_modèle) + ½ P(égalité) ; un δ plus grand signale un choix moins optimisateur."""
    ns = np.array(null_scores)
    tot = 0.0
    for k, p in model_dist.items():
        d = cache[k]
        tot += p * (np.mean(ns > d + 1e-12) + 0.5 * np.mean(np.abs(ns - d) <= 1e-12))
    return float(tot)


# ------------------------------------------------------------------------------------------------- groupes
def process_groups(cell, data, r):
    rows = []
    reps = sorted(data)
    for k in GROUP_K:
        for g in range(len(reps) // k):
            members = [data[reps[g * k + j]] for j in range(k)]
            rng = rng_for(members[0]["seed"], k, 99)
            areas, diams, dims, contains, joint, cons_my, cons_eps, cons_r1 = [], [], [], [], [], [], [], []
            for _ in range(GROUP_DRAWS):
                w = rng.dirichlet((1, 1, 1))
                ch = [T.ows_choose(m["Ge"], m["eff"], w, m["rank_e"]) for m in members]
                poly = list(T.TRI)
                for m, c in zip(members, ch):
                    gp = T.gains(m["F"][c:c + 1], r)[0]
                    poly = T.region(m["Ge"], gp, poly)
                    if not poly:
                        break
                areas.append(T.area_rel(poly))
                diams.append(T.diameter(poly))
                dims.append(T.dimension(poly))
                contains.append(T.inside(poly, (w[1], w[2]), tol=1e-7) if poly else False)
                joint.append(all(m["nec"].get(c, False) for m, c in zip(members, ch)))
                # cohérence avec une somme pondérée commune (w > 0) pour les autres décideurs
                my = [m["ps_index"][T.myopic_path(m["inst"], w, r)] for m in members]
                cons_my.append(_joint_supported(members, my, r))
                u = rng.random(2)
                ep = [T.oeps_choose(m["F"][m["eff"]], m["eff"], *u) for m in members]
                cons_eps.append(None if any(e is None for e in ep) else _joint_supported(members, ep, r))
                r1 = [int(rng.integers(0, m["nP"])) for m in members]
                cons_r1.append(_joint_supported(members, r1, r))
            ce = [c for c in cons_eps if c is not None]
            rows.append(dict(cell=cell["key"], block=cell["block"], k=k, group=g, reps=[reps[g * k + j] for j in range(k)],
                             area_median=float(np.median(areas)), area_mean=float(np.mean(areas)),
                             diameter_median=float(np.median(diams)),
                             dims={d: dims.count(d) / GROUP_DRAWS for d in ("vide", "point", "segment", "surface")},
                             w_inside=float(np.mean(contains)),
                             beta_joint_nec=float(np.mean(joint)),
                             beta_product_nec=float(np.prod([m["beta_nec"] for m in members])),
                             consistent_OWS=1.0, consistent_MY=float(np.mean(cons_my)),
                             consistent_EPS=float(np.mean(ce)) if ce else None,
                             consistent_R1=float(np.mean(cons_r1))))
    return rows


def _joint_supported(members, choices, r) -> bool:
    rows = []
    for m, c in zip(members, choices):
        gp = T.gains(m["F"][c:c + 1], r)[0]
        rows.append(gp[None, :] - m["Ge"])
    return _margin(np.vstack(rows)) > T.TOL


def _margin(Dm):
    from scipy.optimize import linprog
    A_ub = np.vstack([np.column_stack([-Dm, np.zeros(len(Dm))]), np.column_stack([-np.eye(3), np.ones(3)])])
    res = linprog(c=[0, 0, 0, -1], A_ub=A_ub, b_ub=np.zeros(len(A_ub)), A_eq=[[1, 1, 1, 0]], b_eq=[1],
                  bounds=[(0, 1)] * 3 + [(-1, 1)], method="highs")
    return float(-res.fun) if res.status == 0 else -1.0


# ------------------------------------------------------------------------------------------------- cellule
def run_cell(args):
    cell, out, rcell, nrep, pilot = args
    if pilot:
        import experiments.e2_design as E
        E.PILOT_MODE = True
    out = Path(out)
    key = cell["key"]
    r = np.array(rcell[key], float)
    inst_file, grp_file = out / "instances" / f"{key}.jsonl", out / "groups" / f"{key}.jsonl"
    done_file = out / "done" / f"{key}.ok"
    if done_file.exists():
        return key, "déjà terminée"
    t0 = time.time()
    _log(out, dict(event="cell_start", cell=key, pid=os.getpid()))
    done_reps = set()
    if inst_file.exists():
        for line in inst_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done_reps.add(json.loads(line)["rep"])
    data = {}
    try:
        with inst_file.open("a", encoding="utf-8") as fh:
            for rep in range(nrep):
                if rep in done_reps:
                    L = light_data(cell, rep, r)
                    ev = T.BoxEvaluator(L["ps"], scenario_boxes(L["ps"], cell["profit_dist"],
                                                                rng_for(L["seed"], 11))[f"I1_e{GROUP_EPS}"])
                    nec = {int(e): ev.verdict(int(e)) == "N" for e in L["eff"]}
                    probs, _, _ = T.ows_choice_probabilities(L["Ge"], L["eff"], L["rank_e"])
                    data[rep] = dict(seed=L["seed"], inst=L["inst"], ps_index=L["ps"].index, F=L["F"], eff=L["eff"],
                                     Ge=L["Ge"], rank_e=L["rank_e"], emask=L["emask"], nec=nec, nP=L["ps"].size,
                                     beta_nec=float(sum(p * nec[int(e)] for e, p in zip(L["eff"], probs))))
                    continue
                row, gd = process_instance(cell, rep, r)
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                data[rep] = gd
        grp_file.write_text("".join(json.dumps(g, ensure_ascii=False) + "\n" for g in process_groups(cell, data, r)),
                            encoding="utf-8")
        done_file.write_text(time.strftime("%Y-%m-%dT%H:%M:%S"), encoding="utf-8")
        _log(out, dict(event="cell_end", cell=key, seconds=round(time.time() - t0, 1), rss_mb=_rss_mb()))
        return key, "ok"
    except Exception as e:  # noqa: BLE001 — journalisé, la cellule reste reprenable
        _log(out, dict(event="cell_error", cell=key, error=repr(e), tb=traceback.format_exc()[-2000:]))
        return key, f"erreur : {e!r}"


def _rss_mb():
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / 2 ** 20, 1)
    except Exception:  # noqa: BLE001
        return None


def _log(out, d):
    d["time"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with (Path(out) / "run_log.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(d, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--cells", default="")
    ap.add_argument("--replicates", type=int, default=REPLICATES)
    ap.add_argument("--out", default=str(ROOT / "results" / "v2" / "e2"))
    ap.add_argument("--pilot", action="store_true", help="graines pilote 900+ (essais d'implémentation)")
    a = ap.parse_args()
    if a.pilot:
        import experiments.e2_design as E
        E.PILOT_MODE = True
    out = Path(a.out)
    for sub in ("instances", "groups", "done"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    rcell = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]
    todo = [c for c in cells() if not a.cells or c["key"] in a.cells.split(",")]
    # cellules lourdes d'abord (meilleur équilibrage)
    todo.sort(key=lambda c: -(c.get("n", 0) * (c.get("density") or 0.3)))
    cfg = dict(protocol="DM2 v1.0", pilot=a.pilot, replicates=a.replicates, EPS=EPS, MISS=MISS, KAPPA=KAPPA, N_DRAWS=N_DRAWS,
               SAMPLE_THRESHOLD=SAMPLE_THRESHOLD, N_SAMPLE=N_SAMPLE, WS_UNC_MAX_PATHS=WS_UNC_MAX_PATHS,
               WS_UNC_EPS=WS_UNC_EPS, WS_UNC_SAMPLE=WS_UNC_SAMPLE, AUC_SAMPLE=AUC_SAMPLE, GROUP_K=GROUP_K,
               GROUP_DRAWS=GROUP_DRAWS, GROUP_EPS=GROUP_EPS, cells=[c["key"] for c in todo],
               python=sys.version.split()[0], platform=platform.platform(), cpu=os.cpu_count(),
               code_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                            ("src/optimization/testability.py", "src/optimization/instance.py",
                             "experiments/run_e2.py", "experiments/e2_design.py",
                             "experiments/normalisation_rcell.json")})
    (out / f"config_{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False),
                                                                     encoding="utf-8")
    jobs = [(c, str(out), rcell, a.replicates, a.pilot) for c in todo]
    if a.workers <= 1:
        for j in jobs:
            print(*run_cell(j), flush=True)
    else:
        with Pool(a.workers) as pool:
            for key, status in pool.imap_unordered(run_cell, jobs):
                print(key, status, flush=True)


if __name__ == "__main__":
    main()
