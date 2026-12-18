"""Validation indépendante d'un échantillon d'E2 (protocole DM2 v1.0, étape 9 de la validation définitive).

Échantillon déclaré AVANT lecture des résultats confirmatoires, tiré par numpy.default_rng(20261212) :
2 répétitions par cellule n = 8, 1 par cellule n = 10, 1 par cellule en couches (39 instances).

Recalcul par du code écrit ici, sans le module testability pour les points 1 à 4 :
  1. énumération des chemins élémentaires s–t par un parcours en profondeur simple → |𝒫| ;
  2. ensemble efficace par comparaison de toutes les paires → |E| et α_R1 (T-PE, I0) ;
  3. probabilités exactes de la marche R2 par récursion directe (successeurs dont t reste atteignable sans
     repasser par un sommet visité) → Σπ = 1 et α_R2 (T-PE, I0) ;
  4. chemins supportés : programme linéaire réécrit ici (variables w et z, solveur HiGHS dual simplexe), et
     contrôle par une grille de poids strictement positifs (tout point optimal sur la grille doit être supporté) ;
  5. justesse des verdicts N / D (Proposition 1) : 200 réalisations tirées dans chaque boîte (sommets et
     intérieur) ; un chemin jugé N doit être efficace dans chacune, un chemin jugé D dominé dans chacune ;
  6. (ajouté après la détection du défaut corrigé par l'amendement A7) choix d'O-WS : 20 000 poids
     w ~ Dirichlet(1,1,1), argmax calculé ici, égalités départagées par la plus petite suite de sommets (§8.3).
     Contrôles : somme des probabilités stockée = 1, β_OWS stocké = 1 pour T-PE et T-WS (un choix d'O-WS est
     supporté, donc efficace), aire attendue Σp² stockée ≈ Σ f² estimé ici (tolérance 0,01).
Sortie : results/v2/validation/e2_recompute.json

Option --jumeaux (contrôle ciblé a posteriori, déclaré comme tel) : le point 6 seul, sur les 38 instances à chemins
jumeaux recensées par tools/correct_e2_twins.py ; l'énumération y vient du module testability (les instances
n = 14 sont trop grandes pour le parcours simple). Sortie : results/v2/validation/e2_recompute_jumeaux.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.e2_design import cells, confirm_seed, make_instance  # noqa: E402
from experiments.run_e2 import rng_for, scenario_boxes  # noqa: E402
from src.optimization import testability as T  # noqa: E402

E2 = ROOT / "results" / "v2" / "e2"
OUT = ROOT / "results" / "v2" / "validation"
TOL = 1e-9


def sample():
    rng = np.random.default_rng(20261212)
    out = []
    for c in cells():
        if c["block"] == "principal" and c["n"] == 8:
            out += [(c, int(x)) for x in sorted(rng.choice(30, 2, replace=False))]
        elif c["block"] == "principal" and c["n"] == 10:
            out.append((c, int(rng.integers(30))))
        elif c["block"] == "couches":
            out.append((c, int(rng.integers(30))))
    return out


def all_paths(inst):
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    res, stack = [], [(inst.source, (inst.source,))]
    while stack:
        u, p = stack.pop()
        if u == inst.target:
            res.append(p)
            continue
        for v in succ.get(u, []):
            if v not in p:
                stack.append((v, p + (v,)))
    return res


def reach_t(succ, start, banned, t):
    seen, stack = {start}, [start]
    while stack:
        u = stack.pop()
        if u == t:
            return True
        for v in succ.get(u, []):
            if v not in banned and v not in seen:
                seen.add(v)
                stack.append(v)
    return False


def r2_probs(inst):
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    t, out = inst.target, {}

    def rec(u, path, pr):
        if u == t:
            out[path] = pr
            return
        K = [v for v in succ.get(u, []) if v not in path and reach_t(succ, v, set(path), t)]
        for v in K:
            rec(v, path + (v,), pr / len(K))
    rec(inst.source, (inst.source,), 1.0)
    return out


def efficient(F):
    """Efficace : aucun autre chemin au moins aussi bon partout (max P, min D, min C) et strictement meilleur."""
    G = np.column_stack([F[:, 0], -F[:, 1], -F[:, 2]])
    keep = np.ones(len(G), bool)
    for i in range(len(G)):
        ge = np.all(G >= G[i] - TOL, axis=1) & np.any(G > G[i] + TOL, axis=1)
        keep[i] = not ge.any()
    return keep


def supported(Ge, i):
    """max z s.c. Σ_k w_k (g_ik − g_jk) ≥ 0 ∀j, w_k ≥ z, Σw = 1 ; supporté ⇔ z* > 1e-9."""
    others = np.delete(Ge, i, axis=0)
    if len(others) == 0:
        return True
    A = [list(-(Ge[i] - g)) + [0.0] for g in others] + [[-1 if k == j else 0 for k in range(3)] + [1.0]
                                                         for j in range(3)]
    res = linprog([0, 0, 0, -1], A_ub=A, b_ub=[0.0] * len(A), A_eq=[[1, 1, 1, 0]], b_eq=[1],
                  bounds=[(0, 1)] * 3 + [(None, None)], method="highs-ds")
    return res.status == 0 and -res.fun > 1e-9


def grid_supported(Ge, steps=60):
    found = set()
    for a in range(1, steps):
        for b in range(1, steps - a):
            w = np.array([a, b, steps - a - b], float) / steps
            v = Ge @ w
            best = np.flatnonzero(v >= v.max() - 1e-12)
            if len(best) == 1:
                found.add(int(best[0]))
    return found


def ows_check(paths_eff, Ge, ref, seed, n_draws=20000):
    """Point 6 : fréquences de choix d'O-WS par un argmax écrit ici ; départage : plus petite suite de sommets."""
    rng = np.random.default_rng(seed)
    cnt = np.zeros(len(Ge))
    for w in rng.dirichlet((1, 1, 1), n_draws):
        v = Ge @ w
        cand = np.flatnonzero(v >= v.max() - 1e-12)
        cnt[min(cand, key=lambda k: paths_eff[k])] += 1
    f = cnt / n_draws
    res = dict(somme_stockee=ref["ows_prob_sum"], bOWS_PE=ref["I0_PE"]["bOWS"], bOWS_WS=ref["I0_WS"]["bOWS"],
               aire_attendue=(float((f ** 2).sum()), ref["ows_expected_area"]))
    res["accord"] = bool(abs(res["somme_stockee"] - 1) < 1e-9 and abs(res["bOWS_PE"] - 1) < 1e-9
                         and abs(res["bOWS_WS"] - 1) < 1e-9
                         and abs(res["aire_attendue"][0] - res["aire_attendue"][1]) < 0.01)
    return res


