import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D, graph  # noqa: E402

L.page_header("Analyse documentaire des épisodes", "Douze épisodes de confrontation datés (334–325 av. J.-C.) : "
              "résistance RAPPORTÉE par les sources, ordre partiel, rangs probables (SMAA) et provenance — descriptif",
              natures=("historique", "confirmatoire"), question="Q-résistance")

try:
    smaa = D.csv("res_smaa", required=("scenario", "variante", "episode", "libelle", "annee", "rang_moyen", "rang_p05",
                                       "rang_p95", "criteres_documentes"))
    dom = D.csv("res_dominance", required=("scenario", "variante", "domine", "est_domine", "arete_hasse"))
    Dd = D.csv("res_D", required=("episode", "libelle", "annee", "classable", "D_bas", "D_haut"))
    iv = D.csv("res_intervals", required=("episode", "critere", "documente", "bas", "haut", "sources", "scenario"))
    obs = D.csv("res_obs", required=("obs_id", "episode", "critere", "borne_basse", "borne_haute", "retenu", "citation",
                                     "extraits", "tradition"))
    comp = D.csv("res_comparisons", required=("episode", "critere", "a", "b", "verdict"))
    summ = D.json_file("res_summary")
except D.DataUnavailable as e:
    L.unavailable("Classement de résistance", e)
    st.stop()

L.limits("Le classement porte sur des **épisodes datés** (par exemple « siège de Tyr, 332 av. J.-C. »), jamais sur "
         "des lieux actuels. Il décrit la résistance **rapportée** par les sources ; ce n'est ni une prédiction ni "
         "une recommandation.", title="Cadre")

main = smaa[(smaa.scenario == "enveloppe") & (smaa.variante == "principale")].sort_values("rang_moyen")
s0 = summ["scenarios"]["enveloppe/principale"]
c = st.columns(4)
L.kpi(c[0], str(len(s0["classables"])), "épisodes classables (au moins 3 critères sur 5 documentés)")
L.kpi(c[1], str(len(s0["non_classables"])), "épisodes non classables : Milet, Portes persiques, Aornos")
L.kpi(c[2], str(s0["paires_dominance"]), "dominance certaine (quelles que soient les valeurs des intervalles)")
k = summ["kendall_arrien_vulgate"]
L.kpi(c[3], f"τ = {L.fr(k['tau'], 2)}", f"accord des rangs Arrien / vulgate (n = {k['n']}, p = {L.fr(k['p'], 3)})")

# ------------------------------------------------------------------------------------------ 1. rangs probables
st.markdown("#### 1. Rangs probables (SMAA-2) : un intervalle par épisode, pas un rang unique")
fig = go.Figure()
fig.add_trace(go.Scatter(x=main.rang_moyen, y=main.libelle + " (" + main.annee.astype(str) + ")", mode="markers",
                         marker=dict(color=theme.NUIT, size=11), name="rang moyen",
                         error_x=dict(type="data", array=(main.rang_p95 - main.rang_moyen).to_numpy(),
                                      arrayminus=(main.rang_moyen - main.rang_p05).to_numpy(), color=theme.GRIS),
                         hovertemplate="%{y}<br>rang moyen %{x:.2f}<extra></extra>"))
fig.update_layout(height=420, xaxis=dict(title="rang (1 = résistance la plus forte) ; trait : 5e–95e centile",
                                         range=[0.5, len(main) + 0.5], dtick=1),
                  yaxis=dict(autorange="reversed"), margin=dict(t=10), showlegend=False)
st.plotly_chart(fig, width="stretch")
L.reading(f"Sur {summ['tirages']:,} tirages (poids de Dirichlet, valeurs uniformes dans les intervalles, graine "
          f"{summ['seed']}), seul le siège de Tyr est le plus souvent premier ; la plupart des épisodes occupent "
          "des rangs de 2 à 9 selon les tirages. **Une seule dominance est certaine** : Issos devant le Granique. "
          "Les données ne permettent pas un classement total.".replace(",", " "))

# ------------------------------------------------------------------------------------------ 2. ordre partiel et D
st.markdown("#### 2. Ordre partiel (diagramme de Hasse) et difficulté D en intervalle")
left, right = st.columns([1, 1.25])
with left:
    for scen, var in (("enveloppe", "principale"), ("enveloppe", "V1_sans_R4"), ("arrien", "principale")):
        e = dom[(dom.scenario == scen) & (dom.variante == var) & dom.arete_hasse]
        name = dict(zip(Dd.episode, Dd.libelle))
        st.markdown(f"*{scen} / {var}* : " + ("; ".join(f"**{name.get(r.domine, r.domine)}** domine "
                                                         f"{name.get(r.est_domine, r.est_domine)}" for r in e.itertuples())
                                              or "aucune dominance"))
    L.source("Arête de Hasse : dominance nécessaire non déduite par transitivité. V1 : sans les pertes ennemies (R4).")
