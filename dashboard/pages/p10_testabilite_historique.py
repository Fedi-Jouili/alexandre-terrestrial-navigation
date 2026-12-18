import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D, graph  # noqa: E402

L.page_header("Testabilité historique", "Les conditions d'un test d'optimalité, mesurées par E2, sont-elles réunies "
              "dans les sources sur la campagne ? Matrice révisée après recherche documentaire (v2).",
              natures=("historique", "synthetique"), question="Q4")

try:
    v1 = D.csv("availability", required=("code", "statut", "constat"))
    mat = D.csv("avail_v2", required=("code", "condition", "statut", "statut_v1", "nature", "couverture"))
    comp = D.csv("avail_components")
    obs = D.csv("unified_obs")
    seg = D.csv("seg_cov_v2")
    evc = D.csv("ev_cov_v2")
    req = D.csv("methods_req")
    cmp_ = D.csv("comparisons")
    dec = D.csv("decisions")
    div = D.csv("divisions")
    S = D.json_file("avail_summary")
    E2 = D.json_file("e2_summary")
except D.DataUnavailable as e:
    L.unavailable("Matrice de disponibilité", e)
    st.stop()

ORDER = ["Documenté", "Partiellement documenté", "Incertain", "Contradictoire", "Non documenté", "Non identifiable",
         "Hypothèse non vérifiable"]
COLORS = {"Documenté": theme.VERT, "Partiellement documenté": "#8DB580", "Incertain": theme.OR,
          "Contradictoire": "#B4432F", "Non documenté": theme.BRIQUE, "Non identifiable": theme.NUIT,
          "Hypothèse non vérifiable": theme.GRIS}
I = S["indicateurs"]  # noqa: E741
ret = obs[obs.statut_unification == "retenue"]

# ------------------------------------------------------------------------------------------- 0. indicateurs
st.markdown("#### 1. Ce que la recherche a apporté")
c = st.columns(5)
L.kpi(c[0], L.fr(len(ret), 0), "observations vérifiées retenues")
L.kpi(c[1], str(ret.auteur.nunique()), "auteurs antiques")
L.kpi(c[2], f"{I['C-seg']['segments_complets'] + I['C-seg']['segments_portions']}/24", "segments avec au moins une portion chiffrée")
L.kpi(c[3], f"{I['D']['episodes_couverts']}/25", "épisodes avec un indicateur de difficulté")
L.kpi(c[4], str(len(dec)), "décisions documentées (preuves vérifiées)")
L.reading(f"{S['doublons_signales']} doublons entre jeux sont signalés et non recomptés. Aucune note globale n'est "
          "calculée : chaque indicateur garde son propre dénominateur, justifié plus bas.")

# ------------------------------------------------------------------------------------------- 1. matrice interactive
st.markdown("#### 2. Matrice : statut de chaque condition, avant et après la révision")
codes = mat.code.tolist()
fig = go.Figure(go.Heatmap(
    z=[[ORDER.index(s) for s in mat.statut]], x=codes, y=["v2"], showscale=False,
    colorscale=[[i / 6, COLORS[k]] for i, k in enumerate(ORDER)], zmin=0, zmax=6,
    text=[[x.replace(" ", "<br>", 1) if len(x) > 12 else x for x in mat.statut]],          # libellés sur deux lignes (D-32)
    texttemplate="%{text}", textfont=dict(size=10, color="white"),
    customdata=[[f"{r.condition}<br>nature : {r.nature}<br>couverture : {r.couverture}<br>v1 : {r.statut_v1}"
                 for r in mat.itertuples()]], hovertemplate="<b>%{x}</b><br>%{customdata}<extra></extra>"))
fig.update_layout(height=190, margin=dict(l=10, r=10, t=10, b=10), xaxis=dict(side="top"))
st.plotly_chart(fig, width="stretch")
L.md_table([dict(code=r.code.replace("-", "‑"), condition=r.condition, **{"statut v1": r.statut_v1},
                 **{"statut v2": f"**{r.statut}**"}, nature=r.nature, couverture=r.couverture) for r in mat.itertuples()])
L.reading("Le vocabulaire distingue ce qui manque **dans les sources** (non documenté, partiellement documenté), ce "
          "qui est **incertain ou contradictoire**, ce qui ne peut **pas être identifié** même avec plus de textes "
          "(paramètres latents : préférences, options connues du décideur) et les **hypothèses de modèle** qu'aucune "
          "source ne peut tester. Un statut n'a été changé que sur preuve.")
L.source("Data/processed/availability_matrix_v2.csv (src/graphs/availability_v2.py) ; v1 conservée : availability_matrix.csv")

