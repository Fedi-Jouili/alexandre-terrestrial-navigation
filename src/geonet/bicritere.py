"""Durée et exposition climatique : modèle bicritère du protocole confirmatoire (experiments/PROTOCOL_geo.md).

Indicateur d'exposition (climat MODERNE, approximation déclarée) :
- mois sec au sens de Bagnouls et Gaussen (1957) : P < 2T, P = précipitations du mois (mm), T = température moyenne
  du mois (°C) ; source principale WorldClim 2.1 (10′, 1970–2000), T = (tmin + tmax) / 2 ; variante NASA POWER
  (maille ≈ 0,5°, 2001–2025), P = PRECTOTCORR × 30,4, T = T2M ;
- fraction sèche d'un arc pour le mois m : part de sa longueur (pondération par la longueur des segments, milieu de
  chaque segment) située dans une maille sèche ce mois-là ;
- exposition d'un arc parcouru à partir du jour t : e = jours de marche de l'arc (duree_arc, neige comprise) × fraction
  sèche du mois de départ, comptée en CENTIÈMES de jour (entier) pour que les solveurs se comparent exactement ;
- E d'un itinéraire = somme des expositions de ses arcs ; l'attente à une étape n'expose pas (on ne marche pas).
L'indicateur mesure une exposition à la sécheresse climatique moderne le long du trajet ; il ne dit rien de l'eau
disponible (aucune donnée hydrographique n'intervient).

Solveurs (exacts) :
- programmation dynamique sur le réseau espace-temps : E*(n, τ) = exposition minimale pour être au nœud n au jour τ,
  attente permise et gratuite, donc E* décroissante en τ ; le front de Pareto (durée T, exposition E) est l'ensemble
  des (τ, E*(destination, τ)) où E* diminue strictement ; le premier point est l'arrivée au plus tôt ;
- PLNE ε-contrainte (OR-Tools, SCIP) sur le même réseau espace-temps : min T sous E ≤ ε ;
- énumération exhaustive (petites instances, tests).
"""
from __future__ import annotations

import io
import math
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np

from src.logistics import model as lm

ROOT = Path(__file__).resolve().parents[2]
WC = ROOT / "Data" / "raw" / "logistics" / "climate" / "worldclim"
INF = 10 ** 12


# ------------------------------------------------------------------------------------------------ mois secs
@lru_cache(maxsize=2)
def mois_secs_worldclim() -> dict:
    """Masques des mois secs (P < 2T) sur la grille WorldClim 10′ mondiale (12 × 1080 × 2160 booléens ; NaN = mer)."""
    from PIL import Image

    def lire(v, m):
        with zipfile.ZipFile(WC / f"wc2.1_10m_{v}.zip") as z, z.open(f"wc2.1_10m_{v}_{m:02d}.tif") as h:
            im = Image.open(io.BytesIO(h.read()))
            nod = float(str(im.tag_v2.get(42113)).strip("\x00 "))
            a = np.asarray(im, dtype=np.float32)
        return np.where((a == np.float32(nod)) | (a < -1e30), np.nan, a)
    sec = np.zeros((12, 1080, 2160), dtype=np.float32)
    for m in range(1, 13):
        P, T = lire("prec", m), (lire("tmin", m) + lire("tmax", m)) / 2
        s = (P < 2 * T).astype(np.float32)
        s[np.isnan(P) | np.isnan(T)] = np.nan
        sec[m - 1] = s
    return dict(sec=sec, ouest=-180.0, nord=90.0, pas=1 / 6)


def mois_secs_power(zones: list) -> list:
    """Variante POWER : pour chaque point de grille, 12 booléens P < 2T (P = PRECTOTCORR × 30,4 mm, T = T2M)."""
    return [dict(lon=z["lon"], lat=z["lat"], sec=[float(z["pluie"][m] * 30.4 < 2 * z["t2m"][m]) for m in range(12)])
            for z in zones]


