"""Plan d'expérience E2 (protocole DM2 v1.0, §8.2) : cellules, graines, générateurs. Instances ABSTRAITES."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.optimization.instance import generate_layered, generate_v2  # noqa: E402

REPLICATES = 30
CONFIRM_SEED_BASE = 2_000_000          # graines confirmatoires E2 : 2 000 000 + 1000·indice de cellule + répétition
PILOT_SEEDS = list(range(900, 930))     # graines pilote (calibrage des constantes r_cell uniquement)


def cells() -> list[dict]:
    out = []
    for n in (8, 10, 12, 14):
        for d in (0.2, 0.35, 0.5):
            if (n, d) == (14, 0.5):
                continue
            for rho in (0.0, 0.5, 0.9):
                out.append(dict(block="principal", key=f"geo_n{n}_d{d}_r{rho}", n=n, density=d, rho=rho,
                                profit_dist="uniform"))
    for q in (0.3, 0.5, 0.75, 1.0):
        for rho in (0.0, 0.5, 0.9):
            out.append(dict(block="couches", key=f"lay_q{q}_r{rho}", n=18, layers=4, width=4, q=q, rho=rho,
                            profit_dist="uniform"))
    for rho in (0.0, 0.5, 0.9):
        out.append(dict(block="robustesse", key=f"exp_n12_d0.35_r{rho}", n=12, density=0.35, rho=rho,
                        profit_dist="exponential"))
    for k, c in enumerate(out):
        c["cell_index"] = k
    return out


def make_instance(cell: dict, seed: int):
    if cell["block"] == "couches":
        return generate_layered(cell["layers"], cell["width"], cell["q"], seed, cell["rho"], cell["profit_dist"])
    return generate_v2(cell["n"], cell["density"], seed, cell["rho"], cell["profit_dist"])


PILOT_MODE = False   # True : essais d'implémentation sur graines pilote (900 + répétition), jamais confirmatoires


def confirm_seed(cell: dict, rep: int) -> int:
    if PILOT_MODE:
        return 900 + rep
    return CONFIRM_SEED_BASE + 1000 * cell["cell_index"] + rep
