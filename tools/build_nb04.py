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

**Installation** (détails : `documentation/NEO4J_DOCKER_GUIDE.md`) : Neo4j 5.26.35 Community dans Docker Compose
(`docker compose up -d neo4j`, volume persistant `ro_alexandre_neo4j_data`, ports ouverts sur 127.0.0.1 seulement),
import idempotent par `python tools/neo4j_import.py`, contrôles par `python tools/neo4j_validate.py`.
Le mot de passe est lu dans `.env` (non versionné ; modèle : `.env.example`) et n'apparaît jamais dans le code.
Accès Python centralisé : `src/graphs/neo4j_client.py` (pilote officiel) ; requêtes : `src/graphs/queries.py`.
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
| `Passage` | `citation` | passage lu (livre.chapitre) | Arrien, Diodore, Plutarque |
| `VerifiedObservation` | `cand_id` | mention chiffrée lue une à une, avec sa portée (segment complet, portion…) | passage |
| `NarrativeSegment` | `segment` | intervalle entre deux événements consécutifs du récit | ordre d'Arrien |
| `TestabilityCondition` | `code` | condition d'un test d'optimalité (G, C-seg, C-alt, D, P…) et son statut | matrice de disponibilité |

Relations **documentaires** (elles portent `source_id`, contrôlé en section 3) :

| Relation | Sens | Propriétés |
|---|---|---|
| `OCCURRED_AT` | événement → lieu | méthode de rapprochement, incertitude |
| `DOCUMENTED_BY` | événement → source | citation (livre.chapitre), vérifiée (oui/non) |
| `HAS_OBSERVATION` | événement/lieu → observation | source ; pour un lieu, nature de l'indicateur (`kind`) |
| `MENTIONED_IN` | observation → source | citation, phrase-preuve retrouvée |
| `WRITTEN_BY` | source → auteur | |
| `BELONGS_TO_PERIOD` | lieu/événement → période | |
| `FOLLOWED_BY` | événement → événement | ordre narratif, distance à vol d'oiseau (**pas** un itinéraire) |
| `GEOGRAPHIC_CONNECTION` | lieu → lieu | relation Pleiades `connectsWith` **non datée** (pas une route antique) |
| `IN_SOURCE`, `EXTRACTED_FROM`, `DOCUMENTS` | passage → œuvre ; mention → passage ; mention → événement/segment | citation |

Relations **d'analyse** (notre lecture vérifiée, pas un fait de source) : `INFORMS` (mention → condition),
`FROM_EVENT`/`TO_EVENT` (segment → événements), `DUPLICATE_OF`, `AGREES_WITH`, `DIVERGES_FROM`,
`NOT_COMPARABLE_WITH` (entre mentions).

Corrections de l'audit appliquées à l'import : connexions Pleiades limitées aux paires dont les deux lieux sont
retenus, doublons retirés (P2-15) ; une valeur géographique inconnue ne crée aucune observation (P3-04) ; la
nature des indicateurs de lieu est explicite (« indicateur indirect », « classification Pleiades »).
*Region* et *GeographicFeature* (proposés initialement) n'ont pas été créés : Pleiades ne fournit pas de
régionalisation homogène pour l'époque, et les fleuves pertinents (Granique, Hydaspe…) sont déjà des `Place`.
"""),
("code", SETUP + r"""
import networkx as nx
from src.graphs import availability as av, neo4j_kg as kg, queries as Q
from src.graphs.neo4j_client import connect
g = connect()                 # lève Neo4jUnavailable avec un message clair si la base ne répond pas
drv = g.driver
print(g.status())
"""),
("md", r"""
## 2. Import

