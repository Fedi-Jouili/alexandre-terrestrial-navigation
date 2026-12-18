import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import html  # noqa: E402

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("Contexte historique", "Les 25 événements du corpus d'Arrien, leur localisation et ce que disent les "
              "sources", natures=("historique",), question="Q1")

try:
    ev = D.events()
    curated = D.csv("curated_obs", required=("event_id", "observation_type", "value", "text_source_id"))
    men = D.csv("mentions", required=("cand_id", "citation", "portee", "cible", "valeur", "unite"))
    cross = D.csv("cross", required=("xid", "citation", "portee", "cible", "valeur", "document"))
except D.DataUnavailable as e:
    L.unavailable("Données historiques", e)
    st.stop()

ev = ev.assign(ordre=range(1, len(ev) + 1))
PRECISION = {"precise": "précise (« precise »)", "rough": "approximative (« rough »)"}
ev["incertitude"] = ev.match_method.map({"nom unique": "faible (nom unique)"}).fillna("moyenne (homonymes résolus à la main)")
ev.loc[~ev.localise, "incertitude"] = "non localisé"

with st.expander("Filtres", expanded=L.exploring()):
    f1, f2, f3 = st.columns(3)
    years = f1.slider("Années (av. J.-C.)", 323, 334, (323, 334))
    types = f2.multiselect("Type d'événement", sorted(ev.event_type.unique()), default=sorted(ev.event_type.unique()), placeholder="aucune sélection")
    books = f3.multiselect("Livre de l'Anabase d'Arrien", sorted(ev.arrian_book.unique()),
                           default=sorted(ev.arrian_book.unique()), placeholder="aucune sélection")
    st.caption("Région : le corpus ne contient pas de découpage régional établi ; plutôt que d'en inventer un, on "
               "filtre par livre d'Arrien, qui suit les grandes phases de la campagne.")
sel = ev[(ev.year_bce.between(years[0], years[1])) & ev.event_type.isin(types) & ev.arrian_book.isin(books)]

st.markdown("#### Carte des lieux documentés")
geo = sel[sel.localise]
fig = go.Figure()
if L.exploring() and st.checkbox("Afficher aussi les lieux antiques candidats de Pleiades (contexte, non datés finement)"):
    pl = D.csv("places", required=("lat", "lon", "title"), usecols=("lat", "lon", "title"))
    fig.add_trace(go.Scattergeo(lon=pl.lon, lat=pl.lat, mode="markers", name="lieux Pleiades candidats",
                                marker=dict(size=3, color="#B9AC92"), text=pl.title, hoverinfo="text"))
for k, (part, name, symbol) in enumerate(((geo[~geo.etendue], "lieu ponctuel (ville, site)", "circle"),
                                          (geo[geo.etendue], "entité étendue (fleuve, peuple, région, col) : "
                                                             "point représentatif", "diamond"))):
    fig.add_trace(go.Scattergeo(
        lon=part.lon, lat=part.lat, mode="markers", name=name,
        marker=dict(size=12 if symbol == "circle" else 13, symbol=symbol, color=-part.year_bce, cmin=-334, cmax=-323,
                    colorscale=[[0, theme.OR], [1, theme.BRIQUE]], line=dict(width=1, color="white"), showscale=k == 0,
                    colorbar=dict(title="année<br>av. J.-C.", tickvals=[-334, -330, -326, -323],
                                  ticktext=["334", "330", "326", "323"])),
        customdata=part[["label_fr", "year_bce", "title", "citation", "incertitude"]].values,
        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} av. J.-C.<br>lieu Pleiades : %{customdata[2]}"
                      "<br>%{customdata[3]}<br>localisation : %{customdata[4]}<extra></extra>"))
# Deux événements au même lieu (ex. entrée à Babylone et retour à Babylone) : un seul libellé « 13, 24 ».
same = geo.assign(k=geo.lat.round(4).astype(str) + "," + geo.lon.round(4).astype(str))
labels = same.groupby("k", sort=False).agg(lat=("lat", "first"), lon=("lon", "first"),
                                           txt=("ordre", lambda s: ", ".join(map(str, s))))
# Lieux très proches (ex. Opis et Babylone) : libellés écartés à gauche et à droite pour rester lisibles.
placed, where = [], []
for r in labels.itertuples():
    near = [i for i, (a, b) in enumerate(placed) if abs(r.lat - a) < 1.5 and abs(r.lon - b) < 1.5]
    where.append("middle right" if near else "top center")
    for i in near:
        where[i] = "middle left"
    placed.append((r.lat, r.lon))
fig.add_trace(go.Scattergeo(lon=labels.lon, lat=labels.lat, mode="text", text=labels.txt, textposition=where,
                            textfont=dict(size=12, color=theme.NUIT), hoverinfo="skip", showlegend=False))
