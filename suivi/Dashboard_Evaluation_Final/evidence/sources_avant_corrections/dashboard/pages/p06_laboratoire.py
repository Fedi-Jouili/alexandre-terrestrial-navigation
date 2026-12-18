import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import lab  # noqa: E402

L.page_header("Laboratoire d'optimisation", "Modifier les préférences et les budgets, et voir ce que deviennent le "
              "chemin choisi, le front de Pareto et la région des pondérations compatibles",
              natures=("demonstration",), question="Q2")
st.caption("Graphes abstraits et fictifs, sans lien avec des lieux réels. Tous les chemins sont énumérés "
           f"(au plus {lab.MAX_PATHS}) : les calculs sont exacts, rapides et reproductibles.")

name = st.selectbox("Instance abstraite", list(lab.CATALOG))
a = lab.analyse(name)
inst = a.inst

left, right = st.columns([1, 1.25])
with left:
    st.markdown("**Préférences du décideur** (normalisées pour que leur somme vaille 1)")
    wp = st.slider("Poids de la valeur P", 0, 100, 34, key=f"wp_{name}")
    wd = st.slider("Poids de la difficulté D", 0, 100, 33, key=f"wd_{name}")
    wc = st.slider("Poids du coût C", 0, 100, 33, key=f"wc_{name}")
    w = lab.normalise([wp, wd, wc])
    st.markdown(f"Pondération normalisée : **w = ({L.fr(w[0], 2)} ; {L.fr(w[1], 2)} ; {L.fr(w[2], 2)})**")
    rule = st.radio("Règle de décision", ("Somme pondérée (O-WS)", "Budgets : max P sous D et C bornés (O-EPS)"))
    dmin, dmax = float(a.F[:, 1].min()), float(a.F[:, 1].max())
    cmin, cmax = float(a.F[:, 2].min()), float(a.F[:, 2].max())
    use_budget = rule.startswith("Budgets") or st.checkbox("Appliquer aussi les budgets à la somme pondérée")
    bd = st.slider("Budget de difficulté b_D", dmin, dmax, dmax, key=f"bd_{name}") if use_budget and dmin < dmax else dmax
    bc = st.slider("Budget de coût b_C", cmin, cmax, cmax, key=f"bc_{name}") if use_budget and cmin < cmax else cmax

mask = lab.admissible(a, bd, bc)
best = lab.best_weighted(a, w, mask) if rule.startswith("Somme") else lab.best_epsilon(a, bd, bc)
eff_set = set(int(i) for i in a.eff)
sup = {int(a.eff[k]): bool(a.supported[k]) for k in range(len(a.eff))}

with right:
    if best is None:
        st.error("Aucun chemin ne respecte ces budgets : le problème est inadmissible.")
        hl = None
    else:
        hl = list(a.paths[best])
        P, D, C = a.F[best]
        st.markdown(f"**Chemin choisi : {'-'.join(map(str, hl))}** — P = {P:g}, D = {D:g}, C = {C:g}")
    nodes = {v: dict(label=f"{v}" + (" (s)" if v == inst.source else " (t)" if v == inst.target else ""),
                     hover=f"sommet {v}<br>P = {inst.profit[v]:g}<br>D = {inst.difficulty[v]:g}",
                     pos=tuple(inst.coords[v]) if getattr(inst, "coords", None) else None,
                     group="sommet") for v in range(inst.n)}
    edges = [(i, j, f"{c:g}" if inst.n <= 6 or L.exploring() else "") for (i, j), c in inst.arcs.items()]
    st.plotly_chart(charts.graph_figure(nodes, edges, highlight=hl, height=420,
                                        title="Graphe (survoler un sommet : P et D ; arcs : coût C)"), width="stretch")

st.markdown("#### Front de Pareto")
df = pd.DataFrame(dict(chemin=["-".join(map(str, p)) for p in a.paths], P=a.F[:, 0], D=a.F[:, 1], C=a.F[:, 2]))
df["statut"] = ["efficace supporté" if i in eff_set and sup[i] else "efficace non supporté" if i in eff_set else "dominé"
                for i in range(len(df))]
