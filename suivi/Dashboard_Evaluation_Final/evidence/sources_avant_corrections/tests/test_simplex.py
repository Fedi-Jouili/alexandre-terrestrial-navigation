"""Tests du simplexe pédagogique (recentrage RO) : comparaison à HiGHS et à l'énumération, exemple jouet."""
import itertools
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import linprog, milp, LinearConstraint, Bounds

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.optimization import simplex as S  # noqa: E402
from src.optimization import lp_models as L  # noqa: E402
from src.optimization import testability as T  # noqa: E402
from src.optimization.exact import solve_milp  # noqa: E402
from src.optimization.instance import toy_instance  # noqa: E402
from src.optimization.scalar import Scalarization  # noqa: E402
from src.optimization.shortest_paths import dijkstra  # noqa: E402


def random_lp(rng, m=None, n=None):
    m = m or int(rng.integers(2, 5))
    n = n or int(rng.integers(2, 5))
    A = rng.integers(-4, 6, (m, n)).tolist()
    b = rng.integers(-3, 10, m).tolist()
    senses = [["<=", ">=", "="][k] for k in rng.choice(3, m, p=[0.6, 0.25, 0.15])]
    c = rng.integers(-5, 6, n).tolist()
    return S.LP(c=c, A=A, senses=senses, b=b, maximize=bool(rng.integers(2)))


def highs(lp):
    sg = -1 if lp.maximize else 1
    A_ub, b_ub, A_eq, b_eq = [], [], [], []
    for a, s, bi in zip(lp.A, lp.senses, lp.b):
        a = [float(v) for v in a]
        if s == "<=":
            A_ub.append(a); b_ub.append(float(bi))
        elif s == ">=":
            A_ub.append([-v for v in a]); b_ub.append(-float(bi))
        else:
            A_eq.append(a); b_eq.append(float(bi))
    r = linprog([sg * float(v) for v in lp.c], A_ub=A_ub or None, b_ub=b_ub or None, A_eq=A_eq or None,
                b_eq=b_eq or None, bounds=[(0, None)] * len(lp.c), method="highs")
    if r.status == 2:   # HiGHS (prétraitement) peut répondre « inadmissible ou non borné » : on tranche
        f = linprog([0.0] * len(lp.c), A_ub=A_ub or None, b_ub=b_ub or None, A_eq=A_eq or None,
                    b_eq=b_eq or None, bounds=[(0, None)] * len(lp.c), method="highs")
        return ("non borné" if f.status == 0 else "inadmissible"), None
    status = {0: "optimal", 3: "non borné"}[r.status]
    return status, (sg * r.fun if r.status == 0 else None)


def test_primal_simplex_matches_highs_on_random_lps():
    rng = np.random.default_rng(1)
    seen = {"optimal": 0, "inadmissible": 0, "non borné": 0}
    for _ in range(300):
        lp = random_lp(rng)
        st, tab = S.solve(lp)
        st_h, val_h = highs(lp)
        assert st == st_h, (lp, st, st_h)
        seen[st] += 1
        if st == "optimal":
            assert abs(float(S.objective_value(tab)) - val_h) < 1e-7
            x = S.primal_values(tab)
            for a, s, bi in zip(lp.A, lp.senses, lp.b):     # admissibilité exacte
                lhs = sum(ai * xi for ai, xi in zip(a, x))
                assert (lhs <= bi) if s == "<=" else (lhs >= bi) if s == ">=" else (lhs == bi)
    assert all(v > 10 for v in seen.values()), seen


