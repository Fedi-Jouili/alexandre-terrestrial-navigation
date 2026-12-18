"""Tests des modèles logistiques (phase E) : comparaison à la force brute sur de petits graphes."""
from __future__ import annotations

import math
import random
from dataclasses import replace

import numpy as np
import pytest

from src.logistics import model as lm

B = lm.Besoins(vitesse=30.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
               cheval_eau=(26.0, 39.0), autonomie_eau=4, autonomie_vivres={"bagages": 30, "legere": 2})
Z = tuple([20.0] * 12)


def arc(i, a, b_, km, alt=500.0, neige_mois=(), T=20.0, option="o"):
    neige = tuple(2.0 if m + 1 in neige_mois else 0.0 for m in range(12))
    return lm.Arc(f"A{i}", a, b_, option, "corridor modélisé", km, alt, (tuple([T] * 12),), (neige,))


def reseau(arcs, eau, vivres, o="S", d="T", episodes=None):
    nodes = {a.de for a in arcs} | {a.vers for a in arcs}
    return lm.Reseau("X", arcs, eau, vivres, episodes or {}, o, d, {n: Z for n in nodes})


def random_net(rng: random.Random):
    nodes = ["S", "A", "B", "T"]
    arcs, k = [], 0
    for i, a in enumerate(nodes):                     # graphe sans circuit, comme les trois cas
        for b_ in nodes[i + 1:]:
            if rng.random() < 0.7:
                arcs.append(arc(k, a, b_, rng.uniform(30, 160), alt=rng.choice([500, 2500]),
                                neige_mois=rng.sample(range(1, 4), rng.randint(0, 2))))
                k += 1
    if not any(a.de == "S" for a in arcs):
        arcs.append(arc(k, "S", "T", rng.uniform(30, 200)))
    choice = ["oui", "non", "inconnu"]
    eau = {n: rng.choice(choice) for n in nodes}
    viv = {n: rng.choice(choice) for n in nodes}
    eau["S"] = viv["S"] = "oui"
    return reseau(arcs, eau, viv)


# ------------------------------------------------------------------------------------------- briques
def test_besoins_et_durees():
    assert B.eau_homme(25) == 6.0 and B.eau_homme(10) == 4.5 and B.eau_homme(100) == 25.0
    assert math.isclose(B.eau_homme(35), 9.0)
    assert B.eau_cheval(20, True) == 26.0 and B.eau_cheval(20, False) == 39.0 and B.eau_cheval(31, True) == 39.0
    a = arc(0, "S", "T", 98.0, alt=4160, neige_mois=(1, 2))
    sc = lm.Scenario(mois=1, f=1.2, m=0.5, s=0.4)
    assert lm.duree_arc(a, sc, B, 0) == math.ceil(98 * 1.2 / (30 * 0.5 * 0.4))      # neige en janvier
    assert lm.duree_arc(a, sc, B, 60) == math.ceil(98 * 1.2 / (30 * 0.5))           # mars : plus de neige
    assert lm.duree_arc(arc(1, "S", "T", 90.0), lm.Scenario(f=1.0), B, 0) == 3      # 3,0 jours : pas d'arrondi parasite


def test_ressource_inconnue_absente_ou_presente():
    net = reseau([arc(0, "S", "T", 60)], {"S": "oui", "T": "inconnu"}, {"S": "oui", "T": "inconnu"})
    assert not lm.fournit(net, lm.Scenario(inconnu="absent"), "eau", "T")
    assert lm.fournit(net, lm.Scenario(inconnu="present"), "eau", "T")


# ------------------------------------------------------------------------------------------- RCSPP
@pytest.mark.parametrize("seed", range(12))
def test_etiquetage_plne_force_brute_concordent(seed):
    rng = random.Random(seed)
    net = random_net(rng)
    for _ in range(3):
        sc = lm.Scenario(mois=rng.randint(1, 3), f=rng.choice([1.2, 1.5]), m=rng.choice([0.5, 1.0]),
                         s=rng.choice([0.4, 1.0]), inconnu=rng.choice(["absent", "present"]),
                         colonne=rng.choice(["bagages", "legere"]), horizon=rng.randint(8, 16),
                         epsilon=rng.choice([math.inf, 0, 2, 5]), attente=rng.random() < 0.8)
        if not sc.attente:
            sc = replace(sc, horizon=40)
        e, p, f = lm.etiquetage(net, sc, B), lm.plne(net, sc, B), lm.force_brute(net, sc, B)
        assert e.faisable == p.faisable == f.faisable, (seed, sc)
        if e.faisable:
            assert (e.arrivee, e.deficit) == (p.arrivee, p.deficit) == (f.arrivee, f.deficit), (seed, sc)
            # le chemin rendu est réalisable et atteint la valeur annoncée
            legs = {a.leg_id: a for a in net.arcs}
            r = lm.simuler(net, sc, B, [legs[x] for x in e.arcs], _waits(e))
            assert r["faisable"] and (r["duree"], r["deficit_eau"]) == (e.arrivee, e.deficit)