fig.update_geos(projection_type="natural earth", lonaxis_range=[18, 82], lataxis_range=[18, 46], showcountries=True,
                countrycolor="#D9CDB4", showcoastlines=True, coastlinecolor="#A0937A", showland=True,
                landcolor="#F5F0E6", showocean=True, oceancolor="#E3ECEF", showrivers=True, rivercolor="#BFD4DC")
fig.update_layout(height=540, margin=dict(l=0, r=0, t=10, b=0), legend=dict(orientation="h", y=-0.02))
st.plotly_chart(fig, width="stretch")
L.source("Data/processed/historical_events.csv (citations d'Arrien vérifiées) × Data/processed/places.csv (Pleiades)")
L.limits("Les numéros donnent l'ordre du récit d'Arrien ; aucun trait ne les relie, car une succession dans le "
         "récit n'est pas une route attestée. Les losanges marquent des entités étendues (fleuves, peuple, région, "
         f"col : {int(geo.etendue.sum())} épisodes) que Pleiades ne localise que par un point représentatif. Le fond "
         "de carte (côtes, fleuves, frontières) est moderne. "
         f"{L.nombre(int((~ev.localise).sum()), 'événement n’a', 'événements n’ont')} pas de lieu Pleiades ; "
         f"{int((ev.match_method == 'résolution manuelle documentée').sum())} lieux ont été choisis à la main parmi "
         "des homonymes, choix documentés (voir « Un événement en détail »).")

st.markdown("#### Chronologie")
t = go.Figure()
for i, (kind, g) in enumerate(sel.groupby("event_type", sort=False)):
    t.add_trace(go.Scatter(x=g.year_bce, y=g.ordre, mode="markers+text", name=kind, text=g.label_fr,
                           textposition="middle right", cliponaxis=False,
                           marker=dict(size=11, color=theme.SERIES[i % len(theme.SERIES)]),
                           customdata=g[["event_type", "citation"]].values,
                           hovertemplate="%{text}<br>%{customdata[0]} · %{customdata[1]}<extra></extra>"))
t.update_layout(height=max(340, 26 * len(sel) + 120),
                xaxis=dict(range=[334.5, 321.6], title="année av. J.-C.", dtick=1),
                yaxis=dict(autorange="reversed", title="ordre dans le récit"),
                legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title="type d'événement : "),
                margin=dict(t=40, r=40))
st.plotly_chart(t, width="stretch")
L.source("années conventionnelles (champ date_certainty) ; Arrien, Anabase, trad. Chinnock 1884")

st.markdown("#### Un événement en détail")
choice = st.selectbox("Événement", sel.event_id + " — " + sel.label_fr, index=0 if len(sel) else None)
if choice:
    e = sel[sel.event_id == choice.split(" — ")[0]].iloc[0]
    a, b = st.columns([1.1, 1])
    with a:
        st.markdown(f"**{html.escape(e.label_fr)}** — {e.year_bce} av. J.-C. ({e.date_certainty})")
        st.markdown(f"- Type : {e.event_type}\n- **Attesté** : {e.citation} (passage relu, toponyme trouvé : "
                    f"{'oui' if e.toponym_in_cited_text else 'non'})")
        if e.localise:
            st.markdown(f"- **Interprétation** : lieu Pleiades « {html.escape(str(e.title))} » "
                        f"([fiche](https://pleiades.stoa.org/places/{int(e.pleiades_id)})), appariement : "
                        f"{e.match_method} ; précision des coordonnées dans Pleiades : "
                        f"{PRECISION.get(e.location_precision, e.location_precision)}")
        else:
            st.markdown("- **Non localisé** : aucun lieu Pleiades retenu")
    with b:
        rows = []
        for r in curated[curated.event_id == e.event_id].itertuples():
            rows.append(dict(auteur=r.text_source_id, nature="observation curée", valeur=f"{r.value} {r.unit if pd.notna(r.unit) else ''}",
                             type=r.observation_type, citation=f"{r.book}.{r.chapter}"))
        for r in men[men.cible.astype(str).str.contains(e.event_id)].itertuples():
            rows.append(dict(auteur="Arrien", nature=r.portee, valeur=f"{r.valeur} {r.unite if pd.notna(r.unite) else ''}",
                             type="mention chiffrée vérifiée", citation=r.citation))
        for r in cross[cross.cible.astype(str).str.contains(e.event_id)].itertuples():
            rows.append(dict(auteur="Diodore" if r.document.startswith("diodore") else "Plutarque", nature=r.portee,
                             valeur=str(r.valeur), type="mention chiffrée vérifiée", citation=r.citation))
        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.info("Aucune valeur chiffrée relevée pour cet événement dans les passages lus.")
    st.caption("« Attesté » : ce que dit le texte. « Interprétation » : le rattachement du toponyme à un lieu "
               "Pleiades, choix documenté du projet.")

if L.exploring():
    st.markdown("#### Tous les événements")
    st.dataframe(sel[["ordre", "event_id", "label_fr", "event_type", "year_bce", "date_certainty", "title", "citation",
                      "incertitude"]], hide_index=True, width="stretch")
