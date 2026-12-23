"""Extension géographique dans Neo4j : tables, contrôles d'intégrité, import idempotent (MERGE) et comptes attendus.

Trois couches séparées par leurs étiquettes, jamais fusionnées :
1. historique (entités antiques attestées) :
   (:Place) MÊME étiquette et MÊME identifiant (« pleiades:<id> ») que le graphe existant ; seuls les lieux qui servent
   de nœuds au réseau du protocole (période chevauchant 334–323, localisation précise, habitat, ville, station ou
   point d'eau) sont ajoutés ; un lieu déjà présent est complété (propriétés geo_*), jamais dupliqué ;
   (:AncientRoad) tronçon du Barrington Atlas (AWMC) avec son statut de liaison (attestée à l'époque, non datée, à une
   autre époque) ; (:TravelObservation) observation antique vérifiée ; (:HistoricalPeriod) (étiquette existante) ;
2. géographique moderne : (:ClimateCell) maille de 2° avec normales mensuelles NASA POWER (WorldClim n'est pas exporté :
   redistribution interdite) ;
3. expérimentale (simulations et conventions) : (:AnalysisRegion), (:GeoHypothesis), (:GeoScenario), (:GeoSolution)
   (itinéraire CALCULÉ, propriété nature = « simulation civile »).
Transversal : (:Source) (étiquette existante) et (:UncertaintyStatus) (statuts 1 à 7 effectivement utilisés).

Relations : documentaires (portent source_id) FROM_SOURCE, IN_PERIOD ; d'analyse IN_REGION, HAS_STATUS, ASSUMES,
HAS_SOLUTION, VALIDATES, DEPARTS_FROM, ARRIVES_AT (ces deux types existent déjà pour les étapes logistiques).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.geodata import zone as Z

ROOT = Path(__file__).resolve().parents[2]
DOSSIER = ROOT / "Data" / "processed" / "geo" / "neo4j"
CONF = ROOT / "results" / "geo" / "confirmatoire"
TYPES_NOEUDS = ("settlement", "urban", "station", "spring", "well", "oasis")
HYPOTHESES = [
    ("H-TOBLER", "Vitesse de marche selon la pente (Tobler 1993), × κ (caravane) × φ (route ou hors route)", 5),
    ("H-ETAPE", "Graphe d'étapes entre lieux attestés, durée arrondie au jour entier", 6),
    ("H-CORRIDOR", "Liaisons hypothétiques : corridors de moindre coût, raccordements, jonctions", 6),
    ("H-GUE", "Franchir un grand fleuve coûte 3 heures (gué ou bac)", 6),
    ("H-NEIGE", "Mois enneigé (POWER) : vitesse × s ; col fermé au-dessus de ALT_COL", 6),
    ("H-CLIMAT", "Le climat moderne (WorldClim 1970–2000, POWER 2001–2025) approche celui de 334–323", 6),
]
VALIDE = {"GA05": "S1", "GA06": "S3", "GA30": "S2", "GA31": "X1"}
STATUT_ROUTE = {"compatible": "attestée à l'époque", "période inconnue": "attestée non datée"}


def _statut_route(compat: str) -> str:
    return STATUT_ROUTE.get(compat, "attestée à une autre époque")


def scenarios_et_solutions() -> tuple[list, list]:
    """Scénarios du protocole et solutions du cas de base (front de Pareto de chaque mois) lus dans les résultats."""
    scen = [dict(scenario_id="GEO-PILOTE", label="Sardes → Suse (pilote, 2026-12-18)", kind="pilote",
                 origin="pleiades:550867", destination="pleiades:912936")]
    sols = []
    for code in ("S1", "S2", "S3", "X1"):
        f = CONF / code / "resultats.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text(encoding="utf-8"))
        scen.append(dict(scenario_id=f"GEO-{code}", label=r["nom"], kind=r["type"], origin=r["o"], destination=r["d"]))
        for m, x in r["base"]["mois"].items():
            for i, p in enumerate(x["points"]):
                ps = p["km_par_statut"]
                sols.append(dict(solution_id=f"GEO-{code}:base:m{int(m):02d}:r{i}", scenario_id=f"GEO-{code}",
                                 month=int(m), rank=i, days=p["T"], dry_exposure_days=p["E"] / 100,
                                 waiting_days=p["attente"], km=p["km"], km_period=ps["attestée à l'époque"],
                                 km_undated=ps["attestée non datée"], km_other_period=ps["attestée à une autre époque"],
                                 km_hypothetical=ps["hypothétique"], variant="base (N1, WorldClim)",
                                 nature="simulation civile calculée, pas un itinéraire attesté",
                                 uncertainty_status=6))
    return scen, sols


def construire(lieux, routes, obs: pd.DataFrame, power: pd.DataFrame, sources: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Tables de nœuds et de relations (une DataFrame par fichier CSV)."""
    T: dict[str, pd.DataFrame] = {}
    deja = set(pd.read_csv(ROOT / "Data" / "processed" / "places.csv", usecols=["place_id"]).place_id)
    L = lieux[(lieux.compat_alexandre == "compatible") & (lieux.precision == "precise")
              & lieux.types.fillna("").map(lambda x: bool(set(x.split(",")) & set(TYPES_NOEUDS)))].copy()
    T["nodes_place"] = pd.DataFrame(dict(
        place_id=L.place_id, name=L.nom, lat=L.lat, lon=L.lon, precision=L.precision, periods=L.periodes,
        feature_types=L.types, compat_alexander=L.compat_alexandre, uncertainty_status=L.statut, region=L.region,
        already_in_graph=L.place_id.isin(deja), source_id="pleiades"))
    T["nodes_ancient_road"] = pd.DataFrame(dict(
        road_id=routes.route_id, barrington_map=routes.carte_barrington, period_code=routes.code_periode.fillna(""),
        periods=routes.periodes, period_uncertain=routes.periode_incertaine, compat_alexander=routes.compat_alexandre,
        link_status=[_statut_route(c) for c in routes.compat_alexandre], known_course=routes.trace_connu,
        major=routes.majeure, km=routes.km.round(3), region=routes.region, uncertainty_status=routes.statut,
        source_id="awmc"))
    T["rels_road_period"] = pd.DataFrame(
        [dict(road_id=r.route_id, period=p, source_id="awmc") for r in routes.itertuples() for p in r.periodes.split(",")
         if p], columns=["road_id", "period", "source_id"])
    T["nodes_travel_observation"] = obs[["obs_id", "auteur", "citation", "type", "valeur", "unite", "datation",
                                         "relation", "contexte", "usage", "statut"]].rename(columns=dict(
        auteur="author", type="kind", valeur="value", unite="unit", datation="dating", relation="relation_to_alexander",
        contexte="context", statut="uncertainty_status"))
    T["rels_observation_source"] = obs[["obs_id", "source_id"]]
    cell = power[["lat", "lon"]].drop_duplicates().copy()
    cell["cell_id"] = [f"clim2deg:{a:+.1f}:{b:+.1f}" for a, b in zip(cell.lat, cell.lon)]
    cell["region"] = [Z.region(x) for x in cell.lon]
    for var, g in power.groupby("variable"):
        piv = g.pivot_table(index=["lat", "lon"], columns="mois", values="valeur")
        cell = cell.merge(piv.apply(lambda r: ";".join("" if pd.isna(v) else f"{v:.3f}" for v in r), axis=1)
                          .rename(f"power_{var.lower()}").reset_index(), on=["lat", "lon"], how="left")
    cell["uncertainty_status"] = 3
    T["nodes_climate_cell"] = cell
    T["nodes_region"] = pd.DataFrame(dict(region=list(Z.REGIONS), lon_min=[Z.EMPRISE[0], *Z.LIMITES_REGIONS],
                                          lon_max=[*Z.LIMITES_REGIONS, Z.EMPRISE[1]], uncertainty_status=6,
                                          definition="convention d'analyse"))
    T["rels_place_region"] = T["nodes_place"][["place_id", "region"]]
    T["rels_cell_region"] = cell[["cell_id", "region"]]
    T["nodes_hypothesis"] = pd.DataFrame(HYPOTHESES, columns=["code", "statement", "uncertainty_status"])
    scen, sols = scenarios_et_solutions()
    T["nodes_scenario"] = pd.DataFrame(scen)
    T["rels_scenario_hypothesis"] = pd.DataFrame([dict(scenario_id=s["scenario_id"], code=h[0]) for s in scen
                                                  for h in HYPOTHESES])
    T["nodes_solution"] = pd.DataFrame(sols, columns=["solution_id", "scenario_id", "month", "rank", "days",
                                                      "dry_exposure_days", "waiting_days", "km", "km_period",
                                                      "km_undated", "km_other_period", "km_hypothetical", "variant",
                                                      "nature", "uncertainty_status"])
    ids_scen = set(T["nodes_scenario"].scenario_id)
    T["rels_observation_scenario"] = pd.DataFrame(
        [dict(obs_id=o, scenario_id=f"GEO-{s}") for o, s in VALIDE.items() if f"GEO-{s}" in ids_scen
         and o in set(obs.obs_id)], columns=["obs_id", "scenario_id"])
    utilises = set()
    for t in ("nodes_place", "nodes_ancient_road", "nodes_travel_observation", "nodes_climate_cell", "nodes_hypothesis",
              "nodes_solution"):
        utilises |= set(T[t].uncertainty_status.astype(int))
    T["nodes_uncertainty_status"] = pd.DataFrame(dict(code=sorted(utilises),
                                                      label=[Z.STATUTS[c] for c in sorted(utilises)]))
    T["nodes_source"] = sources[sources.source_id.isin(set(T["rels_observation_source"].source_id) | {"awmc", "pleiades", "nasa_power_grille", "gmted2010", "worldclim_21"})]
    return T


