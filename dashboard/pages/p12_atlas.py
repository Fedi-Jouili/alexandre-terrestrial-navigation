import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import html  # noqa: E402
import math  # noqa: E402

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("Atlas de la campagne", "Les territoires, les noms de régions de l'époque et les lieux documentés, sur "
              "des fonds cartographiques savants", natures=("historique",), question="Q1")

try:
    gj = D.json_file("territories")
    labels = D.csv("region_labels", required=("nom", "type", "epoque", "lon", "lat", "longueur_deg", "fiche_pleiades",
                                              "dans_empire_alexandre", "dans_empire_perse", "datation"))
    summ = D.json_file("territories_summary")
    ev = D.events()
    men = D.csv("mentions", required=("cand_id", "citation", "portee", "cible", "valeur", "unite"))
    cross = D.csv("cross", required=("xid", "citation", "portee", "cible", "valeur", "document"))
    curated = D.csv("curated_obs", required=("event_id", "observation_type", "value", "text_source_id"))
except D.DataUnavailable as e:
    L.unavailable("Couches cartographiques", e)
    st.stop()

ev = ev.assign(ordre=range(1, len(ev) + 1))
loc = ev[ev.localise].copy()
LAYERS = (("empire_perse", theme.OR, 0.30, "Empire perse achéménide (emprise AWMC)"),
          ("empire_alexandre", theme.BRIQUE, 0.28, "Empire d'Alexandre (emprise AWMC)"))
EARLY, LATE = "classique ou achéménide", "hellénistique seulement (après 330)"


def geo(fig: go.Figure, lon=(15, 90), lat=(18, 47), height=600) -> go.Figure:
    fig.update_geos(projection_type="natural earth", lonaxis_range=list(lon), lataxis_range=list(lat),
                    showcountries=False, showcoastlines=True, coastlinecolor="#A0937A", showland=True,
                    landcolor="#F5F0E6", showocean=True, oceancolor="#E3ECEF", showlakes=True, lakecolor="#E3ECEF",
                    showrivers=True, rivercolor="#BFD4DC", showframe=True, framecolor="#D9CDB4")
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=-0.02, x=0, bgcolor="rgba(251,248,241,0.9)"))
    return fig


def empires(fig: go.Figure, keys=("empire_perse", "empire_alexandre"), fill=True, legend=True) -> None:
    for key, color, opacity, name in LAYERS:
        if key not in keys:
            continue
        feats = [f for f in gj["features"] if f["properties"]["couche"] == key]
        face = color if fill else "rgba(0,0,0,0)"               # contour seul : remplissage transparent
        fig.add_trace(go.Choropleth(
            geojson=dict(type="FeatureCollection", features=feats), locations=[f["id"] for f in feats],
            z=[1] * len(feats), featureidkey="id", colorscale=[[0, face], [1, face]], showscale=False,
            marker=dict(opacity=opacity if fill else 0.9, line=dict(color=color, width=1.2 if fill else 1.6)),
            name=name if fill else name.replace("(emprise", "(limite de l'emprise"), showlegend=legend,
            hovertemplate=name + "<extra></extra>"))


def pick_labels(df: pd.DataFrame, types, epoques, max_n: int, obstacles=()) -> pd.DataFrame:
    """Noms à afficher : dans une emprise, les plus longs tracés d'abord, sans chevauchement entre eux ni avec les
    marqueurs des épisodes (obstacles : liste de (lon, lat))."""
    d = df[df.type.isin(types) & df.epoque.isin(epoques) & (df.dans_empire_alexandre | df.dans_empire_perse)]
    keep, placed, pos = [], [(x, y, 0.7) for x, y in obstacles], {}
    for r in d.sort_values("longueur_deg", ascending=False).itertuples():
        w = 0.24 * len(r.nom) + 0.6                              # demi-largeur approximative du libellé, en degrés
        for dx, dy in ((0, 0), (0, 1.8), (0, -1.8), (0, 2.6), (0, -2.6), (2.5, 0), (-2.5, 0)):  # décalage si occupé
            x0, y0 = r.lon + dx, r.lat + dy
            if all(abs(x0 - x) > w + wx or abs(y0 - y) > 1.6 for x, y, wx in placed):
                placed.append((x0, y0, w))
                keep.append(r.Index)
                pos[r.Index] = (x0, y0)
                break
        if len(keep) >= max_n:
            break
    out = d.loc[keep].copy()
    out["lon"], out["lat"] = [pos[i][0] for i in keep], [pos[i][1] for i in keep]
    return out


