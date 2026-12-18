"""Figures de la page « Cartographie et comparaison des trajectoires » (Plotly, carte MapLibre et graphe abstrait).

Palette imposée (légende commune aux deux espaces) :
- bleu foncé  : trajectoire historique documentée (segments SCHÉMATIQUES, en pointillés) ;
- rouge       : solution de durée minimale (réseau abstrait) ;
- vert        : solution de déficit en eau minimal (réseau abstrait) ;
- orange      : solution choisie sur le front de Pareto ;
- gris        : arcs non sélectionnés ;
- rouge foncé : arcs fermés ou contraintes incompatibles.
"""
from __future__ import annotations

import html
import math

import plotly.graph_objects as go

from dashboard.components import theme

HIST, HIST_SUITE = theme.NUIT, "#4C6E8C"
DUREE, DEFICIT, PARETO, NONSEL, FERME = "#C62828", "#2E7D32", "#EF8A17", "#B5B5B5", "#7A1212"
ZONES_FICTIVES = {"Z-T": ("#E9DFC7", "zone fictive tempérée"), "Z-F": ("#CFE0EE", "zone fictive froide"),
                  "Z-C": ("#F3D2B5", "zone fictive chaude")}
FONDS = {"hors ligne (couches locales)": "local", "Carto Positron (Internet)": "carto-positron",
         "relief OpenTopoMap (Internet)": "relief"}
OPENTOPOMAP = "https://tile.opentopomap.org/{z}/{x}/{y}.png"
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]


def legende_html() -> str:
    items = [(HIST, "dash", "trajectoire historique documentée (schématique)"),
             (DUREE, "solid", "durée minimale (réseau abstrait)"), (DEFICIT, "solid", "déficit en eau minimal (abstrait)"),
             (PARETO, "solid", "solution choisie sur le front de Pareto"), (NONSEL, "solid", "arcs non sélectionnés"),
             (FERME, "dot", "arcs fermés ou contraintes incompatibles")]
    css = {"dash": "dashed", "dot": "dotted", "solid": "solid"}          # « dot » n'est pas un style CSS (D-14)
    spans = "".join(
        f'<span style="display:inline-flex;align-items:center;margin:2px 14px 2px 0">'
        f'<span style="display:inline-block;width:30px;height:0;border-top:4px {css[s]} {c};'
        f'margin-right:6px"></span>{html.escape(t)}</span>' for c, s, t in items)
    return (f'<div style="background:{theme.PARCHEMIN};border:1px solid #E4DCCB;border-radius:6px;padding:6px 12px;'
            f'font-size:0.86rem;color:{theme.NUIT}">{spans}</div>')


# ============================================================================================== carte historique
def cible_du_clic(points) -> tuple | None:
    """Objet désigné par un clic sur la carte historique (correctif D-08). Plusieurs calques se superposent au même
    lieu : l'épisode daté l'emporte, puis l'étape d'itinéraire, le tronçon et le point climatique.
    Renvoie (« episode », event_id), (« lieu », place_id), (« troncon », indice), (« zone », zone_id) ou None."""
    cds = [p.get("customdata") for p in (points or []) if isinstance(p, dict)]
    cds = [c[0] if isinstance(c, (list, tuple)) and c else c for c in cds]
    cds = [c for c in cds if isinstance(c, str) and c]
    for prefixe, nature in (("E", "episode"), ("lieu:", "lieu"), ("troncon:", "troncon"), ("zone:", "zone")):
        for c in cds:
            if nature == "episode" and c[:1] == "E" and c[1:].isdigit():
                return ("episode", c)
            if nature != "episode" and c.startswith(prefixe):
                return (nature, c[len(prefixe):])
    return None


def _ligne(coords: list) -> dict:
    return dict(type="Feature", properties={}, geometry=dict(type="LineString", coordinates=coords))


def _collection(features: list) -> dict:
    return dict(type="FeatureCollection", features=features)


