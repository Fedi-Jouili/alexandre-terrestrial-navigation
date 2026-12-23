"""Optimisation géographique (src/geonet) : exemples vérifiables à la main, accord des solveurs, exactitude de
l'élagage, invariants du réseau (classes de liaisons, lieux attestés, aucune donnée inventée)."""
from __future__ import annotations

import gzip
import json
import math
import random
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.geonet import modele as M, relief as R  # noqa: E402
from src.logistics import model as lm  # noqa: E402

PILOTE = ROOT / "results" / "geo" / "pilote"


# ------------------------------------------------------------------------------------------------ à la main
def test_tobler_calculable_a_la_main():
    assert R.tobler(-0.05) == pytest.approx(6.0)                       # vitesse maximale : légère descente
    assert R.tobler(0.0) == pytest.approx(6 * math.exp(-0.175))         # ≈ 5,04 km/h sur le plat
    assert R.heures_profil([10.0], [0.0]) == pytest.approx(10 / (6 * math.exp(-0.175)))
    monte, descend = R.heures_profil([1.0], [100.0]), R.heures_profil([1.0], [-100.0])
    assert monte == pytest.approx(1 / (6 * math.exp(-3.5 * 0.15)))     # pente 10 % en montée
    assert descend == pytest.approx(1 / (6 * math.exp(-3.5 * 0.05)))   # pente 10 % en descente
    assert monte > descend


ZONE_SECHE = dict(zone_id="Z0", lon=0.0, lat=0.0, neige=[0.0] * 12, t2m=[20.0] * 12, pluie=[0.0] * 12)
ZONE_NEIGE = dict(zone_id="Z1", lon=1.0, lat=0.0, neige=[3.0, 3.0] + [0.0] * 9 + [3.0], t2m=[0.0] * 12, pluie=[0.0] * 12)


def _petit(eau_b="oui"):
    """A → B → D (2 + 2 jours, B fournit l'eau ou non) et A → C → D (2 + 3 jours ; C → D : col à 2 500 m, enneigé en
    décembre, janvier et février)."""
    n = lambda k, e="oui": dict(node_id=k, lon=0.0, lat=0.0, eau=e, vivres="oui")  # noqa: E731
    a = lambda i, de, vers, j, alt, z="Z0": dict(leg_id=i, de=de, vers=vers, jours=j, alt_max=alt, zone_id=z,  # noqa: E731
                                                  km_par_classe={"documentée": 10.0 * j})
    return dict(noeuds=[n("A"), n("B", eau_b), n("C"), n("D")], zones=[ZONE_SECHE, ZONE_NEIGE],
                arcs=[a("g1", "A", "B", 2, 300), a("g2", "B", "D", 2, 300), a("g3", "A", "C", 2, 500),
                      a("g4", "C", "D", 3, 2500, "Z1")])


def test_petit_reseau_a_la_main_et_accord_des_solveurs():
    p = M.Parametres(autonomie_eau=3, alt_col=2200)
    et = _petit()
    net, b = M.vers_modele(et, p, "A", "D")
    for mois, attendu in ((7, 4), (1, 4)):                               # A-B-D : 4 jours ; A-C-D : 5 jours
        sc = M.scenario(mois, horizon=20)
        e, x, ex = lm.etiquetage(net, sc, b), lm.plne(net, sc, b, limite_s=30), lm.exhaustif(net, sc, b)[0]
        assert e.arrivee == x.arrivee == ex[0] == attendu and e.deficit == x.deficit == ex[1] == 0
    et2 = _petit(eau_b="non")                                             # B sans eau : 4 jours sans eau ≥ W = 3
    net2, b2 = M.vers_modele(et2, p, "A", "D")
    s = lm.etiquetage(net2, M.scenario(7, horizon=20), b2)
    assert (s.arrivee, s.deficit) == (4, 1)                              # B → D : 2 jours avec 1 jour d'eau restant
    fr = lm.front_rcspp(net2, M.scenario(7, horizon=20), b2)
    assert [(x.arrivee, x.deficit) for x in fr] == [(4, 1), (5, 0)]       # compromis réel : A-C-D sans déficit
    fr_hiver = lm.front_rcspp(net2, M.scenario(1, horizon=80), b2)       # col fermé jusqu'à fin février : attente en C
    assert [(x.arrivee, x.deficit) for x in fr_hiver] == [(4, 1), (63, 0)]


