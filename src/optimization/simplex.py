"""Simplexe pédagogique en arithmétique exacte (fractions) — recentrage RO (DM-RO, 2026-12-12).

Méthodes du cours, montrées sur de PETITS programmes linéaires (l'exemple jouet du projet) :
- simplexe primal en tableau, méthode du grand M (M symbolique : un coût s'écrit m·M + k, comparé
  lexicographiquement), règle de Bland contre le cyclage ;
- valeurs duales (prix d'ombre) lues dans le tableau final ; partie M non nulle = certificat d'inadmissibilité ;
- simplexe dual après ajout d'une contrainte (réoptimisation à chaud, comme aux nœuds d'une séparation et
  évaluation) ;
- analyse de sensibilité des coûts (intervalles de stabilité de la base optimale) ;
- séparation et évaluation (meilleur d'abord, branchement sur la variable la plus fractionnaire) ;
- unimodularité totale (vérification exhaustive des sous-matrices carrées).

Les calculs du projet (E1, E2) utilisent HiGHS. Ce module sert à MONTRER les méthodes ; il est vérifié contre
HiGHS et contre l'énumération dans tests/test_simplex.py.
"""
from __future__ import annotations

import copy
import itertools
from dataclasses import dataclass, field
from fractions import Fraction

import numpy as np


# =====================================================================================================
# Nombres exacts et grand M symbolique
# =====================================================================================================
def F(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, (int, np.integer)):
        return Fraction(int(x))
    if isinstance(x, (float, np.floating)):
        return Fraction(float(x)).limit_denominator(10 ** 12)
    return Fraction(x)


def fmt(q: Fraction) -> str:
    q = F(q)
    s = str(q.numerator) if q.denominator == 1 else f"{abs(q.numerator)}/{q.denominator}"
    return ("-" + s) if q < 0 and q.denominator != 1 else s


class BM:
    """Nombre m·M + k, avec M « arbitrairement grand » : comparaison lexicographique (m, puis k)."""
    __slots__ = ("m", "k")

    def __init__(self, m=0, k=0):
        self.m, self.k = F(m), F(k)

    @staticmethod
    def of(x) -> "BM":
        return x if isinstance(x, BM) else BM(0, x)

    def __add__(self, o):
        o = BM.of(o)
        return BM(self.m + o.m, self.k + o.k)

    __radd__ = __add__

    def __sub__(self, o):
        o = BM.of(o)
        return BM(self.m - o.m, self.k - o.k)

    def __rsub__(self, o):
        return BM.of(o) - self

    def __neg__(self):
        return BM(-self.m, -self.k)

    def __mul__(self, s):            # produit par un scalaire seulement
        s = F(s)
        return BM(self.m * s, self.k * s)

    __rmul__ = __mul__

    def key(self):
        return (self.m, self.k)

    def __lt__(self, o):
        return self.key() < BM.of(o).key()

    def __le__(self, o):
        return self.key() <= BM.of(o).key()

    def __gt__(self, o):
        return self.key() > BM.of(o).key()

    def __ge__(self, o):
        return self.key() >= BM.of(o).key()

    def __eq__(self, o):
        return self.key() == BM.of(o).key()

    def __hash__(self):
        return hash(self.key())

    def __str__(self):
        if self.m == 0:
            return fmt(self.k)
        mp = "M" if self.m == 1 else "-M" if self.m == -1 else f"{fmt(self.m)}M"
        if self.k == 0:
            return mp
        return f"{mp} {'+' if self.k > 0 else '-'} {fmt(abs(self.k))}"

    __repr__ = __str__