with right:
    d2 = Dd.sort_values("D_haut", ascending=False)
    fig = go.Figure(go.Bar(x=d2.D_haut - d2.D_bas, base=d2.D_bas, y=d2.libelle, orientation="h",
                           marker_color=[theme.VERT if c_ else theme.GRIS for c_ in d2.classable],
                           hovertemplate="%{y}<br>D ∈ [%{base:.2f} ; %{x:.2f} + base]<extra></extra>"))
    fig.update_layout(height=380, xaxis=dict(title="D ∈ [0, 1] (gris : non classable, intervalle [0, 1])", range=[0, 1]),
                      yaxis=dict(autorange="reversed"), margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------------------------------ 3. provenance
st.markdown("#### 3. Provenance : d'où vient chaque valeur ?")
opts = dict(zip(Dd.libelle + " (" + Dd.annee.astype(str) + ")", Dd.episode))
ep = opts[st.selectbox("Épisode", list(opts), index=list(opts.values()).index("E08"))]
crit = {"R1": "durée (jours)", "R2": "forces ennemies", "R3": "tués macédoniens", "R4": "tués ennemis", "R5": "défense (1–5)"}
ivp = iv[(iv.episode == ep) & (iv.scenario == "enveloppe")]
L.md_table([dict(critère=f"{r.critere} — {crit[r.critere]}", documenté="oui" if r.documente else "non documenté",
                 intervalle="—" if not r.documente else f"[{L.fr(r.bas, 0)} ; {L.fr(r.haut, 0)}]", sources=r.sources)
            for r in ivp.itertuples()])
q, prov = graph.run_query("Q27", crit_id=f"{ep}-R1")
st.caption(f"Requête Q27 (Neo4j) pour le critère R1 : {prov}.")
ob = obs[obs.episode == ep]
if L.exploring():
    st.dataframe(ob[["obs_id", "critere", "borne_basse", "borne_haute", "retenu", "tradition", "citation", "extraits"]],
                 hide_index=True, width="stretch")
else:
    L.md_table([dict(observation=r.obs_id, critère=r.critere, passage=r.citation, retenue="oui" if r.retenu else "non",
                     extrait=f"« {str(r.extraits)[:140]} »") for r in ob.head(8).itertuples()])
cc = comp[comp.episode == ep]
if len(cc):
    st.caption("Comparaisons entre sources pour cet épisode : " + ", ".join(
        f"{v} ({n})" for v, n in cc.verdict.value_counts().items()))
L.limits("Une valeur absente est « non documentée », jamais zéro. Les sources ne sont comptées comme indépendantes "
         "qu'entre traditions établies (Arrien d'une part ; Diodore, Quinte-Curce, Justin d'autre part).")

try:
    R5 = D.json_file("amel_r5")
    X = D.json_file("amel_extension")
except D.DataUnavailable:
    pass
else:
    with st.expander("Contrôles complémentaires : double codage de R5 et épisodes supplémentaires (hors protocole)"):
        st.markdown(f"**Double codage aveugle de R5.** {len(R5['codeurs'])} codeurs, sans accès aux cotes d'origine, retrouvent "
                    f"toutes les cotes (κ pondéré minimal {min(R5['kappa_pondere'].values()):.2f}) ; "
                    f"{R5['extraits_verifies']}/{R5['extraits']} extraits vérifiés mot pour mot. Ces codeurs sont des agents "
                    "d'IA : l'accord mesure surtout la clarté de l'échelle ; un second codeur humain reste nécessaire.")
        st.markdown(f"**Épisodes supplémentaires** (Thèbes, Cyropolis, Massaga, Sangala) : {X['observations_ajoutees']} observations "
                    f"retenues ; {len(X['classables_16'])} épisodes classables sur {X['episodes']} ; ordre des 12 épisodes "
                    f"d'origine stable (τ = {X['kendall_ordre_12_episodes_avant_apres']:.2f}). Les résultats à 12 épisodes "
                    "(protocole figé) ne sont pas modifiés.")
        L.md_table([dict(épisode=r["libelle"], **{"rang moyen (16)": r["rang_moyen_16"],
                                                  "rang moyen (12)": "—" if r["rang_moyen_12"] is None else r["rang_moyen_12"]})
                    for r in sorted(X["rangs"], key=lambda r: r["rang_moyen_16"])])

