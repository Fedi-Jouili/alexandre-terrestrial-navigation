"""Importe ou met à jour le graphe Neo4j du projet, sans doublon (MERGE) et sans rien effacer.

    docker compose up -d neo4j
    python tools/neo4j_import.py

Étapes : contraintes et index (neo4j/schema/constraints.cypher), graphe historique v1 corrigé
(src/graphs/neo4j_kg.py : lieux, événements, sources, auteurs, périodes, observations, connexions),
provenance DM2 (src/graphs/availability.py : passages, mentions vérifiées, segments narratifs, conditions de
testabilité), puis révision de la matrice (src/graphs/availability_v2.py : nouvelles sources et observations,
traditions, comparaisons, décisions, divisions, composantes et lacunes de chaque condition). Rapport :
neo4j/validation/import_report.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.graphs import availability as av  # noqa: E402
from src.graphs import availability_v2 as av2  # noqa: E402
from src.graphs import logistics_kg as lkg  # noqa: E402
from src.graphs import neo4j_kg as kg  # noqa: E402
from src.logistics import networks as nw  # noqa: E402
from src.graphs.neo4j_client import Neo4jUnavailable, connect  # noqa: E402

OUT = ROOT / "neo4j" / "validation"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        g = connect()
    except Neo4jUnavailable as e:
        print(f"ÉCHEC : {e}\nDémarrer la base : docker compose up -d neo4j")
        return 1
    with g:
        before = g.status()
        t0 = time.perf_counter()
        v1 = kg.import_all(g.driver)               # idempotent, sans effacement
        dm2 = av.import_neo4j(g.driver)            # idempotent, sans effacement
        rev = av2.import_neo4j(g.driver)           # idempotent, sans effacement
        logi = lkg.import_neo4j(g.driver)          # idempotent, sans effacement (mission logistique v3)
        reseaux = nw.import_neo4j(g.driver)        # réseaux expérimentaux abstraits (idempotent)
        seconds = time.perf_counter() - t0
        after = g.status()
        labels = g.df("MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY type").set_index("type").n.to_dict()
        rels = g.df("MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type").set_index("type").n.to_dict()
    report = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), neo4j=f"{after['version']} {after['edition']}",
                  avant=dict(noeuds=before["nodes"], relations=before["relationships"]),
                  apres=dict(noeuds=after["nodes"], relations=after["relationships"]),
                  lignes_envoyees_v1=v1, lignes_envoyees_dm2=dm2, lignes_envoyees_revision=rev,
                  lignes_envoyees_logistique=logi, reseaux_experimentaux=reseaux,
                  noeuds_par_type=labels, relations_par_type=rels,
                  secondes=round(seconds, 1))
    (OUT / "import_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False, default=int),
                                            encoding="utf-8")
    print(f"Import terminé en {seconds:.1f} s : {before['nodes']} → {after['nodes']} nœuds, "
          f"{before['relationships']} → {after['relationships']} relations.")
    j = {k: v1[k] for k in v1 if k.startswith(("connexions", "extremite", "paires", "observations_de_lieu"))}
    print("Journal (P2-15, P3-04) :", j)
    print("Rapport :", (OUT / "import_report.json").relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