def fig_historique(h: dict, regions: dict, couches_geo: dict, opt: dict) -> go.Figure:
    """h : données historiques (Neo4j ou instantané) ; regions : place_id → région ; couches_geo : GeoJSON préparés ;
    opt : couches (set), annees (min, max) en années av. J.-C., annee_max (curseur chronologique), types (set),
    routes (set), regions (set ou None), mois (1–12), fond, selection (event_id)."""
    c = opt["couches"]
    a_hi, a_lo = max(opt["annees"]), min(opt["annees"])
    ev = [e for e in h["evenements"] if e["lat"] is not None and a_lo <= e["annee"] <= a_hi and e["annee"] >= opt["annee_max"]
          and e["type"] in opt["types"] and (opt["regions"] is None or regions.get(e["place_id"]) in opt["regions"])]
    vis = {e["event_id"] for e in ev}
    layers = []
    fond = FONDS[opt["fond"]]
    style = "carto-positron" if fond == "carto-positron" else "white-bg"
    if fond == "local":                       # hors ligne : mer et terres (Natural Earth) en couches locales
        layers.append(dict(sourcetype="geojson", source=couches_geo["mer"], type="fill", color="#DCE7EE", below="traces"))
        layers.append(dict(sourcetype="geojson", source=couches_geo["land"], type="fill", color="#EFE8D8", below="traces"))
    if fond == "relief" or "relief" in c:
        layers.append(dict(sourcetype="raster", source=[OPENTOPOMAP], below="traces", opacity=0.75,
                           sourceattribution="© OpenTopoMap (CC-BY-SA), © contributeurs OpenStreetMap"))
    if "regions" in c:
        layers.append(dict(sourcetype="geojson", type="fill", color="rgba(179,148,87,0.10)", below="traces",
                           source=_collection([f for f in couches_geo["empires"]["features"] if f["properties"]["couche"] == "empire_alexandre"])))
        layers.append(dict(sourcetype="geojson", type="line", color="rgba(179,148,87,0.65)", line=dict(width=1),
                           below="traces",
                           source=_collection([f for f in couches_geo["empires"]["features"] if f["properties"]["couche"] == "empire_alexandre"])))
    if "hydro" in c:
        layers.append(dict(sourcetype="geojson", source=couches_geo["awmc_eau"], type="fill", color="rgba(92,150,200,0.45)", below="traces"))
        layers.append(dict(sourcetype="geojson", source=couches_geo["lakes"], type="fill", color="rgba(92,150,200,0.45)", below="traces"))
        layers.append(dict(sourcetype="geojson", source=couches_geo["rivers"], type="line", color="#4A88BF",
                           line=dict(width=1.2), below="traces"))
    fig = go.Figure()
    # itinéraires décrits par les sources (14 tronçons) : droites schématiques, en tirets
    if "itineraires" in c:
        feats, mx, my, mt, ids_troncons = [], [], [], [], []
        for r in h["itineraires"]:
            if r["route_id"] not in opt["routes"]:
                continue
            ids_troncons.append(f"troncon:{r['route_id']}:{r['leg_id']}")
            feats.append(_ligne([[r["lon_de"], r["lat_de"]], [r["lon_vers"], r["lat_vers"]]]))
            mx.append((r["lon_de"] + r["lon_vers"]) / 2)
            my.append((r["lat_de"] + r["lat_vers"]) / 2)
            km = f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "—"
            mt.append(f"<b>{html.escape(r['route'])}</b><br>tronçon {r['leg_id']} : {html.escape(r['de'])} → "
                      f"{html.escape(r['vers'])}<br>{r['nature']} ; {km}<br>{html.escape(str(r['justification']))}"
                      f"<br><i>droite schématique : le tracé suivi n'est pas connu</i>")
        if feats:
            layers.append(dict(sourcetype="geojson", source=_collection(feats), type="line", color=HIST,
                               line=dict(width=3.2, dash=[2.2, 1.4])))
            fig.add_trace(go.Scattermap(lon=mx, lat=my, mode="markers", name="itinéraires décrits (survol)",
                                        marker=dict(size=7, color=HIST, opacity=0.55), text=mt,
                                        hovertemplate="%{text}<extra></extra>",
                                        customdata=ids_troncons))
            stops = {}
            for r in h["itineraires"]:
                if r["route_id"] in opt["routes"]:
                    stops[r["de_id"]] = (r["lon_de"], r["lat_de"], r["de"], r["eau_de"], r["vivres_de"], r["note_de"])
                    stops[r["vers_id"]] = (r["lon_vers"], r["lat_vers"], r["vers"], r["eau_vers"], r["vivres_vers"], r["note_vers"])
            hy = couches_geo.get("hydro_lieux", {})
            # un seul marqueur cliquable par lieu : une étape qui est aussi le lieu d'un épisode affiché est laissée au
            # marqueur de l'épisode (sa fiche cite les itinéraires qui y passent) ; correctif D-08
            if "etapes" in c:
                lieux_ep = {e["place_id"] for e in ev}
                stops = {pid: v for pid, v in stops.items() if pid not in lieux_ep}
            st_txt = []
            for pid, (x, y, n, eau, viv, note) in stops.items():
                t = f"<b>{html.escape(n)}</b> (étape d'un itinéraire décrit)<br>eau documentée : {eau or '—'} ; vivres : {viv or '—'}"
                if note:
                    t += f"<br>{html.escape(str(note))}"
                if pid in hy and "hydro" in c:
                    t += f"<br>cours d'eau Natural Earth le plus proche : {hy[pid]['riviere']} ; eau AWMC : {hy[pid]['awmc']}"
                st_txt.append(t)
            fig.add_trace(go.Scattermap(lon=[v[0] for v in stops.values()], lat=[v[1] for v in stops.values()],
                                        mode="markers", name="étapes des itinéraires décrits",
                                        marker=dict(size=10, color=HIST_SUITE), text=st_txt,
                                        hovertemplate="%{text}<extra></extra>",
                                        customdata=[f"lieu:{p}" for p in stops]))
            fig.add_trace(go.Scattermap(lon=[v[0] for v in stops.values()], lat=[v[1] for v in stops.values()],
                                        mode="markers", showlegend=False, hoverinfo="skip",
                                        marker=dict(size=5, color=HIST)))
    # succession narrative des épisodes (schématique)
    if "succession" in c:
        feats = [_ligne([[s["lon_de"], s["lat_de"]], [s["lon_vers"], s["lat_vers"]]]) for s in h["segments"]
                 if s["de"] in vis and s["vers"] in vis and s["lat_de"] is not None and s["lat_vers"] is not None]
        if feats:
            layers.append(dict(sourcetype="geojson", source=_collection(feats), type="line", color=HIST_SUITE,
                               line=dict(width=1.8, dash=[0.6, 1.6])))
    zones = h["zones_climat"]
    m = opt["mois"] - 1
    if "climat" in c and zones:
        fig.add_trace(go.Scattermap(
            lon=[z["lon"] for z in zones], lat=[z["lat"] for z in zones], mode="markers",
            name=f"climat moderne : Tmax moyenne de {MOIS[m]}",
            marker=dict(size=19, color=[z["tmax"][m] for z in zones], colorscale="RdYlBu_r", cmin=-5, cmax=45, opacity=0.9,
                        colorbar=dict(title=dict(text="Tmax (°C)<br>2001–2025", side="top"), thickness=10, len=0.45, x=1.0, xanchor="left", y=0.25)),
            text=[f"<b>{html.escape(str(z['nom']))}</b><br>{MOIS[m]} (climat moderne, NASA POWER 2001–2025) :<br>"
                  f"Tmax moyenne {z['tmax'][m]:.1f} °C ; Tmin {z['tmin'][m]:.1f} °C<br>pluie {z['pluie'][m]:.2f} mm/j ; "
                  f"neige {z['neige'][m]:.2f} mm/j<br>altitude du point {z['altitude_m']:.0f} m"
                  + (f"<br>écart ERA5 − POWER (moyenne annuelle) : {couches_geo['era5'][z['zone_id']]:+.1f} °C"
                     if z["zone_id"] in couches_geo.get("era5", {}) else "")
                  + "<br><i>pas une reconstitution du climat antique</i>" for z in zones],
            hovertemplate="%{text}<extra></extra>", customdata=[f"zone:{z['zone_id']}" for z in zones]))
    if "chaleur" in c and zones:
        hot = [z for z in zones if z["tmax"][m] >= 35]
        if hot:
            fig.add_trace(go.Scattermap(lon=[z["lon"] for z in hot], lat=[z["lat"] for z in hot], mode="markers",
                                        name=f"alerte chaleur en {MOIS[m]} (Tmax moyenne ≥ 35 °C, climat moderne)",
                                        marker=dict(size=22, color="rgba(198,40,40,0.28)"),
                                        text=[f"alerte chaleur : {z['tmax'][m]:.1f} °C ({html.escape(str(z['nom']))})" for z in hot],
                                        hovertemplate="%{text}<extra></extra>", customdata=[f"zone:{z['zone_id']}" for z in hot]))
    if "altitude" in c and zones:
        fig.add_trace(go.Scattermap(
            lon=[z["lon"] for z in zones], lat=[z["lat"] for z in zones], mode="markers", name="altitude des points (MNT)",
            marker=dict(size=8, color=[z["altitude_m"] for z in zones], colorscale="Earth", cmin=0, cmax=4500,
                        colorbar=dict(title=dict(text="altitude (m)", side="top"), thickness=10, len=0.4, x=1.0, xanchor="left", y=0.75)),
            text=[f"{html.escape(str(z['nom']))} : {z['altitude_m']:.0f} m" for z in zones], hovertemplate="%{text}<extra></extra>",
            customdata=[f"zone:{z['zone_id']}" for z in zones]))
    # incertitudes géographiques : points représentatifs d'entités étendues ou localisation imprécise
    from src.maps.carto import etendu
    if "incertitudes" in c:
        inc = [e for e in ev if etendu(e["types_lieu"]) or e["precision"] not in ("precise", None)]
        if inc:
            fig.add_trace(go.Scattermap(lon=[e["lon"] for e in inc], lat=[e["lat"] for e in inc], mode="markers",
                                        name="localisation incertaine (fleuve, région, peuple, col)",
                                        marker=dict(size=30, color="rgba(179,148,87,0.30)"),
                                        text=[f"{html.escape(e['lieu'])} : point représentatif d'une entité étendue "
                                              f"({html.escape(str(e['types_lieu']))})" for e in inc],
                                        hovertemplate="%{text}<extra></extra>", customdata=[e["event_id"] for e in inc]))
    # épisodes datés (cliquables)
    if "etapes" in c and ev:
        size = [10 + (2.2 * math.sqrt(e["n_observations"]) if "sources" in c else 0) for e in ev]
        sel = opt.get("selection")
        fig.add_trace(go.Scattermap(
            lon=[e["lon"] for e in ev], lat=[e["lat"] for e in ev], mode="markers+text" if opt.get("etiquettes", True) else "markers",
            name="épisodes datés (cliquer pour la fiche)",
            marker=dict(size=size, color=[theme.OR if e["event_id"] == sel else HIST for e in ev], opacity=0.95),
            text=[e["libelle"] for e in ev], textposition="top right", textfont=dict(size=10, color=HIST),
            hovertext=[f"<b>{html.escape(e['libelle'])}</b> ({e['annee']} av. J.-C.)<br>{html.escape(e['lieu'])}"
                       f"<br>{e['lat']:.3f}° N, {e['lon']:.3f}° E ; localisation : {e['precision']}"
                       f"<br>{e['n_observations']} observation(s) vérifiée(s) ; sources : "
                       f"{html.escape(', '.join(e['sources'][:3]) or '—')}" for e in ev],
            hovertemplate="%{hovertext}<extra></extra>", customdata=[e["event_id"] for e in ev]))
    fig.update_layout(
        map=dict(style=style, center=dict(lat=opt.get("lat", 33.5), lon=opt.get("lon", 52.0)), zoom=opt.get("zoom", 3.25),
                 layers=layers),
        height=opt.get("hauteur", 640), margin=dict(l=0, r=70 if c & {"climat", "altitude"} else 0, t=0, b=0),
        clickmode="event+select",
        legend=dict(orientation="h", y=-0.02, x=0, font=dict(size=11), bgcolor="rgba(255,255,255,0.7)"))
    return fig


