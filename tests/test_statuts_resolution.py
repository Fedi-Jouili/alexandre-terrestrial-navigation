"""Statuts de résolution (correctif D-03 de l'évaluation) : une limite de temps n'est jamais une infaisabilité.

    .venv\\Scripts\\python -m pytest tests/test_statuts_resolution.py -q
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.logistics import model as lm, networks as nw, resolution, statuts as S  # noqa: E402
from src.maps import carto  # noqa: E402


def _net(nid, mois=1):
    d = nw.lire_fichier(nid)
    net, b = nw.vers_modele(d)
    return d, net, b, nw.scenario_defaut(d, mois=mois)


@pytest.mark.parametrize("faisable,statut,attendu", [
    (True, "optimal", S.OPTIMAL), (True, "", S.OPTIMAL), (True, "faisable", S.FAISABLE),
    (False, "infaisable", S.INFAISABLE), (False, "limite de temps", S.LIMITE), (False, "interrompu", S.INTERROMPU),
    (False, "erreur : RuntimeError", S.ERREUR), (False, "", S.INDETERMINE), (False, "autre chose", S.INDETERMINE)])
def test_statut_de_chaque_cas(faisable, statut, attendu):
    assert S.statut_de(lm.Solution("x", faisable, statut=statut)) == attendu
    assert S.statut_de(dict(faisable=faisable, statut=statut)) == attendu


def test_seule_l_infaisabilite_est_une_preuve_d_infaisabilite():
    assert S.statut_de(None) == S.INDETERMINE
    prouve = {c for c in S.STATUTS if S.infaisabilite_prouvee(c)}
    assert prouve == {S.INFAISABLE}
    assert {c for c in S.STATUTS if S.a_une_solution(c)} == {S.OPTIMAL, S.FAISABLE}
    assert not S.info(S.FAISABLE).preuve_optimalite and S.info(S.OPTIMAL).preuve_optimalite
    assert "PAS une preuve d'infaisabilité" in S.info(S.LIMITE).explication


def test_plne_par_defaut_inchangee_pour_les_protocoles_geles():
    """Sans `detail`, la PLNE garde son comportement d'origine (protocoles A/B/C et banc d'essai)."""
    _, net, b, sc = _net("NET-SAISON")
    s = lm.plne(net, sc, b)
    assert s.faisable and s.statut == "optimal" and (s.arrivee, s.deficit) == (10, 2)
    _, net, b, sc = _net("NET-G20-1")
    s = lm.plne(net, sc, b, limite_s=1)
    assert not s.faisable and s.statut == "limite de temps"


def test_plne_detaillee_a_la_limite_de_temps_n_est_jamais_infaisable():
    _, net, b, sc = _net("NET-G20-1")
    ref = lm.etiquetage(net, sc, b)
    assert ref.faisable and (ref.arrivee, ref.deficit) == (76, 19)          # solution exacte connue (audit)
    s, code = resolution.plne(net, sc, b, limite_s=1)
    assert code in (S.LIMITE, S.FAISABLE) and code != S.INFAISABLE
    if code == S.FAISABLE:                                                  # solution trouvée mais non prouvée
        assert s.arrivee >= ref.arrivee


def test_plne_detaillee_conclut_sur_les_petits_reseaux():
    _, net, b, sc = _net("NET-INCOMPATIBLE")
    s, code = resolution.plne(net, sc, b, limite_s=20)
    assert code == S.INFAISABLE
    c = resolution.controle_plne(net, sc, b, 20)
    assert c["statut"] == S.INFAISABLE and c["reference"]["statut"] == S.INFAISABLE and c["accord"] is True
    _, net, b, sc = _net("NET-SAISON")
    c = resolution.controle_plne(net, sc, b, 20)
    assert c["statut"] == S.OPTIMAL and (c["arrivee"], c["deficit"]) == (10, 2) and c["accord"] is True


def test_erreur_et_interruption_du_solveur(monkeypatch):
    _, net, b, sc = _net("NET-SAISON")

    def erreur(*a, **k):
        raise RuntimeError("panne simulée du solveur")

    def interruption(*a, **k):
        raise KeyboardInterrupt

    monkeypatch.setattr(lm, "plne", erreur)
    assert resolution.plne(net, sc, b, 5)[1] == S.ERREUR
    c = resolution.controle_plne(net, sc, b, 5)
    assert c["statut"] == S.ERREUR and c["accord"] is None and c["reference"]["statut"] == S.OPTIMAL
    monkeypatch.setattr(lm, "plne", interruption)
    assert resolution.plne(net, sc, b, 5)[1] == S.INTERROMPU


def test_accord_seulement_quand_les_deux_methodes_concluent():
    a = lm.Solution("a", True, 6, 2)
    assert resolution.accord(a, S.OPTIMAL, lm.Solution("b", True, 6, 2), S.OPTIMAL) is True
    assert resolution.accord(a, S.OPTIMAL, lm.Solution("b", True, 7, 1), S.OPTIMAL) is False
    assert resolution.accord(a, S.FAISABLE, a, S.OPTIMAL) is None
    assert resolution.accord(lm.Solution("a", False), S.LIMITE, a, S.OPTIMAL) is None


def test_trajectoires_limite_de_temps_sans_diagnostic_et_avec_solution_validee():
    """La page Cartographie : PLNE non conclue → statut affiché, solution exacte de l'étiquetage, aucune « cause »."""
    t = carto.trajectoires(nw.lire_fichier("NET-G20-1"), dict(mois=1), "plne", limite_s=1)
    assert t["plne"]["statut"] in (S.LIMITE, S.FAISABLE)
    assert t["statut"] == S.OPTIMAL and t["duree_min"]["arrivee"] == 76 and "diagnostic" not in t
    assert "n'a pas conclu" in t["solution_par"] or t["plne"]["statut"] == S.OPTIMAL


def test_trajectoires_infaisabilite_demontree_avec_causes():
    t = carto.trajectoires(nw.lire_fichier("NET-INCOMPATIBLE"), dict(mois=1))
    assert t["statut"] == S.INFAISABLE and not t["duree_min"]["faisable"]
    causes = " ".join(c for x in t["diagnostic"] for c in x["causes"])
    assert "fermé" in causes and "autonomie en vivres" in causes


def test_trajectoires_erreur_sans_diagnostic(monkeypatch):
    monkeypatch.setattr(resolution, "etiquetage", lambda *a, **k: (lm.Solution("étiquetage", False, statut="erreur : X"), S.ERREUR))
    t = carto.trajectoires(nw.lire_fichier("NET-INCOMPATIBLE"), dict(mois=1))
    assert t["statut"] == S.ERREUR and "diagnostic" not in t


def test_attente_rendue_visible_dans_les_indicateurs():
    t = carto.trajectoires(nw.lire_fichier("NET-SAISON"), dict(mois=1))
    assert t["deficit_min"]["arrivee"] == 68 and t["deficit_min"]["attentes"] == [("S", 60)]
    assert t["duree_min"]["attentes"] == []
