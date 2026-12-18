import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 04 — Modélisation en graphe et Neo4j

> **Nature : historique** (graphe de connaissances construit à partir de `Data/processed/`). Le graphe abstrait
> d'optimisation est traité séparément (notebooks 05–08) et n'est jamais mélangé à celui-ci.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous stockons lieux, événements, sources, auteurs et observations dans une base orientée graphe, Neo4j. |
| Pourquoi un graphe ? | Les questions historiques sont relationnelles : « quel événement, à quel lieu, attesté par quel auteur, avec quelle certitude ? » |
| Concepts | Graphe de propriétés (nœuds et relations typés portant des attributs), Cypher, contraintes d'unicité, provenance. |
| Lien avec la problématique | Le graphe rend explicite ce qui est **documenté** et ce qui ne l'est pas : c'est la frontière entre histoire et modèle. |

**Installation** : Neo4j 5 Community dans Docker (`docker run … neo4j:5-community`, volume nommé `ro_neo4j_data`).
Le mot de passe est lu dans `.env` (non versionné ; modèle : `.env.example`) et n'apparaît jamais dans le code.
"""),
("md", r"""
## 1. Modèle conceptuel

| Nœud | Clé unique | Contenu | Provenance |
|---|---|---|---|
| `Place` | `place_id` | lieu Pleiades (coordonnées, types, précision, statut temporel) | Pleiades |
| `HistoricalEvent` | `event_id` | épisode de la campagne, année conventionnelle | registre vérifié dans Arrien |
| `Observation` | `obs_id` | valeur textuelle (durée, date) ou indicateur (port, distance) | texte antique / base |
| `Source` | `source_id` | œuvre ou base de données | — |
| `Author` | `name` | auteur antique, traducteur ou producteur de données | — |
| `HistoricalPeriod` | `name` | période Pleiades ou « Campagnes d'Alexandre » | Pleiades |

| Relation | Sens | Propriétés |
|---|---|---|
| `OCCURRED_AT` | événement → lieu | méthode de rapprochement, incertitude |
| `DOCUMENTED_BY` | événement → source | citation (livre.chapitre), vérifiée (oui/non) |
| `HAS_OBSERVATION` | événement/lieu → observation | source, catégorie (fait / indicateur / inconnu) |
| `MENTIONED_IN` | observation → source | citation, phrase-preuve retrouvée |
| `WRITTEN_BY` | source → auteur | |
| `BELONGS_TO_PERIOD` | lieu/événement → période | |
| `FOLLOWED_BY` | événement → événement | ordre narratif, distance à vol d'oiseau (**pas** un itinéraire) |
| `GEOGRAPHIC_CONNECTION` | lieu → lieu | relation Pleiades **non datée** |

*Region* et *GeographicFeature* (proposés initialement) n'ont pas été créés : Pleiades ne fournit pas de
régionalisation homogène pour l'époque, et les fleuves pertinents (Granique, Hydaspe…) sont déjà des `Place`.
Chaque relation porte `source_id` : c'est vérifié en section 3.
"""),
("code", SETUP + r"""
import networkx as nx
from src.graphs import neo4j_kg as kg
drv = kg.driver(); drv.verify_connectivity()
print(kg.q(drv, "CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition"))
"""),
("md", r"""
## 2. Import

