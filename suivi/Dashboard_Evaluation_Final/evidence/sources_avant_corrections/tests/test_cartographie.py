"""Cartographie et comparaison des trajectoires (page 18) : exactitude, séparation, correspondance avec les solveurs."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.logistics import model as lm  # noqa: E402
from src.logistics import networks as nw  # noqa: E402
from src.maps import carto  # noqa: E402

try:
    from src.graphs.neo4j_client import Neo4jUnavailable, connect
    with connect() as _g:
        pass
    NEO4J = True
except Exception:  # noqa: BLE001
    NEO4J = False
needs_neo4j = pytest.mark.skipif(not NEO4J, reason="Neo4j ne répond pas (docker compose up -d neo4j)")
H = carto.lire_instantane()


def test_requetes_historiques_sans_etiquette_experimentale():
    for q in carto.Q_HIST.values():
        assert not re.search(r":\s*(Network|Net[A-Z]\w*)\b", q)               # séparation des deux espaces
    for q in nw.Q.values():
        assert not re.search(r":\s*(HistoricalEvent|Place|Leg|Route|WeatherZone)\b", q)


def test_coordonnees_egales_a_pleiades():
    pl = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", low_memory=False).set_index("id")
    n = 0
    for e in H["evenements"]:
        if e["place_id"] and e["place_id"].startswith("pleiades:"):
            r = pl.loc[int(e["place_id"].split(":")[1])]
            assert abs(r.reprLat - e["lat"]) < 1e-6 and abs(r.reprLong - e["lon"]) < 1e-6, e["event_id"]
            n += 1
    assert n == 24                                                          # 24 épisodes localisés, aucun inventé


def test_chronologie_et_lieux_non_inventes():
    c = carto.controles_historiques(H)
    assert c["chronologie_croissante"] and c["coordonnees_valides"]
    assert c["non_localises"] == ["E18"]                                     # Rocher sogdien : jamais placé
    assert c["itineraires"] == 5 and c["troncons"] == 14
    assert c["segments_entre_lieux_localises"] == 22                         # 2 segments touchent E18 : non tracés


def test_couches_preparees_et_legeres():
    for k in ("mer", "land", "lakes", "rivers", "awmc_eau", "empires"):
        gj = carto.couche(k)
        assert gj["type"] == "FeatureCollection" and gj["features"]
        assert (carto.CARTO / f"{k}.geojson").stat().st_size < 1_000_000


@pytest.mark.parametrize("net_id,mois", [("NET-SIMPLE", 1), ("NET-SAISON", 1), ("NET-SAISON", 7), ("NET-PARETO", 1),
                                         ("NET-G12-2", 1), ("NET-G20-1", 1)])
def test_trajectoires_egales_aux_solveurs(net_id, mois):
    d = nw.lire_fichier(net_id)
    t = carto.trajectoires(d, dict(mois=mois))
    net, b = nw.vers_modele(d)
    sc = nw.scenario_defaut(d, mois=mois)
    s = lm.etiquetage(net, sc, b)
    assert (t["duree_min"]["arrivee"], t["duree_min"]["deficit"], t["duree_min"]["arcs"]) == (s.arrivee, s.deficit, s.arcs)
    fr = lm.front_rcspp(net, sc, b, lm.etiquetage)
    assert [(x["arrivee"], x["deficit"]) for x in t["front"]] == [(x.arrivee, x.deficit) for x in fr]
    assert all(carto.coherence_trajectoires(t).values())


def test_saison_les_arcs_fermes_viennent_des_contraintes():
    d = nw.lire_fichier("NET-SAISON")
    t1, t7 = carto.trajectoires(d, dict(mois=1)), carto.trajectoires(d, dict(mois=7))
    assert set(t1["fermes"]) == {"c1", "c2"} and t7["fermes"] == []
    assert not set(t1["duree_min"]["arcs"]) & set(t1["fermes"])            # la durée minimale évite les arcs fermés
    assert t1["deficit_min"]["arcs"] == ["c1", "c2"] and t1["deficit_min"]["attente"] > 0   # attendre la réouverture


def test_desactiver_une_contrainte_recalcule_en_memoire():
    d = nw.lire_fichier("NET-SAISON")
    t = carto.trajectoires(carto.sans_contraintes(d, ["K-FERM", "K-NEIGE"]), dict(mois=1))
    assert t["duree_min"]["arcs"] == ["c1", "c2"] and t["fermes"] == []
    assert nw.lire_fichier("NET-SAISON")["contraintes"] == d["contraintes"]  # le réseau n'est pas modifié


def test_cas_infaisable_explique():
    t = carto.trajectoires(nw.lire_fichier("NET-INCOMPATIBLE"), dict(mois=7))
    assert not t["duree_min"]["faisable"] and t["front"] == [] and t["diagnostic"]


def test_information_incomplete_rejouee():
    t = carto.trajectoires(nw.lire_fichier("NET-SAISON"), dict(mois=1), complet=False)
    assert t["fermes"] == [] and not t["rejeu"]["duree_min"]["realisable"]


@needs_neo4j
def test_historique_neo4j_identique_a_l_instantane():
    with connect() as g:
        h = carto.lire_historique(g.driver)
    for k in ("evenements", "segments", "itineraires", "zones_climat", "observations"):
        assert json.dumps(h[k], sort_keys=True, default=str) == json.dumps(H[k], sort_keys=True, default=str), k


@needs_neo4j
def test_mise_a_jour_dynamique_visible_dans_les_trajectoires():
    from src.logistics import coupling as cp
    with connect() as g:
        avant = carto.trajectoires(nw.lire_neo4j(g.driver, "NET-DYN")[0], dict(mois=1))
        try:
            cp.appliquer_modification(g.driver)
            apres = carto.trajectoires(nw.lire_neo4j(g.driver, "NET-DYN")[0], dict(mois=1))
        finally:
            cp.restaurer(g.driver)
        retour = carto.trajectoires(nw.lire_neo4j(g.driver, "NET-DYN")[0], dict(mois=1))
    assert "d1" in avant["duree_min"]["arcs"] and "d1" not in apres["duree_min"]["arcs"]
    assert apres["duree_min"]["arrivee"] > avant["duree_min"]["arrivee"] and retour["duree_min"] == avant["duree_min"]
