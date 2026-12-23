"""Tests fonctionnels du dashboard : pages (AppTest de Streamlit), Neo4j indisponible, laboratoire, données.

    .venv\\Scripts\\python -m pytest dashboard/tests -q

Les tests qui exigent la base Neo4j sont ignorés (et le disent) si elle ne répond pas. Le test « Neo4j
indisponible » force une adresse injoignable et vérifie que l'interface l'annonce, au lieu de simuler un succès.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from dashboard.services import data as D, graph, lab  # noqa: E402

PAGES = sorted((ROOT / "dashboard" / "pages").glob("p*.py"))
MODES = ("Présentation", "Exploration")
TOY = next(k for k in lab.CATALOG if k.startswith("Graphe jouet"))


def _neo4j_up() -> bool:
    try:
        from src.graphs.neo4j_client import connect
        with connect(timeout=3):
            return True
    except Exception:  # noqa: BLE001 - toute erreur signifie « base indisponible » pour ce test
        return False


NEO4J = _neo4j_up()
needs_neo4j = pytest.mark.skipif(not NEO4J, reason="Neo4j ne répond pas (docker compose up -d neo4j)")


def run_page(path: Path, mode: str = "Présentation") -> AppTest:
    at = AppTest.from_file(str(path), default_timeout=180)
    at.session_state["mode"] = mode
    at.run()
    return at


def page(stem: str) -> Path:
    return next(p for p in PAGES if p.stem.startswith(stem))


def texts(at: AppTest) -> str:
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for e in at.error]
    parts += [i.value for i in at.info] + [s.value for s in at.success] + [w.value for w in at.warning]
    return "\n".join(str(p) for p in parts)


# ------------------------------------------------------------------------------------------ pages
def test_les_vingt_et_une_pages_existent():
    # p19 : tronçons d'Alexandre ; p20 : validation civile du solveur ; p21 : ordre des conquêtes (2026-12-23)
    assert len(PAGES) == 21


def _scattergeo_modes(at: AppTest) -> list[str]:
    import json
    modes = []
    for el in at.get("plotly_chart"):
        spec = json.loads(el.proto.spec)
        modes += [t.get("mode", "") for t in spec.get("data", []) if t.get("type") == "scattergeo"]
    return modes


@pytest.mark.parametrize("stem", ["p02", "p12", "p15"])
def test_cartes_sans_trait_entre_les_lieux(stem):
    """Une succession dans le récit n'est pas une route : aucune carte ne trace de ligne entre des lieux."""
    for mode in MODES:
        modes = _scattergeo_modes(run_page(page(stem), mode))
        assert modes and not any("lines" in m for m in modes), modes


def test_couches_territoriales():
    gj = D.json_file("territories")
    couches = {f["properties"]["couche"] for f in gj["features"]}
    assert couches == {"empire_perse", "empire_alexandre"}
    assert all(f["properties"]["licence"] == "ODbL-1.0" for f in gj["features"])
    lab = D.csv("region_labels")
    assert set(lab.epoque) == {"classique ou achéménide", "hellénistique seulement (après 330)"}
    assert not lab.datation.str.contains("non daté").any()                 # aucun nom non daté retenu
    early = set(lab[lab.epoque == "classique ou achéménide"].nom)
    assert {"Persis/Pars", "Babylonia", "Bactria", "Sogdiana"} <= early
    assert "Galatia" not in early                                           # anachronisme exclu par défaut
    s = D.json_file("territories_summary")["lieux_episodes"]
    assert s["localises"] == 24 and 0 < s["dans_empire_alexandre"] <= 24


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("path", PAGES, ids=lambda p: p.stem)
def test_page_sans_exception(path, mode):
    at = run_page(path, mode)
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.title) == 1, "chaque page a exactement un titre"
    missing = [w.value for w in at.warning if "indisponible" in w.value]
    assert not missing, f"données manquantes : {missing}"


def test_application_navigation_et_barre_laterale():
    at = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=180)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value.startswith("Aide à la navigation terrestre")   # page par défaut : Accueil
    radio = at.sidebar.radio[0]
    assert list(radio.options) == list(MODES) and radio.value == "Présentation"
    side = " ".join(c.value for c in at.sidebar.caption)
    assert ("en service" in side) == NEO4J
    # Portée annoncée (révisée le 2026-12-23, analyse rétrospective autorisée) : réseaux abstraits sans lieu réel ;
    # trajets géographiques optimisés sous hypothèses énoncées.
    assert "ne classent aucun lieu réel" in side
    assert "sous des hypothèses énoncées" in side


