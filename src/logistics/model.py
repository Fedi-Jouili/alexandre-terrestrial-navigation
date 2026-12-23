"""Modèles de recherche opérationnelle de la logistique de marche (protocole v3, sections D–E ; mission, phase E).

Le solveur lit TOUTES ses entrées dans Neo4j (src/graphs/logistics_kg.py : solver_inputs, solver_parameters) ; ce
module ne lit aucun fichier. Les hypothèses de modèle viennent du protocole figé (plages de f, m, s ; seuils).

1. Réseau d'un cas : arcs (variantes documentées ou corridors modélisés), eau et vivres aux étapes, climat mensuel
   des zones traversées, épisodes de confrontation (intervalles D de la section A) aux étapes.
2. Plus court chemin sous contraintes de ressources, dépendant du temps (RCSPP) : partir au jour 0 (1er du mois
   choisi), arriver au plus tôt ; vivres emportés (contrainte dure, autonomie en jours), eau emportée (au plus 4 jours ;
   un jour de marche sans eau compte un jour de DÉFICIT, borné par un budget ε), réapprovisionnement aux étapes qui
   l'offrent, attente possible aux étapes (fenêtres saisonnières : la neige ralentit la marche).
   - étiquetage : programmation dynamique sur le réseau espace-temps ; à date et étape égales, dominance sur
     (eau ≥, vivres ≥, déficit ≤) ; l'attente est un arc explicite, ce qui rend inutile une dominance entre dates ;
   - PLNE sur le réseau espace-temps (OR-Tools, SCIP) : flot unitaire, variables de ressources et grand M ;
   - force brute (tests) : toutes les marches bornées par l’horizon, retours compris.
   Ordre lexicographique : date d'arrivée, puis déficit d'eau. Le front (arrivée, déficit) s'obtient par
   ε-contrainte exacte (objectifs entiers).
3. Ravitaillement le long d'un itinéraire fixé : PL des livraisons aux dépôts (simplexe GLOP) avec lecture des
   valeurs duales, puis ouverture des dépôts par variables binaires et grand M (SCIP), comparée à la force brute.
4. Multi-objectif : alternatives = (option d'itinéraire, mois de départ), marche sans attente ; critères à minimiser :
   durée, déficit d'eau (indicateur déclaré de pertes), ressources consommées pour 1 000 hommes et pour 1 000 chevaux
   (deux composantes : aucune composition d'armée n'est imputée), D. Front de Pareto exact, ε-contrainte, somme
   pondérée normalisée (solutions supportées, par programme linéaire sur les poids).
5. Incertitude : intervalles des critères sur une grille de paramètres (f, m, s, ressources « inconnu », eau des
   chevaux, D) ; Proposition 1 appliquée au niveau des alternatives (H1–H4 supposées à ce niveau : boîte
   indépendante par alternative, ce qui rend les verdicts prudents), comparée aux scénarios communs de la grille.

Rien n'est une route attestée : ce sont des scénarios contrefactuels d'intendance entre étapes attestées.
"""
from __future__ import annotations

import itertools
import math
from numbers import Integral
import time
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# --------------------------------------------------------------------- hypothèses du protocole v3 (sections C, D–E)
SEUIL_NEIGE, SEUIL_CHALEUR, ALT_MONTAGNE, CHEVAL_CHAUD = 1.0, 35.0, 2000.0, 30.0
F_PLAGE, M_PLAGE, S_PLAGE = (1.2, 1.5), (0.5, 1.0), (0.4, 1.0)
JOURS_MOIS = 30
CAS = {"HK": ("KAP", "BAC"), "GD": ("PAT", "CAR"), "PG": ("SUS", "PER")}
NOMS = {"HK": "Hindou Kouch (329)", "GD": "Gédrosie (325)", "PG": "Portes persiques (330)"}
MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
           "novembre", "décembre"]
CRITERES = ["duree", "deficit_eau", "R_hommes", "R_chevaux", "D"]   # tous à minimiser
LIBELLES = {"duree": "durée (jours)", "deficit_eau": "déficit d'eau (jours)",
            "R_hommes": "ressources, 1 000 hommes (t)", "R_chevaux": "ressources, 1 000 chevaux (t)",
            "D": "difficulté D (épisodes rapportés)"}
GRILLE = dict(f=(1.2, 1.35, 1.5), m=(0.5, 0.75, 1.0), s=(0.4, 0.7, 1.0), inconnu=("absent", "present"),
              cheval_bas=(True, False), D_haut=(False, True))


# ======================================================================================== données du modèle
@dataclass(frozen=True)
class Besoins:
    """Paramètres de besoins, lus dans Neo4j (logistics_kg.solver_parameters)."""
    vitesse: float
    ration_kg: float
    orge_kg: float
    eau_min: float
    eau_25: float
    eau_max: float
    cheval_eau: tuple
    autonomie_eau: int
    autonomie_vivres: dict
    provenance: dict = field(default_factory=dict, compare=False)
    rations: dict = field(default_factory=dict, compare=False)
    stade_km: tuple = (0.0, 0.0)

    @classmethod
    def from_dict(cls, d: dict) -> "Besoins":
        return cls(**{k: (tuple(v) if k == "cheval_eau" else v) for k, v in d.items()})

    def eau_homme(self, T: float) -> float:
        """W(T) : 6 L à 25 °C (travail dur), pente (6 − 4,5)/5 = 0,3 L/°C, linéaire des deux côtés de 25 °C,
        bornée à [4,5 ; 25] L (protocole, section B ; lecture « des deux côtés » consignée dans suivi/Audit/16)."""
        pente = (self.eau_25 - self.eau_min) / 5.0
        return float(min(self.eau_max, max(self.eau_min, self.eau_25 + pente * (T - 25.0))))

    def eau_cheval(self, T: float, bas: bool) -> float:
        lo, hi = self.cheval_eau
        return hi if (T >= CHEVAL_CHAUD or not bas) else lo


