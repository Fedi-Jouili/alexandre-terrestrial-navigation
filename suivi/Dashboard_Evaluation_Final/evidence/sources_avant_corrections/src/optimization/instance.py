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


# ---------------------------------------------------------------------------------------------------------
# Protocole v2 (Audit/10_DM2_Experimental_Protocol.md v1.0) : générateurs paramétrés par la corrélation de
# population visée ρ. `generate` ci-dessus est conservé à l'identique pour reproduire la v1.
# ---------------------------------------------------------------------------------------------------------
SIGMA_U = math.sqrt(81 / 12)      # écart-type de U(1, 10)
SIGMA_EXP = 3.0                   # écart-type de 1 + Exp(moyenne 3)


def mixing_for_rho(rho: float, profit_dist: str = "uniform") -> float:
    """Coefficient de mélange c tel que corr(P, D) = rho en population, avec D = c·P + (1-c)·U, U ~ U(1,10).

    corr = c·σ_P / sqrt(c²σ_P² + (1-c)²σ_U²)  ⇒  c = ρσ_U / (σ_P·sqrt(1-ρ²) + ρσ_U).
    Pour la loi uniforme (σ_P = σ_U) : c = ρ / (ρ + sqrt(1-ρ²)).
    """
    if not 0 <= rho < 1:
        raise ValueError("0 <= rho < 1")
    if rho == 0:
        return 0.0
    sp = SIGMA_U if profit_dist == "uniform" else SIGMA_EXP
    return rho * SIGMA_U / (sp * math.sqrt(1 - rho ** 2) + rho * SIGMA_U)


def population_rho(c: float, profit_dist: str = "uniform") -> float:
    """Corrélation de population induite par un coefficient de mélange c (inverse de mixing_for_rho)."""
    sp = SIGMA_U if profit_dist == "uniform" else SIGMA_EXP
    if c == 0:
        return 0.0
    return c * sp / math.sqrt((c * sp) ** 2 + ((1 - c) * SIGMA_U) ** 2)


def empirical_rho(inst: Instance) -> float:
    """Corrélation de Pearson réalisée entre P et D sur les sommets intermédiaires (s et t exclus)."""
    mid = [i for i in range(inst.n) if i not in (inst.source, inst.target)]
    p = np.array(inst.profit)[mid]
    d = np.array(inst.difficulty)[mid]
    if len(mid) < 2 or p.std() == 0 or d.std() == 0:
        return float("nan")
    return float(np.corrcoef(p, d)[0, 1])


def generate_v2(n: int, density: float, seed: int, rho: float, profit_dist: str = "uniform") -> Instance:
    """Instance géométrique v2 : même tirage que `generate`, avec c calculé à partir de ρ."""
    inst = generate(n, density, seed, profit_dist=profit_dist, correlation=mixing_for_rho(rho, profit_dist),
                    name=f"geo_n{n}_d{density}_r{rho}_{profit_dist[:3]}_s{seed}")
    return inst


def generate_layered(layers: int, width: int, q: float, seed: int, rho: float,
                     profit_dist: str = "uniform") -> Instance:
    """Graphe en couches : s → couche 1 → … → couche L → t ; W sommets par couche.

    - s est relié à toute la couche 1, toute la couche L est reliée à t ;
    - entre couches successives, chaque arc existe avec probabilité q ; réparation : tout sommet a au moins un
      arc entrant et un arc sortant (arc ajouté vers/depuis un sommet tiré uniformément dans la couche voisine) ;
    - tout chemin s–t visite exactement L sommets intermédiaires ;
    - coordonnées : abscisse 100·ℓ/(L+1), ordonnée U(0,100) ; s = (0,50), t = (100,50) ; C = distance arrondie à 0,1 ;
    - P, D : mêmes lois que `generate`, avec c = mixing_for_rho(ρ).
    """
    rng = np.random.default_rng(seed)
    n = layers * width + 2
    s, t = 0, n - 1
    layer_nodes = [list(range(1 + l * width, 1 + (l + 1) * width)) for l in range(layers)]
    xy = [(0.0, 50.0)] + [(100 * (l + 1) / (layers + 1), float(rng.uniform(0, 100)))
                          for l in range(layers) for _ in range(width)] + [(100.0, 50.0)]
    c = mixing_for_rho(rho, profit_dist)
    P = rng.uniform(1, 10, n) if profit_dist == "uniform" else 1 + rng.exponential(3, n)
    D = c * P + (1 - c) * rng.uniform(1, 10, n)
    P[[s, t]] = 0.0
    D[[s, t]] = 0.0
    E: set[tuple[int, int]] = {(s, v) for v in layer_nodes[0]} | {(v, t) for v in layer_nodes[-1]}
    for a_layer, b_layer in zip(layer_nodes, layer_nodes[1:]):
        for u in a_layer:
            for v in b_layer:
                if rng.random() < q:
                    E.add((u, v))
        for u in a_layer:
            if not any((u, v) in E for v in b_layer):
                E.add((u, int(rng.choice(b_layer))))
        for v in b_layer:
            if not any((u, v) in E for u in a_layer):
                E.add((int(rng.choice(a_layer)), v))
    arcs = {(a, b): round(float(math.dist(xy[a], xy[b])), 1) for (a, b) in sorted(E)}
    return Instance(n=n, source=s, target=t, profit=[round(float(v), 2) for v in P],
                    difficulty=[round(float(v), 2) for v in D], arcs=arcs, coords=[tuple(map(float, p)) for p in xy],
                    name=f"lay_L{layers}_W{width}_q{q}_r{rho}_s{seed}", seed=seed)


def toy_instance() -> Instance:
    """Petit exemple fictif (5 sommets) résolu à la main dans le notebook 05."""
    arcs = {(0, 1): 2, (0, 2): 4, (1, 2): 1, (1, 3): 5, (2, 3): 2, (2, 4): 6, (3, 4): 2, (1, 4): 9}
    return Instance(n=5, source=0, target=4,
                    profit=[0, 3, 4, 6, 0], difficulty=[0, 2, 1, 5, 0],
                    arcs={k: float(v) for k, v in arcs.items()},
                    coords=[(0, 0), (1, 1), (2, 0), (3, 1), (4, 0)], name="toy_A", seed=None)
