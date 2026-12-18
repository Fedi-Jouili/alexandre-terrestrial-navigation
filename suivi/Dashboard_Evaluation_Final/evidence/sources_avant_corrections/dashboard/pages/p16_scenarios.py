import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import logistics as S  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.logistics import networks as nw  # noqa: E402

L.page_header("Aide à la décision sur réseaux expérimentaux",
              "Neo4j → Cypher → modèle → solveur → résultats : comparer deux scénarios de déplacement sur un réseau "
              "abstrait enregistré dans le graphe", natures=("demonstration",), question="scénarios comparables")
L.limits("Les réseaux de cette page sont **expérimentaux et abstraits** (nœuds S, A, B, N07…) : aucun ne correspond à "
         "un lieu réel. Ils servent à démontrer le couplage graphe de connaissances – recherche opérationnelle ; ils "
         "ne décrivent pas l'armée d'Alexandre et ne recommandent aucun itinéraire réel.", title="Nature")

# ------------------------------------------------------------------------------------------ 1. connexion
etapes = []
mode = "neo4j"
try:
    t0 = time.perf_counter()
    reseaux = S.liste_reseaux("neo4j")
    etapes.append(("1. Connexion Neo4j", "réussie", f"{len(reseaux)} réseaux expérimentaux (requête Q31)", time.perf_counter() - t0))
except S.SolverUnavailable as err:
    st.error(f"Neo4j indisponible ({err}) : le couplage ne peut pas être démontré. Démarrer la base : "
             "`docker compose up -d neo4j`.")
    if not st.toggle("Utiliser les fichiers JSON (mode hors connexion, ne démontre pas le couplage)", value=False):
        st.stop()
    mode = "fichiers"
    reseaux = S.liste_reseaux("fichiers")
    etapes.append(("1. Connexion Neo4j", "ÉCHEC", "mode hors connexion choisi : fichiers JSON", 0.0))

ids = [r["net_id"] for r in reseaux]
lib = {r["net_id"]: f"{r['net_id']} — {r.get('nom') or r.get('role') or ''}" for r in reseaux}
net_id = st.selectbox("Réseau expérimental (lu dans Neo4j)", ids, index=ids.index("NET-SAISON") if "NET-SAISON" in ids else 0,
                      format_func=lib.get)
t0 = time.perf_counter()
try:
    d, mes = S.charger(net_id, mode)
except nw.DonneesInvalides as err:
    st.error(f"Données invalides ou absentes pour {net_id} : {err}. Aucune valeur n'est complétée.")
    st.stop()
etapes.append(("2. Requête Cypher" if mode == "neo4j" else "2. Lecture du fichier", "exécutée",
               f"{mes['source']} ; version du réseau : {mes.get('version', '—')}", mes["secondes_extraction"]))
etapes.append(("3. Données extraites", "validées",
               f"{len(d['noeuds'])} nœuds, {len(d['arcs'])} arcs, {len(d['zones'])} zones, "
               f"{sum(len(c['arcs']) for c in d['contraintes'])} contraintes saisonnières (SUBJECT_TO)", 0.0))
djson = json.dumps(d, sort_keys=True, ensure_ascii=False)

# ------------------------------------------------------------------------------------------ 2. fiche et contraintes
v = d["vehicule"]
c = st.columns(4)
L.kpi(c[0], f"{v['vitesse_km_j']:g} km/j", f"vitesse du véhicule ({v['nom']})")
L.kpi(c[1], f"{v['autonomie_eau_j']} j", "eau emportée (contrainte APPLIES_TO)")
L.kpi(c[2], f"{v['autonomie_vivres_j']} j", "vivres emportés (contrainte APPLIES_TO)")
L.kpi(c[3], f"{d['horizon']} j", "horizon de planification")
st.caption(f"{d['nom']}. {d['description']}")
with st.expander("Requêtes Cypher exécutées et données extraites", expanded=False):
    for k in ("reseau", "noeuds", "zones", "arcs", "contraintes"):
        st.code(nw.Q[k], language="cypher")
    st.dataframe(pd.DataFrame(d["arcs"]), hide_index=True, width="stretch")
    st.dataframe(pd.DataFrame(d["noeuds"]), hide_index=True, width="stretch")