df["admissible"] = mask
fig = go.Figure()
style = {"dominé": dict(color="#C9BEA6", symbol="circle-open", size=8),
         "efficace supporté": dict(color=theme.NUIT, symbol="circle", size=12),
         "efficace non supporté": dict(color=theme.BRIQUE, symbol="diamond", size=13)}
for stt, m in style.items():
    d = df[df.statut == stt]
    fig.add_trace(go.Scatter(x=d.C, y=d.P, mode="markers", name=stt, marker=m,
                             customdata=d[["chemin", "D"]].values,
                             hovertemplate="%{customdata[0]}<br>P=%{y:g} · D=%{customdata[1]:g} · C=%{x:g}<extra></extra>"))
if best is not None:
    fig.add_trace(go.Scatter(x=[a.F[best, 2]], y=[a.F[best, 0]], mode="markers", name="chemin choisi",
                             marker=dict(symbol="star", size=22, color=theme.OR, line=dict(width=1.5, color=theme.NUIT))))
fig.update_layout(height=460, xaxis_title="coût C (à minimiser)", yaxis_title="valeur P (à maximiser)",
                  title="Chaque point est un chemin ; la difficulté D apparaît au survol")
st.plotly_chart(fig, width="stretch")
n_eff, n_ns = len(eff_set), sum(1 for i in eff_set if not sup[i])
L.reading(f"{len(df)} chemins, dont {n_eff} efficaces ({L.nombre(n_ns, 'non supporté', 'non supportés')}). Un chemin dominé ne devrait jamais être "
          "choisi par un optimisateur. Un chemin efficace **non supporté** (losange) n'est choisi par **aucune** "
          "somme pondérée ; seul un décideur à budgets peut le retenir : essayez la règle « Budgets ».")

st.markdown("#### Région des pondérations compatibles")
c1, c2 = st.columns([1, 1])
with c1:
    observed = st.selectbox("Décision observée (chemin efficace)",
                            [f"{'-'.join(map(str, a.paths[i]))}" for i in sorted(eff_set, key=lambda i: a.F[i, 2])],
                            index=0)
    oi = next(i for i in eff_set if "-".join(map(str, a.paths[i])) == observed)
    poly, area, is_sup = lab.region_of(a, oi)
    if is_sup:
        st.markdown(f"Les pondérations qui rendent **{observed}** optimal couvrent **{L.pct(area)}** du triangle. "
                    "Plus la région est grande, moins l'observation renseigne sur les préférences.")
    else:
        st.markdown(f"**{observed}** est efficace mais **non supporté** : aucune pondération strictement positive "
                    "ne le rend optimal. Observer ce choix réfute un décideur à somme pondérée.")
    if best is not None and best in eff_set and rule.startswith("Somme"):
        st.caption("La croix rouge est votre pondération : elle tombe dans la région du chemin choisi.")
with c2:
    regions = []
    for k in range(len(a.eff)):
        if a.areas[k] <= 0:
            continue
        pid = int(a.eff[k])
        regions.append(dict(name="-".join(map(str, a.paths[pid])), poly=a.polys[k], highlight=pid == oi,
                            color=theme.BRIQUE if pid == oi else theme.SERIES[k % 7]))
    st.plotly_chart(charts.triangle_figure(regions, point=w if rule.startswith("Somme") else None, height=440),
                    width="stretch")

st.markdown("#### Chemin observé contre chemin optimal")
st.caption("Instance abstraite : P, D, C et toutes les alternatives y sont connus. C'est précisément ce qui manque "
           "pour la campagne d'Alexandre (page Testabilité historique) ; aucune carte réelle ne porte donc ce tracé.")