# =====================================================================================================
# Programme linéaire et tableau
# =====================================================================================================
@dataclass
class LP:
    """opt c·x s.c. A_i·x (≤, ≥ ou =) b_i, x ≥ 0."""
    c: list
    A: list
    senses: list
    b: list
    maximize: bool = False
    var_names: list | None = None
    row_names: list | None = None

    def __post_init__(self):
        self.c = [F(v) for v in self.c]
        self.A = [[F(v) for v in row] for row in self.A]
        self.b = [F(v) for v in self.b]
        n = len(self.c)
        assert len(self.A) == len(self.b) == len(self.senses)
        assert all(len(r) == n for r in self.A)
        assert all(s in ("<=", ">=", "=") for s in self.senses)
        self.var_names = list(self.var_names or [f"x{j + 1}" for j in range(n)])
        self.row_names = list(self.row_names or [f"c{i + 1}" for i in range(len(self.A))])


@dataclass
class Tableau:
    T: list                 # lignes : coefficients des colonnes, puis second membre
    cost: list              # coût de chaque colonne, forme « min », en BM
    basis: list             # colonne de base de chaque ligne
    cols: list              # noms des colonnes
    kinds: list             # 'x' (variable du problème), 'ecart', 'surplus', 'art' (artificielle)
    init_col: list          # colonne identité initiale de chaque ligne : B⁻¹ e_i (valeurs duales)
    row_sign: list          # -1 si la ligne a été multipliée par -1 pour rendre b ≥ 0
    row_names: list
    n_x: int
    maximize: bool
    row_ids: list = field(default_factory=list)    # identifiant stable de chaque ligne (valeurs duales)
    all_rows: list = field(default_factory=list)   # noms de toutes les lignes, y compris supprimées ou ajoutées
    history: list = field(default_factory=list)

    def copy(self) -> "Tableau":
        return copy.deepcopy(self)


def build_tableau(lp: LP) -> Tableau:
    """Forme standard : écart (≤), surplus et artificielle (≥), artificielle (=) ; b ≥ 0 ; objectif en « min »."""
    n = len(lp.c)
    rows, signs = [], []
    for a, s, bi in zip(lp.A, lp.senses, lp.b):
        sg = 1
        if bi < 0:
            a, bi, sg = [-v for v in a], -bi, -1
            s = {"<=": ">=", ">=": "<=", "=": "="}[s]
        rows.append((list(a), s, bi))
        signs.append(sg)
    cols, kinds = list(lp.var_names), ["x"] * n
    cost = [BM(0, -v if lp.maximize else v) for v in lp.c]
    extra = []
    for rn, (_, s, _) in zip(lp.row_names, rows):
        if s == "<=":
            extra.append([(f"e[{rn}]", "ecart", 1)])
        elif s == ">=":
            extra.append([(f"s[{rn}]", "surplus", -1), (f"a[{rn}]", "art", 1)])
        else:
            extra.append([(f"a[{rn}]", "art", 1)])
    where = {}
    for i, ex in enumerate(extra):
        for name, kind, _ in ex:
            where[(i, name)] = len(cols)
            cols.append(name)
            kinds.append(kind)
            cost.append(BM(1, 0) if kind == "art" else BM(0, 0))
    N = len(cols)
    T, basis = [], []
    for i, (a, s, bi) in enumerate(rows):
        row = a + [Fraction(0)] * (N - n) + [bi]
        for name, _, coef in extra[i]:
            row[where[(i, name)]] = Fraction(coef)
        T.append(row)
        basis.append(next(where[(i, name)] for name, _, coef in extra[i] if coef == 1))
    return Tableau(T, cost, basis, cols, kinds, list(basis), signs, list(lp.row_names), n, lp.maximize,
                   list(range(len(rows))), list(lp.row_names))


def reduced_costs(tab: Tableau) -> list:
    out = []
    for j in range(len(tab.cols)):
        v = tab.cost[j]
        for i, b in enumerate(tab.basis):
            if tab.T[i][j] != 0:
                v = v - tab.cost[b] * tab.T[i][j]
        out.append(v)
    return out


def objective_bm(tab: Tableau) -> BM:
    """Valeur de l'objectif en forme « min », grand M compris."""
    v = BM(0, 0)
    for i, b in enumerate(tab.basis):
        v = v + tab.cost[b] * tab.T[i][-1]
    return v