def test_mode_exploration_affiche_plus_de_controles():
    pres, expl = run_page(page("p07")), run_page(page("p07"), "Exploration")
    assert len(expl.selectbox) > len(pres.selectbox)                    # filtres de l'exploration descriptive
    assert "descriptifs" in texts(expl) and "descriptifs" not in texts(pres)


# ------------------------------------------------------------------------------------------ Neo4j
@needs_neo4j
def test_neo4j_en_service_annonce_et_utilise():
    at = run_page(page("p04"))
    assert at.success and "en service" in at.success[0].value
    assert "base Neo4j en service" in texts(at)
    assert not at.error


def test_neo4j_indisponible_est_explicite(monkeypatch):
    """Adresse injoignable : erreur affichée, explorateur désactivé, résultats issus de l'export daté, et dits tels."""
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    try:
        at = run_page(page("p04"))
        assert not at.exception, [e.value for e in at.exception]
        assert at.error and "indisponible" in at.error[0].value
        assert not at.success, "aucun message de succès quand la base est injoignable"
        body = texts(at)
        assert "désactivé" in body                                     # explorateur
        assert "export vérifié" in body and "base Neo4j en service" not in body
        side = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=180)
        side.run()
        assert "Neo4j indisponible" in " ".join(c.value for c in side.sidebar.caption)
    finally:
        graph._client.clear()


# ------------------------------------------------------------------------------------------ laboratoire
def _name(a, i):
    return "-".join(map(str, a.paths[i]))


def test_laboratoire_resultats_connus_du_graphe_jouet():
    a = lab.analyse(TOY)
    assert len(a.paths) == 6 and len(a.eff) == 4
    assert _name(a, lab.best_weighted(a, (0, 0, 1))) == "0-1-2-3-4"     # coût seul : plus court chemin (C = 7)
    eps = lab.best_epsilon(a, 6, 100)                                   # max P sous D ≤ 6
    assert _name(a, eps) == "0-2-3-4"
    _, area, supported = lab.region_of(a, eps)
    assert not supported and area == 0.0                                # efficace non supporté
    areas = {_name(a, a.eff[k]): round(100 * a.areas[k], 1) for k in range(len(a.eff))}
    assert areas == {"0-2-4": 21.3, "0-1-2-4": 5.5, "0-2-3-4": 0.0, "0-1-2-3-4": 73.2}
    assert abs(sum(a.areas) - 1) < 1e-9                                 # les régions pavent le triangle


def test_laboratoire_somme_ponderee_dans_sa_region():
    """Pour toute pondération, le chemin choisi par la somme pondérée est supporté et sa région contient w."""
    a = lab.analyse(TOY)
    for w in ((1, 0, 0), (0.2, 0.5, 0.3), (0.34, 0.33, 0.33), (0.1, 0.1, 0.8)):
        i = lab.best_weighted(a, w)
        _, area, supported = lab.region_of(a, i)
        assert supported and area > 0


def test_verdicts_sous_incertitude_graphe_jouet():
    exact = lab.toy_verdicts(0.0)
    assert [v["verdict"] for v in exact] == ["N" if v["efficace"] else "D" for v in exact]
    assert [v["verdict"] for v in lab.toy_verdicts(0.15)].count("N") == 4
    assert all(v["verdict"] != "D" for v in lab.toy_verdicts(0.5))     # incertitude forte : plus de certitude


def test_plusieurs_decisions_resserrent_la_region():
    res = lab.several_decisions(tuple(list(lab.CATALOG)[1:]), (0.5, 0.2, 0.3))
    inter = [r["aire_intersection"] for r in res]
    assert all(x > 0 for x in inter) and all(b <= a + 1e-12 for a, b in zip(inter, inter[1:]))


def test_laboratoire_refuse_les_grandes_instances():
    assert all(len(lab.analyse(k).paths) <= lab.MAX_PATHS for k in lab.CATALOG)


