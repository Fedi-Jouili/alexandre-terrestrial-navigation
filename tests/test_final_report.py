"""Rapport final : chiffres recalculés ET contenu (problématique, modèles, couplage, limites, absences requises)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "reports" / "final" / "rapport_final.tex"
PDF = ROOT / "reports" / "final" / "rapport_final.pdf"
PROB = ("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
        "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin "
        "d'éclairer la prise de décision ?")
pytestmark = pytest.mark.skipif(not TEX.exists(), reason="rapport final non construit (tools/build_final_report.py)")


def _pdf_text():
    from pypdf import PdfReader
    return " ".join((p.extract_text() or "") for p in PdfReader(str(PDF)).pages)


def test_chiffres_du_rapport_a_jour():
    from src.evaluation import final_numbers
    stored = json.loads((ROOT / "results/final/key_numbers_final.json").read_text(encoding="utf-8"))
    assert {k: v["valeur"] for k, v in stored.items()} == final_numbers.values(), "relancer tools/build_final_report.py"
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from build_final_report import fill
    tpl = (ROOT / "reports/final/rapport_final_template.tex").read_text(encoding="utf-8")
    assert fill(tpl, final_numbers.compute()) == TEX.read_text(encoding="utf-8")


def test_pdf_compile_et_plus_recent_que_la_source():
    assert PDF.exists() and PDF.stat().st_mtime >= TEX.stat().st_mtime - 1
    log = (ROOT / "reports/final/rapport_final.log").read_text(encoding="utf-8", errors="replace")
    assert not re.search(r"^! ", log, flags=re.M), "erreur LaTeX"
    assert "undefined" not in log.lower() or "Citation" not in log


def test_contenu_scientifique_present():
    t = TEX.read_text(encoding="utf-8")
    assert PROB in t
    for mot in ("Fedi Jouili", "groupe A", "ESSAI", "Université de Carthage", "Neo4j", "Cypher", "DEPARTS\\_FROM",
                "ARRIVES\\_AT", "CROSSES", "SUBJECT\\_TO", "APPLIES\\_TO", "Programmation dynamique", "PLNE",
                "dual", "grand M", "Pareto", "A/B/C", "Mise à jour dynamique", "Tableau de bord", "Limites",
                "non testable", "réseaux abstraits", "climat", "Conclusion générale"):
        assert mot in t, mot


def test_pdf_lisible_et_coherent():
    txt = _pdf_text()
    assert "Neo4j" in txt and "Fedi Jouili" in txt and "Pareto" in txt
    assert len(txt) > 20000


@pytest.mark.parametrize("interdit", ["atteint tout le front", "incertitude réaliste", "encadr", "DM1", "DM2",
                                      " V1 ", " V2 ", " V3 ", "(v2)", "(v3)", "A7", "conquérant optimal"])
def test_affirmations_et_appellations_retirees(interdit):
    t = TEX.read_text(encoding="utf-8")
    assert interdit.lower() not in t.lower(), interdit


def test_affirmations_en_prose_gardees_par_les_donnees():
    """Les phrases du rapport qui ne sont pas des marqueurs <<cle>> restent vraies : sinon ce test échoue."""
    S = json.loads((ROOT / "results/final/summary.json").read_text(encoding="utf-8"))
    A, Bc = S["abc"], S["banc"]
    # « aucun désaccord » entre étiquetage et PLNE (A/B/C) ; les non conclus ne sont pas comptés
    assert A["etiquetage_different_plne"] == 0
    assert A["etiquetage_egal_plne"] == A["plne_conclus"] == A["plne_optimal"] + A["plne_infaisable_prouve"]
    assert A["plne_conclus"] + A["plne_limite_atteinte"] == A["cas"]
    # « hors NET-INCOMPATIBLE : irréalisables en janvier seulement » ; fermeture permanente : un plan par mois
    hp = A["A_irrealisables_hors_fermeture_permanente_par_mois"]
    assert hp["1"] > 0 and hp["4"] == hp["7"] == hp["10"] == 0
    assert all(r["dont_fermeture_permanente"] == 1 for r in A["A_irrealisables_par_mois"])
    assert {r["reseau"] for r in A["A_irrealisables_par_reseau"] if r["irrealisables"] == r["cas"]} == {"NET-INCOMPATIBLE"}
    # banc : « aucune méthode ne contredit l'étiquetage » ; « seul un cas » non confirmé
    assert Bc["accord_etiq_plne"] == Bc["plne_resolus"]
    assert Bc["accord_etiq_exhaustif"] == Bc["exhaustif_execute"]
    assert Bc["non_verifies"] == 1
    # « la médiane de la PLNE est la plus forte pour 10 nœuds » (pas de croissance avec la taille)
    pt = Bc["par_taille"]
    assert max(pt, key=lambda r: r["ms_plne_med"])["n"] == 10
    # « le temps du grand M n'a pas été chronométré séparément »
    import pandas as pd
    assert not any("grand" in c and c.startswith("ms") for c in pd.read_csv(ROOT / "results/final/banc_depots.csv").columns)
    # vérification complémentaire : hors protocole, sans désaccord
    C = json.loads((ROOT / "results/final/complement_non_conclus_summary.json").read_text(encoding="utf-8"))
    assert C["desaccords"] == 0 and C["cas"] == A["plne_limite_atteinte"] + Bc["non_verifies"]
    assert "hors protocole" in C["statut"]