@dataclass(frozen=True)
class Arc:
    leg_id: str
    de: str
    vers: str
    option: str
    nature: str
    ortho_km: float
    alt_max: float
    tmax: tuple          # un 12-uplet par zone traversée (moyenne des maxima journaliers, °C)
    neige: tuple         # un 12-uplet par zone traversée (mm/jour)
    tmax_sd: tuple = ()  # écart-type interannuel de la moyenne mensuelle des maxima (°C), par zone
    fermeture: tuple = ()  # mois où l'arc est fermé (réseaux expérimentaux : contrainte SUBJECT_TO « fermeture »)

    def ferme(self, mois: int) -> bool:
        return mois in self.fermeture

    def neige_alerte(self, mois: int) -> bool:
        return any(z[mois - 1] >= SEUIL_NEIGE for z in self.neige)

    def temperature(self, mois: int, dT_sd: float = 0.0) -> float:
        base = float(np.mean([z[mois - 1] for z in self.tmax]))
        if dT_sd and self.tmax_sd:
            base += dT_sd * float(np.mean([z[mois - 1] for z in self.tmax_sd]))
        return base


@dataclass
class Reseau:
    cas: str
    arcs: list
    eau: dict
    vivres: dict
    episodes: dict       # nœud -> [(event_id, D_bas, D_haut, classable)]
    origine: str
    destination: str
    temp_noeud: dict     # nœud -> 12-uplet de tmax (point climatique de l'étape)

    @classmethod
    def from_inputs(cls, cas: str, df: pd.DataFrame, origine: str | None = None,
                    destination: str | None = None) -> "Reseau":
        arcs, eau, viv, epi, tn = [], {}, {}, defaultdict(list), {}
        for r in df.itertuples(index=False):
            zs = list(r.zones)
            arcs.append(Arc(r.leg_id, r.de, r.vers, r.option, r.nature, float(r.distance_orthodromique_km),
                            float(r.altitude_max_m), tuple(tuple(float(v) for v in z["tmax"]) for z in zs),
                            tuple(tuple(float(v) for v in z["neige"]) for z in zs),
                            tuple(tuple(float(v) for v in (z.get("tmax_sd") or [0.0] * 12)) for z in zs)))
            eau[r.de], viv[r.de], eau[r.vers], viv[r.vers] = r.eau_de, r.vivres_de, r.eau_vers, r.vivres_vers
            tn.setdefault(r.de, tuple(float(v) for v in zs[0]["tmax"]))
            tn.setdefault(r.vers, tuple(float(v) for v in zs[-1]["tmax"]))
            for node, eps in ((r.de, r.episodes_de), (r.vers, r.episodes_vers)):
                for e in (eps or []):
                    t = (e["event_id"], float(e["D_bas"]), float(e["D_haut"]), bool(e.get("resistance_classable")))
                    if t not in epi[node]:
                        epi[node].append(t)
        o, d = CAS.get(cas, (None, None))
        return cls(cas, arcs, eau, viv, dict(epi), origine or o, destination or d, tn)

    def sortants(self, n: str) -> list:
        return [a for a in self.arcs if a.de == n]

    def chemins(self) -> list:
        """Chemins élémentaires origine → destination (petits réseaux)."""
        out = []

        def dfs(n, seen, path):
            if n == self.destination:
                out.append(list(path))
                return
            for a in self.sortants(n):
                if a.vers not in seen:
                    dfs(a.vers, seen | {a.vers}, path + [a])
        dfs(self.origine, {self.origine}, [])
        return out


@dataclass(frozen=True)
class Scenario:
    mois: int = 1               # mois du jour 0
    f: float = 1.2              # facteur de détour (protocole : [1,2 ; 1,5])
    m: float = 1.0              # facteur de montagne si altitude max ≥ 2 000 m ([0,5 ; 1])
    s: float = 1.0              # facteur de neige les mois d'alerte ([0,4 ; 1])
    inconnu: str = "absent"     # ressource « inconnu » : absent (prudent) ou present (favorable)
    colonne: str = "bagages"    # autonomie en vivres : bagages ou colonne légère
    cheval_bas: bool = True     # eau du cheval sous 30 °C : borne basse (26 L) ou haute (39 L)
    D_haut: bool = False        # D des épisodes : borne basse ou haute de l'intervalle
    dT_sd: float = 0.0          # sensibilité : décalage des Tmax en écarts-types interannuels
    ration_kg: float | None = None  # sensibilité : ration d'un homme (kg/jour) ; None : Hérodote (Neo4j)
    vitesse: float | None = None  # None : vitesse lue dans Neo4j (BE10)
    attente: bool = True
    horizon: int = 150
    epsilon: float = math.inf   # budget de déficit d'eau (jours)