Contraintes d'unicité et index (`neo4j/schema/constraints.cypher`), puis import par lots (`UNWIND`) depuis les
tables du notebook 02. L'import est **idempotent** (`MERGE`) : le relancer ne crée pas de doublons.
"""),
("code", r"""
import time
t0 = time.perf_counter()
sent = kg.import_all(drv)
print(f"Import en {time.perf_counter() - t0:.1f} s ; lignes envoyées :", sent)
display(kg.q(drv, "SHOW CONSTRAINTS YIELD name, labelsOrTypes, properties"))
"""),
("md", r"""
## 3. Vérifications (requêtes de `neo4j/queries/queries.cypher`)
"""),
("code", r"""
nodes = kg.q(drv, "MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY n DESC")
rels = kg.q(drv, "MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS n ORDER BY n DESC")
display(nodes); display(rels)
checks = {
  "relations sans source (Q3)": "MATCH ()-[r]->() WHERE r.source_id IS NULL RETURN count(r) AS n",
  "événements sans source (Q4)": "MATCH (e:HistoricalEvent) WHERE NOT (e)-[:DOCUMENTED_BY]->(:Source) RETURN count(e) AS n",
  "OCCURRED_AT vers lieu hors période (Q6)": "MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place) WHERE NOT p.temporal_status IN ['compatible','datation incertaine'] RETURN count(e) AS n",
  "nœuds Place en double": "MATCH (p:Place) WITH p.place_id AS k, count(*) AS c WHERE c > 1 RETURN count(k) AS n",
  "observations orphelines": "MATCH (o:Observation) WHERE NOT ()-[:HAS_OBSERVATION]->(o) RETURN count(o) AS n",
}
res = {k: int(kg.q(drv, c).n[0]) for k, c in checks.items()}
display(pd.Series(res, name="nombre (attendu 0)").to_frame())
assert all(v == 0 for v in res.values())
n_ev = len(pd.read_csv(ROOT / "Data/processed/historical_events.csv"))
assert int(nodes.set_index("type").n["HistoricalEvent"]) == n_ev
print("✔ Graphe cohérent : provenance complète, aucun orphelin, aucune relation invalide, comptes = tables sources")
print("Événements non localisés (Q5) :", kg.q(drv, "MATCH (e:HistoricalEvent) WHERE NOT (e)-[:OCCURRED_AT]->(:Place) RETURN e.event_id AS id, e.label AS label").to_dict("records"))
"""),
("md", r"""
## 4. Interrogation : chronologie et observations
"""),
("code", r"""
chrono = kg.q(drv, '''MATCH (e:HistoricalEvent)-[d:DOCUMENTED_BY]->(:Source)
OPTIONAL MATCH (e)-[o:OCCURRED_AT]->(p:Place)
RETURN e.event_id AS id, e.year_bce AS annee_av_JC, e.label AS evenement, p.title AS lieu_pleiades, d.citation AS citation, o.method AS rapprochement
ORDER BY id''')
display(chrono)
display(kg.q(drv, '''MATCH (e:HistoricalEvent)-[:HAS_OBSERVATION]->(o:Observation)-[m:MENTIONED_IN]->(:Source)-[:WRITTEN_BY]->(a:Author)
RETURN e.label AS evenement, o.observation_type AS type, o.value AS valeur, o.unit AS unite, a.name AS auteur, m.citation AS citation, m.verified AS verifie'''))
"""),
("md", r"""
**Divergence entre auteurs visible dans le graphe** : la durée du siège de Tyr est donnée par Plutarque et par
Diodore (XVII.46), mais **pas** par Arrien. Le graphe garde les deux attestations séparées, avec
leur auteur, au lieu de fusionner une « valeur vraie ».

## 5. Analyse descriptive du graphe

On exporte le graphe vers NetworkX pour calculer des indicateurs classiques.
* **Degré** d'un nœud : nombre de relations qui le touchent.
* **Densité** : relations existantes / relations possibles ($m / n(n-1)$ en orienté).
* **Composantes faiblement connexes** : groupes de nœuds reliés en ignorant le sens des arcs.
"""),
("code", r"""
edges = kg.q(drv, "MATCH (a)-[r]->(b) RETURN elementId(a) AS a, elementId(b) AS b, type(r) AS t, labels(a)[0] AS la, labels(b)[0] AS lb")
G = nx.MultiDiGraph(); G.add_edges_from(zip(edges.a, edges.b, [{"t": t} for t in edges.t]))
allnodes = kg.q(drv, "MATCH (n) RETURN elementId(n) AS id, labels(n)[0] AS type")
G.add_nodes_from(allnodes.id)
lab = dict(zip(allnodes.id, allnodes.type))
comps = sorted(nx.weakly_connected_components(G), key=len, reverse=True)
stats = {"sommets": G.number_of_nodes(), "relations": G.number_of_edges(), "densité": nx.density(nx.DiGraph(G)),
         "composantes faiblement connexes": len(comps), "taille de la plus grande": len(comps[0]),
         "nœuds isolés": sum(1 for v in G if G.degree(v) == 0)}
display(pd.Series(stats).to_frame("valeur"))
deg = pd.DataFrame({"type": [lab[v] for v in G], "degré": [G.degree(v) for v in G]})
display(deg.groupby("type").degré.describe().round(1))
"""),
("md", r"""
**Interprétation et limites**
* La densité est très faible : c'est normal pour un graphe de connaissances (chaque lieu n'est lié qu'à quelques
  autres). Elle ne mesure **pas** l'intensité des échanges antiques.