# ------------------------------------------------------------------------------------------ données
def test_fichiers_de_resultats_presents():
    status = D.file_status()
    assert status.present.all(), status[~status.present].fichier.tolist()
    assert not status.fichier.str.contains("archive_v1").any()          # jamais les résultats v1 archivés


def test_coherence_des_chargeurs():
    ev = D.events()
    assert len(ev) == 25 and int(ev.localise.sum()) == 24
    S = D.json_file("e2_summary")
    assert S["N_instances"] == len(D.csv("e2_instances")) == 1440
    runs = D.e1_runs()
    main = runs[runs.block == "principal"]
    assert main.seed.nunique() == 720 and runs.seed.nunique() == 840
    assert len(runs.drop_duplicates(["seed", "problem"])) == 1680
    mat = D.csv("availability")
    assert len(mat) == 12 and int((mat.statut == "disponible").sum()) == 0


def test_matrice_v2():
    """Matrice révisée : 12 conditions au vocabulaire v2, v1 conservée, aucun statut « Documenté » pour une donnée
    du test (seule U, hypothèse documentée comme contredite), dénominateurs justifiés."""
    m = D.csv("avail_v2")
    vocab = {"Documenté", "Partiellement documenté", "Incertain", "Contradictoire", "Non documenté",
             "Non identifiable", "Hypothèse non vérifiable"}
    assert len(m) == 12 and set(m.statut) <= vocab and m.statut_v1.notna().all()
    assert m.set_index("code").statut.to_dict()["P"] == "Non identifiable"
    assert set(m[m.statut == "Documenté"].code) == {"U"}
    assert m.justification_denominateur.str.len().gt(20).all()
    req = D.csv("methods_req")
    assert (req.calculable_avec_les_sources == "non").all()
    o = D.csv("unified_obs")
    assert not o[o.statut_unification == "retenue"].obs_id.duplicated().any()
    assert "A093" not in set(o.obs_id)          # supplément de Freinsheim retiré (N-15)


def test_page_testabilite_v2():
    at = run_page(page("p10"))
    assert not at.exception
    assert any("Partiellement documenté" in m.value for m in at.markdown)


def test_donnees_manquantes_signalees_sans_plantage(monkeypatch):
    """Un fichier de résultats absent produit un avertissement explicite, pas une exception ni un zéro."""
    monkeypatch.setitem(D.FILES, "availability", "results/v2/fichier_absent.csv")
    D.csv.clear()
    try:
        at = run_page(page("p10"))
        assert not at.exception
        assert any("indisponible" in w.value for w in at.warning)
    finally:
        D.csv.clear()


def test_bibliographie_sans_syntaxe_bibtex():
    bib = D.bibliography()
    assert len(bib) >= 20
    for col in ("auteur", "titre"):
        assert not bib[col].str.contains(r"[{}\\]|--", regex=True).any()


# ------------------------------------------------------------------------------------------ client Neo4j
def test_client_refuse_un_libelle_non_autorise():
    from src.graphs.neo4j_client import GraphClient
    g = GraphClient(uri="bolt://127.0.0.1:1", user="neo4j", password="x", timeout=1)  # aucune connexion ouverte
    try:
        with pytest.raises(ValueError):
            g.subgraph("Place) DETACH DELETE (n", "place_id", "x")
        with pytest.raises(ValueError):
            g.subgraph("Place", "place_id", "x", depth=5)
    finally:
        g.close()


@needs_neo4j
def test_client_requetes_et_sous_graphe():
    from src.graphs.neo4j_client import connect
    with connect() as g:
        st = g.status()
        assert st["nodes"] > 0 and st["relationships"] > 0
        assert g.scalar("MATCH (e:HistoricalEvent) RETURN count(e)") == 25
        sub = g.subgraph("HistoricalEvent", "event_id", "E01", depth=1, limit=50)
        assert sub["nodes"] and sub["edges"]
        assert all(e["type"] for e in sub["edges"])


def test_chemin_observe_contre_optimal_abstrait():
    """La comparaison observé / optimal n'existe que sur des graphes abstraits : le chemin myope est un vrai chemin
    s–t de l'instance, et un chemin dominé a bien des dominants."""
    from dashboard.services import lab
    for name in lab.CATALOG:
        a = lab.analyse(name)
        i = lab.myopic_index(a, [1, 1, 1])
        assert i is not None and a.paths[i][0] == a.inst.source and a.paths[i][-1] == a.inst.target
        eff = set(int(k) for k in a.eff)
        for j in range(len(a.paths)):
            assert bool(lab.dominators(a, j)) == (j not in eff)


