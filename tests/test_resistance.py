"""Tests du classement de résistance (protocole v3, section A)."""
import hashlib
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.decision import resistance as R

ROOT = Path(__file__).resolve().parents[1]


def test_section_A_du_protocole_inchangee():
    t = (ROOT / "experiments" / "PROTOCOL_v3_logistique_resistance.md").read_text(encoding="utf-8")
    sec = t[t.index("## A."):]
    m = re.search(r"\n+---\s*\n+## [B-Z]\.", sec)        # la section A s'arrête au séparateur de la section B
    sec = sec[:m.start()] + "\n" if m else sec
    recorded = [l.split()[-1] for l in (ROOT / "experiments" / "PROTOCOL_v3_SHA256.txt").read_text(encoding="utf-8")
                .splitlines() if "section A seule" in l]
    assert recorded and hashlib.sha256(sec.encode("utf-8")).hexdigest() == recorded[0]


@pytest.fixture(scope="module")
def data():
    obs, dfn, ev = R.load()
    return obs, dfn


def test_bornes_inconnues_non_imputees(data):
    obs, dfn = data
    iv = R.intervals(obs, dfn, "enveloppe").set_index(["episode", "critere"])
    assert pd.isna(iv.loc[("E12", "R3"), "bas"])            # « moins de 300 » (Quinte-Curce) : borne basse inconnue
    assert not iv.loc[("E04", "R2"), "documente"]            # effectifs de Milet non documentés, jamais zéro
    assert iv.loc[("E02", "R1"), "bas"] == 1.0               # règle de codage déclarée (bataille d'un jour)


def test_seuil_non_classable(data):
    obs, dfn = data
    cls = R.classable(R.intervals(obs, dfn, "enveloppe"), R.CRITERES)
    assert not cls["E04"] and not cls["E15"] and not cls["E19"] and cls["E08"]


def test_smaa_acceptabilites_et_reproductibilite(data):
    obs, dfn = data
    iv = R.intervals(obs, dfn, "enveloppe")
    cls = R.classable(iv, R.CRITERES)
    norm = R.normalized(iv, R.CRITERES, cls)
    eps, ranks, score, acc = R.smaa(norm, R.CRITERES, cls, n=4000)
    assert np.allclose(acc.sum(axis=0), 1) and np.allclose(acc.sum(axis=1), 1)
    _, ranks2, _, _ = R.smaa(norm, R.CRITERES, cls, n=4000)
    assert (ranks == ranks2).all()


def test_dominance_ordre_partiel(data):
    obs, dfn = data
    iv = R.intervals(obs, dfn, "enveloppe")
    cls = R.classable(iv, R.CRITERES)
    norm = R.normalized(iv, R.CRITERES, cls)
    pairs = {(a, b) for a, b, _ in R.necessary_dominance(norm, R.CRITERES, cls)}
    assert not any((b, a) in pairs for a, b in pairs)                     # antisymétrie
    for a, b in pairs:
        for c, d in pairs:
            if b == c:
                assert (a, d) in pairs                                     # transitivité


def test_smaa_force_brute_cas_evident():
    """Un épisode meilleur partout (valeurs ponctuelles) est 1er dans tous les tirages, le pire dernier."""
    cls = {e: e in ("E02", "E05", "E07") for e in R.EPISODES}
    norm = {}
    for e, v in (("E02", 1.0), ("E05", 0.5), ("E07", 0.0)):
        for c in R.CRITERES:
            norm[(e, c)] = (v, v, True)
    eps, ranks, score, acc = R.smaa(norm, R.CRITERES, cls, n=2000)
    assert acc[eps.index("E02"), 0] == 1.0 and acc[eps.index("E07"), 2] == 1.0
    assert {(a, b) for a, b, _ in R.necessary_dominance(norm, R.CRITERES, cls)} == {
        ("E02", "E05"), ("E02", "E07"), ("E05", "E07")}


def test_sorties_coherentes():
    s = pd.read_csv(ROOT / "Data" / "processed" / "resistance_smaa.csv")
    D = pd.read_csv(ROOT / "Data" / "processed" / "resistance_D.csv")
    assert ((D.D_bas >= 0) & (D.D_haut <= 1) & (D.D_bas <= D.D_haut)).all()
    assert set(D[~D.classable].episode) == {"E04", "E15", "E19"}
    m = s[(s.scenario == "enveloppe") & (s.variante == "principale")]
    assert (m.rang_p05 <= m.rang_moyen).all() and (m.rang_moyen <= m.rang_p95).all()


def test_sections_B_a_G_du_protocole_inchangees():
    t = (ROOT / "experiments" / "PROTOCOL_v3_logistique_resistance.md").read_text(encoding="utf-8")
    recorded = [l.split()[-1] for l in (ROOT / "experiments" / "PROTOCOL_v3_SHA256.txt").read_text(encoding="utf-8")
                .splitlines() if "sections B à G" in l]
    assert recorded and hashlib.sha256(t[t.index("## B."):].encode("utf-8")).hexdigest() == recorded[0]