Contraintes d'unicité et index (`neo4j/schema/constraints.cypher`), puis import par lots (`UNWIND`) depuis les
tables du notebook 02 (graphe historique) et des fichiers vérifiés de DM2 (provenance). L'import est
**idempotent** (`MERGE`, aucune suppression) : on le relance ici sur la base déjà remplie, et les comptes avant et
après doivent être identiques.
"""),
("code", r"""
import time
before = g.status()
t0 = time.perf_counter()
sent = kg.import_all(drv)
sent_dm2 = av.import_neo4j(drv)
after = g.status()
print(f"Import en {time.perf_counter() - t0:.1f} s")
print("Journal des connexions Pleiades :", {k: sent[k] for k in sent if k.startswith(("connexions", "extremite", "paires", "observations_de_lieu"))})
print(f"Avant : {before['nodes']} nœuds, {before['relationships']} relations ; après : {after['nodes']} nœuds, {after['relationships']} relations")
assert (before["nodes"], before["relationships"]) == (after["nodes"], after["relationships"]), "import non idempotent"
display(g.df("SHOW CONSTRAINTS YIELD name, labelsOrTypes, properties"))
"""),
("md", r"""
## 3. Vérifications (catalogue `src/graphs/queries.py`, exporté dans `neo4j/queries/queries.cypher`)
"""),
("code", r"""
nodes = kg.q(drv, "MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY n DESC")
rels = kg.q(drv, "MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS n ORDER BY n DESC")
display(nodes); display(rels)
q03 = Q.run(g, "Q03")          # provenance des relations documentaires
q15 = Q.run(g, "Q15")          # unicité des identifiants
checks = {
  "relations documentaires sans source (Q03)": int(q03.sans_source.sum()),
  "identifiants en double (Q15)": int(q15.doublons.sum()),
  "événements sans source": int(g.scalar("MATCH (e:HistoricalEvent) WHERE NOT (e)-[:DOCUMENTED_BY]->(:Source) RETURN count(e)")),
  "observations orphelines": int(g.scalar("MATCH (o:Observation) WHERE NOT ()-[:HAS_OBSERVATION]->(o) RETURN count(o)")),
}
display(pd.Series(checks, name="nombre (attendu 0)").to_frame())
assert all(v == 0 for v in checks.values())
n_ev = len(pd.read_csv(ROOT / "Data/processed/historical_events.csv"))
assert int(nodes.set_index("type").n["HistoricalEvent"]) == n_ev
print("✔ Graphe cohérent : provenance documentaire complète, aucun doublon, comptes = tables sources")
display(Q.run(g, "Q05"))      # événements non localisés ou rapprochés avec incertitude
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
## 6. Requêtes scientifiques documentées

Chaque requête du catalogue porte une question, son fonctionnement et ses limites ; les résultats ci-dessous
sont calculés sur la base en service (les mêmes figurent, datés, dans `neo4j/validation/query_results.json`).
"""),
("code", r"""
summary = pd.DataFrame([dict(id=q["id"], titre=q["titre"], lignes=len(Q.run(g, q["id"]))) for q in Q.QUERIES])
display(summary)
for qid in ("Q09", "Q11", "Q12"):
    q = Q.BY_ID[qid]
    print(f"\n{qid} — {q['question']}\nLimites : {q['limites']}")
    display(Q.run(g, qid).head(15))
"""),
("md", r"""
**Lecture.** Q09 montre la divergence chiffrée reliée dans le graphe (Gaugamèles–Arbèles : 600 ou 500 stades), une
concordance (Tyr) et une fausse divergence écartée (Caucase) ; Q11 donne, pour chaque condition de testabilité, le nombre de mentions qui
l'informent ; Q12 remonte de la condition à l'auteur, passage par passage. Aucune de ces requêtes ne calcule
d'itinéraire ni ne classe de lieu.

## 7. Visualisation du sous-graphe des événements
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
## 8. Graphe expérimental abstrait (séparé)

Le graphe d'optimisation n'est **pas** stocké avec le graphe historique : ses sommets sont des entiers
`0…n−1` sans nom de ville, générés par `src/optimization/instance.py` avec une graine, et sauvegardés dans
`Data/benchmarks/instances/`. Cette séparation physique empêche toute confusion entre données historiques et
benchmarks synthétiques.

**À l'oral** : « Neo4j nous sert de mémoire documentaire : chaque fait est relié à sa source et à son auteur,
avec un niveau d'incertitude. Nous avons vérifié par requêtes qu'aucune relation n'est sans provenance et
qu'aucun événement n'est orphelin. Les indicateurs de graphe décrivent surtout la documentation, pas l'Antiquité. »
"""),
("code", r"""
g.close()
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "04_Graph_Modeling_and_Neo4j.ipynb"), cells)
print("ok")