cons = [dict(contrainte=x["c_id"], type=x["type"], description=x["description"], arc=leg, mois=", ".join(map(str, m)))
        for x in d["contraintes"] for leg, m in x["arcs"].items()]
if cons:
    st.markdown("**Contraintes saisonnières lues dans le graphe** (Leg -SUBJECT_TO-> Constraint -APPLIES_TO-> Vehicle)")
    st.dataframe(pd.DataFrame(cons), hide_index=True, width="stretch")
else:
    st.caption("Aucune contrainte saisonnière sur ce réseau (seulement les autonomies du véhicule).")

# ------------------------------------------------------------------------------------------ 3. deux scénarios
st.markdown("#### Comparer deux scénarios")
METHODES = ["étiquetage (programmation dynamique)", "PLNE (SCIP)"]


def reglages(col, k, defaut_mois):
    with col:
        st.markdown(f"**Scénario {k}**")
        mois = st.select_slider("mois de départ", list(range(1, 13)), defaut_mois, format_func=lambda m: lm.MOIS_FR[m - 1], key=f"m{k}")
        meth = st.radio("méthode", METHODES, key=f"meth{k}", horizontal=True)
        info = st.radio("information transmise au solveur", ["complète (graphe)", "incomplète (sans SUBJECT_TO saisonnier)"],
                        key=f"i{k}", horizontal=False)
        s = st.slider("facteur de neige s", 0.2, 1.0, 0.5, 0.1, key=f"s{k}")
        eps = st.number_input("budget ε de jours sans eau (−1 = sans limite)", -1, 30, -1, key=f"e{k}")
        att = st.checkbox("attente permise aux étapes", True, key=f"a{k}")
    p = dict(mois=mois, s=s, attente=att, epsilon=(math.inf if eps < 0 else float(eps)))
    return p, ("PLNE (SCIP)" if meth.startswith("PLNE") else "étiquetage"), info.startswith("complète")


cl, cr = st.columns(2)
p1, m1, c1 = reglages(cl, 1, int(d["mois"]))
p2, m2, c2 = reglages(cr, 2, 7)
t0 = time.perf_counter()
r1 = S.resoudre(djson, tuple(sorted(p1.items())), m1, c1)
r2 = S.resoudre(djson, tuple(sorted(p2.items())), m2, c2)
etapes.append(("4. Paramètres du modèle", "transmis", f"scénario 1 : {p1} ; scénario 2 : {p2}", 0.0))
etapes.append(("5. Résolution", "terminée", f"{m1} ({r1['secondes'] * 1000:.0f} ms) ; {m2} ({r2['secondes'] * 1000:.0f} ms)",
               time.perf_counter() - t0))


def ligne(r):
    if not r["faisable"]:
        return dict(faisable="non", arrivée="—", **{"jours sans eau": "—"}, attente="—", itinéraire="—")
    return dict(faisable="oui", arrivée=f"jour {r['arrivee']}", **{"jours sans eau": r["deficit"]},
                attente=f"{r['attente']} j", itinéraire=" → ".join(r["arcs"]))


comp = pd.DataFrame([dict(indicateur=k, **{"scénario 1": v1, "scénario 2": ligne(r2)[k]}) for k, v1 in ligne(r1).items()])
extra = []
for k, lab in (("R_hommes", "ressources, 1 000 hommes (t)"), ("R_chevaux", "ressources, 1 000 animaux (t)"),
               ("jours_neige", "jours de marche sous la neige")):
    extra.append(dict(indicateur=lab, **{"scénario 1": r1.get(k, "—"), "scénario 2": r2.get(k, "—")}))
st.dataframe(pd.concat([comp, pd.DataFrame(extra)]).astype(str), hide_index=True, width="stretch")
etapes.append(("6. Résultats", "affichés", f"scénario 1 : {'faisable' if r1['faisable'] else 'infaisable'} ; "
               f"scénario 2 : {'faisable' if r2['faisable'] else 'infaisable'}", 0.0))

