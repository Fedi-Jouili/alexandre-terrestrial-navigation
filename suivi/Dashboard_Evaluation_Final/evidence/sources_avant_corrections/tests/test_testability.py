"""Tests du module de testabilité (protocole DM2 v1.0). Instances abstraites uniquement."""
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.optimization import testability as T  # noqa: E402
from src.optimization.exact import enumerate_paths  # noqa: E402
from src.optimization.instance import (generate, generate_layered, generate_v2, mixing_for_rho,  # noqa: E402
                                       population_rho, toy_instance, empirical_rho)


# ---------------------------------------------------------------- exemple jouet (calculé à la main, §2.2)
@pytest.fixture(scope="module")
def toy():
    ps = T.enumerate_paths_r2(toy_instance())
    F = ps.true_objectives()
    return ps, F


def test_toy_efficient_set_by_hand(toy):
    ps, F = toy
    eff = {ps.paths[i] for i in np.flatnonzero(T.efficient_mask(F))}
    assert eff == {(0, 2, 4), (0, 1, 2, 4), (0, 2, 3, 4), (0, 1, 2, 3, 4)}


def test_dominance_definition_is_not_weak():
    a, b = (10, 6, 8), (10, 5, 8)        # b domine a sans être strictement meilleur partout
    assert T.dominates(b, a) and not T.dominates(a, b)
    assert not T.dominates(a, a)          # un vecteur ne se domine pas lui-même


def test_toy_supported_and_areas(toy):
    ps, F = toy
    eff = np.flatnonzero(T.efficient_mask(F))
    G = T.gains(F[eff], (9, 7, 3))
    probs, polys, dims = T.ows_choice_probabilities(G, eff)
    got = {ps.paths[i]: round(100 * p, 1) for i, p in zip(eff, probs)}
    assert got == {(0, 2, 4): 21.3, (0, 1, 2, 4): 5.5, (0, 2, 3, 4): 0.0, (0, 1, 2, 3, 4): 73.2}
    assert abs(probs.sum() - 1) < 1e-9
    k = [ps.paths[i] for i in eff].index((0, 2, 3, 4))
    others = np.delete(G, k, axis=0)
    assert not T.is_supported(others, G[k])            # efficace non supporté (vérifié à la main)
    assert T.delta_w(others, G[k]) > 1e-6
    for j in range(len(eff)):
        if j != k:
            assert T.is_supported(np.delete(G, j, axis=0), G[j])
            assert T.delta_w(np.delete(G, j, axis=0), G[j]) < 1e-9


def test_single_efficient_path_degenerate_case():
    # amendement A1 : ensemble efficace réduit à un chemin → aucun rival
    empty = np.empty((0, 3))
    g = np.array([0.5, -0.2, -0.3])
    assert T.delta_w(empty, g) == 0.0
    assert T.is_supported(empty, g)
    assert T.area_rel(T.region(empty, g)) == pytest.approx(1.0)


def test_region_shapes_point_and_segment():
    e = np.eye(3)
    G_point = e
    assert T.dimension(T.region(G_point, np.array([1, 1, 1]) / 3)) == "point"
    G_seg = e[:2]
    seg = T.region(G_seg, np.array([0.5, 0.5, 0.0]))
    assert T.dimension(seg) == "segment" and T.area_rel(seg) == 0
    assert T.is_supported(G_seg, np.array([0.5, 0.5, 0.0]))   # aire nulle mais supporté
    assert T.dimension(T.region(e[:1], np.array([0.0, 0.0, 0.0]))) in ("surface", "segment")


def test_normalisation_preserves_emptiness_and_dimension(toy):
    ps, F = toy
    eff = np.flatnonzero(T.efficient_mask(F))
    for r in ((9, 7, 3), (1, 1, 1), (50, 2, 10)):
        G = T.gains(F[eff], r)
        dims = [T.dimension(T.region(np.delete(G, k, axis=0), G[k])) for k in range(len(eff))]
        assert dims.count("vide") == 1 and dims.count("surface") == 3


# ---------------------------------------------------------------- énumération et R2
@pytest.mark.parametrize("seed", range(6))
def test_enumeration_matches_v1_and_r2_sums_to_one(seed):
    inst = generate(9, 0.35, seed)
    ps = T.enumerate_paths_r2(inst)
    assert set(ps.paths) == {tuple(p) for p, _ in enumerate_paths(inst)}
    assert abs(ps.pi_r2.sum() - 1) < 1e-9 and (ps.pi_r2 > 0).all()