def mois_du_jour(sc: Scenario, t: int) -> int:
    return (sc.mois - 1 + t // JOURS_MOIS) % 12 + 1


def _entier_positif_ou_nul(x):
    return isinstance(x, Integral) and not isinstance(x, bool) and x >= 0


def _valider(net, sc, b):
    if not _entier_positif_ou_nul(sc.horizon) or not _entier_positif_ou_nul(sc.mois) or not 1 <= sc.mois <= 12:
        raise ValueError("Horizon en jours entiers et mois de départ de 1 à 12 requis")
    if not sc.epsilon >= 0 or sc.inconnu not in ("absent", "present"):
        raise ValueError("Budget ou traitement des ressources inconnu invalide")
    if not all(_entier_positif_ou_nul(v) for v in (b.autonomie_eau, b.autonomie_vivres.get(sc.colonne))):
        raise ValueError("Capacités entières non négatives et colonne connue requises")
    vitesse = b.vitesse if sc.vitesse is None else sc.vitesse
    ration = b.ration_kg if sc.ration_kg is None else sc.ration_kg
    if any(not math.isfinite(v) or v <= 0 for v in (vitesse, sc.f, sc.m, sc.s, ration)):
        raise ValueError("Vitesse, facteurs et ration doivent être strictement positifs et finis")
    if len({a.leg_id for a in net.arcs}) != len(net.arcs):
        raise ValueError("Identifiants d’arcs non uniques")
    for a in net.arcs:
        if not math.isfinite(a.ortho_km) or a.ortho_km <= 0 or not math.isfinite(a.alt_max):
            raise ValueError(f"Distance ou altitude invalide sur {a.leg_id}")
        if any(not _entier_positif_ou_nul(m) or not 1 <= m <= 12 for m in a.fermeture):
            raise ValueError(f"Mois de fermeture invalide sur {a.leg_id}")
        if (not a.tmax or len(a.neige) != len(a.tmax) or (a.tmax_sd and len(a.tmax_sd) != len(a.tmax))
                or any(len(z) != 12 or not all(map(math.isfinite, z))
                       for serie in (a.tmax, a.neige, a.tmax_sd) for z in serie)):
            raise ValueError(f"Climat incomplet sur {a.leg_id}, douze mois finis par zone requis")


def _valider_plan(net, sc, b, chemin, attentes=None):
    _valider(net, sc, b)
    attentes = [0] * len(chemin) if attentes is None else list(attentes)
    if len(attentes) != len(chemin):
        raise ValueError("Une attente avant chaque étape est requise")
    arcs = {a.leg_id: a for a in net.arcs}
    depart = net.origine
    for a, att in zip(chemin, attentes, strict=True):
        if depart == net.destination or a.de != depart or arcs.get(a.leg_id) != a:
            raise ValueError(f"Arc absent, altéré ou disjoint au départ de {depart}")
        if not _entier_positif_ou_nul(att) or (att and not sc.attente):
            raise ValueError("Attente interdite ou durée non entière positive ou nulle")
        if att and (len(net.temp_noeud.get(depart, ())) != 12 or not all(map(math.isfinite, net.temp_noeud[depart]))):
            raise ValueError(f"Température mensuelle manquante au lieu d’attente {depart}")
        depart = a.vers
    if depart != net.destination:
        raise ValueError("Le plan ne rejoint pas la destination")
    return attentes


def duree_arc(a: Arc, sc: Scenario, b: Besoins, t: int) -> int:
    """Jours de marche (entiers : l'armée campe chaque soir) pour un départ au jour t."""
    v = (b.vitesse if sc.vitesse is None else sc.vitesse) * (sc.m if a.alt_max >= ALT_MONTAGNE else 1.0)
    if not (v > 0 and sc.f > 0 and sc.s > 0 and a.ortho_km > 0) or not _entier_positif_ou_nul(t):
        raise ValueError("Vitesse, distance, facteurs ou date de départ invalides")
    if a.neige_alerte(mois_du_jour(sc, t)):
        v *= sc.s
    return max(1, math.ceil(a.ortho_km * sc.f / v - 1e-9))


def fournit(net: Reseau, sc: Scenario, res: str, node: str) -> bool:
    v = (net.eau if res == "eau" else net.vivres).get(node, "non")
    return v == "oui" or (v == "inconnu" and sc.inconnu == "present")


@dataclass
class Solution:
    methode: str
    faisable: bool
    arrivee: int | None = None
    deficit: int | None = None
    etapes: list = field(default_factory=list)   # (type, arc ou nœud, jour de départ, jour d'arrivée)
    secondes: float = 0.0
    taille: int = 0                               # étiquettes créées, ou variables de la PLNE
    statut: str = ""                              # « optimal », « infaisable » (prouvé), « limite de temps »

    code_natif: str | None = None
    borne: float | None = None  # objectif scalaire du solveur, pas une date arrondie

    @property
    def arcs(self) -> list:
        return [e[1] for e in self.etapes if e[0] == "marche"]

    @property
    def attente(self) -> int:
        return sum(e[3] - e[2] for e in self.etapes if e[0] == "attente")


# ======================================================================================== 2. RCSPP
def etiquetage(net: Reseau, sc: Scenario, b: Besoins) -> Solution:
    _valider(net, sc, b)
    t0 = time.perf_counter()
    W, F, H, eps = b.autonomie_eau, b.autonomie_vivres[sc.colonne], sc.horizon, sc.epsilon
    lab = [(net.origine, 0, W, F, 0, -1, "départ", None)]
    buckets: dict = defaultdict(lambda: defaultdict(list))
    buckets[0][net.origine].append(0)

    def push(node, t, w, f, d, parent, kind, leg):
        lst = buckets[t][node]
        for k in lst:
            if lab[k][2] >= w and lab[k][3] >= f and lab[k][4] <= d:
                return
        keep = [k for k in lst if not (w >= lab[k][2] and f >= lab[k][3] and d <= lab[k][4])]
        lab.append((node, t, w, f, d, parent, kind, leg))
        keep.append(len(lab) - 1)
        buckets[t][node] = keep

    for t in range(H + 1):
        if t not in buckets:
            continue
        bt = buckets.pop(t)
        if bt.get(net.destination):
            k = min(bt[net.destination], key=lambda i: lab[i][4])
            steps = []
            while lab[k][5] >= 0:
                p = lab[k][5]
                steps.append(("marche", lab[k][7], lab[p][1], lab[k][1]) if lab[k][6] == "marche"
                             else ("attente", lab[k][0], lab[p][1], lab[k][1]))
                k = p
            steps.reverse()
            merged = []                       # attentes consécutives regroupées
            for s_ in steps:
                if merged and s_[0] == "attente" and merged[-1][0] == "attente" and merged[-1][1] == s_[1]:
                    merged[-1] = ("attente", s_[1], merged[-1][2], s_[3])
                else:
                    merged.append(s_)
            dmin = lab[min(bt[net.destination], key=lambda i: lab[i][4])][4]
            return Solution("étiquetage", True, t, dmin, merged, time.perf_counter() - t0, len(lab), "optimal")
        for node, ks in bt.items():
            for k in ks:
                _, _, w, f, d, _, _, _ = lab[k]
                for a in net.sortants(node):
                    if a.ferme(mois_du_jour(sc, t)):
                        continue
                    tau = duree_arc(a, sc, b, t)
                    if t + tau > H or f < tau:
                        continue
                    d2 = d + max(0, tau - w)
                    if d2 > eps:
                        continue
                    w2 = W if fournit(net, sc, "eau", a.vers) else max(0, w - tau)
                    f2 = F if fournit(net, sc, "vivres", a.vers) else f - tau
                    push(a.vers, t + tau, w2, f2, d2, k, "marche", a.leg_id)
                if sc.attente and t + 1 <= H:
                    fe, fv = fournit(net, sc, "eau", node), fournit(net, sc, "vivres", node)
                    if not fv and f < 1:
                        continue
                    d2 = d + (0 if fe or w >= 1 else 1)
                    if d2 > eps:
                        continue
                    push(node, t + 1, W if fe else max(0, w - 1), F if fv else f - 1, d2, k, "attente", None)
    return Solution("étiquetage", False, secondes=time.perf_counter() - t0, taille=len(lab), statut="infaisable")


def _espace_temps(net: Reseau, sc: Scenario, b: Besoins):
    """Arcs du réseau espace-temps accessibles depuis (origine, 0) et menant à la destination."""
    H, arcs, reach = sc.horizon, [], {(net.origine, 0)}
    for t in range(H + 1):
        for n in list({v[0] for v in reach if v[1] == t}):
            if n == net.destination:
                continue
            for a in net.sortants(n):
                if a.ferme(mois_du_jour(sc, t)):
                    continue
                tau = duree_arc(a, sc, b, t)
                if t + tau <= H:
                    arcs.append(((n, t), (a.vers, t + tau), tau, "marche", a.leg_id))
                    reach.add((a.vers, t + tau))
            if sc.attente and t + 1 <= H:
                arcs.append(((n, t), (n, t + 1), 1, "attente", None))
                reach.add((n, t + 1))
    good = {v for v in reach if v[0] == net.destination}
    changed = True
    while changed:                                   # élagage arrière
        changed = False
        for u, v, *_ in arcs:
            if v in good and u not in good:
                good.add(u)
                changed = True
    return [x for x in arcs if x[1] in good and x[0] in good]


def _code_solveur(st):
    from ortools.linear_solver import pywraplp
    return next((code for code in ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "NOT_SOLVED", "ABNORMAL",
                                    "MODEL_INVALID", "UNBOUNDED") if st == getattr(pywraplp.Solver, code, None)),
                f"INCONNU_{st}")


