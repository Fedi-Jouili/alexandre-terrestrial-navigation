"""Dominance de Pareto, filtrage et indicateurs (hypervolume, espacement).

Convention : tous les vecteurs sont mis sous forme « à minimiser » : (-P, D, C).
"""
from __future__ import annotations

import numpy as np


def to_min(points) -> np.ndarray:
    """(P, D, C) -> (-P, D, C)."""
    a = np.asarray(points, dtype=float).reshape(-1, 3).copy()
    a[:, 0] *= -1
    return a


def dominates(u, v) -> bool:
    """u domine v (minimisation) : u <= v partout et u < v pour au moins une composante."""
    u, v = np.asarray(u), np.asarray(v)
    return bool(np.all(u <= v) and np.any(u < v))


def nondominated_mask(points_min: np.ndarray) -> np.ndarray:
    """Masque des points non dominés (O(n^2), suffisant pour nos tailles)."""
    pts = np.asarray(points_min, dtype=float)
    n = len(pts)
    keep = np.ones(n, dtype=bool)
    for i in range(n):
        if not keep[i]:
            continue
        le = np.all(pts <= pts[i], axis=1) & np.any(pts < pts[i], axis=1)
        if le.any():
            keep[i] = False
    # doublons exacts : on n'en garde qu'un
    _, first = np.unique(pts[keep], axis=0, return_index=True)
    idx = np.flatnonzero(keep)[np.sort(first)]
    out = np.zeros(n, dtype=bool)
    out[idx] = True
    return out


def hypervolume(points_min, ref) -> float:
    """Hypervolume exact (minimisation) borné par le point de référence `ref`.

    2D : balayage ; 3D : découpage en tranches selon le 3e axe + HV 2D. O(n^2 log n).
    Les points ne dominant pas strictement `ref` sont ignorés.
    """
    pts = np.asarray(points_min, dtype=float)
    ref = np.asarray(ref, dtype=float)
    pts = pts[np.all(pts < ref, axis=1)]
    if len(pts) == 0:
        return 0.0
    pts = pts[nondominated_mask(pts)]
    d = pts.shape[1]
    if d == 1:
        return float(ref[0] - pts[:, 0].min())
    if d == 2:
        p = pts[np.argsort(pts[:, 0])]
        hv, best_y = 0.0, ref[1]
        for k in range(len(p)):
            x_next = p[k + 1, 0] if k + 1 < len(p) else ref[0]
            best_y = min(best_y, p[k, 1])
            hv += (x_next - p[k, 0]) * (ref[1] - best_y)
        return float(hv)
    if d == 3:
        p = pts[np.argsort(pts[:, 2])]
        hv = 0.0
        for k in range(len(p)):
            z_next = p[k + 1, 2] if k + 1 < len(p) else ref[2]
            if z_next > p[k, 2]:
                hv += hypervolume(p[: k + 1, :2], ref[:2]) * (z_next - p[k, 2])
        return float(hv)
    raise ValueError("dimension non gérée")


def spacing(points_min) -> float:
    """Métrique d'espacement de Schott (1995) : écart-type des distances L1 au plus proche voisin.
    0 = front parfaitement régulier. Non définie (nan) pour moins de 2 points."""
    p = np.asarray(points_min, dtype=float)
    if len(p) < 2:
        return float("nan")
    dist = np.abs(p[:, None, :] - p[None, :, :]).sum(-1)
    np.fill_diagonal(dist, np.inf)
    d = dist.min(1)
    return float(np.sqrt(((d - d.mean()) ** 2).sum() / (len(p) - 1)))
