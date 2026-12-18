"""Tests de validation mathématique (instances abstraites uniquement)."""
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.optimization.instance import generate, toy_instance, Instance  # noqa: E402
from src.optimization.pareto import dominates, nondominated_mask, hypervolume, to_min  # noqa: E402
from src.optimization.shortest_paths import dijkstra, bellman_ford, floyd_warshall  # noqa: E402
from src.optimization.exact import enumerate_paths, exact_front_enumeration, solve_milp  # noqa: E402
from src.optimization.scalar import Scalarization  # noqa: E402
from src.optimization import heuristics as H  # noqa: E402


def test_toy_enumeration_matches_hand_count():
    # chemins 0→4 du jeu jouet, comptés à la main dans le notebook 05
    paths = {tuple(p) for p, _ in enumerate_paths(toy_instance())}
    assert paths == {(0, 1, 4), (0, 1, 2, 4), (0, 1, 3, 4), (0, 1, 2, 3, 4),
                     (0, 2, 4), (0, 2, 3, 4)}


def test_toy_objective_values():
    inst = toy_instance()
    assert inst.evaluate([0, 1, 2, 3, 4]) == (13, 8, 7)
    assert inst.evaluate([0, 2, 4]) == (4, 1, 10)


def test_invalid_paths_rejected():
    inst = toy_instance()
    for bad in ([0, 3, 4], [1, 2, 4], [0, 1, 2, 1, 4]):
        with pytest.raises(ValueError):
            inst.evaluate(bad)


@pytest.mark.parametrize("seed", range(5))
def test_shortest_paths_agree_with_networkx(seed):
    inst = generate(15, 0.3, seed)
    G = nx.DiGraph()
    G.add_weighted_edges_from((a, b, c) for (a, b), c in inst.arcs.items())
    ref = nx.single_source_dijkstra_path_length(G, 0)
    d1, _ = dijkstra(inst.n, inst.arcs, 0)
    d2, _ = bellman_ford(inst.n, inst.arcs, 0)
    fw = floyd_warshall(inst.n, inst.arcs)
    for v, d in ref.items():
        assert math.isclose(d1[v], d) and math.isclose(d2[v], d) and math.isclose(fw[0][v], d)


def test_dominance_and_filter():
    assert dominates([1, 1, 1], [1, 2, 1])
    assert not dominates([1, 1, 1], [1, 1, 1])
    assert not dominates([0, 2, 1], [1, 1, 1])
    pts = np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0], [-1, 5, 0]])
    assert nondominated_mask(pts).tolist() == [True, False, False, True]


def test_hypervolume_simple():
    assert hypervolume([[0, 0]], [1, 1]) == 1
    assert math.isclose(hypervolume([[0, 0.5], [0.5, 0]], [1, 1]), 0.75)
    assert math.isclose(hypervolume([[0, 0, 0]], [2, 2, 2]), 8)
    assert math.isclose(hypervolume([[0, 0, 1], [1, 1, 0]], [2, 2, 2]), 4 + 1 * 1 * 2 - 1)


@pytest.mark.parametrize("seed", range(4))
def test_milp_equals_enumeration(seed):
    inst = generate(9, 0.4, seed)
    allp = enumerate_paths(inst)
    for sc in (Scalarization(1, 0, 0), Scalarization(1, 1, 1, 10, 10, 100),
               Scalarization(1, 0, 0, c_max=150), Scalarization(1, 0, 0, c_max=150, d_max=15)):
        best = max(sc.score(*v) for _, v in allp)
        path, val, status, _ = solve_milp(inst, sc)
        if best == -math.inf:
            assert path is None
        else:
            assert status == "Optimal"
            inst.check_path(path)
            assert sc.feasible(*val)
            assert math.isclose(sc.score(*val), best, abs_tol=1e-3)


@pytest.mark.parametrize("seed", range(3))
def test_heuristics_feasible_and_bounded(seed):
    inst = generate(10, 0.4, seed)
    sc = Scalarization(1, 1, 1, 10, 10, 100)
    opt = max(sc.score(*v) for _, v in enumerate_paths(inst))
    for p in (H.greedy_insertion(inst, sc), H.local_search(inst, sc),
              H.simulated_annealing(inst, sc, seed=seed)):
        inst.check_path(p)
        assert sc.score(*inst.evaluate(p)) <= opt + 1e-9


def test_exact_front_is_mutually_nondominated():
    front, _ = exact_front_enumeration(generate(10, 0.4, 1))
    pts = to_min([v for _, v in front])
    for i in range(len(pts)):
        for j in range(len(pts)):
            assert not dominates(pts[i], pts[j])


def test_instance_roundtrip(tmp_path):
    inst = generate(8, 0.5, 3)
    inst.to_json(tmp_path / "i.json")
    inst2 = Instance.from_json(tmp_path / "i.json")
    assert inst2.arcs == inst.arcs and inst2.profit == inst.profit


def test_generation_reproducible():
    assert generate(12, 0.3, 7).arcs == generate(12, 0.3, 7).arcs


def test_toy_pareto_front_by_hand():
    # front calculé à la main dans le notebook 05 : 014 dominé par 024, 0134 dominé par 0234
    front, n = exact_front_enumeration(toy_instance())
    assert n == 6
    assert {tuple(p) for p, _ in front} == {(0, 1, 2, 4), (0, 1, 2, 3, 4), (0, 2, 4), (0, 2, 3, 4)}


def test_exact_front_vectors_unique():
    # régression : des sommes flottantes égales ne doivent pas créer de doublons dans le front
    for seed in range(3):
        front, _ = exact_front_enumeration(generate(11, 0.35, seed, correlation=0.5))
        vals = [v for _, v in front]
        assert len(vals) == len(set(vals))


def test_weighted_sum_solutions_are_pareto():
    # avec des poids strictement positifs, l'optimum d'une somme pondérée est Pareto-optimal
    inst = generate(11, 0.35, 2, correlation=0.5)
    front, _ = exact_front_enumeration(inst)
    exact = {v for _, v in front}
    for w in [(0.5, 0.25, 0.25), (0.8, 0.1, 0.1), (0.3, 0.6, 0.1), (0.4, 0.1, 0.5)]:
        _, val, status, _ = solve_milp(inst, Scalarization(*w, 50, 50, 300))
        assert status == "Optimal" and val in exact