def fractions_seches(coords: list, source: str = "worldclim", zones: list | None = None, power=None) -> tuple[list, float]:
    """12 fractions sèches d'un tracé (liste de (lon, lat)) et part de la longueur sans donnée climatique."""
    c = np.asarray(coords, dtype=float)
    if len(c) < 2:
        c = np.vstack([c, c])
    mid = (c[1:] + c[:-1]) / 2
    from src.geonet.relief import haversine
    w = haversine(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1])
    if w.sum() <= 0:
        w = np.ones(len(mid))
    if source == "worldclim":
        g = mois_secs_worldclim()
        r = np.clip(((g["nord"] - mid[:, 1]) / g["pas"]).astype(int), 0, 1079)
        k = np.clip(((mid[:, 0] - g["ouest"]) / g["pas"]).astype(int), 0, 2159)
        S = g["sec"][:, r, k]                                  # 12 × segments
    else:
        pts = power or mois_secs_power(zones)
        lo, la = np.array([p["lon"] for p in pts]), np.array([p["lat"] for p in pts])
        x, y = mid[:, :1], mid[:, 1:]
        idx = np.argmin(((lo - x) * np.cos(np.radians(y))) ** 2 + (la - y) ** 2, axis=1)
        S = np.asarray([pts[i]["sec"] for i in idx]).T
    ok = np.isfinite(S).all(axis=0)
    manque = float(w[~ok].sum() / w.sum())
    if not ok.any():
        return [float("nan")] * 12, 1.0
    fr = ((S[:, ok] @ w[ok]) / w[ok].sum()).clip(0, 1).tolist()
    return fr, manque


# ------------------------------------------------------------------------------------------------ exposition
def exposition(a: lm.Arc, frac: dict, sc: lm.Scenario, b: lm.Besoins, t: int) -> int:
    """Exposition (centièmes de jour) de l'arc a parcouru à partir du jour t."""
    d = lm.duree_arc(a, sc, b, t)
    return int(round(100 * d * frac[a.leg_id][lm.mois_du_jour(sc, t) - 1]))


def front_pd(net: lm.Reseau, sc: lm.Scenario, b: lm.Besoins, frac: dict) -> dict:
    """Front de Pareto exact (T, E) par programmation dynamique sur le réseau espace-temps (attente gratuite si autorisée)."""
    H = sc.horizon
    noeuds = sorted({net.origine, net.destination} | {a.de for a in net.arcs} | {a.vers for a in net.arcs})
    E = {n: [INF] * (H + 1) for n in noeuds}
    pred = {n: [None] * (H + 1) for n in noeuds}
    E[net.origine][0] = 0
    for t in range(H + 1):
        for n in noeuds:
            if sc.attente and t > 0 and E[n][t - 1] < E[n][t]:                      # attente (gratuite)
                E[n][t], pred[n][t] = E[n][t - 1], ("attente", n, t - 1, None)
        for n in noeuds:
            if E[n][t] >= INF or n == net.destination:
                continue
            # À coût inchangé dans le même mois, le départ précédent domine :
            # on peut attendre gratuitement à l'arrivée. Réexaminer à chaque frontière.
            if sc.attente and t % 30 and E[n][t] >= E[n][t - 1]:
                continue
            m = lm.mois_du_jour(sc, t)
            for a in net.sortants(n):
                if a.ferme(m):
                    continue
                t2 = t + lm.duree_arc(a, sc, b, t)
                if t2 > H:
                    continue
                e2 = E[n][t] + exposition(a, frac, sc, b, t)
                if e2 < E[a.vers][t2]:
                    E[a.vers][t2], pred[a.vers][t2] = e2, ("marche", n, t, a.leg_id)
    d = net.destination
    points, best = [], INF
    for t in range(H + 1):
        if E[d][t] < best:
            best = E[d][t]
            points.append(dict(T=t, E=int(best), **_reconstruire(pred, d, t)))
    return dict(points=points, faisable=bool(points))