def test_r2_probabilities_match_simulation():
    inst = generate(8, 0.4, 3)
    ps = T.enumerate_paths_r2(inst)
    rng = np.random.default_rng(0)
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    cache, cnt = {}, np.zeros(ps.size)
    for _ in range(40000):
        u, mask, path = 0, 1, [0]
        while u != inst.target:
            K = T.admissible_successors(succ, u, mask, inst.target, cache)
            u = K[rng.integers(len(K))]
            mask |= 1 << u
            path.append(u)
        cnt[ps.index[tuple(path)]] += 1
    assert np.abs(cnt / 40000 - ps.pi_r2).max() < 0.01


@pytest.mark.parametrize("seed", range(5))
def test_efficient_mask_equals_brute_force(seed):
    ps = T.enumerate_paths_r2(generate(10, 0.35, seed, correlation=0.5))
    F = ps.true_objectives()
    brute = np.array([not any(T.dominates(F[j], F[i]) for j in range(len(F)) if j != i) for i in range(len(F))])
    assert (T.efficient_mask(F) == brute).all()


# ---------------------------------------------------------------- Proposition 1 contre la force brute
def test_proposition1_against_all_box_vertices(toy):
    ps, F = toy
    box = T.exact_box(ps)
    for arr_lo, arr_hi in ((box.Plo, box.Phi), (box.Dlo, box.Dhi), (box.Clo, box.Chi)):
        arr_lo *= 0.8
        arr_hi *= 1.2
    ev = T.BoxEvaluator(ps, box)
    params = [(box.Plo, box.Phi, k) for k in (1, 2, 3)] + [(box.Dlo, box.Dhi, k) for k in (1, 2, 3)] + \
             [(box.Clo, box.Chi, k) for k in range(len(ps.arcs))]
    poss = np.zeros(ps.size, bool)
    nec = np.ones(ps.size, bool)
    for bits in itertools.product((0, 1), repeat=len(params)):
        P, D, C = box.Plo.copy(), box.Dlo.copy(), box.Clo.copy()
        for (lo, hi, k), b in zip(params, bits):
            tgt = P if lo is box.Plo else D if lo is box.Dlo else C
            tgt[k] = hi[k] if b else lo[k]
        Fv = ps.objectives(P, D, C)
        e = T.efficient_mask(Fv)
        poss |= e
        nec &= e
    for i in range(ps.size):
        v = ev.verdict(i)
        assert (v != "D") == poss[i] and (v == "N") == nec[i]


@pytest.mark.parametrize("seed", range(4))
def test_proposition1_random_realisations(seed):
    inst = generate(8, 0.4, seed, correlation=0.5)
    ps = T.enumerate_paths_r2(inst)
    b = T.exact_box(ps)
    box = T.Box(b.Plo * 0.7, b.Phi * 1.3, b.Dlo * 0.7, b.Dhi * 1.3, b.Clo * 0.7, b.Chi * 1.3)
    ev = T.BoxEvaluator(ps, box)
    verd = [ev.verdict(i) for i in range(ps.size)]
    rng = np.random.default_rng(seed)
    for _ in range(150):
        Fv = ps.objectives(rng.uniform(box.Plo, box.Phi), rng.uniform(box.Dlo, box.Dhi), rng.uniform(box.Clo, box.Chi))
        e = T.efficient_mask(Fv)
        for i in range(ps.size):
            assert not (e[i] and verd[i] == "D")
            assert not ((not e[i]) and verd[i] == "N")


def test_corollary4_total_ignorance_rule():
    for seed in range(5):
        inst = generate(8, 0.4, seed)
        ps = T.enumerate_paths_r2(inst)
        b = T.exact_box(ps)
        mid = np.ones(inst.n, bool)
        mid[[inst.source, inst.target]] = False
        for M in (1.0, 1e3):
            box = T.Box(np.zeros(inst.n), np.where(mid, M, 0.0), np.zeros(inst.n), np.where(mid, M, 0.0), b.Clo, b.Chi)
            ev = T.BoxEvaluator(ps, box)
            Cp = ps.true_objectives()[:, 2]
            V = [frozenset(p[1:-1]) for p in ps.paths]
            for i in range(ps.size):
                poss = not any(V[j] == V[i] and Cp[j] < Cp[i] - 1e-9 for j in range(ps.size))
                nec = all(Cp[j] > Cp[i] + 1e-9 or (V[j] == V[i] and Cp[j] >= Cp[i] - 1e-9)
                          for j in range(ps.size) if j != i)
                v = ev.verdict(i)
                assert (v != "D") == poss and (v == "N") == nec