def test_fermeture_seulement_au_dessus_de_l_altitude_du_col():
    et = _petit()
    for alt_col, ferme in ((2200, True), (2600, False)):
        net, _ = M.vers_modele(et, M.Parametres(alt_col=alt_col), "A", "D")
        g4 = next(a for a in net.arcs if a.leg_id == "g4")
        assert bool(g4.fermeture) is ferme and (1 in g4.fermeture) is ferme and 7 not in g4.fermeture


def test_index_des_arcs_sortants_identique_au_modele():
    net, _ = M.vers_modele(_petit(), M.Parametres(), "A", "D")
    base = lm.Reseau(net.cas, net.arcs, net.eau, net.vivres, {}, "A", "D", net.temp_noeud)
    for n in "ABCD":
        assert net.sortants(n) == base.sortants(n)


@pytest.mark.parametrize("graine", range(6))
def test_elagage_exact_pour_m1(graine):
    """Sur des réseaux aléatoires, l'étiquetage donne la même arrivée et le même déficit avec et sans élagage."""
    rnd = random.Random(graine)
    noeuds = [dict(node_id=f"N{i}", lon=0.0, lat=0.0, eau=rnd.choice(["oui", "non", "inconnu"]), vivres="oui")
              for i in range(7)]
    arcs = []
    for i in range(7):
        for j in range(7):
            if i != j and rnd.random() < 0.45:
                arcs.append(dict(leg_id=f"g{i}{j}", de=f"N{i}", vers=f"N{j}", jours=rnd.randint(1, 4),
                                 alt_max=rnd.choice([300, 2400]), zone_id=rnd.choice(["Z0", "Z1"]),
                                 km_par_classe={"documentée": 1.0}))
    noeuds[0]["eau"] = noeuds[6]["eau"] = "oui"
    zones = [ZONE_SECHE, ZONE_NEIGE]
    et = dict(noeuds=noeuds, zones=zones, arcs=arcs)
    el = dict(et, arcs=M.elaguer(arcs, zones))
    p = M.Parametres(autonomie_eau=2)
    for mois in (1, 7, 12):
        for inc in ("absent", "present"):
            sc = M.scenario(mois, inconnu=inc, horizon=40)
            a = _resoudre(et, p, sc)
            b = _resoudre(el, p, sc)
            assert (a.faisable, a.arrivee, a.deficit) == (b.faisable, b.arrivee, b.deficit)


def _resoudre(et, p, sc):
    net, b = M.vers_modele(et, p, "N0", "N6")
    return lm.etiquetage(net, sc, b)


# ------------------------------------------------------------------------------------------------ réseau du pilote
needs_pilote = pytest.mark.skipif(not (PILOTE / "reseau.json.gz").exists(), reason="pilote non calculé")


@needs_pilote
def test_reseau_pilote_classes_et_attestation():
    res = json.loads(gzip.open(PILOTE / "reseau.json.gz", "rt", encoding="utf-8").read())
    lieux = [n for n in res["noeuds"] if n["type"] == "lieu"]
    assert all(n["node_id"].startswith("pleiades:") for n in lieux)
    oblig = {"pleiades:550867", "pleiades:912936"}
    import pandas as pd                                                  # attestation relue dans Pleiades
    pl = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", usecols=["id", "timePeriodsKeys",
                     "locationPrecision"], low_memory=False).set_index("id")
    for n in lieux:
        r = pl.loc[int(n["node_id"].split(":")[1])]
        if n["node_id"] not in oblig:
            assert r.locationPrecision == "precise" and any(k in str(r.timePeriodsKeys) for k in ("classical", "achaemenid"))
    classes = {l["classe"] for l in res["liens"]}
    assert classes <= {"documentée", "connexion Pleiades", "raccordement", "hypothétique"}
    for l in res["liens"]:
        if l["classe"] == "documentée":
            assert l["source"].startswith("Barrington Atlas") and l["sous_classe"] in ("tracé connu", "tracé supposé")
        else:
            assert "modélisé" in l["source"] or "hypothèse" in l["source"] or "Pleiades" in l["source"]
        assert l["km"] > 0 and l["h_pied"] > 0
    for n in lieux:                                                      # ressources : jamais « oui » sans hypothèse
        assert (n["eau"], n["vivres"]) != ("oui", "oui") or n["hyp_ressources"].startswith("H-E1")
    assert oblig <= {n["node_id"] for n in lieux}
