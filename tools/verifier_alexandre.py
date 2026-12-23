"""Équivalence du solveur vectorisé des tronçons d'Alexandre avec la programmation dynamique de référence.

    python tools/verifier_alexandre.py      # environ 7 minutes ; Neo4j doit être en service

Pour chaque tronçon, chaque mois de départ, chaque règle de neige (ralentissement ; fermeture stricte) et chaque
solution ((a) ; (b) quand des étapes sont documentées), compare src.retro.alexandre.front_couches avec
src.geonet.bicritere.front_pd appliqué au réseau par couches : mêmes points (T, E), mêmes itinéraires, mêmes jours de
départ, mêmes attentes. Les réseaux sont lus dans Neo4j (src.graphs.alexandre.charger). Journal :
results/alexandre/evidence/equivalence_front_couches_<date>.log (dernière ligne : bilan JSON).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.geonet import bicritere as B, modele as M  # noqa: E402
from src.graphs import alexandre as GA  # noqa: E402
from src.graphs.neo4j_client import connect  # noqa: E402
from src.retro import alexandre as A  # noqa: E402


def main() -> int:
    bilan = dict(cas=0, identiques=0, differents=[], t_ref=0.0, t_vec=0.0)
    out = ROOT / "results" / "alexandre" / "evidence" / f"equivalence_front_couches_{time.strftime('%Y%m%d')}.log"
    out.parent.mkdir(parents=True, exist_ok=True)
    with connect() as g, out.open("w", encoding="utf-8") as log:
        for code in A.TRONCONS:
            t, steps = GA.charger(g, code)
            for ferm in (False, True):
                for mois in range(1, 13):
                    net, frac = GA.reseau(t, steps, A.RYTHME_REFERENCE, mois, fermetures=ferm)
                    sc = M.scenario(mois, horizon=t["horizon"], s=t["s"], attente=True)
                    for etapes in ([None, t["etapes"]] if t["etapes"] else [None]):
                        n, f = A.par_couches(net, frac, etapes) if etapes else (net, frac)
                        t0 = time.perf_counter()
                        ref = B.front_pd(n, sc, A.BESOINS, f)["points"]
                        t1 = time.perf_counter()
                        vec = A.front_couches(net, frac, sc, etapes)
                        t2 = time.perf_counter()
                        for p in ref:
                            p["arcs"] = [x.split("#")[0] for x in p["arcs"]]
                        bilan["cas"] += 1
                        bilan["t_ref"] += t1 - t0
                        bilan["t_vec"] += t2 - t1
                        ok = vec == ref
                        bilan["identiques"] += ok
                        if not ok:
                            bilan["differents"].append((code, mois, ferm, bool(etapes)))
                        print(code, mois, "ferm" if ferm else "neige", "b" if etapes else "a", "OK" if ok else "DIFF",
                              f"ref {t1 - t0:.1f}s vec {t2 - t1:.2f}s", file=log, flush=True)
        print(json.dumps(bilan, ensure_ascii=False), file=log)
    print(json.dumps(bilan, ensure_ascii=False))
    return 0 if bilan["identiques"] == bilan["cas"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
