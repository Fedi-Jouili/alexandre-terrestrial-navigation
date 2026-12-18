import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("E1 — Les méthodes simples trouvent-elles l'optimum ?", "Méthode exacte (PLNE) contre glouton, "
              "recherche locale et recuit simulé, sur des instances synthétiques", natures=("synthetique", "confirmatoire"),
              question="Q2")

try:
    S = D.json_file("e1_summary")
    rates = D.csv("e1_rates", required=("strate", "problem", "method", "N", "taux", "ic_bas", "ic_haut"))
    paired = D.csv("e1_paired", required=("problem", "A", "B", "diff_moy", "ic_bas", "ic_haut", "p_holm", "significatif_holm"))
    triv = D.csv("e1_trivial", required=("n", "OP-C", "OP-CD"))
    times = D.csv("e1_times", required=("problem", "n", "milp_time", "t_glouton", "t_recherche_locale", "t_recuit"))
    gaps = D.csv("e1_gaps", required=("problem", "method", "ecart_median", "ecart_moyen"))
    placebo = D.csv("e1_placebo", required=("probleme", "facteur", "OR", "OR_bas", "OR_haut", "p"))
    runs = D.e1_runs()
except D.DataUnavailable as e:
    L.unavailable("Résultats E1", e)
    st.stop()

METH = {"glouton": "glouton", "recherche_locale": "recherche locale", "recuit": "recuit simulé"}
main = runs[runs.block == "principal"]
st.markdown(f"**Protocole.** {main.seed.nunique()} instances principales (+ {runs[runs.block != 'principal'].seed.nunique()} de "
            f"robustesse), deux problèmes (OP-C : max P sous budget de coût ; OP-CD : avec en plus un budget de difficulté), "
            f"tailles n = {', '.join(map(str, sorted(main.n.unique())))}. Le recuit est lancé avec 10 graines par instance. "
            f"PLNE : statut « Optimal » pour {int((runs.drop_duplicates(['seed', 'problem']).milp_status == 'Optimal').sum())} "
            f"résolutions sur {len(runs.drop_duplicates(['seed', 'problem']))}.")

st.markdown("#### 1. Taux d'optimum (part des instances où la méthode atteint l'optimum prouvé)")
strata = {"global": "toutes les instances", "non_triviales": "instances non triviales", "triviales": "instances triviales"}
strate = st.radio("Strate", [s for s in strata if s in set(rates.strate)], format_func=lambda s: strata[s],
                  horizontal=True, index=1 if "non_triviales" in set(rates.strate) else 0)
r = rates[(rates.strate == strate) & rates.method.isin(METH)].assign(methode=lambda d: d.method.map(METH))
fig = charts.bars_ci(r, x="methode", y="taux", lo="ic_bas", hi="ic_haut", color="problem", ytitle="taux d'optimum (%)",
                     title=f"Taux d'optimum, {strata[strate]} (IC de Wilson à 95 %)")
st.plotly_chart(fig, width="stretch")
nt = rates[(rates.strate == "non_triviales") & (rates.method == "glouton") & (rates.problem == "OP-C")]
L.reading("Même avec une information parfaite, une règle simple rate souvent l'optimum"
          + (f" : sur les instances non triviales d'OP-C, le glouton ne l'atteint que dans {L.pct(nt.taux.iloc[0])} des cas" if len(nt) else "")
          + ". Une instance est « triviale » quand l'optimum est le plus court chemin : toutes les méthodes partent "
          f"de lui et réussissent mécaniquement ({L.pct(S['trivialite_globale']['OP-C'])} des instances OP-C, "
          f"{L.pct(S['trivialite_globale']['OP-CD'])} des instances OP-CD), d'où la stratification.")
L.source("results/v2/e1/analysis/taux_par_methode.csv")

st.markdown("#### 2. Le taux baisse avec la taille")
c1, c2 = st.columns(2)
by_n = (main[~main.trivial].groupby(["problem", "method", "n"]).success.mean().reset_index()
        .assign(methode=lambda d: d.method.map(METH)))
fig = px.line(by_n, x="n", y="success", color="methode", line_dash="problem", markers=True,
              color_discrete_sequence=[theme.NUIT, theme.OR, theme.BRIQUE],
              labels={"methode": "méthode", "problem": "problème"})
fig.update_layout(height=400, yaxis_tickformat=".0%", yaxis_title="taux d'optimum (non triviales)",
                  xaxis_title="nombre de sommets n", title="Taux d'optimum selon la taille (descriptif)")
