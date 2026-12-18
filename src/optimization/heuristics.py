"""Heuristiques pour le problème scalarisé : glouton par insertion, recherche locale, recuit simulé.

Voisinage commun sur un chemin s–t élémentaire :
  - INSERT k entre deux sommets consécutifs (a,b) si (a,k) et (k,b) existent ;
  - REMOVE k de (a,k,b) si l'arc (a,b) existe ;
  - SWAP   (a,k,b) -> (a,k',b) si les arcs existent.
"""
from __future__ import annotations

import math
import random

from .instance import Instance
from .scalar import Scalarization
from .shortest_paths import dijkstra, path_from_pred


def neighbors(inst: Instance, path: list[int]):
    inside = set(path)
    outside = [k for k in range(inst.n) if k not in inside]
    arcs = inst.arcs
    for pos in range(len(path) - 1):
        a, b = path[pos], path[pos + 1]
        for k in outside:
            if (a, k) in arcs and (k, b) in arcs:
                yield path[: pos + 1] + [k] + path[pos + 1:]
    for pos in range(1, len(path) - 1):
        a, b = path[pos - 1], path[pos + 1]
        if (a, b) in arcs:
            yield path[:pos] + path[pos + 1:]
        for k2 in outside:
            if (a, k2) in arcs and (k2, b) in arcs:
                yield path[:pos] + [k2] + path[pos + 1:]


def _score(inst: Instance, sc: Scalarization, path: list[int]) -> float:
    return sc.score(*inst.evaluate(path))


def initial_path(inst: Instance) -> list[int]:
    """Plus court chemin en coût C (Dijkstra)."""
    dist, pred = dijkstra(inst.n, inst.arcs, inst.source)
    if math.isinf(dist[inst.target]):
        raise ValueError("t inaccessible depuis s")
    return path_from_pred(pred, inst.target)


def greedy_insertion(inst: Instance, sc: Scalarization) -> list[int]:
    """Glouton : part du plus court chemin et insère à chaque pas le sommet qui augmente
    le plus le score ; s'arrête quand aucune insertion n'améliore."""
    path = initial_path(inst)
    best = _score(inst, sc, path)
    while True:
        cand, cand_s = None, best
        inside = set(path)
        for pos in range(len(path) - 1):
            a, b = path[pos], path[pos + 1]
            for k in range(inst.n):
                if k in inside or (a, k) not in inst.arcs or (k, b) not in inst.arcs:
                    continue
                p2 = path[: pos + 1] + [k] + path[pos + 1:]
                s2 = _score(inst, sc, p2)
                if s2 > cand_s + 1e-12:
                    cand, cand_s = p2, s2
        if cand is None:
            return path
        path, best = cand, cand_s


def local_search(inst: Instance, sc: Scalarization, start: list[int] | None = None) -> list[int]:
    """Descente (meilleure amélioration) sur INSERT/REMOVE/SWAP jusqu'à un optimum local."""
    path = start or greedy_insertion(inst, sc)
    best = _score(inst, sc, path)
    while True:
        cand, cand_s = None, best
        for p2 in neighbors(inst, path):
            s2 = _score(inst, sc, p2)
            if s2 > cand_s + 1e-12:
                cand, cand_s = p2, s2
        if cand is None:
            return path
        path, best = cand, cand_s


def simulated_annealing(inst: Instance, sc: Scalarization, seed: int = 0, iters: int = 3000,
                        t0: float = 0.5, alpha: float = 0.998,
                        start: list[int] | None = None) -> list[int]:
    """Recuit simulé (Kirkpatrick et al., 1983) : accepte une dégradation Δ<0 avec proba exp(Δ/T)."""
    rng = random.Random(seed)
    cur = start or initial_path(inst)
    cur_s = _score(inst, sc, cur)
    best, best_s, T = cur, cur_s, t0
    for _ in range(iters):
        neigh = list(neighbors(inst, cur))
        if not neigh:
            break
        cand = rng.choice(neigh)
        cs = _score(inst, sc, cand)
        if cs > -math.inf:
            delta = cs - cur_s
            if delta >= 0 or cur_s == -math.inf or rng.random() < math.exp(delta / max(T, 1e-12)):
                cur, cur_s = cand, cs
                if cur_s > best_s:
                    best, best_s = cur, cur_s
        T *= alpha
    return best