def test_corollary5_verdicts_independent_of_M_beyond_threshold():
    rng = np.random.default_rng(1)
    for seed in range(4):
        inst = generate(9, 0.35, seed, correlation=0.3)
        ps = T.enumerate_paths_r2(inst)
        b = T.exact_box(ps)
        miss = np.zeros(inst.n, bool)
        miss[rng.choice(np.arange(1, inst.n - 1), 3, replace=False)] = True
        mass = b.Phi[~miss].sum() + b.Dhi[~miss].sum() + b.Chi.sum()
        out = []
        for M in (mass + 1, 10 * (mass + 1), 1000 * (mass + 1)):
            box = T.Box(np.where(miss, 0, b.Plo), np.where(miss, M, b.Phi), np.where(miss, 0, b.Dlo),
                        np.where(miss, M, b.Dhi), b.Clo, b.Chi)
            ev = T.BoxEvaluator(ps, box)
            out.append([ev.verdict(i) for i in range(ps.size)])
        assert out[0] == out[1] == out[2]


def test_corollary6_common_scale_factor():
    inst = generate(9, 0.35, 2, correlation=0.5)
    ps = T.enumerate_paths_r2(inst)
    F = ps.true_objectives()
    for lam in (0.5, 1.7, 3.0):
        G = F.copy()
        G[:, 2] *= lam
        assert (T.efficient_mask(F) == T.efficient_mask(G)).all()


def test_corollary3_region_inclusions():
    inst = generate(8, 0.4, 4, correlation=0.5)
    ps = T.enumerate_paths_r2(inst)
    b = T.exact_box(ps)
    box = T.Box(b.Plo * 0.8, b.Phi * 1.2, b.Dlo * 0.8, b.Dhi * 1.2, b.Clo * 0.8, b.Chi * 1.2)
    ev = T.BoxEvaluator(ps, box)
    r = (20.0, 20.0, 100.0)
    rng = np.random.default_rng(0)
    pts = rng.dirichlet((1, 1, 1), 300)
    for i in range(ps.size):
        Wp = T.region(T.gains(ev.scenario(i, True), r), T.gains(ev.scenario(i, True), r)[i])
        Wm = T.region(T.gains(ev.scenario(i, False), r), T.gains(ev.scenario(i, False), r)[i])
        Fv = ps.objectives(rng.uniform(box.Plo, box.Phi), rng.uniform(box.Dlo, box.Dhi), rng.uniform(box.Clo, box.Chi))
        Wv = T.region(T.gains(Fv, r), T.gains(Fv, r)[i])
        for w in pts:
            q = (w[1], w[2])
            if T.area_rel(Wm) > 1e-9 and T.inside(Wm, q):
                assert T.inside(Wv, q, tol=1e-7) or T.area_rel(Wv) < 1e-9
            if T.area_rel(Wv) > 1e-9 and T.inside(Wv, q):
                assert T.inside(Wp, q, tol=1e-7)


# ---------------------------------------------------------------- décideurs
def test_decision_makers_choices_are_consistent():
    inst = generate_v2(10, 0.35, 5, rho=0.5)
    ps = T.enumerate_paths_r2(inst)
    F = ps.true_objectives()
    eff = np.flatnonzero(T.efficient_mask(F))
    r = (30.0, 30.0, 200.0)
    G = T.gains(F[eff], r)
    probs, _, _ = T.ows_choice_probabilities(G, eff)
    rng = np.random.default_rng(0)
    cnt = {}
    for w in rng.dirichlet((1, 1, 1), 20000):
        k = T.ows_choose(G, eff, w)
        cnt[k] = cnt.get(k, 0) + 1
    for k, p in zip(eff, probs):
        assert abs(cnt.get(k, 0) / 20000 - p) < 0.015
    for _ in range(200):
        c = T.oeps_choose(F[eff], eff, *rng.random(2))
        if c is not None:
            assert c in set(eff.tolist())
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    for w in rng.dirichlet((1, 1, 1), 50):
        p = T.myopic_path(inst, w, r, succ)
        assert p in ps.index
        inst.check_path(list(p))


