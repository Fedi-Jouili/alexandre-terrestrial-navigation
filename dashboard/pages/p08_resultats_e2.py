import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import math  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import data as D, lab  # noqa: E402

L.page_header("E2 — Peut-on reconnaître un optimisateur à ses choix ?", "Expérience principale : sur des graphes où "
              "l'on connaît la vérité, que valent les tests d'optimalité appliqués à un chemin observé ?",
              natures=("synthetique", "confirmatoire"), question="Q3")

try:
    S = D.json_file("e2_summary")
    inst = D.csv("e2_instances", required=("block", "n", "n_paths", "I0_PE_aR1", "I0_PE_aR2"),
                 usecols=("block", "n", "density", "rho", "n_paths", "I0_PE_aR1", "I0_PE_aR2", "I0_WS_aR1"))
    groups = D.csv("e2_groups", required=("k", "aire_mediane", "coherence_MY", "coherence_EPS", "coherence_R1"))
except D.DataUnavailable as e:
    L.unavailable("Résultats E2", e)
    st.stop()

st.markdown("#### 1. Le principe : simuler des décideurs dont on connaît la règle")
L.md_table([
    dict(code="O-WS", décideur="optimisateur à somme pondérée", règle="maximise w·g(p), poids w tirés uniformément"),
    dict(code="O-EPS", décideur="optimisateur à budgets", règle="maximise P sous des budgets de D et de C (ε-contrainte)"),
    dict(code="M-MYOPE", décideur="décideur myope", règle="à chaque sommet, meilleur gain immédiat, sans anticiper"),
    dict(code="R1", décideur="hasard uniforme", règle="un chemin tiré au sort parmi tous"),
    dict(code="R2", décideur="voyageur au hasard", règle="à chaque sommet, un successeur tiré au sort"),
])
st.markdown("On observe seulement le chemin choisi et on applique deux tests : **T-PE** (le chemin est-il "
            "Pareto-efficace ?) et **T-WS** (est-il optimal pour une pondération positive, c'est-à-dire supporté ?). "
            "On mesure **α**, la part des choix au hasard qui passent le test (fausse alarme), **β**, la part des choix "
            "d'un décideur qui le passent, et le **rapport de vraisemblance LR = β/α**.")
L.limits("Un LR n'est pas une probabilité a posteriori : il dit de combien l'observation « le chemin passe le test » "
         "multiplie la cote d'une hypothèse contre l'autre. En déduire une probabilité exigerait une cote a priori, que "
         "le projet ne fixe pas. Être efficace ne prouve pas un comportement optimisateur.")

st.markdown("#### 2. Le hasard passe souvent le test (taux de base, information exacte)")
d = inst.copy()
if L.exploring():
    blocks = st.multiselect("Blocs", sorted(d.block.unique()), default=sorted(d.block.unique()), placeholder="aucune sélection")
    d = d[d.block.isin(blocks)]
fig = go.Figure()
for col, lab_, color, sym in (("I0_PE_aR1", "R1 — tirage uniforme", theme.NUIT, "circle"),
                              ("I0_PE_aR2", "R2 — voyageur au hasard", theme.BRIQUE, "triangle-up")):
    fig.add_trace(go.Scatter(x=d.n_paths, y=d[col], mode="markers", name=lab_, opacity=0.45,
                             marker=dict(size=6, color=color, symbol=sym),
                             hovertemplate="%{x} chemins · α = %{y:.3f}<extra>" + lab_ + "</extra>"))
xt = [t for t in (1, 10, 100, 1000, 1e4, 1e5, 1e6, 1e7) if d.n_paths.min() / 3 <= t <= d.n_paths.max() * 3]
fig.update_xaxes(tickmode="array", tickvals=xt, ticktext=[charts.fr_num(t) for t in xt])
fig.update_layout(height=470, xaxis_type="log", xaxis_title="nombre de chemins possibles |𝒫| (échelle log)",
                  yaxis_title="α : part des choix au hasard Pareto-efficaces",
                  title="Taux de fausse alarme du test d'efficacité selon le nombre d'alternatives")
