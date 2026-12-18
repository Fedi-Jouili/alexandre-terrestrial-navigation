"""Protocole expérimental reproductible (phase 08) — instances ABSTRAITES uniquement.

Usage :  python experiments/run_benchmark.py [--quick]
Sorties : Data/benchmarks/instances/*.json, results/benchmark_raw.csv, results/front_raw.csv,
          results/benchmark_config.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import platform
import sys
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.optimization.instance import generate  # noqa: E402
from src.optimization.scalar import Scalarization  # noqa: E402
from src.optimization.exact import solve_milp, exact_front_enumeration, epsilon_constraint_front  # noqa: E402
from src.optimization import heuristics as H  # noqa: E402
from src.optimization.pareto import hypervolume, to_min, nondominated_mask, spacing  # noqa: E402


def scales(inst):
    """Échelles de normalisation documentées : ΣP_i, ΣD_i, n·moyenne(C_ij)."""
    return (sum(inst.profit), sum(inst.difficulty), inst.n * float(np.mean(list(inst.arcs.values()))))


def scalarizations(inst):
    sp, sd, scc = scales(inst)
    shortest = inst.evaluate(H.initial_path(inst))[2]
    return {
        "somme_ponderee_egale": Scalarization(1, 1, 1, sp, sd, scc),
        "orienteering_budget": Scalarization(1, 0, 0, sp, sd, scc, c_max=2.0 * shortest),
    }


def run_single(cfg, out_inst_dir):
    rows = []
    for n, dens, corr, seed in itertools.product(cfg["sizes"], cfg["densities"], cfg["correlations"], cfg["seeds"]):
        inst = generate(n, dens, seed, correlation=corr)
        inst.to_json(out_inst_dir / f"{inst.name}_c{corr}.json")
        for sname, sc in scalarizations(inst).items():
            milp_status = {}

            def milp():
                path, _, st, _ = solve_milp(inst, sc, cfg["milp_time_limit"])
                milp_status["s"] = st
                return path
            methods = {
                "PLNE (HiGHS)": milp,
                "Glouton": lambda: H.greedy_insertion(inst, sc),
                "Recherche locale": lambda: H.local_search(inst, sc),
                "Recuit simulé": lambda: H.simulated_annealing(inst, sc, seed=seed, iters=cfg["sa_iters"]),
            }
            ref = None
            for mname, fn in methods.items():
                tracemalloc.start()
                t0 = time.perf_counter()
                path = fn()
                dt = time.perf_counter() - t0
                peak = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
                status = None
                if mname.startswith("PLNE"):
                    status = milp_status["s"]
                if path is None:
                    P = D = C = score = np.nan
                    feas = False
                else:
                    P, D, C = inst.evaluate(path)
                    feas = sc.feasible(P, D, C)
                    score = sc.score(P, D, C)
                if mname.startswith("PLNE"):
                    ref = (score, status)
                rows.append(dict(n=n, density=dens, correlation=corr, seed=seed, m=len(inst.arcs),
                                 scalarization=sname, method=mname, P=P, D=D, C=C, score=score,
                                 feasible=feas, time_s=dt, peak_mem_kb=peak / 1024,
                                 milp_status=status, ref_score=ref[0] if ref else np.nan,
                                 ref_optimal=(ref[1] == "Optimal") if ref else False))
            print(f"n={n} d={dens} corr={corr} seed={seed} {sname} ok", flush=True)
    return pd.DataFrame(rows)


def run_fronts(cfg, rng_seeds):
    """Qualité des fronts : exact (énumération) vs somme pondérée (PLNE) vs epsilon-contrainte (PLNE)
    vs somme pondérée heuristique (recherche locale). Hypervolume relatif au front exact."""
    rows, pts_rows = [], []
    w_grid = [w for w in itertools.product(np.linspace(0, 1, cfg["w_steps"]), repeat=3)
              if abs(sum(w) - 1) < 1e-9 and w[0] > 0]
    for n, seed in itertools.product(cfg["front_sizes"], rng_seeds):
        inst = generate(n, cfg["front_density"], seed, correlation=0.5)
        sp, sd, scc = scales(inst)
        t0 = time.perf_counter()
        exact, npaths = exact_front_enumeration(inst)
        t_exact = time.perf_counter() - t0
        E = np.array([v for _, v in exact])
        Emin = to_min(E)
        ref = Emin.max(0) + np.abs(Emin.max(0) - Emin.min(0)) * 0.1 + 1e-6
        # normalisation du HV par le front exact
        hv_exact = hypervolume(Emin, ref)
        fronts = {"Énumération exacte": (E, t_exact)}
        for label, solver in (("Somme pondérée (PLNE)", "milp"), ("Somme pondérée (recherche locale)", "ls")):
            t0 = time.perf_counter()
            sols = []
            for w in w_grid:
                sc = Scalarization(w[0], w[1], w[2], sp, sd, scc)
                p = solve_milp(inst, sc, cfg["milp_time_limit"])[0] if solver == "milp" else H.local_search(inst, sc)
                sols.append(inst.evaluate(p))
            fronts[label] = (np.array(sols), time.perf_counter() - t0)
        cs = np.linspace(E[:, 2].min(), E[:, 2].max(), cfg["eps_steps"])
        ds = np.linspace(E[:, 1].min(), E[:, 1].max(), cfg["eps_steps"])
        t0 = time.perf_counter()
        eps = epsilon_constraint_front(inst, cs, ds, sp, sd, scc, cfg["milp_time_limit"])
        fronts["Epsilon-contrainte (PLNE)"] = (np.array([v for _, v in eps]), time.perf_counter() - t0)
        exact_set = {tuple(np.round(v, 6)) for v in E}
        for label, (F, t) in fronts.items():
            Fm = to_min(F)
            nd = F[nondominated_mask(Fm)]
            found = {tuple(np.round(v, 6)) for v in nd}
            rows.append(dict(n=n, seed=seed, method=label, n_paths=npaths, exact_size=len(E),
                             n_points=len(nd), true_pareto_found=len(found & exact_set),
                             coverage=len(found & exact_set) / len(E),
                             hv_ratio=hypervolume(to_min(nd), ref) / hv_exact if hv_exact > 0 else np.nan,
                             spacing=spacing(to_min(nd)), time_s=t))
            for v in nd:
                pts_rows.append(dict(n=n, seed=seed, method=label, P=v[0], D=v[1], C=v[2]))
        print(f"front n={n} seed={seed}: |exact|={len(E)}", flush=True)
    return pd.DataFrame(rows), pd.DataFrame(pts_rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="configuration réduite (test)")
    args = ap.parse_args()
    cfg = dict(sizes=[10, 15, 20, 30, 40, 60], densities=[0.15, 0.3], correlations=[0.0, 0.7],
               seeds=list(range(5)), milp_time_limit=30, sa_iters=3000,
               front_sizes=[9, 11, 13], front_seeds=list(range(5)), front_density=0.35,
               w_steps=11, eps_steps=8)
    if args.quick:
        cfg.update(sizes=[10, 15], densities=[0.3], correlations=[0.0], seeds=[0, 1],
                   front_sizes=[9], front_seeds=[0], w_steps=5, eps_steps=4)
    cfg.update(python=platform.python_version(), machine=platform.platform(),
               started=time.strftime("%Y-%m-%dT%H:%M:%S"), nature="SYNTHETIC")
    res = ROOT / "results"
    inst_dir = ROOT / "Data" / "benchmarks" / "instances"
    res.mkdir(exist_ok=True)
    inst_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_quick" if args.quick else ""
    (res / f"benchmark_config{suffix}.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    run_single(cfg, inst_dir).to_csv(res / f"benchmark_raw{suffix}.csv", index=False)
    fr, pts = run_fronts(cfg, cfg["front_seeds"])
    fr.to_csv(res / f"front_quality_raw{suffix}.csv", index=False)
    pts.to_csv(res / f"front_points_raw{suffix}.csv", index=False)
    print("terminé")


if __name__ == "__main__":
    main()
