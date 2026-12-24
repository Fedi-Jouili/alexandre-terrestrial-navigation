import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("Données et qualité", "Ce qui a été collecté, ce qui est exploitable, et ce qui manque",
              natures=("historique",), question="Q1 · Q4")

try:
    inv = D.csv("inventory", required=("dataset", "institution", "statut", "licence", "licence_verifiee"))
    men = D.csv("mentions", required=("cand_id", "portee"))
    cross = D.csv("cross", required=("xid", "portee", "document"))
    cov = D.csv("coverage", required=("segment", "cout_segment_complet", "cout_partiel_n"))
    trans = D.csv("transformations")
except D.DataUnavailable as e:
    L.unavailable("Données", e)
    st.stop()

st.markdown("#### 1. Inventaire des sources de données")
counts = inv.statut.value_counts().rename_axis("statut").reset_index(name="sources")
fig = px.bar(counts, x="sources", y="statut", orientation="h", text="sources", color_discrete_sequence=[theme.NUIT])
fig.update_layout(height=320, yaxis_title="", xaxis_title="nombre de sources", title=f"{len(inv)} sources inventoriées")
st.plotly_chart(fig, width="stretch")
L.reading(f"{int(inv.statut.isin(['Déjà disponible localement', 'Téléchargé et validé']).sum())} sources sur {len(inv)} "
          "ont été obtenues. Les autres demandent une authentification, ne se téléchargent pas automatiquement, ou "
          "ne servent qu'à la méthodologie. Aucune donnée n'a été inventée pour combler ces manques.")
if L.exploring():
    st.dataframe(inv[["dataset", "institution", "statut", "licence", "licence_verifiee", "n_observations"]],
                 hide_index=True, width="stretch")
L.source("inventaire des sources de données du projet")

geo_path = ROOT/"results/geo/chiffres_donnees_geo.json"
if geo_path.exists():
    geo = json.loads(geo_path.read_text(encoding="utf-8"))
    st.markdown("#### Données géographiques : lieux, climat, relief")
    a,b,c = st.columns(3)
    a.metric("Lieux dans l’emprise", L.fr(geo["lieux_zone"], 0))
    b.metric("Cellules POWER", geo["power_points"])
    c.metric("Dalles de contrôle altimétrique", geo["mnt_dalles"])
    st.write(f"Neige manquante dans {geo['power_manquants_par_variable_pct']['PRECSNOLAND']} % des mesures. "
             "Le modèle utilise la cellule complète la plus proche. Le relief lissé peut abaisser des cols "
             "de plus de 400 m. L’hydrographie renseigne les franchissements, sans garantie d’eau potable.")
    st.caption("POWER 2001–2025 · WorldClim 1970–2000 · GMTED2010 et Copernicus GLO-90 · Pleiades et AWMC. "
               "Ces observations modernes servent à comparer des hypothèses.")

st.markdown("#### 2. Tables traitées : dimensions, pertes, valeurs manquantes, doublons")
rows = []
TABLES = {"events": "épisodes historiques", "places": "lieux Pleiades", "curated_obs": "observations historiques",
          "mentions": "mentions chiffrées d'Arrien", "cross": "mentions chiffrées de Diodore et Plutarque",
          "availability": "matrice de disponibilité de l'information", "coverage": "couverture des segments du récit"}
for key, idcol in (("events", "event_id"), ("places", "place_id"), ("curated_obs", "obs_id"), ("mentions", "cand_id"),
                   ("cross", "xid"), ("availability", "code"), ("coverage", "segment")):
    d = D.csv(key)
    rows.append(dict(table=TABLES[key], lignes=len(d), colonnes=d.shape[1],
                     cellules_manquantes=L.pct(d.isna().mean().mean()),
                     identifiants_en_double=int(d[idcol].duplicated().sum())))
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
st.caption("Pertes de chaque transformation (journal du pipeline) :")
st.dataframe(trans, hide_index=True, width="stretch")
if L.exploring():
    pl = D.csv("places")
    miss = pl.isna().mean().sort_values(ascending=False).rename("part manquante").reset_index()
    fig = px.bar(miss, x="index", y="part manquante", color_discrete_sequence=[theme.BRIQUE])
    fig.update_layout(height=320, xaxis_title="colonne de la table des lieux", yaxis_tickformat=".0%",
                      title="Valeurs manquantes des lieux Pleiades retenus")
    st.plotly_chart(fig, width="stretch")
