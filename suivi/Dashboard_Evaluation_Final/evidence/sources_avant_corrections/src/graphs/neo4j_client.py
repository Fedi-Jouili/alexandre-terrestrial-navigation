"""Accès Python à Neo4j, en un seul endroit : connexion, requêtes paramétrées, résultats en DataFrame, état.

Utilisé par les scripts d'import et de validation (tools/neo4j_*.py), les notebooks (04, 13) et le dashboard.
Paramètres lus dans les variables d'environnement, puis dans le fichier .env du projet (non versionné) :
NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD. Aucun mot de passe n'est écrit dans le code ni affiché.

    from src.graphs.neo4j_client import connect
    with connect() as g:
        print(g.status())
        df = g.df("MATCH (e:HistoricalEvent) RETURN e.event_id AS id LIMIT $n", n=5)
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = ("NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD")


class Neo4jUnavailable(RuntimeError):
    """Neo4j injoignable, ou paramètres de connexion absents. Le message ne contient jamais le mot de passe."""


def load_settings(env_file: Path | None = None) -> dict:
    """Variables d'environnement d'abord, puis .env (les premières l'emportent, ce qui permet au conteneur du
    dashboard d'utiliser bolt://neo4j:7687 tout en partageant le même .env)."""
    env = {k: os.environ[k] for k in REQUIRED if k in os.environ}
    f = env_file or ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip())
    missing = [k for k in REQUIRED if not env.get(k)]
    if missing:
        raise Neo4jUnavailable(f"paramètres de connexion manquants : {', '.join(missing)} (copier .env.example en .env)")
    return env


class GraphClient:
    """Connexion à une base Neo4j. À fermer après usage (bloc `with` ou close())."""

    def __init__(self, uri: str | None = None, user: str | None = None, password: str | None = None,
                 timeout: float = 5.0, database: str = "neo4j"):
        from neo4j import GraphDatabase
        s = {} if (uri and user and password) else load_settings()
        self.uri = uri or s["NEO4J_URI"]
        self.database = database
        self._driver = GraphDatabase.driver(self.uri, auth=(user or s["NEO4J_USER"], password or s["NEO4J_PASSWORD"]),
                                            connection_timeout=timeout, max_transaction_retry_time=10)

    # ------------------------------------------------------------------------------------------ cycle de vie
    def verify(self) -> None:
        try:
            self._driver.verify_connectivity()
        except Exception as e:  # noqa: BLE001 — message explicite, sans secret
            raise Neo4jUnavailable(f"Neo4j injoignable à {self.uri} : {type(e).__name__}") from e

    def close(self) -> None:
        self._driver.close()

    def __enter__(self) -> "GraphClient":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    @property
    def driver(self):
        """Pilote officiel sous-jacent (pour les fonctions d'import qui ouvrent leurs propres sessions)."""
        return self._driver

    # ------------------------------------------------------------------------------------------ requêtes
    def run(self, cypher: str, **params) -> list[dict]:
        """Requête paramétrée (jamais de concaténation de valeurs dans le texte Cypher)."""
        with self._driver.session(database=self.database) as s:
            return [r.data() for r in s.run(cypher, **params)]

    def df(self, cypher: str, **params) -> pd.DataFrame:
        return pd.DataFrame(self.run(cypher, **params))

    def scalar(self, cypher: str, **params):
        rows = self.run(cypher, **params)
        return next(iter(rows[0].values())) if rows else None

    def status(self) -> dict:
        """Version, édition, nombre de nœuds et de relations (aucune donnée transférée)."""
        comp = self.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] AS version, edition")
        return dict(uri=self.uri, version=comp[0]["version"], edition=comp[0]["edition"],
                    nodes=self.scalar("MATCH (n) RETURN count(n)"),
                    relationships=self.scalar("MATCH ()-[r]->() RETURN count(r)"))

    def subgraph(self, center_label: str, key: str, value, depth: int = 1, limit: int = 60) -> dict:
        """Voisinage borné d'un nœud (profondeur 1 ou 2, au plus `limit` chemins) pour l'affichage : on ne
        transfère jamais la base entière. Le libellé et la clé sont choisis dans une liste fermée."""
        allowed = {"Place": "place_id", "HistoricalEvent": "event_id", "Source": "source_id", "Author": "name",
                   "Observation": "obs_id", "VerifiedObservation": "cand_id", "Passage": "citation",
                   "NarrativeSegment": "segment", "TestabilityCondition": "code", "HistoricalPeriod": "name"}
        if allowed.get(center_label) != key or depth not in (1, 2):
            raise ValueError("libellé, clé ou profondeur non autorisés")
        rows = self.run(f"MATCH p = (c:{center_label} {{{key}: $value}})-[*1..{depth}]-(x) "
                        "RETURN [n IN nodes(p) | {id: elementId(n), label: labels(n)[0], props: properties(n)}] AS ns, "
                        "[r IN relationships(p) | {a: elementId(startNode(r)), b: elementId(endNode(r)), type: type(r), "
                        "props: properties(r)}] AS rs LIMIT $limit", value=value, limit=limit)
        nodes, edges = {}, {}
        for row in rows:
            for n in row["ns"]:
                nodes[n["id"]] = n
            for r in row["rs"]:
                edges[(r["a"], r["b"], r["type"])] = r
        return dict(nodes=list(nodes.values()), edges=list(edges.values()))


def connect(timeout: float = 5.0) -> GraphClient:
    """Client vérifié ; lève Neo4jUnavailable avec un message clair si la base ne répond pas."""
    g = GraphClient(timeout=timeout)
    try:
        g.verify()
    except Neo4jUnavailable:
        g.close()
        raise
    return g