o1, o2 = st.columns([1, 1.25])
with o1:
    origin = st.radio("D'où vient le chemin « observé » ?",
                      ("Décideur myope (meilleur gain immédiat, mêmes poids)", "Tirage au hasard parmi les chemins",
                       "Choisi à la main"), key=f"orig_{name}")
    if origin.startswith("Décideur myope"):
        obs_i = lab.myopic_index(a, w)
    elif origin.startswith("Tirage"):
        seed = st.number_input("Graine du tirage", 0, 999, 7, key=f"seed_{name}")
        obs_i = int(np.random.default_rng(int(seed)).integers(len(a.paths)))
    else:
        labels_ = ["-".join(map(str, p)) for p in a.paths]
        obs_i = labels_.index(st.selectbox("Chemin observé", labels_, key=f"pick_{name}"))
    opt_i = best
    if obs_i is None or opt_i is None:
        st.warning("Chemin observé ou optimal indisponible pour ces réglages (budgets inadmissibles).")
    else:
        Fo, Fb = a.F[obs_i], a.F[opt_i]
        L.md_table([dict(chemin=f"observé : {'-'.join(map(str, a.paths[obs_i]))}", P=f"{Fo[0]:g}", D=f"{Fo[1]:g}",
                         C=f"{Fo[2]:g}"),
                    dict(chemin=f"optimal ({'somme pondérée' if rule.startswith('Somme') else 'budgets'}) : "
                                f"{'-'.join(map(str, a.paths[opt_i]))}", P=f"{Fb[0]:g}", D=f"{Fb[1]:g}", C=f"{Fb[2]:g}")])
        dom = lab.dominators(a, obs_i)
        _, area_o, sup_o = lab.region_of(a, obs_i)
        verdict = ("identique au chemin optimal" if obs_i == opt_i else
                   f"**dominé** par {len(dom)} chemin(s) : aucun optimisateur ne le choisirait (T-PE échoue)" if dom else
                   "**efficace mais non supporté** : seul un décideur à budgets peut le choisir (T-PE réussit, T-WS échoue)"
                   if not sup_o else
                   f"**efficace et supporté** : optimal pour {L.pct(area_o)} des pondérations, mais pas pour la vôtre")
        st.markdown(f"Verdict : {verdict}.")
with o2:
    if obs_i is not None and opt_i is not None:
        nodes2 = {v: dict(label=str(v) + (" (s)" if v == inst.source else " (t)" if v == inst.target else ""),
                          hover=f"sommet {v}<br>P = {inst.profit[v]:g}<br>D = {inst.difficulty[v]:g}",
                          pos=tuple(inst.coords[v]) if getattr(inst, "coords", None) else None, group="sommet")
                  for v in range(inst.n)}
        st.plotly_chart(charts.graph_figure(
            nodes2, [(i, j, "") for (i, j) in inst.arcs], height=420, title="Chemin observé (tirets) et chemin optimal",
            overlays=[(list(a.paths[opt_i]), theme.BRIQUE, "chemin optimal", False),
                      (list(a.paths[obs_i]), theme.OR, "chemin observé", True)]), width="stretch")
L.reading("Même dans ce monde parfaitement connu, un chemin observé **efficace** ne prouve pas l'optimisation : le "
          "décideur myope tombe souvent sur un chemin efficace (E2, H2c). Seul un chemin **dominé** est un indice net "
          "contre l'optimisation. Pour Alexandre, ni les alternatives ni P et D ne sont connus : le « chemin optimal » "
          "ne peut pas être calculé sans inventer ces paramètres.")

if L.exploring():
    st.markdown("#### Tous les chemins")
    show = df.copy()
    show["score w·g"] = np.round(np.asarray(lab.T.gains(a.F, a.r) @ w), 4) if hasattr(lab, "T") else None
    st.dataframe(show.sort_values(["statut", "C"]), hide_index=True, width="stretch")
    st.caption(f"Normalisation r = étendue de chaque critère sur l'ensemble efficace : r = ({a.r[0]:g} ; {a.r[1]:g} ; {a.r[2]:g}).")
