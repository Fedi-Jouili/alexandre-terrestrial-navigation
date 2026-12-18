"""Outils statistiques communs (protocole DM2 v1.0, §9) : intervalles, tests appariés, Holm."""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import beta as beta_dist
from scipy.stats import binomtest, norm


def wilson(k: int, n: int, conf: float = 0.95):
    """Intervalle de Wilson (1927) pour une proportion."""
    if n == 0:
        return (float("nan"), float("nan"))
    z = norm.ppf(1 - (1 - conf) / 2)
    p = k / n
    den = 1 + z ** 2 / n
    c = (p + z ** 2 / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def clopper_pearson_upper(k: int, n: int, conf: float = 0.95) -> float:
    """Borne supérieure unilatérale de Clopper–Pearson (1934)."""
    if k >= n:
        return 1.0
    return float(beta_dist.ppf(conf, k + 1, n - k))


def bootstrap_mean_ci(x, n_boot: int = 10_000, conf: float = 0.95, seed: int = 0):
    """IC percentile de la moyenne ; rééchantillonnage des unités (instances)."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), (n_boot, len(x)))].mean(1)
    a = (1 - conf) / 2
    return (float(np.quantile(m, a)), float(np.quantile(m, 1 - a)))


def bootstrap_median_ci(x, n_boot: int = 10_000, conf: float = 0.95, seed: int = 0):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    m = np.median(x[rng.integers(0, len(x), (n_boot, len(x)))], axis=1)
    a = (1 - conf) / 2
    return (float(np.quantile(m, a)), float(np.quantile(m, 1 - a)))


def sign_flip_test(d, n_perm: int = 200_000, seed: int = 0) -> float:
    """Test de permutation apparié par signes (Pitman, 1937), bilatéral, statistique = somme des différences.

    Si toutes les différences valent -1, 0 ou +1, il coïncide avec le test exact de McNemar (1947) : calcul exact
    par la loi binomiale. Sinon, approximation de Monte-Carlo (p avec correction +1).
    """
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    nz = d[np.abs(d) > 1e-12]
    if len(nz) == 0:
        return 1.0
    if np.all(np.isin(nz, (-1.0, 1.0))):
        b = int((nz > 0).sum())
        return float(binomtest(b, len(nz), 0.5).pvalue)
    rng = np.random.default_rng(seed)
    obs = abs(nz.sum())
    cnt = 0
    for start in range(0, n_perm, 20_000):
        m = min(20_000, n_perm - start)
        s = rng.choice((-1.0, 1.0), size=(m, len(nz)))
        cnt += int((np.abs(s @ nz) >= obs - 1e-12).sum())
    return (cnt + 1) / (n_perm + 1)


def holm(pvals):
    """p-valeurs ajustées de Holm (1979), dans l'ordre d'entrée."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj.tolist()
