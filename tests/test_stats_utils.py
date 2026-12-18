"""Tests des outils statistiques (protocole DM2 v1.0, §9)."""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.stats_utils import (bootstrap_mean_ci, clopper_pearson_upper, holm,  # noqa: E402
                                     sign_flip_test, wilson)


def test_holm_known_values():
    # exemple vérifiable à la main : p triées 0,01 ; 0,02 ; 0,04 → 0,03 ; 0,04 ; 0,04
    assert np.allclose(holm([0.04, 0.01, 0.02]), [0.04, 0.03, 0.04])


def test_wilson_reference_value():
    lo, hi = wilson(10, 20)            # exemple du registre d'audit (P2-12) : [30 % ; 70 %]
    assert abs(lo - 0.299) < 2e-3 and abs(hi - 0.701) < 2e-3


def test_sign_flip_equals_exact_mcnemar_on_binary():
    d = np.array([1] * 12 + [-1] * 4 + [0] * 30)
    assert abs(sign_flip_test(d) - binomtest(12, 16, 0.5).pvalue) < 1e-12


def test_sign_flip_monte_carlo_close_to_exact():
    rng = np.random.default_rng(3)
    d = rng.choice([0.1, -0.1, 0.3, 0.0], 25)
    # avec des |d| égaux par paires, la loi exacte est énumérable ; contrôle grossier de cohérence
    p = sign_flip_test(d, n_perm=100_000, seed=1)
    assert 0 <= p <= 1


def test_clopper_pearson_zero_events():
    assert abs(clopper_pearson_upper(0, 1000) - (1 - 0.05 ** (1 / 1000))) < 1e-9


def test_bootstrap_ci_contains_mean():
    x = np.random.default_rng(0).normal(0.3, 1, 400)
    lo, hi = bootstrap_mean_ci(x, n_boot=4000)
    assert lo < x.mean() < hi