def controler(T: dict[str, pd.DataFrame], sources_connues: set[str]) -> list[str]:
    """Identifiants uniques et non vides, extrémités des relations existantes, statuts valides, sources connues."""
    err = []
    cles = {"nodes_place": "place_id", "nodes_ancient_road": "road_id", "nodes_travel_observation": "obs_id",
            "nodes_climate_cell": "cell_id", "nodes_region": "region", "nodes_hypothesis": "code",
            "nodes_uncertainty_status": "code", "nodes_source": "source_id", "nodes_scenario": "scenario_id",
            "nodes_solution": "solution_id"}
    for t, k in cles.items():
        d = T[t]
        if d[k].isna().any() or (d[k].astype(str).str.strip() == "").any():
            err.append(f"{t} : identifiant vide")
        if d[k].duplicated().any():
            err.append(f"{t} : identifiants en double ({d[k][d[k].duplicated()].head(3).tolist()})")
        if "uncertainty_status" in d and not d.uncertainty_status.isin(list(Z.STATUTS)).all():
            err.append(f"{t} : statut hors de 1–7")
    lieux_kg = set(pd.read_csv(ROOT / "Data" / "processed" / "places.csv", usecols=["place_id"]).place_id)
    tous_lieux = set(T["nodes_place"].place_id) | lieux_kg
    for rel, (col, ens) in {"rels_place_region": ("region", set(T["nodes_region"].region)),
                            "rels_cell_region": ("region", set(T["nodes_region"].region)),
                            "rels_road_period": ("road_id", set(T["nodes_ancient_road"].road_id)),
                            "rels_observation_source": ("source_id", sources_connues),
                            "rels_scenario_hypothesis": ("code", set(T["nodes_hypothesis"].code)),
                            "rels_observation_scenario": ("scenario_id", set(T["nodes_scenario"].scenario_id))}.items():
        manq = set(T[rel][col]) - ens
        if manq:
            err.append(f"{rel} : extrémités inconnues {sorted(manq)[:5]}")
    for c in ("origin", "destination"):
        manq = set(T["nodes_scenario"][c]) - tous_lieux
        if manq:
            err.append(f"nodes_scenario : lieu {c} absent du graphe et des nœuds importés {sorted(manq)}")
    if not set(T["nodes_solution"].scenario_id) <= set(T["nodes_scenario"].scenario_id):
        err.append("nodes_solution : scénario inconnu")
    return err


