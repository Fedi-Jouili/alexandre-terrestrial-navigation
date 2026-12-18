"""Testabilité de l'optimalité (protocole DM2 v1.0, famille E2) — instances ABSTRAITES uniquement.

Contenu :
- énumération des chemins élémentaires s–t avec les probabilités exactes du modèle nul R2 (marche aléatoire
  évitant les impasses) ;
- filtrage de l'ensemble efficace (dominance de Pareto : au moins aussi bon partout, strictement meilleur sur un
  critère) ;
- verdicts « possiblement / nécessairement efficace » par scénarios extrêmes (Proposition 1, calcul par
  annulation : seules les colonnes des éléments du chemin testé changent) ;
- régions de préférences compatibles W(p) dans le simplexe des poids : polygone exact (découpage de
  Sutherland–Hodgman), aire relative, diamètre, dimension (vide / point / segment / surface) ;
- programmes linéaires : solution supportée (poids strictement positifs) et écart d'optimalité minimal δ_W ;
- décideurs simulés : O-WS, O-EPS, M-MYOPE, R1, R2.

Conventions : critères F = (P, D, C), P à maximiser, D et C à minimiser ; gains g = (P/r_P, -D/r_D, -C/r_C) avec
une normalisation r FIXE ; poids w = (w_P, w_D, w_C) ∈ Δ ; coordonnées planes du simplexe : (w_D, w_C).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linprog

from .instance import Instance

TOL = 1e-9          # tolérance de comparaison des critères (valeurs arrondies à 1e-2 / 1e-1 en entrée)
GEO_TOL = 1e-12     # tolérance géométrique du découpage
TRI = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]  # simplexe en coordonnées (w_D, w_C)


# =====================================================================================================
# 1. Énumération + probabilités de R2
# =====================================================================================================
@dataclass
class PathSet:
    inst: Instance
    paths: list[tuple[int, ...]]
    arcs: list[tuple[int, int]]
    N: np.ndarray            # |𝒫| × n, incidence sommets (uint8, ordre Fortran : colonnes contiguës)
    A: np.ndarray            # |𝒫| × m, incidence arcs
    pi_r2: np.ndarray        # probabilité de chaque chemin sous R2
    index: dict = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.paths)

    def objectives(self, P, D, C) -> np.ndarray:
        return np.column_stack([self.N @ np.asarray(P, float), self.N @ np.asarray(D, float),
                                self.A @ np.asarray(C, float)])

    def true_objectives(self) -> np.ndarray:
        return self.objectives(self.inst.profit, self.inst.difficulty, [self.inst.arcs[a] for a in self.arcs])


def admissible_successors(succ, u: int, visited_mask: int, t: int, cache: dict) -> list[int]:
    """K(u, S) : successeurs v ∉ S depuis lesquels t reste accessible sans repasser par S (t compris)."""
    key = (u, visited_mask)
    if key in cache:
        return cache[key]
    out = []
    for v in succ[u]:
        if (visited_mask >> v) & 1:
            continue
        if v == t:
            out.append(v)
            continue
        blocked = visited_mask | (1 << v)
        stack, seen, ok = [v], blocked, False
        while stack and not ok:
            x = stack.pop()
            for y in succ[x]:
                if y == t:
                    ok = True
                    break
                if not (seen >> y) & 1:
                    seen |= 1 << y
                    stack.append(y)
        if ok:
            out.append(v)
    cache[key] = out
    return out


def enumerate_paths_r2(inst: Instance, limit: int = 2_000_000) -> PathSet:
    """Tous les chemins élémentaires s–t et leur probabilité exacte sous R2 (π(p) = Π 1/|K(u_j, S_j)|).

    Le parcours ne suit que des successeurs admissibles : il énumère exactement tous les chemins élémentaires
    (tout préfixe d'un tel chemin a son successeur dans K) et ne visite aucune impasse.
    """
    succ = {i: sorted(v) for i, v in inst.successors().items()}
    s, t = inst.source, inst.target
    cache: dict = {}
    paths, probs = [], []
    stack = [(s, 1 << s, (s,), 1.0)]
    while stack:
        u, mask, path, pr = stack.pop()
        if u == t:
            paths.append(path)
            probs.append(pr)
            if len(paths) > limit:
                raise RuntimeError("au-delà de la limite d'énumération")
            continue
        K = admissible_successors(succ, u, mask, t, cache)
        for v in K:
            stack.append((v, mask | (1 << v), path + (v,), pr / len(K)))
    arcs = list(inst.arcs)
    ai = {a: k for k, a in enumerate(arcs)}
    N = np.zeros((len(paths), inst.n), dtype=np.uint8, order="F")
    A = np.zeros((len(paths), len(arcs)), dtype=np.uint8, order="F")
    for r, p in enumerate(paths):
        N[r, list(p)] = 1
        A[r, [ai[a] for a in zip(p, p[1:])]] = 1
    return PathSet(inst, paths, arcs, N, A, np.array(probs), {p: k for k, p in enumerate(paths)})


# =====================================================================================================
# 2. Dominance et ensemble efficace
# =====================================================================================================
def dominates(a, b, tol: float = TOL) -> bool:
    """a domine b : au moins aussi bon sur les trois critères et strictement meilleur sur au moins un."""
    return (a[0] >= b[0] - tol and a[1] <= b[1] + tol and a[2] <= b[2] + tol
            and (a[0] > b[0] + tol or a[1] < b[1] - tol or a[2] < b[2] - tol))


def efficient_mask(F: np.ndarray, tol: float = TOL) -> np.ndarray:
    """Masque de l'ensemble efficace. Tri lexicographique (P décroissant, D, C croissants) : tout dominateur
    possible d'un point est placé avant lui ; il suffit de le comparer aux points efficaces déjà trouvés
    (transitivité). Coût O(|𝒫|·|E|)."""
    # tri sur des valeurs arrondies (des sommes égales en théorie peuvent différer de 1e-15) ; par sécurité, un
    # point retenu est retiré si un point examiné plus tard le domine (possible seulement à la tolérance près)
    R = np.round(F, 7)
    order = np.lexsort((R[:, 2], R[:, 1], -R[:, 0]))
    mask = np.zeros(len(F), bool)
    E = np.empty((0, 3))
    Eidx: list[int] = []
    for i in order:
        f = F[i]
        if len(E):
            ge = (E[:, 0] >= f[0] - tol) & (E[:, 1] <= f[1] + tol) & (E[:, 2] <= f[2] + tol)
            st = (E[:, 0] > f[0] + tol) | (E[:, 1] < f[1] - tol) | (E[:, 2] < f[2] - tol)
            if (ge & st).any():
                continue
            ge2 = (f[0] >= E[:, 0] - tol) & (f[1] <= E[:, 1] + tol) & (f[2] <= E[:, 2] + tol)
            st2 = (f[0] > E[:, 0] + tol) | (f[1] < E[:, 1] - tol) | (f[2] < E[:, 2] - tol)
            beaten = ge2 & st2
            if beaten.any():
                for k in np.flatnonzero(beaten):
                    mask[Eidx[k]] = False
                keep = ~beaten
                E = E[keep]
                Eidx = [e for e, kp in zip(Eidx, keep) if kp]
        mask[i] = True
        E = np.vstack([E, f])
        Eidx.append(i)
    return mask


def is_efficient(F: np.ndarray, i: int, tol: float = TOL) -> bool:
    f = F[i]
    ge = (F[:, 0] >= f[0] - tol) & (F[:, 1] <= f[1] + tol) & (F[:, 2] <= f[2] + tol)
    st = (F[:, 0] > f[0] + tol) | (F[:, 1] < f[1] - tol) | (F[:, 2] < f[2] - tol)
    d = ge & st
    d[i] = False
    return not d.any()


# =====================================================================================================
# 3. Incertitude par boîtes — Proposition 1
# =====================================================================================================
@dataclass
class Box:
    """Bornes par paramètre : P et D par sommet, C par arc (dans l'ordre de PathSet.arcs)."""
    Plo: np.ndarray
    Phi: np.ndarray
    Dlo: np.ndarray
    Dhi: np.ndarray
    Clo: np.ndarray
    Chi: np.ndarray

    def check(self):
        for lo, hi in ((self.Plo, self.Phi), (self.Dlo, self.Dhi), (self.Clo, self.Chi)):
            assert np.all(lo <= hi + 1e-12), "borne basse > borne haute"


class BoxEvaluator:
    """Évalue les verdicts possible / nécessaire pour chaque chemin d'un PathSet sous une boîte.

    Par annulation (Lemme 1), sous θ⁺(i) : N@P = N@P_lo + N[:, V(i)] @ (P_hi - P_lo)[V(i)], etc. Seules les
    colonnes des éléments de i interviennent dans la correction.
    """

    def __init__(self, ps: PathSet, box: Box):
        box.check()
        self.ps, self.b = ps, box
        if not hasattr(ps, "_Nf"):   # copies réelles, stockées par colonnes (cache partagé entre évaluateurs)
            ps._Nf = np.asfortranarray(ps.N, dtype=np.float64)
            ps._Af = np.asfortranarray(ps.A, dtype=np.float64)
        N, A = ps._Nf, ps._Af
        self.Nf, self.Af = N, A
        self.NPlo, self.NPhi = N @ box.Plo, N @ box.Phi
        self.NDlo, self.NDhi = N @ box.Dlo, N @ box.Dhi
        self.AClo, self.AChi = A @ box.Clo, A @ box.Chi
        self.dP, self.dD, self.dC = box.Phi - box.Plo, box.Dhi - box.Dlo, box.Chi - box.Clo
        self.nodes = [np.array(p) for p in ps.paths]
        ai = {a: k for k, a in enumerate(ps.arcs)}
        self.arcidx = [np.array([ai[a] for a in zip(p, p[1:])]) for p in ps.paths]

    def scenario(self, i: int, favorable: bool) -> np.ndarray:
        v, a = self.nodes[i], self.arcidx[i]
        corrP, corrD, corrC = self._colsum(self.Nf, v, self.dP), self._colsum(self.Nf, v, self.dD), \
            self._colsum(self.Af, a, self.dC)
        if favorable:   # θ⁺(i) : P haut / D bas sur i, l'inverse ailleurs ; C bas sur i, haut ailleurs
            return np.column_stack([self.NPlo + corrP, self.NDhi - corrD, self.AChi - corrC])
        return np.column_stack([self.NPhi - corrP, self.NDlo + corrD, self.AClo + corrC])

    @staticmethod
    def _colsum(M, cols, d):
        out = np.zeros(M.shape[0])
        for j in cols:
            if d[j] != 0:
                out += d[j] * M[:, j]
        return out

    def verdict(self, i: int) -> str:
        """'N' nécessairement efficace, 'P' possiblement seulement, 'D' nécessairement dominé."""
        if not is_efficient(self.scenario(i, True), i):
            return "D"
        return "N" if is_efficient(self.scenario(i, False), i) else "P"


def exact_box(ps: PathSet) -> Box:
    inst = ps.inst
    P, D = np.array(inst.profit, float), np.array(inst.difficulty, float)
    C = np.array([inst.arcs[a] for a in ps.arcs], float)
    return Box(P, P.copy(), D, D.copy(), C, C.copy())


def unbounded_M(known_mass: float) -> float:
    """M au-delà du seuil M* du Corollaire 5 (M* ≤ somme des grandeurs connues) : verdicts indépendants de M."""
    return 10.0 * (known_mass + 1.0)


# =====================================================================================================
# 4. Région compatible W(p)
# =====================================================================================================
def gains(F: np.ndarray, r) -> np.ndarray:
    r = np.asarray(r, float)
    return np.column_stack([F[:, 0] / r[0], -F[:, 1] / r[1], -F[:, 2] / r[2]])


def clip(poly, a0, a1, a2, tol=GEO_TOL):
    """Garde la partie du polygone où a0 + a1·x + a2·y ≥ 0 (x = w_D, y = w_C)."""
    out = []
    f = lambda q: a0 + a1 * q[0] + a2 * q[1]  # noqa: E731
    for k in range(len(poly)):
        P1, P2 = poly[k], poly[(k + 1) % len(poly)]
        f1, f2 = f(P1), f(P2)
        if f1 >= -tol:
            out.append(P1)
        if (f1 >= -tol) != (f2 >= -tol):
            tt = f1 / (f1 - f2)
            out.append((P1[0] + tt * (P2[0] - P1[0]), P1[1] + tt * (P2[1] - P1[1])))
    return out


def region(G: np.ndarray, gi: np.ndarray, poly=None):
    """W = {w ∈ Δ : w·(g_i - g_j) ≥ 0 ∀ j} pour les lignes j de G. w·a = a_P + (a_D - a_P) w_D + (a_C - a_P) w_C."""
    poly = list(TRI) if poly is None else poly
    for gj in G:
        a = gi - gj
        poly = clip(poly, a[0], a[1] - a[0], a[2] - a[0])
        if not poly:
            return []
    return poly


def _dedup(poly, tol=1e-9):
    out = []
    for q in poly:
        if not any(abs(q[0] - o[0]) <= tol and abs(q[1] - o[1]) <= tol for o in out):
            out.append(q)
    return out


def area_rel(poly) -> float:
    """Aire relative au simplexe (aire du triangle (w_D, w_C) = 1/2)."""
    if len(poly) < 3:
        return 0.0
    x, y = np.array(poly).T
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 0.5)


def to_w(q) -> np.ndarray:
    return np.array([1 - q[0] - q[1], q[0], q[1]])


def diameter(poly) -> float:
    """Plus grande distance euclidienne entre deux vecteurs de poids compatibles (dans ℝ³)."""
    pts = [to_w(q) for q in _dedup(poly)]
    if len(pts) < 2:
        return 0.0
    return float(max(np.linalg.norm(a - b) for k, a in enumerate(pts) for b in pts[k + 1:]))


def dimension(poly) -> str:
    """'vide', 'point', 'segment' (aire nulle, non vide) ou 'surface' (dimension complète)."""
    pts = _dedup(poly)
    if not pts:
        return "vide"
    if len(pts) == 1:
        return "point"
    return "surface" if area_rel(pts) > 1e-10 else "segment"


def inside(poly, q, tol=1e-9) -> bool:
    """Point q dans un polygone convexe orienté (sens trigonométrique, conservé par le découpage)."""
    pts = _dedup(poly)
    if not pts:
        return False
    if len(pts) == 1:
        return abs(pts[0][0] - q[0]) <= 1e-7 and abs(pts[0][1] - q[1]) <= 1e-7
    if len(pts) == 2 or area_rel(pts) <= 1e-10:
        # segment : distance au segment le plus long
        a, b = max(((u, v) for k, u in enumerate(pts) for v in pts[k + 1:]),
                   key=lambda uv: (uv[0][0] - uv[1][0]) ** 2 + (uv[0][1] - uv[1][1]) ** 2)
        ab = np.subtract(b, a)
        tt = np.clip(np.dot(np.subtract(q, a), ab) / np.dot(ab, ab), 0, 1)
        return float(np.linalg.norm(np.subtract(q, np.add(a, tt * ab)))) <= 1e-7
    return all((pts[k][0] - q[0]) * (pts[(k + 1) % len(pts)][1] - q[1])
               - (pts[k][1] - q[1]) * (pts[(k + 1) % len(pts)][0] - q[0]) >= -tol for k in range(len(pts)))


def supported_margin(G: np.ndarray, gi: np.ndarray) -> float:
    """max z s.c. w·(g_i - g_j) ≥ 0 ∀j, w_k ≥ z, Σw = 1. Supporté (poids strictement positifs) ⇔ z* > TOL.
    Renvoie -1 si aucun poids de Δ ne rend i optimal."""
    diff = gi[None, :] - G
    if len(diff) == 0:
        return 1 / 3
    A_ub = np.vstack([np.column_stack([-diff, np.zeros(len(diff))]),
                      np.column_stack([-np.eye(3), np.ones(3)])])
    b_ub = np.zeros(len(A_ub))
    res = linprog(c=[0, 0, 0, -1], A_ub=A_ub, b_ub=b_ub, A_eq=[[1, 1, 1, 0]], b_eq=[1],
                  bounds=[(0, 1)] * 3 + [(-1, 1)], method="highs")
    return float(-res.fun) if res.status == 0 else -1.0


def is_supported(G: np.ndarray, gi: np.ndarray) -> bool:
    return supported_margin(G, gi) > TOL


def delta_w(G: np.ndarray, gi: np.ndarray) -> float:
    """δ_W = min_{w∈Δ} max_j w·(g_j - g_i) ≥ 0 ; nul ⇔ W(i) ≠ ∅ (écart d'optimalité minimal, optimisation
    inverse approchée)."""
    if len(G) == 0:      # aucun rival (ensemble efficace réduit à un chemin) : δ_W = 0 (amendement A1)
        return 0.0
    diff = G - gi[None, :]
    A_ub = np.column_stack([diff, -np.ones(len(diff))])
    res = linprog(c=[0, 0, 0, 1], A_ub=A_ub, b_ub=np.zeros(len(diff)), A_eq=[[1, 1, 1, 0]], b_eq=[1],
                  bounds=[(0, 1)] * 3 + [(None, None)], method="highs")
    return max(0.0, float(res.fun))


# =====================================================================================================
# 5. Décideurs simulés
# =====================================================================================================
def lex_rank(paths) -> np.ndarray:
    """Rang de chaque chemin dans l'ordre lexicographique des suites de sommets (rang[i] pour le chemin d'indice i).
    L'énumération par pile ne suit pas cet ordre ; or le protocole (§8.3) départage O-WS par la plus petite suite."""
    order = sorted(range(len(paths)), key=lambda i: paths[i])
    rank = np.empty(len(paths), dtype=np.int64)
    rank[order] = np.arange(len(paths))
    return rank


def twin_masks(V: np.ndarray, keys: np.ndarray, tol: float = TOL) -> np.ndarray:
    """Vrai pour la ligne k si une autre ligne j a le même vecteur (à tol près) et une plus petite clé de départage.
    Les données d'entrée étant arrondies (1e-2 / 1e-1), deux chemins distincts peuvent avoir exactement les mêmes
    critères (« jumeaux ») ; leurs sommes ne diffèrent alors que par le bruit flottant (~1e-14)."""
    V = np.asarray(V, float)
    keys = np.asarray(keys)
    later = np.zeros(len(V), bool)
    for k in range(len(V)):
        same = np.all(np.abs(V - V[k]) <= tol, axis=1)
        same[k] = False
        later[k] = bool(np.any(keys[same] < keys[k]))
    return later


def ows_choice_probabilities(Ge: np.ndarray, eff_idx: np.ndarray, rank=None):
    """O-WS, w ~ Dirichlet(1,1,1) : P(choisir p) = aire relative de W(p). Exact.
    Jumeaux (même vecteur de critères) : leurs régions W sont identiques ; comme dans ows_choose, l'égalité revient
    au plus petit rang (`rank`, aligné sur eff_idx : rang lexicographique de la suite de sommets, protocole §8.3 ;
    par défaut l'indice de chemin) ; les autres jumeaux ont une probabilité nulle (amendement A7). Les polygones et
    dimensions restent ceux de la définition géométrique de W(p).
    Renvoie (probas, polygones, dimensions) indexés comme eff_idx."""
    probs, polys, dims = [], [], []
    for k in range(len(eff_idx)):
        others = np.delete(Ge, k, axis=0)
        poly = region(others, Ge[k])
        polys.append(poly)
        dims.append(dimension(poly))
        probs.append(area_rel(poly))
    probs = np.array(probs)
    if len(probs):
        probs[twin_masks(Ge, eff_idx if rank is None else rank)] = 0.0
    return probs, polys, dims


def ows_choose(Ge: np.ndarray, eff_idx: np.ndarray, w: np.ndarray, rank=None) -> int:
    """Indice (dans 𝒫) du chemin choisi par O-WS. Égalités : de mesure nulle sauf entre jumeaux ; elles reviennent
    au plus petit rang (`rank`, aligné sur eff_idx ; par défaut l'indice de chemin), comme ows_choice_probabilities."""
    sc = Ge @ w
    best = sc.max()
    cand = np.flatnonzero(sc >= best - 1e-12)
    key = eff_idx if rank is None else np.asarray(rank)
    return int(eff_idx[cand[np.argmin(key[cand])]])


def oeps_choose(Fe: np.ndarray, eff_idx: np.ndarray, uD: float, uC: float):
    """O-EPS : max P s.c. D ≤ b_D, C ≤ b_C ; départage min D, min C, plus petit indice. Budgets dans les étendues
    de l'ensemble efficace. Renvoie l'indice choisi, ou None si aucun chemin admissible."""
    Dl, Dh = Fe[:, 1].min(), Fe[:, 1].max()
    Cl, Ch = Fe[:, 2].min(), Fe[:, 2].max()
    bD, bC = Dl + uD * (Dh - Dl), Cl + uC * (Ch - Cl)
    ok = np.flatnonzero((Fe[:, 1] <= bD + TOL) & (Fe[:, 2] <= bC + TOL))
    if len(ok) == 0:
        return None
    # critères arrondis comme dans efficient_mask : deux sommes égales en décimal (ex. P = 43,4 et
    # 43,400000000000006) doivent être traitées comme égales, pour que l'ordre « max P, puis min D, puis min C,
    # puis plus petit indice » du protocole s'applique, et non le bruit flottant (amendement A7)
    R = np.round(Fe, 7)
    keys = sorted(ok, key=lambda k: (-R[k, 0], R[k, 1], R[k, 2], eff_idx[k]))
    return int(eff_idx[keys[0]])


def myopic_path(inst: Instance, w: np.ndarray, r, succ=None, cache=None) -> tuple[int, ...]:
    """M-MYOPE : à chaque sommet, meilleur gain immédiat w_P P_v/r_P - w_D D_v/r_D - w_C C_uv/r_C parmi les
    successeurs admissibles K(u, S) (t compris) ; égalités : plus petit indice."""
    succ = succ or {i: sorted(v) for i, v in inst.successors().items()}
    cache = {} if cache is None else cache
    u, mask, path = inst.source, 1 << inst.source, [inst.source]
    while u != inst.target:
        K = admissible_successors(succ, u, mask, inst.target, cache)
        best, bv = -math.inf, None
        for v in K:
            sc = (w[0] * inst.profit[v] / r[0] - w[1] * inst.difficulty[v] / r[1]
                  - w[2] * inst.arcs[(u, v)] / r[2])
            if sc > best + 1e-12:
                best, bv = sc, v
        u = bv
        mask |= 1 << u
        path.append(u)
    return tuple(path)
