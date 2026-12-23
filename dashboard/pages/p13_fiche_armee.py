import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402
from plotly.subplots import make_subplots  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402
from src.logistics.model import Besoins  # noqa: E402

L.page_header("Fiche du système de déplacement : l'armée d'Alexandre", "Le système qui se déplace : effectifs, besoins et autonomie de l'armée "
              "d'Alexandre, d'après les sources lues — volet descriptif", natures=("historique",), question="effectifs, besoins, autonomie")

try:
    army = D.csv("army_strength", required=("obs_id", "annee", "nature", "fantassins_bas", "fantassins_haut",
                                            "cavaliers_bas", "cavaliers_haut", "citation", "extrait", "tradition"))
    sup = D.csv("supply_obs", required=("obs_id", "categorie", "valeur", "unite", "citation", "extrait", "rattachement"))
    par = D.csv("logistics_params", required=("param_id", "groupe", "parametre", "valeur", "unite", "statut"))
    ration = D.csv("ration_check", required=("ration", "kg_par_jour", "kcal_par_jour", "couverture_basse",
                                             "couverture_haute"))
    retro = D.json_file("v3_retro")
except D.DataUnavailable as e:
    L.unavailable("Données de l'armée", e)
    st.stop()

p = retro["parametres"]


def fourchette(d, col: str) -> str:
    """Plus petite borne basse et plus grande borne connue ; « plus de » si une source ne donne qu'un minimum."""
    lo, hi = d[f"{col}_bas"].min(), d[f"{col}_haut"].max()
    open_hi = d[d[f"{col}_haut"].isna() & d[f"{col}_bas"].notna()][f"{col}_bas"].max()
    if np_isnan(hi) or (not np_isnan(open_hi) and open_hi >= hi):
        return f"{L.fr(lo, 0)} – plus de {L.fr(max(open_hi, 0 if np_isnan(hi) else hi), 0)}"
    return f"{L.fr(lo, 0)} – {L.fr(hi, 0)}"


def np_isnan(x) -> bool:
    return x is None or (isinstance(x, float) and np.isnan(x))


dep = army[army.nature == "effectif au départ"]
c = st.columns(4)
L.kpi(c[0], fourchette(dep, "fantassins"), f"fantassins au départ (334), {len(dep)} sources")
L.kpi(c[1], fourchette(dep, "cavaliers"), f"cavaliers au départ (334), {len(dep)} sources")
L.kpi(c[2], f"{p['autonomie_vivres']['bagages']} j / {p['autonomie_vivres']['legere']} j",
      "vivres emportés : avec bagages / colonne légère")
L.kpi(c[3], f"{p['autonomie_eau']} jours", "eau emportée au plus (Diodore 17.49)")
L.reading("Les effectifs viennent de 16 passages vérifiés (Arrien, Diodore, Plutarque, Quinte-Curce, Justin). Les "
          "sources ne concordent pas : une fourchette est montrée, jamais une moyenne. Aucun effectif n'est imputé "
          "à aucun calcul : la comparaison des tronçons (page « Les choix d'Alexandre ») porte sur la durée de marche, "
          "au rythme de référence ORBIS, pas sur la taille de l'armée.")

# ------------------------------------------------------------------------------------------ effectifs
st.markdown("#### 1. Effectifs et renforts documentés, source par source")
# Palette catégorielle vérifiée (séparation daltonisme ΔE ≥ 16, contraste ≥ 3:1 sur fond blanc).
GROUPES = {"armée": ("#0B4F9C", "effectif de l'armée (départ, engagé, retenu)"),
           "renfort": ("#C28A12", "renfort ou détachement")}


def borne(lo, hi) -> tuple:
    """(début, fin, étiquette) d'une observation ; borne ouverte : « ≥ » (plus de) ou « ≤ » (au plus)."""
    lo = None if np_isnan(lo) else float(lo)
    hi = None if np_isnan(hi) else float(hi)
    if lo is None and hi is None:
        return None
    if hi is None:
        return lo, lo, f"≥ {L.fr(lo, 0)}"
    if lo is None:
        return hi, hi, f"≤ {L.fr(hi, 0)}"
    return lo, hi, L.fr(lo, 0) if lo == hi else f"{L.fr(lo, 0)} – {L.fr(hi, 0)}"