def _lots(df: pd.DataFrame, n: int = 2000):
    recs = json.loads(df.to_json(orient="records", force_ascii=False))
    for i in range(0, len(recs), n):
        yield recs[i:i + n]


CONTRAINTES = [
    "CREATE CONSTRAINT ancient_road_id IF NOT EXISTS FOR (r:AncientRoad) REQUIRE r.road_id IS UNIQUE",
    "CREATE CONSTRAINT travel_obs_id IF NOT EXISTS FOR (o:TravelObservation) REQUIRE o.obs_id IS UNIQUE",
    "CREATE CONSTRAINT climate_cell_id IF NOT EXISTS FOR (c:ClimateCell) REQUIRE c.cell_id IS UNIQUE",
    "CREATE CONSTRAINT analysis_region IF NOT EXISTS FOR (r:AnalysisRegion) REQUIRE r.region IS UNIQUE",
    "CREATE CONSTRAINT geo_hypothesis IF NOT EXISTS FOR (h:GeoHypothesis) REQUIRE h.code IS UNIQUE",
    "CREATE CONSTRAINT geo_scenario IF NOT EXISTS FOR (s:GeoScenario) REQUIRE s.scenario_id IS UNIQUE",
    "CREATE CONSTRAINT geo_solution IF NOT EXISTS FOR (s:GeoSolution) REQUIRE s.solution_id IS UNIQUE",
    "CREATE CONSTRAINT uncertainty_status IF NOT EXISTS FOR (u:UncertaintyStatus) REQUIRE u.code IS UNIQUE",
]
REQUETES = {
    "nodes_uncertainty_status": "UNWIND $rows AS r MERGE (u:UncertaintyStatus {code: r.code}) SET u.label = r.label",
    "nodes_region": "UNWIND $rows AS r MERGE (g:AnalysisRegion {region: r.region}) SET g.lon_min = r.lon_min, "
                    "g.lon_max = r.lon_max, g.definition = r.definition, g.uncertainty_status = r.uncertainty_status",
    "nodes_source": "UNWIND $rows AS r MERGE (s:Source {source_id: r.source_id}) "
                    "ON CREATE SET s.name = r.name, s.license = r.license, s.geo_extension = true",
    "nodes_place": "UNWIND $rows AS r MERGE (p:Place {place_id: r.place_id}) "
                   "ON CREATE SET p.title = r.name, p.lat = r.lat, p.lon = r.lon, p.source_id = r.source_id, "
                   "p.pleiades_id = toInteger(split(r.place_id, ':')[1]), p.location_precision = r.precision, "
                   "p.feature_types = r.feature_types, p.temporal_status = 'compatible', p.geo_extension = true "
                   "SET p.geo_compat_alexander = r.compat_alexander, p.geo_uncertainty_status = r.uncertainty_status, "
                   "p.geo_periods = r.periods, p.geo_region = r.region, p.geo_network_node = true",
    "rels_place_region": "UNWIND $rows AS r MATCH (p:Place {place_id: r.place_id}), (g:AnalysisRegion {region: r.region}) "
                         "MERGE (p)-[:IN_REGION]->(g)",
    "nodes_ancient_road": "UNWIND $rows AS r MERGE (x:AncientRoad {road_id: r.road_id}) SET x += r "
                          "WITH x, r MATCH (s:Source {source_id: r.source_id}) "
                          "MERGE (x)-[f:FROM_SOURCE]->(s) SET f.source_id = r.source_id",
    "rels_road_period": "UNWIND $rows AS r MATCH (x:AncientRoad {road_id: r.road_id}) "
                        "MERGE (h:HistoricalPeriod {name: r.period}) MERGE (x)-[i:IN_PERIOD]->(h) "
                        "SET i.source_id = r.source_id",
    "nodes_travel_observation": "UNWIND $rows AS r MERGE (o:TravelObservation {obs_id: r.obs_id}) SET o += r",
    "rels_observation_source": "UNWIND $rows AS r MATCH (o:TravelObservation {obs_id: r.obs_id}), "
                               "(s:Source {source_id: r.source_id}) MERGE (o)-[f:FROM_SOURCE]->(s) "
                               "SET f.source_id = r.source_id",
    "nodes_climate_cell": "UNWIND $rows AS r MERGE (c:ClimateCell {cell_id: r.cell_id}) SET c += r",
    "rels_cell_region": "UNWIND $rows AS r MATCH (c:ClimateCell {cell_id: r.cell_id}), "
                        "(g:AnalysisRegion {region: r.region}) MERGE (c)-[:IN_REGION]->(g)",
    "nodes_hypothesis": "UNWIND $rows AS r MERGE (h:GeoHypothesis {code: r.code}) SET h += r",
    "nodes_scenario": "UNWIND $rows AS r MERGE (s:GeoScenario {scenario_id: r.scenario_id}) SET s.label = r.label, "
                      "s.kind = r.kind, s.nature = 'scénario de simulation civile' WITH s, r "
                      "MATCH (a:Place {place_id: r.origin}), (b:Place {place_id: r.destination}) "
                      "MERGE (s)-[:DEPARTS_FROM]->(a) MERGE (s)-[:ARRIVES_AT]->(b)",
    "rels_scenario_hypothesis": "UNWIND $rows AS r MATCH (s:GeoScenario {scenario_id: r.scenario_id}), "
                                "(h:GeoHypothesis {code: r.code}) MERGE (s)-[:ASSUMES]->(h)",
    "nodes_solution": "UNWIND $rows AS r MERGE (x:GeoSolution {solution_id: r.solution_id}) SET x += r WITH x, r "
                      "MATCH (s:GeoScenario {scenario_id: r.scenario_id}) MERGE (s)-[:HAS_SOLUTION]->(x)",
    "rels_observation_scenario": "UNWIND $rows AS r MATCH (o:TravelObservation {obs_id: r.obs_id}), "
                                 "(s:GeoScenario {scenario_id: r.scenario_id}) MERGE (o)-[:VALIDATES]->(s)",
}
STATUTS_CYPHER = ("MATCH (x) WHERE (x:AncientRoad OR x:TravelObservation OR x:ClimateCell OR x:GeoHypothesis "
                  "OR x:GeoSolution OR x:AnalysisRegion) AND x.uncertainty_status IS NOT NULL "
                  "MATCH (u:UncertaintyStatus {code: x.uncertainty_status}) MERGE (x)-[:HAS_STATUS]->(u)")


