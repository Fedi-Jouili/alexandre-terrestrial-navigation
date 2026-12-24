import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import data as D, graph, logistics as S  # noqa: E402
from src.logistics import model as lm, networks as nw  # noqa: E402

L.page_header("Neo4j et Cypher : le graphe de connaissances",
              "Le schéma du graphe de navigation terrestre, les requêtes qui fournissent les paramètres des "
              "modèles, et la provenance des données historiques", natures=("demonstration", "historique"),
              question="déplacement · étapes · itinéraires · segments · zones · contraintes")
L.reading("Neo4j **stocke** les données ; les requêtes **Cypher** les extraient pour le solveur, qui ne lit rien "
          "d'autre. Le schéma montre les types de nœuds et de relations ; les tableaux montrent ce qu'une requête "
          "renvoie au modèle ; la provenance relie chaque valeur historique au passage de source qui la justifie.",
          title="Comment lire cette page")
st.markdown("#### Preuve de la chaîne pour les tronçons d'Alexandre : Neo4j → Cypher → solveur → Neo4j")
from dashboard.services import alexandre as AX  # noqa: E402
from src.graphs import alexandre as GA  # noqa: E402
try:
    inv = AX.inventaire()
except RuntimeError as e:
    L.unavailable("Inventaire des tronçons", e)
else:
    k_ = st.columns(4)
    L.kpi(k_[0], f"{inv['troncons']}", "tronçons documentés (GeoScenario)")
    L.kpi(k_[1], L.fr(inv["etapes"], 0), "étapes du réseau (GEO_STEP)")
    L.kpi(k_[2], f"{inv['via']}", "étapes documentées imposables (VIA)")
    L.kpi(k_[3], f"{inv['solutions']}", "solutions calculées réécrites (GeoSolution)")
st.caption("Chaîne : Neo4j → Cypher → solveur exact → Neo4j → tableau de bord. La page « Les choix d'Alexandre » "
           "lit ces solutions et relance le solveur à la demande ; aucune entrée ne vient d'un fichier.")
with st.expander("Les trois requêtes Cypher : lecture du tronçon, lecture des étapes, écriture des solutions"):
    st.markdown("**Lecture du tronçon et de ses paramètres**")
    st.code(GA.Q_TRONCON.strip(), language="cypher")
    st.markdown("**Lecture des étapes du réseau** (heures de marche et de franchissement, altitude, mois secs)")
    st.code(GA.Q_ETAPES.strip(), language="cypher")
    st.markdown("**Écriture des solutions (a), (b), (c) dans le graphe**")
    st.code(GA.Q_SOLUTION.strip(), language="cypher")

LABEL_COLORS = {"Place": theme.VERT, "HistoricalEvent": theme.BRIQUE, "Source": theme.NUIT, "Author": "#2F7FA8",
                "Observation": theme.OR, "VerifiedObservation": "#C9A85E", "Passage": theme.GRIS,
                "NarrativeSegment": "#7A5C8E", "TestabilityCondition": "#B4432F", "HistoricalPeriod": "#8FA3A8"}
SUJET = ["DEPARTS_FROM", "ARRIVES_AT", "CROSSES", "SUBJECT_TO", "APPLIES_TO"]

s = graph.status()
g = graph.client()
if s["available"]:
    st.success(f"Base Neo4j {s['version']} ({s['edition']}) en service : {L.fr(s['nodes'], 0)} nœuds, "
               f"{L.fr(s['relationships'], 0)} relations. Les résultats ci-dessous sont calculés à la volée.")
else:
    exp = graph.export()
    st.error(f"Base Neo4j indisponible ({s['message']}). Démarrer : `docker compose up -d neo4j`. "
             + (f"En attendant, la page affiche l'export vérifié du {exp['date']} (résultats de la dernière "
                "validation), sans exploration interactive." if exp else "Aucun export vérifié n'est disponible."))

