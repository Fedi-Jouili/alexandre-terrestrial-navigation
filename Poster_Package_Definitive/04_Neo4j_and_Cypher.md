# 4. Neo4j et Cypher

- **Base** : Neo4j 5.26 (Docker, 127.0.0.1), 10974 nœuds et 38299 relations, dont
  701 nœuds expérimentaux. Les espaces historique et expérimental sont **séparés** : aucune
  relation ne les relie, ce que contrôle la validation.
- **Validation** : 15/15 contrôles. Les comptes égalent les fichiers ; ni
  doublon ni relation documentaire sans source ; réimport idempotent ; persistance après redémarrage.
- **Requêtes** : 35 requêtes documentées, dont Q31–Q35 pour les réseaux expérimentaux.
- **Figures** : `figures/neo4j/schema_experimental.png` et `figures/neo4j/v3_neo4j_schema.png`.

Requête d'extraction des contraintes (Q33) :
```cypher
MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle)
RETURN l.leg_id AS arc, k.type AS contrainte, s.mois AS mois, k.valeur AS valeur
```
