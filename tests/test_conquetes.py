"""Étude complémentaire « ordre des conquêtes et détour côtier » : ordres exacts, conversion, extraits, intégration."""
from __future__ import annotations

import itertools
import math
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retro import alexandre as A, conquetes as C  # noqa: E402


def _matrice(graine, n):
    """Matrice asymétrique de plus courts chemins (fermeture métrique d'un graphe orienté aléatoire)."""
    rnd = random.Random(graine)
    noeuds = list(range(n))
    D = {a: {b: (0.0 if a == b else rnd.uniform(1, 20)) for b in noeuds} for a in noeuds}
    for k in noeuds:                                    # Floyd–Warshall : inégalité triangulaire, comme Dijkstra
        for a in noeuds:
            for b in noeuds:
                D[a][b] = min(D[a][b], D[a][k] + D[k][b])
    return D


@pytest.mark.parametrize("graine", range(12))
def test_held_karp_egal_a_l_enumeration_et_a_la_force_brute(graine):
    n = 3 + graine % 5                                  # 1 à 5 villes intermédiaires
    M = _matrice(graine, n + 2)
    debut, fin, villes = 0, n + 1, list(range(1, n + 1))
    brute = min(C.cout_ordre(M, [debut, *o, fin]) for o in itertools.permutations(villes))
    ordres = C.tous_les_ordres(M, debut, fin, villes)
    hk, ordre = C.held_karp(M, debut, fin, villes)
    assert math.isclose(ordres[0][0], brute) and math.isclose(hk, brute)
    assert math.isclose(C.cout_ordre(M, [debut, *ordre, fin]), hk) and sorted(ordre) == villes
    assert [c for c, _ in ordres] == sorted(c for c, _ in ordres) and len(ordres) == math.factorial(n)


def test_conversion_en_jours_d_armee():
    # 7 h de marche au facteur de construction de l'armée = 1 jour ; au facteur civil (0,75) l'armée va plus vite
    assert C.jours_armee(7.0, A.KAPPA_CONSTRUCTION, A.KAPPA_CONSTRUCTION) == pytest.approx(1.0)
    assert C.jours_armee(7.0, 0.75, A.kappa(30.0)) == pytest.approx(0.75 / A.kappa(30.0))
    assert C.jours_armee(7.0, 0.75, A.kappa(15.0)) == pytest.approx(2 * C.jours_armee(7.0, 0.75, A.kappa(30.0)))


def test_phases_coherentes():
    for code, ph in C.PHASES.items():
        ids = [ph["debut"], *ph["villes"], ph["fin"]]
        assert len(set(ids)) == len(ids) and all(i in C.VILLES for i in ids), code
    assert C.DETOUR["documente"][0] == C.DETOUR["direct"][0] and C.DETOUR["documente"][-1] == C.DETOUR["direct"][-1]
    assert sum(s["mois"] for s in C.SIEGES.values()) == 9


def test_extraits_verifies_mot_pour_mot():
    dossier = ROOT / "Data" / "raw" / "historical_texts"
    if not dossier.exists():
        pytest.skip("textes sources absents (Data/raw non distribué)")
    ok = C.verifier_extraits(dossier)
    assert all(ok.values()), {k: v for k, v in ok.items() if not v}


def _neo4j():
    try:
        from src.graphs.neo4j_client import connect
        g = connect(timeout=3)
        g.verify()
        return g
    except Exception:  # noqa: BLE001 - base indisponible : test d'intégration ignoré
        return None


def test_integration_neo4j_ordres_et_detour():
    g = _neo4j()
    if g is None:
        pytest.skip("Neo4j ne répond pas")
    from src.graphs import conquetes as GC
    with g:
        R = GC.Reseau(g, ("GEO-S1", "GEO-S2"))
        res = {("GEO-S1", "GEO-S2"): R, ("GEO-S1",): GC.Reseau(g, ("GEO-S1",))}
        p3 = GC.analyser_phase(g, "P3", reseaux=res)
        assert p3["rang"] == 1 and p3["meme_ordre"] and p3["n_ordres"] == 6
        for code in ("P1", "P2", "ENS"):
            r = GC.analyser_phase(g, code, reseaux=res)
            assert r["optimum"]["jours"] <= r["documente"]["jours"] + 1e-9
            assert r["documente"]["coords"] and r["documente"]["km"] > 0
        d = GC.analyser_detour(g, reseaux=res)
        assert d["documente"]["jours"] > d["direct"]["jours"] > 0 and d["mois_sieges"] == 9
        assert d["sieges"]["E08"]["neo4j"]                    # siège de Tyr lu dans Neo4j (Curt. 4.4)
