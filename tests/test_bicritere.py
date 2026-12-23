"""Modèle bicritère durée × exposition climatique (src/geonet/bicritere.py) : exemples à la main, accord exact de la
programmation dynamique, de l'arrivée au plus tôt, de la PLNE ε-contrainte et de l'énumération exhaustive."""
from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.geonet import bicritere as B, modele as M  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from tests.test_geonet import _petit  # noqa: E402

SEC = {"g1": [1.0] * 12, "g2": [1.0] * 12, "g3": [0.0] * 12, "g4": [0.0] * 12}   # A-B-D au sec, A-C-D humide


def test_front_a_la_main_ete_et_hiver():
    net, b = M.vers_modele(_petit(), M.Parametres(alt_col=2200), "A", "D")
    ete = B.front_pd(net, M.scenario(7, horizon=20), b, SEC)
    assert [(p["T"], p["E"]) for p in ete["points"]] == [(4, 400), (5, 0)]          # 2 + 2 jours au sec : 4,00 j
    assert ete["points"][0]["arcs"] == ["g1", "g2"] and ete["points"][1]["arcs"] == ["g3", "g4"]
    hiver = B.front_pd(net, M.scenario(1, horizon=80), b, SEC)                      # col C → D fermé en janvier-février
    assert [(p["T"], p["E"]) for p in hiver["points"]] == [(4, 400), (63, 0)]
    assert hiver["points"][1]["attente"] == 58                                        # attente en C jusqu'au jour 60
    for sc, pts in ((M.scenario(7, horizon=20), ete), (M.scenario(1, horizon=80), hiver)):
        assert B.plus_tot(net, sc, b) == pts["points"][0]["T"]
        for p in pts["points"]:
            r = B.plne_epsilon(net, sc, b, SEC, p["E"], limite_s=30)
            assert (r["statut"], r["T"], r["E"]) == ("optimal", p["T"], p["E"])
    assert B.plne_epsilon(net, M.scenario(7, horizon=4), b, SEC, 0)["statut"] == "infaisable"


def test_exposition_compte_la_neige_et_le_mois_de_depart():
    net, b = M.vers_modele(_petit(), M.Parametres(alt_col=9999), "A", "D")         # aucun col fermé
    frac = dict(SEC, g4=[0.5] * 12)
    sc = M.scenario(1, horizon=20, s=0.5)                                            # neige : vitesse × 0,5
    g4 = next(a for a in net.arcs if a.leg_id == "g4")
    assert lm.duree_arc(g4, sc, b, 2) == 6                                           # 3 jours → 6 sous la neige
    assert B.exposition(g4, frac, sc, b, 2) == 300                                   # 6 j × 0,5
    assert B.exposition(g4, frac, sc, b, 60) == 150                                 # mars : 3 j × 0,5


def _aleatoire(graine: int):
    rnd = random.Random(graine)
    noeuds = list("ABCDE")
    arcs, frac = [], {}
    paires = list(zip(noeuds, noeuds[1:])) + [tuple(rnd.sample(noeuds, 2)) for _ in range(10)]   # chaîne : connexe
    for i, (u, v) in enumerate(paires):
        leg = f"r{i}"
        ferme = tuple(sorted(rnd.sample(range(1, 13), rnd.choice([0, 0, 1])))) if rnd.random() < 0.4 else ()
        arcs.append(lm.Arc(leg, u, v, "étape", "test", float(rnd.randint(1, 3)), 0.0, ((20.0,) * 12,), ((0.0,) * 12,),
                           fermeture=ferme))
        frac[leg] = [rnd.choice([0.0, 0.25, 0.5, 1.0]) for _ in range(12)]
    net = M.ReseauGeo("T", arcs, {n: "oui" for n in noeuds}, {n: "oui" for n in noeuds}, {}, "A", "E",
                      {n: (20.0,) * 12 for n in noeuds})
    b = lm.Besoins(vitesse=1.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
                   cheval_eau=(26.0, 39.0), autonomie_eau=99, autonomie_vivres={"bagages": 99, "legere": 99})
    return net, b, frac


@pytest.mark.parametrize("graine", range(20))
def test_accord_exact_des_solveurs_sur_instances_aleatoires(graine):
    net, b, frac = _aleatoire(graine)
    sc = lm.Scenario(mois=rnd_mois(graine), f=1.0, m=1.0, s=0.5, horizon=10)
    pd_ = [(p["T"], p["E"]) for p in B.front_pd(net, sc, b, frac)["points"]]
    assert pd_ == B.force_brute(net, sc, b, frac)
    assert B.plus_tot(net, sc, b) == (pd_[0][0] if pd_ else None)
    for t, e in pd_:
        r = B.plne_epsilon(net, sc, b, frac, e, limite_s=30)
        assert (r["T"], r["E"]) == (t, e)