def plne(net: Reseau, sc: Scenario, b: Besoins, solveur: str = "SCIP", limite_s: float = 120.0,
         detail: bool = False) -> Solution:
    """En mode détaillé, conserve aussi le témoin FEASIBLE. Le statut natif reste accessible."""
    from ortools.linear_solver import pywraplp
    _valider(net, sc, b)
    if not math.isfinite(limite_s) or limite_s <= 0:
        raise ValueError("Limite strictement positive en secondes requise")
    nom = f"PLNE ({solveur})"
    if net.origine == net.destination:
        return Solution(nom, True, 0, 0, statut="optimal", code_natif="TRIVIAL", borne=0)
    t0 = time.perf_counter()
    W, F, H = b.autonomie_eau, b.autonomie_vivres[sc.colonne], sc.horizon
    arcs = _espace_temps(net, sc, b)
    if not arcs:
        return Solution(nom, False, secondes=time.perf_counter() - t0, statut="infaisable", code_natif="AUCUN_CHEMIN_TEMPOREL")
    s = pywraplp.Solver.CreateSolver(solveur)
    if s is None:
        return Solution(nom, False, statut="erreur", code_natif="INDISPONIBLE")
    s.SetTimeLimit(max(1, int(limite_s * 1000)))
    cmax = max(c for _, _, c, _, _ in arcs)
    epscap = min(sc.epsilon, H)
    MW, MF, MD = W + cmax, F + cmax, epscap + cmax
    verts = sorted({v for a in arcs for v in a[:2]}, key=lambda v: (v[1], v[0]))
    Wv = {v: s.NumVar(0, W, "") for v in verts}
    Fv = {v: s.NumVar(0, F, "") for v in verts}
    Dv = {v: s.NumVar(0, epscap, "") for v in verts}
    x = [s.BoolVar("") for _ in arcs]
    g = [s.NumVar(0, a[2], "") for a in arcs]
    out_, in_ = defaultdict(list), defaultdict(list)
    for k, (u, v, *_) in enumerate(arcs):
        out_[u].append(k)
        in_[v].append(k)
    src = (net.origine, 0)
    for v in verts:
        if v == src:
            s.Add(sum(x[k] for k in out_[v]) == 1)
        elif v[0] != net.destination:
            s.Add(sum(x[k] for k in in_[v]) == sum(x[k] for k in out_[v]))
    dest = [v for v in verts if v[0] == net.destination]
    s.Add(sum(x[k] for v in dest for k in in_[v]) == 1)
    s.Add(Dv[src] == 0)
    for k, (u, v, c, kind, _) in enumerate(arcs):
        n = u[0]
        cf = 0 if (kind == "attente" and fournit(net, sc, "vivres", n)) else c
        cw = 0 if (kind == "attente" and fournit(net, sc, "eau", n)) else c
        s.Add(Fv[u] >= cf * x[k])                                     # vivres : contrainte dure
        if not fournit(net, sc, "vivres", v[0]):
            s.Add(Fv[v] <= Fv[u] - cf + MF * (1 - x[k]))
        s.Add(g[k] >= cw - Wv[u] - MW * (1 - x[k]))                    # jours sans eau sur l'arc
        s.Add(g[k] <= cw * x[k])
        if not fournit(net, sc, "eau", v[0]):
            s.Add(Wv[v] <= Wv[u] - cw + g[k] + MW * (1 - x[k]))
        s.Add(Dv[v] >= Dv[u] + g[k] - MD * (1 - x[k]))
    # lexicographique : arrivée (entière), puis déficit (poids < 1 / (H + 2))
    s.Minimize(sum(v[1] * x[k] for v in dest for k in in_[v]) + sum(Dv[v] for v in dest) / (H + 2))
    st = s.Solve()
    sec = time.perf_counter() - t0
    code = _code_solveur(st)
    borne = s.Objective().BestBound() if code in ("OPTIMAL", "FEASIBLE") else None
    if code != "OPTIMAL" and not (detail and code == "FEASIBLE"):
        statut = {"INFEASIBLE": "infaisable", "NOT_SOLVED": "limite de temps",
                  "FEASIBLE": "limite de temps"}.get(code, "erreur")
        return Solution(nom, False, secondes=sec, taille=s.NumVariables(), statut=statut,
                        code_natif=code, borne=borne)
    used = [arcs[k] for k in range(len(arcs)) if x[k].solution_value() > 0.5]
    used.sort(key=lambda a: a[0][1])
    steps = []
    for u, v, c, kind, leg in used:
        if kind == "marche":
            steps.append(("marche", leg, u[1], v[1]))
        elif steps and steps[-1][0] == "attente" and steps[-1][1] == u[0] and steps[-1][3] == u[1]:
            steps[-1] = ("attente", u[0], steps[-1][2], v[1])
        else:
            steps.append(("attente", u[0], u[1], v[1]))
    arr = steps[-1][3]
    darr = [Dv[v].solution_value() for v in dest if any(x[k].solution_value() > 0.5 for k in in_[v])][0]
    return Solution(f"PLNE ({solveur})", True, int(arr), int(round(darr)), steps, sec, s.NumVariables(),
                    "optimal" if st == pywraplp.Solver.OPTIMAL else "faisable", code, borne)