def test_twins_choice_goes_to_smallest_path_index():
    """Amendement A7 : deux chemins aux critères identiques (au bruit flottant près) ne comptent qu'une fois."""
    F = np.array([[10.0, 5.0, 30.0],
                  [8.0, 3.0, 25.0],
                  [8.0 + 1e-14, 3.0, 25.0 - 2e-14],   # jumeau du précédent, bruit de sommation
                  [12.0, 9.0, 40.0]])
    eff = np.array([2, 5, 7, 9])
    assert T.efficient_mask(F).all()
    G = T.gains(F, (10.0, 10.0, 50.0))
    probs, polys, dims = T.ows_choice_probabilities(G, eff)
    assert abs(probs.sum() - 1) < 1e-9
    assert probs[2] == 0.0 and probs[1] > 0
    assert T.area_rel(polys[2]) == pytest.approx(T.area_rel(polys[1]))   # W(p) géométrique inchangée
    rng = np.random.default_rng(1)
    cnt = {}
    for w in rng.dirichlet((1, 1, 1), 20000):
        k = T.ows_choose(G, eff, w)
        cnt[k] = cnt.get(k, 0) + 1
    assert 7 not in cnt
    for k, p in zip(eff, probs):
        assert abs(cnt.get(k, 0) / 20000 - p) < 0.015
    # départage par la plus petite suite de sommets (§8.3) : le rang lexicographique peut inverser l'ordre des indices
    rank = np.array([0, 2, 1, 3])                       # le chemin d'indice 7 a la plus petite suite des deux jumeaux
    pr, _, _ = T.ows_choice_probabilities(G, eff, rank)
    assert pr[1] == 0.0 and pr[2] == pytest.approx(probs[1]) and abs(pr.sum() - 1) < 1e-9
    w_twin = next(w for w in rng.dirichlet((1, 1, 1), 5000) if T.ows_choose(G, eff, w) == 5)
    assert T.ows_choose(G, eff, w_twin, rank) == 7
    paths = [(0, 3, 9), (0, 1, 2, 9), (0, 1, 9), (0, 2, 9)]
    assert T.lex_rank(paths).tolist() == [3, 0, 1, 2]
    # O-EPS : le jumeau d'indice 7 a un D et un C plus petits au bruit près ; l'indice 5 doit l'emporter
    Fe = np.array([[8.0, 3.0 + 1e-14, 25.0], [8.0, 3.0, 25.0 - 1e-14]])
    assert T.oeps_choose(Fe, np.array([5, 7]), 1.0, 1.0) == 5
    assert T.oeps_choose(Fe[::-1], np.array([7, 5]), 1.0, 1.0) == 5
    # même P au bruit près, mais D différent (non jumeaux) : « max P, puis min D » choisit le D le plus petit
    Fe2 = np.array([[43.4 + 7e-15, 38.0, 300.0], [43.4, 35.0, 320.0]])
    assert T.oeps_choose(Fe2, np.array([3, 4]), 1.0, 1.0) == 4


# ---------------------------------------------------------------- générateurs v2
def test_mixing_for_rho_inverts_population_rho():
    for dist in ("uniform", "exponential"):
        for rho in (0.0, 0.3, 0.5, 0.9):
            assert abs(population_rho(mixing_for_rho(rho, dist), dist) - rho) < 1e-12
    assert abs(mixing_for_rho(0.5) - 0.366) < 1e-3 and abs(population_rho(0.7) - 0.919) < 1e-3


def test_generate_v2_keeps_v1_structure_and_rho():
    a, b = generate(12, 0.3, 7, correlation=mixing_for_rho(0.9)), generate_v2(12, 0.3, 7, rho=0.9)
    assert a.arcs == b.arcs and a.profit == b.profit and a.difficulty == b.difficulty
    rs = [empirical_rho(generate_v2(60, 0.15, s, rho=0.5)) for s in range(300)]
    assert abs(np.mean(rs) - 0.5) < 3 * np.std(rs) / math.sqrt(len(rs)) + 0.01


@pytest.mark.parametrize("q", (0.3, 0.5, 0.75, 1.0))
def test_layered_generator(q):
    inst = generate_layered(4, 4, q, seed=11, rho=0.5)
    ps = T.enumerate_paths_r2(inst)
    assert all(len(p) == 6 for p in ps.paths)               # 4 sommets intermédiaires par chemin
    assert ps.size <= 256 and (q < 1 or ps.size == 256)
    used = {v for p in ps.paths for v in p}
    assert used == set(range(inst.n))                        # aucun sommet inutile après réparation
