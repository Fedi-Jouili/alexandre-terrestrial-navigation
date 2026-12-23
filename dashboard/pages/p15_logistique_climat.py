import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
CAS = {"HK": "Hindou Kouch (329)", "GD": "Gédrosie (325)", "PG": "Portes persiques (330)"}

L.page_header("Logistique et climat", "Étapes des trois cas d'étude, eau et vivres disponibles, normales climatiques "
              "mensuelles et épisodes météo rapportés par les sources", natures=("historique",),
              question="Quelles conditions climatiques attendent une armée aux étapes, selon le mois de passage ?")
L.reading("Choisissez un cas d'étude et un **mois** : la carte colore chaque étape selon la condition de ce mois "
          "(neige, chaleur ou aucune alerte) et affiche la température maximale moyenne. Le tableau suivant donne la "
          "même information pour chaque liaison et chaque mois ; le mois choisi y est encadré. Ce sont des normales "
          "modernes (2001–2025), pas le climat de l'Antiquité.", title="Comment lire cette page")
COND = {"neige": ("#2F6FA8", "neige (≥ 1 mm/j)"), "chaleur": ("#A85A14", "chaleur (Tmax ≥ 35 °C)"),
        "aucune": ("#7B8794", "aucune alerte")}           # palette vérifiée (séparation daltonisme, contraste ≥ 3:1)

try:
    cl = D.csv("climate_monthly", required=("point_id", "nom", "mois", "tmax_c", "tmax_sd_c", "neige_mm_j",
                                            "pluie_mm_j", "alerte_chaleur", "alerte_neige", "altitude_m"))
    nodes = D.csv("case_nodes", required=("cas", "node_id", "nom", "point_id", "eau", "vivres", "justification", "lat", "lon"))
    legs = D.csv("case_legs", required=("cas", "leg_id", "de", "vers", "nature", "option", "points_climat",
                                        "distance_bas_km", "distance_haut_km", "altitude_max_m"))
    wx = D.csv("weather_obs", required=("obs_id", "citation", "phenomene", "saison", "extrait", "rattachement"))
    retro = D.json_file("v3_retro")
except D.DataUnavailable as e:
    L.unavailable("Climat et étapes", e)
    st.stop()

cas = st.radio("Cas d'étude", list(CAS), format_func=CAS.get, horizontal=True)
mois = st.select_slider("Mois", options=list(range(1, 13)), value={"HK": 3, "GD": 10, "PG": 1}[cas],
                        format_func=lambda m: MOIS[m - 1])
nd = nodes[nodes.cas == cas].copy()
lg = legs[legs.cas == cas]
cm = cl[cl.mois == mois].set_index("point_id")
nd["tmax"] = nd.point_id.map(cm.tmax_c)
nd["neige"] = nd.point_id.map(cm.neige_mm_j)
nd["cond"] = ["neige" if n >= 1 else ("chaleur" if t_ >= 35 else "aucune") for t_, n in zip(nd.tmax, nd.neige)]

# ------------------------------------------------------------------------------------------ 1. carte (sans trait)
st.markdown(f"#### 1. Les étapes en {MOIS[mois - 1].rstrip('.')} : neige, chaleur ou aucune alerte")
fig = go.Figure()
for c_, (color, lib) in COND.items():
    d = nd[nd.cond == c_]
    fig.add_trace(go.Scattergeo(lon=d.lon, lat=d.lat, mode="markers+text",
                                text=[f"{i} · {x:.0f} °C" if pd.notna(x) else i for i, x in zip(d.node_id, d.tmax)],
                                textposition="top center", textfont=dict(size=12, color=theme.NUIT),
                                name=f"{lib} : {len(d)} étape(s)",
                                marker=dict(size=15, color=color, line=dict(width=2, color="white")),
                                customdata=d[["nom", "eau", "vivres", "tmax", "neige"]].values,
                                hovertemplate="<b>%{customdata[0]}</b><br>Tmax moyenne : %{customdata[3]:.1f} °C ; "
                                              "neige : %{customdata[4]:.2f} mm/j<br>eau : %{customdata[1]} ; vivres : "
                                              "%{customdata[2]}<extra></extra>"))
pad = 6          # cadre assez large pour situer les étapes (côtes, fleuves, lacs) : correctif D-19
fig.update_geos(projection_type="mercator", resolution=50, showcountries=False, showcoastlines=True,
                coastlinecolor="#A0937A", showland=True, landcolor="#F1EADB", showocean=True, oceancolor="#DCE7EE",
                showlakes=True, lakecolor="#CFE0EE", showrivers=True, rivercolor="#6E9DC4", riverwidth=1.4,
                lonaxis_range=[nd.lon.min() - pad, nd.lon.max() + pad], lataxis_range=[nd.lat.min() - pad, nd.lat.max() + pad])
fig.update_layout(height=430, margin=dict(l=0, r=0, t=10, b=0), legend=dict(orientation="h", y=-0.02))
st.plotly_chart(fig, width="stretch")
L.source("Lieux Pleiades (ou point de région déclaré ; HK4 : point d'échantillonnage du corridor, pas un lieu attesté). "
         "Étiquette : identifiant de l'étape et moyenne des maxima journaliers du mois choisi (NASA POWER 2001–2025). "
         "Aucun trait n'est tracé entre les lieux : l'itinéraire exact n'est pas documenté.")