def simuler(net: Reseau, sc: Scenario, b: Besoins, chemin: list, attentes: list | None = None,
            vivres_dur: bool = True, fermetures_dures: bool = True) -> dict:
    """Suit le convoi le long d'un chemin (attentes éventuelles avant chaque arc). vivres_dur : un manque de vivres
    rend le scénario infaisable ; sinon il est compté en jours sans vivres. fermetures_dures : un arc emprunté un mois
    de fermeture rend le scénario infaisable ; sinon il est compté comme violation (évaluation d'un plan)."""
    W, F = b.autonomie_eau, b.autonomie_vivres[sc.colonne]
    t, w, f, d, dv, Rh, Rc, jn, jc = 0, W, F, 0, 0, 0.0, 0.0, 0, 0
    violations = []
    node = net.origine
    attentes = _valider_plan(net, sc, b, chemin, attentes)
    for a, att in zip(chemin, attentes, strict=True):
        for _ in range(att):
            fe, fv = fournit(net, sc, "eau", node), fournit(net, sc, "vivres", node)
            T = net.temp_noeud[node][mois_du_jour(sc, t) - 1]
            Rh += (sc.ration_kg or b.ration_kg) + b.eau_homme(T)
            Rc += b.orge_kg + b.eau_cheval(T, sc.cheval_bas)
            if not fv:
                if f < 1:
                    if vivres_dur:
                        return dict(faisable=False, raison="vivres épuisés")
                    dv += 1
                f = max(0, f - 1)
            if not fe:
                d += 0 if w >= 1 else 1
                w = max(0, w - 1)
            t += 1
        tau, M = duree_arc(a, sc, b, t), mois_du_jour(sc, t)
        if a.ferme(M):
            if fermetures_dures:
                return dict(faisable=False, raison=f"arc {a.leg_id} fermé au mois {M}")
            violations.append(f"{a.leg_id} (mois {M})")
        T = a.temperature(M, sc.dT_sd)
        Rh += tau * ((sc.ration_kg or b.ration_kg) + b.eau_homme(T))
        Rc += tau * (b.orge_kg + b.eau_cheval(T, sc.cheval_bas))
        jn += tau if a.neige_alerte(M) else 0
        jc += tau if T >= SEUIL_CHALEUR else 0
        if f < tau:
            if vivres_dur:
                return dict(faisable=False, raison="vivres épuisés")
            dv += tau - f
        d += max(0, tau - w)
        w, f, t, node = max(0, w - tau), max(0, f - tau), t + tau, a.vers
        if fournit(net, sc, "eau", node):
            w = W
        if fournit(net, sc, "vivres", node):
            f = F
    nodes = [net.origine] + [a.vers for a in chemin]
    eps_ = {e for n in nodes for e in net.episodes.get(n, [])}
    D = sum(e[2] if sc.D_haut else e[1] for e in eps_)
    hors_bornes = t > sc.horizon or d > sc.epsilon
    return dict(faisable=not hors_bornes, admissible=not (hors_bornes or violations or dv),
                raison="horizon dépassé" if t > sc.horizon else "budget dépassé" if d > sc.epsilon else "",
                duree=t, deficit_eau=d, deficit_vivres=dv, R_hommes=round(Rh, 3),
                R_chevaux=round(Rc, 3), D=round(D, 3), jours_neige=jn, jours_chaleur=jc,
                episodes=";".join(sorted(e[0] for e in eps_)), violations=violations)


def force_brute(net: Reseau, sc: Scenario, b: Besoins) -> Solution:
    """Marches bornées par H, retours et attentes compris. Réservé aux petits graphes."""
    _valider(net, sc, b)
    t0 = time.perf_counter()
    best = None
    pile = [(net.origine, 0, [], [], [])]
    while pile:
        node, t, chemin, attentes, etapes = pile.pop()
        if node == net.destination:
            r = simuler(net, sc, b, chemin, attentes)
            if r["faisable"]:
                cle = (r["duree"], r["deficit_eau"])
                if best is None or cle < best[0]:
                    best = (cle, etapes)
            continue
        fin = min(sc.horizon, best[0][0]) if best else sc.horizon
        for a in net.sortants(node):
            for depart in range(t, fin if sc.attente else min(fin, t+1)):
                if a.ferme(mois_du_jour(sc, depart)):
                    continue
                arrivee = depart + duree_arc(a, sc, b, depart)
                if arrivee <= fin:
                    pause = [("attente", node, t, depart)] if depart > t else []
                    pile.append((a.vers, arrivee, chemin + [a], attentes + [depart-t],
                                 etapes + pause + [("marche", a.leg_id, depart, arrivee)]))
    if best is None:
        return Solution("force brute", False, secondes=time.perf_counter() - t0, statut="infaisable")
    (arr, deficit), steps = best
    return Solution("force brute", True, arr, deficit, steps, time.perf_counter()-t0, statut="optimal")


class Front(list):
    """Liste de témoins avec certificat d'épuisement du domaine ε."""
    def __init__(self, points, complet, motif, epsilon_suivant=None):
        super().__init__(points)
        self.complet = complet
        self.motif = motif
        self.epsilon_suivant = epsilon_suivant


def front_rcspp(net: Reseau, sc: Scenario, b: Besoins, methode=etiquetage, max_points: int | None = None) -> Front:
    """Énumère les vecteurs (arrivée, déficit). Chaque résolution optimale réduit ε d'au moins un jour."""
    from dataclasses import replace
    _valider(net, sc, b)
    if max_points is not None and not _entier_positif_ou_nul(max_points):
        raise ValueError("Plafond de points entier positif ou nul requis")
    pts, eps = [], sc.epsilon
    while max_points is None or len(pts) < max_points:
        sol = methode(net, replace(sc, epsilon=eps), b)
        if not sol.faisable or sol.statut != "optimal":
            return Front(pts, sol.statut == "infaisable", sol.statut, eps)
        if (not _entier_positif_ou_nul(sol.deficit) or sol.deficit > eps
                or (pts and sol.arrivee <= pts[-1].arrivee)):
            raise ValueError("Violation de l'ordre strict du front")
        pts.append(sol)
        if sol.deficit == 0:
            return Front(pts, True, "déficit nul")
        eps = sol.deficit - 1
    return Front(pts, False, "plafond de points", eps)


