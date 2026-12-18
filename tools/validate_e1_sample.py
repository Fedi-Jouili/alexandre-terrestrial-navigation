"""Validation indépendante d'un échantillon d'E1 (protocole DM2 v1.0, étape 9 de la validation définitive).

Échantillon déclaré AVANT lecture des résultats : 7 instances par taille n du bloc principal + 6 du bloc de
robustesse, tirées par numpy.default_rng(20261211) (48 instances sur 840, 5,7 %).

Pour chaque instance, dans un processus neuf :
  1. regénération de l'instance et recalcul complet (PLNE + heuristiques) avec le code d'E1 ;
     comparaison à results/v2/e1/e1_raw.jsonl : P*, valeurs (P, D, C) de chaque heuristique, succès, trivialité,
     budgets B_C et B_D (tolérance 1e-9 relative) ;
  2. vérification de l'optimum P* par ÉNUMÉRATION EXHAUSTIVE des chemins élémentaires s–t (parcours en
     profondeur écrit ici, indépendant de la PLNE et du module testability), quand le nombre de chemins reste
     inférieur à 300 000 ;
  3. chronométrage : les temps recalculés sont consignés ; l'option --tag permet de rejouer l'échantillon
     machine au repos pour mesurer l'effet de la concurrence avec E2 (§20.9 du protocole).

Usage : python tools/validate_e1_sample.py [--tag concurrent|repos]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.run_e1 import SIZES, design, process  # noqa: E402
from src.optimization.instance import generate_v2  # noqa: E402
from src.optimization import heuristics as H  # noqa: E402

RAW = ROOT / "results" / "v2" / "e1" / "e1_raw.jsonl"
OUT = ROOT / "results" / "v2" / "validation"
BF_LIMIT = 300_000


def sample_specs():
    rng = np.random.default_rng(20261211)
    specs = design(False)
    chosen = []
    for n in SIZES:
        pool = [s for s in specs if s["block"] == "principal" and s["n"] == n]
        chosen += [pool[i] for i in sorted(rng.choice(len(pool), 7, replace=False))]
    pool = [s for s in specs if s["block"] == "robustesse"]
    chosen += [pool[i] for i in sorted(rng.choice(len(pool), 6, replace=False))]
    return chosen


def brute_force(inst, B_C, B_D):
    """Max P sur les chemins élémentaires s–t sous C ≤ B_C (et D ≤ B_D) — énumération indépendante."""
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    s, t = inst.source, inst.target
    best_c, best_cd, count = -np.inf, -np.inf, 0
    stack = [(s, (s,), frozenset([s]))]
    while stack:
        u, path, seen = stack.pop()
        if u == t:
            count += 1
            if count > BF_LIMIT:
                return None
            P, D, C = inst.evaluate(list(path))
            if C <= B_C + 1e-9:
                best_c = max(best_c, P)
                if B_D is not None and D <= B_D + 1e-9:
                    best_cd = max(best_cd, P)
            continue
        for v in succ.get(u, []):
            if v not in seen:
                stack.append((v, path + (v,), seen | {v}))
    return dict(n_paths=count, P_opc=best_c, P_opcd=best_cd)


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="concurrent")
    ap.add_argument("--no-bf", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    ref = {}
    for line in RAW.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        ref[r["seed"]] = r
    rows = []
    for spec in sample_specs():
        t0 = time.perf_counter()
        new = process(spec)
        dt = time.perf_counter() - t0
        old = ref[spec["seed"]]
        row = dict(seed=spec["seed"], n=spec["n"], block=spec["block"], wall=dt)
        mism = []
        for prob in ("OP-C", "OP-CD"):
            o, w = old[prob], new[prob]
            if not close(o["milp"]["P"], w["milp"]["P"]):
                mism.append(f"{prob}:P*")
            for key in ("B_C", "B_D"):
                if key in o and not close(o[key], w[key]):
                    mism.append(f"{prob}:{key}")
            if o.get("trivial") != w.get("trivial"):
                mism.append(f"{prob}:trivial")
            for ro, rw in zip(o["runs"], w["runs"]):
                if not (close(ro["P"], rw["P"]) and close(ro["D"], rw["D"]) and close(ro["C"], rw["C"])
                        and ro["success"] == rw["success"]):
                    mism.append(f"{prob}:{ro['method']}#{ro['run']}")
            row[f"{prob}_t_old"] = o["milp"]["t_solve"]
            row[f"{prob}_t_new"] = w["milp"]["t_solve"]
            row[f"{prob}_t_heur_old"] = float(sum(x["time"] for x in o["runs"]))
            row[f"{prob}_t_heur_new"] = float(sum(x["time"] for x in w["runs"]))
        row["mismatches"] = mism
        if not a.no_bf:
            inst = generate_v2(spec["n"], spec["density"], spec["seed"], spec["rho"], spec["profit_dist"])
            bf = brute_force(inst, old["OP-C"]["B_C"], old["OP-CD"].get("B_D"))
            if bf is None:
                row["bf"] = "au-delà de la limite"
            else:
                row["bf"] = bf
                row["bf_ok_OPC"] = close(bf["P_opc"], old["OP-C"]["milp"]["P"])
                row["bf_ok_OPCD"] = close(bf["P_opcd"], old["OP-CD"]["milp"]["P"])
        rows.append(row)
        print(spec["seed"], spec["n"], f"{dt:.1f}s", "écarts:", mism, "bf:", row.get("bf_ok_OPC"),
              row.get("bf_ok_OPCD"), flush=True)
    summ = dict(
        tag=a.tag, N=len(rows),
        instances_avec_ecart=sum(bool(r["mismatches"]) for r in rows),
        bf_verifiees=sum(isinstance(r.get("bf"), dict) for r in rows),
        bf_accord_OPC=sum(bool(r.get("bf_ok_OPC")) for r in rows),
        bf_accord_OPCD=sum(bool(r.get("bf_ok_OPCD")) for r in rows),
        ratio_temps_PLNE_median=float(np.median([r[f"{p}_t_new"] / max(r[f"{p}_t_old"], 1e-6)
                                                 for r in rows for p in ("OP-C", "OP-CD")])),
        ratio_temps_heur_median=float(np.median([r[f"{p}_t_heur_new"] / max(r[f"{p}_t_heur_old"], 1e-6)
                                                 for r in rows for p in ("OP-C", "OP-CD")])),
    )
    (OUT / f"e1_recompute_{a.tag}.json").write_text(json.dumps(dict(summary=summ, rows=rows), indent=1,
                                                               default=str), encoding="utf-8")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
