"""Méthodes exactes : énumération exhaustive (petites instances) et PLNE (PuLP + HiGHS/CBC)."""
from __future__ import annotations

import math
import time

import numpy as np
import pulp  # PuLP >= 4 : variables créées via LpProblem.add_variable

from .instance import Instance
from .pareto import nondominated_mask, to_min
from .scalar import Scalarization


# ---------------------------------------------------------------------------
# 1. Énumération : référence « vérité terrain » pour valider les autres méthodes
# ---------------------------------------------------------------------------
def enumerate_paths(inst: Instance, limit: int = 2_000_000):
    """Énumère tous les chemins élémentaires s–t par DFS. Complexité exponentielle."""
    succ = inst.successors()
    out: list[tuple[list[int], tuple[float, float, float]]] = []
    stack = [(inst.source, [inst.source], {inst.source}, 0.0, 0.0, 0.0)]
    while stack:
        u, path, seen, P, D, C = stack.pop()
        if u == inst.target:
            out.append((path, (round(P, 6), round(D, 6), round(C, 6))))
            if len(out) > limit:
                raise RuntimeError("trop de chemins : instance trop grande pour l'énumération")
            continue
        for v in succ[u]:
            if v not in seen:
                stack.append((v, path + [v], seen | {v}, P + inst.profit[v],
                              D + inst.difficulty[v], C + inst.arcs[(u, v)]))
    return out


def exact_front_enumeration(inst: Instance):
    """Front de Pareto exact (tous les vecteurs non dominés, un chemin par vecteur)."""
    paths = enumerate_paths(inst)
    vals = np.array([v for _, v in paths])
    mask = nondominated_mask(to_min(vals))
    return [paths[i] for i in np.flatnonzero(mask)], len(paths)


# ---------------------------------------------------------------------------
# 2. Programme linéaire en nombres entiers
# ---------------------------------------------------------------------------
def _solver(time_limit: float | None, threads: int | None = None):
    # écart d'optimalité quasi nul : l'écart par défaut de HiGHS (1e-4) est du même ordre que le terme
    # de départage et peut produire des solutions faiblement dominées
    kw = dict(msg=False, timeLimit=time_limit, gapRel=1e-9, gapAbs=1e-9)
    if threads is not None:
        kw["threads"] = threads
    return pulp.HiGHS(**kw)


def build_milp(inst: Instance, sc: Scalarization, tie_break: float = 1e-4, mtz: bool = True):
    """Formulation PLNE (chemin élémentaire s–t, contraintes MTZ).

    Variables : x_ij ∈ {0,1} (arc utilisé), y_i ∈ {0,1} (sommet visité), u_i ∈ [1,n] (rang MTZ).
    Objectif : max score(P,D,C) + tie_break·(P/sP − D/sD − C/sC)
    (le petit terme de départage évite de renvoyer une solution faiblement dominée).
    """
    n, s, t = inst.n, inst.source, inst.target
    A = list(inst.arcs)
    m = pulp.LpProblem("tri_objective_path", pulp.LpMaximize)
    x = {a: m.add_variable(f"x_{a[0]}_{a[1]}", cat="Binary") for a in A}
    y = {i: m.add_variable(f"y_{i}", cat="Binary") for i in range(n)}
    u = {i: m.add_variable(f"u_{i}", lowBound=1, upBound=n) for i in range(n)}
    inc = {i: [a for a in A if a[1] == i] for i in range(n)}
    outg = {i: [a for a in A if a[0] == i] for i in range(n)}

    P = pulp.lpSum(inst.profit[i] * y[i] for i in range(n))
    D = pulp.lpSum(inst.difficulty[i] * y[i] for i in range(n))
    C = pulp.lpSum(inst.arcs[a] * x[a] for a in A)
    main = sc.w_p * P / sc.s_p - sc.w_d * D / sc.s_d - sc.w_c * C / sc.s_c
    m += main + tie_break * (P / sc.s_p - D / sc.s_d - C / sc.s_c)

    m += y[s] == 1
    m += y[t] == 1
    m += pulp.lpSum(x[a] for a in outg[s]) == 1
    m += pulp.lpSum(x[a] for a in inc[s]) == 0
    m += pulp.lpSum(x[a] for a in inc[t]) == 1
    m += pulp.lpSum(x[a] for a in outg[t]) == 0
    for i in range(n):
        if i in (s, t):
            continue
        m += pulp.lpSum(x[a] for a in inc[i]) == y[i]      # on entre dans i ssi i est visité
        m += pulp.lpSum(x[a] for a in outg[i]) == y[i]     # conservation du flot
    m += u[s] == 1
    for (i, j) in A:                                       # MTZ : interdit les sous-tours
        if mtz and j != s:  # mtz=False : uniquement pour la démonstration du notebook 05
            m += u[i] - u[j] + 1 <= (n - 1) * (1 - x[(i, j)])
    if math.isfinite(sc.c_max):
        m += C <= sc.c_max
    if math.isfinite(sc.d_max):
        m += D <= sc.d_max
    return m, x, y


def solve_milp(inst: Instance, sc: Scalarization, time_limit: float | None = 60,
               tie_break: float = 1e-4, threads: int | None = None):
    """Résout la PLNE ; renvoie (chemin, (P,D,C), statut, temps). Chemin None si inadmissible.

    Valeurs par défaut = comportement v1. Protocole v2 (E1, Orienteering) : tie_break=0, threads=1.
    """
    m, x, _ = build_milp(inst, sc, tie_break=tie_break)
    t0 = time.perf_counter()
    res = m.solve(_solver(time_limit, threads))
    dt = time.perf_counter() - t0
    status = res.status.name                    # PuLP 4 : objet LpSolveStats
    if not res.has_solution or status == "Infeasible":
        return None, None, status, dt
    nxt = {a[0]: a[1] for a, v in x.items() if (v.value() or 0) > 0.5}
    path = [inst.source]
    while path[-1] != inst.target and path[-1] in nxt and len(path) <= inst.n:
        path.append(nxt[path[-1]])
    return path, inst.evaluate(path), status, dt


def epsilon_constraint_front(inst: Instance, c_grid, d_grid, s_p=1.0, s_d=1.0, s_c=1.0,
                             time_limit: float | None = 60):
    """Méthode epsilon-contrainte : max P s.c. C <= eps_C, D <= eps_D sur une grille.

    Chaque solution retournée est non dominée parmi les chemins admissibles de sa
    grille (départage lexicographique) ; on filtre ensuite globalement.
    """
    sols = {}
    for cm in c_grid:
        for dm in d_grid:
            sc = Scalarization(w_p=1, s_p=s_p, s_d=s_d, s_c=s_c, c_max=cm, d_max=dm)
            path, val, status, _ = solve_milp(inst, sc, time_limit)
            if path is not None:
                sols[tuple(path)] = val
    items = list(sols.items())
    if not items:
        return []
    mask = nondominated_mask(to_min([v for _, v in items]))
    return [(list(items[i][0]), items[i][1]) for i in np.flatnonzero(mask)]
