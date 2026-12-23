"""Couplage Neo4j → Cypher → Python → solveurs → résultats (réseaux expérimentaux abstraits).

Les tests Neo4j sont ignorés (et le disent) si la base ne répond pas ; les autres tournent sans base.
"""
from __future__ import annotations

import copy
import hashlib
import json

import pytest

from src.logistics import coupling as cp
from src.logistics import model as lm
from src.logistics import networks as nw


def _neo4j():
    try:
        from src.graphs.neo4j_client import connect
        g = connect(timeout=3)
        return g
    except Exception:  # noqa: BLE001
        return None


G = _neo4j()
needs_neo4j = pytest.mark.skipif(G is None, reason="Neo4j ne répond pas (docker compose up -d neo4j)")


# ------------------------------------------------------------------------------------------- sans base
def test_fichiers_conformes_au_manifeste_et_aux_definitions():
    man = nw.manifeste()
    assert len(man) == 19
    for m in man:
        raw = (nw.ROOT / m["fichier"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == m["sha256"], m["net_id"]
    defs = {d["net_id"]: d for d in nw.tous()}
    for m in man:                                   # les fichiers sont exactement les définitions (régénérables)
        assert json.loads((nw.ROOT / m["fichier"]).read_text(encoding="utf-8")) == json.loads(json.dumps(defs[m["net_id"]]))


def test_aucun_lieu_reel_dans_les_reseaux_experimentaux():
    for d in nw.tous():
        assert d["nature"].startswith("expérimental abstrait")
        assert all(len(x["node_id"]) <= 3 for x in d["noeuds"])       # S, T, A, N07… : aucun toponyme


@pytest.mark.parametrize("casse", ["km", "noeud", "mois", "vehicule", "ressource", "type"])
def test_donnees_invalides_refusees(casse):
    d = copy.deepcopy(nw.lire_fichier("NET-SAISON"))
    if casse == "km":
        d["arcs"][0]["km"] = None
    elif casse == "noeud":
        d["arcs"][0]["vers"] = "ZZ"
    elif casse == "mois":
        d["contraintes"][0]["arcs"]["c1"] = [13]
    elif casse == "vehicule":
        del d["vehicule"]["vitesse_km_j"]
    elif casse == "ressource":
        d["noeuds"][0]["eau"] = "peut-être"
    else:
        d["contraintes"][0]["type"] = "douane"
    with pytest.raises(nw.DonneesInvalides):
        nw.vers_modele(d)


def test_configuration_A_ignore_seulement_les_contraintes_saisonnieres():
    d = nw.lire_fichier("NET-SAISON")
    full, b = nw.vers_modele(d)
    part, b2 = nw.vers_modele(d, complet=False)
    assert b == b2 and [a.leg_id for a in full.arcs] == [a.leg_id for a in part.arcs]
    assert any(a.fermeture for a in full.arcs) and not any(a.fermeture for a in part.arcs)
    assert any(a.neige_alerte(1) for a in full.arcs) and not any(a.neige_alerte(1) for a in part.arcs)


def test_fermeture_saisonniere_et_attente():
    d = nw.lire_fichier("NET-SAISON")
    net, b = nw.vers_modele(d)
    hiver = lm.etiquetage(net, nw.scenario_defaut(d, mois=1), b)
    printemps = lm.etiquetage(net, nw.scenario_defaut(d, mois=4), b)
    assert hiver.arcs == ["p1", "p2"] and hiver.arrivee == 10            # col fermé : la plaine
    assert printemps.arcs == ["c1", "c2"] and printemps.arrivee == 4    # col ouvert, sans neige en avril
    assert lm.plne(net, nw.scenario_defaut(d, mois=1), b).arrivee == 10


def test_plan_incomplet_rejoue_sous_les_vraies_contraintes():
    d = nw.lire_fichier("NET-SAISON")
    vrai, b = nw.vers_modele(d)
    incomplet, _ = nw.vers_modele(d, complet=False)
    sc = nw.scenario_defaut(d, mois=1)
    planA = lm.etiquetage(incomplet, sc, b)
    assert planA.arcs == ["c1", "c2"] and planA.arrivee == 4             # A croit le col praticable
    r = cp.rejouer(planA, vrai, b, sc)
    assert not r["realisable"] and r["violations"] == 2                  # deux arcs fermés en janvier


def test_infaisabilite_expliquee():
    d = nw.lire_fichier("NET-INCOMPATIBLE")
    net, b = nw.vers_modele(d)
    sc = nw.scenario_defaut(d)
    assert not lm.etiquetage(net, sc, b).faisable and not lm.plne(net, sc, b).faisable
    causes = " | ".join(c for x in lm.diagnostic(net, sc, b) for c in x["causes"])
    assert "fermé" in causes and "autonomie en vivres" in causes


def test_configuration_C_sans_connexion_refusee():
    with pytest.raises(nw.DonneesInvalides):
        cp.charger("NET-SIMPLE", "C", drv=None)


# ------------------------------------------------------------------------------------------- avec Neo4j
@needs_neo4j
def test_extraction_cypher_identique_aux_fichiers_pour_tous_les_reseaux():
    for m in nw.manifeste():
        d_neo, mes = nw.lire_neo4j(G.driver, m["net_id"])
        netC, bC = nw.vers_modele(d_neo)
        netB, bB = nw.vers_modele(nw.lire_fichier(m["net_id"]))
        assert netC == netB and bC == bB, m["net_id"]
        assert mes["requetes"] == 5


@needs_neo4j
def test_chaine_complete_resultats_connus():
    """Neo4j → Cypher → adaptateur → étiquetage / PLNE / PL : mêmes valeurs que les calculs manuels."""
    net, b, d, mes = cp.charger("NET-SIMPLE", "C", G.driver)
    sc = nw.scenario_defaut(d)
    assert [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, b, lm.etiquetage)] == [(6, 2), (7, 1)]
    assert (lm.plne(net, sc, b).arrivee, lm.plne(net, sc, b).deficit) == (6, 2)
    net, b, d, _ = cp.charger("NET-PARETO", "C", G.driver)
    assert [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, nw.scenario_defaut(d), b, lm.etiquetage)] == [(6, 2), (7, 1), (8, 0)]
    net, b, d, _ = cp.charger("NET-RESSOURCES", "C", G.driver)
    sc = nw.scenario_defaut(d)
    assert not lm.etiquetage(net, sc, b).faisable                      # 51 jours de besoin, 30 emportés
    pl = lm.depots_pl(net, lm.Scenario(f=1.0), b, net.chemins()[0])
    assert abs(pl["cout"] - 11250) < 1e-6 and pl["livraisons"] == pytest.approx({"A": 10.0, "B": 11.0})