def label_trace(fig: go.Figure, d: pd.DataFrame, name: str, color: str, italic: bool, size: int) -> None:
    if d.empty:
        return
    text = d.nom.str.upper() if not italic else d.nom
    fig.add_trace(go.Scattergeo(lon=d.lon, lat=d.lat, mode="text", text=text, name=name,
                                textfont=dict(size=size, color=color, family="Georgia, serif",
                                              style="italic" if italic else "normal"),
                                customdata=d[["nom", "fiche_pleiades", "datation"]].values,
                                hovertemplate="%{customdata[0]}<br>fiche Pleiades : %{customdata[1]}<br>%{customdata[2]}"
                                              "<extra></extra>"))


def events_trace(fig: go.Figure, d: pd.DataFrame, numbers: bool = True, name: str = "épisodes du récit (Arrien)") -> None:
    for part, nm, symbol in ((d[~d.etendue], name + " : lieu ponctuel", "circle"),
                             (d[d.etendue], name + " : entité étendue", "diamond")):
        if part.empty:
            continue
        fig.add_trace(go.Scattergeo(
            lon=part.lon, lat=part.lat, mode="markers+text" if numbers else "markers", name=nm,
            text=part.ordre.astype(str) if numbers else None, textposition="top center",
            textfont=dict(size=11, color=theme.NUIT),
            marker=dict(size=11, symbol=symbol, color=theme.NUIT, line=dict(width=1.2, color="white")),
            customdata=part[["label_fr", "year_bce", "title", "citation"]].values,
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} av. J.-C.<br>lieu Pleiades : %{customdata[2]}"
                          "<br>%{customdata[3]}<extra></extra>"))


# ------------------------------------------------------------------------------------------ 1. territoires
st.markdown("#### 1. Les territoires : de l'empire perse à l'empire d'Alexandre")
exp = L.exploring()
c = st.columns(5) if exp else None
show = dict(perse=True, alexandre=True, regions=True, peuples=False, tardifs=False)
if exp:
    show["perse"] = c[0].checkbox("Empire perse", True)
    show["alexandre"] = c[1].checkbox("Empire d'Alexandre", True)
    show["regions"] = c[2].checkbox("Noms de régions", True)
    show["peuples"] = c[3].checkbox("Noms de peuples", False)
    show["tardifs"] = c[4].checkbox("Noms attestés seulement après 330", False,
                                     help="Noms attestés par Pleiades à l'époque hellénistique seulement (330–30) : "
                                          "certains sont postérieurs à Alexandre (ex. la Galatie, après 278).")
fig = go.Figure()
empires(fig, keys=[k for k, flag in (("empire_perse", show["perse"]), ("empire_alexandre", show["alexandre"])) if flag])
n_max = 45 if exp else 26
obst = list(zip(loc.lon, loc.lat))
if show["regions"]:
    label_trace(fig, pick_labels(labels, ["région"], [EARLY], n_max, obst), "noms de régions (attestés avant 330)",
                theme.NUIT, False, 11)