def importer(driver, T: dict[str, pd.DataFrame]) -> dict:
    """Import idempotent (MERGE, aucune suppression) dans l'ordre des dépendances."""
    with driver.session() as s:
        for c in CONTRAINTES:
            s.run(c)
        for nom, q in REQUETES.items():
            for lot in _lots(T[nom]):
                s.run(q, rows=lot).consume()
        s.run(STATUTS_CYPHER).consume()
    return {k: len(v) for k, v in T.items()}


def attendus(T: dict[str, pd.DataFrame], sources_existantes: set[str], lieux_existants: set[str]) -> dict:
    """Comptes ajoutés au graphe par l'extension (pour tools/neo4j_validate.py)."""
    nv_places = set(T["nodes_place"].place_id) - lieux_existants
    nv_sources = set(T["nodes_source"].source_id) - sources_existantes
    statuts = sum(len(T[t]) for t in ("nodes_ancient_road", "nodes_travel_observation", "nodes_climate_cell",
                                      "nodes_hypothesis", "nodes_solution", "nodes_region"))
    return dict(Place=len(nv_places), Source=len(nv_sources), FROM_SOURCE=len(T["nodes_ancient_road"])
                + len(T["rels_observation_source"]), DEPARTS_FROM=len(T["nodes_scenario"]),
                ARRIVES_AT=len(T["nodes_scenario"]), AncientRoad=len(T["nodes_ancient_road"]),
                TravelObservation=len(T["nodes_travel_observation"]), ClimateCell=len(T["nodes_climate_cell"]),
                AnalysisRegion=len(T["nodes_region"]), GeoHypothesis=len(T["nodes_hypothesis"]),
                GeoScenario=len(T["nodes_scenario"]), GeoSolution=len(T["nodes_solution"]),
                UncertaintyStatus=len(T["nodes_uncertainty_status"]), IN_PERIOD=len(T["rels_road_period"]),
                IN_REGION=len(T["rels_place_region"]) + len(T["rels_cell_region"]),
                ASSUMES=len(T["rels_scenario_hypothesis"]), HAS_SOLUTION=len(T["nodes_solution"]),
                VALIDATES=len(T["rels_observation_scenario"]), HAS_STATUS=statuts)
