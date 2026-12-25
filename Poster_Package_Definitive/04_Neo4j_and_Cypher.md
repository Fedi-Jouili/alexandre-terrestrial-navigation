# 4. Neo4j et Cypher

- **Base** : Neo4j 5.26 (Docker, 127.0.0.1), 117980 nœuds et 400808 relations, dont
  701 nœuds expérimentaux. Les espaces historique et expérimental sont **séparés** : aucune
  relation ne les relie, ce que contrôle la validation.
- **Tronçons d'Alexandre** : 28177 nœuds (dont 89 solutions réécrites) et
  99711 étapes GEO_STEP ; relations VIA (étape documentée) et HAS_SOLUTION.
- **Validation** : 18/18 contrôles. Les comptes égalent les fichiers ; ni
  doublon ni relation documentaire sans source ; inventaire des tronçons relu dans la base ; réimport idempotent ;
  persistance après redémarrage.
- **Requêtes** : 35 requêtes documentées, dont Q31–Q35 pour les réseaux expérimentaux.
- **Figures** : `figures/neo4j/schema_experimental.png` et `figures/neo4j/v3_neo4j_schema.png`.

Requête d'extraction des contraintes (Q33) :
```cypher
MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle)
RETURN l.leg_id AS arc, k.type AS contrainte, s.mois AS mois, k.valeur AS valeur
```
