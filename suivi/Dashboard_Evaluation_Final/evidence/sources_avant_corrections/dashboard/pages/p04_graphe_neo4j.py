import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import data as D, graph  # noqa: E402

L.page_header("Graphe de provenance (Neo4j)", "Qui dit quoi, où, et avec quelle preuve : la base relie lieux, "
              "événements, sources, passages, mentions et conditions de testabilité", natures=("historique",),
              question="Q1 · Q4")

LABEL_COLORS = {"Place": theme.VERT, "HistoricalEvent": theme.BRIQUE, "Source": theme.NUIT, "Author": "#2F7FA8",
                "Observation": theme.OR, "VerifiedObservation": "#C9A85E", "Passage": theme.GRIS,
                "NarrativeSegment": "#7A5C8E", "TestabilityCondition": "#B4432F", "HistoricalPeriod": "#8FA3A8"}
# Disposition fixe du schéma : chaîne de provenance en haut (auteur → œuvre → passage → mention → condition),
# récit et lieux en bas. Un type inconnu ferait revenir à une disposition automatique.
SCHEMA_POS = {"Author": (0, 3), "Source": (3, 3), "Passage": (6, 4.6), "VerifiedObservation": (9, 4.6),
              "TestabilityCondition": (12, 4.6), "HistoricalEvent": (6, 1.4), "NarrativeSegment": (10, 1.4),
              "Observation": (0, 1.2), "Place": (3, -0.4), "HistoricalPeriod": (6, -1.6)}

s = graph.status()
if s["available"]:
    st.success(f"Base Neo4j {s['version']} ({s['edition']}) en service : {L.fr(s['nodes'], 0)} nœuds, "
               f"{L.fr(s['relationships'], 0)} relations. Les résultats ci-dessous sont calculés à la volée.")
else:
    exp = graph.export()
    st.error(f"Base Neo4j indisponible ({s['message']}). Démarrer : `docker compose up -d neo4j`. "
             + (f"En attendant, la page affiche l'export vérifié du {exp['date']} (résultats de la dernière "
                "validation), sans exploration interactive." if exp else "Aucun export vérifié n'est disponible."))

# ------------------------------------------------------------------------------------------ schéma
st.markdown("#### 1. Le modèle de graphe")
schema, origin = None, ""
g = graph.client()
if g is not None:
    schema = g.df("MATCH (a)-[r]->(b) RETURN labels(a)[0] AS de, type(r) AS relation, labels(b)[0] AS vers, count(*) AS n")
    origin = "base en service"
else:
    exp = graph.export()
    if exp:
        rel = pd.DataFrame(exp["requetes"]["Q02"]["resultat"])
        st.caption("Schéma non recalculable sans la base ; inventaire des relations de l'export :")
        st.dataframe(rel, hide_index=True, width="stretch")
if schema is not None and len(schema):
    loops, merged = {}, {}
    for r in schema.itertuples():
        txt = f"{r.relation} ({L.fr(int(r.n), 0)})"
        if r.de == r.vers:                      # relation interne à un type : listée, pas dessinée
            loops.setdefault(r.de, []).append(txt)
        else:                                   # relations parallèles fusionnées en une seule étiquette
            merged.setdefault((r.de, r.vers), []).append(txt)
    labs = sorted(set(schema.de) | set(schema.vers))
    nodes = {lab: dict(label=lab, group=lab, pos=SCHEMA_POS.get(lab),
                       hover=lab + (f"<br>relations internes : {', '.join(loops[lab])}" if lab in loops else ""))
             for lab in labs}
    edges = [(a, b, " · ".join(v)) for (a, b), v in merged.items()]
    fig = charts.graph_figure(nodes, edges, height=560, node_color=lambda gname: LABEL_COLORS.get(gname, theme.GRIS), seed=7)
    if all(lab in SCHEMA_POS for lab in labs):
        fig.update_layout(xaxis=dict(visible=False, range=[-1.4, 13.4]), yaxis=dict(visible=False, range=[-2.2, 5.4]))
    fig.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    L.source(f"schéma calculé sur la {origin} ; flèches : sens des relations, nombre entre parenthèses")
    if loops:
        st.caption("Relations entre nœuds d'un même type (non dessinées) : "
                   + " ; ".join(f"{lab} : {', '.join(v)}" for lab, v in loops.items()) + ".")
