"""Programmes linéaires du modèle du projet, écrits pour le simplexe pédagogique (recentrage RO, DM-RO).

Pour un graphe SANS CIRCUIT (l'exemple jouet du notebook 05) : un flot unitaire de s à t est une combinaison de
chemins, et « visiter le sommet v » vaut la somme des flots entrant en v. Les contraintes MTZ du PLNE général
(notebook 05) sont alors inutiles : il n'y a pas de sous-tour possible.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

from .instance import Instance
from .simplex import LP, F


def arcs_of(inst: Instance) -> list:
    return list(inst.arcs)


def arc_names(inst: Instance) -> list:
    return [f"x{i}{j}" for (i, j) in arcs_of(inst)]


def incidence_matrix(inst: Instance) -> list:
    """Matrice d'incidence sommets × arcs : +1 si l'arc entre dans le sommet, -1 s'il en sort."""
    A = arcs_of(inst)
    return [[(1 if j == v else -1 if i == v else 0) for (i, j) in A] for v in range(inst.n)]


def _flow_rows(inst: Instance):
    """Conservation du flot pour tout sommet sauf s (ligne redondante) : entrant − sortant = 1 en t, 0 ailleurs."""
    M = incidence_matrix(inst)
    rows = [M[v] for v in range(inst.n) if v != inst.source]
    b = [1 if v == inst.target else 0 for v in range(inst.n) if v != inst.source]
    names = [f"flot {v}" for v in range(inst.n) if v != inst.source]
    return rows, b, names


def shortest_path_lp(inst: Instance) -> LP:
    """min Σ C_a x_a s.c. conservation du flot (égalités), x ≥ 0."""
    rows, b, names = _flow_rows(inst)
    return LP(c=[inst.arcs[a] for a in arcs_of(inst)], A=rows, senses=["="] * len(rows), b=b,
              maximize=False, var_names=arc_names(inst), row_names=names)


def epsilon_lp(inst: Instance, d_max) -> LP:
    """Relaxation linéaire de « max P s.c. D ≤ d_max » (ε-contrainte) : P et D portés par les arcs entrants."""
    A = arcs_of(inst)
    rows, b, names = _flow_rows(inst)
    rows = rows + [[inst.difficulty[j] for (_, j) in A]]
    return LP(c=[inst.profit[j] for (_, j) in A], A=rows, senses=["="] * len(b) + ["<="], b=b + [d_max],
              maximize=True, var_names=arc_names(inst), row_names=names + [f"D ≤ {d_max:g}"])


def path_from_flow(inst: Instance, x) -> list | None:
    """Chemin s → t porté par un flot entier (None si le flot est fractionnaire)."""
    if any(F(v).denominator != 1 for v in x):
        return None
    nxt = {i: j for (i, j), v in zip(arcs_of(inst), x) if v == 1}
    path = [inst.source]
    while path[-1] != inst.target:
        path.append(nxt[path[-1]])
    return path


def gains_exact(F_vals, r) -> list:
    """Gains normalisés exacts g = (P/r_P, -D/r_D, -C/r_C)."""
    return [(Fraction(P) / F(r[0]), -Fraction(D) / F(r[1]), -Fraction(C) / F(r[2])) for P, D, C in F_vals]


def supported_lp(g_p, rivals: dict) -> LP:
    """Le chemin p est-il optimal pour une pondération strictement positive ?
    max z s.c. w·(g_q − g_p) ≤ 0 pour chaque rival q ; z ≤ w_k (k = P, D, C) ; w_P + w_D + w_C = 1 ; w, z ≥ 0.
    Optimum z* > 0 : p est supporté et w* en donne une pondération. Inadmissible : aucune pondération (même au
    bord du triangle) ne rend p optimal."""
    rows, names = [], []
    for name, g_q in rivals.items():
        rows.append([F(g_q[k]) - F(g_p[k]) for k in range(3)] + [0])
        names.append(f"{name} pas meilleur")
    for k, lab in enumerate(("P", "D", "C")):
        r = [0, 0, 0, 1]
        r[k] = -1
        rows.append(r)
        names.append(f"z ≤ w_{lab}")
    rows.append([1, 1, 1, 0])
    names.append("somme des poids")
    return LP(c=[0, 0, 0, 1], A=rows, senses=["<="] * (len(rows) - 1) + ["="], b=[0] * (len(rows) - 1) + [1],
              maximize=True, var_names=["w_P", "w_D", "w_C", "z"], row_names=names)


def toy_paths(inst: Instance) -> dict:
    """Tous les chemins s–t de l'instance (petite), avec (P, D, C) exacts."""
    from .exact import enumerate_paths
    return {"-".join(map(str, p)): v for p, v in enumerate_paths(inst)}