def objective_value(tab: Tableau) -> Fraction:
    """Valeur de l'objectif dans le sens du problème initial (base sans artificielle positive)."""
    v = objective_bm(tab)
    return -v.k if tab.maximize else v.k


def primal_values(tab: Tableau) -> list:
    x = [Fraction(0)] * tab.n_x
    for i, b in enumerate(tab.basis):
        if b < tab.n_x:
            x[b] = tab.T[i][-1]
    return x


def _snapshot(tab: Tableau, note: str, enter=None, leave=None) -> dict:
    return dict(note=note, basis=[tab.cols[b] for b in tab.basis], T=[r[:] for r in tab.T],
                cols=list(tab.cols), rc=reduced_costs(tab), obj=objective_bm(tab), enter=enter, leave=leave)


def _pivot(tab: Tableau, r: int, e: int) -> None:
    T = tab.T
    p = T[r][e]
    T[r] = [v / p for v in T[r]]
    for i in range(len(T)):
        if i != r and T[i][e] != 0:
            f = T[i][e]
            T[i] = [a - f * b for a, b in zip(T[i], T[r])]
    tab.basis[r] = e


# =====================================================================================================
# Simplexe primal (grand M, règle de Bland)
# =====================================================================================================
def primal_simplex(tab: Tableau, max_iter: int = 500) -> str:
    """Itère jusqu'à l'optimum. Renvoie 'optimal', 'inadmissible' ou 'non borné'.
    Règle de Bland : variable entrante = plus petit indice de coût réduit < 0 ; sortante = plus petit rapport,
    égalités départagées par le plus petit indice de variable de base. Une artificielle sortie de la base n'y
    rentre plus. À l'optimum, une artificielle restée en base à 0 est chassée par un pivot dégénéré (ou sa
    ligne, redondante, est supprimée), puis l'optimisation reprend avec les vrais coûts : les valeurs duales
    ne contiennent alors plus M."""
    if not tab.history:
        tab.history.append(_snapshot(tab, "tableau initial"))
    it = 0
    while True:
        while True:
            it += 1
            if it > max_iter:
                raise RuntimeError("nombre maximal d'itérations atteint")
            rc = reduced_costs(tab)
            enter = next((j for j in range(len(tab.cols))
                          if rc[j] < 0 and j not in tab.basis and tab.kinds[j] != "art"), None)
            if enter is None:
                break
            ratios = [(tab.T[i][-1] / tab.T[i][enter], tab.basis[i], i)
                      for i in range(len(tab.T)) if tab.T[i][enter] > 0]
            if not ratios:
                return _unbounded_or_infeasible(tab)
            leave_row = min(ratios)[2]
            leaving = tab.cols[tab.basis[leave_row]]
            _pivot(tab, leave_row, enter)
            tab.history.append(_snapshot(tab, f"entre {tab.cols[enter]}, sort {leaving}", tab.cols[enter],
                                         leaving))
        if any(tab.kinds[b] == "art" and tab.T[i][-1] > 0 for i, b in enumerate(tab.basis)):
            return "inadmissible"
        if not any(tab.kinds[b] == "art" for b in tab.basis):
            return "optimal"
        _purge_artificials(tab)


def _purge_artificials(tab: Tableau) -> None:
    """Artificielles en base à la valeur 0 : pivot dégénéré sur une colonne non artificielle de leur ligne, ou,
    si la ligne est nulle hors artificielles, suppression de cette contrainte redondante (valeur duale 0)."""
    i = 0
    while i < len(tab.T):
        b = tab.basis[i]
        if tab.kinds[b] == "art":
            j = next((j for j in range(len(tab.cols))
                      if tab.kinds[j] != "art" and j not in tab.basis and tab.T[i][j] != 0), None)
            if j is None:
                name = tab.row_names[i]
                for lst in (tab.T, tab.basis, tab.init_col, tab.row_sign, tab.row_names, tab.row_ids):
                    del lst[i]
                tab.history.append(_snapshot(tab, f"contrainte redondante supprimée : {name}"))
                continue
            leaving = tab.cols[b]
            _pivot(tab, i, j)
            tab.history.append(_snapshot(tab, f"pivot dégénéré : entre {tab.cols[j]}, sort {leaving}",
                                         tab.cols[j], leaving))
        i += 1