st.markdown("**Eau et vivres aux étapes** (indépendants du mois)")
L.md_table([dict(étape=f"{r.node_id} · {r.nom}", eau=r.eau, vivres=r.vivres, justification=r.justification)
            for r in nd.itertuples()])
st.caption("« inconnu » : ni les sources ni la géographie ne l'indiquent (jamais converti en « non »).")

# ------------------------------------------------------------------------------------------ 2. alertes par arc et par mois
st.markdown("#### 2. Contraintes climatiques par arc et par mois (relations SUBJECT_TO)")
rows = []
for r in lg.itertuples():
    pts = r.points_climat.split(";")
    sub = cl[cl.point_id.isin(pts)]
    for m in range(1, 13):
        s_ = sub[sub.mois == m]
        rows.append(dict(arc=f"{r.leg_id} ({r.option})", mois=m, tmax=s_.tmax_c.mean(), neige=s_.neige_mm_j.max(),
                         code=2 if (s_.neige_mm_j >= 1).any() else (1 if (s_.tmax_c >= 35).any() else 0)))
al = pd.DataFrame(rows)
z = al.pivot(index="arc", columns="mois", values="code")
t = al.pivot(index="arc", columns="mois", values="tmax")
fig = go.Figure(go.Heatmap(z=z.values, x=MOIS, y=z.index, zmin=0, zmax=2, showscale=False,
                           colorscale=[[0, "#EFE9DC"], [0.5, "#E0A458"], [1, "#7FA7C9"]],
                           text=t.round(0).astype(int).astype(str).values, texttemplate="%{text}",
                           hovertemplate="%{y}<br>%{x} : Tmax moyenne %{text} °C<extra></extra>"))
fig.add_shape(type="rect", x0=mois - 1.5, x1=mois - 0.5, y0=-0.5, y1=len(z) - 0.5,
              line=dict(color=theme.NUIT, width=3))                 # mois choisi
fig.update_layout(height=60 + 34 * len(z), margin=dict(t=10, l=10))
st.plotly_chart(fig, width="stretch")
L.source(f"Chiffre : moyenne des maxima journaliers (°C) des zones traversées ; cadre : {MOIS[mois - 1]} (mois choisi). "
         "Orange : chaleur (une zone ≥ 35 °C) ; bleu : neige (une zone ≥ 1 mm/jour). Normales NASA POWER (MERRA-2) "
         "2001–2025 : approximation déclarée du climat de l'Antiquité.")

# ------------------------------------------------------------------------------------------ 3. météo rapportée
st.markdown("#### 3. Ce que rapportent les sources, à côté des normales")
key = {"HK": ("E17->E18",), "GD": ("E23", "E22->E23"), "PG": ("E15", "E16")}[cas]
w = wx[wx.rattachement.isin(key)]
L.md_table([dict(observation=r.obs_id, passage=r.citation, phénomène=r.phenomene, saison=r.saison,
                 extrait=f"« {r.extrait} »") for r in w.itertuples()])
note = {"HK": "Les normales ne signalent de neige (≥ 1 mm/j) que de janvier à mars sur le versant de Kapisa ; les "
              "sources décrivent une neige profonde au début du printemps 329. Le facteur de neige a été calé sur la durée "
              "rapportée dans l'ancien protocole civil, pas déduit des normales ; ce calage n'est pas utilisé ici pour "
              "valider A3.",
        "GD": "Les normales donnent 40 à 47 °C de maxima moyens en été sur la route côtière ; Arrien rapporte chaleur, "
              "soif et une crue subite. Aucune alerte neige.",
        "PG": "En janvier, les normales donnent 0,46 mm/j de neige aux Portes, sous le seuil de 1 mm/j ; Diodore rapporte "
              "une neige profonde pendant le contournement. Désaccord consigné, non corrigé."}[cas]
L.reading(note, title="Normales et sources")
L.limits("**Correctif du 2026-12-13** : la variable T2M_MAX de la climatologie POWER est le maximum absolu de "
         "2001–2025, et T2M_MAX_AVG la moyenne des maxima mensuels. Les températures affichées sont les moyennes des "
         "maxima JOURNALIERS, recalculées sur les séries journalières. Les alertes chaleur sont passées de 274 à 116 "
         "mois-points (voir experiments/PROTOCOL_v3_ecarts.md).")

# ------------------------------------------------------------------------------------------ 4. cohérence rétrospective
st.markdown("#### 4. Durées rapportées par les sources et simple calcul distance / vitesse (rétrospectif)")
L.limits("Comparaison descriptive des ordres de grandeur : ce calcul descriptif n'optimise aucun itinéraire et n'en "
         "recommande aucun (les itinéraires optimaux sont sur la page « Les choix d'Alexandre ») ; la distance "
         "est la droite entre deux étapes attestées allongée d'un facteur de détour f ∈ [1,2 ; 1,5] (hypothèse).",
         title="Nature")
