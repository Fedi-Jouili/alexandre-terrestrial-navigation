"""E1 — comparaison d'algorithmes sur OP-C et OP-CD (protocole DM2 v1.0 gelé, §7). Instances ABSTRAITES.

Usage : python experiments/run_e1.py [--out results/v2/e1] [--limit K] [--pilot]

- exécution SÉQUENTIELLE dans un seul processus, HiGHS à un fil (threads=1), limite de 60 s, sans terme de
  départage ; passage de chauffe non chronométré avant la campagne ;
- heuristiques aux paramètres v1 figés (recuit : 3000 itérations, T0 = 0,5, α = 0,998), score = P/ΣP ;
- recuit : 10 graines par (instance, problème) : graine = 100·graine_instance + r ;
- sortie : une ligne JSON par instance (deux problèmes), écrite et vidée immédiatement ; reprise par graine.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import platform
import sys
import time
from pathlib import Path

import pulp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.optimization import heuristics as H  # noqa: E402
from src.optimization.exact import build_milp  # noqa: E402
from src.optimization.instance import empirical_rho, generate_v2  # noqa: E402
from src.optimization.scalar import Scalarization  # noqa: E402

SIZES = (10, 15, 20, 30, 40, 60)
DENS = (0.15, 0.3)
RHOS = (0.0, 0.5, 0.9)
BETAS = (0.5, 1.0)
REPS = 10
SA_RUNS = 10
SA = dict(iters=3000, t0=0.5, alpha=0.998)
TIME_LIMIT = 60
SEED_BASE = 1_000_000


def design(pilot=False):
    """Plan factoriel complet (720) puis bloc de robustesse exponentiel n = 20 (120), dans un ordre documenté."""
    rows = []
    for n, d, rho, beta, rep in itertools.product(SIZES, DENS, RHOS, BETAS, range(REPS)):
        rows.append(dict(block="principal", n=n, density=d, rho=rho, beta=beta, rep=rep, profit_dist="uniform"))
    for d, rho, beta, rep in itertools.product(DENS, RHOS, BETAS, range(REPS)):
        rows.append(dict(block="robustesse", n=20, density=d, rho=rho, beta=beta, rep=rep, profit_dist="exponential"))
    for k, r in enumerate(rows):
        r["seed"] = (900 + k) if pilot else SEED_BASE + k
    return rows


def milp(inst, sc):
    t0, c0 = time.perf_counter(), time.process_time()
    m, x, _ = build_milp(inst, sc, tie_break=0.0)
    t_build = time.perf_counter() - t0
    t1, c1 = time.perf_counter(), time.process_time()
    res = m.solve(pulp.HiGHS(msg=False, timeLimit=TIME_LIMIT, gapRel=1e-9, gapAbs=1e-9, threads=1))
    t_solve, cpu = time.perf_counter() - t1, time.process_time() - c0
    st = res.status.name
    if not res.has_solution or st == "Infeasible":
        return None, st, t_build, t_solve, cpu
    nxt = {a[0]: a[1] for a, v in x.items() if (v.value() or 0) > 0.5}
    path = [inst.source]
    while path[-1] != inst.target and path[-1] in nxt and len(path) <= inst.n:
        path.append(nxt[path[-1]])
    return path, st, t_build, t_solve, cpu


def timed(fn):
    t0, c0 = time.perf_counter(), time.process_time()
    p = fn()
    return p, time.perf_counter() - t0, time.process_time() - c0


def run_problem(inst, sc, seed):
    path, st, tb, ts, cpu = milp(inst, sc)
    out = dict(milp=dict(status=st, t_build=tb, t_solve=ts, cpu=cpu))
    if path is None:
        return out, None
    Pstar, Dstar, Cstar = inst.evaluate(path)
    out["milp"].update(P=Pstar, D=Dstar, C=Cstar, nodes=len(path) - 2, path=path)
    runs = []

    def rec(method, r, p, t, c):
        P, D, C = inst.evaluate(p)
        feas = sc.feasible(P, D, C)
        runs.append(dict(method=method, run=r, P=P, D=D, C=C, feasible=feas, time=t, cpu=c,
                         success=bool(feas and P >= Pstar - 1e-6 * max(1.0, Pstar)), nodes=len(p) - 2))
    p, t, c = timed(lambda: H.greedy_insertion(inst, sc))
    rec("glouton", 0, p, t, c)
    p, t, c = timed(lambda: H.local_search(inst, sc))
    rec("recherche_locale", 0, p, t, c)
    for r in range(SA_RUNS):
        p, t, c = timed(lambda: H.simulated_annealing(inst, sc, seed=100 * seed + r, **SA))
        rec("recuit", r, p, t, c)
    out["runs"] = runs
    return out, path


def process(spec):
    inst = generate_v2(spec["n"], spec["density"], spec["seed"], spec["rho"], spec["profit_dist"])
    sp = H.initial_path(inst)
    Psp, Dsp, Csp = inst.evaluate(sp)
    sP = sum(inst.profit)
    row = dict(spec, n_arcs=len(inst.arcs), r_emp=empirical_rho(inst), sp_P=Psp, sp_D=Dsp, sp_C=Csp,
               sp_nodes=len(sp) - 2)
    B_C = (1 + spec["beta"]) * Csp
    opc, pc = run_problem(inst, Scalarization(1, 0, 0, sP, 1, 1, c_max=B_C), spec["seed"])
    opc["B_C"] = B_C
    if pc is not None:
        opc["trivial"] = bool(abs(opc["milp"]["P"] - Psp) <= 1e-9)
    row["OP-C"] = opc
    if pc is not None and opc["milp"]["status"] == "Optimal":
        Dstar = opc["milp"]["D"]
        B_D = 0.5 * (Dsp + Dstar)            # règle du milieu (DM2.4)
        opcd, pcd = run_problem(inst, Scalarization(1, 0, 0, sP, 1, 1, c_max=B_C, d_max=B_D), spec["seed"])
        opcd.update(B_D=B_D, D_active=bool(Dstar > Dsp + 1e-9), sp_feasible=bool(Dsp <= B_D + 1e-9))
        if pcd is not None:
            opcd["trivial"] = bool(abs(opcd["milp"]["P"] - Psp) <= 1e-9)
        row["OP-CD"] = opcd
    else:
        row["OP-CD"] = dict(skipped="OP-C non prouvé optimal : B_D indéfini")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "v2" / "e1"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res_file = out / ("e1_pilot.jsonl" if a.pilot else "e1_raw.jsonl")
    done = set()
    if res_file.exists():
        done = {json.loads(l)["seed"] for l in res_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    specs = design(a.pilot)
    if a.limit:
        specs = specs[:a.limit]
    cfg = dict(protocol="DM2 v1.0", pilot=a.pilot, sizes=SIZES, densities=DENS, rhos=RHOS, betas=BETAS, reps=REPS,
               sa_runs=SA_RUNS, sa=SA, time_limit=TIME_LIMIT, threads=1, tie_break=0.0, B_D="(D(pcc)+D*)/2",
               python=sys.version.split()[0], pulp=pulp.__version__, platform=platform.platform(),
               processor=platform.processor(), cpu=os.cpu_count(),
               code_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                            ("src/optimization/heuristics.py", "src/optimization/exact.py",
                             "src/optimization/instance.py", "src/optimization/scalar.py", "experiments/run_e1.py")})
    (out / f"config_{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    # chauffe non chronométrée (imports, caches)
    w = generate_v2(15, 0.3, 899, 0.5)
    run_problem(w, Scalarization(1, 0, 0, sum(w.profit), 1, 1, c_max=1.5 * w.evaluate(H.initial_path(w))[2]), 899)
    t0 = time.time()
    with res_file.open("a", encoding="utf-8") as fh, (out / "run_log.txt").open("a", encoding="utf-8") as log:
        for k, spec in enumerate(specs):
            if spec["seed"] in done:
                continue
            try:
                row = process(spec)
            except Exception as e:  # noqa: BLE001 — une seule relance, puis consignation
                log.write(f"{time.strftime('%H:%M:%S')} erreur seed={spec['seed']} : {e!r} ; relance\n")
                try:
                    row = process(spec)
                except Exception as e2:  # noqa: BLE001
                    row = dict(spec, error=repr(e2))
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if k % 20 == 0:
                log.write(f"{time.strftime('%H:%M:%S')} {k + 1}/{len(specs)} écoulé {time.time() - t0:.0f} s\n")
                log.flush()
    print("terminé :", res_file)


if __name__ == "__main__":
    main()
