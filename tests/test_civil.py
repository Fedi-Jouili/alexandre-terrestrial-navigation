"""Contrats civils sur les données gelées, la base réelle et l'affichage."""
import gzip
import json
from pathlib import Path

import networkx as nx
import pandas as pd
import pytest

from src.geonet import bicritere as B
from src.graphs import civil
from src.graphs.neo4j_client import connect
from tools.reference_geo import verifier_reference

ROOT = Path(__file__).resolve().parents[1]
D = ROOT/"results/geo/confirmatoire"


def lire(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def gel():
    return verifier_reference()


@pytest.fixture(scope="module")
def base():
    with connect() as g:
        yield g


@pytest.mark.parametrize("code", civil.CODES)
def test_resultats_geles_et_cartographie(code, gel):
    r = lire(D/code/"resultats.json")
    assert r["gel"] == gel and r["comptes"]["points_eau"] == 0
    assert len(r["sensibilite"]) == 15
    for run in [r["base"], *r["sensibilite"]]:
        assert set(run["mois"]) == set(map(str,civil.MOIS))
        for m in run["mois"].values():
            front = m["points"]
            assert m["plus_tot"] == (front[0]["T"] if front else None)
            assert all(x["T"] < y["T"] and x["E"] > y["E"] for x,y in zip(front, front[1:]))
            for p in front:
                assert 0 <= p["E"] <= 100*p["T"] <= 100*r["horizon"]
    d = lire(D/"decisions.json")[code]
    assert r["plne"]["accord"] is d["H1_exactitude"]
    if d["H1_exactitude"]:
        assert {c["mois"] for c in r["plne"]["controles"]} == {1,7}
        for c in r["plne"]["controles"]:
            assert c["statut_plne"] == "optimal" and c["accord"]
            assert (c["T_pd"],c["E_pd"]) == (c["T_plne"],c["E_plne"])
    else:
        assert all(v is None for k,v in d.items() if k[:2] in ("H2","H3","H4","H5"))
    features = lire(D/code/"itineraires.geojson")["features"]
    assert len(features) == sum(len(m["points"]) for m in r["base"]["mois"].values())
    for feature in features:
        props = feature["properties"]
        x = r["base"]["mois"][str(props["mois"])]["points"][props["rang"]]
        assert (props["km"], props["T"],props["E_jours"]) == (x["km"],x["T"],x["E"]/100)
        assert feature["geometry"]["type"] == "LineString"
        assert all(-180 <= a <= 180 and -90 <= b <= 90 for a,b in feature["geometry"]["coordinates"])


def test_coupure_s2_independante_et_conventions():
    from tools.run_geo_confirmatoire import SCENARIOS, RS
    r = lire(D/"S2/resultats.json")
    with gzip.open(D/"S2/reseau.json.gz","rt",encoding="utf-8") as h:
        res = json.load(h)
    lieux = RS.lieux(res["emprise"],(SCENARIOS["S2"]["o"],SCENARIOS["S2"]["d"]),"protocole")
    graph = nx.Graph()
    graph.add_nodes_from(lieux.place_id)
    graph.add_edges_from((x["de"],x["vers"]) for x in res["liens"])
    assert not nx.has_path(graph,r["o"],r["d"])
    assert sorted(map(len,nx.connected_components(graph))) == [1,1,55,93]
    paires = [(lieux.iloc[i],lieux.iloc[j]) for i,js in RS.voisinage(lieux,4,200).items() for j in js]
    coupe = [(a.nom,b.nom) for a,b in paires if not nx.has_path(graph,a.place_id,b.place_id)]
    assert len(paires) == 255 and len(coupe) == 12
    assert all(any(n in str(pair).lower() for n in ("kharg","failaka","khark","faïlaka")) for pair in coupe)


def test_neo4j_integrite_et_persistance(base,gel):
    v = ROOT/"neo4j/validation"
    r = lire(v/"civil.json")
    assert r["double_import"] and r["gel"] == gel
    # base persistée = inventaire civil + éléments des tronçons d'Alexandre (ajoutés le 22/12), type par type
    alx = lire(ROOT/"results/alexandre/synthese.json")["neo4j"]
    noeuds = {"GeoScenario", "GeoParameters", "GeoSegment", "GeoSolution", "TravelObservation", "Place"}
    attendu = {"noeuds": dict(r["inventaire"]["noeuds"]), "relations": dict(r["inventaire"]["relations"])}
    for k, n in alx.items():
        if n:
            t = "noeuds" if k in noeuds else "relations"
            attendu[t][k] = attendu[t].get(k, 0) + n
    assert attendu == lire(v/"persistence_report.json")["comptes"]
    assert all(z["identique"] for m in lire(v/"civil_persistance.json")["comparaisons"].values() for z in m.values())
    assert base.scalar("""MATCH (p:GeoParameters)-[:USES_SOURCE]->(s:Source)
            WHERE p.ready AND p.fingerprint=$gel WITH p, count(DISTINCT s) AS n WHERE n=5 RETURN count(p)""",gel=gel)==4
    assert base.scalar("""MATCH (s:GeoSolution) WHERE NOT s.solution_id STARTS WITH 'ALX-'
                       AND NOT s.solution_id STARTS WITH 'CAMP:' AND size(s.legs)=size(s.departures)
                       AND size(s.legs)>0 RETURN count(s)""") == r["inventaire"]["noeuds"]["GeoSolution"]
    # étapes civiles seulement : les tronçons d'Alexandre (scenario « ALX-… ») et la campagne entière (« CAMP-… »,
    # ajoutée le 23/12) ont chacun leur propre inventaire, contrôlé par tools/neo4j_validate.py
    assert base.scalar("""MATCH ()-[r:GEO_STEP]->() WHERE r.scenario IS NULL
                       OR NOT (r.scenario STARTS WITH 'ALX-' OR r.scenario STARTS WITH 'CAMP-')
                       RETURN count(DISTINCT r.uid)""") == sum(
        x["etapes"] for x in r["reseaux"].values())


def test_cypher_contraintes_et_plne(base):
    v = civil.resoudre(base,"S3",7,budget=4.999)
    assert v["statut"]=="infaisable" and v["choix"] is None and v["dijkstra"] == 5
    assert v["points"][0]["E"] == 500
    assert civil.resoudre(base,"S2",4)["points"] == []
    p,net,sc,b,frac = civil.charger(base,"S3",7,1800,0.5,0.3)
    assert sc.s==0.3 and len(net.arcs)==p["nombre"][0]
    point = B.front_pd(net,sc,b,frac)["points"][0]
    preuve = B.plne_epsilon(net,sc,b,frac,point["E"],limite_s=60,borne_rejouee=point["T"])
    assert preuve["statut"]=="optimal" and (preuve["T"],preuve["E"])==(point["T"],point["E"])


def test_invalides_et_trace_rompu():
    for params in [("S5",1),("S1",5),("S3",1,None,None,None,-1)]:
        with pytest.raises(ValueError):
            civil.resoudre(None,*params)
    x = dict(lon=[1,2],lat=[1,2],km=1,statut="hypothétique")
    with pytest.raises(ValueError,match="discontinue"):
        civil.parcours({"arcs":["a","b"]},{"a":[x],"b":[x]})


def test_dashboard_civil_calcul_et_trace():
    from streamlit.testing.v1 import AppTest
    # interface civile : page annexe « Validation du solveur » (retirée de la cartographie le 2026-12-23)
    at = AppTest.from_file(str(next((ROOT/"dashboard/pages").glob("p20*.py"))),default_timeout=180).run()
    next(b for b in at.button if "Calculer A et B" in b.label).click().run()
    assert not at.exception and not at.error
    assert any("Dernier calcul direct" in s.value for s in at.success)
    # la carte civile seule (la page porte d'autres cartes, dont les trajets optimaux d'Alexandre)
    plots = [json.loads(e.proto.spec) for e in at.get("plotly_chart") if e.proto.id.endswith("-carte_civile")]
    assert len(plots) == 1
    traces = [x for p in plots for x in p["data"] if x.get("type")=="scattermap" and x.get("mode")=="lines"]
    assert len(traces)==2
    ref = lire(D/"S3/itineraires.geojson")["features"]
    for m,x in zip((1,7),traces):
        line = next(f["geometry"]["coordinates"] for f in ref if f["properties"]["mois"]==m)
        assert list(map(list,zip(x["lon"],x["lat"],strict=True))) == line


def test_livrables_civils():
    tab = pd.read_csv(D/"comparaison.csv")
    assert len(tab)==256 and (tab.statut=="infaisable").sum()==68
    sans_chemin = tab[tab.statut=="infaisable"]
    assert sans_chemin.groupby("code").size().to_dict() == {"S2":64,"X1":4}
    x = sans_chemin[sans_chemin.code=="X1"]
    assert set(x.mois)==set(civil.MOIS) and set(x.parametre)=={"phi_hors_route"} and set(x.valeur.astype(float))=={0.6}
    assert not tab.duplicated(["code","mois","parametre","valeur"]).any()
    assert tab[tab.parametre=="base"].points.sum()==87
    keys = lire(ROOT/"results/final/key_numbers_final.json")
    assert keys["civil_points"]["valeur"]==87
    # le rapport final a été retiré et le poster porte sur l'armée d'Alexandre (2026-12-23) : le transport civil
    # reste une validation du solveur, présentée en annexe du tableau de bord ; le poster ne garde aucun marqueur
    txt = (ROOT/"poster/poster.tex").read_text(encoding="utf-8")
    assert "[[" not in txt and "<<" not in txt
    nb = lire(next((ROOT/"notebooks").glob("17_*.ipynb")))
    assert all(c["execution_count"] and all(y["output_type"]!="error" for y in c["outputs"])
               for c in nb["cells"] if c["cell_type"]=="code")


def test_remplacement_et_absence_meme_apres_mise_en_cache(tmp_path,monkeypatch):
    from dashboard.services import data
    p = tmp_path / "mesures.csv"
    monkeypatch.setitem(data.FILES, "essai_cache", str(p))
    p.write_text("jour\n1\n", encoding="utf-8")
    assert data.csv("essai_cache").jour.tolist()==[1]
    p.write_text("jour\n10\n", encoding="utf-8")
    assert data.csv("essai_cache").jour.tolist()==[10]
    monkeypatch.setitem(data.FILES, "essai_cache", str(tmp_path / "inexistant.csv"))
    with pytest.raises(data.DataUnavailable):
        data.csv("essai_cache")