def _reconstruire(pred: dict, n: str, t: int) -> dict:
    arcs, attente, k = [], 0, (n, t)
    while pred[k[0]][k[1]] is not None:
        kind, n0, t0, leg = pred[k[0]][k[1]]
        if kind == "marche":
            arcs.append((leg, t0))
        else:
            attente += 1
        k = (n0, t0)
    return dict(arcs=[x[0] for x in arcs[::-1]], departs=[x[1] for x in arcs[::-1]], attente=attente)


def plus_tot(net: lm.Reseau, sc: lm.Scenario, b: lm.Besoins) -> int | None:
    """Arrivée au plus tôt (Dijkstra dépendant du temps, FIFO, attente permise) : contrôle indépendant du front."""
    import heapq
    if not sc.attente:
        # Sans attente, arriver plus tôt à un lieu peut faire manquer une réouverture.
        # Conserver les dates distinctes au lieu de supposer la propriété FIFO.
        atteints = [set() for _ in range(sc.horizon+1)]
        atteints[0].add(net.origine)
        for t, noeuds in enumerate(atteints):
            if net.destination in noeuds:
                return t
            for u in noeuds:
                for a in net.sortants(u):
                    if not a.ferme(lm.mois_du_jour(sc, t)):
                        t2 = t + lm.duree_arc(a, sc, b, t)
                        if t2 <= sc.horizon:
                            atteints[t2].add(a.vers)
        return None
    best = {net.origine: 0}
    tas = [(0, net.origine)]
    while tas:
        t, n = heapq.heappop(tas)
        if n == net.destination:
            return t
        if t > best.get(n, INF):
            continue
        for a in net.sortants(n):
            # la durée dépend du mois de départ (neige) : partir plus tard peut faire arriver plus tôt ; on retient le
            # meilleur départ t + w (attente permise), ce qui rend la fonction d'arrivée croissante (Dijkstra exact)
            t2 = INF
            depart = t
            while depart < min(t2, sc.horizon):
                if not a.ferme(lm.mois_du_jour(sc, depart)):
                    t2 = min(t2, depart + lm.duree_arc(a, sc, b, depart))
                depart += 30 - depart % 30
            if t2 <= sc.horizon and t2 < best.get(a.vers, INF):
                best[a.vers] = t2
                heapq.heappush(tas, (t2, a.vers))
    return None


def _arcs_admissibles(net, sc, b, frac, eps):
    """Réduction exacte du flot. Bornes de consommation avant et après chaque transition.

    Deux passes vectorisées indépendantes de front_pd. Un arc est gardé s'il
    appartient à au moins une marche admissible, y compris les attentes.
    """
    ids = {n: i for i, n in enumerate(sorted({net.origine, net.destination}
           | {a.de for a in net.arcs} | {a.vers for a in net.arcs}))}
    H = sc.horizon
    pref = np.full((H+1, len(ids)), INF, dtype=np.int64)
    suff = pref.copy()
    pref[0, ids[net.origine]] = 0
    suff[:, ids[net.destination]] = 0
    mois = {}
    for t in range(H):
        m = lm.mois_du_jour(sc, t)
        if m not in mois:
            arcs = [a for a in net.arcs if a.de != net.destination and not a.ferme(m)]
            data = [(ids[a.de], ids[a.vers], lm.duree_arc(a, sc, b, t), exposition(a, frac, sc, b, t)) for a in arcs]
            if sc.attente:
                data.extend((i, i, 1, 0) for n, i in ids.items() if n != net.destination)
            mois[m] = (*np.asarray(data, dtype=np.int64).reshape(-1, 4).T, arcs)
        u, v, dt, e, _ = mois[m]
        ok = (t + dt <= H) & (pref[t, u] + e <= eps)
        np.minimum.at(pref, (t + dt[ok], v[ok]), pref[t, u[ok]] + e[ok])
    noms = list(ids)
    out = []
    for t in reversed(range(H)):
        u, v, dt, e, arcs = mois[lm.mois_du_jour(sc, t)]
        cout = e + suff[np.minimum(t + dt, H), v]
        ok = (t + dt <= H) & (pref[t, u] + cout <= eps)
        np.minimum.at(suff[t], u[ok], cout[ok])
        for i in np.flatnonzero(ok):
            a = arcs[i] if i < len(arcs) else None
            d = int(dt[i])
            out.append(((noms[u[i]], t), (noms[v[i]], t + d), d,
                        "marche" if a else "attente", a.leg_id if a else None))
    return out