# ------------------------------------------------------------------------------------------- 2. filtres et couvertures
st.markdown("#### 3. Observations disponibles, par source et par condition")
f1, f2 = st.columns(2)
auteurs = sorted(ret.auteur.unique())
sel_a = f1.multiselect("Auteurs", auteurs, default=auteurs, placeholder="aucune sélection")
sel_c = f2.multiselect("Conditions", codes, default=[k for k in codes if k not in ("K", "U", "W")], placeholder="aucune sélection")
x = ret[ret.auteur.isin(sel_a)].assign(cond=ret.conditions.fillna("").str.split(";")).explode("cond")
x = x[x.cond.isin(sel_c)]
if len(x):
    t = x.groupby(["cond", "auteur", "nature_preuve"]).size().reset_index(name="observations")
    fig = px.bar(t, x="cond", y="observations", color="auteur", pattern_shape="nature_preuve",
                 category_orders=dict(cond=[k for k in codes if k in sel_c]), color_discrete_sequence=theme.SERIES)
    fig.update_layout(height=360, xaxis_title="condition", legend_title="auteur / preuve")
    st.plotly_chart(fig, width="stretch")
    k1, k2, k3 = st.columns(3)
    L.kpi(k1, L.fr(x.obs_id.nunique(), 0), "observations sélectionnées")
    L.kpi(k2, str(x.tradition.nunique()), "traditions représentées")
    L.kpi(k3, L.fr(int((x.nature_preuve == "indirecte").sum()), 0), "indicateurs indirects")
else:
    st.info("Aucune observation pour cette sélection : ce n'est pas une preuve d'inexistence, seulement l'absence "
            "dans les sources lues.")

g1, g2 = st.columns(2)
sc = seg.statut.value_counts().reindex(["coût complet documenté", "portions documentées", "indicateur indirect seulement",
                                       "non documenté"]).fillna(0).reset_index()
sc.columns = ["statut", "segments"]
fig = px.bar(sc, x="segments", y="statut", orientation="h", text="segments", color="statut",
             color_discrete_sequence=[theme.VERT, "#8DB580", theme.OR, theme.BRIQUE])
fig.update_layout(height=260, showlegend=False, yaxis_title="", title="C-seg : 24 segments narratifs")
g1.plotly_chart(fig, width="stretch")
ev = evc.melt(id_vars="event_id", value_vars=["D_total", "P_total"], var_name="critere", value_name="indicateurs")
ev["critere"] = ev.critere.map({"D_total": "D (difficulté)", "P_total": "P (économie)"})
fig = px.bar(ev, x="event_id", y="indicateurs", color="critere", barmode="group",
             color_discrete_sequence=[theme.BRIQUE, theme.OR])
