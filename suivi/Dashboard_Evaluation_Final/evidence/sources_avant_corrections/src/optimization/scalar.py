"""Scalarisation commune aux méthodes exactes et heuristiques.

score(P,D,C) = wP·P/sP − wD·D/sD − wC·C/sC   (à maximiser)
sous contraintes optionnelles C <= c_max et D <= d_max (méthode epsilon-contrainte).
Les échelles sP, sD, sC normalisent les objectifs (ex. : étendue idéal–nadir).
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Scalarization:
    w_p: float = 1.0
    w_d: float = 0.0
    w_c: float = 0.0
    s_p: float = 1.0
    s_d: float = 1.0
    s_c: float = 1.0
    c_max: float = math.inf
    d_max: float = math.inf

    def feasible(self, P: float, D: float, C: float) -> bool:
        return C <= self.c_max + 1e-9 and D <= self.d_max + 1e-9

    def score(self, P: float, D: float, C: float) -> float:
        if not self.feasible(P, D, C):
            return -math.inf
        return self.w_p * P / self.s_p - self.w_d * D / self.s_d - self.w_c * C / self.s_c