def _unbounded_or_infeasible(tab: Tableau) -> str:
    """Rayon de descente trouvé. Si une artificielle est encore positive, l'admissibilité n'est pas établie :
    on la vérifie par une phase I (minimiser la somme des artificielles)."""
    if not any(tab.kinds[b] == "art" and tab.T[i][-1] > 0 for i, b in enumerate(tab.basis)):
        return "non borné"
    ph = tab.copy()
    ph.cost = [BM(1, 0) if k == "art" else BM(0, 0) for k in ph.kinds]
    ph.history = []
    st = primal_simplex(ph)
    return "inadmissible" if st == "inadmissible" else "non borné"


def solve(lp: LP) -> tuple[str, Tableau]:
    tab = build_tableau(lp)
    return primal_simplex(tab), tab


# =====================================================================================================
# Dualité et sensibilité
# =====================================================================================================
def duals(tab: Tableau) -> list:
    """Prix d'ombre de chaque contrainte : dérivée de l'objectif optimal (sens du problème initial) par rapport
    au second membre b_i, lue comme c_B B⁻¹ e_i dans le tableau final. Une partie M non nulle signale un
    problème inadmissible : c'est alors un certificat de Farkas (voir notebook 14)."""
    vals = {}
    for i in range(len(tab.T)):
        col = tab.init_col[i]
        y = BM(0, 0)
        for k, b in enumerate(tab.basis):
            if tab.T[k][col] != 0:
                y = y + tab.cost[b] * tab.T[k][col]
        y = y * tab.row_sign[i]
        vals[tab.row_ids[i]] = -y if tab.maximize else y
    return [vals.get(k, BM(0, 0)) for k in range(len(tab.all_rows))]


def cost_ranging(tab: Tableau) -> list:
    """Pour chaque variable du problème : intervalle de son coefficient d'objectif (sens initial) sur lequel la
    base actuelle reste optimale (analyse de sensibilité classique). Exact si la base n'est pas dégénérée."""
    rc = reduced_costs(tab)
    assert all(r.m == 0 for j, r in enumerate(rc) if tab.kinds[j] != "art"), "base encore pénalisée par M"
    nonbasic = [j for j in range(len(tab.cols)) if j not in tab.basis and tab.kinds[j] != "art"]
    inf = float("inf")
    out = []
    for j in range(tab.n_x):
        c_min = tab.cost[j].k
        if j not in tab.basis:
            lo, hi = c_min - rc[j].k, inf
        else:
            i = tab.basis.index(j)
            dlo, dhi = -inf, inf
            for k in nonbasic:
                a = tab.T[i][k]
                if a > 0:
                    dhi = min(dhi, rc[k].k / a)
                elif a < 0:
                    dlo = max(dlo, rc[k].k / a)
            lo, hi = c_min + dlo, c_min + dhi
        if tab.maximize:
            lo, hi = (-hi if hi != inf else -inf), (-lo if lo != -inf else inf)
        out.append(dict(variable=tab.cols[j], cout=(-c_min if tab.maximize else c_min), base=j in tab.basis,
                        cout_reduit=rc[j].k, borne_basse=lo, borne_haute=hi))
    return out


