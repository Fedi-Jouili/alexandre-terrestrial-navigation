"""Dossier documentaire du poster : chiffres = recalcul, ressources présentes, archive intègre, aucun secret."""
from __future__ import annotations

import csv
import re
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "Poster_Package_Definitive"
pytestmark = pytest.mark.skipif(not PKG.exists(), reason="dossier non construit (tools/build_poster_package_definitive.py)")


def test_chiffres_du_dossier_egaux_au_recalcul():
    from src.evaluation import final_numbers
    vals = final_numbers.values()
    with (PKG / "key_numbers.csv").open(encoding="utf-8") as f:
        rows = {r["cle"]: r["valeur"] for r in csv.DictReader(f)}
    assert set(rows) == set(vals)
    for k, v in vals.items():
        assert rows[k] == ("" if v is None else str(v)), k


def test_ressources_referencees_presentes_et_archive_integre():
    for md in PKG.glob("*.md"):
        for ref in re.findall(r"`((?:figures|tables|formulations|references|assets)/[^`]+)`", md.read_text(encoding="utf-8")):
            assert (PKG / ref).exists(), (md.name, ref)
    with zipfile.ZipFile(ROOT / "Poster_Package_Definitive.zip") as z:
        assert z.testzip() is None
        assert "Poster_Package_Definitive/POSTER_MASTER_BRIEF.md" in z.namelist()


def test_identite_problematique_et_absences():
    brief = (PKG / "POSTER_MASTER_BRIEF.md").read_text(encoding="utf-8")
    assert "Fedi Jouili" in brief and "groupe A" in brief and "ESSAI" in brief and "Université de Carthage" in brief
    assert "Comment le couplage d'un graphe de connaissances Neo4j" in brief
    for p in PKG.rglob("*.md"):
        t = p.read_text(encoding="utf-8")
        assert not re.search(r"NEO4J_PASSWORD\s*=", t)
        assert "atteint tout le front" not in t or p.name == "14_Information_Verification.md"
