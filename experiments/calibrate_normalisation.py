"""Constantes de normalisation fixes r_cell (protocole DM2 v1.0, §4.4).

r_cell = médiane, sur les 30 instances PILOTE de la cellule (graines 900–929, disjointes des graines
confirmatoires), des étendues idéal–nadir (max - min) de P, D et C sur l'ensemble efficace.
Ces constantes sont calculées avant le gel du protocole et ne dépendent d'aucun résultat expérimental.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.e2_design import PILOT_SEEDS, cells, make_instance  # noqa: E402
from src.optimization import testability as T  # noqa: E402

out = {}
for cell in cells():
    rr = []
    for s in PILOT_SEEDS:
        ps = T.enumerate_paths_r2(make_instance(cell, s))
        F = ps.true_objectives()
        Fe = F[T.efficient_mask(F)]
        rr.append(Fe.max(0) - Fe.min(0))
    r = np.maximum(np.median(np.array(rr), axis=0), 1e-6)
    out[cell["key"]] = [round(float(v), 4) for v in r]
    print(cell["key"], out[cell["key"]], flush=True)
path = Path(__file__).resolve().parent / "normalisation_rcell.json"
path.write_text(json.dumps(dict(description=__doc__.strip(), pilot_seeds=PILOT_SEEDS, r_cell=out), indent=1,
                           ensure_ascii=False), encoding="utf-8")
print("écrit :", path)