* Les composantes et degrés des `Place` reflètent surtout la façon dont Pleiades a été rempli (relations
  `connectsWith` saisies par les contributeurs), donc un **biais documentaire** et non une réalité antique.
* Les nœuds `HistoricalPeriod` à fort degré sont des catégories (ex. « hellenistic-republican ») : un degré élevé
  signifie « beaucoup de lieux classés dans cette période ».
"""),
("code", r"""
top = deg.assign(id=list(G)).query("type == 'Place'").nlargest(5, "degré")
names = kg.q(drv, "MATCH (p:Place) WHERE elementId(p) IN $ids RETURN elementId(p) AS id, p.title AS lieu", ids=list(top.id))
display(top.merge(names, on="id")[["lieu", "degré"]])
fig, ax = plt.subplots(figsize=(6, 3.4))
d = deg.query("type == 'Place'").degré
ax.hist(d, bins=range(0, int(d.max()) + 2), color=figs.PALETTE["nuit"])
ax.set(yscale="log", xlabel="degré du lieu (nombre de relations)", ylabel="nombre de lieux (échelle log)",
       title="Distribution des degrés des lieux Pleiades dans le graphe")
figs.save(fig, "04_graph", "place_degree_distribution", "historique (graphe de connaissances)", "Distribution des degrés des nœuds Place"); plt.show()
"""),
("md", r"""
## 6. Visualisation du sous-graphe des événements
"""),
("code", r"""
sub = kg.q(drv, '''MATCH (e:HistoricalEvent)-[r]->(x) WHERE type(r) IN ['OCCURRED_AT','FOLLOWED_BY','DOCUMENTED_BY']
RETURN e.event_id AS a, coalesce(x.event_id, x.title, x.source_id) AS b, type(r) AS t, labels(x)[0] AS lb''')
H = nx.DiGraph()
for r in sub.itertuples():
    H.add_edge(r.a, r.b, t=r.t); H.nodes[r.a]["k"] = "HistoricalEvent"; H.nodes[r.b]["k"] = r.lb
col = {"HistoricalEvent": figs.PALETTE["brique"], "Place": figs.PALETTE["nuit"], "Source": figs.PALETTE["or"]}
pos = nx.kamada_kawai_layout(H)
fig, ax = plt.subplots(figsize=(13, 8))
for t, st in (("FOLLOWED_BY", "solid"), ("OCCURRED_AT", "dashed"), ("DOCUMENTED_BY", "dotted")):
    nx.draw_networkx_edges(H, pos, edgelist=[(u, v) for u, v, d in H.edges(data=True) if d["t"] == t], style=st, alpha=0.6, ax=ax, arrowsize=8)
nx.draw_networkx_nodes(H, pos, node_color=[col[H.nodes[v]["k"]] for v in H], node_size=[350 if H.nodes[v]["k"] != "Place" else 120 for v in H], ax=ax)
nx.draw_networkx_labels(H, pos, font_size=6.5, ax=ax)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=c, label=k) for k, c in col.items()] +
          [Line2D([], [], ls=s, color="k", label=t) for t, s in (("FOLLOWED_BY", "-"), ("OCCURRED_AT", "--"), ("DOCUMENTED_BY", ":"))], loc="lower left", fontsize=8)
ax.set_title("Sous-graphe Neo4j : événements (rouge), lieux Pleiades (bleu), source Arrien (or)"); ax.axis("off")
figs.save(fig, "04_graph", "event_subgraph", "historique (graphe de connaissances)", "Événements, lieux et source dans Neo4j"); plt.show()
"""),
("md", r"""
## 7. Graphe expérimental abstrait (séparé)

Le graphe d'optimisation n'est **pas** stocké avec le graphe historique : ses sommets sont des entiers
`0…n−1` sans nom de ville, générés par `src/optimization/instance.py` avec une graine, et sauvegardés dans
`Data/benchmarks/instances/`. Cette séparation physique empêche toute confusion entre données historiques et
benchmarks synthétiques.

**À l'oral** : « Neo4j nous sert de mémoire documentaire : chaque fait est relié à sa source et à son auteur,
avec un niveau d'incertitude. Nous avons vérifié par requêtes qu'aucune relation n'est sans provenance et
qu'aucun événement n'est orphelin. Les indicateurs de graphe décrivent surtout la documentation, pas l'Antiquité. »
"""),
("code", r"""
drv.close()
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "04_Graph_Modeling_and_Neo4j.ipynb"), cells)
print("ok")