def plne_epsilon(net: lm.Reseau, sc: lm.Scenario, b: lm.Besoins, frac: dict, eps: int,
                 limite_s: float = 120.0, borne_rejouee: int | None = None) -> dict:
    """min T sous E ≤ ε, PLNE (OR-Tools SCIP) sur le réseau espace-temps du modèle M1 (attente permise)."""
    from ortools.linear_solver import pywraplp
    import dataclasses
    if eps < 0:
        raise ValueError("Budget négatif")
    if net.origine == net.destination:
        return dict(statut="optimal", T=0, E=0, variables=0, code_natif="TRIVIAL")
    if borne_rejouee is not None:
        sc = dataclasses.replace(sc, horizon=min(sc.horizon, borne_rejouee))
    arcs = _arcs_admissibles(net, sc, b, frac, eps)
    s = pywraplp.Solver.CreateSolver("SCIP")
    if not s:
        return dict(statut="non conclu", raison="SCIP indisponible")
    s.SetTimeLimit(max(1, int(limite_s * 1000)))
    x = [s.BoolVar(f"x{i}") for i in range(len(arcs))]
    sommets = {u for u, *_ in arcs} | {v for _, v, *_ in arcs}
    fin = [v for v in sommets if v[0] == net.destination]
    y = {v: s.BoolVar(f"y{v[1]}") for v in fin}
    out_, in_ = {}, {}
    for i, (u, v, *_) in enumerate(arcs):
        out_.setdefault(u, []).append(i)
        in_.setdefault(v, []).append(i)
    for v in sommets:
        o = sum(x[i] for i in out_.get(v, []))
        e = sum(x[i] for i in in_.get(v, []))
        if v == (net.origine, 0):
            s.Add(o - e == 1)
        elif v in y:
            s.Add(e - o == y[v])
        else:
            s.Add(o - e == 0)
    s.Add(sum(y.values()) == 1)
    par_id = {a.leg_id: a for a in net.arcs}
    expo = [exposition(par_id[arc[4]], frac, sc, b, arc[0][1]) if arc[3] == "marche" else 0 for arc in arcs]
    s.Add(sum(c * x[i] for i, c in enumerate(expo) if c) <= eps)
    s.Minimize(sum(v[1] * y[v] for v in y))
    st = s.Solve()
    if st not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        return dict(statut="infaisable" if st == pywraplp.Solver.INFEASIBLE else "non conclu", code=st,
                    code_natif=lm._code_solveur(st))
    return dict(statut="optimal" if st == pywraplp.Solver.OPTIMAL else "faisable", T=int(round(s.Objective().Value())),
                variables=s.NumVariables(), code_natif=lm._code_solveur(st), borne=s.Objective().BestBound(),
                E=int(sum(c for i, c in enumerate(expo) if x[i].solution_value() > 0.5)))


def force_brute(net: lm.Reseau, sc: lm.Scenario, b: lm.Besoins, frac: dict) -> list:
    """Front par énumération de tous les itinéraires avec attentes (petites instances seulement)."""
    sols = set()

    def dfs(n, t, e):
        if n == net.destination:
            sols.add((t, e))
            return
        if sc.attente and t < sc.horizon:
            dfs(n, t + 1, e)                                          # attendre un jour
        for a in net.sortants(n):
            if a.ferme(lm.mois_du_jour(sc, t)):
                continue
            t2 = t + lm.duree_arc(a, sc, b, t)
            if t2 <= sc.horizon:
                dfs(a.vers, t2, e + exposition(a, frac, sc, b, t))
    dfs(net.origine, 0, 0)
    front, best = [], INF
    for t, e in sorted(sols):
        if e < best:
            best = e
            front.append((t, e))
    return front