# ------------------------------------------------------------------------------------------ 1. correspondance
st.markdown("#### 1. Ce que contient le graphe")
if g is not None:
    comptes = dict(g.df("MATCH (n) UNWIND labels(n) AS l RETURN l, count(*) AS n").itertuples(index=False, name=None))
    origine_comptes = "base en service"
else:
    exp = graph.export()
    comptes = {r["type"]: r["n"] for r in exp["requetes"]["Q01"]["resultat"]} if exp else {}
    origine_comptes = f"export vérifié du {exp['date']}" if exp else "aucune source"


def n(lbl):
    return f"{lbl} ({L.fr(comptes[lbl], 0)})" if comptes.get(lbl) else f"{lbl} (0)"


L.md_table([
    dict(**{"élément": "système de déplacement",
            "historique (descriptif)": n("Army"), "expérimental (décision)": n("NetVehicle"),
            "contenu": "l'armée d'Alexandre ; la colonne en marche de chaque réseau abstrait (rythme, autonomies)"}),
    dict(**{"élément": "lieu ou étape",
            "historique (descriptif)": n("Place"), "expérimental (décision)": n("NetNode"),
            "contenu": "eau et vivres disponibles portés par l'étape"}),
    dict(**{"élément": "itinéraire",
            "historique (descriptif)": n("Route"), "expérimental (décision)": n("NetRoute"),
            "contenu": "itinéraires décrits par les sources ; routes calculées enregistrées à la demande"}),
    dict(**{"élément": "segment",
            "historique (descriptif)": n("Leg"), "expérimental (décision)": n("NetLeg"),
            "contenu": "longueur, altitude, zones traversées"}),
    dict(**{"élément": "zone climatique",
            "historique (descriptif)": n("WeatherZone"), "expérimental (décision)": n("NetZone"),
            "contenu": "climat moderne (NASA POWER) côté historique ; profils synthétiques côté expérimental"}),
    dict(**{"élément": "contraintes applicables",
            "historique (descriptif)": n("Constraint"), "expérimental (décision)": n("NetConstraint"),
            "contenu": "contraintes PHYSIQUES et SAISONNIÈRES (fermetures, neige, autonomies), pas des règles juridiques"}),
])
st.caption(f"Comptes issus de {origine_comptes}. Extrait du schéma de navigation.")
st.markdown("**Du schéma maritime au schéma terrestre** (tronçons d'Alexandre)")
L.md_table([
    {"schéma maritime": "Ship (navire)", "schéma terrestre": f"{n('Army')} ; rythme de marche dans {n('GeoParameters')}",
     "rôle": "le système qui se déplace et sa vitesse de référence (30 km/j, ORBIS)"},
    {"schéma maritime": "Port", "schéma terrestre": f"{n('Place')} (DEPARTS_FROM, ARRIVES_AT, VIA)",
     "rôle": "départ, arrivée et étapes nommées par la source"},
    {"schéma maritime": "Route", "schéma terrestre": f"{n('GeoScenario')} → {n('GeoSolution')}",
     "rôle": "trajet documenté, puis itinéraires calculés (a), (b) réécrits dans le graphe"},
    {"schéma maritime": "Leg", "schéma terrestre": f"relation GEO_STEP ; {n('GeoSegment')}",
     "rôle": "étape du réseau : heures de marche, altitude, gués ; géométrie du tracé"},
    {"schéma maritime": "WeatherZone", "schéma terrestre": n("ClimateCell"),
     "rôle": "normales climatiques mensuelles (température, pluie, neige)"},
    {"schéma maritime": "Regulation", "schéma terrestre": f"règles de neige et de fermeture des cols dans "
                                                         f"{n('GeoParameters')}",
     "rôle": "contraintes physiques et saisonnières, pas des règles juridiques"},
])
with st.expander("Validation du solveur (annexe) · paramètres, étapes et requête des arcs"):
    st.write(" · ".join(n(k) for k in ("GeoScenario", "GeoParameters", "ClimateCell", "GeoSegment", "GeoSolution")))
    st.write("Chaque scénario partage des lieux identifiés avec le volet documentaire. Les étapes GEO_STEP "
             "portent leurs propres durées. Cypher déduit les mois fermés à partir de la neige et de l’altitude. "
             "La page Cartographie restitue les segments du parcours calculé.")
    from src.graphs import civil
    st.code(civil.Q_ARCS, language="cypher")