# =====================================================================================================
# Simplexe dual (ajout de contrainte) et séparation et évaluation
# =====================================================================================================
def add_constraint(tab: Tableau, coeffs, sense: str, rhs, name: str) -> None:
    """Ajoute a·x ≤ rhs ou a·x ≥ rhs (a sur les variables du problème) à un tableau optimal ; la nouvelle ligne
    est exprimée en fonction des variables hors base, et son écart entre en base (éventuellement négatif)."""
    a = [F(v) for v in coeffs]
    rhs, sg = F(rhs), 1
    if sense == ">=":
        a, rhs, sg = [-v for v in a], -rhs, -1
    elif sense != "<=":
        raise ValueError("sens ≤ ou ≥ seulement")
    N = len(tab.cols)
    row = a + [Fraction(0)] * (N - tab.n_x) + [rhs]
    for i, b in enumerate(tab.basis):
        if row[b] != 0:
            f = row[b]
            row = [u - f * v for u, v in zip(row, tab.T[i])]
    for r in tab.T:
        r.insert(N, Fraction(0))
    row.insert(N, Fraction(1))
    tab.T.append(row)
    tab.cols.append(f"e[{name}]")
    tab.kinds.append("ecart")
    tab.cost.append(BM(0, 0))
    tab.basis.append(N)
    tab.init_col.append(N)
    tab.row_sign.append(sg)
    tab.row_names.append(name)
    tab.row_ids.append(len(tab.all_rows))
    tab.all_rows.append(name)


def dual_simplex(tab: Tableau, max_iter: int = 500) -> str:
    """Le tableau doit être dual-admissible (coûts réduits ≥ 0). Ligne sortante : second membre le plus négatif ;
    colonne entrante : plus petit rapport coût réduit / |coefficient| parmi les coefficients < 0."""
    tab.history.append(_snapshot(tab, "après ajout de la contrainte"))
    for _ in range(max_iter):
        neg = [(tab.T[i][-1], tab.basis[i], i) for i in range(len(tab.T)) if tab.T[i][-1] < 0]
        if not neg:
            return "optimal"
        r = min(neg)[2]
        rc = reduced_costs(tab)
        cand = [(rc[j] * (1 / -tab.T[r][j]), j) for j in range(len(tab.cols))
                if tab.T[r][j] < 0 and j not in tab.basis and tab.kinds[j] != "art"]
        if not cand:
            return "inadmissible"
        e = min(cand, key=lambda t: (t[0].key(), t[1]))[1]
        leaving = tab.cols[tab.basis[r]]
        _pivot(tab, r, e)
        tab.history.append(_snapshot(tab, f"(dual) sort {leaving}, entre {tab.cols[e]}", tab.cols[e], leaving))
    raise RuntimeError("nombre maximal d'itérations atteint")