if show["tardifs"]:
    label_trace(fig, pick_labels(labels, ["région"], [LATE], n_max // 2, obst),
                "noms de régions attestés seulement après 330", theme.GRIS, True, 10)
if show["peuples"]:
    label_trace(fig, pick_labels(labels, ["peuple"], [EARLY], n_max // 2, obst), "noms de peuples (attestés avant 330)",
                "#6B4E2E", True, 10)
events_trace(fig, loc)
st.plotly_chart(geo(fig), width="stretch")
L.source("emprises : AWMC geodata, Cultural-Data/political_shading (licence ODbL 1.0, d'après le Barrington Atlas) ; "
         "noms : AWMC regional_names_linework, datés par Pleiades ; épisodes : historical_events.csv × places.csv")

le = summ["lieux_episodes"]
out = [x for x in le["detail"] if x.get("localise") and not x.get("empire_alexandre")]
src = summ["sources"]
L.reading(
    f"L'emprise de l'empire d'Alexandre tracée par l'AWMC s'étend de {L.fr(src['empire_alexandre']['emprise_lon_lat'][0], 1)}° "
    f"à {L.fr(src['empire_alexandre']['emprise_lon_lat'][2], 1)}° de longitude est. "
    f"**{le['dans_empire_alexandre']} des {le['localises']} lieux d'épisodes localisés** (Pleiades) tombent dans cette "
    f"emprise, issue d'une autre source : les deux sources concordent. Les {len(out)} autres : "
    + " ; ".join(f"{html.escape(ev.set_index('event_id').label_fr[x['event_id']])} "
                 + (f"({L.fr(x['empire_alexandre_distance_km'], 1)} km de la limite)" if x.get('empire_alexandre_distance_km') is not None
                  else "(distance à la limite non calculée)") for x in out)
    + "."
    + (" Tyr était une île (Arrien, Anab. 2.18) : son point tombe en mer par rapport au trait de côte simplifié."
       if any(x["event_id"] == "E08" for x in out) else "")
    + (" " + ", ".join(html.escape(ev.set_index("event_id").label_fr[x["event_id"]]) for x in out
                       if ev.set_index("event_id").lon[x["event_id"]] > 70)
       + " : à l'est de la limite orientale tracée (Pendjab)." if any(ev.set_index("event_id").lon[x["event_id"]] > 70
                                                                      for x in out) else ""))
L.limits("Les emprises sont des **reconstructions cartographiques modernes** (AWMC, d'après le Barrington Atlas) : "
         "limites simplifiées, et non lignes attestées ; contrôle inégal selon les régions ; date de référence non "
         "précisée dans les fichiers. Les noms de régions sont ceux de l'atlas, retenus seulement s'ils sont attestés "
         "avant 330 (périodes classique ou achéménide de Pleiades) ; les noms non datés sont écartés. Certains noms "
         "désignent des régions homonymes : la fiche Pleiades, affichée au survol, lève l'ambiguïté (« Assyria » au "
         "bord de la mer Noire est la Leukosyria, distincte de l'Assyrie mésopotamienne). Le fond de carte (côtes, "
         "fleuves) est moderne.")

# ------------------------------------------------------------------------------------------ 2. chronologie
st.markdown("#### 2. La campagne dans le temps")
years = sorted(loc.year_bce.unique(), reverse=True)
year = st.select_slider("Année (av. J.-C., chronologie conventionnelle)", options=years, value=years[0])
past, now = loc[loc.year_bce > year], loc[loc.year_bce == year]
fig = go.Figure()
empires(fig, keys=["empire_alexandre"], fill=False, legend=True)
if len(past):
    fig.add_trace(go.Scattergeo(lon=past.lon, lat=past.lat, mode="markers", name="épisodes des années précédentes",
                                marker=dict(size=8, color="#B9AC92", line=dict(width=0.8, color="white")),
                                text=past.label_fr, hovertemplate="%{text}<extra></extra>"))
fig.add_trace(go.Scattergeo(lon=now.lon, lat=now.lat, mode="markers+text", name=f"épisodes de {year}",
                            text=now.ordre.astype(str), customdata=now.label_fr, textposition="top center",
                            textfont=dict(size=12, color=theme.BRIQUE),
                            marker=dict(size=14, color=theme.BRIQUE, line=dict(width=1.5, color="white")),
                            hovertemplate="%{text}. %{customdata}<extra></extra>"))
st.plotly_chart(geo(fig, lon=(18, 80), lat=(20, 46), height=520), width="stretch")
items = ev[ev.year_bce == year]
st.markdown(f"**{year} av. J.-C.** : " + " ; ".join(
    f"{r.ordre}. {html.escape(r.label_fr)} ({r.citation}{'' if r.localise else ', non localisé'})" for r in items.itertuples()))
st.caption("Aucun trait ne relie les lieux : une succession dans le récit n'est pas une route attestée. Les années sont "
           "conventionnelles (champ date_certainty).")

# ------------------------------------------------------------------------------------------ 3. documentation
st.markdown("#### 3. Où les sources lues donnent-elles des chiffres ?")
EXCL = {"doublon", "hors_sujet", "hors_corpus"}


def own(cible, eid: str) -> bool:
    s = str(cible)
    return s.startswith(eid) and not s.startswith(eid + "->")


rows = []
for r in ev.itertuples():
    m = men[men.cible.map(lambda x: own(x, r.event_id)) & ~men.portee.isin(EXCL)]
    x = cross[cross.cible.map(lambda y: own(y, r.event_id)) & ~cross.portee.isin(EXCL)]
    o = curated[curated.event_id == r.event_id]
    rows.append(dict(event_id=r.event_id, ordre=r.ordre, episode=r.label_fr, arrien=len(m), autres_auteurs=len(x),
                     observations_curees=len(o), total=len(m) + len(x) + len(o),
                     portees=", ".join(sorted({L.portee(v) for v in set(m.portee) | set(x.portee)}))))
cnt = pd.DataFrame(rows).merge(ev[["event_id", "lat", "lon", "localise", "year_bce"]], on="event_id")
geo_c = cnt[cnt.localise]
fig = go.Figure()
empires(fig, keys=["empire_alexandre"], fill=False, legend=False)
z = geo_c[geo_c.total == 0]
nz = geo_c[geo_c.total > 0]
fig.add_trace(go.Scattergeo(lon=z.lon, lat=z.lat, mode="markers", name="aucune valeur chiffrée relevée",
                            marker=dict(size=9, symbol="circle-open", color=theme.GRIS, line=dict(width=1.5)),
                            text=z.episode, hovertemplate="%{text} : aucune valeur chiffrée<extra></extra>"))
fig.add_trace(go.Scattergeo(lon=nz.lon, lat=nz.lat, mode="markers", name="valeurs chiffrées relevées (taille ∝ √n)",
                            marker=dict(size=[9 + 6 * math.sqrt(t) for t in nz.total], color=theme.VERT, opacity=0.8,
                                        line=dict(width=1, color="white")),
                            customdata=nz[["episode", "total", "arrien", "autres_auteurs", "portees"]].values,
                            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} valeur(s) : Arrien %{customdata[2]},"
                                          " Diodore ou Plutarque %{customdata[3]}<br>%{customdata[4]}<extra></extra>"))
st.plotly_chart(geo(fig, lon=(18, 80), lat=(20, 46), height=500), width="stretch")
with_n = int((cnt.total > 0).sum())
top = pd.Series(", ".join(cnt.portees).split(", ")).replace("", pd.NA).dropna().value_counts()
L.reading(f"**{with_n} épisodes sur {len(cnt)}** ont au moins une valeur chiffrée rattachée par les passages lus "
          f"({int(cnt.total.sum())} valeurs utiles, doublons et mentions hors sujet exclus) ; "
          f"{len(cnt) - with_n} n'en ont aucune. Portées les plus fréquentes : "
          + ", ".join(f"{k} ({v} épisodes)" for k, v in top.head(4).items())
          + ". Une portion de trajet n'est pas le coût d'un segment entre deux épisodes : la couverture des segments "
          "est analysée à la page Testabilité historique.")
L.limits("Une absence de chiffre signifie « rien de relevé dans les passages lus » (traductions d'Arrien, de Diodore "
         "XVII et de Plutarque), pas une absence dans toutes les sources. Seules les mentions rattachées à un épisode "
         "par son identifiant sont comptées ; c'est un état de la documentation, pas une mesure de l'importance des lieux.")
if exp:
    st.dataframe(cnt[["ordre", "episode", "year_bce", "arrien", "autres_auteurs", "observations_curees", "total",
                      "portees"]], hide_index=True, width="stretch")
    st.markdown("**Contrôle de cohérence entre sources** (lieux Pleiades et emprises AWMC)")
    st.dataframe(pd.DataFrame(le["detail"]), hide_index=True, width="stretch")
    L.source("Data/processed/territories_summary.json (src/preprocessing/territories.py)")

# ------------------------------------------------------------------------------------------ 4. segments documentés
st.markdown("#### 4. Ce que les sources documentent, segment par segment (matrice v2)")
try:
    segc = D.csv("seg_cov_v2", required=("segment", "de", "vers", "statut", "complet", "unites", "auteurs"))
    decs = D.csv("decisions", required=("did", "segment_decision", "choix", "option_retenue", "motif_rapporte"))
except D.DataUnavailable as e:
    L.unavailable("Couverture des segments", e)
    st.stop()
SEG_STYLE = {"coût complet documenté": theme.VERT, "portions documentées": "#8DB580",
             "indicateur indirect seulement": theme.OR, "non documenté": theme.BRIQUE}
pos = ev.set_index("event_id")[["lon", "lat", "localise", "ordre"]]
mid = []
for r in segc.itertuples():
    a, b = pos.loc[r.de], pos.loc[r.vers]
    ok = bool(a.localise and b.localise)
    dl = decs[decs.segment_decision == r.segment]
    mid.append(dict(segment=r.segment, statut=r.statut, complet=r.complet, unites=r.unites, auteurs=r.auteurs,
                    n=int(r.n_directes + r.n_indirectes), localise=ok,
                    lon=(a.lon + b.lon) / 2 if ok else None, lat=(a.lat + b.lat) / 2 if ok else None,
                    titre=f"{int(a.ordre)} → {int(b.ordre)}",
                    decisions="<br>".join(f"{d.did} : {d.choix} → {d.option_retenue}" for d in dl.itertuples()),
                    n_dec=len(dl)))
mid = pd.DataFrame(mid)
fig = go.Figure()
empires(fig, keys=["empire_alexandre"], fill=False, legend=False)
fig.add_trace(go.Scattergeo(lon=loc.lon, lat=loc.lat, mode="markers+text", text=loc.ordre.astype(str),
                            textposition="top center", textfont=dict(size=9, color=theme.GRIS), name="épisodes (numéros)",
                            marker=dict(size=6, color=theme.GRIS), hovertext=loc.label_fr, hoverinfo="text"))
m_ = mid[mid.localise]
for statut, color in SEG_STYLE.items():
    d = m_[m_.statut == statut]
    if d.empty:
        continue
    fig.add_trace(go.Scattergeo(
        lon=d.lon, lat=d.lat, mode="markers", name=f"segment : {statut} ({len(d)})",
        marker=dict(size=14, symbol="square", color=color, line=dict(width=1.2, color="white")),
        customdata=d[["segment", "titre", "statut", "complet", "unites", "auteurs", "n"]].values,
        hovertemplate="<b>segment %{customdata[1]}</b> (%{customdata[0]})<br>%{customdata[2]}<br>coût complet : "
                      "%{customdata[3]}<br>unités : %{customdata[4]}<br>%{customdata[6]} observation(s) : "
                      "%{customdata[5]}<extra></extra>"))
dd = m_[m_.n_dec > 0]
fig.add_trace(go.Scattergeo(
    lon=dd.lon, lat=dd.lat + 1.3, mode="markers", name=f"choix d'itinéraire attesté ({int(dd.n_dec.sum())} décisions)",
    marker=dict(size=15, symbol="star", color=theme.NUIT, line=dict(width=1, color="white")),
    customdata=dd[["titre", "decisions"]].values,
    hovertemplate="<b>segment %{customdata[0]}</b><br>%{customdata[1]}<extra></extra>"))
st.plotly_chart(geo(fig, lon=(18, 80), lat=(20, 46), height=520), width="stretch")
hors = mid[~mid.localise]
vc = mid.statut.value_counts()
L.reading(f"Chaque carré situe **un segment** du récit (de l'épisode n à l'épisode n+1) : il est placé à mi-distance "
          "à vol d'oiseau, **pour le repérer seulement** ; aucun tracé n'est dessiné, car la route suivie entre deux "
          "épisodes n'est pas connue. Couleur : ce que les sources chiffrent pour ce segment — "
          + " ; ".join(f"{k} : {vc.get(k, 0)}" for k in SEG_STYLE) + " (sur 24). Les étoiles marquent les segments où "
          "une source nomme une alternative (décisions D01 à D10). "
          + (f"Segments non placés (un épisode non localisé) : {', '.join(hors.segment)}." if len(hors) else ""))
L.limits("Une carte réelle ne porte ni chemin optimal ni itinéraire alternatif : la valeur et la difficulté des lieux "
         "ne sont pas identifiables et les alternatives ne sont presque jamais chiffrées (page Testabilité "
         "historique). La comparaison « chemin observé / chemin optimal » n'est montrée que sur des graphes abstraits "
         "(page Laboratoire). « Indicateur indirect » : distance tirée d'un autre voyage ou d'une géographie (Hérodote, "
         "Xénophon, Strabon), jamais une mesure de la marche d'Alexandre.")
if exp:
    st.dataframe(mid.drop(columns=["lon", "lat"]), hide_index=True, width="stretch")
L.source("Data/processed/segment_coverage_v2.csv, Data/metadata/documented_decisions.csv (src/graphs/availability_v2.py)")