# ======================================================================================== 3. dépôts
def _jours_arcs(net, sc, b, chemin):
    t, out = 0, []
    for a in chemin:
        tau = duree_arc(a, sc, b, t)
        out.append(tau)
        t += tau
    return out


def _depot_model(net, sc, b, chemin, res, solveur, ouverts=None, max_depots=None, besoin_extra=None,
                 capacite_extra=None):
    from ortools.linear_solver import pywraplp
    _valider_plan(net, sc, b, chemin)
    if res not in ("eau", "vivres") or (max_depots is not None and not _entier_positif_ou_nul(max_depots)):
        raise ValueError("Ressource ou plafond de dépôts invalide")
    cap = b.autonomie_eau if res == "eau" else b.autonomie_vivres[sc.colonne]
    durees = _jours_arcs(net, sc, b, chemin)
    tau = [t + (besoin_extra or {}).get(a.leg_id, 0.0) for t, a in zip(durees, chemin)]
    nodes = [net.origine] + [a.vers for a in chemin]
    K = len(chemin)
    dates = [0, *itertools.accumulate(durees)]
    capacites = [cap + (capacite_extra or {}).get(n, 0.0) for n in nodes[:-1]]
    if any(not math.isfinite(x) or x < 0 for x in tau + capacites):
        raise ValueError("Besoin ou capacité invalide")
    fermes = [a.leg_id for a, t in zip(chemin, dates) if a.ferme(mois_du_jour(sc, t))]
    out = dict(ressource=res, capacite=cap, jours_arcs=tau, noeuds=nodes, faisable=False,
               calendrier=dates, arcs_fermes=fermes, portee="stock sur trajet fixé sans attente",
               arcs_trop_longs=[chemin[k].leg_id for k in range(K) if tau[k] > capacites[k]])
    if fermes or dates[-1] > sc.horizon:
        return dict(out, statut="infaisable", code_natif="CALENDRIER",
                    raison="fermeture" if fermes else "horizon dépassé")
    if not K:
        return dict(out, faisable=True, statut="optimal", code_natif="TRIVIAL", cout=0., borne=0.,
                    livraisons={}, visites=[], stocks=[], depots=[], duaux_capacite={}, duaux_besoin={})
    cumul = np.concatenate([[0.0], np.cumsum([a.ortho_km * sc.f for a in chemin])])
    s = pywraplp.Solver.CreateSolver(solveur)
    if s is None:
        return dict(out, statut="erreur", code_natif="INDISPONIBLE")
    y = [s.NumVar(0, s.infinity(), f"y{k}") for k in range(K)]          # stock au départ de l'étape k (jours)
    q = [s.NumVar(0, s.infinity(), f"q{k}") for k in range(K)]          # livraison au dépôt k (jours)
    r = [s.NumVar(0, s.infinity() if fournit(net, sc, res, nodes[k]) else 0, f"r{k}") for k in range(K)]
    capc = [s.Add(y[k] <= capacites[k]) for k in range(K)]
    bal = [s.Add(r[0] + q[0] - y[0] == 0)]
    for k in range(1, K):                                                # y_{k-1} + q_k + r_k − y_k = τ_{k-1}
        bal.append(s.Add(y[k - 1] + q[k] + r[k] - y[k] == tau[k - 1]))
    # le stock au départ de chaque étape couvre l'arc suivant (correctif du 2026-12-16 : sans cette contrainte, une
    # livraison à l'arrivée pouvait compenser un stock négatif en route, ce qui est physiquement impossible)
    cover = [s.Add(y[k] >= tau[k]) for k in range(K)]
    z = []
    if solveur != "GLOP":
        cand = [k for k in range(1, K) if not fournit(net, sc, res, nodes[k])]
        for k in range(K):
            if k in cand:
                zk = s.BoolVar(f"z{k}")
                s.Add(q[k] <= cap * zk)                                   # grand M = capacité (serré)
                z.append((k, zk))
            else:
                s.Add(q[k] == 0) if k > 0 else None
        if max_depots is not None:
            s.Add(sum(zk for _, zk in z) <= max_depots)
    if ouverts is not None:                                              # force brute : dépôts imposés
        for k in range(1, K):
            if k not in ouverts:
                s.Add(q[k] == 0)
    s.Minimize(sum(cumul[k] * q[k] for k in range(K)))
    st = s.Solve()
    code = _code_solveur(st)
    out.update(code_natif=code, statut={"OPTIMAL": "optimal", "FEASIBLE": "faisable",
               "INFEASIBLE": "infaisable", "NOT_SOLVED": "indéterminé"}.get(code, "erreur"))
    if code not in ("OPTIMAL", "FEASIBLE"):
        return out
    livraisons, visites = defaultdict(float), []
    for k, a in enumerate(chemin):
        charge = q[k].solution_value()
        if charge > 1e-9:
            livraisons[nodes[k]] += charge
        visites.append(dict(index=k, noeud=nodes[k], arc=a.leg_id, depart=dates[k], arrivee=dates[k+1],
                            cumul_km=float(cumul[k]), livraison=charge, gratuit=r[k].solution_value(),
                            stock=y[k].solution_value(), besoin=tau[k], cout=float(cumul[k])*charge))
    cout = s.Objective().Value()
    out.update(faisable=True, cout=cout, livraisons=dict(livraisons), visites=visites,
               stocks=[v['stock'] for v in visites], borne=cout if code == "OPTIMAL" else s.Objective().BestBound())
    if solveur == "GLOP":
        if code != "OPTIMAL":
            return out
        # Une perturbation par identifiant modifie toutes ses occurrences.
        besoins, capacite = defaultdict(float), defaultdict(float)
        for k, a in enumerate(chemin):
            besoins[a.leg_id] += (bal[k+1].dual_value() if k+1 < K else 0.) + cover[k].dual_value()
            capacite[nodes[k]] += capc[k].dual_value()
        out.update(duaux_besoin=dict(besoins), duaux_capacite=dict(capacite))
    else:
        out["visites_depots"] = [k for k, _ in z if q[k].solution_value() > 1e-9]
        # dépôts qui livrent réellement (une ouverture sans livraison, gratuite ici, n'est pas comptée)
        out.update(depots=[nodes[k] for k, zk in z if zk.solution_value() > 0.5 and q[k].solution_value() > 1e-9])
    return out