def test_atlas_segments_v2_sans_trace():
    at = run_page(page("p12"))
    assert not at.exception
    assert any("mi-distance" in b.value for b in at.markdown)


def test_pages_navigation_terrestre_dans_la_navigation():
    app = (ROOT / "dashboard" / "app.py").read_text(encoding="utf-8")
    for f in ("p13_fiche_armee.py", "p14_resistance.py", "p15_logistique_climat.py", "p16_scenarios.py",
              "p17_validation_couplage.py", "p19_alexandre.py"):
        assert f in app


def _tableau(at, colonne):
    for el in at.dataframe:
        df = el.value
        if colonne in df.columns:
            return df
    return None


@needs_neo4j
def test_aide_a_la_decision_lit_neo4j_et_compare_deux_scenarios():
    """Chaîne réelle Neo4j → Cypher → solveur → page : étapes affichées, aucune carte réelle, deux scénarios."""
    import json
    at = run_page(page("p16"))
    assert not at.exception, [e.value for e in at.exception]
    assert not [t for el in at.get("plotly_chart") for t in json.loads(el.proto.spec).get("data", []) if t.get("type") == "scattergeo"]
    et = _tableau(at, "étape")
    assert et is not None and et.iloc[0]["état"] == "réussie" and "Cypher" in " ".join(et["étape"])
    comp = _tableau(at, "scénario 1")
    assert comp is not None and {"scénario 1", "scénario 2"} <= set(comp.columns)


@needs_neo4j
def test_modification_dans_neo4j_visible_dans_le_tableau_de_bord():
    from src.graphs.neo4j_client import connect
    from src.logistics import coupling as cp

    def itin():
        at = AppTest.from_file(str(page("p16")), default_timeout=180)
        at.session_state["mode"] = "Présentation"
        at.run()
        at.selectbox[0].set_value("NET-DYN").run()
        comp = _tableau(at, "scénario 1")
        return comp.set_index("indicateur").loc["itinéraire", "scénario 1"]
    with connect() as g:
        avant = itin()
        cp.appliquer_modification(g.driver)
        try:
            apres = itin()
        finally:
            cp.restaurer(g.driver)
    assert avant == "d1 → d2" and apres == "d3 → d4"