def proportionnalite(net: lm.Reseau, sc: lm.Scenario, b: lm.Besoins, frac: dict, k: int = 50) -> dict:
    """Les deux critères sont-ils proportionnels ? T et E de k itinéraires alternatifs (k plus courts chemins sur les
    durées sans saison, Yen), parcourus sans attente depuis le jour 0. Proportionnels ssi E/T est constant (CV = 0)."""
    import networkx as nx
    G = nx.DiGraph()
    for a in net.arcs:
        if not G.has_edge(a.de, a.vers) or G[a.de][a.vers]["w"] > a.ortho_km:
            G.add_edge(a.de, a.vers, w=a.ortho_km, a=a)
    vals, fermes, hors_horizon, examines = [], 0, 0, 0
    try:
        gen = nx.shortest_simple_paths(G, net.origine, net.destination, weight="w")
        for ch in gen:
            if len(vals) >= k:
                break
            examines += 1
            t, e, ok = 0, 0, True
            for u, v in zip(ch, ch[1:]):
                a = G[u][v]["a"]
                if a.ferme(lm.mois_du_jour(sc, t)):
                    fermes += 1
                    ok = False
                    break
                e += exposition(a, frac, sc, b, t)
                t += lm.duree_arc(a, sc, b, t)
            if ok and 0 < t <= sc.horizon:
                vals.append((t, e))
            elif ok:
                hors_horizon += 1
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        pass
    compte = dict(n=len(vals), examines=examines, fermes=fermes, hors_horizon=hors_horizon,
                  vecteurs=len(set(vals)), cible=k)
    if len(vals) < 2:
        return compte
    T, E = np.array(vals, float).T
    r = E / T
    return dict(**compte, pearson=float(np.corrcoef(T, E)[0, 1]) if T.std() and E.std() else None,
                cv_ratio=float(r.std() / r.mean()) if r.mean() else None, proportionnels=all(e*vals[0][0] == vals[0][1]*t for t, e in vals))


def elaguer(et: dict, seuil_neige: float, frac: dict) -> dict:
    """Élagage EXACT pour le couple (durée, exposition). L'arc u→w est retiré quand un lieu v donne u→v→w :
    - par deux arcs jamais enneigés au seuil considéré (durées fixes, jamais fermés) ;
    - en au plus autant de jours ;
    - avec, pour tout mois de départ m, e(u→v, m) + max(e(v→w, m), e(v→w, m+1)) ≤ e(u→w, m) en centièmes de jour
      (le second arc part au plus 20 jours plus tard, donc au mois m ou m+1).
    L'attente étant gratuite, tout itinéraire empruntant u→w est alors égalé ou amélioré sur les deux critères ; un arc
    enneigé ou fermé n'est jamais plus court ni moins exposé que sa valeur hors neige, d'où l'exactitude."""
    zon = {z["zone_id"]: z for z in et["zones"]}
    jamais = {a["leg_id"]: max(x / seuil_neige for x in zon[a["zone_id"]]["neige"]) < lm.SEUIL_NEIGE
              for a in et["arcs"]}

    def e(a, m):
        return int(round(100 * a["jours"] * frac[a["leg_id"]][m % 12]))
    out_ = {}
    for a in et["arcs"]:
        out_.setdefault(a["de"], {})[a["vers"]] = a
    garde = []
    for a in et["arcs"]:
        u, w = a["de"], a["vers"]
        domine = False
        for v, a1 in out_.get(u, {}).items():
            a2 = out_.get(v, {}).get(w)
            if (v != w and a2 is not None and jamais[a1["leg_id"]] and jamais[a2["leg_id"]]
                    and a1["jours"] + a2["jours"] <= a["jours"]
                    and all(e(a1, m) + max(e(a2, m), e(a2, m + 1)) <= e(a, m) for m in range(12))):
                domine = True
                break
        if not domine:
            garde.append(a)
    return dict(et, arcs=garde)