def depots_pl(net, sc, b, chemin, res="vivres", besoin_extra=None, capacite_extra=None) -> dict:
    """PL (simplexe GLOP) : livraisons minimales (jours × km depuis la base) pour tenir l'autonomie ; duaux :
    valeur marginale d'un jour de besoin sur chaque arc et d'un jour de capacité à chaque étape (perturbations
    besoin_extra / capacite_extra : vérification par différences finies)."""
    return _depot_model(net, sc, b, chemin, res, "GLOP", besoin_extra=besoin_extra, capacite_extra=capacite_extra)


def depots_plne(net, sc, b, chemin, res="vivres", max_depots=None) -> dict:
    """Le plafond porte sur les visites livrées hors origine et hors ravitaillement gratuit."""
    return _depot_model(net, sc, b, chemin, res, "SCIP", max_depots=max_depots)


def depots_front(net, sc, b, chemin, res="vivres") -> list:
    """ε-contrainte sur le nombre de dépôts ouverts : (dépôts autorisés, coût minimal)."""
    nodes = [net.origine] + [a.vers for a in chemin]
    n = sum(1 for k in range(1, len(chemin)) if not fournit(net, sc, res, nodes[k]))
    return [dict(max_depots=k, **depots_plne(net, sc, b, chemin, res, k)) for k in range(n + 1)]


def depots_force_brute(net, sc, b, chemin, res="vivres") -> list:
    nodes = [net.origine] + [a.vers for a in chemin]
    cand = [k for k in range(1, len(chemin)) if not fournit(net, sc, res, nodes[k])]
    best = {}
    for r_ in range(len(cand) + 1):
        for S in itertools.combinations(cand, r_):
            o = _depot_model(net, sc, b, chemin, res, "GLOP", ouverts=set(S))
            if o["faisable"]:
                for k in range(r_, len(cand) + 1):
                    if k not in best or o["cout"] < best[k] - 1e-9:
                        best[k] = o["cout"]
    return [dict(max_depots=k, faisable=k in best, cout=best.get(k)) for k in range(len(cand) + 1)]


# ======================================================================================== 4–5. multi-objectif
def option_de(chemin: list) -> str:
    return " / ".join(dict.fromkeys(a.option for a in chemin))


def evaluer(net: Reseau, b: Besoins, grille: dict | None = None, mois=range(1, 13)) -> pd.DataFrame:
    """Critères de chaque alternative (option × mois de départ) dans chaque scénario de la grille (sans attente,
    vivres comptés en jours de manque et non en infaisabilité : l'ensemble admissible ne dépend pas de θ, H4)."""
    g = grille or GRILLE
    keys = list(g)
    rows = []
    for ch in net.chemins():
        opt = option_de(ch)
        for M in mois:
            for combo in itertools.product(*(g[k] for k in keys)):
                p = dict(zip(keys, combo))
                sc = Scenario(mois=M, attente=False, **p)
                r = simuler(net, sc, b, ch, vivres_dur=False)
                rows.append(dict(cas=net.cas, option=opt, mois=M, alternative=f"{opt} — départ en {MOIS_FR[M - 1]}",
                                 arcs=";".join(a.leg_id for a in ch), **p, **{k: v for k, v in r.items()
                                                                              if k != "faisable"}))
    return pd.DataFrame(rows)


def domine(a: np.ndarray, b_: np.ndarray, tol: float = 1e-9) -> bool:
    return bool(np.all(a <= b_ + tol) and np.any(a < b_ - tol))