if cas == "HK":
    v7, c9 = retro["hindou_kouch"]["validation_327"], retro["hindou_kouch"]["calage_329"]
    L.md_table([dict(cas="traversée de 327 (validation)", source=v7["source"], rapporté=f"{v7['observe']} jours",
                     calcul=f"{v7['modele_min']} à {v7['modele_max']} jours (f, facteur de montagne m)",
                     lecture="dans la plage" if v7["dans_la_plage"] else "hors de la plage"),
                dict(cas="traversée de 329 (calage)", source=c9["source"], rapporté="16–17 jours",
                     calcul="facteur de neige s ∈ [{} ; {}]".format(
                         *(L.fr(v, 2) for v in c9["s_compatible_meme_trace_que_327"])),
                     lecture="calage, pas une validation")])
    st.caption(c9["remarque"] + ".")
elif cas == "GD":
    g = retro["gedrosie"]
    L.md_table([dict(source=g["source"], rapporté=f"{g['observe']} jours",
                     calcul=" ; ".join(f"{r['vitesse']}, f = {r['f']} : {r['jours']} j" for r in g["tableau"]))])
    L.reading(f"Désaccord : le calcul est {g['rapport_observe_modele'][0]} à {g['rapport_observe_modele'][1]} fois plus "
              f"court que la durée rapportée (vitesse implicite {g['vitesse_implicite_km_j'][0]}–"
              f"{g['vitesse_implicite_km_j'][1]} km/j). {g['limite']}.", title="Désaccord rapporté, non corrigé")
else:
    pg = retro["portes_persiques"]
    L.md_table([dict(source=pg["source"], distance=f"{pg['distance_km'][0]}–{pg['distance_km'][1]} km",
                     **{"f implicite": f"{pg['f_implicite'][0]}–{pg['f_implicite'][1]}",
                        "f du protocole": f"{pg['f_protocole'][0]}–{pg['f_protocole'][1]}"})])
    L.reading("La distance d'Ératosthène implique un détour de 1,47 à 1,65, au-dessus de la plage du protocole sauf à sa "
              "borne haute : l'hypothèse f ∈ [1,2 ; 1,5] sous-estime probablement les distances de route.",
              title="Accord partiel")

st.markdown("#### Contrôles complémentaires des données (ajoutés après la finalisation)")
try:
    G = D.json_file("amel_climat")
    era5 = D.csv("amel_era5", required=("point_id", "nom", "ecart_tmax_c"))
    hyd = D.csv("amel_hydro", required=("cas", "nom", "distance_riviere_km", "distance_eau_awmc_km"))
    bem = D.csv("amel_bematistes", required=("observation", "de", "vers", "statut"))
except D.DataUnavailable as e:
    L.unavailable("Contrôles complémentaires", e)
else:
    with st.expander("Altitude, seconde réanalyse (ERA5), hydrographie et distances des bématistes"):
        c = st.columns(3)
        L.kpi(c[0], f"{G['points_ecart_altitude_500m']}/{G['points']}", "points dont l'altitude diffère de ≥ 500 m de la maille climatique")
        L.kpi(c[1], f"{G['era5_ecart_tmax_abs_moyen_c']:.2f} °C".replace(".", ","), "écart absolu moyen ERA5 – POWER (moyenne des maxima)")
        L.kpi(c[2], f"{G['etapes_eau_awmc_moins_10km']}/{G['etapes']}", "étapes à moins de 10 km d'une eau intérieure (AWMC)")
        ec = era5.groupby(["point_id", "nom"]).ecart_tmax_c.mean().round(2).reset_index().sort_values("ecart_tmax_c")
        L.md_table([dict(étape=r.nom, **{"écart moyen ERA5 − POWER (°C)": r.ecart_tmax_c}) for r in ec.itertuples()])
        L.md_table([dict(cas=r.cas, étape=r.nom, **{"rivière Natural Earth (km)": "—" if pd.isna(r.distance_riviere_km) else r.distance_riviere_km,
                                                 "eau AWMC (km)": "—" if pd.isna(r.distance_eau_awmc_km) else r.distance_eau_awmc_km})
                    for r in hyd.itertuples()])
        bc = bem[bem.statut == "calculé"]
        L.md_table([dict(observation=r.observation, segment=f"{r.de} → {r.vers}", distance=f"{r.valeur} {r.unite}",
                         orthodromie=f"{r.orthodromie_km:.0f} km", f=f"{r.f_bas:.2f}–{r.f_haut:.2f}", identification=r.identification)
                    for r in bc.itertuples()])
        L.limits("Climat MODERNE : deux réanalyses (POWER, ERA5) qui diffèrent de plusieurs degrés en montagne ; aucune n'est le "
                 "climat antique. Hydrographie : indication géographique, jamais une preuve d'eau disponible. Bématistes : "
                 f"{int((bem.statut != 'calculé').sum())} distances non calculées (extrémité non localisée ou fleuve) ; un facteur "
                 "inférieur à 1 signale une identification ou un nombre douteux.")

