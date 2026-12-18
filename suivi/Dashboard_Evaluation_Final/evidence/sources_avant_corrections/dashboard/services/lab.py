"""Calculs rapides et bornés des démonstrations, sur de PETITS graphes abstraits sans lien avec des lieux réels.

Mêmes définitions que le reste du projet : dominance, efficacité et régions W(p) de src/optimization/testability,
verdicts sous incertitude par la Proposition 1 (BoxEvaluator). Les graphes sont énumérés exhaustivement, ce qui
n'est possible que parce qu'ils sont petits : au-delà de MAX_PATHS chemins, l'instance est refusée.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import streamlit as st

from src.optimization import testability as T
from src.optimization.instance import generate_v2, toy_instance

MAX_PATHS = 600

# Instances proposées : le graphe jouet du notebook 05 et quelques graphes géométriques générés (graines fixes).
CATALOG = {
    "Graphe jouet (notebook 05) — 5 sommets": ("toy", None),
    "Graphe abstrait A — 8 sommets, densité 0,35": ("gen", (8, 0.35, 11, 0.5)),
    "Graphe abstrait B — 9 sommets, densité 0,35": ("gen", (9, 0.35, 21, 0.0)),
    "Graphe abstrait C — 10 sommets, densité 0,3 (valeur et difficulté corrélées)": ("gen", (10, 0.30, 31, 0.9)),
}


def make(name: str):
    kind, args = CATALOG[name]
    if kind == "toy":
        return toy_instance()
    n, d, seed, rho = args
    return generate_v2(n, d, seed, rho=rho)


@dataclass
class Analysis:
    inst: object
    paths: list
    F: np.ndarray          # (P, D, C) de chaque chemin
    eff: np.ndarray        # indices des chemins efficaces
    r: np.ndarray          # normalisation : étendue de chaque critère sur l'ensemble efficace
    G: np.ndarray          # gains normalisés des chemins efficaces
    supported: np.ndarray  # booléen, aligné sur eff
    polys: list            # régions W(p) des chemins efficaces (coordonnées w_D, w_C)
    areas: np.ndarray      # aire relative de chaque région


@st.cache_data(show_spinner=False)
def analyse(name: str) -> Analysis:
    inst = make(name)
    ps = T.enumerate_paths_r2(inst, limit=MAX_PATHS)
    F = ps.true_objectives()
    eff = np.flatnonzero(T.efficient_mask(F))
    Fe = F[eff]
    r = np.where(np.ptp(Fe, axis=0) > 0, np.ptp(Fe, axis=0), 1.0)
    G = T.gains(Fe, r)
    supported = np.array([T.is_supported(np.delete(G, k, axis=0), G[k]) for k in range(len(eff))])
    probs, polys, _ = T.ows_choice_probabilities(G, eff, T.lex_rank([ps.paths[i] for i in eff]))
    areas = np.array([T.area_rel(p) for p in polys])
    return Analysis(inst, list(ps.paths), F, eff, r, G, supported, polys, areas)


def normalise(w) -> np.ndarray:
    w = np.clip(np.asarray(w, float), 0, None)
    return np.ones(3) / 3 if w.sum() == 0 else w / w.sum()


def admissible(a: Analysis, b_d: float, b_c: float) -> np.ndarray:
    return (a.F[:, 1] <= b_d + 1e-9) & (a.F[:, 2] <= b_c + 1e-9)


def best_weighted(a: Analysis, w, mask=None) -> int | None:
    """Chemin de meilleur score w·g parmi les admissibles (même normalisation r que les régions W)."""
    idx = np.flatnonzero(mask) if mask is not None else np.arange(len(a.F))
    if len(idx) == 0:
        return None
    score = T.gains(a.F[idx], a.r) @ normalise(w)
    best = score.max()
    cand = idx[score >= best - 1e-12]
    return int(min(cand, key=lambda i: a.paths[i]))


def best_epsilon(a: Analysis, b_d: float, b_c: float) -> int | None:
    """ε-contrainte : max P sous D ≤ b_D et C ≤ b_C, puis min D, min C, plus petite suite de sommets."""
    idx = np.flatnonzero(admissible(a, b_d, b_c))
    if len(idx) == 0:
        return None
    R = np.round(a.F, 7)
    return int(min(idx, key=lambda i: (-R[i, 0], R[i, 1], R[i, 2], a.paths[i])))


def region_of(a: Analysis, path_index: int):
    """Région W(p) d'un chemin quelconque : vide s'il n'est pas efficace ou pas supporté."""
    k = np.flatnonzero(a.eff == path_index)
    if len(k) == 0:
        return [], 0.0, False
    k = int(k[0])
    return a.polys[k], float(a.areas[k]), bool(a.supported[k])


@st.cache_data(show_spinner=False)
def several_decisions(names: tuple, w: tuple) -> list[dict]:
    """Même décideur (mêmes poids w) dans plusieurs situations : choix, régions et intersection cumulée."""
    poly = list(T.TRI)
    out = []
    for nm in names:
        a = analyse(nm)
        i = best_weighted(a, w)
        reg, area, _ = region_of(a, i)
        poly = T.region(a.G, T.gains(a.F[i:i + 1], a.r)[0], poly)
        out.append(dict(instance=nm, chemin="-".join(map(str, a.paths[i])), aire_seule=area, region=reg,
                        intersection=list(poly), aire_intersection=T.area_rel(poly) if poly else 0.0))
    return out


@st.cache_data(show_spinner=False)
def toy_verdicts(eps: float, uncertain: tuple = ("P", "D", "C")) -> list[dict]:
    """Verdicts N / P / D (Proposition 1) des chemins du graphe jouet quand les paramètres choisis sont connus à
    ±eps près (boîte symétrique autour de la vraie valeur : H1–H4 vérifiées par construction)."""
    inst = toy_instance()
    ps = T.enumerate_paths_r2(inst)
    b = T.exact_box(ps)
    lo, hi = 1 - eps, 1 + eps
    if "P" in uncertain:
        b.Plo, b.Phi = b.Plo * lo, b.Phi * hi
    if "D" in uncertain:
        b.Dlo, b.Dhi = b.Dlo * lo, b.Dhi * hi
    if "C" in uncertain:
        b.Clo, b.Chi = b.Clo * lo, b.Chi * hi
    ev = T.BoxEvaluator(ps, b)
    F = ps.true_objectives()
    emask = T.efficient_mask(F)
    return [dict(chemin="-".join(map(str, p)), P=F[i, 0], D=F[i, 1], C=F[i, 2], efficace=bool(emask[i]),
                 verdict=ev.verdict(i)) for i, p in enumerate(ps.paths)]


def myopic_index(a: Analysis, w) -> int | None:
    """Chemin d'un décideur myope (M-MYOPE d'E2) : à chaque sommet, meilleur gain immédiat pour les poids w."""
    path = T.myopic_path(a.inst, normalise(w), a.r)
    return next((i for i, p in enumerate(a.paths) if tuple(p) == tuple(path)), None)


def dominators(a: Analysis, i: int) -> list[int]:
    """Chemins qui dominent le chemin i (au moins aussi bons sur P, D, C, strictement meilleurs sur l'un)."""
    return [j for j in range(len(a.F)) if j != i and T.dominates(a.F[j], a.F[i])]