def test_duals_satisfy_strong_duality_and_sign_conditions():
    rng = np.random.default_rng(2)
    checked = 0
    for _ in range(300):
        lp = random_lp(rng)
        st, tab = S.solve(lp)
        if st != "optimal":
            continue
        y = S.duals(tab)
        assert all(v.m == 0 for v in y)
        y = [v.k for v in y]
        assert sum(bi * yi for bi, yi in zip(lp.b, y)) == S.objective_value(tab)          # dualité forte
        for j in range(len(lp.c)):                                                          # admissibilité duale
            red = lp.c[j] - sum(yi * a[j] for yi, a in zip(y, lp.A))
            assert (red <= 0) if lp.maximize else (red >= 0)
        for yi, s in zip(y, lp.senses):                                                     # signes des prix d'ombre
            if s == "<=":
                assert (yi >= 0) if lp.maximize else (yi <= 0)
            elif s == ">=":
                assert (yi <= 0) if lp.maximize else (yi >= 0)
        checked += 1
    assert checked > 50


def test_dual_simplex_reoptimisation_equals_cold_solve():
    rng = np.random.default_rng(3)
    checked = 0
    for _ in range(200):
        lp = random_lp(rng)
        st, tab = S.solve(lp)
        if st != "optimal":
            continue
        a = rng.integers(-3, 5, len(lp.c)).tolist()
        sense = "<=" if rng.integers(2) else ">="
        rhs = int(rng.integers(-2, 6))
        warm = tab.copy()
        S.add_constraint(warm, a, sense, rhs, "nouvelle")
        st_w = S.dual_simplex(warm)
        lp2 = S.LP(c=lp.c, A=lp.A + [a], senses=lp.senses + [sense], b=lp.b + [rhs], maximize=lp.maximize)
        st_c, val_c = highs(lp2)
        assert st_w == st_c, (st_w, st_c)
        if st_w == "optimal":
            assert abs(float(S.objective_value(warm)) - val_c) < 1e-7
        checked += 1
    assert checked > 50


def test_branch_and_bound_matches_scipy_milp():
    rng = np.random.default_rng(4)
    checked = 0
    for _ in range(80):
        n = int(rng.integers(2, 4))
        A = rng.integers(1, 7, (2, n)).tolist() + np.eye(n, dtype=int).tolist()   # bornes x_j ≤ 3
        b = rng.integers(5, 15, 2).tolist() + [3] * n
        c = rng.integers(1, 9, n).tolist()
        lp = S.LP(c=c, A=A, senses=["<="] * len(A), b=b, maximize=True)
        res = S.branch_and_bound(lp)
        ref = milp(-np.array(c, float), constraints=LinearConstraint(np.array(A, float), -np.inf, np.array(b, float)),
                   integrality=np.ones(n), bounds=Bounds(0, np.inf))
        assert ref.status == 0
        assert abs(float(res["valeur"]) - (-ref.fun)) < 1e-7
        assert all(v.denominator == 1 for v in res["x"])
        checked += 1
    assert checked == 80


def test_bigm_arithmetic_is_lexicographic():
    assert S.BM(1, -1000) > S.BM(0, 10 ** 9)
    assert S.BM(0, 1) < S.BM(0, 2) and S.BM(-1, 5) < S.BM(0, -5)
    assert str(S.BM(2, Fraction(-1, 3))) == "2M - 1/3"


def test_total_unimodularity_check():
    ok, _, n = S.totally_unimodular([[1, -1, 0], [0, 1, -1], [-1, 0, 1]])
    assert ok and n > 0
    ok, cex, _ = S.totally_unimodular([[1, 1, 0], [0, 1, 1], [1, 0, 1]])   # déterminant 2 : non TU
    assert not ok and abs(cex["determinant"]) == 2


# ---------------------------------------------------------------- exemple jouet
@pytest.fixture(scope="module")
def toy():
    return toy_instance()


def test_toy_shortest_path_lp_is_integral_and_duals_are_dijkstra_labels(toy):
    st, tab = S.solve(L.shortest_path_lp(toy))
    assert st == "optimal" and S.objective_value(tab) == 7
    assert L.path_from_flow(toy, S.primal_values(tab)) == [0, 1, 2, 3, 4]
    dist, _ = dijkstra(toy.n, toy.arcs, toy.source)
    y = [v.k for v in S.duals(tab)]                       # lignes : sommets 1..4
    assert y == [Fraction(dist[v]).limit_denominator() for v in range(1, toy.n)]
    ok, _, _ = S.totally_unimodular(L.incidence_matrix(toy))
    assert ok