c1.plotly_chart(fig, width="stretch")
tv = triv.melt(id_vars="n", var_name="problème", value_name="part")
fig = px.bar(tv, x="n", y="part", color="problème", barmode="group", color_discrete_sequence=[theme.NUIT, theme.OR])
fig.update_layout(height=400, yaxis_tickformat=".0%", yaxis_title="instances triviales", title="Trivialité selon la taille")
c2.plotly_chart(fig, width="stretch")
L.source("results/v2/e1/e1_raw.jsonl (agrégé), results/v2/e1/analysis/trivialite_par_n.csv")

st.markdown(f"#### 3. Comparaisons appariées (famille E1-A, {len(paired)} tests, correction de Holm)")
pp = paired.assign(comparaison=lambda d: d.problem + " : " + d.A.map(METH) + " − " + d.B.map(METH))
fig = charts.forest_figure(pp.comparaison, 100 * pp.diff_moy, 100 * pp.ic_bas, 100 * pp.ic_haut, ref=0,
                           xtitle="différence de taux d'optimum (points de %)",
                           title="Différence appariée A − B et IC bootstrap à 95 %")
st.plotly_chart(fig, width="stretch")
L.reading(f"{int(pp.significatif_holm.sum())} différences significatives sur {len(pp)} après correction de Holm : le "
          "recuit fait mieux que la recherche locale, qui fait au moins aussi bien que le glouton (elle part de sa "
          "solution et n'accepte que des améliorations).")
if L.exploring():
    st.dataframe(pp[["comparaison", "N", "diff_moy", "ic_bas", "ic_haut", "p_holm", "significatif_holm"]],
                 hide_index=True, width="stretch")
L.source("results/v2/e1/analysis/E1A_comparaisons_appariees.csv")

st.markdown("#### 4. Ce qui rend l'optimum difficile à atteindre (famille E1-B, GEE logistique, Holm)")
gee = pd.DataFrame(S["E1B"])
lab = {"log2n": "doubler la taille n", "dens": "densité (par unité, voir lecture)", "rho": "corrélation ρ entre P et D",
       "beta": "budget β (de 0 à 1)", "opcd": "OP-CD plutôt qu'OP-C"}
gee["facteur_l"] = gee.facteur.map(lab)
gee["verdict"] = np.where(gee.p_holm < 0.05, "significatif", "non significatif")
fig = charts.forest_figure(gee.facteur_l, gee.OR, gee.OR_bas, gee.OR_haut, ref=1, log=True,
                           xtitle="rapport de cotes de réussite (échelle log)",
                           title="Effet de chaque facteur sur la cote de réussite d'une heuristique")
st.plotly_chart(fig, width="stretch")
rho = gee[gee.facteur == "rho"].iloc[0]
L.reading(f"Doubler n multiplie la cote de réussite par {L.fr(gee[gee.facteur == 'log2n'].OR.iloc[0], 2)}. Un budget plus "
          f"large rend la recherche plus difficile. L'effet de ρ n'est **pas significatif** (p de Holm "
          f"{L.fr(rho.p_holm, 3)}, IC {L.fr(rho.OR_bas, 2)} à {L.fr(rho.OR_haut, 2)}) : la conclusion v1 « la corrélation "
          "aide les heuristiques » est abandonnée. La densité est codée sur son échelle naturelle (0,15 ou 0,30) : "
          "l'OR « par unité » est une extrapolation.")
st.dataframe(pd.DataFrame({"facteur": gee.facteur_l, "rapport de cotes": gee.OR.map(lambda v: L.fr(v, 2)),
                           "IC 95 %": [f"[{L.fr(a, 2)} ; {L.fr(b, 2)}]" for a, b in zip(gee.OR_bas, gee.OR_haut)],
                           "p (Holm)": gee.p_holm.map(L.pval), "verdict": gee.verdict}),
             hide_index=True, width="stretch")
pl = placebo[placebo.facteur == "rho"]
if len(pl):
    st.caption("Contrôle placebo (exploratoire) : OP-C n'utilise pas D, donc ρ ne peut pas l'influencer par "
               "construction. OR estimés : " + " ; ".join(f"{r.probleme} {L.fr(r.OR, 2)} [{L.fr(r.OR_bas, 2)} ; "
                                                          f"{L.fr(r.OR_haut, 2)}]" for r in pl.itertuples()))
L.source("results/v2/e1/analysis/summary.json (E1B), exploratoire_gee_par_probleme.csv")

st.markdown("#### 5. Temps de calcul et écarts à l'optimum")
c1, c2 = st.columns(2)
tm = times.melt(id_vars=["problem", "n"], value_vars=["milp_time", "t_glouton", "t_recherche_locale", "t_recuit"],
                var_name="méthode", value_name="secondes")
