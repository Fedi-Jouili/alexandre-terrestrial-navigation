"""Toute la campagne (334–323) : ordre exact des villes, relief continu, sensibilité, chaîne Neo4j."""
from __future__ import annotations

import itertools
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retro import alexandre as A, campagne as K, conquetes as C  # noqa: E402


def _matrice(graine: int, n: int) -> dict:
    """Matrice asymétrique de plus courts chemins (fermeture métrique d'un graphe orienté aléatoire)."""
    rnd = random.Random(graine)
    D = {a: {b: (0.0 if a == b else rnd.uniform(1, 20)) for b in range(n)} for a in range(n)}
    for k in range(n):                                   # Floyd–Warshall : inégalité triangulaire, comme Dijkstra
        for a in range(n):
            for b in range(n):
                D[a][b] = min(D[a][b], D[a][k] + D[k][b])
    return D


def _brute(M, debut, fin, villes):
    return min(K.cout(M, [debut, *o, fin]) for o in itertools.permutations(villes))


# ------------------------------------------------------------------------------------------------ solveurs
@pytest.mark.parametrize("graine", range(14))
def test_programme_lineaire_egal_force_brute(graine):
    n = 1 + graine % 7                                   # 1 à 7 villes
    M = _matrice(graine, n + 2)
    debut, fin, villes = 0, n + 1, list(range(1, n + 1))
    o = K.ordre_optimal(M, debut, fin, villes)
    assert sorted(o["ordre"]) == villes
    assert math.isclose(o["cout"], K.cout(M, [debut, *o["ordre"], fin]))
    assert math.isclose(o["cout"], _brute(M, debut, fin, villes), rel_tol=1e-9)


@pytest.mark.parametrize("graine", range(4))
def test_programme_lineaire_egal_held_karp(graine):
    """Au-delà de la force brute : 10 villes, programmation dynamique exacte de Held et Karp (src/retro/conquetes)."""
    M = _matrice(100 + graine, 12)
    villes = list(range(1, 11))
    o = K.ordre_optimal(M, 0, 11, villes)
    hk, _ = C.held_karp(M, 0, 11, villes)
    assert math.isclose(o["cout"], hk, rel_tol=1e-9)


@pytest.mark.parametrize("graine", range(8))
def test_enumeration_exacte_et_triee(graine):
    n = graine % 6 + 1
    M = _matrice(200 + graine, n + 2)
    villes = list(range(1, n + 1))
    e = K.enumerer(M, 0, n + 1, villes)
    assert e["n_ordres"] == math.factorial(n) and list(e["couts"]) == sorted(e["couts"])
    assert math.isclose(e["cout_min"], _brute(M, 0, n + 1, villes))
    assert math.isclose(K.cout(M, [0, *e["meilleur"], n + 1]), e["cout_min"])
    assert math.isclose(K.cout(M, [0, *e["pire"], n + 1]), e["cout_max"])


@pytest.mark.parametrize("graine", range(6))
def test_recherche_locale_ne_bat_jamais_l_optimum(graine):
    M = _matrice(300 + graine, 11)
    villes = list(range(1, 10))
    rnd = random.Random(graine)
    depart = villes[:]
    rnd.shuffle(depart)
    c, o = K.recherche_locale(M, 0, 10, depart)
    assert sorted(o) == villes and c >= K.ordre_optimal(M, 0, 10, villes)["cout"] - 1e-9


def test_analyser_rang_et_ecart():
    M = _matrice(7, 6)
    r = K.analyser(M, 0, 5, [1, 2, 3, 4], [0, 4, 3, 2, 1, 5])
    e = K.enumerer(M, 0, 5, [1, 2, 3, 4])
    assert r["rang"] == 1 + int(np.sum(e["couts"] < r["cout_documente"] - 1e-9))
    assert math.isclose(r["ecart"], r["cout_documente"] - e["cout_min"]) and r["ecart"] >= 0


def test_boucle_inverse():
    codes = ["ILI", *K.OUEST, "A", "B", "C", "BABF"]
    M = {a: {b: float(abs(i - j)) + (0.5 if j > i else 0.0) for j, b in enumerate(codes)} for i, a in enumerate(codes)}
    inv = K.boucle_inverse(M, codes)
    assert inv["sequence"] == ["ILI", *K.OUEST, "C", "B", "A", "BABF"]
    assert math.isclose(inv["cout"], K.cout(M, inv["sequence"]))
    assert K.boucle_inverse(M, ["ILI", "A", *K.OUEST, "B", "C", "BABF"]) is None   # l'ouest ne vient pas en tête


# ------------------------------------------------------------------------------------------------ définitions
def test_phases_contigues_et_ordre_libre():
    K.coherent()
    assert K.ORDRE_DOCUMENTE[0] == "ILI" and K.ORDRE_DOCUMENTE[-1] == "BABF"
    assert len(K.LIBRE["villes"]) == 25 and not set(K.BORNES) & set(K.LIBRE["villes"])
    assert K.DOCUMENTE_LIBRE[0] == "ILI" and K.DOCUMENTE_LIBRE[-1] == "BABF"
    assert all(len(ph["villes"]) <= 9 for ph in K.PHASES.values())          # énumération exacte possible
    for c, v in K.LIEUX.items():
        assert ("episode" in v) or ("place" in v and "extrait" in v), c      # emplacement et source pour chaque lieu