obs = army.sort_values(["annee", "obs_id"], ascending=[False, True]).copy()
obs["ligne"] = [f"{a} · {n} · {c}" for a, n, c in zip(obs.annee, obs.nature, obs.citation)]
obs["groupe"] = ["renfort" if n in ("renfort", "sous-ensemble") else "armée" for n in obs.nature]
chiffrees = obs[obs[["fantassins_bas", "fantassins_haut", "cavaliers_bas", "cavaliers_haut"]].notna().any(axis=1)]
fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04,
                    subplot_titles=("Fantassins", "Cavaliers"), column_widths=[0.55, 0.45])
for j, col in enumerate(("fantassins", "cavaliers"), start=1):
    for g, (color, lib) in GROUPES.items():
        sx, sy, px, py, txt, hov = [], [], [], [], [], []
        for r in chiffrees[chiffrees.groupe == g].itertuples():
            b_ = borne(getattr(r, f"{col}_bas"), getattr(r, f"{col}_haut"))
            if b_ is None:
                continue
            lo, hi, lab = b_
            if hi > lo:
                sx += [lo, hi, None]
                sy += [r.ligne, r.ligne, None]
            px += [lo, hi] if hi > lo else [lo]
            py += [r.ligne] * (2 if hi > lo else 1)
            txt += ["", lab] if hi > lo else [lab]
            hov += [f"{r.obs_id} · {r.citation}<br>{r.tradition}<br>{col} : {lab}"] * (2 if hi > lo else 1)
        if sx:
            fig.add_trace(go.Scatter(x=sx, y=sy, mode="lines", line=dict(color=color, width=2), showlegend=False,
                                     hoverinfo="skip"), row=1, col=j)
        fig.add_trace(go.Scatter(x=px, y=py, mode="markers+text", text=txt, textposition="middle right",
                                 textfont=dict(size=11, color=theme.NUIT), name=lib, legendgroup=g, showlegend=j == 1,
                                 marker=dict(color=color, size=9, line=dict(width=1.5, color="white")),
                                 hovertext=hov, hovertemplate="%{hovertext}<extra></extra>"), row=1, col=j)
fig.update_xaxes(rangemode="tozero", tickformat=",d", gridcolor="#E6E9ED", zeroline=True, zerolinecolor="#B8C0C8")
fig.update_xaxes(title_text="hommes", range=[0, 150000], row=1, col=1)
fig.update_xaxes(title_text="cavaliers", range=[0, 19000], row=1, col=2)
fig.update_yaxes(categoryorder="array", categoryarray=list(chiffrees.ligne)[::-1], gridcolor="#F0F2F4")  # 334 en haut
fig.update_layout(height=150 + 30 * len(chiffrees), separators=", ", plot_bgcolor="white",
                  margin=dict(t=40, l=10, r=10, b=90), legend=dict(orientation="h", y=-0.16, x=0, yanchor="top"))
st.plotly_chart(fig, width="stretch")
L.source("Une ligne par passage, de 334 (en haut) à 324 (en bas). Échelle linéaire. Point seul : valeur unique ; "
         "segment : fourchette donnée par la source ; « ≥ » : la source dit « plus de » ; « ≤ » : « au plus ». "
         f"{len(obs) - len(chiffrees)} passage(s) sans effectif chiffré non tracé(s). Plutarque 66 (325) donne le "
         "maximum atteint en Inde, pas l'effectif entré en Gédrosie.")