def rnd_mois(graine: int) -> int:
    return 1 + (graine * 5) % 12


def test_proportionnalite_detectee():
    net, b = M.vers_modele(_petit(), M.Parametres(alt_col=9999), "A", "D")
    tout_sec = {k: [1.0] * 12 for k in SEC}
    sc = M.scenario(7, horizon=20)
    assert B.proportionnalite(net, sc, b, tout_sec)["proportionnels"] is True        # E = 100 × T sur tout chemin
    assert B.proportionnalite(net, sc, b, SEC)["proportionnels"] is False


def test_fractions_seches_ponderees_par_la_longueur():
    zones = [dict(lon=0.0, lat=0.0, pluie=[0.0] * 12, t2m=[20.0] * 12),             # sec toute l'année
             dict(lon=2.0, lat=0.0, pluie=[10.0] * 12, t2m=[5.0] * 12)]             # humide (300 mm > 10)
    fr, manque = B.fractions_seches([(0.0, 0.0), (0.4, 0.0), (1.9, 0.0)], source="power", zones=zones)
    # segment 1 (0–0,4°) au sec ; segment 2 (0,4–1,9°, milieu 1,15°) plus proche du point humide
    assert manque == 0 and fr[0] == pytest.approx(0.4 / 1.9, rel=1e-3)


def _triangles(graine: int):
    """Réseau d'étapes aléatoire fait de triangles u→v→w / u→w : arc direct parfois plus long et plus exposé que le
    détour (élagable), parfois non (détour enneigé, plus exposé un mois donné, ou plus long)."""
    rnd = random.Random(1000 + graine)
    noeuds = [f"L{i}" for i in range(8)]
    zones = [dict(zone_id="Z0", lon=0.0, lat=0.0, neige=[0.0] * 12, t2m=[20.0] * 12, pluie=[0.0] * 12),
             dict(zone_id="Z1", lon=1.0, lat=0.0, neige=[2.0, 2.0] + [0.0] * 9 + [2.0], t2m=[0.0] * 12,
                  pluie=[0.0] * 12)]
    arcs, frac = {}, {}

    def ajoute(u, v, j, f, z="Z0", alt=300):
        if (u, v) in arcs or u == v:
            return
        leg = f"g{len(arcs):03d}"
        arcs[(u, v)] = dict(leg_id=leg, de=u, vers=v, jours=j, alt_max=alt, zone_id=z, km_par_classe={"documentée": 1.0})
        frac[leg] = f
    saison = [rnd.choice([0.0, 0.5, 1.0]) for _ in range(12)]
    for _ in range(14):
        u, v, w = rnd.sample(noeuds, 3)
        d1, d2 = rnd.randint(1, 3), rnd.randint(1, 3)
        f1 = [min(1.0, x * rnd.choice([0.5, 1.0])) for x in saison]
        f2 = [min(1.0, x * rnd.choice([0.5, 1.0])) for x in saison]
        z = rnd.choice(["Z0", "Z0", "Z0", "Z1"])
        ajoute(u, v, d1, f1, z, rnd.choice([300, 2500]))
        ajoute(v, w, d2, f2)
        cas = rnd.random()
        fd = [max(a, b, c) for a, b, c in zip(f1, f2, f2[1:] + f2[:1])] if cas < 0.6 else [rnd.random() for _ in range(12)]
        ajoute(u, w, d1 + d2 + rnd.randint(0, 2), fd)
    et = dict(noeuds=[dict(node_id=n, lon=0.0, lat=0.0, eau="oui", vivres="oui") for n in noeuds], zones=zones,
              arcs=list(arcs.values()))
    return et, frac


def test_elagage_bicritere_retire_des_arcs():
    retires = sum(len(_triangles(g)[0]["arcs"]) - len(B.elaguer(*_triangles(g)[:1], 1.0, _triangles(g)[1])["arcs"])
                  for g in range(12))
    assert retires > 0


@pytest.mark.parametrize("graine", range(12))
def test_elagage_bicritere_exact(graine):
    """Le front (durée, exposition) est identique avec et sans élagage, pour tout mois de départ et pour tout couple
    origine-destination."""
    et, frac = _triangles(graine)
    p = M.Parametres(alt_col=2200)
    et_e = B.elaguer(et, 1.0, frac)
    for o, d in (("L0", "L7"), ("L1", "L6"), ("L2", "L5"), ("L3", "L4")):
        net, b = M.vers_modele(et, p, o, d)
        net_e, _ = M.vers_modele(et_e, p, o, d)
        for mois in range(1, 13):
            sc = M.scenario(mois, horizon=40)
            f, fe = B.front_pd(net, sc, b, frac), B.front_pd(net_e, sc, b, frac)
            assert [(x["T"], x["E"]) for x in f["points"]] == [(x["T"], x["E"]) for x in fe["points"]]
