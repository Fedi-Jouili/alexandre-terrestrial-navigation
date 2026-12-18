// Contraintes d'unicité (créent aussi les index associés) — Neo4j 5 Community
CREATE CONSTRAINT place_id IF NOT EXISTS FOR (p:Place) REQUIRE p.place_id IS UNIQUE;
CREATE CONSTRAINT event_id IF NOT EXISTS FOR (e:HistoricalEvent) REQUIRE e.event_id IS UNIQUE;
CREATE CONSTRAINT source_id IF NOT EXISTS FOR (s:Source) REQUIRE s.source_id IS UNIQUE;
CREATE CONSTRAINT author_name IF NOT EXISTS FOR (a:Author) REQUIRE a.name IS UNIQUE;
CREATE CONSTRAINT period_name IF NOT EXISTS FOR (p:HistoricalPeriod) REQUIRE p.name IS UNIQUE;
CREATE CONSTRAINT obs_id IF NOT EXISTS FOR (o:Observation) REQUIRE o.obs_id IS UNIQUE;
// Provenance DM2 (créées aussi par src/graphs/availability.py : import_neo4j)
CREATE CONSTRAINT verified_obs IF NOT EXISTS FOR (o:VerifiedObservation) REQUIRE o.cand_id IS UNIQUE;
CREATE CONSTRAINT passage_cit IF NOT EXISTS FOR (p:Passage) REQUIRE p.citation IS UNIQUE;
CREATE CONSTRAINT cond_code IF NOT EXISTS FOR (c:TestabilityCondition) REQUIRE c.code IS UNIQUE;
CREATE CONSTRAINT segment_id IF NOT EXISTS FOR (g:NarrativeSegment) REQUIRE g.segment IS UNIQUE;
// Index secondaires utiles aux requêtes
CREATE INDEX place_title IF NOT EXISTS FOR (p:Place) ON (p.title);
CREATE INDEX event_year IF NOT EXISTS FOR (e:HistoricalEvent) ON (e.year_bce);