if L.exploring():
    st.dataframe(army[["obs_id", "annee", "nature", "fantassins_bas", "fantassins_haut", "cavaliers_bas",
                       "cavaliers_haut", "citation", "tradition", "extrait"]], hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ besoins
st.markdown("#### 2. Besoins journaliers : hypothèses déclarées, chacune avec sa source")
b = Besoins(vitesse=p["vitesse_km_j"], ration_kg=p["ration_kg"], orge_kg=p["orge_kg"], eau_min=4.5, eau_25=6.0,
            eau_max=25.0, cheval_eau=(26.0, 39.0), autonomie_eau=p["autonomie_eau"],
            autonomie_vivres=p["autonomie_vivres"])
left, right = st.columns([1.1, 1])
with left:
    T = np.arange(0, 51)
    fig = go.Figure(go.Scatter(x=T, y=[b.eau_homme(t) for t in T], mode="lines", line=dict(color=theme.NUIT, width=3),
                               name="eau d'un homme en marche (L/jour)"))
    fig.update_layout(height=300, xaxis_title="moyenne des maxima journaliers du mois (°C)",
                      yaxis_title="eau d'un homme (L/jour)", margin=dict(t=10), showlegend=False)
    st.plotly_chart(fig, width="stretch")
with right:
    L.md_table([
        dict(besoin="blé, homme", valeur=f"{L.fr(p['ration_kg'], 3)} kg/j", source="Hérodote 7.187 (1 chénice) ; Smith ; USDA"),
        dict(besoin="orge, cheval", valeur=f"{L.fr(p['orge_kg'], 2)} kg/j", source="Polybe 6.39 (7 médimnes/mois) ; Smith ; USDA"),
        dict(besoin="eau, homme", valeur="W(T) : 6 L à 25 °C, ± 0,3 L/°C, entre 4,5 et 25 L", source="OMS 2020 (hypothèse)"),
        dict(besoin="eau, cheval", valeur="26–39 L/j (39 L dès 30 °C)", source="OMAFRA 2023, d'après NRC 1989"),
        dict(besoin="vitesse de route", valeur=f"{L.fr(p['vitesse_km_j'], 0)} km/j", source="ORBIS v2 ; Hérodote 5.53 : 150 stades/j"),
    ])
st.markdown("**Recoupement : la ration antique couvre-t-elle le besoin énergétique moderne ?**")
L.md_table([dict(ration=r.ration, kg=L.fr(r.kg_par_jour, 3), kcal=L.fr(r.kcal_par_jour, 0),
                 couverture=f"{L.pct(r.couverture_basse, 0)} – {L.pct(r.couverture_haute, 0)}") for r in ration.itertuples()])
L.reading("Une chénice de blé par jour (Hérodote, Polybe) ne couvre que 66 à 92 % d'un besoin de 3 191 à 4 191 kcal "
          "(FAO, activité vigoureuse) ; la ration de Thucydide (deux chénices de farine d'orge) le dépasse. Les "
          "rations antiques citées ne visent pas toutes la même situation : c'est un ordre de grandeur, pas une "
          "mesure de la ration de l'armée d'Alexandre.")

# ------------------------------------------------------------------------------------------ autonomie et pénuries
st.markdown("#### 3. Autonomie, pénuries et bêtes de somme")
L.md_table([dict(observation=r.obs_id, passage=r.citation, catégorie=r.categorie,
                 valeur="" if str(r.valeur) == "nan" else f"{L.fr(r.valeur, 0)} {r.unite}", extrait=f"« {r.extrait} »")
            for r in sup.itertuples() if L.exploring() or r.obs_id in ("SU01", "SU02", "SU04", "SU05", "SU06", "SU07", "SU10", "SU13")])
L.limits("**Armement et bêtes de somme** : les sources ne donnent aucun effectif d'ensemble de l'armée en marche ; "
         "pour les cas étudiés, elles rapportent seulement que des bêtes furent abattues (Quinte-Curce 7.4 ; Arrien 6.25). Les "
         "mentions ponctuelles relevées ensuite (tableau ci-dessous) ne sont ni extrapolées ni utilisées. **Autonomie** : "
         "en jours, faute de charge documentée des bêtes ; les quatre jours d'eau viennent d'une marche au désert (Siwa), "
         "pas des trois cas.")
try:
    eq = D.csv("amel_equipement", required=("categorie", "valeur", "unite", "armee", "source", "chapitre", "extrait"))
except D.DataUnavailable:
    eq = None
if eq is not None:
    with st.expander(f"Mentions d'équipement, de bêtes de somme, de chariots et de vivres ({len(eq)} extraits vérifiés)"):
        cat = st.selectbox("catégorie", sorted(eq.categorie.unique()), key="eq_cat")
        sel = eq[eq.categorie == cat]
        L.md_table([dict(armée=r.armee, valeur="—" if str(r.valeur) == "nan" else f"{L.fr(r.valeur, 0)} {r.unite}",
                         source=f"{r.source} {'' if str(r.livre) == 'nan' else str(int(r.livre)) + '.'}{int(r.chapitre)}",
                         rattachement=r.rattachement, extrait=f"« {str(r.extrait)[:160]} »") for r in sel.itertuples()])
        st.caption("Relevé par un agent d'IA ; chaque extrait est vérifié mot pour mot dans le chapitre cité, et chaque "
                   "valeur est lisible dans son extrait. Catégorie et rattachement n'ont pas été relus par un humain.")
