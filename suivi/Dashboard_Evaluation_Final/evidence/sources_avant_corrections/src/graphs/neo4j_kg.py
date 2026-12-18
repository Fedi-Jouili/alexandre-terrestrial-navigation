"""Graphe de connaissances historiques dans Neo4j (phase 04, corrigé lors de la validation finale).

Connexion : src/graphs/neo4j_client.py (variables d'environnement ou .env non versionné). Toutes les relations
portent `source_id` (provenance) et, si possible, `uncertainty`.

Corrections du premier audit appliquées à l'import :
- P3-04 : une valeur inconnue (altitude : aucun MNT téléchargé) n'est plus importée comme observation vide ;
- P1-07 : plus de source de repli « inconnue » ; chaque observation de lieu porte sa nature réelle (la table
  « economic_indicators » ne contient qu'une proximité de port antique et une classification Pleiades, P2-09) ;
- P2-15 : les connexions Pleiades écartées (extrémité hors des lieux retenus) et les paires en double sont
  comptées et renvoyées dans le rapport d'import ;
- l'import n'efface plus la base par défaut (MERGE : une deuxième exécution ne crée aucun doublon).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "Data" / "processed"
SCHEMA_FILE = ROOT / "neo4j" / "schema" / "constraints.cypher"

AUTHORS = {  # source_id -> (auteur, œuvre, siècle de rédaction) : métadonnées bibliographiques
    "arrian_gutenberg": ("Arrien", "Anabase d'Alexandre (trad. Chinnock, 1884)", "IIe s. apr. J.-C."),
    "arrian_gutenberg_note": ("E. J. Chinnock", "Notes de la traduction de l'Anabase (1884)", "XIXe s."),
    "diodorus_thayer": ("Diodore de Sicile", "Bibliothèque historique XVII (trad. Welles, 1963)", "Ier s. av. J.-C."),
    "plutarch_perseus": ("Plutarque", "Vie d'Alexandre (trad. Perrin, 1919)", "Ier–IIe s. apr. J.-C."),
    "pleiades": ("Pleiades (collectif)", "Pleiades gazetteer", "XXIe s."),
    # P3-01 : titre et année vérifiés sur DataCite (10.7910/DVN/3KQFUT) ; premier des trois auteurs.
    "ports_dataverse": ("A. de Graauw", "Geodatabase of Ancient Ports and Harbours (de Graauw et al., 2013)", "XXIe s."),
    "natural_earth": ("Natural Earth", "Natural Earth 1:10m", "XXIe s."),
}


def load_env() -> dict[str, str]:
    """Compatibilité (notebook 04) : paramètres de connexion, voir neo4j_client.load_settings."""
    from .neo4j_client import load_settings
    return load_settings()


def driver():
    """Pilote officiel Neo4j (compatibilité avec le notebook 04 ; préférer neo4j_client.connect())."""
    from neo4j import GraphDatabase
    e = load_env()
    return GraphDatabase.driver(e["NEO4J_URI"], auth=(e["NEO4J_USER"], e["NEO4J_PASSWORD"]))


def _records(df: pd.DataFrame) -> list[dict]:
    return [{k: (None if pd.isna(v) else v) for k, v in r.items()} for r in df.to_dict("records")]


def build_payload() -> dict[str, list[dict]]:
    """Prépare les lignes à importer à partir de Data/processed (aucune donnée nouvelle n'est créée)."""
    places = pd.read_csv(PROC / "places.csv")
    ev = pd.read_csv(PROC / "historical_events.csv")
    obs = pd.read_csv(PROC / "historical_observations.csv")
    eco = pd.read_csv(PROC / "economic_indicators.csv")
    geo = pd.read_csv(PROC / "geographical_features.csv")
    conn = pd.read_csv(PROC / "historical_connections.csv")

    periods = (places[["place_id", "time_periods"]].dropna()
               .assign(period=lambda d: d.time_periods.str.split(",")).explode("period"))
    periods["period"] = periods.period.str.strip()
    nature = {"port_antique_a_moins_de_10km": "proximité d'un port antique (indicateur indirect)",
              "type_pleiades": "classification Pleiades",
              "distance_cote_km": "géographie moderne (indicateur indirect)",
              "distance_grand_fleuve_km": "géographie moderne (indicateur indirect)"}
    unknown = geo[geo.value.isna()]                       # P3-04 : valeur inconnue, aucune observation créée
    geo = geo[geo.value.notna()]
    place_obs = pd.concat([
        eco.rename(columns={"indicator": "obs_type"}).assign(value=lambda d: d.value.astype(str)),
        geo.rename(columns={"feature": "obs_type"}).assign(value=lambda d: d.value.astype(str)),
    ], ignore_index=True)
    place_obs["kind"] = place_obs.obs_type.map(nature)
    assert place_obs.kind.notna().all() and place_obs.source_id.notna().all(), "observation sans nature ou sans source"
    place_obs["obs_id"] = [f"PO{i:03d}" for i in range(len(place_obs))]
    ids = set(places.place_id)
    cw_all = conn[conn.relation == "CONNECTS_WITH_PLEIADES"]
    both = cw_all.from_place.isin(ids) & cw_all.to_place.isin(ids)
    cw = cw_all[both].drop_duplicates(["from_place", "to_place"])   # P2-15 : paires en double retirées
    return dict(
        places=_records(places[["place_id", "pleiades_id", "title", "lat", "lon", "feature_types",
                                "location_precision", "temporal_status", "source_uri"]]),
        events=_records(ev[["event_id", "label_fr", "event_type", "year_bce", "year_ce_astronomical",
                            "date_certainty", "citation", "toponym_in_cited_text", "place_id", "match_method", "notes"]]),
        sources=[dict(source_id=k, author=a, work=w, written=c) for k, (a, w, c) in AUTHORS.items()],
        periods=_records(periods[["place_id", "period"]]),
        event_obs=_records(obs[["obs_id", "event_id", "observation_type", "value", "unit", "category",
                                "citation", "text_source_id", "evidence_phrase_found", "notes"]].astype({"value": str})),
        place_obs=_records(place_obs[["obs_id", "place_id", "obs_type", "value", "category", "kind", "source_id", "note"]]),
        succession=_records(conn[conn.relation == "SUCCESSION_NARRATIVE"][["from_event", "to_event", "great_circle_km", "uncertainty"]]),
        connects=_records(cw[["from_place", "to_place", "validity"]]),
        journal=[dict(connexions_pleiades=int(len(cw_all)), extremite_hors_lieux_retenus=int((~both).sum()),
                      paires_en_double=int(both.sum() - len(cw)), connexions_importees=int(len(cw)),
                      observations_de_lieu_valeur_inconnue_non_importees=int(len(unknown)))],
    )


IMPORT = {
    "places": """UNWIND $rows AS r MERGE (p:Place {place_id: r.place_id})
        SET p += r, p.source_id = 'pleiades'""",
    "sources": """UNWIND $rows AS r MERGE (s:Source {source_id: r.source_id}) SET s.work = r.work
        MERGE (a:Author {name: r.author}) SET a.written = r.written
        MERGE (s)-[:WRITTEN_BY {source_id: r.source_id}]->(a)""",
    "events": """UNWIND $rows AS r MERGE (e:HistoricalEvent {event_id: r.event_id})
        SET e.label = r.label_fr, e.type = r.event_type, e.year_bce = r.year_bce,
            e.year_astronomical = r.year_ce_astronomical, e.date_certainty = r.date_certainty, e.notes = r.notes
        MERGE (per:HistoricalPeriod {name: 'Campagnes d Alexandre (334-323 av. J.-C.)'})
        MERGE (e)-[:BELONGS_TO_PERIOD {source_id: 'arrian_gutenberg', uncertainty: r.date_certainty}]->(per)
        WITH e, r MATCH (s:Source {source_id: 'arrian_gutenberg'})
        MERGE (e)-[d:DOCUMENTED_BY]->(s) SET d.citation = r.citation, d.verified = r.toponym_in_cited_text, d.source_id = 'arrian_gutenberg'
        WITH e, r WHERE r.place_id IS NOT NULL
        MATCH (p:Place {place_id: r.place_id})
        MERGE (e)-[o:OCCURRED_AT]->(p) SET o.method = r.match_method, o.source_id = 'pleiades',
            o.uncertainty = CASE r.match_method WHEN 'nom unique' THEN 'faible' ELSE 'moyenne (homonymes)' END""",
    "periods": """UNWIND $rows AS r MATCH (p:Place {place_id: r.place_id})
        MERGE (per:HistoricalPeriod {name: r.period})
        MERGE (p)-[:BELONGS_TO_PERIOD {source_id: 'pleiades'}]->(per)""",
    "event_obs": """UNWIND $rows AS r MATCH (e:HistoricalEvent {event_id: r.event_id})
        MERGE (o:Observation {obs_id: r.obs_id}) SET o += r, o.kind = 'textuelle'
        MERGE (e)-[:HAS_OBSERVATION {source_id: r.text_source_id}]->(o)
        WITH o, r MATCH (s:Source {source_id: r.text_source_id})
        MERGE (o)-[d:MENTIONED_IN]->(s) SET d.citation = r.citation, d.verified = r.evidence_phrase_found, d.source_id = r.text_source_id""",
    "place_obs": """UNWIND $rows AS r MATCH (p:Place {place_id: r.place_id})
        MERGE (o:Observation {obs_id: r.obs_id}) SET o += r
        MERGE (p)-[h:HAS_OBSERVATION]->(o) SET h.source_id = r.source_id, h.uncertainty = r.category
        WITH o, r MATCH (s:Source {source_id: r.source_id})
        MERGE (o)-[m:MENTIONED_IN]->(s) SET m.source_id = r.source_id""",
    "succession": """UNWIND $rows AS r MATCH (a:HistoricalEvent {event_id: r.from_event}), (b:HistoricalEvent {event_id: r.to_event})
        MERGE (a)-[f:FOLLOWED_BY]->(b) SET f.great_circle_km = r.great_circle_km, f.uncertainty = r.uncertainty, f.source_id = 'arrian_gutenberg'""",
    "connects": """UNWIND $rows AS r MATCH (a:Place {place_id: r.from_place}), (b:Place {place_id: r.to_place})
        MERGE (a)-[c:GEOGRAPHIC_CONNECTION]->(b) SET c.validity = r.validity, c.source_id = 'pleiades', c.uncertainty = 'non datée'""",
}


def schema_statements() -> list[str]:
    """Instructions du fichier de schéma, commentaires `//` retirés ligne par ligne."""
    lines = [l for l in SCHEMA_FILE.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("//")]
    return [st.strip() for st in "\n".join(lines).split(";") if st.strip()]


def import_all(drv, reset: bool = False) -> dict[str, int]:
    """Import idempotent (MERGE). reset=True efface d'abord TOUTE la base : à n'utiliser qu'en connaissance de
    cause, sur une base dédiée au projet."""
    payload = build_payload()
    with drv.session() as s:
        if reset:
            s.run("MATCH (n) DETACH DELETE n")
        for stmt in schema_statements():
            s.run(stmt)
        for key in ("places", "sources", "events", "periods", "event_obs", "place_obs", "succession", "connects"):
            rows = payload[key]
            for i in range(0, len(rows), 2000):
                s.run(IMPORT[key], rows=rows[i:i + 2000])
    out = {k: len(v) for k, v in payload.items() if k != "journal"}
    out.update(payload["journal"][0])
    return out


def q(drv, cypher: str, **params) -> pd.DataFrame:
    with drv.session() as s:
        return pd.DataFrame([r.data() for r in s.run(cypher, **params)])