fig.update_layout(height=260, title="D et P : indicateurs par épisode (25)", xaxis_title="")
g2.plotly_chart(fig, width="stretch")
if L.exploring():
    st.dataframe(seg, hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------- 3. nécessaire / disponible
st.markdown("#### 4. Information nécessaire, information disponible")
L.md_table([dict(code=r.code.replace("-", "‑"), nécessaire=r.information_necessaire,
                 disponible=r.information_disponible, dénominateur=r.justification_denominateur)
            for r in mat.itertuples()])

# ------------------------------------------------------------------------------------------- 4. absence / identification
st.markdown("#### 5. Absence de donnée ou impossibilité d'identification ?")
cc = comp.groupby(["code", "statut"]).size().reset_index(name="composantes")
fig = px.bar(cc, x="code", y="composantes", color="statut", color_discrete_map=COLORS,
             category_orders=dict(statut=ORDER, code=[k for k in codes if k in set(cc.code)]))
fig.update_layout(height=320, xaxis_title="condition", legend_title="statut de la composante")
st.plotly_chart(fig, width="stretch")
L.md_table(comp.rename(columns={"type_de_limite": "type de limite"}).to_dict("records"))
L.reading("Une même condition mêle souvent des composantes **documentées en partie** et une composante **non "
          "identifiable**. P en est l'exemple : les trésors sont chiffrés pour plusieurs épisodes, mais la valeur que "
          "le décideur attendait est un paramètre latent qu'aucune source n'observe.")

# ------------------------------------------------------------------------------------------- 5. preuves
st.markdown("#### 6. Les preuves d'une condition")
code = st.selectbox("Condition", codes, index=codes.index("D"),
                    format_func=lambda k: f"{k} — {mat.set_index('code').condition[k]}")
r = mat.set_index("code").loc[code]
st.markdown(f"**Statut v2 : {r.statut}** (v1 : {r.statut_v1}). {r.justification}  \n"
            f"**Conséquence pour le test** : {r.consequence}  \n**Recherches effectuées** : {r.recherches_effectuees}  \n"
            f"**Rôle mathématique** : {r.role}")
t1, t2, t3 = st.tabs(["Observations", "Concordances et contradictions", "Manques (Neo4j)"])
with t1:
    o = ret[ret.conditions.fillna("").str.split(";").apply(lambda v: code in v)]
    if code in ("G", "K", "W"):
        st.dataframe(dec[["did", "segment_decision", "choix", "option_retenue", "motif_rapporte", "sources",
                          "preuves_verifiees"]], hide_index=True, width="stretch")
    elif code == "U":
        st.dataframe(div[["uid", "cible", "division", "sources", "preuves_verifiees"]], hide_index=True, width="stretch")
    if len(o):
        st.dataframe(o[["obs_id", "auteur", "citation", "portee", "cible", "valeur", "unite", "qualificatif",
                        "nature_preuve", "repere"]], hide_index=True, width="stretch")
with t2:
    cx = cmp_[cmp_.condition == code]
    if len(cx):
        vc = cx.verdict.value_counts()
        st.markdown(" · ".join(f"**{k}** : {v}" for k, v in vc.items()))
        st.dataframe(cx[["groupe", "sujet", "a", "valeur_a", "b", "valeur_b", "ecart_relatif", "verdict", "independantes"]],
                     hide_index=True, width="stretch")
    else:
        st.info("Aucune grandeur de cette condition n'est donnée par deux sources comparables.")
with t3:
    df, prov = graph.run_query("Q20", code=code)
    if df is None:
        st.info(f"Lacunes (Neo4j) : {prov}.")
    else:
        st.dataframe(df, hide_index=True, width="stretch")
        st.caption(f"Requête Q20 — {prov}")

# ------------------------------------------------------------------------------------------- 6. conséquences
st.markdown("#### 7. Conséquences pour chaque méthode")
show = req[["methode", "description", "donnees_manquantes", "hypotheses_non_verifiees", "calculable_avec_les_sources"]]
L.md_table(show.rename(columns={"donnees_manquantes": "données manquantes", "hypotheses_non_verifiees":
                                "hypothèses non vérifiées", "calculable_avec_les_sources": "calculable ?"}).to_dict("records"))
x_ = I["X"]
L.md_table([
    dict(condition="C-A alternatives", exigence=f"≈ {L.fr(E2['C_A_chemins_pour_alpha_005'], 0)} chemins possibles connus",
         état="G non identifiable : α incalculable"),
    dict(condition="C-B précision", exigence=f"erreur ≤ {L.pct(E2['C_B_epsilon_max_80pct_necessaire'], 0)}",
         état=f"{I['B']['paires_contradictoires']} paires contradictoires, écart médian "
              f"{L.pct(I['B']['ecart_contradictions_median'], 0)} : au moins une source dépasse 5 %"),
    dict(condition="C-C données manquantes", exigence="au minimum le coût de toutes les alternatives (Cor. 4)",
         état=f"coût complet d'une option rejetée : 0/{I['C-alt']['decisions_documentees']} décisions"),
    dict(condition="C-D décisions", exigence=f"{E2['C_D_k_star_aire_le_10pct']} décisions indépendantes exploitables",
         état=f"{len(dec)} décisions documentées, 0 exploitable"),
])
L.reading(f"Indépendance des décisions : exigée seulement par les décisions multiples et le cumul des preuves. "
          "Additivité (H1) et un seul décideur (U) : exigés par toutes les méthodes telles qu'elles sont formulées. "
          "Préférences stables (W) : seulement T-WS et la région de poids ; T-PE ne les suppose pas. "
          f"Entre traditions dont l'indépendance est établie : {x_['concordances_independance_etablie']} concordances, "
          f"{x_['contradictions_independance_etablie']} contradictions.")

# ------------------------------------------------------------------------------------------- 7. bilan
st.markdown("#### 8. Avant / après, et ce qui est établi")
L.md_table([dict(code=r.code.replace("-", "‑"), avant=r.statut_v1, après=r.statut,
                 établi=r.ce_qui_est_etabli, **{"limite restante": r.limite}) for r in mat.itertuples()])
c1, c2 = st.columns(2)
c1.markdown("**Nous pouvons établir**\n"
            f"- où les sources chiffrent le trajet : coût complet de {I['C-seg']['segments_complets']} segments, "
            f"portions pour {I['C-seg']['segments_portions']} autres ;\n"
            f"- {len(dec)} choix d'itinéraire attestés et {len(div)} divisions de l'armée, preuves à l'appui ;\n"
            "- les vraies contradictions entre sources, distinguées des différences de contexte ;\n"
            "- qu'aucune méthode du projet n'est calculable avec ces sources, et pourquoi.")
c2.markdown("**Nous ne pouvons pas établir**\n"
            "- qu'Alexandre était optimal, ni qu'il ne l'était pas ;\n"
            "- les options qu'il connaissait, ni la valeur qu'il attachait aux lieux (paramètres latents) ;\n"
            "- une valeur, une difficulté ou un rang pour un lieu réel (ce que le projet s'interdit).")
L.limits("Lecture vérifiée mécaniquement (chaque extrait est retrouvé dans son texte), mais faite par un assistant "
         "d'IA : à relire par l'équipe. Quinte-Curce est lu en latin, sans les suppléments modernes (Freinsheim). "
         "Hérodote et Xénophon sont des indicateurs indirects (autres voyages, autres dates), jamais des itinéraires "
         "proposés. C'est un constat sur l'information disponible, pas un jugement sur Alexandre.")