# pourquoi les résultats diffèrent
expl = []
for k, (r, p, cpl) in enumerate(((r1, p1, c1), (r2, p2, c2)), start=1):
    if not cpl:
        rj = r.get("rejeu")
        if rj:
            expl.append(f"Scénario {k} : décidé SANS les contraintes saisonnières du graphe ; rejoué avec elles, le plan est "
                        f"**{'réalisable' if rj['realisable'] else 'irréalisable'}** ({rj['violations']} arc(s) fermé(s) emprunté(s), "
                        f"arrivée réelle jour {rj['arrivee_reelle']}).")
    if not r["faisable"]:
        expl.append(f"Scénario {k} infaisable. Causes par itinéraire : " + " ; ".join(
            f"{x['itineraire']} : {', '.join(x['causes'])}" for x in r.get("diagnostic", [])[:4]))
    elif r["attente"]:
        expl.append(f"Scénario {k} : {r['attente']} jour(s) d'attente pour profiter d'une fenêtre saisonnière.")
mois_ferm = {x["c_id"]: x for x in d["contraintes"] if x["type"] == "fermeture"}
if mois_ferm and p1["mois"] != p2["mois"]:
    expl.append("Les mois de départ diffèrent : les fermetures et la neige lues dans le graphe ne s'appliquent pas aux mêmes dates.")
if expl:
    L.reading("<br>".join(expl), title="Pourquoi les résultats diffèrent")
etapes.append(("7. Comparaison des scénarios", "expliquée", f"{len(expl)} élément(s) d'explication", 0.0))

# graphe du réseau et itinéraires
pos = {x["node_id"]: (x["x"], x["y"]) for x in d["noeuds"]}
fig = go.Figure()
ferm1 = {leg for x in d["contraintes"] if x["type"] == "fermeture" for leg, m in x["arcs"].items() if p1["mois"] in m}
for a in d["arcs"]:
    (x0, y0), (x1, y1) = pos[a["de"]], pos[a["vers"]]
    fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", showlegend=False, hoverinfo="text",
                             text=f"{a['leg_id']} : {a['km']:g} km",
                             line=dict(color=theme.BRIQUE if a["leg_id"] in ferm1 else "#C9C2B3", width=1.5,
                                       dash="dot" if a["leg_id"] in ferm1 else "solid")))
for r, color, name, w in ((r1, theme.NUIT, "itinéraire du scénario 1", 6), (r2, theme.OR, "itinéraire du scénario 2", 3)):
    if r["faisable"]:
        legs = {a["leg_id"]: a for a in d["arcs"]}
        xs, ys = [], []
        for leg in r["arcs"]:
            a = legs[leg]
            xs += [pos[a["de"]][0], pos[a["vers"]][0], None]
            ys += [pos[a["de"]][1], pos[a["vers"]][1], None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, line=dict(color=color, width=w)))
fig.add_trace(go.Scatter(x=[p[0] for p in pos.values()], y=[p[1] for p in pos.values()], mode="markers+text",
                         text=list(pos), textposition="top center", name="étapes",
                         marker=dict(size=14, color=[theme.VERT if x["eau"] == "oui" else (theme.GRIS if x["eau"] == "inconnu" else theme.BRIQUE)
                                                     for x in d["noeuds"]], line=dict(color="white", width=1))))
fig.update_layout(height=360, xaxis=dict(visible=False), yaxis=dict(visible=False), margin=dict(t=10, b=10),
                  legend=dict(orientation="h", y=-0.05))
st.plotly_chart(fig, width="stretch")
L.source("Graphe abstrait (pas une carte). Points : vert = eau disponible, gris = inconnue, rouge = absente. Pointillés "
         "rouges : arcs fermés au mois de départ du scénario 1 (contrainte lue dans Neo4j).")