def efficaces(F: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    n = len(F)
    return np.array([not any(domine(F[j], F[i], tol) for j in range(n) if j != i) for i in range(n)])


def verdicts_prop1(lo: np.ndarray, hi: np.ndarray) -> list:
    """Proposition 1 au niveau des alternatives (boîtes indépendantes) : 'N' nécessairement efficace (efficace en
    θ⁻ : elle au pire, les autres au mieux), 'P' possiblement seulement (efficace en θ⁺), 'D' toujours dominée."""
    out = []
    for i in range(len(lo)):
        fav = hi.copy()
        fav[i] = lo[i]
        if not efficaces(fav)[i]:
            out.append("D")
            continue
        unf = lo.copy()
        unf[i] = hi[i]
        out.append("N" if efficaces(unf)[i] else "P")
    return out


def supportees(F: np.ndarray, eff: np.ndarray) -> np.ndarray:
    """Solution efficace optimale pour des poids strictement positifs (somme pondérée normalisée) : PL sur les poids
    max δ s.c. w ≥ δ, Σw = 1, w·(G_i − G_j) ≤ 0 pour tout j (G : critères ramenés à [0, 1])."""
    from scipy.optimize import linprog
    span = F.max(0) - F.min(0)
    keep = span > 1e-12
    if not keep.any():
        return eff.copy()
    G = (F[:, keep] - F.min(0)[keep]) / span[keep]
    k = G.shape[1]
    out = np.zeros(len(F), bool)
    for i in np.flatnonzero(eff):
        A = [np.append(G[i] - G[j], 0.0) for j in range(len(F)) if j != i]
        A += [np.append(-np.eye(k)[c], 1.0) for c in range(k)]          # δ − w_c ≤ 0
        bnd = np.zeros(len(A))
        r = linprog(np.append(np.zeros(k), -1.0), A_ub=np.array(A), b_ub=bnd,
                    A_eq=[np.append(np.ones(k), 0.0)], b_eq=[1.0], bounds=[(0, 1)] * k + [(None, 1)], method="highs")
        out[i] = r.status == 0 and -r.fun > 1e-9
    return out


def epsilon_contrainte(F: np.ndarray, obj: int, contr: int, eps: float) -> int | None:
    """Indice minimisant F[:, obj] sous F[:, contr] ≤ eps (départage lexicographique sur les autres critères)."""
    ok = np.flatnonzero(F[:, contr] <= eps + 1e-9)
    if not len(ok):
        return None
    order = sorted(ok, key=lambda i: (F[i, obj], *F[i]))
    return int(order[0])


def analyse(df: pd.DataFrame) -> pd.DataFrame:
    """Par alternative : bornes de chaque critère sur la grille, verdict de la Proposition 1, part des scénarios
    communs où elle est efficace, et efficacité / support dans les scénarios prudent et favorable."""
    alts = df.drop_duplicates("alternative")[["cas", "alternative", "option", "mois", "arcs"]].reset_index(drop=True)
    g = df.groupby("alternative", sort=False)
    lo = g[CRITERES].min().loc[alts.alternative].to_numpy(float)
    hi = g[CRITERES].max().loc[alts.alternative].to_numpy(float)
    alts["verdict_prop1"] = verdicts_prop1(lo, hi)
    keys = [k for k in GRILLE if k in df.columns]
    share = np.zeros(len(alts))
    n_sc = 0
    for _, grp in df.groupby(keys, sort=False):
        grp = grp.set_index("alternative").loc[alts.alternative]
        share += efficaces(grp[CRITERES].to_numpy(float))
        n_sc += 1
    alts["part_scenarios_efficace"] = share / n_sc
    for nom, sel in (("prudent", dict(f=1.5, m=0.5, s=0.4, inconnu="absent", cheval_bas=False, D_haut=True)),
                     ("favorable", dict(f=1.2, m=1.0, s=1.0, inconnu="present", cheval_bas=True, D_haut=False))):
        q = df
        for k, v in sel.items():
            q = q[q[k] == v]
        q = q.set_index("alternative").loc[alts.alternative]
        F = q[CRITERES].to_numpy(float)
        e = efficaces(F)
        alts[f"efficace_{nom}"] = e
        alts[f"supportee_{nom}"] = supportees(F, e)
        for c in CRITERES + ["deficit_vivres"]:
            alts[f"{c}_{nom}"] = q[c].to_numpy()
    for j, c in enumerate(CRITERES):
        alts[f"{c}_min"], alts[f"{c}_max"] = lo[:, j], hi[:, j]
    return alts


def attentes_de(sol: "Solution") -> list:
    """Attentes avant chaque arc, reconstituées depuis les étapes d'une solution (rejouer un plan)."""
    out, pending = [], 0
    for st in sol.etapes:
        if st[0] == "attente":
            pending += st[3] - st[2]
        else:
            out.append(pending)
            pending = 0
    return out


def diagnostic(net: Reseau, sc: Scenario, b: Besoins) -> list:
    """Explique une infaisabilité : pour chaque itinéraire élémentaire, ce qui bloque sans attente (fermeture,
    vivres, horizon, budget de jours sans eau). Lecture pédagogique, pas une preuve d'infaisabilité (l'attente peut
    lever une fermeture : le solveur l'a déjà essayée)."""
    from dataclasses import replace
    out = []
    for ch in net.chemins():
        r = simuler(net, replace(sc, attente=False), b, ch, vivres_dur=False, fermetures_dures=False)
        causes = []
        if r["violations"]:
            causes.append("arc(s) fermé(s) au départ : " + ", ".join(r["violations"]))
        F = b.autonomie_vivres[sc.colonne]
        longs = [a.leg_id for a in ch if duree_arc(a, sc, b, 0) > F]
        if longs:
            causes.append(f"arc(s) plus long(s) que l'autonomie en vivres ({F} j) : " + ", ".join(sorted(set(longs))))
        elif r["deficit_vivres"]:
            causes.append(f"{r['deficit_vivres']} jour(s) sans vivres sans ravitaillement intermédiaire")
        if r["duree"] > sc.horizon:
            causes.append(f"durée {r['duree']} j > horizon {sc.horizon} j")
        if r["deficit_eau"] > sc.epsilon:
            causes.append(f"{r['deficit_eau']} jour(s) sans eau > budget ε = {sc.epsilon:g}")
        out.append(dict(itineraire=" → ".join([net.origine] + [a.vers for a in ch]), duree=r["duree"],
                        jours_sans_eau=r["deficit_eau"], jours_sans_vivres=r["deficit_vivres"],
                        causes=causes or ["aucune cause sans attente : l'attente ou le budget ε joue"]))
    return out


def exhaustif(net: Reseau, sc: Scenario, b: Besoins, plafond: int = 400_000) -> tuple:
    """Exploration exhaustive des états (étape, date, eau, vivres, déficit) SANS dominance : méthode de contrôle
    indépendante de l'étiquetage. Renvoie ((arrivée, déficit) ou None, nombre d'états) ; (\"plafond\", n) si le
    nombre d'états dépasse le plafond (résultat non exécuté, jamais présenté comme une concordance)."""
    W, F, H, eps = b.autonomie_eau, b.autonomie_vivres[sc.colonne], sc.horizon, sc.epsilon
    start = (net.origine, 0, W, F, 0)
    seen, front, best = {start}, [start], None
    while front:
        nxt = []
        for (n, t, w, f, d) in front:
            if n == net.destination:
                if best is None or (t, d) < best:
                    best = (t, d)
                continue
            succ = []
            for a in net.sortants(n):
                if a.ferme(mois_du_jour(sc, t)):
                    continue
                tau = duree_arc(a, sc, b, t)
                if t + tau > H or f < tau or d + max(0, tau - w) > eps:
                    continue
                succ.append((a.vers, t + tau, W if fournit(net, sc, "eau", a.vers) else max(0, w - tau),
                             F if fournit(net, sc, "vivres", a.vers) else f - tau, d + max(0, tau - w)))
            if sc.attente and t + 1 <= H:
                fe, fv = fournit(net, sc, "eau", n), fournit(net, sc, "vivres", n)
                d2 = d + (0 if fe or w >= 1 else 1)
                if (fv or f >= 1) and d2 <= eps:
                    succ.append((n, t + 1, W if fe else max(0, w - 1), F if fv else f - 1, d2))
            for st in succ:
                if st not in seen:
                    seen.add(st)
                    nxt.append(st)
                    if len(seen) > plafond:
                        return "plafond", len(seen)
        front = nxt
    return best, len(seen)