# ============================================================================================== réseau abstrait
def _xy(d: dict) -> dict:
    return {x["node_id"]: (float(x["x"]), float(x["y"])) for x in d["noeuds"]}


def _chemin(d: dict, legs: list):
    pos, arcs = _xy(d), {a["leg_id"]: a for a in d["arcs"]}
    xs, ys = [], []
    for leg in legs:
        a = arcs[leg]
        xs += [pos[a["de"]][0], pos[a["vers"]][0], None]
        ys += [pos[a["de"]][1], pos[a["vers"]][1], None]
    return xs, ys


def fig_reseau(d: dict, t: dict, pareto: int | None = None, afficher=("duree", "deficit", "pareto"), hauteur: int = 520,
               titre: str = "") -> go.Figure:
    """Carte schématique d'un réseau abstrait et des trajectoires calculées (t = carto.trajectoires)."""
    pos = _xy(d)
    fig = go.Figure()
    for zid, (col, lab) in ZONES_FICTIVES.items():                 # zones climatiques fictives (fond des nœuds)
        nn = [x for x in d["noeuds"] if x["zone_id"] == zid]
        if nn:
            fig.add_trace(go.Scatter(x=[pos[x["node_id"]][0] for x in nn], y=[pos[x["node_id"]][1] for x in nn],
                                     mode="markers", name=lab, hoverinfo="skip",
                                     marker=dict(size=46, color=col, symbol="square", opacity=0.75, line=dict(width=0))))
    fermes, neige = set(t.get("fermes", [])), set(t.get("enneiges", []))
    for a in d["arcs"]:
        (x0, y0), (x1, y1) = pos[a["de"]], pos[a["vers"]]
        f = a["leg_id"] in fermes
        info = (f"{a['leg_id']} : {a['de']} → {a['vers']}, {a['km']:g} km, altitude {a['alt']:g} m<br>zones : "
                f"{', '.join(a['zones'])}" + ("<br><b>fermé ce mois-là (contrainte lue dans le graphe)</b>" if f else "")
                + ("<br>neige ce mois-là (vitesse réduite)" if a["leg_id"] in neige else ""))
        fig.add_trace(go.Scatter(x=[x0, (x0 + x1) / 2, x1], y=[y0, (y0 + y1) / 2, y1], mode="lines", showlegend=False,
                                 line=dict(color=FERME if f else NONSEL, width=2.4 if f else 1.6, dash="dot" if f else "solid"),
                                 text=[info] * 3, hovertemplate="%{text}<extra></extra>"))
    if fermes:
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name="arc fermé au mois de départ (contrainte du graphe)",
                                 line=dict(color=FERME, width=2.4, dash="dot")))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name="arc non sélectionné", line=dict(color=NONSEL, width=1.6)))
    traces = []

    def att(s):                    # attente visible (D-15) : « dont 60 j d'attente en S »
        a = [(n, j) for n, j in s.get("attentes", []) if j]
        return (" ; attente " + ", ".join(f"{j} j en {n}" for n, j in a)) if a else ""
    if "deficit" in afficher and t["deficit_min"].get("faisable"):
        s = t["deficit_min"]
        traces.append((s, DEFICIT, 11, "solid", f"déficit minimal : jour {s['arrivee']}, {s['deficit']} j sans eau{att(s)}"))
    if "duree" in afficher and t["duree_min"].get("faisable"):
        s = t["duree_min"]
        traces.append((s, DUREE, 5.5, "solid", f"durée minimale : jour {s['arrivee']}, {s['deficit']} j sans eau{att(s)}"))
    if "pareto" in afficher and pareto is not None and t["front"]:
        s = t["front"][min(pareto, len(t["front"]) - 1)]
        traces.append((s, PARETO, 3.2, "dash", f"front, point {min(pareto, len(t['front']) - 1) + 1} : jour {s['arrivee']}, "
                                               f"{s['deficit']} j sans eau{att(s)}"))
    attentes_vues = set()
    for s, col, w, dash, lab in traces:
        xs, ys = _chemin(d, s["arcs"])
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=lab, line=dict(color=col, width=w, dash=dash),
                                 hoverinfo="skip"))
        for n, j in s.get("attentes", []):          # annotation de l'attente au nœud où elle a lieu
            if j and (n, j) not in attentes_vues and n in pos:
                attentes_vues.add((n, j))
                fig.add_annotation(x=pos[n][0], y=pos[n][1], text=f"attente {j} j", showarrow=True, arrowhead=0,
                                   ax=0, ay=-34 - 16 * (len(attentes_vues) - 1), font=dict(size=11, color=col),
                                   bgcolor="rgba(255,255,255,0.85)", bordercolor=col, borderwidth=1)
    if traces and fermes:          # arcs fermés au départ redessinés PAR-DESSUS les chemins (ils restent visibles)
        for a in d["arcs"]:
            if a["leg_id"] in fermes:
                (x0, y0), (x1, y1) = pos[a["de"]], pos[a["vers"]]
                fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", showlegend=False, hoverinfo="skip",
                                         line=dict(color=FERME, width=2.2, dash="dot")))
    eau = {"oui": "eau disponible", "non": "pas d'eau", "inconnu": "eau inconnue"}
    fig.add_trace(go.Scatter(
        x=[pos[x["node_id"]][0] for x in d["noeuds"]], y=[pos[x["node_id"]][1] for x in d["noeuds"]],
        mode="markers+text", text=[x["node_id"] for x in d["noeuds"]], textposition="middle center",
        textfont=dict(color="white", size=10), name="étapes abstraites",
        marker=dict(size=[24 if x["node_id"] in (d["origine"], d["destination"]) else 19 for x in d["noeuds"]],
                    color=[theme.NUIT if x["node_id"] in (d["origine"], d["destination"]) else "#55636F" for x in d["noeuds"]],
                    symbol=["star" if x["node_id"] in (d["origine"], d["destination"]) else "circle" for x in d["noeuds"]],
                    line=dict(color="white", width=1)),
        hovertext=[f"<b>{x['node_id']}</b> ({ZONES_FICTIVES.get(x['zone_id'], ('', x['zone_id']))[1]})<br>{eau.get(x['eau'], x['eau'])} ; "
                   f"vivres : {x['vivres']}" for x in d["noeuds"]], hovertemplate="%{hovertext}<extra></extra>"))
    fig.update_layout(height=hauteur, margin=dict(l=4, r=4, t=30 if titre else 6, b=4), title=dict(text=titre, font=dict(size=14)),
                      xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
                      legend=dict(orientation="h", y=-0.02, font=dict(size=11)), plot_bgcolor="white")
    return fig