# ------------------------------------------------------------------------------------------ 2. relations et schéma
st.markdown("#### 2. Les cinq relations et le schéma de navigation")
if g is not None:
    rel = g.df("MATCH (a)-[r]->(b) WHERE type(r) IN $t RETURN type(r) AS relation, labels(a)[0] AS de, labels(b)[0] AS vers, "
               "count(*) AS n ORDER BY relation, n DESC", t=SUJET)
    cnt = {(r.relation, r.de, r.vers): int(r.n) for r in rel.itertuples()}
else:
    rel, cnt = None, {}


def schema(prefixe: str, titre: str):
    lab = (lambda x: f"Net{x}") if prefixe == "Net" else (lambda x: x)
    veh, nod, cons_ = ("NetVehicle", "NetNode", "NetConstraint") if prefixe == "Net" else ("Army", "Place", "Constraint")
    leg, zone, route = lab("Leg"), lab("Zone") if prefixe == "Net" else "WeatherZone", lab("Route")
    pos = {route: (0, 2.4), leg: (2, 1.2), nod: (0, 0), zone: (2, -0.9), cons_: (4, 1.2), veh: (4, 2.6)}

    def e(r, a, b):
        k = cnt.get((r, a, b))
        return f"{r} ({L.fr(k, 0)})" if k else r
    nodes = {k: dict(label=f"{k} ({L.fr(comptes.get(k, 0), 0)})", group=k, pos=p, hover=k) for k, p in pos.items()}
    edges = [(leg, nod, e("DEPARTS_FROM", leg, nod) + " · " + e("ARRIVES_AT", leg, nod)), (leg, zone, e("CROSSES", leg, zone)),
             (leg, cons_, e("SUBJECT_TO", leg, cons_)), (cons_, veh, e("APPLIES_TO", cons_, veh)), (route, leg, "HAS_LEG")]
    fig = charts.graph_figure(nodes, edges, height=330, node_color=lambda _: theme.NUIT if prefixe == "Net" else theme.VERT)
    fig.update_layout(title=dict(text=titre, font=dict(size=14)), showlegend=False, margin=dict(l=10, r=10, t=36, b=10),
                      xaxis=dict(visible=False, range=[-1.2, 5.6]), yaxis=dict(visible=False, range=[-1.5, 3.1]))
    return fig


s1, s2 = st.columns(2)
s1.plotly_chart(schema("Net", "Espace expérimental (décision)"), width="stretch")
s2.plotly_chart(schema("", "Espace historique (descriptif)"), width="stretch")
if rel is not None:
    st.dataframe(rel, hide_index=True, width="stretch", height=260)
    st.caption("Comptes calculés sur la base en service. Aucune relation ne relie l'espace expérimental (Net*) à l'espace "
               "historique.")
else:
    st.caption("Comptes par paire d'étiquettes : non disponibles hors connexion (l'export vérifié ne contient que les "
               "comptes par type).")

# ------------------------------------------------------------------------------------------ 3. sous-graphe représentatif
st.markdown("#### 3. Un réseau expérimental tel qu'il est stocké (sous-graphe interactif)")
reseaux = [m["net_id"] for m in nw.manifeste()]
net_id = st.selectbox("réseau", reseaux, index=reseaux.index("NET-SAISON") if "NET-SAISON" in reseaux else 0, key="sg_reseau")
if g is not None:
    d, mes = S.charger(net_id, "neo4j")
    st.caption(f"Lu dans Neo4j par les 5 requêtes Cypher du modèle ({mes['secondes_extraction'] * 1000:.0f} ms ; version {mes.get('version', '—')}).")