def _waits(sol):
    """Attentes avant chaque arc, reconstituées depuis les étapes d'une solution."""
    out, pending = [], 0
    for st in sol.etapes:
        if st[0] == "attente":
            pending += st[3] - st[2]
        else:
            out.append(pending)
            pending = 0
    return out


def test_attente_avant_la_fin_de_la_neige():
    """Fenêtre saisonnière : attendre à une étape ravitaillée que la neige cesse fait arriver plus tôt."""
    a = arc(0, "S", "T", 120, alt=3000, neige_mois=(1,))
    net = reseau([a], {"S": "oui", "T": "oui"}, {"S": "oui", "T": "oui"})
    sc = lm.Scenario(mois=1, f=1.0, m=1.0, s=0.1, horizon=60)
    sans = replace(sc, attente=False)
    assert not lm.simuler(net, sans, B, [a])["faisable"]                           # 40 jours > 30 jours de vivres
    assert lm.simuler(net, sans, B, [a], vivres_dur=False)["duree"] == 40
    assert not lm.etiquetage(net, sans, B).faisable and not lm.plne(net, sans, B).faisable
    sol = lm.etiquetage(net, sc, B)                                                 # attendre février : 30 + 4 jours
    assert sol.faisable and sol.arrivee == 30 + 4 and sol.attente == 30
    assert lm.plne(net, sc, B).arrivee == 34


def test_front_epsilon_contrainte_concorde():
    rng = random.Random(7)
    for _ in range(8):
        net = random_net(rng)
        sc = lm.Scenario(mois=1, f=1.5, horizon=14, attente=True)
        fe = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, B, lm.etiquetage)]
        fp = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, B, lm.plne)]
        assert fe == fp
        assert all(a1 < a2 and d1 > d2 for (a1, d1), (a2, d2) in zip(fe, fe[1:]))     # front strict


def test_vivres_contrainte_dure():
    a = arc(0, "S", "T", 31 * 30)                                                       # 31 jours > 30
    net = reseau([a], {"S": "oui", "T": "oui"}, {"S": "oui", "T": "oui"})
    sc = lm.Scenario(f=1.0, horizon=60)
    assert not lm.etiquetage(net, sc, B).faisable and not lm.plne(net, sc, B).faisable
    r = lm.simuler(net, replace(sc, attente=False), B, [a], vivres_dur=False)
    assert r["deficit_vivres"] == 1 and r["deficit_eau"] == 27


# ------------------------------------------------------------------------------------------- dépôts
def _chemin_depots():
    arcs = [arc(0, "S", "A", 300), arc(1, "A", "B", 450), arc(2, "B", "C", 360), arc(3, "C", "T", 420)]
    net = reseau(arcs, {n: "oui" for n in "SABCT"}, {"S": "oui", "A": "non", "B": "non", "C": "non", "T": "oui"})
    return net, arcs


def test_depots_pl_duaux_differences_finies():
    net, arcs = _chemin_depots()
    sc = lm.Scenario(f=1.0, colonne="bagages")
    base = lm.depots_pl(net, sc, B, arcs)
    assert base["faisable"] and base["jours_arcs"] == [10, 15, 12, 14]
    # 51 jours de besoin, 30 emportés : 21 jours livrés, le plus près possible de la base (A plein, puis B)
    assert math.isclose(sum(base["livraisons"].values()), 21.0)
    assert base["livraisons"] == pytest.approx({"A": 10.0, "B": 11.0})
    h = 1e-3
    for leg in arcs:                                  # dual = ∂coût/∂besoin, vérifié par différence finie
        diff = (lm.depots_pl(net, sc, B, arcs, besoin_extra={leg.leg_id: h})["cout"] - base["cout"]) / h
        assert math.isclose(diff, base["duaux_besoin"][leg.leg_id], abs_tol=1e-6), (leg.leg_id, diff)
    for node in "SA":                                 # dual de capacité : économie d'un jour de portage en plus
        diff = (lm.depots_pl(net, sc, B, arcs, capacite_extra={node: h})["cout"] - base["cout"]) / h
        assert math.isclose(diff, base["duaux_capacite"][node], abs_tol=1e-6), (node, diff)