L.reading("Les relations « documentaires » (DOCUMENTED_BY, EXTRACTED_FROM, IN_SOURCE, MENTIONED_IN…) portent toutes "
          "leur source (`source_id`). Les relations « d'analyse » (DIVERGES_FROM, AGREES_WITH, INFORMS…) traduisent "
          "notre lecture vérifiée, pas un fait de source. GEOGRAPHIC_CONNECTION reprend la relation non datée "
          "« connectsWith » du gazetteer Pleiades ; FOLLOWED_BY et les segments narratifs décrivent l'ordre du "
          "récit : aucune de ces relations n'est une route antique attestée.")

c1, c2 = st.columns(2)
for col, qid, what in ((c1, "Q01", "Nœuds par type"), (c2, "Q02", "Relations par type")):
    df, prov = graph.run_query(qid)
    col.markdown(f"**{what}**")
    if df is not None:
        col.dataframe(df, hide_index=True, width="stretch", height=400)
        col.caption(prov)

try:
    val = D.json_file("neo4j_validation")
    ok = [k for k, v in val["controles"].items() if v["ok"]]
    NOMS = {"connexion_et_authentification": "connexion authentifiée", "contraintes_unicite": "contraintes d'unicité",
            "index": "index", "comparaison_sources_base": "comptes identiques aux fichiers sources",
            "provenance_relations_documentaires": "provenance", "types_de_relation_connus": "types de relation classés",
            "unicite_identifiants": "unicité des identifiants", "orphelins": "orphelins justifiés",
            "connexions_non_presentees_comme_routes": "connexions non présentées comme routes",
            "segments_non_presentes_comme_routes": "segments non présentés comme routes",
            "idempotence_reimport": "idempotence du ré-import", "persistance_apres_redemarrage": "persistance",
            "requetes_scientifiques": "requêtes scientifiques exécutées"}
    st.markdown(f"**Validation de la base** ({val['date']}) : {val['statut']} — {len(ok)} contrôles réussis sur "
                f"{len(val['controles'])} : " + ", ".join(NOMS.get(k, k) for k in val["controles"]) + ".")
    if L.exploring():
        st.json({k: v["ok"] for k, v in val["controles"].items()})
        cons = pd.DataFrame(val["controles"]["contraintes_unicite"]["detail"])
        st.dataframe(cons, hide_index=True, width="stretch")
    L.source("neo4j/validation/validation_report.json (tools/neo4j_validate.py)")
except D.DataUnavailable as e:
    L.unavailable("Rapport de validation", e)

# ------------------------------------------------------------------------------------------ explorateur
st.markdown("#### 2. Explorer le voisinage d'une entité")
if g is None:
    st.info("L'explorateur interroge la base en direct : il est désactivé tant que Neo4j est indisponible.")