else:
    d = nw.lire_fichier(net_id)
    st.caption("Hors connexion : réseau lu dans son fichier JSON (même contenu que dans Neo4j, empreinte SHA-256 vérifiée).")
pos = {x["node_id"]: (float(x["x"]) * 3, float(x["y"]) * 2) for x in d["noeuds"]}
xs = [p[0] for p in pos.values()] or [0]
fig = go.Figure()
legs = {}
for a in d["arcs"]:
    (x0, y0), (x1, y1) = pos[a["de"]], pos[a["vers"]]
    legs[a["leg_id"]] = ((x0 + x1) / 2, (y0 + y1) / 2)
    fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", line=dict(color="#C9C2B3", width=1.4), hoverinfo="skip",
                             showlegend=False))
zx = {z["zone_id"]: (min(xs) + i * (max(xs) - min(xs) + 1) / max(1, len(d["zones"])), min(p[1] for p in pos.values()) - 2.2)
      for i, z in enumerate(d["zones"])}
cx = {c_["c_id"]: (min(xs) + i * (max(xs) - min(xs) + 1) / max(1, len(d["contraintes"])), max(p[1] for p in pos.values()) + 2.2)
      for i, c_ in enumerate(d["contraintes"])}
vx = (max(xs) + 2, max(p[1] for p in pos.values()) + 3.4)


def segs(paires, color, dash, nom):
    X, Y = [], []
    for (a, b) in paires:
        X += [a[0], b[0], None]
        Y += [a[1], b[1], None]
    if X:
        fig.add_trace(go.Scatter(x=X, y=Y, mode="lines", name=nom, line=dict(color=color, width=1.3, dash=dash), hoverinfo="skip"))


segs([(legs[a["leg_id"]], zx[z]) for a in d["arcs"] for z in a["zones"] if z in zx], "#7FA7C9", "dot", "CROSSES (segment → zone)")
segs([(legs[l_], cx[c_["c_id"]]) for c_ in d["contraintes"] for l_ in c_["arcs"] if l_ in legs], theme.BRIQUE, "dash",
     "SUBJECT_TO (segment → contrainte)")
segs([(cx[c_["c_id"]], vx) for c_ in d["contraintes"]], theme.OR, "solid", "APPLIES_TO (contrainte → colonne en marche)")


def hov(p):
    return "<br>".join(f"{k} : {str(v)[:60]}" for k, v in p.items() if k not in ("uid",))


fig.add_trace(go.Scatter(x=[p[0] for p in pos.values()], y=[p[1] for p in pos.values()], mode="markers+text", name="NetNode (étape)",
                         text=list(pos), textposition="middle center", textfont=dict(color="white", size=10),
                         marker=dict(size=24, color=theme.NUIT), hovertext=[hov(x) for x in d["noeuds"]],
                         hovertemplate="<b>NetNode</b><br>%{hovertext}<extra></extra>"))
fig.add_trace(go.Scatter(x=[p[0] for p in legs.values()], y=[p[1] for p in legs.values()], mode="markers+text", name="NetLeg (segment)",
                         text=list(legs), textposition="top center", textfont=dict(size=10, color=theme.GRIS),
                         marker=dict(size=11, color="#B39457", symbol="diamond"),
                         hovertext=[hov(a) + "<br>DEPARTS_FROM / ARRIVES_AT : " + f"{a['de']} → {a['vers']}" for a in d["arcs"]],
                         hovertemplate="<b>NetLeg</b><br>%{hovertext}<extra></extra>"))
if zx:
    fig.add_trace(go.Scatter(x=[p[0] for p in zx.values()], y=[p[1] for p in zx.values()], mode="markers+text", name="NetZone (zone)",
                             text=list(zx), textposition="bottom center", marker=dict(size=18, color="#7FA7C9", symbol="square"),
                             hovertext=[f"{z['nom']}<br>Tmax mensuelles : {', '.join(f'{t:g}' for t in z['tmax'])}" for z in d["zones"]],
                             hovertemplate="<b>NetZone</b><br>%{hovertext}<extra></extra>"))