def soundness(ps, F_true, emask, box, verdicts, rng, n_real=200):
    inst = ps.inst
    viol = 0
    N = ps.N.astype(float)
    A = ps.A.astype(float)
    for k in range(n_real):
        if k % 2 == 0:   # sommet de la boîte
            P = np.where(rng.random(len(box.Plo)) < .5, box.Plo, box.Phi)
            D = np.where(rng.random(len(box.Dlo)) < .5, box.Dlo, box.Dhi)
            C = np.where(rng.random(len(box.Clo)) < .5, box.Clo, box.Chi)
        else:            # intérieur
            P = box.Plo + rng.random(len(box.Plo)) * (box.Phi - box.Plo)
            D = box.Dlo + rng.random(len(box.Dlo)) * (box.Dhi - box.Dlo)
            C = box.Clo + rng.random(len(box.Clo)) * (box.Chi - box.Clo)
        F = np.column_stack([N @ P, N @ D, A @ C])
        e = efficient(F)
        for i, v in verdicts.items():
            viol += int((v == "N" and not e[i]) or (v == "D" and e[i]))
    return viol


def twins_main():
    """--jumeaux : point 6 sur les instances à chemins jumeaux (contrôle ciblé a posteriori)."""
    rcell = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]
    scan = [json.loads(l) for l in (E2 / "correction_A7" / "scan.jsonl").read_text(encoding="utf-8").splitlines()]
    todo = sorted((d["cell"], d["rep"]) for d in scan if d["later_twins"] > 0)
    cmap = {c["key"]: c for c in cells()}
    rows = []
    for key, rep in todo:
        ref = next(json.loads(line) for line in (E2 / "instances" / f"{key}.jsonl").read_text(encoding="utf-8")
                   .splitlines() if line.strip() and json.loads(line)["rep"] == rep)
        seed = confirm_seed(cmap[key], rep)
        ps = T.enumerate_paths_r2(make_instance(cmap[key], seed))
        F = ps.true_objectives()
        eff = np.flatnonzero(T.efficient_mask(F))
        Ge = T.gains(F[eff], rcell[key])
        r = dict(cell=key, rep=rep, n_eff=len(eff), **ows_check([ps.paths[i] for i in eff], Ge, ref, seed))
        rows.append(r)
        print(key, rep, "accord" if r["accord"] else "ÉCART", r["somme_stockee"], r["aire_attendue"], flush=True)
    summ = dict(N=len(rows), accords=sum(r["accord"] for r in rows))
    (OUT / "e2_recompute_jumeaux.json").write_text(json.dumps(dict(summary=summ, rows=rows), indent=1,
                                                              ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--jumeaux" in sys.argv:
        return twins_main()
    rcell = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]
    only_available = "--disponibles" in sys.argv     # mise au point pendant le calcul d'E2
    rows = []
    for c, rep in sample():
        key = c["key"]
        if only_available and not (E2 / "done" / f"{key}.ok").exists():
            continue
        ref = next(json.loads(line) for line in (E2 / "instances" / f"{key}.jsonl").read_text(encoding="utf-8")
                   .splitlines() if line.strip() and json.loads(line)["rep"] == rep)
        seed = confirm_seed(c, rep)
        inst = make_instance(c, seed)
        paths = all_paths(inst)
        F = np.array([inst.evaluate(list(p)) for p in paths])
        em = efficient(F)
        pi = r2_probs(inst)
        Ge = T.gains(F[em], rcell[key])
        sup = [supported(Ge, k) for k in range(len(Ge))]
        grid = grid_supported(Ge)
        row = dict(cell=key, rep=rep, seed=seed,
                   n_paths=(len(paths), ref["n_paths"]), n_eff=(int(em.sum()), ref["n_eff"]),
                   aR1=(float(em.mean()), ref["I0_PE"]["aR1"]),
                   aR2=(float(sum(pi[p] for p, e in zip(paths, em) if e)), ref["I0_PE"]["aR2"]),
                   somme_pi=float(sum(pi.values())),
                   n_supported=(int(sum(sup)), ref["n_supported"]),
                   grille_incluse=bool(all(sup[k] for k in grid)))
        row["ows"] = ows_check([p for p, e in zip(paths, em) if e], Ge, ref, seed)
        # justesse des verdicts (code testé : BoxEvaluator ; vérification : réalisations tirées ici)
        ps = T.enumerate_paths_r2(inst)
        Fps = ps.true_objectives()
        boxes = scenario_boxes(ps, c["profit_dist"], rng_for(seed, 11))
        rng = np.random.default_rng(seed)
        viol, nverd = {}, {}
        for sc in ("I1_e0.2", "I2inf_m0.5", "I3_k1.5"):
            ev = T.BoxEvaluator(ps, boxes[sc])
            idx = rng.choice(ps.size, min(ps.size, 60), replace=False)
            verd = {int(i): ev.verdict(int(i)) for i in idx}
            viol[sc] = soundness(ps, Fps, None, boxes[sc], verd, rng, n_real=100)
            nverd[sc] = {v: sum(x == v for x in verd.values()) for v in "NPD"}
        row.update(violations_verdicts=viol, verdicts_testes=nverd)
        ok = (row["n_paths"][0] == row["n_paths"][1] and row["n_eff"][0] == row["n_eff"][1]
              and abs(row["aR1"][0] - row["aR1"][1]) < 1e-12 and abs(row["aR2"][0] - row["aR2"][1]) < 1e-9
              and abs(row["somme_pi"] - 1) < 1e-9 and row["n_supported"][0] == row["n_supported"][1]
              and row["grille_incluse"] and sum(viol.values()) == 0 and row["ows"]["accord"])
        row["accord"] = ok
        rows.append(row)
        print(key, rep, "accord" if ok else "ÉCART", row["n_paths"], row["n_eff"], row["n_supported"], viol, flush=True)
    summ = dict(N=len(rows), accords=sum(r["accord"] for r in rows),
                accords_OWS=sum(r["ows"]["accord"] for r in rows),
                violations_totales=sum(sum(r["violations_verdicts"].values()) for r in rows),
                verdicts_N_testes=sum(r["verdicts_testes"][s]["N"] for r in rows for s in r["verdicts_testes"]),
                verdicts_D_testes=sum(r["verdicts_testes"][s]["D"] for r in rows for s in r["verdicts_testes"]))
    (OUT / ("e2_recompute_partiel.json" if only_available else "e2_recompute.json")).write_text(json.dumps(dict(summary=summ, rows=rows), indent=1, ensure_ascii=False),
                                           encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == "__main__":
    main()
