"""Construit la matrice de disponibilité (DM2, Q4) et l'importe dans Neo4j si le serveur répond.

Import NON destructif (MERGE, aucune suppression). Identifiants lus dans les variables d'environnement (.env).
Le résultat de l'import et des requêtes de provenance est écrit dans Data/processed/availability_neo4j_check.json ;
si Neo4j est indisponible, l'échec y est consigné (aucune donnée n'est perdue : les CSV restent la source).
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.graphs.availability import PROVENANCE_QUERIES, build_files, import_neo4j  # noqa: E402

cov, evcov, mat = build_files()
report = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), matrice=mat[["code", "statut"]].to_dict("records"))
try:
    from src.graphs.neo4j_kg import driver, q
    drv = driver()
    drv.verify_connectivity()
    report["import"] = import_neo4j(drv)
    report["requetes"] = {k: q(drv, c).to_dict("records") for k, c in PROVENANCE_QUERIES.items()}
    report["statut_neo4j"] = "importé"
    drv.close()
except Exception as e:  # noqa: BLE001 — blocage documenté, pas masqué
    report["statut_neo4j"] = f"indisponible : {type(e).__name__}: {str(e)[:300]}"
(ROOT / "Data" / "processed" / "availability_neo4j_check.json").write_text(
    json.dumps(report, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(report["statut_neo4j"])
