"""Sauvegarde de la base Neo4j du projet (outil officiel neo4j-admin) et test de restauration.

    python tools/neo4j_backup.py              # sauvegarde : neo4j/backups/dump_<date>/neo4j.dump (+ .sha256)
    python tools/neo4j_backup.py --verifier   # sauvegarde, puis restauration dans une instance temporaire isolée

En édition Community, `neo4j-admin database dump` exige que le serveur soit arrêté : l'outil arrête le service
`neo4j` de compose.yaml, écrit le dump avec la même image, puis redémarre le service et attend qu'il soit sain
(interruption d'environ une minute ; le dashboard affiche « Neo4j indisponible » pendant ce temps).

Avec --verifier, le dump est rechargé (`neo4j-admin database load`) dans un volume temporaire, une instance
temporaire SANS port publié démarre avec un mot de passe aléatoire jamais écrit, et ses comptes de nœuds et de
relations sont comparés à ceux de la base en service. Le conteneur et le volume temporaires, créés par l'outil,
sont ensuite supprimés. Rapport : neo4j/validation/restore_test.json. Aucun volume existant n'est modifié.
"""
from __future__ import annotations

import hashlib
import json
import secrets
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

IMAGE = "neo4j:5.26.35-community"
VOLUME = "ro_alexandre_neo4j_data"
CONTAINER = "ro-alexandre-neo4j"
TMP_VOLUME, TMP_CONTAINER = "ro_alexandre_restore_test", "ro-restore-test"


def docker(*args: str, check: bool = True, quiet: bool = False) -> subprocess.CompletedProcess:
    r = subprocess.run(["docker", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"docker {' '.join(args[:3])}… : {(r.stderr or r.stdout).strip()[-400:]}")
    if not quiet and r.stdout.strip():
        print(r.stdout.strip().splitlines()[-1])
    return r


def wait_healthy(name: str, seconds: int = 180) -> None:
    t0 = time.time()
    while time.time() - t0 < seconds:
        r = docker("inspect", "-f", "{{.State.Health.Status}}", name, check=False, quiet=True)
        if r.stdout.strip() == "healthy":
            return
        time.sleep(2)
    raise RuntimeError(f"{name} n'est pas redevenu sain en {seconds} s")


def counts_live() -> tuple[int, int]:
    from src.graphs.neo4j_client import connect
    with connect() as g:
        return g.scalar("MATCH (n) RETURN count(n)"), g.scalar("MATCH ()-[r]->() RETURN count(r)")


def dump() -> Path:
    stamp = time.strftime("%Y%m%dT%H%M%S")
    out = ROOT / "neo4j" / "backups" / f"dump_{stamp}"
    out.mkdir(parents=True, exist_ok=True)
    print("Arrêt du service neo4j…")
    docker("compose", "stop", "neo4j")
    try:
        docker("run", "--rm", "-v", f"{VOLUME}:/data", "-v", f"{out}:/backups", IMAGE,
               "neo4j-admin", "database", "dump", "neo4j", "--to-path=/backups")
    finally:
        print("Redémarrage du service neo4j…")
        docker("compose", "start", "neo4j")
        wait_healthy(CONTAINER)
    f = out / "neo4j.dump"
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    (out / "neo4j.dump.sha256").write_text(f"{digest}  neo4j.dump\n", encoding="utf-8")
    print(f"Sauvegarde : {f.relative_to(ROOT).as_posix()} ({f.stat().st_size / 1e6:.1f} Mo, sha256 {digest[:16]}…)")
    return f


def verify(f: Path) -> dict:
    live = counts_live()
    password = secrets.token_hex(12)          # instance temporaire seulement ; jamais écrit sur disque
    docker("volume", "create", TMP_VOLUME, quiet=True)
    try:
        docker("run", "--rm", "-v", f"{TMP_VOLUME}:/data", "-v", f"{f.parent}:/backups:ro", IMAGE,
               "neo4j-admin", "database", "load", "neo4j", "--from-path=/backups", "--overwrite-destination=true")
        docker("run", "-d", "--name", TMP_CONTAINER, "-v", f"{TMP_VOLUME}:/data", "-e", f"NEO4J_AUTH=neo4j/{password}",
               IMAGE, quiet=True)
        q = "MATCH (n) WITH count(n) AS n MATCH ()-[r]->() RETURN n, count(r) AS m"
        for _ in range(90):
            r = docker("exec", TMP_CONTAINER, "cypher-shell", "-u", "neo4j", "-p", password, "--format", "plain", q,
                       check=False, quiet=True)
            if r.returncode == 0:
                break
            time.sleep(2)
        else:
            raise RuntimeError("l'instance restaurée ne répond pas")
        restored = tuple(int(x) for x in r.stdout.strip().splitlines()[-1].split(","))
    finally:
        docker("rm", "-f", TMP_CONTAINER, check=False, quiet=True)
        docker("volume", "rm", TMP_VOLUME, check=False, quiet=True)
    report = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), sauvegarde=f.relative_to(ROOT).as_posix(),
                  methode=f"neo4j-admin database dump/load, image {IMAGE}, serveur arrêté pendant le dump",
                  taille_octets=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                  comptes_restaures=dict(noeuds=restored[0], relations=restored[1]),
                  comptes_base_en_service=dict(noeuds=live[0], relations=live[1]), identique=restored == live,
                  nettoyage=f"conteneur {TMP_CONTAINER} et volume {TMP_VOLUME} supprimés après contrôle")
    (ROOT / "neo4j" / "validation" / "restore_test.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Restauration : {restored[0]} nœuds, {restored[1]} relations ; base en service : {live[0]}, {live[1]} → "
          f"{'IDENTIQUE' if report['identique'] else 'DIFFÉRENT'}")
    return report


def main(argv: list[str]) -> int:
    f = dump()
    if "--verifier" in argv:
        return 0 if verify(f)["identique"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
