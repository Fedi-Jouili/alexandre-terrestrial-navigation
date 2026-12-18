import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
from plotly.subplots import make_subplots  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D, lab  # noqa: E402

L.page_header("Incertitude et analyse de sensibilité", "Que reste-t-il d'un test quand les valeurs ne sont connues "
              "qu'approximativement, ou pas du tout ?", natures=("demonstration", "synthetique"), question="Q3")

st.markdown("#### 1. Efficacité possible et nécessaire")
st.markdown("Quand chaque paramètre n'est connu que dans un **intervalle**, un chemin est :\n"
            "- **nécessairement efficace (N)** s'il est efficace pour toutes les valeurs possibles ;\n"
            "- **possiblement efficace (P)** s'il l'est pour au moins une ;\n"
            "- **nécessairement dominé (D)** s'il n'est efficace pour aucune.")
st.latex(r"\textbf{Proposition 1.}\quad p\ \text{possiblement efficace}\iff p\in E\big(\theta^{+}(p)\big),\qquad "
         r"p\ \text{nécessairement efficace}\iff p\in E\big(\theta^{-}(p)\big)")
st.markdown("où $\\theta^{+}(p)$ est le scénario le plus favorable à $p$ (valeur haute et difficulté basse sur ses "
            "sommets, coût bas sur ses arcs, l'inverse ailleurs) et $\\theta^{-}(p)$ le plus défavorable. Deux "
            "calculs suffisent au lieu d'une infinité. **Hypothèses** : H1 critères additifs ; H2 chaque paramètre "
            "n'agit que sur un critère, dans un sens connu ; H3 intervalles indépendants (une « boîte ») ; H4 ensemble "
            "des chemins fixe ; H5 normalisation fixe (pour les régions de poids). C'est une adaptation de résultats "
            "classiques sur les données par intervalles, pas une nouveauté revendiquée.")
L.limits("Contre-exemples vérifiés quand une hypothèse tombe : (a) paramètres liés (H3) — la boîte peut déclarer un "
         "chemin « possible » alors qu'il est toujours dominé ; (b) biais d'échelle commun — un facteur inconnu commun "
         "à tous les coûts ne change pas les verdicts exacts, mais la boîte se trompe ; (c) normalisation dépendant des "
         "valeurs (H5) — les régions de poids peuvent rétrécir dans le scénario « favorable ».",
         title="Hypothèses et contre-exemples")

st.markdown("#### 2. Démonstration sur le graphe jouet")
c1, c2 = st.columns([1, 1.3])
with c1:
    eps = st.slider("Incertitude relative ε (chaque valeur est connue à ±ε près)", 0.0, 0.6, 0.15, 0.01)
    unc = st.multiselect("Paramètres incertains", ["P", "D", "C"], default=["P", "D", "C"], placeholder="aucune sélection")
    st.caption("Boîte symétrique autour de la vraie valeur : les hypothèses H1–H4 sont vérifiées par construction, la "
               "démonstration est donc mathématiquement valide. Ce ne sont pas des incertitudes historiques estimées.")
ver = pd.DataFrame(lab.toy_verdicts(round(eps, 4), tuple(unc)))
with c2:
    st.dataframe(ver.assign(verdict=ver.verdict.map({"N": "N — nécessairement efficace", "P": "P — possible seulement",
                                                     "D": "D — nécessairement dominé"})),
                 hide_index=True, width="stretch")
grid = np.round(np.arange(0, 0.61, 0.02), 2)
curve = pd.DataFrame([dict(eps=e, **pd.Series([r["verdict"] for r in lab.toy_verdicts(float(e), tuple(unc))]).value_counts()
                           .reindex(["N", "P", "D"]).fillna(0).astype(int).to_dict()) for e in grid])
fig = go.Figure()
for v, color, lab_ in (("N", theme.VERT, "nécessairement efficaces"), ("P", theme.OR, "possibles seulement"),
                       ("D", theme.BRIQUE, "nécessairement dominés")):
    fig.add_trace(go.Scatter(x=curve.eps, y=curve[v], mode="lines", stackgroup="v", name=lab_, line=dict(color=color)))
fig.add_vline(x=eps, line=dict(color=theme.NUIT, dash="dash"))
fig.update_layout(height=360, xaxis_title="ε", yaxis_title=f"chemins (sur {len(ver)})", title="Verdicts selon le niveau d'incertitude",
                  legend=dict(orientation="h", y=1.12))