st.plotly_chart(fig, width="stretch")
E = S["E2A"]
# Verdicts lus dans les résultats (p de Holm < 0,05 et effet dans le sens prédit), jamais écrits à la main.
h2a = "confirmée" if E["H2a"]["p_holm"] < 0.05 and E["H2a"]["coef_logP"]["coef"] < 0 else "non confirmée"
h2a2 = "persiste" if E["H2a_prime"]["p_holm"] < 0.05 and E["H2a_prime"]["coef_logP"]["coef"] < 0 else "ne persiste pas"
h2b = "confirmée" if E["H2b"]["p_holm"] < 0.05 and E["H2b"]["diff_moyenne"] < 0 else "non confirmée"
L.reading(f"Plus il y a d'alternatives, plus un chemin pris au hasard a de chances d'être dominé : doubler |𝒫| "
          f"multiplie la cote de α par {L.fr(E['H2a']['OR_par_doublement_de_P'], 2)} (H2a {h2a} ; l'effet {h2a2} à "
          f"taille fixe, H2a′). Mais contre un voyageur qui avance au hasard (R2), α reste élevé : différence moyenne "
          f"α_R1 − α_R2 = {L.fr(E['H2b']['diff_moyenne'], 3)} (H2b {h2b}). Les chemins courts sont souvent efficaces, "
          "car deux critères sur trois (D et C) croissent avec la longueur.")
L.source("results/v2/e2/analysis/instances_flat.csv (1 point par instance), summary.json (E2A)")

st.markdown("#### 3. Les tests séparent-ils les décideurs ?")
LR = S["LR_I0_principal"]
rows = []
for k, v in LR.items():
    test, model, null = k.split("_")[0], k.split("_")[1], k.split("_")[-1]
    rows.append(dict(test=test, décideur={"OWS": "O-WS", "EPS": "O-EPS", "MY": "M-MYOPE"}[model], contre=null,
                     LR_médian=v["mediane"], LR_sup_3=v["part_ge_3"], LR_sup_20=v["part_ge_20"]))
lr = pd.DataFrame(rows)
fig = px.bar(lr, x="décideur", y="LR_médian", color="contre", facet_col="test", barmode="group", log_y=True,
             color_discrete_map={"R1": theme.NUIT, "R2": theme.BRIQUE}, labels={"LR_médian": "LR médian"})
fig.update_traces(texttemplate="%{y:.1f}", textposition="outside", cliponaxis=False)
fig.for_each_annotation(lambda a: a.update(text=a.text.replace("test=", "test ")))
# Seuils : la ligne se place en valeur, mais sur un axe log l'annotation se place en log10 (convention Plotly).
for thr, txt in ((3, "≥ 3 : positive"), (20, "≥ 20 : forte"), (150, "≥ 150 : très forte")):
    fig.add_hline(y=thr, line=dict(color=theme.GRIS, dash="dot"))
    fig.add_annotation(x=1.0, xref="paper", y=math.log10(thr), yref="y", text=txt, showarrow=False, xanchor="left",
                       yanchor="middle", xshift=6, font=dict(size=12, color=theme.GRIS))
fig.update_yaxes(range=[math.log10(0.8), math.log10(400)], tickmode="array", tickvals=[1, 3, 10, 20, 100, 150],
                 ticktext=["1", "3", "10", "20", "100", "150"])
fig.update_layout(height=470, title="Rapport de vraisemblance médian (seuils de Kass et Raftery)", yaxis_title="LR médian",
                  margin=dict(r=150), legend=dict(orientation="h", x=1.0, xanchor="left", y=1.0, yanchor="bottom",
                                                  title="contre "))
st.plotly_chart(fig, width="stretch")
st.caption("Échelle de Kass et Raftery : en dessous de 3, la preuve est « à peine mentionnable ».")
c1, c2 = st.columns(2)
c1.metric("H2c — LR optimisateur contre myope (T-PE)", L.fr(S["H2c"]["mediane"], 2),
          help="médiane ; IC simultané à 97,5 % : " + " à ".join(L.fr(v, 2) for v in S["H2c"]["ic975"]))