def branch_and_bound(lp: LP, integer_vars=None, max_nodes: int = 200) -> dict:
    """Séparation et évaluation, meilleur d'abord. Racine : simplexe primal (grand M) ; enfants : simplexe dual
    à partir du tableau du parent. Branchement sur la variable la plus fractionnaire (plus petit indice en cas
    d'égalité) : x_j ≤ ⌊v⌋ et x_j ≥ ⌈v⌉. Renvoie le journal des nœuds et la meilleure solution entière."""
    if max_nodes < 1:
        raise ValueError("La racine compte comme un nœud")
    integer_vars = list(range(len(lp.c)) if integer_vars is None else integer_vars)
    sign = 1 if lp.maximize else -1          # on compare des valeurs « plus grand = meilleur »
    root = build_tableau(lp)
    st = primal_simplex(root)
    log, best, best_val = [], None, None
    open_nodes = []

    def record(node_id, parent, branch, status, tab):
        entry = dict(noeud=node_id, parent=parent, branchement=branch, statut=status, valeur=None, x=None,
                     decision=None, iterations=len(tab.history) - 1)
        if status == "optimal":
            entry["valeur"] = objective_value(tab)
            entry["x"] = primal_values(tab)
        log.append(entry)
        return entry

    e = record(0, None, "racine", st, root)
    if st == "optimal":
        open_nodes.append((e, root))
    else:
        e["decision"] = "élagué : " + st
    next_id = 1
    while open_nodes:
        open_nodes.sort(key=lambda t: -sign * t[0]["valeur"])
        entry, tab = open_nodes.pop(0)
        if best_val is not None and sign * entry["valeur"] <= sign * best_val:
            entry["decision"] = "élagué par la borne"
            continue
        frac = [(abs(entry["x"][j] - entry["x"][j].numerator // entry["x"][j].denominator - Fraction(1, 2)), j)
                for j in integer_vars if entry["x"][j].denominator != 1]
        if not frac:
            entry["decision"] = "solution entière : nouvelle meilleure"
            best, best_val = entry["x"], entry["valeur"]
            continue
        if next_id + 2 > max_nodes:
            open_nodes.append((entry, tab))
            break
        j = min(frac)[1]
        v = entry["x"][j]
        lo = Fraction(v.numerator // v.denominator)
        entry["decision"] = f"séparation sur {lp.var_names[j]} = {fmt(v)}"
        for sense, bound in (("<=", lo), (">=", lo + 1)):
            child = tab.copy()
            child.history = []
            a = [0] * len(lp.c)
            a[j] = 1
            label = f"{lp.var_names[j]} {'≤' if sense == '<=' else '≥'} {fmt(bound)}"
            add_constraint(child, a, sense, bound, f"b{next_id}")
            cst = dual_simplex(child)
            ce = record(next_id, entry["noeud"], label, cst, child)
            next_id += 1
            if cst != "optimal":
                ce["decision"] = "élagué : " + cst
            elif best_val is not None and sign * ce["valeur"] <= sign * best_val:
                ce["decision"] = "élagué par la borne"
            else:
                open_nodes.append((ce, child))
    for entry, _ in open_nodes:
        entry["decision"] = "ouvert à la limite de nœuds"
    bornes = [entry["valeur"] for entry, _ in open_nodes]
    if best_val is not None:
        bornes.append(best_val)
    incomplet = any(e["statut"] not in ("optimal", "inadmissible") for e in log)
    statut = ("non conclu" if incomplet else "limite de nœuds" if open_nodes else
              "optimal" if best is not None else "inadmissible")
    borne = max(bornes, key=lambda x: sign*x) if bornes and not incomplet else None
    return dict(log=log, x=best, valeur=best_val, statut=statut, borne=borne, ouverts=len(open_nodes))


# =====================================================================================================
# Unimodularité totale
# =====================================================================================================
def det_exact(M) -> Fraction:
    A = [[F(v) for v in row] for row in M]
    n, det = len(A), Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        det *= A[c][c]
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return det


def totally_unimodular(M) -> tuple[bool, dict | None, int]:
    """Vérification exhaustive (petites matrices) : tout mineur carré vaut -1, 0 ou 1. Renvoie (verdict,
    contre-exemple éventuel, nombre de sous-matrices examinées)."""
    m, n = len(M), len(M[0])
    count = 0
    for k in range(1, min(m, n) + 1):
        for rows in itertools.combinations(range(m), k):
            for cols in itertools.combinations(range(n), k):
                count += 1
                d = det_exact([[M[r][c] for c in cols] for r in rows])
                if d not in (-1, 0, 1):
                    return False, dict(lignes=rows, colonnes=cols, determinant=d), count
    return True, None, count


# =====================================================================================================
# Affichage
# =====================================================================================================
def frame(snap: dict):
    """Tableau du simplexe (instantané) sous forme de DataFrame de chaînes. Dernière ligne : coûts réduits (forme
    « min ») ; sa dernière case : valeur de l'objectif en forme « min », grand M compris."""
    import pandas as pd
    rows = [[fmt(v) for v in r[:-1]] + [fmt(r[-1])] for r in snap["T"]]
    rows.append([str(v) for v in snap["rc"]] + [f"z = {snap['obj']}"])
    idx = list(snap["basis"]) + ["coût réduit"]
    return pd.DataFrame(rows, index=idx, columns=list(snap["cols"]) + ["b"])
