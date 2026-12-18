"""Calcul d'appoint d'E2 : répétitions restantes de cellules lourdes, en parallèle PAR RÉPÉTITION (amendement A4).

`run_e2.py` répartit les CELLULES entre processus et traite les 30 répétitions d'une cellule l'une après l'autre.
Les trois cellules n = 14, densité 0,35 contiennent des instances de 3·10⁵ à 6·10⁵ chemins, au-delà du maximum vu
au pilote, et leurs répétitions s'enchaînent sur un seul cœur pendant que les autres sont libres.

Ce script calcule les répétitions manquantes avec EXACTEMENT la même fonction (`run_e2.process_instance`),
déterministe pour un couple (cellule, répétition) : graines par SeedSequence, aucun état partagé. Seul l'ordre
d'exécution change. Les lignes sont écrites dans results/v2/e2/rep_parallel/<cellule>__rNN.json, puis fusionnées
dans le fichier de la cellule par tools/merge_e2_reps.py ; les décisions multiples sont ensuite calculées par la
reprise normale de run_e2.py.

Usage :
  python tools/run_e2_reps_parallel.py --check geo_n14_d0.35_r0.0 2      (contrôle de déterminisme)
  python tools/run_e2_reps_parallel.py --cells c1,c2,c3 --workers 8       (ordre décroissant des répétitions)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
E2 = ROOT / "results" / "v2" / "e2"
OUT = E2 / "rep_parallel"


def _done_in_main(key):
    f = E2 / "instances" / f"{key}.jsonl"
    reps = set()
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                reps.add(json.loads(line)["rep"])
            except (json.JSONDecodeError, KeyError):
                pass
    return reps


def _log(d):
    d["time"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    d["pid"] = os.getpid()
    with (OUT / "log.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(d, ensure_ascii=False) + "\n")


def job(args):
    from experiments.e2_design import cells
    from experiments.run_e2 import process_instance
    key, rep, rc = args
    target = OUT / f"{key}__r{rep:02d}.json"
    if target.exists() or rep in _done_in_main(key):
        return key, rep, "déjà fait"
    cell = next(c for c in cells() if c["key"] == key)
    _log(dict(event="start", cell=key, rep=rep))
    try:
        row, _ = process_instance(cell, rep, np.array(rc, float))
    except Exception as e:  # noqa: BLE001
        _log(dict(event="error", cell=key, rep=rep, error=repr(e)))
        return key, rep, f"erreur {e!r}"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)
    _log(dict(event="end", cell=key, rep=rep, seconds=row["seconds"], n_paths=row["n_paths"]))
    return key, rep, "ok"


def check(key, rep, rcell):
    from experiments.e2_design import cells
    from experiments.run_e2 import process_instance
    cell = next(c for c in cells() if c["key"] == key)
    row, _ = process_instance(cell, rep, np.array(rcell[key], float))
    ref = next(json.loads(line) for line in (E2 / "instances" / f"{key}.jsonl").read_text(encoding="utf-8")
               .splitlines() if line.strip() and json.loads(line)["rep"] == rep)
    a = {k: v for k, v in row.items() if k != "seconds"}
    b = {k: v for k, v in ref.items() if k != "seconds"}
    same = json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)
    print(f"déterminisme {key} répétition {rep} : {'IDENTIQUE' if same else 'DIFFÉRENT'}")
    if not same:
        for k in a:
            if json.dumps(a[k], sort_keys=True) != json.dumps(b.get(k), sort_keys=True):
                print("  clé différente :", k)
    return same


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default="")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--check", nargs=2)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rcell = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]
    if a.check:
        sys.exit(0 if check(a.check[0], int(a.check[1]), rcell) else 1)
    jobs = []
    for key in a.cells.split(","):
        done = _done_in_main(key)
        missing = [rep for rep in range(30) if rep not in done]
        in_progress = missing[0] if missing else None     # run_e2.py la calcule déjà (ordre croissant)
        jobs += [(key, rep, rcell[key]) for rep in missing if rep != in_progress]
    jobs.sort(key=lambda j: -j[1])          # répétitions hautes d'abord, toutes cellules mêlées
    _log(dict(event="launch", jobs=len(jobs), workers=a.workers))
    with Pool(a.workers) as pool:
        for key, rep, status in pool.imap_unordered(job, jobs):
            print(key, rep, status, flush=True)


if __name__ == "__main__":
    main()