def test_toy_cost_ranging_matches_enumeration(toy):
    st, tab = S.solve(L.shortest_path_lp(toy))
    paths = [p for p, _ in __import__("src.optimization.exact", fromlist=["enumerate_paths"]).enumerate_paths(toy)]
    arcs = list(toy.arcs)
    best = [0, 1, 2, 3, 4]
    for r, a in zip(S.cost_ranging(tab), arcs):
        def cost(p, delta):
            return sum(toy.arcs[e] + (delta if e == a else 0) for e in zip(p, p[1:]))
        for delta in (-0.5, 0.5):                        # à l'intérieur de l'intervalle : best reste optimal
            c = toy.arcs[a] + delta
            if float(r["borne_basse"]) < c < float(r["borne_haute"]):
                assert min(cost(p, delta) for p in paths) == pytest.approx(cost(best, delta))
        if r["borne_haute"] != float("inf"):             # juste au-delà : un autre chemin devient strictement meilleur
            d = float(r["borne_haute"]) - toy.arcs[a] + 0.1
            assert min(cost(p, d) for p in paths) < cost(best, d) - 1e-9
        if r["borne_basse"] != float("-inf"):
            d = float(r["borne_basse"]) - toy.arcs[a] - 0.1
            assert min(cost(p, d) for p in paths) < cost(best, d) - 1e-9


def test_toy_supported_lp_and_farkas_certificate(toy):
    paths = L.toy_paths(toy)
    eff = ["0-1-2-4", "0-1-2-3-4", "0-2-4", "0-2-3-4"]
    g = dict(zip(eff, L.gains_exact([paths[p] for p in eff], (9, 7, 3))))
    # chemin supporté : z* > 0 et w* dans la région W(p) calculée géométriquement
    rivals = {q: g[q] for q in eff if q != "0-1-2-4"}
    st, tab = S.solve(L.supported_lp(g["0-1-2-4"], rivals))
    w = S.primal_values(tab)
    assert st == "optimal" and w[3] > 0
    Ge = np.array([[float(v) for v in g[q]] for q in eff])
    k = eff.index("0-1-2-4")
    poly = T.region(np.delete(Ge, k, axis=0), Ge[k])
    assert T.inside(poly, (float(w[1]), float(w[2])))
    # chemin non supporté : inadmissible ; la partie M des valeurs duales donne une combinaison qui le domine
    rivals = {q: g[q] for q in eff if q != "0-2-3-4"}
    st, tab = S.solve(L.supported_lp(g["0-2-3-4"], rivals))
    assert st == "inadmissible"
    y = S.duals(tab)
    lam = {q: y[i].m for i, q in enumerate(rivals)}
    assert all(v >= 0 for v in lam.values()) and sum(lam.values()) > 0
    tot = sum(lam.values())
    mix = [sum(lam[q] * Fraction(paths[q][c]) for q in rivals) / tot for c in range(3)]
    P, D, C = (Fraction(v) for v in paths["0-2-3-4"])
    assert mix[0] > P and mix[1] < D and mix[2] < C          # dominance stricte sur les trois critères


def test_toy_branch_and_bound_matches_milp(toy):
    lp = L.epsilon_lp(toy, 6)
    st, tab = S.solve(lp)
    assert st == "optimal" and S.objective_value(tab) == Fraction(53, 5)
    assert any(v.denominator != 1 for v in S.primal_values(tab))          # relaxation fractionnaire
    res = S.branch_and_bound(lp)
    assert res["valeur"] == 10 and L.path_from_flow(toy, res["x"]) == [0, 2, 3, 4]
    path, val, status, _ = solve_milp(toy, Scalarization(1, 0, 0, d_max=6), tie_break=0)
    assert path == [0, 2, 3, 4] and val[0] == 10
    ok, cex, _ = S.totally_unimodular(lp.A)                                # la ligne D casse l'unimodularité
    assert not ok