else:
    KEYS = {"Événement": ("HistoricalEvent", "event_id", "MATCH (e:HistoricalEvent) RETURN e.event_id AS k, e.event_id + ' — ' + e.label AS t ORDER BY k"),
            "Condition de testabilité": ("TestabilityCondition", "code", "MATCH (c:TestabilityCondition) RETURN c.code AS k, c.code + ' — ' + c.condition AS t ORDER BY k"),
            "Auteur antique": ("Author", "name", "MATCH (a:Author)<-[:WRITTEN_BY]-(:Source)<-[:IN_SOURCE]-() RETURN DISTINCT a.name AS k, a.name AS t ORDER BY k"),
            "Segment du récit": ("NarrativeSegment", "segment", "MATCH (s:NarrativeSegment) RETURN s.segment AS k, s.segment AS t ORDER BY k"),
            "Lieu d'un événement": ("Place", "place_id", "MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place) RETURN DISTINCT p.place_id AS k, p.title AS t ORDER BY t")}
    a, b, c, d = st.columns([1.2, 2, 0.8, 0.8])
    kind = a.selectbox("Type d'entité", list(KEYS))
    label, key, listq = KEYS[kind]
    opts = g.df(listq)
    item = b.selectbox("Entité", opts.t, index=0)
    depth = c.radio("Profondeur", (1, 2), horizontal=True)
    limit = d.slider("Chemins max.", 10, 120, 50, step=10)
    value = opts[opts.t == item].k.iloc[0]
    sub = g.subgraph(label, key, value, depth=depth, limit=limit)
    kinds = sorted({n["label"] for n in sub["nodes"]})
    shown = st.multiselect("Types de nœuds affichés", kinds, default=kinds)
    keep = {n["id"] for n in sub["nodes"] if n["label"] in shown}

    def name(n):
        p = n["props"]
        t = str(p.get("title") or p.get("label") or p.get("name") or p.get("citation") or p.get("cand_id")
                   or p.get("segment") or p.get("code") or p.get("obs_id") or p.get("event_id") or n["label"])
        return t if len(t) <= 40 else t[:39] + "…"

    nodes = {n["id"]: dict(label=name(n), group=n["label"],
                           hover="<br>".join(f"{k}: {str(v)[:70]}" for k, v in list(n["props"].items())[:8]))
             for n in sub["nodes"] if n["id"] in keep}
    edges = [(e["a"], e["b"], e["type"] if L.exploring() else "") for e in sub["edges"] if e["a"] in keep and e["b"] in keep]
    if nodes:
        fig = charts.graph_figure(nodes, edges, height=560, node_color=lambda gname: LABEL_COLORS.get(gname, theme.GRIS))
        st.plotly_chart(fig, width="stretch")
        st.caption(f"{len(nodes)} nœuds, {len(edges)} relations (sous-graphe borné à {limit} chemins de longueur ≤ {depth} ; "
                   "la base entière n'est jamais transférée au navigateur). Survoler un nœud affiche ses propriétés.")
        prov = pd.DataFrame([dict(de=nodes[e["a"]]["label"], relation=e["type"], vers=nodes[e["b"]]["label"],
                                  source=e["props"].get("source_id", "relation d'analyse"),
                                  citation=e["props"].get("citation") or "—")
                             for e in sub["edges"] if e["a"] in keep and e["b"] in keep])
        st.markdown("**Provenance des relations affichées**")
        st.dataframe(prov, hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ requêtes
st.markdown("#### 3. Requêtes scientifiques documentées")
cat = graph.catalog()
labels = [f"{q['id']} — {q['titre']}" for q in cat]
default = labels.index(next(x for x in labels if x.startswith("Q12")))
pick = st.selectbox("Requête", labels, index=default)
q = cat[labels.index(pick)]
st.markdown(f"**Question.** {q['question']}  \n**Fonctionnement.** {q['fonctionnement']}  \n**Limites.** {q['limites']}")
params = {}
if g is not None and q["id"] in ("Q12", "Q13"):
    codes = g.df("MATCH (c:TestabilityCondition) RETURN c.code AS code ORDER BY code").code.tolist()
    params["code"] = st.selectbox("Condition", codes, index=codes.index(q["params"]["code"]))
    if q["id"] == "Q13":
        params["auteur"] = st.selectbox("Auteur", ["Arrien", "Diodore de Sicile", "Plutarque"])
if g is not None and q["id"] == "Q16":
    evs = g.df("MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->() RETURN e.event_id AS k ORDER BY k").k.tolist()
    params["event_id"] = st.selectbox("Événement", evs, index=evs.index(q["params"]["event_id"]))
df, prov = graph.run_query(q["id"], **params)
with st.expander("Texte Cypher"):
    st.code(q["cypher"], language="cypher")
    if q.get("params"):
        st.caption("Paramètres (passés séparément, jamais concaténés) : " + json.dumps({**q.get("params", {}), **params}, ensure_ascii=False))
if df is None:
    st.warning(prov)
else:
    st.dataframe(df, hide_index=True, width="stretch")
    st.caption(f"{len(df)} lignes — {prov}")
    st.download_button("Exporter le résultat (CSV)", df.to_csv(index=False).encode("utf-8"),
                       file_name=f"{q['id']}.csv", mime="text/csv")
L.limits("Neo4j est ici un registre de provenance interrogeable : il ne calcule pas d'itinéraire et ne classe aucun "
         "lieu. Sa valeur est de rendre chaque affirmation du projet traçable jusqu'au passage de la source.")