if cx:
    fig.add_trace(go.Scatter(x=[p[0] for p in cx.values()], y=[p[1] for p in cx.values()], mode="markers+text",
                             name="NetConstraint (contrainte)", text=list(cx), textposition="top center",
                             marker=dict(size=16, color=theme.BRIQUE, symbol="triangle-up"),
                             hovertext=[f"type : {c_['type']}<br>{c_['description']}<br>arcs et mois : "
                                        + "; ".join(f"{k} {v}" for k, v in c_["arcs"].items()) for c_ in d["contraintes"]],
                             hovertemplate="<b>NetConstraint</b><br>%{hovertext}<extra></extra>"))
fig.add_trace(go.Scatter(x=[vx[0]], y=[vx[1]], mode="markers+text", name="NetVehicle (colonne en marche)", text=["colonne"],
                         textposition="top center", marker=dict(size=20, color=theme.OR, symbol="star"),
                         hovertext=[hov(d["vehicule"])], hovertemplate="<b>NetVehicle</b><br>%{hovertext}<extra></extra>"))
fig.update_layout(height=520, xaxis=dict(visible=False), yaxis=dict(visible=False), margin=dict(l=10, r=10, t=10, b=10),
                  legend=dict(orientation="h", y=-0.04), plot_bgcolor="white")
st.plotly_chart(fig, width="stretch")
L.source("Survoler un nœud affiche ses propriétés. Disposition : étapes selon leurs coordonnées abstraites, segments au "
         "milieu de leurs extrémités, zones en bas, contraintes en haut, colonne en marche à droite.")
t1, t2, t3, t4 = st.tabs(["Propriétés", "Relations et contraintes", "Provenance", "Requêtes Cypher"])
with t1:
    typ = st.radio("type de nœud", ["NetNode", "NetLeg", "NetZone", "NetConstraint", "NetVehicle"], horizontal=True, key="sg_type")
    src = {"NetNode": d["noeuds"], "NetLeg": d["arcs"], "NetZone": d["zones"],
           "NetConstraint": [dict(c_id=c_["c_id"], type=c_["type"], description=c_["description"], valeur=c_.get("valeur"))
                             for c_ in d["contraintes"]], "NetVehicle": [d["vehicule"]]}[typ]
    st.dataframe(pd.DataFrame(src).astype(str), hide_index=True, width="stretch")
with t2:
    EFFET = {"fermeture": "active : arc interdit ces mois-là", "neige": "active : vitesse × s ces mois-là",
             "chaleur": "informative (la consommation d'eau suit la température de la zone)",
             "autonomie_eau": "informative (valeur lue dans la colonne)", "autonomie_vivres": "informative (valeur lue dans la colonne)"}
    st.dataframe(pd.DataFrame([dict(relation="SUBJECT_TO", segment=leg, contrainte=c_["c_id"], type=c_["type"],
                                    mois=", ".join(map(str, m)), **{"effet dans le modèle": EFFET.get(c_["type"], "non utilisée")})
                               for c_ in d["contraintes"] for leg, m in c_["arcs"].items()]
                              + [dict(relation="DEPARTS_FROM / ARRIVES_AT", segment=a["leg_id"], contrainte="—", type="—",
                                      mois="—", **{"effet dans le modèle": f"{a['de']} → {a['vers']}, {a['km']:g} km"}) for a in d["arcs"]]),
                 hide_index=True, width="stretch")
with t3:
    man = {m["net_id"]: m for m in nw.manifeste()}[net_id]
    st.markdown(f"Réseau généré par le projet puis importé dans Neo4j ; empreinte SHA-256 de sa version de référence "
                f"`{man['sha256'][:16]}…` ; nature : {d.get('nature', '—')}. Chaque contrainte porte sa description ; une contrainte ajoutée par la mise à "
                "jour dynamique porte son auteur, sa date et son motif (page Couplage).")
