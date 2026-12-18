"""Démonstrations v3 sur réseaux abstraits : exemples calculables à la main et petits bancs d'essai."""
from __future__ import annotations

import math

from src.logistics import demos


def test_exemples_manuels_concordent():
    ex = demos.exemples_manuels()
    assert ex["M1"]["accord_simulation"] and ex["M1"]["accord_front"]
    assert ex["M1"]["pareto_manuel"] == {"par A": True, "par B": True, "direct": False}
    assert ex["M2"]["accord"]
    m3 = ex["M3"]
    assert m3["accord"] and m3["accord_grand_M"]
    assert math.isclose(m3["glop"]["cout"], 11250) and m3["dual_explicite"]["ecart_dualite"] < 1e-6
    assert m3["dual_explicite"]["ecarts_complementaires_max"] < 1e-6


def test_petits_bancs():
    b = demos.banc_rcspp(25, graine=1)
    assert b.accord.all()
    d = demos.banc_depots(12, graine=2)
    assert d.accord_grand_M_force_brute.all() and d.dualite_forte.all()


def test_sensibilite_pente_capacite():
    s = demos.sensibilite()
    assert s["pente_egale_somme_des_duaux"]
    # sous-gradients : y(F) <= z(F+1) - z(F) <= y(F+1) pour toutes les paires faisables (contrôle rigoureux)
    assert s["pente_encadree_par_les_duaux"] and s["paires_controlees"] >= 10
    assert s["points_de_rupture"] == [26]
    assert {r["autonomie_eau"] for r in s["itineraires"]} == {2, 3, 4, 5, 6}


def test_aucun_lieu_reel_dans_les_demos():
    net, _ = demos.m1()
    noms = {a.de for a in net.arcs} | {a.vers for a in net.arcs}
    assert noms <= set("SABCDT")