def fig_front(t: dict, pareto: int | None) -> go.Figure:
    fr = t["front"]
    fig = go.Figure()
    if not fr:
        return fig
    fig.add_trace(go.Scatter(x=[s["arrivee"] for s in fr], y=[s["deficit"] for s in fr], mode="lines+markers",
                             name="front exact (ε-contrainte)", line=dict(color=NONSEL, dash="dot"),
                             marker=dict(size=10, color=NONSEL),
                             text=[" → ".join(s["arcs"]) for s in fr], hovertemplate="jour %{x} ; %{y} j sans eau<br>%{text}<extra></extra>"))
    for s, col, lab in ((t["duree_min"], DUREE, "durée minimale"), (t["deficit_min"], DEFICIT, "déficit minimal")):
        fig.add_trace(go.Scatter(x=[s["arrivee"]], y=[s["deficit"]], mode="markers", name=lab,
                                 marker=dict(size=17, color=col, symbol="circle-open", line=dict(width=3))))
    if pareto is not None:
        s = fr[min(pareto, len(fr) - 1)]
        fig.add_trace(go.Scatter(x=[s["arrivee"]], y=[s["deficit"]], mode="markers", name="point choisi",
                                 marker=dict(size=12, color=PARETO, symbol="diamond")))
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="arrivée (jour)",
                      yaxis_title="jours sans eau", legend=dict(orientation="h", y=-0.45, font=dict(size=11)))
    return fig
