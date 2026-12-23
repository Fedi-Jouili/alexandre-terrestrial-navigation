"""Comparaison rétrospective (src/retro/alexandre.py) : étapes imposées exactes, rythme de marche, verdict."""
from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.geonet import bicritere as B, modele as M
from src.retro import alexandre as A  # noqa: E402
from src.logistics import model as lm  # noqa: E402


def _net(graine):
    rnd = random.Random(500 + graine)
    noeuds = list("OABCDEF")
    paires = list(zip(noeuds, noeuds[1:])) + [tuple(rnd.sample(noeuds, 2)) for _ in range(12)]
    arcs, frac = [], {}
    for i, (u, v) in enumerate(paires):
        leg = f"r{i}"
        ferme = (rnd.randint(1, 12),) if rnd.random() < 0.3 else ()
        arcs.append(lm.Arc(leg, u, v, "étape", "test", float(rnd.randint(1, 3)), 0.0, (), ((0.0,) * 12,), fermeture=ferme))
        frac[leg] = [rnd.choice([0.0, 0.5, 1.0]) for _ in range(12)]
    return M.ReseauGeo("T", arcs, {}, {}, {}, "O", "F", {}), frac


def _force_brute(net, frac, sc, etapes):
    b = lm.Besoins(vitesse=1.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
                   cheval_eau=(26.0, 39.0), autonomie_eau=99, autonomie_vivres={"bagages": 99, "legere": 99})
    sols = set()

    def dfs(n, t, e, k):
        if n == net.destination and k == len(etapes):
            sols.add((t, e))
            return
        if t < sc.horizon:
            dfs(n, t + 1, e, k)
        for a in net.sortants(n):
            if a.ferme(lm.mois_du_jour(sc, t)):
                continue
            t2 = t + lm.duree_arc(a, sc, b, t)
            if t2 <= sc.horizon:
                k2 = k + 1 if (k < len(etapes) and a.vers == etapes[k]) else k
                dfs(a.vers, t2, e + B.exposition(a, frac, sc, b, t), k2)
    dfs(net.origine, 0, 0, 0)
    front, best = [], B.INF
    for t, e in sorted(sols):
        if e < best:
            best = e
            front.append((t, e))
    return front


@pytest.mark.parametrize("graine", range(15))
def test_etapes_imposees_exactes(graine):
    net, frac = _net(graine)
    sc = lm.Scenario(mois=1 + graine % 12, f=1.0, m=1.0, s=0.5, horizon=9)
    for etapes in ([], ["B"], ["C", "E"]):
        r = A.resoudre(net, frac, sc, etapes)
        assert [(p["T"], p["E"]) for p in r["points"]] == _force_brute(net, frac, sc, etapes)
        legs = {a.leg_id: a for a in net.arcs}
        for p in r["points"]:                       # l'itinéraire rendu passe par les étapes, dans l'ordre
            reste = list(etapes)                    # appariement séquentiel (un lieu peut être traversé avant son tour)
            for v in [legs[k].vers for k in p["arcs"]]:
                if reste and v == reste[0]:
                    reste.pop(0)
            assert not reste


def _net_riche(graine):
    """Réseau aléatoire qui exerce toutes les branches de lm.duree_arc : neige (alerte selon le mois), montagne,
    fermetures, durées fractionnaires, plusieurs mailles par arc, égalités fréquentes d'exposition."""
    rnd = random.Random(900 + graine)
    noeuds = [f"p{i}" for i in range(9)]
    paires = list(zip(noeuds, noeuds[1:])) + [tuple(rnd.sample(noeuds, 2)) for _ in range(30)]
    arcs, frac = [], {}
    for i, (u, v) in enumerate(paires):
        leg = f"r{i:02d}"
        neige = tuple(tuple(rnd.choice([0.0, 0.4, 1.0, 2.5]) for _ in range(12)) for _ in range(rnd.choice([1, 1, 2])))
        ferme = tuple(sorted(rnd.sample(range(1, 13), rnd.randint(1, 3)))) if rnd.random() < 0.25 else ()
        arcs.append(lm.Arc(leg, u, v, "étape", "test", rnd.choice([0.6, 1.0, 1.7, 2.0, 3.2]),
                           rnd.choice([0.0, 1500.0, 2100.0, 3000.0]), (), neige, fermeture=ferme))
        frac[leg] = [rnd.choice([0.0, 0.25, 0.5, 1.0]) for _ in range(12)]
    return M.ReseauGeo("T", arcs, {}, {}, {}, noeuds[0], noeuds[-1], {}), frac


@pytest.mark.parametrize("graine", range(20))
def test_front_vectorise_identique_a_front_pd(graine):
    """front_couches = B.front_pd sur le réseau par couches : mêmes points, itinéraires, départs et attentes."""
    net, frac = _net_riche(graine)
    rnd = random.Random(graine)
    for attente in (True, False):
        sc = lm.Scenario(mois=1 + graine % 12, f=rnd.choice([1.0, 1.3]), m=rnd.choice([1.0, 0.7]),
                         s=rnd.choice([0.5, 0.3]), attente=attente, horizon=rnd.choice([25, 40, 70]))
        for etapes in ([], ["p4"], ["p2", "p6"], ["p7", "p3"]):
            n, f = A.par_couches(net, frac, etapes) if etapes else (net, frac)
            ref = B.front_pd(n, sc, A.BESOINS, f)["points"]
            for p in ref:
                p["arcs"] = [a.split("#")[0] for a in p["arcs"]]
            assert A.front_couches(net, frac, sc, etapes) == ref
            if len(ref) > 2:                    # points supportés : enveloppe exacte = programme linéaire du projet
                F = np.array([[p["T"], p["E"]] for p in ref], dtype=float)
                assert A.supportes(ref) == list(map(bool, lm.supportees(F, np.ones(len(F), bool))))


def test_rythme_de_marche():
    assert A.kappa(30.0) == pytest.approx(30.0 / (7 * 6 * 2.718281828 ** -0.175), rel=1e-6)
    # 7 h de marche au rythme de référence = 1 jour ; au rythme de 15 km/j, deux fois plus de marche
    assert A.jours_au_rythme(7.0, 0.0, 30.0) == 1
    assert A.jours_au_rythme(7.0, 0.0, 15.0) == 2
    assert A.jours_au_rythme(7.0, 3.0, 30.0) == 1 and A.jours_au_rythme(14.0, 3.0, 30.0) == 2   # gué : 3 h fixes


def test_verdict_separe_trace_et_duree():
    v = A.verdict(20, dict(T=16, E=0), dict(T=17, E=100), 300.0, 330.0, 17.0, True)
    assert v["ecart_duree_pct"] == 25.0 and v["ecart_trace_pct"] == 10.0 and v["ecart_exposition_j"] == 1.0
    v2 = A.verdict(60, dict(T=30, E=0), None, 500.0, None, None, False)
    assert "ecart_trace_km" not in v2
    # fronts (T, E) : (4, 3) est au-dessus de la corde (3, 4)–(6, 0) (vaut 2,67 en T = 4) : non supporté ;
    # des points alignés sur une arête de l'enveloppe restent supportés (optimaux, à égalité, pour un poids)
    pts = [dict(T=t, E=e) for t, e in ((2, 6), (3, 4), (4, 3), (6, 0))]
    assert A.supportes(pts) == [True, True, False, True]
    pts = [dict(T=t, E=e) for t, e in ((2, 600), (3, 450), (4, 300), (6, 0))]
    assert A.supportes(pts) == [True, True, True, True]
