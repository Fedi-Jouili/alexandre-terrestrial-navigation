"""Non-régression des corrections de l'évaluation académique (suivi/Dashboard_Evaluation/09_Issues_Register.csv).

    .venv\\Scripts\\python -m pytest dashboard/tests/test_corrections_evaluation.py -q

Chaque test cite le problème du registre qu'il verrouille. Les tests qui exigent Neo4j sont ignorés s'il ne répond pas.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from dashboard.components import cartes as C, layout as L  # noqa: E402
from dashboard.services import cartographie as K, graph, logistics as S  # noqa: E402
from dashboard.tests.test_dashboard import NEO4J, needs_neo4j, page, run_page, texts, _tableau  # noqa: E402
from src.logistics import model as lm, networks as nw, statuts  # noqa: E402

P18, P16 = page("p18"), page("p16")


def _cons(at, net_id):
    return list(at.multiselect(key=f"cons_x_{net_id}").value)


def _erreurs(at):
    return " ".join(e.value for e in at.error)


# ------------------------------------------------------------------------------------------ D-02
def test_d02_changements_successifs_de_reseau_conservent_les_contraintes():
    at = run_page(P18)
    assert not at.exception
    assert _cons(at, "NET-SAISON") == ["K-FERM", "K-NEIGE"]
    at.selectbox(key="reseau").set_value("NET-INCOMPATIBLE").run()
    assert not at.exception and _cons(at, "NET-INCOMPATIBLE") == ["K-FERM-X"]
    assert "Infaisabilité démontrée" in _erreurs(at)
    for nid in ("NET-PARETO", "NET-DYN", "NET-INCOMPATIBLE"):           # aller-retour par d'autres réseaux
        at.selectbox(key="reseau").set_value(nid).run()
        assert not at.exception
    assert _cons(at, "NET-INCOMPATIBLE") == ["K-FERM-X"] and "Infaisabilité démontrée" in _erreurs(at)
    at.selectbox(key="reseau").set_value("NET-SAISON").run()
    assert _cons(at, "NET-SAISON") == ["K-FERM", "K-NEIGE"]


def test_d02_menu_et_ouverture_directe_donnent_le_meme_resultat():
    direct = AppTest.from_file(str(P18), default_timeout=240)
    direct.session_state["mode"] = "Présentation"
    direct.query_params["reseau"] = "NET-INCOMPATIBLE"
    direct.run()
    menu = run_page(P18)
    menu.selectbox(key="reseau").set_value("NET-INCOMPATIBLE").run()
    assert not direct.exception and not menu.exception
    assert _cons(direct, "NET-INCOMPATIBLE") == _cons(menu, "NET-INCOMPATIBLE") == ["K-FERM-X"]
    assert _erreurs(direct) == _erreurs(menu) and "Infaisabilité démontrée" in _erreurs(menu)


def test_d02_desactivation_volontaire_signalee_et_recalculee():
    at = run_page(P18)
    at.multiselect(key="cons_x_NET-SAISON").set_value(["K-NEIGE"]).run()
    assert not at.exception
    assert any("Scénario modifié" in w.value and "K-FERM" in w.value for w in at.warning)
    figs = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    rouge = [t for f in figs for t in f["data"] if t.get("name", "").startswith("durée minimale")]
    assert rouge and "jour 8" in rouge[0]["name"]                    # col ouvert : 8 jours (neige), contre 10
    at.toggle(key="complet_x").set_value(False).run()
    assert any("Information incomplète" in i.value for i in at.info)


# ------------------------------------------------------------------------------------------ D-03 et D-13
def test_d03_la_plne_ne_tourne_que_sur_demande_et_son_statut_est_affiche():
    K.controle_plne.clear()
    at = run_page(P18)
    assert not any("PLNE :" in s.value for s in at.success)           # aucune PLNE lancée automatiquement
    bouton = next(b for b in at.button if b.label.startswith("Contrôler ce scénario par la PLNE"))
    bouton.click().run()
    assert not at.exception
    msg = " ".join(s.value for s in at.success)
    assert "PLNE : Solution optimale" in msg and "accord ✔" in msg


def test_d03_limite_de_temps_affichee_sans_infaisabilite(monkeypatch):
    """PLNE simulée à la limite de temps : statut honnête, solution exacte de l'étiquetage, aucune cause d'infaisabilité."""
    K.controle_plne.clear()

    def limite(net, sc, b, **k):
        return lm.Solution("PLNE (SCIP)", False, secondes=float(k.get("limite_s", 30)), statut="limite de temps")

    monkeypatch.setattr(lm, "plne", limite)
    try:
        at = run_page(P18)
        next(b for b in at.button if b.label.startswith("Contrôler ce scénario par la PLNE")).click().run()
        assert not at.exception
        warn = " ".join(w.value for w in at.warning)
        assert "Limite de temps atteinte" in warn and "comparaison impossible" in warn
        assert "jour 10, 2 j sans eau" in warn                         # référence : étiquetage exact
        assert "Infaisabilité" not in _erreurs(at)
    finally:
        K.controle_plne.clear()


def test_d03_page_decision_controle_plne_sur_demande():
    K.controle_plne.clear()
    at = run_page(P16)
    bouton = next(b for b in at.button if b.label.startswith("Contrôler les deux scénarios par la PLNE"))
    bouton.click().run()
    assert not at.exception
    t = _tableau(at, "statut de la PLNE")
    assert t is not None and list(t["accord"]) == ["oui", "oui"] and set(t["statut de la PLNE"]) == {"Solution optimale"}


# ------------------------------------------------------------------------------------------ D-06, D-07, D-16
def test_d06_pl_des_depots_non_applicable_a_une_fermeture():
    at = run_page(P16)
    at.selectbox[0].set_value("NET-INCOMPATIBLE").run()
    assert not at.exception
    corps = texts(at)
    assert "non applicable : itinéraire bloqué par une fermeture" in corps
    assert "coût 0" not in corps and "Livraisons optimales" not in corps
    at.selectbox[0].set_value("NET-RESSOURCES").run()
    corps = texts(at)
    assert "applicable : seule l'autonomie en vivres manque" in corps and "11 250 jour·km" in corps


def test_d06_ravitaillement_service():
    p = K.params_tuple(1)
    for nid, attendu in (("NET-INCOMPATIBLE", None), ("NET-RESSOURCES", ("r1", "r2", "r3", "r4"))):
        d = nw.lire_fichier(nid)
        rv = S.ravitaillement(json.dumps(d, sort_keys=True, ensure_ascii=False), p)
        assert rv["arcs"] == attendu
        if attendu is None:
            assert rv["resultat"] is None and all(x["decision"].startswith("non applicable") for x in rv["lignes"])
        else:
            assert round(rv["resultat"]["pl"]["cout"]) == 11250


def test_d07_un_itineraire_infaisable_n_est_jamais_efficace():
    for nid in ("NET-INCOMPATIBLE", "NET-SAISON", "NET-RESSOURCES", "NET-PARETO", "NET-MULTICRITERE"):
        d = nw.lire_fichier(nid)
        rows = S.compromis(json.dumps(d, sort_keys=True, ensure_ascii=False),
                           tuple(sorted(dict(mois=1, s=0.5, attente=True).items())))
        for r in rows:
            if not r["admissible"]:
                assert not r["efficace"] and not r["supportee"] and r["classe"] == "inadmissible" and r["motif"]
            if r["jours_sans_vivres"] or r["fermetures"]:
                assert not r["admissible"]
    y = next(r for r in S.compromis(json.dumps(nw.lire_fichier("NET-INCOMPATIBLE"), sort_keys=True, ensure_ascii=False),
                                    tuple(sorted(dict(mois=1, s=0.5, attente=True).items()))) if r["itineraire"] == "S → Y → T")
    assert y["classe"] == "inadmissible" and "sans vivres" in y["motif"]


def test_d16_plan_irrealisable_signale_dans_le_tableau():
    at = run_page(P16)
    at.radio(key="i2").set_value("incomplète (sans SUBJECT_TO saisonnier)").run()
    at.select_slider(key="m2").set_value(1).run()
    comp = _tableau(at, "scénario 1").set_index("indicateur")
    assert comp.loc["réalisable sous les vraies contraintes (rejeu)", "scénario 2"].startswith("NON")
    assert comp.loc["arrivée réelle (rejeu)", "scénario 2"] == "jour 8"
    assert comp.loc["arrivée", "scénario 2"] == "jour 4"


# ------------------------------------------------------------------------------------------ D-08
def test_d08_cible_du_clic():
    assert C.cible_du_clic([]) is None and C.cible_du_clic(None) is None
    assert C.cible_du_clic([{"customdata": "lieu:pleiades:1"}, {"customdata": "E12"}]) == ("episode", "E12")
    assert C.cible_du_clic([{"customdata": "lieu:pleiades:922695"}]) == ("lieu", "pleiades:922695")
    assert C.cible_du_clic([{"customdata": "troncon:DOC-GD-COTE:GD-c1"}]) == ("troncon", "DOC-GD-COTE:GD-c1")
    assert C.cible_du_clic([{"customdata": "zone:HK1"}]) == ("zone", "HK1")
    assert C.cible_du_clic([{"customdata": ["E07", "x"]}]) == ("episode", "E07")
    assert C.cible_du_clic([{"customdata": 3}, {"x": 1}]) is None


def test_d08_chaque_marqueur_cliquable_a_un_identifiant_de_fiche():
    at = run_page(P18)
    carte = next(json.loads(e.proto.spec) for e in at.get("plotly_chart") if e.proto.id.endswith("-carte_hist"))
    for t in carte["data"]:
        for cd in t.get("customdata") or []:
            assert C.cible_du_clic([{"customdata": cd}]) is not None, cd
    noms = {t.get("name", "") for t in carte["data"]}
    assert any(n.startswith("épisodes datés") for n in noms)


def test_d08_fiche_d_un_lieu_d_itineraire_signale_les_absences():
    at = run_page(P18)
    at.session_state["carto_focus"] = ("lieu", next(r["de_id"] for r in K.historique()[0]["itineraires"]))
    at.run()
    assert not at.exception
    corps = texts(at)
    assert "étape d'un itinéraire décrit" in corps and "Climat moderne" in corps


# ------------------------------------------------------------------------------------------ D-14, D-15
def test_d14_legende_des_arcs_fermes_visible():
    assert "dotted" in C.legende_html() and " dot " not in C.legende_html()


def test_d15_attente_annoncee_sur_le_reseau():
    t = K.trajectoires(json.dumps(nw.lire_fichier("NET-SAISON"), sort_keys=True, ensure_ascii=False),
                       K.params_tuple(1), "etiquetage", True)
    fig = C.fig_reseau(nw.lire_fichier("NET-SAISON"), t, None, ("duree", "deficit"))
    assert any(t_.name and t_.name.startswith("déficit minimal") and "attente 60 j en S" in t_.name for t_ in fig.data)
    assert any("attente 60 j" in (a.text or "") for a in fig.layout.annotations)


# ------------------------------------------------------------------------------------------ valeurs absentes
def test_valeurs_absentes_jamais_converties_en_zero():
    assert L.jours(None) == "—" and L.jours(float("nan")) == "—" and L.jours(0) == "0"
    assert L.tonnes(None) == "—" and L.tonnes(float("nan")) == "—"


# ------------------------------------------------------------------------------------------ D-01, D-04, D-05, D-09, D-10
def test_d01_accueil_et_conclusions_repondent_a_la_problematique():
    acc = texts(run_page(page("p01")))
    assert "Comment le couplage d'un graphe de connaissances Neo4j" in acc
    for etape in ("Neo4j", "Cypher", "Python", "Solveurs", "Tableau de bord", "Aide à la décision"):
        assert etape in acc
    assert "Parcours recommandé" in acc and "Parcours de soutenance" not in acc
    con = run_page(page("p11"))
    assert not con.exception
    corps = texts(con)
    assert "11 plans sur 72" in corps and "76/76" in corps and "jour 6 → jour 10" in corps
    assert "ni confirmée ni réfutée" in corps                         # contribution complémentaire, plus la réponse


def test_d10_conclusions_utilisent_la_matrice_v2():
    corps = texts(run_page(page("p11")))
    assert "sur 12 conditions, 1 documentée(s), 4 partiellement" in corps


def test_d04_navigation_complete_et_ordonnee():
    """Menu simplifié (2026-12-23) : un parcours principal numéroté, puis les annexes ; toutes les pages restent
    visibles (menu déplié) et chaque page du dossier figure au menu."""
    src = (ROOT / "dashboard" / "app.py").read_text(encoding="utf-8")
    assert "expanded=True" in src
    groupes = ["Parcours principal", "Annexes : méthode", "Annexes : études historiques"]
    pos = [src.index(f'"{g}"') for g in groupes]
    assert pos == sorted(pos)
    principal = ("p01_accueil.py", "p19_alexandre.py", "p18_cartographie.py", "p15_logistique_climat.py",
                 "p16_scenarios.py", "p04_graphe_neo4j.py", "p11_conclusions.py")
    rangs = [src.index(f) for f in principal]
    assert rangs == sorted(rangs) and rangs[-1] < src.index('"Annexes : méthode"')
    assert src.index('"Annexes : études historiques"') < src.index("p14_resistance.py")
    assert src.index('"Annexes : méthode"') < src.index("p20_validation_civile.py") < src.index('"Annexes : études historiques"')
    pages = list((ROOT / "dashboard" / "pages").glob("p*.py"))
    assert src.index('"Annexes : études historiques"') < src.index("p21_ordre_conquetes.py")
    assert len(pages) == 21 and all(f.name in src for f in pages)


def test_d05_modeles_m1_m2_m3_formules_et_resultats():
    at = run_page(page("p05"))
    assert not at.exception and len(at.latex) >= 8
    corps = texts(at)
    for m in ("M1", "M2", "M3", "étiquetage", "ε-contrainte", "Dual", "grand M"):
        assert m in corps or m in " ".join(t.label for t in at.tabs)
    assert "11 250 jour·km" in corps and "jour 10" in corps


@needs_neo4j
def test_d09_contenu_du_graphe_et_requete_vers_parametres():
    at = run_page(page("p04"))
    assert not at.exception
    corps = texts(at)
    for c_ in ("système de déplacement", "WeatherZone", "NetVehicle", "NetConstraint", "pas des règles juridiques"):
        assert c_ in corps
    for c_ in ("professeur", "du sujet"):              # pages destinées à l'utilisateur : aucune consigne de cours
        # (« Ship » retiré le 2026-12-23 : la correspondance maritime → terrestre est désormais affichée à dessein)
        assert c_ not in corps
    t = _tableau(at, "segment (NetLeg)")
    assert t is not None and set(t["segment (NetLeg)"]) == {"c1", "c2", "p1", "p2"}


def test_d09_hors_connexion_sous_graphe_lu_dans_le_fichier(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    try:
        at = run_page(page("p04"))
        assert not at.exception and at.error and not at.success
        assert "fichier JSON" in texts(at)
    finally:
        graph._client.clear()


# ------------------------------------------------------------------------------------------ hors connexion
@pytest.mark.parametrize("stem", ["p01", "p11", "p05", "p18"])
def test_pages_principales_hors_connexion(monkeypatch, stem):
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    try:
        at = run_page(page(stem))
        assert not at.exception, [e.value for e in at.exception]
    finally:
        graph._client.clear()
