"""Instances synthétiques du problème tri-objectif de chemin élémentaire s–t.

Modèle : graphe orienté G=(V,A), sommet de départ s, sommet d'arrivée t.
Chaque sommet i porte P_i >= 0 (profit) et D_i >= 0 (difficulté) ; chaque arc (i,j)
porte C_ij > 0 (coût de déplacement). s et t ont P = D = 0 par convention.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np

SYNTHETIC_TAG = "SYNTHETIC — instance abstraite générée aléatoirement, sans valeur historique"


@dataclass
class Instance:
    n: int
    source: int
    target: int
    profit: list[float]
    difficulty: list[float]
    arcs: dict[tuple[int, int], float]
    coords: list[tuple[float, float]] = field(default_factory=list)
    name: str = "instance"
    seed: int | None = None
    tag: str = SYNTHETIC_TAG

    # ---- objectifs -------------------------------------------------------
    def evaluate(self, path: list[int]) -> tuple[float, float, float]:
        """Retourne (P, D, C) d'un chemin ; lève ValueError s'il est inadmissible."""
        self.check_path(path)
        P = sum(self.profit[i] for i in path)
        D = sum(self.difficulty[i] for i in path)
        C = sum(self.arcs[(a, b)] for a, b in zip(path, path[1:]))
        # arrondi à 1e-6 : deux sommes mathématiquement égales doivent donner le même vecteur
        return round(P, 6), round(D, 6), round(C, 6)

    def check_path(self, path: list[int]) -> None:
        if not path or path[0] != self.source or path[-1] != self.target:
            raise ValueError("le chemin doit aller de s à t")
        if len(set(path)) != len(path):
            raise ValueError("chemin non élémentaire (sommet répété)")
        for a, b in zip(path, path[1:]):
            if (a, b) not in self.arcs:
                raise ValueError(f"arc inexistant ({a},{b})")

    def successors(self) -> dict[int, list[int]]:
        succ: dict[int, list[int]] = {i: [] for i in range(self.n)}
        for a, b in self.arcs:
            succ[a].append(b)
        return succ

    # ---- persistance -----------------------------------------------------
    def to_json(self, path: Path) -> None:
        d = asdict(self)
        d["arcs"] = [[a, b, c] for (a, b), c in self.arcs.items()]
        Path(path).write_text(json.dumps(d, indent=1), encoding="utf-8")

    @classmethod
    def from_json(cls, path: Path) -> "Instance":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        d["arcs"] = {(a, b): c for a, b, c in d["arcs"]}
        d["coords"] = [tuple(x) for x in d["coords"]]
        return cls(**d)


def generate(n: int, density: float = 0.5, seed: int = 0, profit_dist: str = "uniform",
             correlation: float = 0.0, name: str | None = None) -> Instance:
    """Génère une instance géométrique aléatoire reproductible.

    - sommets placés uniformément dans [0,100]^2 ; s = 0, t = n-1 ;
    - arc (i,j) conservé avec probabilité `density` (les deux sens sont tirés séparément),
      plus une chaîne 0→1→…→n-1 garantissant l'existence d'un chemin s–t ;
    - C_ij = distance euclidienne arrondie à 0,1 ;
    - P_i ~ U(1,10) ou Exp ; D_i = corrélation·P_i + (1-corrélation)·U(1,10) (conflit réglable).
    """
    if n < 2:
        raise ValueError("n >= 2")
    rng = np.random.default_rng(seed)
    xy = rng.uniform(0, 100, size=(n, 2))
    if profit_dist == "uniform":
        P = rng.uniform(1, 10, n)
    elif profit_dist == "exponential":
        P = 1 + rng.exponential(3, n)
    else:
        raise ValueError(profit_dist)
    D = correlation * P + (1 - correlation) * rng.uniform(1, 10, n)
    P[[0, n - 1]] = 0.0
    D[[0, n - 1]] = 0.0
    arcs: dict[tuple[int, int], float] = {}
    for i in range(n):
        for j in range(n):
            if i == j or j == 0 or i == n - 1:
                continue  # aucun arc entrant en s, aucun arc sortant de t
            if j == i + 1 or rng.random() < density:
                arcs[(i, j)] = round(float(math.dist(xy[i], xy[j])), 1)
    return Instance(n=n, source=0, target=n - 1,
                    profit=[round(float(v), 2) for v in P],
                    difficulty=[round(float(v), 2) for v in D],
                    arcs=arcs, coords=[tuple(map(float, p)) for p in xy],
                    name=name or f"syn_n{n}_d{density}_s{seed}", seed=seed)


def toy_instance() -> Instance:
    """Petit exemple fictif (5 sommets) résolu à la main dans le notebook 05."""
    arcs = {(0, 1): 2, (0, 2): 4, (1, 2): 1, (1, 3): 5, (2, 3): 2, (2, 4): 6, (3, 4): 2, (1, 4): 9}
    return Instance(n=5, source=0, target=4,
                    profit=[0, 3, 4, 6, 0], difficulty=[0, 2, 1, 5, 0],
                    arcs={k: float(v) for k, v in arcs.items()},
                    coords=[(0, 0), (1, 1), (2, 0), (3, 1), (4, 0)], name="toy_A", seed=None)