tm["méthode"] = tm["méthode"].map({"milp_time": "PLNE (exact)", "t_glouton": "glouton", "t_recherche_locale": "recherche locale",
                                   "t_recuit": "recuit (1 graine)"})
fig = px.line(tm[tm.problem == "OP-C"], x="n", y="secondes", color="méthode", markers=True, log_y=True,
              color_discrete_sequence=[theme.BRIQUE, theme.NUIT, theme.OR, theme.VERT])
TIME_TICKS = {1e-4: "0,1 ms", 1e-3: "1 ms", 1e-2: "10 ms", 0.1: "0,1 s", 1: "1 s", 10: "10 s", 100: "100 s"}
yt = [t for t in TIME_TICKS if tm.secondes.min() / 3 <= t <= tm.secondes.max() * 3]
fig.update_layout(height=400, title="Temps médian (OP-C, échelle log)", yaxis_title="temps médian")
fig.update_yaxes(tickmode="array", tickvals=yt, ticktext=[TIME_TICKS[t] for t in yt])
c1.plotly_chart(fig, width="stretch")
g2 = gaps.assign(methode=gaps.method.map(METH))
fig = px.bar(g2, x="methode", y="ecart_median", color="problem", barmode="group", text_auto=".1%",
             color_discrete_sequence=[theme.NUIT, theme.OR],
             labels={"problem": "problème", "methode": "méthode", "ecart_median": "écart médian"})
fig.update_traces(textposition="outside", cliponaxis=False)
fig.update_layout(height=400, yaxis_tickformat=".0%", title="Écart relatif médian à l'optimum", yaxis_title="écart médian")
c2.plotly_chart(fig, width="stretch")
try:
    rt = D.json_file("e1_retiming")["summary"]
    factor = f" Au repos, les temps sont environ {L.fr(1 / rt['ratio_temps_heur_median'], 1)} à {L.fr(1 / rt['ratio_temps_PLNE_median'], 1)} fois plus courts (rechronométrage de 48 instances) ; les comparaisons entre méthodes, mesurées dans les mêmes conditions, restent valables."
except (D.DataUnavailable, KeyError):
    factor = ""
zero = g2[(g2.problem == "OP-CD") & (g2.ecart_median == 0)]
cd = g2[g2.problem == "OP-CD"]
cd_txt = (f" Pour OP-CD, l'écart médian est nul pour {L.nombre(len(zero), 'méthode', 'méthodes')} : au moins la moitié "
          f"des instances sont résolues à l'optimum ; l'écart moyen va de {L.pct(cd.ecart_moyen.min())} à "
          f"{L.pct(cd.ecart_moyen.max())}." if len(zero) else "")
L.reading(f"Le PLNE reste rapide sur toute la plage testée (maximum {L.fr(S['temps_PLNE_max'], 1)} s à n = 60) : à cette "
          "échelle, aucune heuristique n'a d'avantage pratique sur la méthode exacte. Le recuit s'approche de l'optimum "
          "(écart médian faible) sans l'atteindre toujours." + cd_txt + factor)
L.source("results/v2/e1/analysis/temps_medians.csv, ecarts_relatifs.csv, results/v2/validation/e1_recompute_repos.json")

if L.exploring():
    st.markdown("#### 6. Explorer (descriptif, sans test statistique)")
    f1, f2, f3, f4 = st.columns(4)
    prob = f1.selectbox("Problème", ["OP-C", "OP-CD"])
    rho_v = f2.multiselect("ρ", sorted(main.rho.unique()), default=sorted(main.rho.unique()), placeholder="aucune sélection")
    beta_v = f3.multiselect("β", sorted(main.beta.unique()), default=sorted(main.beta.unique()), placeholder="aucune sélection")
    only_nt = f4.checkbox("Non triviales seulement", value=True)
    d = main[(main.problem == prob) & main.rho.isin(rho_v) & main.beta.isin(beta_v)]
    if only_nt:
        d = d[~d.trivial]
    tab = d.groupby("method").success.agg(["mean", "count"]).rename(index=METH)
    tab.columns = ["taux moyen", "instances"]
    st.dataframe(tab.style.format({"taux moyen": "{:.1%}"}), width="stretch")
    L.limits("Ces taux filtrés sont descriptifs : seules les familles E1-A et E1-B (ci-dessus) ont été testées, "
             "avec correction de multiplicité. Une différence visible ici n'est pas une différence démontrée.")