L.reading("Aucun identifiant n'est dupliqué dans les tables traitées. Les valeurs manquantes sont conservées "
          "comme telles : une absence n'est jamais remplacée par zéro.")

st.markdown("#### 3. Ce que mesurent les mentions chiffrées des sources")
m = (men.assign(auteur="Arrien").rename(columns={"cand_id": "id"})[["id", "auteur", "portee"]])
x = cross.assign(auteur=cross.document.map(lambda s: "Diodore" if s.startswith("diodore") else "Plutarque")).rename(
    columns={"xid": "id"})[["id", "auteur", "portee"]]
allm = pd.concat([m, x])
tab = allm.groupby(["portee", "auteur"]).size().reset_index(name="mentions")
order = tab.groupby("portee").mentions.sum().sort_values().index.tolist()
fig = px.bar(tab, x="mentions", y="portee", color="auteur", orientation="h", category_orders={"portee": order},
             color_discrete_map={"Arrien": theme.NUIT, "Diodore": theme.OR, "Plutarque": theme.VERT})
fig.update_layout(height=520, yaxis_title="portée de la mention (verdict de lecture)", xaxis_title="mentions",
                  title=f"{len(allm)} mentions chiffrées repérées automatiquement puis lues une à une")
st.plotly_chart(fig, width="stretch")
full = int((men.portee == "segment_complet").sum())
L.reading(f"Le repérage automatique surestime fortement l'information utile : sur {len(men)} mentions d'Arrien, "
          f"{full} seule mesure un segment complet entre deux événements consécutifs. Les autres sont des doublons, "
          "des dimensions locales (largeur d'un fleuve…), des portions de trajet, des séjours ou des mentions hors "
          "sujet. C'est ce qui justifie la lecture individuelle de chaque mention.")
L.limits("Lecture en traduction anglaise ; seules les mentions chiffrées sont repérées ; les verdicts de lecture ont "
         "été établis par l'assistant d'IA et doivent être relus par l'équipe. Quinte-Curce n'est pas dans le corpus.")
L.source("mentions chiffrées lues une à une : Arrien, Diodore, Plutarque")

st.markdown("#### 4. Couverture des 24 segments du récit")
cat = pd.Series(["coût complet" if c != "non documenté" else ("portions seulement" if p > 0 else "rien")
                 for c, p in zip(cov.cout_segment_complet, cov.cout_partiel_n)], name="information")
vc = cat.value_counts().reindex(["coût complet", "portions seulement", "rien"]).fillna(0).astype(int)
fig = go.Figure(go.Bar(x=vc.values, y=vc.index, orientation="h", text=vc.values,
                       marker_color=[theme.VERT, theme.OR, theme.BRIQUE]))
fig.update_layout(height=260, xaxis_title="segments", title="Coût de déplacement documenté par segment narratif")
st.plotly_chart(fig, width="stretch")
L.reading(f"Le coût complet d'un segment n'est documenté que pour {vc['coût complet']} segment sur {len(cov)} ; "
          f"{vc['portions seulement']} n'ont que des portions de trajet et {vc['rien']} n'ont rien. Aucune "
          "alternative (itinéraire non emprunté) n'est chiffrée : c'est la condition C-A d'E2 qui manque (Q4).")
if L.exploring():
    st.dataframe(cov, hide_index=True, width="stretch")
L.source("couverture des 24 segments du récit, d'après les mentions vérifiées")

if L.exploring():
    st.markdown("#### 5. Versions des jeux de données lus par le tableau de bord")
    st.dataframe(D.file_status().drop(columns=["fichier"]).rename(columns={"cle": "jeu de données"}),
                 hide_index=True, width="stretch")