def test_extraits_verifies_mot_pour_mot():
    dossier = ROOT / "Data" / "raw" / "historical_texts"
    if not (dossier / K.ARRIEN).exists():
        pytest.skip("textes sources absents (Data/raw non distribué)")
    ok = K.verifier_extraits(dossier)
    assert len(ok) == 16 and all(ok.values()), {k: v for k, v in ok.items() if not v}


def test_conversion_en_jours():
    assert K.jours(7.0, 0.0, A.RYTHME_REFERENCE) == pytest.approx(1.0)
    assert K.jours(70.0, 0.0, 15.0) == pytest.approx(2 * K.jours(70.0, 0.0, 30.0))   # marche ∝ 1/κ(P)
    assert K.jours(0.0, 7.0, 15.0) == pytest.approx(K.jours(0.0, 7.0, 53.0))       # le gué ne dépend pas du rythme


# ------------------------------------------------------------------------------------------------ relief
def test_fermeture_des_fleuves_sans_passage_diagonal():
    rnd = np.random.default_rng(0)
    for _ in range(20):
        f0 = rnd.random((30, 40)) < 0.25
        f = K.fermer_fleuves(f0)
        assert (f | f0).sum() == f.sum()                                     # on ajoute, on ne retire rien
        fuite1 = f[:-1, :-1] & f[1:, 1:] & ~f[:-1, 1:] & ~f[1:, :-1]
        fuite2 = f[:-1, 1:] & f[1:, :-1] & ~f[:-1, :-1] & ~f[1:, 1:]
        assert not fuite1.any() and not fuite2.any()


def _relief_disponible() -> bool:
    from src.geonet import relief as R
    return (R.DEM / "30N030E_20101117_gmted_mea300.tif").exists() and (R.NE / "ne_10m_land.zip").exists()


@pytest.mark.skipif(not _relief_disponible(), reason="relief GMTED2010 ou Natural Earth absent")
def test_graphe_identique_au_modele_gele_sans_fermeture():
    """Mêmes formules que src/geonet/relief.graphe_cout : seule la fermeture des fleuves diffère."""
    from src.geonet import relief as R
    emprise = (44, 47, 31, 34)                            # Babylone et le Tigre
    ref = R.graphe_cout(emprise, facteur=4)
    nous = K.graphe_relief(emprise, facteur=4, fermer=False)
    assert ref["G"].shape == nous["G"].shape and ref["G"].nnz == nous["G"].nnz
    assert abs(ref["G"] - nous["G"]).max() == 0
    ferme = K.graphe_relief(emprise, facteur=4)
    assert ferme["masques"]["fleuve"].sum() > ref["masques"]["fleuve"].sum()   # le Tigre est bien fermé


@pytest.mark.skipif(not _relief_disponible(), reason="relief GMTED2010 ou Natural Earth absent")
def test_heures_du_chemin_egales_au_profil_du_modele():
    from src.geonet import relief as R
    emprise = (44, 47, 31, 34)
    gc = K.graphe_relief(emprise, facteur=4)
    pr = R.corridors(gc, (44.42, 32.54), [(46.5, 33.4)], limite_h=np.inf)[0]
    g = gc["grille"]
    ij = np.array([R.maille(g, x, y) for x, y in pr["coords"]])
    h = K.heures_chemin(g, ij[:, 0], ij[:, 1], np.ones(g["z"].shape))
    assert h == pytest.approx(pr["h_aller"], rel=1e-9)


# ------------------------------------------------------------------------------------------------ chaîne Neo4j
def _neo4j():
    try:
        from src.graphs.neo4j_client import connect
        g = connect(timeout=3)
        g.verify()
        return g
    except Exception:  # noqa: BLE001 - base indisponible : test d'intégration ignoré
        return None


def test_integration_neo4j_campagne():
    g = _neo4j()
    if g is None:
        pytest.skip("Neo4j ne répond pas")
    from src.graphs import campagne as GK
    with g:
        if not g.scalar("MATCH (s:GeoScenario {scenario_id:$id}) RETURN count(s)", id=K.SCENARIO):
            pytest.skip("campagne non construite dans Neo4j")
        ch = GK.charger(g)
        assert [r["code"] for r in ch["ordre"]] == K.ORDRE_DOCUMENTE
        n_lieux = len(set(ch["lieu"].values()))
        assert len(ch["arcs"]) == n_lieux * (n_lieux - 1)                     # graphe complet des corridors
        res = GK.resoudre(g, rythmes=(30.0,), ch=ch)["rythmes"][30.0]
        assert res["par_phases"]["cout"] <= res["documente"]["cout"] + 1e-9
        assert res["libre"]["cout_optimum"] <= res["libre"]["cout_documente"] + 1e-9
        assert math.isclose(sum(p["cout_optimum"] for p in res["phases"].values()), res["par_phases"]["cout"])
        sol = {r["id"]: r for r in g.run("MATCH (:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x) "
                                         "RETURN x.solution_id AS id, x.days AS j", id=K.SCENARIO)}
        assert len(sol) == 16 * len(K.RYTHMES)
        assert sol["CAMP:phases:optimum:p30"]["j"] == pytest.approx(res["par_phases"]["cout"], abs=0.01)
        synthese = ROOT / "results" / "alexandre" / "campagne" / "synthese.json"
        if synthese.exists():
            assert GK.inventaire(g) == json.loads(synthese.read_text(encoding="utf-8"))["neo4j"]
