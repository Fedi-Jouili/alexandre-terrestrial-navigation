"""Vérification indépendante (audit final, 2026-12-16).

Ce script n'utilise PAS les solveurs du projet comme référence : il réimplémente, à partir des spécifications
écrites (protocole v3 et 03_Formulations_mathematiques), (1) un RCSPP par exploration exhaustive de l'espace d'états
sans dominance, (2) le PL des dépôts écrit à la main (scipy/HiGHS) et un grand M par énumération, puis compare aux
fonctions du projet sur de NOUVELLES instances (graines différentes, réseaux plus grands, horizons plus longs).
Il exécute aussi un test de mutation : l'ancienne erreur (stock négatif en route) est réintroduite dans une COPIE
du modèle, en mémoire, pour vérifier que le test de non-régression la détecte. Aucun fichier du projet n'est modifié.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import sys
import time
import types
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.logistics import model as lm  # noqa: E402

OUT = Path(__file__).resolve().parent
B = lm.Besoins(vitesse=30.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
               cheval_eau=(26.0, 39.0), autonomie_eau=4, autonomie_vivres={"bagages": 30, "legere": 2})
Z = tuple([20.0] * 12)


# ---------------------------------------------------------------------------- 1. RCSPP exhaustif indépendant
def my_tau(km, f, v, alt, m, snow_months, s, month0, t):
    """Durée d'un arc écrite d'après la spécification (mois de 30 jours ; neige selon le mois du départ)."""
    month = (month0 - 1 + t // 30) % 12 + 1
    speed = v * (m if alt >= 2000 else 1.0) * (s if month in snow_months else 1.0)
    return max(1, math.ceil(km * f / speed - 1e-9))


def my_rcspp(inst, sc):
    """Exploration en largeur de TOUS les états (nœud, t, eau, vivres, déficit) ; aucune dominance."""
    W, F = 4, (30 if sc["colonne"] == "bagages" else 2)
    has = lambda res, n: inst[res][n] == "oui" or (inst[res][n] == "inconnu" and sc["inconnu"] == "present")  # noqa
    start = ("S", 0, W, F, 0)
    seen, frontier, best = {start}, [start], None
    while frontier:
        nxt = []
        for (n, t, w, f, d) in frontier:
            if n == "T":
                if best is None or (t, d) < best:
                    best = (t, d)
                continue
            for (a, b, km, alt, snow) in inst["arcs"]:
                if a != n:
                    continue
                tau = my_tau(km, sc["f"], 30.0, alt, sc["m"], snow, sc["s"], sc["mois"], t)
                if t + tau > sc["H"] or f < tau:
                    continue
                d2 = d + max(0, tau - w)
                if d2 > sc["eps"]:
                    continue
                st = (b, t + tau, W if has("eau", b) else max(0, w - tau), F if has("viv", b) else f - tau, d2)
                if st not in seen:
                    seen.add(st)
                    nxt.append(st)
            if sc["attente"] and t + 1 <= sc["H"]:
                fe, fv = has("eau", n), has("viv", n)
                if fv or f >= 1:
                    d2 = d + (0 if fe or w >= 1 else 1)
                    if d2 <= sc["eps"]:
                        st = (n, t + 1, W if fe else max(0, w - 1), F if fv else f - 1, d2)
                        if st not in seen:
                            seen.add(st)
                            nxt.append(st)
        frontier = nxt
    return best, len(seen)


def to_project(inst):
    arcs = [lm.Arc(f"a{i}", a, b, "o", "abstrait", km, alt, (Z,),
                   (tuple(2.0 if mo + 1 in snow else 0.0 for mo in range(12)),))
            for i, (a, b, km, alt, snow) in enumerate(inst["arcs"])]
    nodes = {x for a in inst["arcs"] for x in a[:2]}
    return lm.Reseau("audit", arcs, inst["eau"], inst["viv"], {}, "S", "T", {n: Z for n in nodes})


def random_instance(rng, n_inter):
    nodes = ["S"] + [f"N{i}" for i in range(n_inter)] + ["T"]
    arcs = []
    for i, a in enumerate(nodes):                         # DAG, plus quelques arcs « retour » interdits (pas de circuit)
        for b in nodes[i + 1:]:
            if rng.random() < 0.55:
                arcs.append((a, b, rng.uniform(20, 260), rng.choice([0, 0, 2600]),
                             tuple(sorted(rng.sample(range(1, 5), rng.randint(0, 3))))))
    if not any(a[0] == "S" for a in arcs):
        arcs.append(("S", "T", rng.uniform(40, 300), 0, ()))
    ch = ["oui", "non", "inconnu"]
    eau = {n: rng.choice(ch) for n in nodes}
    viv = {n: rng.choice(ch) for n in nodes}
    eau["S"] = viv["S"] = "oui"
    return dict(arcs=arcs, eau=eau, viv=viv)


def rcspp_campaign(n=150, seed=99_2026):
    rng = random.Random(seed)
    rows, mism = [], []
    for i in range(n):
        inst = random_instance(rng, rng.choice([2, 3, 4]))
        sc = dict(mois=rng.randint(1, 4), f=rng.choice([1.0, 1.2, 1.5]), m=rng.choice([0.5, 0.75, 1.0]),
                  s=rng.choice([0.4, 0.7, 1.0]), inconnu=rng.choice(["absent", "present"]),
                  colonne=rng.choice(["bagages", "bagages", "legere"]), H=rng.choice([20, 30, 45]),
                  eps=rng.choice([math.inf, 0, 1, 3, 6]), attente=rng.random() < 0.85)
        mine, n_states = my_rcspp(inst, sc)
        net = to_project(inst)
        psc = lm.Scenario(mois=sc["mois"], f=sc["f"], m=sc["m"], s=sc["s"], inconnu=sc["inconnu"], colonne=sc["colonne"],
                          horizon=sc["H"], epsilon=sc["eps"], attente=sc["attente"])
        t0 = time.perf_counter(); e = lm.etiquetage(net, psc, B); te = time.perf_counter() - t0
        t0 = time.perf_counter(); p = lm.plne(net, psc, B); tp = time.perf_counter() - t0
        pe = (e.arrivee, e.deficit) if e.faisable else None
        pp = (p.arrivee, p.deficit) if p.faisable else None
        ok = mine == pe == pp
        rows.append(dict(i=i, noeuds=2 + len({x for a in inst["arcs"] for x in a[:2]}) - 2, arcs=len(inst["arcs"]),
                         H=sc["H"], eps=sc["eps"], attente=sc["attente"], ref=mine, etiquetage=pe, plne=pp, ok=ok,
                         etats_ref=n_states, ms_etiquetage=round(1000 * te, 2), ms_plne=round(1000 * tp, 1)))
        if not ok:
            mism.append(rows[-1])
    return rows, mism


# ---------------------------------------------------------------------------- 2. PL des dépôts écrit à la main
def my_depot_lp(tau, cap, cost, local, allowed=None):
    """Variables : s_k = stock au DÉPART de l'étape k, q_k = livraison, r_k = plein local gratuit.
    s_0 = r_0 + q_0 ; s_k = s_{k-1} − τ_{k-1} + q_k + r_k ; τ_k ≤ s_k ≤ cap (le stock couvre l'arc suivant).
    min Σ cost_k q_k ; q_k = 0 si k n'est pas un dépôt autorisé ; r_k = 0 sans ressource locale."""
    K = len(tau)
    nv = 3 * K
    S, Q, R = 0, K, 2 * K
    Aeq, beq = [], []
    for k in range(K):
        row = np.zeros(nv)
        row[S + k] = 1; row[Q + k] = -1; row[R + k] = -1
        if k:
            row[S + k - 1] = -1
            beq.append(-tau[k - 1])
        else:
            beq.append(0.0)
        Aeq.append(row)
    bounds = [(tau[k], cap) for k in range(K)]
    bounds += [(0, None if (k == 0 or allowed is None or k in allowed) else 0) for k in range(K)]
    bounds += [(0, None if local[k] else 0) for k in range(K)]
    c = np.concatenate([np.zeros(K), cost, np.zeros(K)])
    res = linprog(c, A_eq=np.array(Aeq), b_eq=beq, bounds=bounds, method="highs")
    return (res.fun if res.status == 0 else None), (res.x if res.status == 0 else None)


def depot_campaign(n=120, seed=77_2026):
    rng = random.Random(seed)
    rows, mism = [], []
    for i in range(n):
        K = rng.randint(3, 7)
        kms = [rng.uniform(90, 1000) for _ in range(K)]            # certains arcs > 30 jours : infaisabilité testée
        local = [True] + [rng.random() < 0.25 for _ in range(K - 1)]
        nodes = ["S"] + [f"N{j}" for j in range(K - 1)] + ["T"]
        arcs = [lm.Arc(f"a{j}", nodes[j], nodes[j + 1], "o", "abstrait", kms[j], 0.0, (Z,), (tuple([0.0] * 12),))
                for j in range(K)]
        viv = {nd: "oui" for nd in ("S", "T")} | {nodes[j]: ("oui" if local[j] else "non") for j in range(1, K)}
        net = lm.Reseau("audit", arcs, {nd: "oui" for nd in nodes}, viv, {}, "S", "T", {nd: Z for nd in nodes})
        sc = lm.Scenario(f=1.0)
        tau = [math.ceil(k / 30 - 1e-9) for k in kms]
        cost = np.concatenate([[0.0], np.cumsum(kms)])[:K]
        mine, x = my_depot_lp(tau, 30, cost, local)
        proj = lm.depots_pl(net, sc, B, arcs)
        ok_lp = (mine is None and not proj["faisable"]) or (mine is not None and proj["faisable"]
                                                            and abs(mine - proj["cout"]) < 1e-6)
        # grand M : énumération indépendante des sous-ensembles de dépôts (candidats = sans ressource locale)
        cand = [k for k in range(1, K) if not local[k]]
        enum = {}
        for r_ in range(len(cand) + 1):
            for Sset in itertools.combinations(cand, r_):
                v, _ = my_depot_lp(tau, 30, cost, local, allowed=set(Sset))
                if v is not None:
                    for kk in range(r_, len(cand) + 1):
                        enum[kk] = min(enum.get(kk, math.inf), v)
        front = lm.depots_front(net, sc, B, arcs) if proj["faisable"] else []
        ok_m = all((x_["faisable"] == (x_["max_depots"] in enum)) and
                   (not x_["faisable"] or abs(x_["cout"] - enum[x_["max_depots"]]) < 1e-6) for x_ in front)
        neg = None
        if proj["faisable"]:                                       # stocks d'arrivée jamais négatifs
            neg = min(s - t for s, t in zip(proj["stocks"], proj["jours_arcs"]))
        rows.append(dict(i=i, K=K, tau=tau, faisable=mine is not None, ok_pl=ok_lp, ok_grand_M=ok_m,
                         marge_stock_min=neg))
        if not (ok_lp and ok_m):
            mism.append(rows[-1])
    return rows, mism


# ---------------------------------------------------------------------------- 3. test de mutation
def mutation_test():
    """Réintroduit l'ancienne formulation (couverture du DERNIER arc seulement) dans une copie du module, puis
    applique l'assertion du test de non-régression : elle doit échouer."""
    src = (ROOT / "src/logistics/model.py").read_text(encoding="utf-8")
    old = "    cover = [s.Add(y[k] >= tau[k]) for k in range(K)]"
    assert src.count(old) == 1
    mutated = src.replace(old, "    cover = [None] * (K - 1) + [s.Add(y[K - 1] >= tau[K - 1])]")
    mutated = mutated.replace("+ cover[k].dual_value()", "+ (cover[k].dual_value() if cover[k] is not None else 0.0)")
    mod = types.ModuleType("model_mutant")
    sys.modules["model_mutant"] = mod
    exec(compile(mutated, "model_mutant", "exec"), mod.__dict__)
    kms = [450, 270, 600, 630]
    nodes = list("SABCT")
    arcs = [mod.Arc(f"a{j}", nodes[j], nodes[j + 1], "o", "abstrait", kms[j], 0.0, (Z,), (tuple([0.0] * 12),)) for j in range(4)]
    net = mod.Reseau("audit", arcs, {n: "oui" for n in nodes}, {"S": "oui", "A": "non", "B": "non", "C": "non", "T": "oui"},
                     {}, "S", "T", {n: Z for n in nodes})
    b = mod.Besoins(**{k: getattr(B, k) for k in ("vitesse", "ration_kg", "orge_kg", "eau_min", "eau_25", "eau_max",
                                                    "cheval_eau", "autonomie_eau", "autonomie_vivres")})
    sc = mod.Scenario(f=1.0)
    single = [mod._depot_model(net, sc, b, arcs, "vivres", "GLOP", ouverts={k})["faisable"] for k in (1, 2, 3)]
    detected = any(single)                     # le test exige que les trois soient infaisables
    proj = [lm._depot_model(to_proj_chain(kms), lm.Scenario(f=1.0), B, chain_arcs(kms), "vivres", "GLOP", ouverts={k})["faisable"]
            for k in (1, 2, 3)]
    return dict(mutant_un_seul_depot_faisable=single, test_echouerait_sur_mutant=detected,
                version_actuelle_un_seul_depot_faisable=proj)


def chain_arcs(kms):
    nodes = list("SABCT")
    return [lm.Arc(f"a{j}", nodes[j], nodes[j + 1], "o", "abstrait", kms[j], 0.0, (Z,), (tuple([0.0] * 12),)) for j in range(4)]


def to_proj_chain(kms):
    nodes = list("SABCT")
    return lm.Reseau("audit", chain_arcs(kms), {n: "oui" for n in nodes},
                     {"S": "oui", "A": "non", "B": "non", "C": "non", "T": "oui"}, {}, "S", "T", {n: Z for n in nodes})


# ---------------------------------------------------------------------------- 4. supportées et Proposition 1
def supported_and_prop1(seed=5):
    rng = np.random.default_rng(seed)
    bad_sup, bad_p1 = 0, 0
    W = np.array([w for w in itertools.product(np.linspace(0, 1, 41), repeat=2) if sum(w) <= 1 + 1e-12])
    W = np.column_stack([W, 1 - W.sum(1)])
    Wpos = W[(W > 1e-9).all(1)]
    for _ in range(200):
        F = rng.integers(0, 12, (7, 3)).astype(float)
        e = lm.efficaces(F)
        s = lm.supportees(F, e)
        span = np.where(F.max(0) - F.min(0) > 0, F.max(0) - F.min(0), 1)
        G = (F - F.min(0)) / span
        sc = G @ Wpos.T                                     # grille de poids strictement positifs
        grid_sup = np.array([(sc[i] <= sc.min(0) + 1e-12).any() for i in range(len(F))]) & e
        bad_sup += int((grid_sup & ~s).sum())               # supportée sur la grille mais non détectée = erreur
    for _ in range(200):
        lo = rng.uniform(0, 10, (5, 3))
        hi = lo + rng.uniform(0, 3, (5, 3))
        v = lm.verdicts_prop1(lo, hi)
        corners = [np.where(np.array(m).reshape(5, 3), hi, lo) for m in itertools.product([0, 1], repeat=15)][:4096]
        ever = np.zeros(5, bool); always = np.ones(5, bool)
        for Fc in corners:
            e = lm.efficaces(Fc); ever |= e; always &= e
        for i in range(5):
            if (v[i] == "N" and not always[i]) or (v[i] == "D" and ever[i]) or (v[i] == "P" and not ever[i]):
                bad_p1 += 1
    return dict(supportees_manquees_sur_grille=bad_sup, incoherences_prop1_sommets=bad_p1)


def main():
    out = {}
    t0 = time.perf_counter()
    rows, mism = rcspp_campaign()
    out["rcspp"] = dict(instances=len(rows), concordantes=sum(r["ok"] for r in rows), faisables=sum(r["ref"] is not None for r in rows),
                        arcs_max=max(r["arcs"] for r in rows), horizon_max=max(r["H"] for r in rows),
                        etats_ref_max=max(r["etats_ref"] for r in rows), ms_plne_max=max(r["ms_plne"] for r in rows),
                        desaccords=mism[:5])
    rows2, mism2 = depot_campaign()
    out["depots"] = dict(instances=len(rows2), pl_concordants=sum(r["ok_pl"] for r in rows2),
                         grand_M_concordants=sum(r["ok_grand_M"] for r in rows2),
                         infaisables=sum(not r["faisable"] for r in rows2),
                         marge_stock_min=min((r["marge_stock_min"] for r in rows2 if r["marge_stock_min"] is not None)),
                         desaccords=mism2[:5])
    out["mutation"] = mutation_test()
    out["supportees_prop1"] = supported_and_prop1()
    out["secondes"] = round(time.perf_counter() - t0, 1)
    (OUT / "E04_independent_verification.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
