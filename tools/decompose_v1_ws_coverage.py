"""Décomposition de la couverture v1 de la somme pondérée (protocole DM2 v1.0, §15) : théorie contre grille.

Sur les 15 fronts exacts de la v1 (archive : results/archive_v1/results/front_points_raw.csv), on calcule la part
des points efficaces qui sont SUPPORTÉS (optimaux pour au moins une pondération strictement positive). Aucune
somme pondérée, quelle que soit la finesse de la grille, ne peut trouver un point non supporté : cette part est
la couverture maximale théorique. Le reste de l'écart vient de la grille de 11 poids.
Le caractère supporté ne dépend pas de l'échelle des critères (changement d'échelle positif par critère).

Couverture v1 = (part supportée) × (part des supportés trouvés par la grille).
Sortie : results/v2/fronts_v1_decomposition.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.optimization import testability as T  # noqa: E402

A = ROOT / "results" / "archive_v1" / "results"


def main():
    pts = pd.read_csv(A / "front_points_raw.csv")
    q = pd.read_csv(A / "front_quality_raw.csv")
    exact_name = next(m for m in pts.method.unique() if "exacte" in m)
    ws_name = next(m for m in pts.method.unique() if m.startswith("Somme") and "PLNE" in m)
    rows = []
    for (n, seed), g in pts.groupby(["n", "seed"]):
        F = g[g.method == exact_name][["P", "D", "C"]].to_numpy(float)
        assert T.efficient_mask(F).all()
        G = T.gains(F, [1.0, 1.0, 1.0])
        sup = np.array([T.is_supported(np.delete(G, k, axis=0), G[k]) for k in range(len(G))])
        found = g[g.method == ws_name][["P", "D", "C"]].to_numpy(float)
        found_sup = sum(any(np.allclose(f, F[k], atol=1e-6) for f in found) for k in np.flatnonzero(sup))
        found_any = sum(any(np.allclose(f, x, atol=1e-6) for x in F) for f in found)
        rows.append(dict(n=n, seed=seed, front=len(F), supportes=int(sup.sum()), trouves_somme_ponderee=found_any,
                         trouves_parmi_supportes=int(found_sup)))
    d = pd.DataFrame(rows)
    tot = d[["front", "supportes", "trouves_somme_ponderee", "trouves_parmi_supportes"]].sum()
    d.to_csv(ROOT / "results" / "v2" / "fronts_v1_decomposition.csv", index=False)
    print(d.to_string())
    print(f"couverture v1 (points poolés) : {tot.trouves_somme_ponderee / tot.front:.3f}")
    print(f"part supportée (borne théorique) : {tot.supportes / tot.front:.3f}")
    print(f"part des supportés trouvés par la grille : {tot.trouves_parmi_supportes / tot.supportes:.3f}")
    v1 = q[q.method == ws_name].coverage.mean()
    print(f"couverture v1 publiée (moyenne par instance) : {v1:.3f} ; "
          f"part supportée moyenne par instance : {(d.supportes / d.front).mean():.3f}")


if __name__ == "__main__":
    main()
