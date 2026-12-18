"""Tests d'intégration des scripts d'expérience v2 (graines PILOTE uniquement, jamais confirmatoires)."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import experiments.e2_design as E  # noqa: E402
from experiments import run_e1, run_e2  # noqa: E402

RCELL = json.loads((ROOT / "experiments" / "normalisation_rcell.json").read_text(encoding="utf-8"))["r_cell"]


@pytest.fixture(autouse=True)
def pilot_mode():
    E.PILOT_MODE = True
    yield
    E.PILOT_MODE = False


@pytest.mark.parametrize("key", ["geo_n8_d0.35_r0.5", "lay_q0.3_r0.0"])
def test_e2_instance_invariants(key):
    cell = next(c for c in E.cells() if c["key"] == key)
    row, gd = run_e2.process_instance(cell, 0, np.array(RCELL[key]))
    assert row["seed"] == 900                                   # graine pilote
    assert abs(row["ows_prob_sum"] - 1) < 1e-6
    assert row["I0_PE"]["bOWS"] == pytest.approx(1.0)           # O-WS choisit toujours un chemin efficace
    assert row["I0_PE"]["bEPS"] == pytest.approx(1.0)           # O-EPS aussi (départage lexicographique)
    assert row["I0_WS"]["bOWS"] == pytest.approx(1.0)
    assert row["soundness_violations"] == 0
    for sc, v in row["scenarios"].items():
        for k in ("aR1", "aR2", "bOWS", "bEPS", "bMY"):
            assert v["nec"][k] <= v["pos"][k] + 1e-12, (sc, k)  # nécessairement ⇒ possiblement
    assert row["I0_PE"]["aR1"] <= 1 and row["I0_WS"]["aR1"] <= row["I0_PE"]["aR1"] + 1e-12  # supporté ⇒ efficace


def test_e2_groups_contain_true_weights():
    cell = next(c for c in E.cells() if c["key"] == "geo_n8_d0.35_r0.5")
    r = np.array(RCELL[cell["key"]])
    data = {rep: run_e2.process_instance(cell, rep, r)[1] for rep in range(4)}
    run_e2.GROUP_DRAWS = 30
    rows = run_e2.process_groups(cell, data, r)
    assert {g["k"] for g in rows} == {2, 4}
    for g in rows:
        assert g["w_inside"] == pytest.approx(1.0)                # H-STAB : le vrai w est toujours compatible
        assert g["consistent_OWS"] == 1.0


def test_e1_instance_consistency():
    spec = run_e1.design(pilot=True)[0]
    row = run_e1.process(spec)
    for prob in ("OP-C", "OP-CD"):
        p = row[prob]
        assert p["milp"]["status"] == "Optimal"
        Pstar = p["milp"]["P"]
        assert Pstar >= row["sp_P"] - 1e-9                       # le plus court chemin est admissible
        runs = p["runs"]
        assert sum(r["method"] == "recuit" for r in runs) == 10
        for r in runs:
            assert r["P"] <= Pstar + 1e-6 or not r["feasible"]     # aucune heuristique ne dépasse l'optimum prouvé
            assert r["success"] == (r["feasible"] and r["P"] >= Pstar - 1e-6 * max(1, Pstar))
    assert row["OP-CD"]["sp_feasible"]