st.plotly_chart(fig, width="stretch")
v0 = pd.Series([r["verdict"] for r in lab.toy_verdicts(0.0, tuple(unc))]).value_counts()
L.reading(f"À ε = 0, les verdicts coïncident avec l'efficacité exacte ({int(v0.get('N', 0))} chemins N, "
          f"{int(v0.get('D', 0))} D). Quand ε grandit, les certitudes disparaissent : les chemins passent en "
          "« possible », et le test perd son pouvoir de discrimination.")

try:
    U = D.csv("e2_uncertainty", required=("scenario", "bloc", "N", "alpha_R1_pos", "alpha_R1_nec", "beta_OWS_nec", "beta_MY_nec"))
    S = D.json_file("e2_summary")
except D.DataUnavailable as e:
    L.unavailable("Résultats sous incertitude", e)
    st.stop()
Up = U[U.bloc == "principal"].copy()
st.markdown(f"#### 3. Ce que montrent les {L.fr(int(Up.N.max()), 0)} instances principales d'E2")
fam = [("I1_e", "ε : erreur relative de mesure"), ("I2inf_m", "m : part de P et D manquants (sans borne)"),
       ("I3_k", "κ : coût connu seulement à un facteur près")]
fig = make_subplots(rows=1, cols=3, shared_yaxes=True, subplot_titles=[f[1] for f in fam])
series = [("beta_OWS_nec", "optimisateur jugé N", theme.NUIT, "solid"), ("beta_MY_nec", "myope jugé N", theme.OR, "solid"),
          ("alpha_R1_nec", "hasard jugé N", theme.BRIQUE, "dash"), ("alpha_R1_pos", "hasard jugé possible", theme.BRIQUE, "dot")]
for j, (pre, _) in enumerate(fam, start=1):
    g = Up[Up.scenario.str.startswith(pre)].copy()
    g["x"] = g.scenario.str.replace(pre, "", regex=False).astype(float)
    g = g.sort_values("x")
    for col, lab_, color, dash in series:
        fig.add_trace(go.Scatter(x=g.x, y=g[col], mode="lines+markers", name=lab_, line=dict(color=color, dash=dash),
                                 showlegend=j == 1), row=1, col=j)
fig.update_layout(height=430, yaxis_tickformat=".0%", legend=dict(orientation="h", y=-0.18),
                  title="Part des chemins jugés nécessairement efficaces ou possibles")
st.plotly_chart(fig, width="stretch")
row = lambda sc: Up[Up.scenario == sc].iloc[0]  # noqa: E731
L.reading(f"**Précision** : un optimisateur n'est reconnu comme nécessairement efficace que dans "
          f"{L.pct(row('I1_e0.05').beta_OWS_nec)} des cas à ±5 %, {L.pct(row('I1_e0.1').beta_OWS_nec)} à ±10 % : il faut "
          f"des mesures à ±{L.pct(S['C_B_epsilon_max_80pct_necessaire'], 0)} près pour en reconnaître 80 % (C-B). "
          f"**Verdict « possible »** : à ±50 %, {L.pct(row('I1_e0.5').alpha_R1_pos)} des chemins tirés au hasard sont "
          "« possiblement optimaux » : ce verdict ne discrimine plus rien. **Sans valeur ni difficulté** (m = 1, "
          "identique à κ = 1), « nécessairement efficace » veut seulement dire « le moins cher » (Corollaire 4) : "
          f"l'optimisateur tombe sur le chemin le moins cher dans {L.pct(row('I2inf_m1.0').beta_OWS_nec)} des cas, le "
          "hasard rarement ; le LR reste élevé, mais il ne teste plus aucun compromis.")
if L.exploring():
    st.dataframe(Up, hide_index=True, width="stretch")
L.limits("Les niveaux d'incertitude (ε, m, κ) sont des scénarios expérimentaux, pas des estimations de l'incertitude "
         "des sources antiques ; les valeurs manquantes y sont tirées au hasard, ce qui n'est pas le cas dans les "
         "textes.")
L.source("results/v2/e2/analysis/incertitude_verdicts.csv (bloc principal) ; démonstration : graphe jouet du notebook 05")