c2.metric("H2d — choix d'O-EPS rejetés par T-WS", L.pct(S["H2d"]["moyenne"]),
          help="IC simultané à 97,5 % : " + " à ".join(L.pct(v) for v in S["H2d"]["ic975"]))
L.reading(f"**Contre R1**, un chemin efficace est un indice modeste (LR médian {L.fr(LR['T-PE_OWS_vs_R1']['mediane'], 1)}) ; "
          f"**contre R2**, il est négligeable ({L.fr(LR['T-PE_OWS_vs_R2']['mediane'], 1)} < 3). **H2c** : le myope choisit "
          f"un chemin efficace dans {L.pct(S['H2c']['beta_MY_moyen'])} des cas, si bien que T-PE ne le distingue pas de "
          f"l'optimisateur (LR {L.fr(S['H2c']['mediane'], 2)}). **H2d** : T-WS est plus discriminant mais rejette "
          f"{L.pct(S['H2d']['moyenne'])} des choix d'un vrai optimisateur à budgets. **La réfutation est nette** : un chemin "
          "dominé exclut l'optimisateur à somme pondérée, alors qu'un chemin efficace ne le confirme pas.")
if L.exploring():
    st.dataframe(lr.style.format({"LR_médian": "{:.2f}", "LR_sup_3": "{:.1%}", "LR_sup_20": "{:.1%}"}),
                 hide_index=True, width="stretch")
L.source("results/v2/e2/analysis/summary.json (LR_I0_principal, H2c, H2d) — bloc principal, "
         f"{L.fr(LR['T-PE_OWS_vs_R1']['N'], 0)} instances")

st.markdown("#### 4. Que révèle un choix sur les préférences ?")
dims = S["dimensions_regions_chemins_efficaces"]
tot = sum(dims.values())
ks = [1] + groups.k.tolist()
areas = [S["aire_mediane_k1"]] + groups.aire_mediane.tolist()
c1, c2 = st.columns(2)
fig = go.Figure(go.Scatter(x=ks, y=areas, mode="lines+markers+text", text=[L.pct(v, 1) for v in areas],
                           textposition="top right", marker=dict(size=11, color=theme.NUIT)))
fig.add_hline(y=0.10, line=dict(color=theme.BRIQUE, dash="dash"), annotation_text="10 % (condition C-D)")
fig.update_layout(height=400, xaxis=dict(title="nombre de décisions observées k", tickvals=ks), yaxis_tickformat=".0%",
                  yaxis_title="aire médiane de la région", title="Identification des poids")
c1.plotly_chart(fig, width="stretch")
coh = groups.melt(id_vars="k", value_vars=["coherence_MY", "coherence_EPS", "coherence_R1"], var_name="décideur",
                  value_name="part")
coh["décideur"] = coh["décideur"].map({"coherence_MY": "M-MYOPE", "coherence_EPS": "O-EPS", "coherence_R1": "R1"})
fig = px.line(coh, x="k", y="part", color="décideur", markers=True,
              color_discrete_map={"M-MYOPE": theme.OR, "O-EPS": theme.VERT, "R1": theme.NUIT})
fig.update_layout(height=400, yaxis_tickformat=".0%", xaxis=dict(tickvals=groups.k.tolist()),
                  yaxis_title="groupes explicables",
                  title="Cohérence avec une même pondération")
c2.plotly_chart(fig, width="stretch")
L.reading(f"{L.pct(dims['vide'] / tot)} des chemins efficaces ne sont optimaux pour **aucune** pondération (non "
          f"supportés). Une seule décision laisse en médiane {L.pct(S['aire_mediane_k1'])} du triangle des poids "
          f"compatible : elle révèle peu des préférences. Il faut **{S['C_D_k_star_aire_le_10pct']} décisions "
          "indépendantes** de mêmes préférences pour descendre sous 10 % (C-D). Plusieurs décisions permettent aussi de "
          "repérer un décideur incohérent avec toute somme pondérée — à condition qu'elles soient indépendantes.")