with t4:
    for k in ("reseau", "noeuds", "zones", "arcs", "contraintes"):
        st.code(nw.Q[k], language="cypher")

# ------------------------------------------------------------------------------------------ 4. requête → paramètres
st.markdown("#### 4. De la requête Cypher aux paramètres du modèle M1")
mois = st.select_slider("mois de départ", list(range(1, 13)), int(d["mois"]), format_func=lambda m: lm.MOIS_FR[m - 1], key="sg_mois")
net, b = nw.vers_modele(d)
sc = nw.scenario_defaut(d, mois=mois)
ferm = {leg: m for c_ in d["contraintes"] if c_["type"] == "fermeture" for leg, m in c_["arcs"].items()}
neige = {leg: m for c_ in d["contraintes"] if c_["type"] == "neige" for leg, m in c_["arcs"].items()}
rows = []
for a in net.arcs:
    rows.append({"segment (NetLeg)": a.leg_id, "de → vers (DEPARTS_FROM, ARRIVES_AT)": f"{a.de} → {a.vers}",
                 "km (propriété)": f"{a.ortho_km:g}", "mois fermés (SUBJECT_TO)": ", ".join(map(str, ferm.get(a.leg_id, []))) or "—",
                 "mois de neige (SUBJECT_TO)": ", ".join(map(str, neige.get(a.leg_id, []))) or "—",
                 f"durée τ au départ en {lm.MOIS_FR[mois - 1]} (jours)": lm.duree_arc(a, sc, b, 0),
                 "ouvert ce mois-là": "non" if a.ferme(mois) else "oui"})
st.dataframe(pd.DataFrame(rows).astype(str), hide_index=True, width="stretch")
L.reading(f"C'est exactement ce que reçoit le solveur : τ = ⌈km / (v × s)⌉ avec v = {b.vitesse:g} km/j, rythme de "
          "la colonne en marche lu dans le graphe, et s = 0,5 les mois de neige lus dans SUBJECT_TO ; un arc fermé est retiré les mois indiqués. "
          "Modifier une contrainte dans Neo4j change ce tableau, puis la solution (page Couplage).", title="Lecture")

# ------------------------------------------------------------------------------------------ 5. validation, comptes
st.markdown("#### 5. Validation de la base et comptes par type")
c1, c2 = st.columns(2)
for col, qid, what in ((c1, "Q01", "Nœuds par type"), (c2, "Q02", "Relations par type")):
    df, prov = graph.run_query(qid)
    col.markdown(f"**{what}**")
    if df is not None:
        col.dataframe(df, hide_index=True, width="stretch", height=300)
        col.caption(prov)
try:
    val = D.json_file("neo4j_validation")
    ok = [k for k, v in val["controles"].items() if v["ok"]]
    st.markdown(f"**Validation de la base** ({val['date']}) : {val['statut']} — {len(ok)} contrôles réussis sur "
                f"{len(val['controles'])} (connexion, contraintes d'unicité, comptes identiques aux fichiers sources, "
                "provenance, idempotence du ré-import, persistance, séparation historique / expérimental…).")
    if L.exploring():
        st.json({k: v["ok"] for k, v in val["controles"].items()})
    L.source("rapport de validation de la base (contrôles automatiques avec réimport)")
except D.DataUnavailable as e:
    L.unavailable("Rapport de validation", e)

# ------------------------------------------------------------------------------------------ 6. provenance historique
st.markdown("#### 6. Provenance historique : explorer le voisinage d'une entité")
if g is None:
    st.info("L'explorateur interroge la base en direct : il est désactivé tant que Neo4j est indisponible.")