with st.expander("Étapes réellement exécutées (chaîne Neo4j → Cypher → modèle → solveur → résultats)", expanded=True):
    st.dataframe(pd.DataFrame([dict(étape=e, état=s_, détail=dt, durée_ms=round(1000 * t, 1)) for e, s_, dt, t in etapes]),
                 hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ 4. compromis et front
st.markdown("#### Compromis multicritères et front exact (scénario 1, information complète)")
rows = S.compromis(djson, tuple(sorted({k: v_ for k, v_ in p1.items() if k != "epsilon"}.items())))
if rows:
    df = pd.DataFrame(rows)
    fig = go.Figure(go.Scatter(x=df.duree, y=df.deficit_eau, mode="markers",
                               marker=dict(size=[13 if e else 7 for e in df.efficace],
                                           color=[theme.VERT if e else (theme.BRIQUE if f else theme.GRIS)
                                                  for e, f in zip(df.efficace, df.fermetures)]),
                               text=df.itineraire, hovertemplate="%{text}<br>%{x} j ; %{y} j sans eau<extra></extra>"))
    fig.update_layout(height=300, xaxis_title="durée sans attente (jours)", yaxis_title="jours sans eau", margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
    L.source(f"{len(df)} itinéraires élémentaires ; vert : efficaces sur 5 critères (durée, jours sans eau, ressources "
             f"hommes et animaux, difficulté) ; rouge : empruntent un arc fermé ce mois-là. "
             f"Itinéraires efficaces : {int(df.efficace.sum())}, dont supportés (optimaux pour une somme pondérée) : "
             f"{int(df.supportee.sum())}.")
fr = S.front(djson, tuple(sorted({k: v_ for k, v_ in p1.items() if k != "epsilon"}.items())))
if fr:
    L.md_table([dict(point=i + 1, arrivée=f"jour {a}", **{"jours sans eau": dfc}, arcs=" → ".join(arcs))
                for i, (a, dfc, arcs) in enumerate(fr)])
    L.source("Front exact (arrivée, jours sans eau) par ε-contrainte (ε ← déficit − 1), avec attente.")

# ------------------------------------------------------------------------------------------ 5. sensibilité et dépôts
with st.expander("Sensibilité au mois de départ (scénario 1)", expanded=False):
    sa = pd.DataFrame(S.saisonnalite(djson, tuple(sorted({k: v_ for k, v_ in p1.items() if k != "mois"}.items()))))
    sa["mois"] = [lm.MOIS_FR[m - 1] for m in sa.mois]
    st.dataframe(sa, hide_index=True, width="stretch")
if len(d["arcs"]) <= 6 and not r1["faisable"]:
    ch = tuple(a["leg_id"] for a in sorted(d["arcs"], key=lambda a: a["leg_id"]))
    netv, _ = nw.vers_modele(d)
    paths = netv.chemins()
    if paths:
        dp = S.depots(djson, tuple(a.leg_id for a in paths[0]))
        pl = dp["pl"]
        st.markdown("#### Ravitaillement : PL des dépôts et dual (le chemin seul est infaisable)")
        if pl["faisable"]:
            st.markdown(f"Livraisons optimales : " + ", ".join(f"**{x:.1f} j** en {n}" for n, x in pl["livraisons"].items())
                        + f" ; coût {pl['cout']:.0f} jour·km.")
            L.md_table([dict(arc=a, **{"coût marginal d'un jour de besoin (jour·km)": f"{x:.0f}"}) for a, x in pl["duaux_besoin"].items()])
            L.md_table([dict(**{"dépôts autorisés": x["max_depots"]}, **{"coût (grand M)": f"{x['cout']:.0f}" if x["faisable"] else "infaisable"})
                        for x in dp["front"]])
        else:
            st.warning(f"Aucun dépôt ne suffit : arc(s) plus long(s) que l'autonomie : {', '.join(pl['arcs_trop_longs'])}.")

# ------------------------------------------------------------------------------------------ 6. enregistrer la route
if mode == "neo4j" and r1["faisable"]:
    if st.button("Enregistrer l'itinéraire du scénario 1 comme NetRoute dans Neo4j"):
        uid = f"{net_id}:DASH:{time.strftime('%Y%m%dT%H%M%S')}"
        S.enregistrer(net_id, uid, r1, {k: (str(v_) if isinstance(v_, float) and math.isinf(v_) else v_) for k, v_ in p1.items()})
        st.success(f"Route {uid} enregistrée (NetRoute -HAS_LEG-> NetLeg) ; requête Q35 de la page Neo4j.")