def test_depots_grand_M_contre_force_brute():
    net, arcs = _chemin_depots()
    sc = lm.Scenario(f=1.0)
    fr = lm.depots_front(net, sc, B, arcs)
    bf = lm.depots_force_brute(net, sc, B, arcs)
    assert [x["faisable"] for x in fr] == [x["faisable"] for x in bf] == [False, True, True, True]
    for x, y in zip(fr, bf):
        if x["faisable"]:
            assert math.isclose(x["cout"], y["cout"], rel_tol=1e-9)
            assert len(x["depots"]) <= x["max_depots"]


def test_depots_arc_trop_long():
    a = arc(0, "S", "T", 40 * 30)
    net = reseau([a], {"S": "oui", "T": "oui"}, {"S": "oui", "T": "oui"})
    r = lm.depots_pl(net, lm.Scenario(f=1.0), B, [a])
    assert not r["faisable"] and r["arcs_trop_longs"] == ["A0"]


# ------------------------------------------------------------------------------------------- multi-objectif
def test_efficaces_et_supportees():
    F = np.array([[0, 4], [1, 2.5], [4, 0], [2.2, 2.2], [3, 3]], float)
    e = lm.efficaces(F)
    assert e.tolist() == [True, True, True, True, False]
    s = lm.supportees(F, e)
    assert s.tolist() == [True, True, True, False, False]   # (2,2 ; 2,2) : au-dessus du segment (1 ; 2,5)–(4 ; 0)
    assert lm.epsilon_contrainte(F, 0, 1, 2.5) == 1 and lm.epsilon_contrainte(F, 0, 1, -1) is None


def test_proposition1_contre_echantillonnage():
    rng = np.random.default_rng(3)
    for _ in range(30):
        n, k = 6, 3
        lo = rng.uniform(0, 10, (n, k))
        hi = lo + rng.uniform(0, 3, (n, k)) * (rng.random((n, k)) < 0.6)
        v = lm.verdicts_prop1(lo, hi)
        ever = np.zeros(n, bool)
        always = np.ones(n, bool)
        for _ in range(400):
            Fs = lo + (hi - lo) * rng.random((n, k))
            e = lm.efficaces(Fs)
            ever |= e
            always &= e
        for i in range(n):
            if v[i] == "N":
                assert always[i]
            if v[i] == "D":
                assert not ever[i]
            if ever[i]:
                assert v[i] in "NP"


def test_evaluer_et_analyse_sur_petit_reseau():
    arcs = [arc(0, "S", "A", 120, option="nord"), arc(1, "A", "T", 120, option="nord"),
            arc(2, "S", "T", 300, option="sud")]
    net = reseau(arcs, {"S": "oui", "A": "oui", "T": "oui"}, {"S": "oui", "A": "non", "T": "oui"},
                 episodes={"A": [("E99", 0.2, 0.6, True)]})
    df = lm.evaluer(net, B, mois=[1, 7])
    assert len(df) == 2 * 2 * np.prod([len(v) for v in lm.GRILLE.values()])
    an = lm.analyse(df)
    assert set(an.verdict_prop1) <= {"N", "P", "D"} and len(an) == 4
    nord = df[df.option == "nord"]
    assert set(nord.D) == {0.2, 0.6} and set(df[df.option == "sud"].D) == {0.0}


def test_depots_pas_de_stock_negatif_en_route():
    """Non-régression (2026-12-16) : une livraison à l'arrivée ne compense pas un stock épuisé en route."""
    arcs = [arc(0, "S", "A", 450), arc(1, "A", "B", 270), arc(2, "B", "C", 600), arc(3, "C", "T", 630)]
    net = reseau(arcs, {n: "oui" for n in "SABCT"}, {"S": "oui", "A": "non", "B": "non", "C": "non", "T": "oui"})
    sc = lm.Scenario(f=1.0)
    for k in (1, 2, 3):                                  # un seul dépôt ne suffit jamais (15 + 9 + 20 + 21 jours)
        assert not lm._depot_model(net, sc, B, arcs, "vivres", "GLOP", ouverts={k})["faisable"]
    fr = lm.depots_front(net, sc, B, arcs)
    assert [x["faisable"] for x in fr] == [False, False, True, True]
    ok = lm.depots_pl(net, sc, B, arcs)
    assert all(s - t >= -1e-9 for s, t in zip(ok["stocks"], ok["jours_arcs"]))