L.source("summary.json (aire_mediane_k1, dimensions), decisions_multiples.csv")

st.markdown("#### 5. Démonstration : plusieurs décisions d'un même décideur")
st.caption("Graphes abstraits ; le même décideur (mêmes poids) choisit dans chacune des situations. La région "
           "compatible avec toutes ses décisions est l'intersection des régions.")
cw1, cw2, cw3 = st.columns(3)
w = lab.normalise([cw1.slider("w_P", 0, 100, 50, key="e2wp"), cw2.slider("w_D", 0, 100, 20, key="e2wd"),
                   cw3.slider("w_C", 0, 100, 30, key="e2wc")])
names = tuple(list(lab.CATALOG)[1:])
res = lab.several_decisions(names, tuple(np.round(w, 6)))
cols = st.columns(len(res))
for i, (c, r) in enumerate(zip(cols, res)):
    regs = [dict(name="cette décision", poly=r["region"], color=theme.OR)]
    if r["intersection"]:
        regs.append(dict(name="intersection", poly=r["intersection"], color=theme.BRIQUE, highlight=True))
    fig = charts.triangle_figure(regs, point=w, height=330, title=f"Après {L.nombre(i + 1, 'décision', 'décisions')}")
    fig.update_layout(showlegend=False)
    c.plotly_chart(fig, width="stretch")
    c.caption(f"Choix : {r['chemin']} · région seule {L.pct(r['aire_seule'])} · intersection "
              f"**{L.pct(r['aire_intersection'])}**")
L.reading("Chaque décision supplémentaire réduit la région compatible ; la vraie pondération (croix) y reste "
          "toujours. Dans E2, ce resserrement suppose des décisions indépendantes : des étapes successives d'une même "
          "campagne, où l'information évolue, en apprendraient moins.")

st.markdown("#### 6. Conditions minimales d'un test concluant (sortie d'E2, entrée de Q4)")
L.md_table([
    dict(condition="C-A alternatives", valeur=f"≈ {L.fr(S['C_A_chemins_pour_alpha_005'], 0)} chemins",
         sens="nombre d'alternatives connues pour que α (contre R1) tombe à 5 %",
         remarque=f"contre R2 : ≈ {L.fr(S['C_A_R2_chemins_pour_alpha_005'], 0)} (extrapolation hors du domaine observé)"),
    dict(condition="C-B précision", valeur=f"ε ≤ {L.fr(S['C_B_epsilon_max_80pct_necessaire'], 2)}",
         sens="erreur relative maximale pour reconnaître ≥ 80 % des choix optimaux", remarque="voir la page Incertitude"),
    dict(condition="C-C données manquantes", valeur=f"m = {L.fr(S['C_C_m_max_LR_median_ge3'], 2)}",
         sens="part de valeurs manquantes tolérée avec LR médian ≥ 3",
         remarque="remplie mais dégénérée : sans P ni D, le test ne vérifie plus que « le moins cher »"),
    dict(condition="C-D décisions", valeur=f"k = {S['C_D_k_star_aire_le_10pct']}",
         sens="décisions indépendantes pour une région médiane ≤ 10 %", remarque="borne optimiste (indépendance)"),
])
try:
    a7 = D.csv("e2_a7", required=("cle", "avant", "apres"))
    st.caption(f"Correction A7 (chemins « jumeaux ») : {len(a7)} valeurs du résumé modifiées, conclusions inchangées "
               "(détail : results/v2/e2/correction_A7/).")
except D.DataUnavailable:
    pass
L.limits(f"Graphes de {inst.n.min()} à {inst.n.max()} sommets (énumération exacte) ; décideurs simulés ; les seuils (5 %, 80 %, LR 3, 10 %) "
         "sont des conventions déclarées au protocole, les courbes complètes sont publiées.")