def test_aide_a_la_decision_sans_neo4j_le_dit(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    at = run_page(page("p16"))
    graph._client.clear()
    assert not at.exception
    assert any("Neo4j indisponible" in e.value for e in at.error)


def test_v3_resultats_abstraits_et_retrospectifs():
    ex = D.json_file("v3_manuels")
    assert ex["M1"]["accord_front"] and ex["M2"]["accord"] and ex["M3"]["accord"] and ex["M3"]["accord_grand_M"]
    banc = D.csv("v3_banc")
    assert banc.accord.all() and len(banc) == 300
    retro = D.json_file("v3_retro")
    assert retro["hindou_kouch"]["validation_327"]["dans_la_plage"]
    assert "aucun itinéraire optimisé" in retro["nature"]


# ------------------------------------------------------------------------------------------ page 18 : cartographie
def _cartes(at: AppTest) -> list[dict]:
    import json
    return [json.loads(e.proto.spec) for e in at.get("plotly_chart")]


def test_cartographie_segments_schematiques_et_espaces_separes():
    at = run_page(page("p18"))
    assert not at.exception
    figs = _cartes(at)
    carte = _spec(at, "carte_hist")[0]               # carte historique (la page porte aussi les trajets optimaux)
    # aucun trait entre lieux tracé comme une trace : les segments sont des couches en tirets (schématiques)
    assert not any("lines" in t.get("mode", "") for t in carte["data"] if t.get("type") == "scattermap")
    lignes = [l for l in carte["layout"]["map"]["layers"] if l.get("type") == "line" and "dash" in l.get("line", {})]
    assert lignes and all(l["line"]["dash"] for l in lignes)
    # le réseau abstrait n'est pas une carte : aucune trace géographique dans les figures du réseau
    reseaux = [f for f in figs if not any(t.get("type") == "scattermap" for t in f["data"])]
    assert reseaux and all(t.get("type") == "scatter" for f in reseaux for t in f["data"])
    assert "droites schématiques" in texts(at)


def test_cartographie_chemin_affiche_egal_au_solveur():
    from src.logistics import model as lm, networks as nw
    at = run_page(page("p18"))
    d = nw.lire_fichier("NET-SAISON")
    net, b = nw.vers_modele(d)
    s = lm.etiquetage(net, nw.scenario_defaut(d, mois=1), b)
    figs = _cartes(at)
    rouge = [t for f in figs for t in f["data"] if t.get("line", {}).get("color") == "#C62828" and t.get("name", "").startswith("durée minimale")]
    assert rouge and f"jour {s.arrivee}" in rouge[0]["name"]
    pos = {x["node_id"]: (x["x"], x["y"]) for x in d["noeuds"]}
    arcs = {a["leg_id"]: a for a in d["arcs"]}
    attendu = [c for leg in s.arcs for c in (pos[arcs[leg]["de"]][0], pos[arcs[leg]["vers"]][0], None)]
    assert rouge[0]["x"] == attendu


def test_cartographie_filtre_chronologique():
    at = run_page(page("p18"))
    n_tous = len(next(t for f in _cartes(at) for t in f["data"] if t.get("name", "").startswith("épisodes datés"))["lon"])
    at.select_slider(key="annee_max").set_value(331).run()
    n_331 = len(next(t for f in _cartes(at) for t in f["data"] if t.get("name", "").startswith("épisodes datés"))["lon"])
    assert n_tous == 24 and n_331 < n_tous and not at.exception


def test_cartographie_sans_neo4j_utilise_l_instantane(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    at = run_page(page("p18"))
    graph._client.clear()
    assert not at.exception
    assert any("instantané" in w.value for w in at.warning)
    assert any("Neo4j est indisponible" in w.value for w in at.warning)


# ------------------------------------------------------------------------------------------ révisions du 2026-12-23
def _spec(at, cle):
    import json
    return [json.loads(e.proto.spec) for e in at.get("plotly_chart") if e.proto.id.endswith(f"-{cle}")]


@needs_neo4j
def test_choix_d_alexandre_verdict_et_simulation():
    """Solutions (a), (b), (c) lues dans Neo4j au chargement ; un scénario prêt à l'emploi relance le solveur et trace
    le trajet « Et si ? » à côté de la référence."""
    at = run_page(page("p19"))
    assert not at.exception, [e.value for e in at.exception]
    corps = texts(at)
    assert "Sous les hypothèses du modèle" in corps and "Verdict, conditionnel au modèle" in corps
    assert [d["name"] for d in _spec(at, "alx_carte")[0]["data"]][:2] == ["(a) optimum physique",
                                                                          "(b) par les étapes documentées"]
    at.button(key="alx_p_neige").click().run()
    assert not at.exception and at.session_state["alx_code"] == "A3P"
    etsi = _spec(at, "alx_carte_etsi")
    assert len(etsi) == 1 and "Et si ?" in [d["name"] for d in etsi[0]["data"]]


def test_logistique_le_mois_change_la_carte():
    """Le curseur du mois agit sur la carte : couleur (neige, chaleur, aucune alerte) et température affichée."""
    import json
    at = run_page(page("p15"))
    at.radio[0].set_value("GD").run()

    def carte():
        return [(d["name"], tuple(d.get("text", []))) for d in json.loads(at.get("plotly_chart")[0].proto.spec)["data"]]
    at.select_slider[0].set_value(1).run()
    hiver = carte()
    at.select_slider[0].set_value(7).run()
    assert not at.exception and carte() != hiver


def test_fiche_armee_effectifs_echelle_lineaire_une_ligne_par_passage():
    import json
    at = run_page(page("p13"))
    spec = json.loads(at.get("plotly_chart")[0].proto.spec)
    axes = [v for k, v in spec["layout"].items() if k.startswith(("xaxis", "yaxis"))]
    assert axes and all(a.get("type") != "log" for a in axes)
    lignes = spec["layout"]["yaxis"]["categoryarray"]
    assert len(lignes) == len(set(lignes)) and lignes[-1].startswith("334")      # 334 en haut
