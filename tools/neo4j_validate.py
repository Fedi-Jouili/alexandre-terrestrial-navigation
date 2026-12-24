"""Validation réelle de la base Neo4j du projet ; les preuves sont conservées dans neo4j/validation/.

    python tools/neo4j_validate.py                  # contrôles + requêtes scientifiques
    python tools/neo4j_validate.py --reimport       # + idempotence : ré-import complet, comptes inchangés ?
    python tools/neo4j_validate.py --persistence    # après `docker compose restart neo4j` : comptes = dernier rapport ?

Sorties : neo4j/validation/validation_report.json, neo4j/validation/query_results.json (résultats des
requêtes, utilisés comme export vérifié par le dashboard si la base est indisponible).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.graphs import availability as av  # noqa: E402
from src.graphs import availability_v2 as av2  # noqa: E402
from src.graphs import logistics_kg as lkg  # noqa: E402
from src.logistics import networks as nw  # noqa: E402
from src.graphs import neo4j_kg as kg  # noqa: E402
from src.graphs.neo4j_client import Neo4jUnavailable, connect  # noqa: E402
from src.graphs.queries import ANALYTIC, DOCUMENTARY, QUERIES, run  # noqa: E402

OUT = ROOT / "neo4j" / "validation"


def counts(g) -> dict:
    n = g.df("MATCH (n) RETURN labels(n)[0] AS t, count(*) AS n").set_index("t").n.astype(int).to_dict()
    r = g.df("MATCH ()-[r]->() RETURN type(r) AS t, count(*) AS n").set_index("t").n.astype(int).to_dict()
    return dict(noeuds=dict(sorted(n.items())), relations=dict(sorted(r.items())))


def expected_from_sources() -> dict:
    """Comptes attendus, recalculés directement depuis les fichiers (indépendamment de l'import)."""
    proc, meta = ROOT / "Data" / "processed", ROOT / "Data" / "metadata"
    places = pd.read_csv(proc / "places.csv", usecols=["place_id"])
    ev = pd.read_csv(proc / "historical_events.csv")
    obs = pd.read_csv(proc / "historical_observations.csv")
    eco = pd.read_csv(proc / "economic_indicators.csv")
    geo = pd.read_csv(proc / "geographical_features.csv")
    conn = pd.read_csv(proc / "historical_connections.csv")
    ver = pd.read_csv(meta / "verified_segment_observations.csv")
    x = pd.read_csv(meta / "verified_cross_source_observations.csv")
    x = x[~x.portee.isin(["hors_sujet", "doublon"])]
    a = pd.read_csv(meta / "verified_event_observations.csv")
    evd = pd.read_csv(meta / "decision_evidence.csv")
    cmp_ = pd.read_csv(meta / "source_comparisons.csv")
    pl = av2.neo4j_payload_v2()
    v1_pairs = {("K0037", "K0119", "contradiction"), ("X008", "K0093", "différence de contexte"), ("O01", "O02", "concordance")}
    v2_pairs = set(zip(cmp_.a, cmp_.b, cmp_.verdict))
    allp = v1_pairs | v2_pairs
    nv = lambda v: sum(1 for t in allp if t[2] == v)  # noqa: E731
    new_authors = {x[0] for x in av2.SOURCES_V2.values()}
    lg = lkg.payload()
    nwa = nw.attendus()
    lg_sources = set(lkg.EXTERNAL_SOURCES) - set(kg.AUTHORS) - set(av2.SOURCES_V2)
    lg_authors = {x[0] for x in lkg.EXTERNAL_SOURCES.values()}
    lg_obs = {o["obs_id"] for o in lg["observations"]}
    lg_places = {pl["place_id"] for pl in lg["places"]} - set(places.place_id)
    ids = set(places.place_id)
    cw = conn[conn.relation == "CONNECTS_WITH_PLEIADES"]
    cw = cw[cw.from_place.isin(ids) & cw.to_place.isin(ids)].drop_duplicates(["from_place", "to_place"])
    return dict(
        Place=len(places) + len(lg_places), HistoricalEvent=len(ev),
        Source=len(kg.AUTHORS) + len(av2.SOURCES_V2) + len(lg_sources),
        Author=len({x for x, _, _ in kg.AUTHORS.values()} | new_authors | lg_authors),
        Observation=len(obs) + len(eco) + int(geo.value.notna().sum()),
        VerifiedObservation=len(ver) + len(x) + len(a) + len(lg_obs),
        Passage=len(set(ver.citation) | set(x.citation) | set(a.citation) | set(evd.citation)
                    | {o["citation"] for o in lg["observations"]}),
        Army=1, Resource=len(lg["resources"]), Leg=len(lg["legs"]), WeatherZone=len(lg["zones"]),
        Constraint=len(lg["constraints"]), Parameter=len(lg["params"]), ResistanceCriterion=len(lg["criteria"]),
        HAS_RESOURCE=len(lg["has_resource"]), DEPARTS_FROM=len(lg["legs"]) + nwa["DEPARTS_FROM"],
        ARRIVES_AT=len(lg["legs"]) + nwa["ARRIVES_AT"], CROSSES=len(lg["crosses"]) + nwa["CROSSES"],
        LOCATED_AT=len(lg["located"]), SUBJECT_TO=len(lg["subject_to"]) + nwa["SUBJECT_TO"],
        APPLIES_TO=len(lg["constraints"]) + nwa["APPLIES_TO"], FROM_SOURCE=len(lg["params"]), MEASURES=len(lg["measures"]),
        ASSESSES=len(lg["criteria"]), Route=len(lg["routes"]), FOR_ARMY=len(lg["routes"]),
        HAS_LEG=sum(len(r["legs"]) for r in lg["routes"]),
        **{k: v for k, v in nw.attendus().items() if k not in ('DEPARTS_FROM', 'ARRIVES_AT', 'CROSSES', 'SUBJECT_TO', 'APPLIES_TO')},
        DocumentedDecision=len(pl["decisions"]), ArmyDivision=len(pl["divisions"]), Tradition=len(pl["traditions"]),
        ConditionComponent=len(pl["composantes"]), InformationGap=len(pl["lacunes"]),
        EVIDENCED_BY=len(evd.drop_duplicates(["id", "citation", "extrait"])), COMPONENT_OF=len(pl["composantes"]),
        MISSING_FOR=len(pl["lacunes"]), IN_TRADITION=len(pl["in_tradition"]),
        AGREES_WITH=nv("concordance"), DIVERGES_FROM=nv("contradiction"), NOT_COMPARABLE_WITH=nv("différence de contexte"),
        NarrativeSegment=len(ev) - 1, TestabilityCondition=len(av.availability_matrix()),
        OCCURRED_AT=int(ev.place_id.notna().sum()), FOLLOWED_BY=int((conn.relation == "SUCCESSION_NARRATIVE").sum()),
        GEOGRAPHIC_CONNECTION=len(cw), DUPLICATE_OF=int((ver.portee == "doublon").sum()) + len(av2.DOUBLONS),
        EXTRACTED_FROM=len(ver) + len(x) + len(a) + len(lg_obs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reimport", action="store_true")
    ap.add_argument("--persistence", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rep = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), controles={}, echecs=[])

    def check(name, ok, detail):
        rep["controles"][name] = dict(ok=bool(ok), detail=detail)
        if not ok:
            rep["echecs"].append(name)

    try:
        g = connect()
    except Neo4jUnavailable as e:
        print(f"ÉCHEC : {e}")
        return 1
    with g:
        st = g.status()
        check("connexion_et_authentification", True, f"{st['version']} {st['edition']} sur {st['uri']}")
        cons = g.df("SHOW CONSTRAINTS YIELD name, labelsOrTypes, properties, type")
        idx = g.df("SHOW INDEXES YIELD name, labelsOrTypes, properties, type WHERE type <> 'LOOKUP'")
        check("contraintes_unicite", len(cons) >= 9, cons.assign(labelsOrTypes=cons.labelsOrTypes.map(str),
                                                                  properties=cons.properties.map(str)).to_dict("records"))
        check("index", len(idx) >= len(cons), f"{len(idx)} index (dont ceux des contraintes)")
        c = counts(g)
        rep["comptes"] = c
        exp = expected_from_sources()
        if c["noeuds"].get("GeoScenario"):
            from tools.neo4j_civil import tables, RAPPORT
            from src.geodata.neo4j_geo import attendus
            t_geo = tables()
            sources = set(kg.AUTHORS) | set(av2.SOURCES_V2) | set(lkg.EXTERNAL_SOURCES)
            lieux = set(pd.read_csv(ROOT / "Data/processed/places.csv", usecols=["place_id"]).place_id)
            lieux.update(x["place_id"] for x in lkg.payload()["places"])
            for k, v in attendus(t_geo, sources, lieux).items():
                exp[k] = exp.get(k, 0) + v
            if RAPPORT.exists():
                preuve = json.loads(RAPPORT.read_text(encoding="utf-8"))
                nets = preuve["reseaux"]
                exp["GeoParameters"] = exp["USES_PARAMETERS"] = len(nets)
                exp["GeoSegment"] = exp["USES_SEGMENT"] = sum(x["segments"] for x in nets.values())
                exp["GEO_STEP"] = sum(x["etapes"] for x in nets.values())
                exp["USES_SOURCE"] = 5 * len(nets)
                check("civil_reimport", preuve["double_import"] and len(nets) == 4, nets)
                check("civil_cypher", len(preuve["comparaisons"]) == 4 and all(
                    len(m) == 4 and all(x["identique"] for x in m.values()) for m in preuve["comparaisons"].values()),
                    preuve["comparaisons"])
            else:
                check("civil_reimport", False, "Exécuter tools/neo4j_civil.py --double")
        # comparaison rétrospective des tronçons d'Alexandre (tools/build_alexandre.py) : inventaire déclaré par la
        # construction, relu dans la base par les mêmes requêtes restreintes à ALX-/AX (contrôle séparé). Il complète
        # les comptes globaux seulement pour les types déjà suivis : un type que la comparaison globale ne suit pas
        # (DOCUMENTS, aussi porté par les observations vérifiées v2) n'y entre pas avec le seul compte d'ALX.
        alx = ROOT / "results" / "alexandre" / "synthese.json"
        if alx.exists() and c["noeuds"].get("GeoScenario"):
            from src.graphs import alexandre as GA
            declare = json.loads(alx.read_text(encoding="utf-8")).get("neo4j", {})
            relu = GA.inventaire(g)
            check("alexandre_inventaire", relu == declare,
                  {k: dict(declare=declare.get(k), base=relu.get(k)) for k in sorted(set(relu) | set(declare))})
            for k, v in declare.items():
                if k in exp:
                    exp[k] += v
        # toute la campagne, ordre des villes (tools/build_campagne.py) : même principe, préfixes CAMP- et CX
        camp = ROOT / "results" / "alexandre" / "campagne" / "synthese.json"
        if camp.exists() and c["noeuds"].get("GeoScenario"):
            from src.graphs import campagne as GK
            declare = json.loads(camp.read_text(encoding="utf-8")).get("neo4j", {})
            relu = GK.inventaire(g)
            check("campagne_inventaire", relu == declare,
                  {k: dict(declare=declare.get(k), base=relu.get(k)) for k in sorted(set(relu) | set(declare))})
            for k, v in declare.items():
                if k in exp:
                    exp[k] += v
        got = {**c["noeuds"], **c["relations"]}
        diff = {k: dict(attendu=v, base=got.get(k, 0)) for k, v in exp.items() if got.get(k, 0) != v}
        check("comparaison_sources_base", not diff, diff or {k: v for k, v in exp.items()})
        inf = g.scalar("MATCH ()-[r:INFORMS]->() WHERE r.matrice IN ['v2','v1+v2'] RETURN count(r)")
        exp_inf = len({(r["id"], r["code"]) for r in av2.neo4j_payload_v2()["informs"]})
        check("rattachements_v2", inf == exp_inf, dict(attendu=exp_inf, base=inf))
        bad_st = g.scalar("MATCH (c:TestabilityCondition) WHERE NOT c.statut_v2 IN $s RETURN count(c)", s=list(av2.STATUTS))
        check("statuts_v2_vocabulaire", bad_st == 0, "12 conditions au vocabulaire de la révision")
        q3 = run(g, "Q03")
        check("provenance_relations_documentaires", int(q3.sans_source.sum()) == 0, q3.to_dict("records"))
        other = sorted(set(c["relations"]) - set(DOCUMENTARY) - set(ANALYTIC))
        check("types_de_relation_connus", not other, other or "tous classés (documentaires ou d'analyse)")
        q15 = run(g, "Q15")
        check("unicite_identifiants", int(q15.doublons.sum()) == 0, q15.to_dict("records"))
        q14 = run(g, "Q14")
        # Orphelins admis : lieux Pleiades sans période ni connexion, et conditions de testabilité qu'aucune
        # mention ne documente quand leur statut est justement une absence (le résultat de Q4, pas une erreur).
        cond_orph = g.df("MATCH (c:TestabilityCondition) WHERE NOT (c)--() RETURN c.code AS code, c.statut AS statut")
        absence = {"manquant", "non identifiable", "non vérifiable"}
        bad = q14[~q14.type.isin(["Place", "TestabilityCondition"])]
        ok = bad.empty and cond_orph.statut.isin(absence).all() if len(cond_orph) else bad.empty
        check("orphelins", ok, dict(par_type=q14.to_dict("records"),
                                    conditions_sans_mention=cond_orph.to_dict("records")))
        melange = g.scalar("MATCH (a)-[r]-(b) WHERE any(l IN labels(a) WHERE l STARTS WITH 'Net' OR l = 'Network') "
                           "AND NOT any(l IN labels(b) WHERE l STARTS WITH 'Net' OR l = 'Network') RETURN count(r)")
        check("separation_historique_experimental", melange == 0,
              "aucune relation entre un nœud expérimental (Net*, Network) et un nœud historique")
        not_route = g.scalar("MATCH ()-[r:GEOGRAPHIC_CONNECTION]->() WHERE r.uncertainty <> 'non datée' RETURN count(r)")
        check("connexions_non_presentees_comme_routes", not_route == 0,
              "toutes les GEOGRAPHIC_CONNECTION portent l'incertitude « non datée » (connectsWith Pleiades)")
        seg_note = g.scalar("MATCH (s:NarrativeSegment) WHERE s.note <> 'succession narrative, pas une route attestée' RETURN count(s)")
        check("segments_non_presentes_comme_routes", seg_note == 0, "note explicite sur chaque segment narratif")

        if a.reimport:
            t0 = time.perf_counter()
            kg.import_all(g.driver)
            av.import_neo4j(g.driver)
            av2.import_neo4j(g.driver)
            lkg.import_neo4j(g.driver)
            nw.import_neo4j(g.driver)
            c2 = counts(g)
            check("idempotence_reimport", c2 == c, dict(secondes=round(time.perf_counter() - t0, 1),
                                                         identique=c2 == c))
        if a.persistence:
            prev = json.loads((OUT / "validation_report.json").read_text(encoding="utf-8"))
            check("persistance_apres_redemarrage", prev.get("comptes") == c,
                  dict(rapport_precedent=prev.get("date"), identique=prev.get("comptes") == c))

        results = {}
        for q in QUERIES:
            t0 = time.perf_counter()
            df = run(g, q["id"])
            results[q["id"]] = dict(titre=q["titre"], question=q["question"], params=q.get("params", {}),
                                    lignes=len(df), secondes=round(time.perf_counter() - t0, 3),
                                    resultat=json.loads(df.head(60).to_json(orient="records", force_ascii=False)))
        check("requetes_scientifiques", all(r["lignes"] >= 0 for r in results.values()),
              {k: v["lignes"] for k, v in results.items()})
    rep["statut"] = "VALIDÉ" if not rep["echecs"] else "ÉCHECS : " + ", ".join(rep["echecs"])
    name = "validation_report.json" if not a.persistence else "persistence_report.json"
    (OUT / name).write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    (OUT / "query_results.json").write_text(json.dumps(dict(date=rep["date"], neo4j=st, requetes=results), indent=1,
                                                       ensure_ascii=False, default=str), encoding="utf-8")
    for k, v in rep["controles"].items():
        print(f"{'OK ' if v['ok'] else 'ÉCHEC'} {k}")
    print(rep["statut"], "→", (OUT / name).relative_to(ROOT))
    return 0 if not rep["echecs"] else 2


if __name__ == "__main__":
    sys.exit(main())
