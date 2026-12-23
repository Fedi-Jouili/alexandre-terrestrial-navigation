"""Contrôles de la chaîne des coûts, y compris les anciens imports sans heures."""
from copy import deepcopy

import pytest

from dashboard.services import provenance_civile as p


@pytest.fixture
def situation():
    # 3 / 0,75 + 3 / 0,75 / 0,8 + 3 = 12 h, donc 2 jours nominaux.
    # À J30 on passe en février sous la neige, soit ceil(2/0,3) = 7 jours.
    nodes = [dict(node_id=k, nom=k, type="lieu") for k in ("o", "d")]
    liens = []
    for i, (a, b) in enumerate([("o", "v"), ("v", "d")]):
        liens.append(dict(de=a, vers=b, km=2., h_pied=3., gue_h=i*3., alt_max=1700.,
             classe="hypothétique" if i else "documentée", source="exemple",
             statut_liaison="hypothétique" if i else "attestée non datée", code_periode="",
             sous_classe="", coords=[[i, 0.], [i+1, 0.]]))
    graph = dict(gel="gel", noeuds=nodes, liens=liens)
    a = dict(leg="g1", de="o", vers="d", heures=12., jours=2, alt=1700, cell="c",
             segments=["GEO-X1/0", "GEO-X1/1"], snow=[0., 1.] + [0.]*10, dry=[0., .5] + [0.]*10)
    point = dict(arcs=["g1"], departs=[30], T=37, E=350, attente=30)
    vue = dict(param=dict(gel="gel", o="o", d="d"), code="X1", mois=1, seuil=1, col=1800,
               facteur=.3, choix=point)
    return vue, {"g1": a}, graph


def test_cout_et_calendrier(situation):
    x, = p.expliquer(*situation)
    assert (x["heures"], x["mois"], x["duree"], x["arrivee"], x["exposition"]) == (12., 2, 7, 37, 350)
    assert [l["heures"] for l in x["segments"]] == [4., 8.]
    assert not x["heures_absentes"]


def test_mois_cycliques_et_fermeture(situation):
    v, arcs, _ = situation
    v["mois"] = 10
    assert p.calendrier(arcs["g1"], v, 90)["mois"] == 1
    arcs["g1"]["alt"] = 1800
    with pytest.raises(p.PreuveInvalide, match="fermée"):
        p.calendrier(arcs["g1"], v, 120)


@pytest.mark.parametrize("champ,valeur", [
    ("jours", 1), ("heures", 11.99), ("heures", None), ("alt", 1500),
    ("segments", ["GEO-X1/1", "GEO-X1/0"]), ("segments", ["GEO-S1/0"]),
    ("segments", ["GEO-X1/-1"]), ("segments", ["GEO-X1/42"]),
    ("snow", [0]*11), ("dry", [1.1]*12), ("cell", ""), ("vers", "o")
])
def test_preuve_incoherente_refusee(situation, champ, valeur):
    situation[1]["g1"][champ] = valeur
    with pytest.raises(p.PreuveInvalide):
        p.expliquer(*situation)


@pytest.mark.parametrize("champ", ["E", "T", "attente"])
def test_cout_total_contredit(situation, champ):
    situation[0]["choix"][champ] += 1
    with pytest.raises(p.PreuveInvalide):
        p.expliquer(*situation)


def test_import_ancien_et_parcours_modifie(situation):
    v, arcs, g = situation
    arcs["g1"]["heures"] = None
    v["choix"]["segments"] = [dict(source=x["source"], statut=x["statut_liaison"], km=x["km"],
        periode="", trace="", alt=x["alt_max"], lon=[i,i+1], lat=[0.,0.]) for i,x in enumerate(g["liens"])]
    x, = p.expliquer(v, arcs, g)
    assert x["heures_absentes"] and x["heures"] == 12.
    v["choix"]["segments"][0]["lon"][0] = 3
    with pytest.raises(p.PreuveInvalide):
        p.expliquer(v, arcs, g)


def test_gel_et_hors_connexion(situation):
    vue, arcs, _ = situation
    idx = dict(gel="gel", etapes=arcs)
    assert p.etapes_du_choix(vue, idx) == arcs
    with pytest.raises(p.PreuveInvalide):
        p.etapes_du_choix(vue, dict(idx, gel="autre"))
    vue["choix"]["segments"] = []
    with pytest.raises(p.PreuveInvalide, match="indisponible"):
        p.etapes_du_choix(vue, idx)


def test_requete_ciblee_et_segments_dupliques(situation):
    vue, arcs, _ = situation
    vue["choix"]["segments"] = []
    idx = dict(gel="gel", etapes=arcs)
    class Lecture:
        def __init__(self, lignes):
            self.lignes = lignes

        def run(self, requete, **kw):
            assert requete == p.Q_ETAPES and kw["legs"] == ["g1"] and kw["id"] == "GEO-X1"
            return self.lignes

    avant = deepcopy(arcs["g1"])
    avant["heures"] = None
    assert p.etapes_du_choix(vue, idx, Lecture([avant]))["g1"]["heures"] is None
    for lignes in ([], [avant, avant], [dict(avant, heures=11)], [dict(avant, cell="autre")]):
        with pytest.raises(p.PreuveInvalide):
            p.etapes_du_choix(vue, idx, Lecture(lignes))


def test_pas_de_solution():
    with pytest.raises(p.PreuveInvalide):
        p.provenance(dict(code="S2", choix=None))


def test_empreinte_alteree():
    with pytest.raises(p.PreuveInvalide):
        p.charger_reseau("S2", dict(reseau="0"*64))
