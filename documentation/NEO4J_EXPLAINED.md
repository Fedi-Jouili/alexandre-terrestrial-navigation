# Neo4j expliqué

Référence technique : `notebooks/04_Graph_Modeling_and_Neo4j.ipynb`, `src/graphs/neo4j_kg.py`, `neo4j/`.

## Pourquoi une base orientée graphe ?
Nos questions historiques sont **relationnelles** : quel épisode, en quel lieu, raconté par quel auteur, dans quel
passage, avec quelle certitude ? Dans une base relationnelle, chaque question demanderait plusieurs jointures ;
dans Neo4j, on **parcourt** directement les relations.

## Vocabulaire
| Terme | Définition |
|---|---|
| Nœud | une entité (lieu, événement, source…), avec une étiquette (`:Place`) et des propriétés |
| Relation | lien orienté et typé entre deux nœuds (`OCCURRED_AT`), avec ses propres propriétés |
| Cypher | langage de requête de Neo4j : `MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place) RETURN e, p` |
| Contrainte d'unicité | garantit qu'aucun deux nœuds n'ont la même clé (crée aussi un index) |
| `MERGE` | « crée si absent » : rend l'import idempotent |

## Modèle
`HistoricalEvent -[:OCCURRED_AT]-> Place`, `HistoricalEvent -[:DOCUMENTED_BY {citation}]-> Source -[:WRITTEN_BY]-> Author`,
`HistoricalEvent -[:HAS_OBSERVATION]-> Observation -[:MENTIONED_IN {citation, verified}]-> Source`,
`Place -[:HAS_OBSERVATION]-> Observation` (port, distances), `Place -[:BELONGS_TO_PERIOD]-> HistoricalPeriod`,
`HistoricalEvent -[:FOLLOWED_BY]-> HistoricalEvent` (ordre narratif), `Place -[:GEOGRAPHIC_CONNECTION]-> Place`
(Pleiades, **non daté**).

Chaque relation porte `source_id` (provenance) et, si pertinent, `uncertainty`.

## Installation et sécurité
* Neo4j 5.26 Community dans Docker : `docker run -d --name ro-neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/<mot de passe> -v ro_neo4j_data:/data neo4j:5-community`.
* Le mot de passe est dans `.env` (non versionné) ; le code le lit via des variables d'environnement.
* Interface web : http://localhost:7474.
* Leçon apprise : un volume monté depuis un dossier Windows rendait le démarrage extrêmement lent ; un volume
  Docker nommé règle le problème. Autre leçon : une contrainte d'unicité manquante (bug de lecture du fichier de
  schéma) transformait chaque recherche de lieu en balayage complet ; une fois corrigé, l'import passe de plus de
  10 minutes à environ 11 secondes.

## Vérifications effectuées (requêtes dans `neo4j/queries/queries.cypher`)
* relations sans provenance : 0 ; événements sans source : 0 ; observations orphelines : 0 ;
* aucune relation `OCCURRED_AT` vers un lieu de période incompatible ;
* nombre de nœuds `HistoricalEvent` = nombre de lignes de `historical_events.csv`.

## Ce que les indicateurs de graphe veulent dire (et ne veulent pas dire)
* **Degré** : nombre de relations d'un nœud. Un lieu de fort degré dans Pleiades (Chypre, Crète) est surtout
  **bien documenté**, pas forcément important en 334–323.
* **Densité** très faible : normal pour un graphe de connaissances.
* **Composantes** : reflètent la saisie des relations `connectsWith` par les contributeurs de Pleiades.

## Requête à montrer en direct
```cypher
MATCH (e:HistoricalEvent)-[:HAS_OBSERVATION]->(o:Observation)-[m:MENTIONED_IN]->(:Source)-[:WRITTEN_BY]->(a:Author)
RETURN e.label, o.observation_type, o.value, a.name, m.citation
```
Elle montre que les durées de siège (Tyr, Gaza) viennent de Plutarque et de Diodore, pas d'Arrien.
