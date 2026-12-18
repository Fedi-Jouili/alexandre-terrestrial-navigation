"""Amendement A7 — recalcul des instances E2 contenant des chemins efficaces « jumeaux ».

Défaut corrigé (détecté après l'exécution confirmatoire, par l'indicateur de cohérence `somme_probas_OWS_ecart_max`) :
deux chemins distincts peuvent avoir exactement les mêmes critères (P, D, C), car les données d'entrée sont arrondies.
- O-WS : `ows_choice_probabilities` attribuait l'aire de la région commune aux deux jumeaux (somme des probabilités > 1),
  alors que le décideur simulé (`ows_choose`) n'en choisit qu'un. Le protocole (§8.3) départage par la plus petite
  suite de sommets ; `ows_choose` utilisait l'indice d'énumération, qui ne suit pas cet ordre. Les deux fonctions
  départagent désormais par le rang lexicographique (`lex_rank`).
- O-EPS : le départage lexicographique « max P, puis min D, puis min C, puis plus petit indice » était tranché par le
  bruit flottant (~1e-14) dès que deux chemins efficaces avaient la même valeur d'un critère (P égal à 0,01 près,
  par exemple 43,4 contre 43,400000000000006), jumeaux ou non. L'inventaire `scan-eps` rejoue les tirages de budgets
  de chaque instance avec l'ancien et le nouveau départage et repère les instances dont les choix changent.
Le code est corrigé dans `src/optimization/testability.py`. Ce script recalcule, avec la même fonction
`run_e2.process_instance`, les mêmes graines et le même code par ailleurs, les seules instances concernées.

Étapes (depuis la racine RO/) :
  python tools/correct_e2_twins.py scan --workers 14      # inventaire des jumeaux sur les 1440 instances
  python tools/correct_e2_twins.py scan-eps --workers 14  # inventaire des choix O-EPS modifiés
  python tools/correct_e2_twins.py compute --workers 14   # recalcul des instances concernées (parallèle par instance)
  python tools/correct_e2_twins.py merge                  # archive puis remplace les lignes ; déplace les marqueurs done
  python experiments/run_e2.py --cells <cellules> --workers 11   # groupes et marqueurs done (cellules listées par merge)
  python tools/correct_e2_twins.py compare                # comparaison champ par champ ancien / nouveau

Rien n'est supprimé : les fichiers d'origine sont copiés dans results/v2/e2/correction_A7/avant/.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
sys.path.insert(0, str(ROOT))

import e2_design as E  # noqa: E402
import run_e2 as R  # noqa: E402
from src.optimization import testability as T  # noqa: E402

E2 = ROOT / "results" / "v2" / "e2"
OUT = E2 / "correction_A7"
SCAN = OUT / "scan.jsonl"
SCAN_EPS = OUT / "scan_eps.jsonl"
NEW = OUT / "nouvelles_lignes"
BEFORE = OUT / "avant"
RCELL = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]
CELLS = {c["key"]: c for c in E.cells()}


def _log(d):
    d["time"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with (OUT / "log.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(d, ensure_ascii=False) + "\n")


def _rows(key):
    f = E2 / "instances" / f"{key}.jsonl"
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]


# --------------------------------------------------------------------------------------------- inventaire
def _scan_one(job):
    key, rep, old_sum = job
    L = R.light_data(CELLS[key], rep, np.array(RCELL[key], float))
    later = T.twin_masks(L["Ge"], L["eff"]) if len(L["eff"]) else np.zeros(0, bool)
    n_classes = 0
    if later.any():
        Fe = np.round(L["F"][L["eff"]], 7)
        _, cnt = np.unique(Fe, axis=0, return_counts=True)
        n_classes = int((cnt > 1).sum())
    return dict(cell=key, rep=rep, n_paths=int(L["ps"].size), n_eff=int(len(L["eff"])),
                twin_classes=n_classes, later_twins=int(later.sum()), old_ows_prob_sum=old_sum)


def scan(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(k, r["rep"], r["ows_prob_sum"]) for k in CELLS for r in _rows(k)]
    jobs.sort(key=lambda j: -CELLS[j[0]].get("n", 0))
    _log(dict(event="scan_start", jobs=len(jobs)))
    with Pool(workers) as pool, SCAN.open("w", encoding="utf-8") as fh:
        for d in pool.imap_unordered(_scan_one, jobs):
            fh.write(json.dumps(d) + "\n")
            fh.flush()
    res = [json.loads(l) for l in SCAN.read_text(encoding="utf-8").splitlines()]
    aff = [d for d in res if d["later_twins"] > 0]
    over = [d for d in res if d["old_ows_prob_sum"] - 1 > 1e-9]
    miss = [d for d in over if d["later_twins"] == 0]
    _log(dict(event="scan_end", instances=len(res), with_twins=len(aff), prob_sum_gt1=len(over),
              prob_sum_gt1_without_twins=len(miss)))
    print(f"{len(res)} instances ; avec jumeaux : {len(aff)} ; somme O-WS > 1 : {len(over)} ; "
          f"dont sans jumeau détecté : {len(miss)} (doit être 0)")


def _oeps_old(Fe, eff_idx, uD, uC):
    """oeps_choose avant A7 (copie exacte du code exécuté) : tri sur les valeurs flottantes brutes."""
    Dl, Dh = Fe[:, 1].min(), Fe[:, 1].max()
    Cl, Ch = Fe[:, 2].min(), Fe[:, 2].max()
    bD, bC = Dl + uD * (Dh - Dl), Cl + uC * (Ch - Cl)
    ok = np.flatnonzero((Fe[:, 1] <= bD + T.TOL) & (Fe[:, 2] <= bC + T.TOL))
    if len(ok) == 0:
        return None
    keys = sorted(ok, key=lambda k: (-Fe[k, 0], Fe[k, 1], Fe[k, 2], eff_idx[k]))
    return int(eff_idx[keys[0]])


def _scan_eps_one(job):
    """Rejoue les tirages O-EPS de process_instance (même flux rng_for(seed, 7), mêmes appels) avec les deux codes."""
    key, rep = job
    L = R.light_data(CELLS[key], rep, np.array(RCELL[key], float))
    Fe, eff = L["F"][L["eff"]], L["eff"]
    rng = R.rng_for(L["seed"], 7)
    old, new, diff = {}, {}, 0
    for _ in range(R.N_DRAWS):
        while True:
            u = rng.random(2)
            c_old, c_new = _oeps_old(Fe, eff, *u), T.oeps_choose(Fe, eff, *u)
            if (c_old is None) != (c_new is None):
                raise RuntimeError(f"admissibilité différente : {key} {rep}")
            if c_new is not None:
                break
        old[c_old] = old.get(c_old, 0) + 1
        new[c_new] = new.get(c_new, 0) + 1
        diff += int(c_old != c_new)
    return dict(cell=key, rep=rep, n_paths=int(L["ps"].size), eps_draws_changed=diff)


def scan_eps(workers):
    jobs = [(k, r["rep"]) for k in CELLS for r in _rows(k)]
    jobs.sort(key=lambda j: -CELLS[j[0]].get("n", 0))
    _log(dict(event="scan_eps_start", jobs=len(jobs)))
    with Pool(workers) as pool, SCAN_EPS.open("w", encoding="utf-8") as fh:
        for d in pool.imap_unordered(_scan_eps_one, jobs):
            fh.write(json.dumps(d) + "\n")
            fh.flush()
    res = [json.loads(l) for l in SCAN_EPS.read_text(encoding="utf-8").splitlines()]
    ch = [d for d in res if d["eps_draws_changed"] > 0]
    _log(dict(event="scan_eps_end", instances=len(res), eps_changed=len(ch)))
    print(f"{len(res)} instances ; choix O-EPS modifiés dans {len(ch)} instances ; "
          f"tirages modifiés : {sum(d['eps_draws_changed'] for d in ch)} sur {len(res) * R.N_DRAWS}")


def affected():
    """Instances à recalculer : jumeaux efficaces (scan) ou choix O-EPS modifiés (scan-eps)."""
    out = {(d["cell"], d["rep"]) for d in map(json.loads, SCAN.read_text(encoding="utf-8").splitlines())
           if d["later_twins"] > 0}
    if SCAN_EPS.exists():
        out |= {(d["cell"], d["rep"]) for d in map(json.loads, SCAN_EPS.read_text(encoding="utf-8").splitlines())
                if d["eps_draws_changed"] > 0}
    return sorted(out)


# --------------------------------------------------------------------------------------------- recalcul
def _compute_one(job):
    key, rep = job
    dst = NEW / f"{key}__r{rep:02d}.json"
    if dst.exists():
        return key, rep, "déjà fait"
    _log(dict(event="start", cell=key, rep=rep, pid=os.getpid()))
    try:
        row, _ = R.process_instance(CELLS[key], rep, np.array(RCELL[key], float))
    except Exception as e:  # noqa: BLE001 — journalisé ; l'instance reste à recalculer, les autres continuent
        _log(dict(event="error", cell=key, rep=rep, error=repr(e), pid=os.getpid()))
        return key, rep, f"ERREUR {e!r}"
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dst)
    _log(dict(event="end", cell=key, rep=rep, seconds=row["seconds"], n_paths=row["n_paths"], pid=os.getpid()))
    return key, rep, "ok"


def compute(workers):
    NEW.mkdir(parents=True, exist_ok=True)
    jobs = affected()
    size = {(d["cell"], d["rep"]): d["n_paths"] for d in map(json.loads, SCAN.read_text(encoding="utf-8").splitlines())}
    jobs.sort(key=lambda j: -size[j])                     # instances lourdes d'abord
    print(f"{len(jobs)} instances à recalculer")
    if not jobs:
        return
    with Pool(min(workers, len(jobs))) as pool:
        for key, rep, st in pool.imap_unordered(_compute_one, jobs):
            print(key, rep, st, flush=True)


# --------------------------------------------------------------------------------------------- fusion
def merge():
    jobs = affected()
    missing = [j for j in jobs if not (NEW / f"{j[0]}__r{j[1]:02d}.json").exists()]
    if missing:
        sys.exit(f"recalcul incomplet : {missing}")
    BEFORE.mkdir(parents=True, exist_ok=True)
    cells = sorted({k for k, _ in jobs})
    for key in cells:
        for sub, ext in (("instances", "jsonl"), ("groups", "jsonl")):
            src = E2 / sub / f"{key}.{ext}"
            dst = BEFORE / sub / f"{key}.{ext}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():                          # première fusion seulement : l'original est conservé
                shutil.copy2(src, dst)
        done = E2 / "done" / f"{key}.ok"
        if done.exists():                                 # déplacé (pas supprimé) pour que run_e2 refasse les groupes
            (BEFORE / "done").mkdir(parents=True, exist_ok=True)
            shutil.move(str(done), str(BEFORE / "done" / f"{key}.ok"))
        rows = {r["rep"]: r for r in _rows(key)}
        for k2, rep in jobs:
            if k2 == key:
                rows[rep] = json.loads((NEW / f"{key}__r{rep:02d}.json").read_text(encoding="utf-8"))
        f = E2 / "instances" / f"{key}.jsonl"
        tmp = f.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(rows[r], ensure_ascii=False) + "\n" for r in sorted(rows)), encoding="utf-8")
        tmp.replace(f)
    _log(dict(event="merge", cells=cells, instances=len(jobs)))
    print("cellules à finaliser :", ",".join(cells))


# --------------------------------------------------------------------------------------------- comparaison
def _flat(d, pre=""):
    out = {}
    for k, v in d.items():
        kk = f"{pre}{k}"
        if isinstance(v, dict):
            out.update(_flat(v, kk + "."))
        else:
            out[kk] = v
    return out


def allowed(k: str) -> bool:
    """Champs qui peuvent légitimement changer : ceux qui dépendent de la distribution des choix d'O-WS ou d'O-EPS.
    O-EPS pouvant désormais choisir un autre chemin efficace (pas seulement un autre jumeau), toutes ses grandeurs
    peuvent bouger, sauf β_EPS de T-PE à I0 (ses choix sont toujours efficaces). Tout le reste (α, M-MYOPE,
    énumération, dimensions des régions, acceptation des budgets…) doit être identique."""
    return (k in ("ows_prob_sum", "ows_expected_area", "ows_expected_diameter", "ows_median_area", "seconds")
            or k.endswith(".bOWS") or k.startswith(("auc_deltaW.OWS_vs_", "auc_deltaW.EPS_vs_", "oeps_choice_dims."))
            or (k.endswith(".bEPS") and k != "I0_PE.bEPS"))


def compare():
    jobs = affected()
    report, unexpected = [], []
    for key, rep in jobs:
        old = next(r for r in map(json.loads, (BEFORE / "instances" / f"{key}.jsonl").read_text(encoding="utf-8")
                                  .splitlines()) if r["rep"] == rep)
        new = json.loads((NEW / f"{key}__r{rep:02d}.json").read_text(encoding="utf-8"))
        fo, fn = _flat(old), _flat(new)
        diff = {}
        for k in sorted(set(fo) | set(fn)):
            a, b = fo.get(k), fn.get(k)
            same = (a == b) or (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= 1e-12)
            if not same:
                diff[k] = [a, b]
                if not allowed(k):
                    unexpected.append((key, rep, k, a, b))
        report.append(dict(cell=key, rep=rep, champs_modifies={k: v for k, v in diff.items() if k != "seconds"}))
    (OUT / "comparaison.json").write_text(json.dumps(dict(instances=len(jobs), ecarts_inattendus=unexpected,
                                                          detail=report), indent=1, ensure_ascii=False),
                                          encoding="utf-8")
    sums = [json.loads((NEW / f"{k}__r{r:02d}.json").read_text(encoding="utf-8"))["ows_prob_sum"] for k, r in jobs]
    print(f"{len(jobs)} instances comparées ; écarts hors champs O-WS / O-EPS : {len(unexpected)} ; "
          f"|somme O-WS − 1| max après correction : {max(abs(s - 1) for s in sums):.2e}")
    for u in unexpected[:20]:
        print("  INATTENDU", u)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["scan", "scan-eps", "compute", "merge", "compare"])
    ap.add_argument("--workers", type=int, default=14)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"scan": lambda: scan(a.workers), "scan-eps": lambda: scan_eps(a.workers), "compute": lambda: compute(a.workers),
     "merge": merge,
     "compare": compare}[a.step]()