else:
    KEYS = {"Événement": ("HistoricalEvent", "event_id", "MATCH (e:HistoricalEvent) RETURN e.event_id AS k, e.event_id + ' — ' + e.label AS t ORDER BY k"),
            "Condition de testabilité": ("TestabilityCondition", "code", "MATCH (c:TestabilityCondition) RETURN c.code AS k, c.code + ' — ' + c.condition AS t ORDER BY k"),
            "Auteur antique": ("Author", "name", "MATCH (a:Author)<-[:WRITTEN_BY]-(:Source)<-[:IN_SOURCE]-() RETURN DISTINCT a.name AS k, a.name AS t ORDER BY k"),
            "Segment du récit": ("NarrativeSegment", "segment", "MATCH (s:NarrativeSegment) RETURN s.segment AS k, s.segment AS t ORDER BY k"),
            "Lieu d'un événement": ("Place", "place_id", "MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place) RETURN DISTINCT p.place_id AS k, p.title AS t ORDER BY t")}
    a, b_, c_, d_ = st.columns([1.2, 2, 0.8, 0.8])
    kind = a.selectbox("Type d'entité", list(KEYS))
    label, key, listq = KEYS[kind]
    opts = g.df(listq)
    item = b_.selectbox("Entité", opts.t, index=0)
    depth = c_.radio("Profondeur", (1, 2), horizontal=True)
    limit = d_.slider("Chemins max.", 10, 120, 50, step=10)
    value = opts[opts.t == item].k.iloc[0]
    sub = g.subgraph(label, key, value, depth=depth, limit=limit)
    kinds = sorted({n_["label"] for n_ in sub["nodes"]})
    shown = st.multiselect("Types de nœuds affichés", kinds, default=kinds, placeholder="aucun type")
    keep = {n_["id"] for n_ in sub["nodes"] if n_["label"] in shown}

    def name(n_):
        p = n_["props"]
        t = str(p.get("title") or p.get("label") or p.get("name") or p.get("citation") or p.get("cand_id")
                or p.get("segment") or p.get("code") or p.get("obs_id") or p.get("event_id") or n_["label"])
        return t if len(t) <= 40 else t[:39] + "…"

    nodes = {n_["id"]: dict(label=name(n_), group=n_["label"],
                            hover="<br>".join(f"{k}: {str(v)[:70]}" for k, v in list(n_["props"].items())[:8]))
             for n_ in sub["nodes"] if n_["id"] in keep}
    edges = [(e["a"], e["b"], e["type"] if L.exploring() else "") for e in sub["edges"] if e["a"] in keep and e["b"] in keep]
    if nodes:
        fig = charts.graph_figure(nodes, edges, height=520, node_color=lambda gname: LABEL_COLORS.get(gname, theme.GRIS))
        st.plotly_chart(fig, width="stretch")
        st.caption(f"{len(nodes)} nœuds, {len(edges)} relations (sous-graphe borné à {limit} chemins de longueur ≤ {depth} ; "
                   "la base entière n'est jamais transférée au navigateur). Survoler un nœud affiche ses propriétés.")
        prov = pd.DataFrame([dict(de=nodes[e["a"]]["label"], relation=e["type"], vers=nodes[e["b"]]["label"],
                                  source=e["props"].get("source_id", "relation d'analyse"),
                                  citation=e["props"].get("citation") or "—")
                             for e in sub["edges"] if e["a"] in keep and e["b"] in keep])
        st.markdown("**Provenance des relations affichées**")
        st.dataframe(prov, hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ 7. requêtes documentées
st.markdown("#### 7. Requêtes scientifiques documentées")
cat = graph.catalog()
labels = [f"{q['id']} — {q['titre']}" for q in cat]
default = labels.index(next(x for x in labels if x.startswith("Q31")))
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
L.limits("Neo4j n'est pas un solveur : il fournit les données et leur provenance. Sa valeur pour la décision est "
         "structurelle (contraintes typées, reliées aux segments et à la colonne en marche ; mise à jour sans modifier le code) ; à "
         "information égale, il donne les mêmes solutions que des fichiers (page Couplage).")