@needs_neo4j
def test_import_idempotent_des_reseaux():
    q = "MATCH (n) WHERE any(l IN labels(n) WHERE l STARTS WITH 'Net' OR l = 'Network') RETURN count(n)"
    r = "MATCH (a)-[x]->() WHERE any(l IN labels(a) WHERE l STARTS WITH 'Net' OR l = 'Network') RETURN count(x)"
    before = (G.scalar(q), G.scalar(r))
    nw.import_neo4j(G.driver, ["NET-SAISON", "NET-G12-1"])
    assert (G.scalar(q), G.scalar(r)) == before


@needs_neo4j
def test_mise_a_jour_dynamique_et_restauration():
    res = cp.experience_dynamique(G.driver)
    assert res["tout_ok"], res["controles"]
    after = cp.charger(cp.DYN, "C", G.driver)[0]
    assert not any(a.fermeture for a in after.arcs)                    # état initial restauré


@needs_neo4j
def test_route_calculee_enregistree_puis_retiree():
    net, b, d, _ = cp.charger("NET-SIMPLE", "C", G.driver)
    s = lm.etiquetage(net, nw.scenario_defaut(d), b)
    nw.enregistrer_route(G.driver, "NET-SIMPLE", "TEST-ROUTE", cp.solution_dict(s), dict(mois=1))
    legs = G.df("MATCH (r:NetRoute {uid: 'TEST-ROUTE'})-[h:HAS_LEG]->(l:NetLeg) RETURN l.leg_id AS arc ORDER BY h.ordre").arc.tolist()
    G.run("MATCH (r:NetRoute {uid: 'TEST-ROUTE'}) DETACH DELETE r")
    assert legs == ["a1", "a2"]


@needs_neo4j
def test_enregistrement_atomique_sans_ecrasement():
    from uuid import uuid4
    from neo4j.exceptions import ConstraintError

    ident = "NIVEAU-A-" + uuid4().hex
    net, b, d, _ = cp.charger("NET-SIMPLE", "C", G.driver)
    sol = cp.solution_dict(lm.etiquetage(net, nw.scenario_defaut(d), b))
    def nb(uid):
        return G.scalar("MATCH (r:NetRoute {uid:$uid}) RETURN count(r)", uid=uid)
    assert nb(ident)==nb(ident+'x')==0
    try:
        nw.enregistrer_route(G.driver,"NET-SIMPLE",ident,sol,dict(mois=1))
        with pytest.raises(ConstraintError):
            nw.enregistrer_route(G.driver,"NET-SIMPLE",ident,sol,dict(mois=2))
        assert nb(ident)==1
        invalide = dict(sol, etapes=sol['etapes']+[('marche','ABSENT',10,12)])
        with pytest.raises(ValueError, match="annulée"):
            nw.enregistrer_route(G.driver,"NET-SIMPLE",ident+'x',invalide,dict(mois=1))
        assert nb(ident+'x')==0
    finally:
        G.run("MATCH (r:NetRoute) WHERE r.uid IN $ids DETACH DELETE r",ids=[ident,ident+'x'])
