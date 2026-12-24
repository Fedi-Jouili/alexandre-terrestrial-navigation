"""Figures de la page « Cartographie et comparaison des trajectoires » (Plotly : carte MapLibre et graphes abstraits).

Deux espaces séparés, deux palettes :
- carte historique (descriptive) : couleur = période (années av. J.-C.) ; numéro = rang chronologique de l'épisode ;
  tirets = itinéraires décrits par les sources (droites SCHÉMATIQUES entre lieux attestés) ; pointillés = ordre
  chronologique des épisodes (pas un tracé) ; flèches = sens des déplacements connus ; halo doré = localisation
  incertaine ; fond = géographie physique actuelle (Natural Earth), régions antiques AWMC ;
- réseaux abstraits (solutions calculées) : rouge = durée minimale ; vert = déficit en eau minimal ; orange = point
  choisi sur le front de Pareto ; gris = arcs non sélectionnés ; rouge foncé = arcs fermés ; ardoise = référence.
"""
from __future__ import annotations

import html
import json
import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from dashboard.components import theme
from src.logistics import statuts
from src.maps import carte_historique as CH, fond_relief as FR

HIST, HIST_SUITE = theme.NUIT, "#4C6E8C"
DUREE, DEFICIT, PARETO, NONSEL, FERME, REF = "#C62828", "#2E7D32", "#EF8A17", "#B5B5B5", "#7A1212", "#455A64"
ZONES_FICTIVES = {"Z-T": ("#E9DFC7", "zone fictive tempérée"), "Z-F": ("#CFE0EE", "zone fictive froide"),
                  "Z-C": ("#F3D2B5", "zone fictive chaude")}
# Carte historique
PERIODE_COULEURS = ("#1A237E", "#6A1B9A", "#C2185B", "#E65100", "#8D6E00")     # 334 → 323 av. J.-C.
ENCRE, ENCRE_DET = "#2B2520", "#7A6650"                                       # Alexandre ; corps détachés
ETAPE, ETAPE_ECH = "#37474F", "#90A4AE"
HALO = "rgba(179,148,87,0.38)"
MER, PARCHEMIN = "#D6E4EC", "#EFE8D8"
FONDS = {"relief ombré (hors ligne)": "ombre", "relief en couleurs (hors ligne)": "couleur",
         "sans relief (hors ligne)": "plat", "Carto Positron (Internet)": "carto-positron",
         "relief OpenTopoMap (Internet)": "opentopomap"}
OPENTOPOMAP = "https://tile.opentopomap.org/{z}/{x}/{y}.png"
TOPO = {"région antique": dict(couleur="#7B3F00", taille=12, police="Open Sans Bold Italic", majuscules=True),
        "mer": dict(couleur="#2E5E85", taille=12, police="Open Sans Italic"),
        "fleuve": dict(couleur="#2F6FA8", taille=10, police="Open Sans Italic"),
        "relief": dict(couleur="#5E4E3A", taille=10, police="Open Sans Semibold"),
        "désert": dict(couleur="#8A6D3B", taille=10, police="Open Sans Italic")}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]


def legende_html() -> str:
    """Légende des réseaux abstraits (solutions calculées)."""
    items = [(DUREE, "solid", "durée minimale (réseau abstrait)"), (DEFICIT, "solid", "déficit en eau minimal (abstrait)"),
             (PARETO, "solid", "solution choisie sur le front de Pareto"), (REF, "dotted", "référence (toutes contraintes)"),
             (NONSEL, "solid", "arcs non sélectionnés"), (FERME, "dot", "arcs fermés ou contraintes incompatibles")]
    css = {"dash": "dashed", "dot": "dotted", "dotted": "dotted", "solid": "solid"}     # « dot » n'est pas un style CSS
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
    return dict(type="Feature", properties={}, geometry=dict(type="LineString", coordinates=[list(c) for c in coords]))


def _collection(features: list) -> dict:
    return dict(type="FeatureCollection", features=features)


def episodes_affiches(h: dict, regions: dict, opt: dict) -> list[dict]:
    """Épisodes localisés retenus par les filtres (chronologie, périodes, types, régions) ; ordre de la base."""
    a_hi, a_lo = max(opt.get("annees", (334, 323))), min(opt.get("annees", (334, 323)))
    per = opt.get("periodes")
    return [e for e in h["evenements"] if e["lat"] is not None and a_lo <= e["annee"] <= a_hi
            and e["annee"] >= opt["annee_max"] and e["type"] in opt["types"]
            and (per is None or CH.periode(e["annee"]) in per)
            and (opt.get("regions") is None or regions.get(e["place_id"]) in opt["regions"])]


def points_affiches(h: dict, ev: list[dict], opt: dict) -> list[tuple]:
    """Points pris en compte par le cadrage : épisodes affichés et étapes des itinéraires affichés."""
    pts = [(e["lon"], e["lat"]) for e in ev] if "etapes" in opt["couches"] else []
    if "itineraires" in opt["couches"]:
        for c in CH.chaines_itineraires(h, opt["routes"]):
            pts += c["coords"]
    return pts


def _couches_fond(fond: str, c: set, couches_geo: dict, bounds: dict | None = None,
                  largeur: int = 1300) -> tuple[str, list]:
    layers = []
    style = "carto-positron" if fond == "carto-positron" else "white-bg"
    if fond in ("ombre", "couleur"):
        # fond haute résolution rendu pour le cadre de la carte (toute l'emprise si le cadrage automatique est coupé) ;
        # fleuves non dessinés dans l'image : la couche « hydrographie » les affiche à la demande
        e = CH.EMPRISE
        cadre = bounds or dict(west=e["ouest"], east=e["est"], south=e["sud"], north=e["nord"])
        haute = FR.couche(cadre, largeur, "ombre" if fond == "ombre" else "couleur", fleuves=False)
        img = None if haute else CH.fond_image("relief_ombre" if fond == "ombre" else "relief_couleur")
        if haute:
            layers.append(haute)
        elif img:
            layers.append(dict(sourcetype="image", type="raster", source=img["source"], coordinates=img["coordinates"],
                               below="traces", opacity=1.0))
        else:                                  # fond non construit : terres et mers locales (signalé par la page)
            fond = "plat"
    if fond == "plat":
        e = CH.EMPRISE
        layers.append(dict(sourcetype="geojson", type="fill", color=MER, below="traces", source=_collection([dict(
            type="Feature", properties={}, geometry=dict(type="Polygon", coordinates=[[
                [e["ouest"], e["sud"]], [e["est"], e["sud"]], [e["est"], e["nord"]], [e["ouest"], e["nord"]],
                [e["ouest"], e["sud"]]]]))])))
        terres = CH.terres_etendues() or couches_geo["land"]
        layers.append(dict(sourcetype="geojson", source=terres, type="fill", color=PARCHEMIN, below="traces"))
    if fond == "opentopomap":
        layers.append(dict(sourcetype="raster", source=[OPENTOPOMAP], below="traces", opacity=0.85,
                           sourceattribution="© OpenTopoMap (CC-BY-SA), © contributeurs OpenStreetMap"))
    if "regions" in c:
        emp = _collection([f for f in couches_geo["empires"]["features"] if f["properties"]["couche"] == "empire_alexandre"])
        layers.append(dict(sourcetype="geojson", type="fill", color="rgba(179,148,87,0.10)", below="traces", source=emp))
        layers.append(dict(sourcetype="geojson", type="line", color="rgba(150,115,50,0.75)", line=dict(width=1.2),
                           below="traces", source=emp))
    if "eaux_awmc" in c:                     # eaux intérieures AWMC : détaillées (lacs salés, marais), facultatives
        layers.append(dict(sourcetype="geojson", source=couches_geo["awmc_eau"], type="fill", color="rgba(92,150,200,0.40)",
                           fill=dict(outlinecolor="rgba(92,150,200,0.40)"), below="traces"))
    if "hydro" in c:
        layers.append(dict(sourcetype="geojson", source=couches_geo["lakes"], type="fill", color="rgba(92,150,200,0.55)",
                           fill=dict(outlinecolor="rgba(92,150,200,0.55)"), below="traces"))
        layers.append(dict(sourcetype="geojson", source=couches_geo["rivers"], type="line", color="#3F7FB8",
                           line=dict(width=1.4), below="traces"))
    return style, layers


def fig_historique(h: dict, regions: dict, couches_geo: dict, opt: dict) -> go.Figure:
    """Carte historique interactive.

    h : données historiques (Neo4j ou instantané) ; regions : place_id → région ; couches_geo : GeoJSON préparés ;
    opt : couches (set), annees (min, max), annee_max (curseur chronologique), periodes (indices ou None), types (set),
    routes (set), regions (set ou None), mois (1–12), fond (libellé de FONDS), etiquettes (noms des épisodes),
    cadrage (bool), hauteur (px). La figure ne dépend PAS de l'épisode sélectionné (correctif D-08)."""
    c = opt["couches"]
    num = CH.numeros(h)
    # tracés du dernier au premier : au même lieu, l'épisode le plus ancien (qui porte l'étiquette « 13·25 ») est dessiné
    # au-dessus et reçoit le clic ; sa fiche cite les autres épisodes du lieu
    ev = sorted(episodes_affiches(h, regions, opt), key=lambda e: -num.get(e["event_id"], 0))
    vis = {e["event_id"] for e in ev}
    cad = CH.cadrage(points_affiches(h, ev, opt))
    style, layers = _couches_fond(FONDS.get(opt["fond"], "ombre"), c, couches_geo,
                                  cad["bounds"] if opt.get("cadrage", True) else None)
    fig = go.Figure()

    # --- itinéraires décrits : chaînes continues (ordre de la base), tirets, flèches de sens
    if "itineraires" in c:
        chaines = CH.chaines_itineraires(h, opt["routes"])
        for alex, col, dash, w in ((False, ENCRE_DET, [1.6, 1.4], 2.6), (True, ENCRE, [3.0, 1.6], 3.2)):
            cc = [x for x in chaines if x["alexandre"] == alex]
            if cc:
                layers.append(dict(sourcetype="geojson", type="line", color=col, line=dict(width=w, dash=dash),
                                   source=_collection([_ligne(x["coords"]) for x in cc])))
                layers.append(dict(sourcetype="geojson", type="line", color=col, line=dict(width=w),
                                   source=_collection([_ligne(v) for x in cc for v in CH.chevrons(x["coords"])])))
        legs = [r for r in h["itineraires"] if r["route_id"] in opt["routes"]]
        if legs:
            fig.add_trace(go.Scattermap(
                lon=[(r["lon_de"] + r["lon_vers"]) / 2 for r in legs], lat=[(r["lat_de"] + r["lat_vers"]) / 2 for r in legs],
                mode="markers", name="tronçons des itinéraires décrits (survol, clic)",
                marker=dict(size=9, color=ENCRE, opacity=0.35),
                text=[f"<b>{html.escape(r['route'])}</b><br>tronçon {r['leg_id']} ({CH.rang_troncon(r['ordre'])}) : {html.escape(r['de'])} → "
                      f"{html.escape(r['vers'])}<br>{r['nature']} ; "
                      + (f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "distance non documentée")
                      + f"<br><i>droite schématique : le tracé suivi n'est pas connu</i>" for r in legs],
                hovertemplate="%{text}<extra></extra>", customdata=[f"troncon:{r['route_id']}:{r['leg_id']}" for r in legs]))
            stops: dict[str, tuple] = {}
            for r in legs:
                for cote in ("de", "vers"):
                    stops[r[f"{cote}_id"]] = (r[f"lon_{cote}"], r[f"lat_{cote}"], r[cote], r[f"eau_{cote}"],
                                              r[f"vivres_{cote}"], r[f"note_{cote}"], r[f"precision_{cote}"])
            if "etapes" in c:                  # un seul marqueur cliquable par lieu (correctif D-08)
                stops = {pid: v for pid, v in stops.items() if pid not in {e["place_id"] for e in ev}}
            hy = couches_geo.get("hydro_lieux", {})
            txt, col = [], []
            for pid, (x, y, n, eau, viv, note, prec) in stops.items():
                ech = str(pid).startswith("echantillon:")
                t = (f"<b>{html.escape(n)}</b> — étape d'un itinéraire décrit<br>"
                     + ("<i>point d'échantillonnage du corridor modélisé, pas un lieu attesté</i><br>" if ech else
                        f"localisation : {prec or 'non documentée'}<br>")
                     + f"eau documentée : {eau or '—'} ; vivres : {viv or '—'}")
                if note:
                    t += f"<br>{html.escape(str(note))}"
                if pid in hy and "hydro" in c:
                    t += f"<br>cours d'eau Natural Earth le plus proche : {hy[pid]['riviere']} ; eau AWMC : {hy[pid]['awmc']}"
                txt.append(t)
                col.append(ETAPE_ECH if ech or prec not in ("precise",) else ETAPE)
            if stops:
                lon = [v[0] for v in stops.values()]
                lat = [v[1] for v in stops.values()]
                fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="markers", showlegend=False, hoverinfo="skip",
                                            name="contour des étapes", marker=dict(size=13, color="white")))
                fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="markers", name="étapes des itinéraires décrits",
                                            marker=dict(size=9, color=col), text=txt,
                                            hovertemplate="%{text}<extra></extra>", customdata=[f"lieu:{p}" for p in stops]))

    # --- succession chronologique des épisodes : pointillés de la couleur de la période, flèches
    if "succession" in c:
        for i, col in enumerate(PERIODE_COULEURS):
            ch = [x for x in CH.chaines_succession(h, vis, num) if x["periode"] == i]
            if ch:
                layers.append(dict(sourcetype="geojson", type="line", color=col, line=dict(width=2.0, dash=[0.7, 1.5]),
                                   source=_collection([_ligne(x["coords"]) for x in ch])))
                layers.append(dict(sourcetype="geojson", type="line", color=col, line=dict(width=2.0),
                                   source=_collection([_ligne(v) for x in ch for v in CH.chevrons(x["coords"], taille=0.42)])))

    # --- climat moderne, chaleur, altitude (couches facultatives)
    zones = h["zones_climat"]
    m = opt["mois"] - 1
    if "climat" in c and zones:
        fig.add_trace(go.Scattermap(
            lon=[z["lon"] for z in zones], lat=[z["lat"] for z in zones], mode="markers",
            name=f"climat moderne : Tmax moyenne de {MOIS[m]}",
            marker=dict(size=17, color=[z["tmax"][m] for z in zones], colorscale="RdYlBu_r", cmin=-5, cmax=45, opacity=0.85,
                        colorbar=dict(title=dict(text="Tmax (°C)<br>2001–2025", side="top"), thickness=10, len=0.45,
                                      x=1.0, xanchor="left", y=0.25)),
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
                                        marker=dict(size=24, color="rgba(198,40,40,0.28)"),
                                        text=[f"alerte chaleur : {z['tmax'][m]:.1f} °C ({html.escape(str(z['nom']))})" for z in hot],
                                        hovertemplate="%{text}<extra></extra>", customdata=[f"zone:{z['zone_id']}" for z in hot]))
    if "altitude" in c and zones:
        fig.add_trace(go.Scattermap(
            lon=[z["lon"] for z in zones], lat=[z["lat"] for z in zones], mode="markers", name="altitude des points (MNT)",
            marker=dict(size=8, color=[z["altitude_m"] for z in zones], colorscale="Earth", cmin=0, cmax=4500,
                        colorbar=dict(title=dict(text="altitude (m)", side="top"), thickness=10, len=0.4, x=1.0,
                                      xanchor="left", y=0.75)),
            text=[f"{html.escape(str(z['nom']))} : {z['altitude_m']:.0f} m" for z in zones], hovertemplate="%{text}<extra></extra>",
            customdata=[f"zone:{z['zone_id']}" for z in zones]))

    # --- toponymie (étiquettes sélectives : la carte masque celles qui se chevauchent)
    if "toponymes" in c:
        for typ in ("fleuve", "désert", "relief", "mer", "région antique"):
            tt = [x for x in CH.toponymes() if x["type"] == typ]
            if tt:
                s = TOPO[typ]
                fig.add_trace(go.Scattermap(
                    lon=[x["lon"] for x in tt], lat=[x["lat"] for x in tt], mode="text", hoverinfo="skip",
                    name=f"noms : {typ}", text=[x["nom"].upper() if s.get("majuscules") else x["nom"] for x in tt],
                    textfont=dict(size=s["taille"], color=s["couleur"], family=s["police"])))

    # --- incertitudes géographiques
    if "incertitudes" in c:
        inc = [(e, CH.incertitude(e, _etendu(e))) for e in ev]
        inc = [(e, i) for e, i in inc if i[0] != "précise"]
        if inc:
            fig.add_trace(go.Scattermap(lon=[e["lon"] for e, _ in inc], lat=[e["lat"] for e, _ in inc], mode="markers",
                                        name="localisation incertaine (halo de taille symbolique)",
                                        marker=dict(size=34, color=HALO),
                                        text=[f"{html.escape(e['lieu'])} : {html.escape(i[1])}" for e, i in inc],
                                        hovertemplate="%{text}<extra></extra>", customdata=[e["event_id"] for e, _ in inc]))

    # --- épisodes datés : cercle de la couleur de la période, numéro chronologique, fiche au clic
    if "etapes" in c and ev:
        nums = CH.etiquettes_numeros(ev, num)
        # Au même lieu (Babylone : 13 et 25), l'épisode suivant est un grand disque dessiné dessous, assez large pour
        # l'étiquette « 13·25 » ; le premier, plus petit, est dessiné dessus et reçoit le clic (au survol, Plotly retient
        # le plus petit marqueur à distance égale). Option : taille ∝ observations vérifiées.
        groupe = {(round(e["lat"], 4), round(e["lon"], 4)): t for e, t in zip(ev, nums) if t}
        size = [(max(17, 6.5 * len(groupe[(round(e["lat"], 4), round(e["lon"], 4))]) + 6) if t == "" else 17)
                + (1.6 * math.sqrt(e["n_observations"]) if "sources" in c else 0) for e, t in zip(ev, nums)]
        lon, lat = [e["lon"] for e in ev], [e["lat"] for e in ev]
        couleur = [PERIODE_COULEURS[CH.periode(e["annee"]) or 0] for e in ev]
        fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="markers", showlegend=False, hoverinfo="skip",
                                    name="contour des épisodes", marker=dict(size=[s + 4 for s in size], color="white")))
        hover = []
        for e in ev:
            p = CH.periode(e["annee"])
            cls = CH.incertitude(e, _etendu(e))
            autres = [x for x in CH.meme_lieu(h, e["event_id"]) if x["event_id"] in vis]
            hover.append(
                f"<b>n° {num[e['event_id']]} · {html.escape(e['libelle'])}</b><br>{e['annee']} av. J.-C. "
                f"(période {PERIODES_LIB[p] if p is not None else '—'}) · {html.escape(e['type'])}<br>"
                f"{html.escape(e['lieu'])} ({e['lat']:.3f}° N, {e['lon']:.3f}° E)<br>localisation : {cls[0]}"
                + (f"<br>même lieu : " + ", ".join(f"n° {num[x['event_id']]} {html.escape(x['libelle'])}" for x in autres)
                   if autres else "")
                + f"<br>{e['n_observations']} observation(s) vérifiée(s) ; sources : "
                f"{html.escape(', '.join(e['sources'][:2]) or '—')}<br><i>cliquer pour ouvrir la fiche</i>")
        fig.add_trace(go.Scattermap(
            lon=lon, lat=lat, mode="markers+text", name="épisodes datés (cliquer pour la fiche)",
            marker=dict(size=size, color=couleur, opacity=1.0),
            text=nums, textposition="middle center",
            textfont=dict(size=10, color="white", family="Open Sans Bold"),
            hovertext=hover, hovertemplate="%{hovertext}<extra></extra>", customdata=[e["event_id"] for e in ev]))
        if opt.get("etiquettes"):
            fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="text", hoverinfo="skip", name="noms des épisodes",
                                        text=[f"{e['libelle']}" for e in ev], textposition="middle right",
                                        textfont=dict(size=11, color=theme.NUIT, family="Open Sans Semibold")))

    carte = dict(style=style, center=cad["center"], zoom=1.0 if opt.get("cadrage", True) else cad["zoom"], layers=layers)
    if opt.get("cadrage", True):
        carte["bounds"] = cad["bounds"]
    fig.update_layout(
        map=carte, height=opt.get("hauteur", 700), margin=dict(l=0, r=70 if c & {"climat", "altitude"} else 0, t=0, b=0),
        clickmode="event+select", showlegend=False, paper_bgcolor=MER,
        uirevision=json.dumps([cad["bounds"], opt.get("fond"), bool(opt.get("cadrage", True))]))
    return fig


PERIODES_LIB = [p[0] for p in CH.PERIODES]


def _etendu(e: dict) -> bool:
    from src.maps.carto import etendu
    return etendu(e["types_lieu"])


def _svg_trait(couleur: str, motif: str = "", fleche: bool = False, w: int = 3) -> str:
    da = f' stroke-dasharray="{motif}"' if motif else ""
    pointe = (f'<polyline points="20,3 27,8 20,13" fill="none" stroke="{couleur}" stroke-width="{w - 0.6}"/>'
              if fleche else "")
    return (f'<svg width="34" height="16" style="vertical-align:middle;margin-right:6px">'
            f'<line x1="2" y1="8" x2="30" y2="8" stroke="{couleur}" stroke-width="{w}"{da}/>{pointe}</svg>')


def _svg_rond(couleur: str, texte: str = "", r: int = 8, halo: bool = False) -> str:
    h = f'<circle cx="11" cy="11" r="10.5" fill="{HALO}"/>' if halo else f'<circle cx="11" cy="11" r="{r + 1.5}" fill="white"/>'
    t = (f'<text x="11" y="14.5" font-size="9.5" font-weight="700" text-anchor="middle" fill="white">{texte}</text>'
         if texte else "")
    return (f'<svg width="22" height="22" style="vertical-align:middle;margin-right:5px">{h}'
            f'<circle cx="11" cy="11" r="{r}" fill="{couleur}"/>{t}</svg>')


def legende_carte_html(compte_periodes: list[int], opt: dict, fond_libelle: str) -> str:
    """Légende explicite de la carte historique : chaque symbole, ce qu'il représente et ce qu'il ne prouve pas."""
    c = opt["couches"]
    lig = []
    per = "".join(f'<span style="white-space:nowrap;margin-right:12px">{_svg_rond(col, str(n))}{html.escape(lib)}</span>'
                  for col, lib, n in zip(PERIODE_COULEURS, PERIODES_LIB, compte_periodes))
    lig.append(("Épisodes datés", f"cercle numéroté : n° = rang chronologique (année, puis ordre du récit dans la base) ; couleur = période, "
                                  f"nombre = épisodes affichés<br>{per}"))
    if "succession" in c:
        lig.append(("Ordre chronologique", _svg_trait(PERIODE_COULEURS[1], "2 4", True, 2) +
                    "pointillés et flèches de la couleur de la période : ordre des épisodes, <b>lien schématique, pas un "
                    "tracé</b> ; interrompu quand un épisode n'est pas localisé (aucun raccourci)"))
    if "itineraires" in c:
        lig.append(("Itinéraires décrits (Neo4j)", _svg_trait(ENCRE, "9 5", True, 3) + "armée d'Alexandre&nbsp;&nbsp;"
                    + _svg_trait(ENCRE_DET, "5 4", True, 3) + "corps détachés (Cratère, Parménion)<br>tirets : <b>droites "
                    "schématiques</b> entre lieux attestés, le tracé suivi n'est pas connu ; flèche : sens des tronçons "
                    "(ordre de la base) ; " + _svg_rond(ETAPE, r=5) + "étape · " + _svg_rond(ETAPE_ECH, r=5)
                    + "point d'échantillonnage ou localisation non précise"))
    if "incertitudes" in c:
        lig.append(("Incertitude", _svg_rond(PERIODE_COULEURS[0], "", 5, halo=True) + "halo doré : point représentatif "
                    "d'une entité étendue (fleuve, région, peuple, col) ou localisation approximative ; taille "
                    "symbolique, l'étendue réelle n'est pas quantifiée"))
    fond = [f"{html.escape(fond_libelle)}"]
    if FONDS.get(opt["fond"]) in ("ombre", "couleur", "plat"):
        fond.append("relief GMTED2010 et Natural Earth (domaine public) : <b>géographie physique actuelle</b> (relief, "
                    "côtes, fleuves et lacs modernes)")
    if "toponymes" in c:
        fond.append("noms : RÉGIONS ANTIQUES (AWMC, Barrington Atlas) ; <i>mers, fleuves</i>, reliefs et déserts (Natural "
                    "Earth, noms modernes)")
    if "regions" in c:
        fond.append("aplat doré : étendue de l'empire d'Alexandre (AWMC)")
    if "hydro" in c:
        fond.append("bleu : cours d'eau et lacs actuels (Natural Earth 1:10 m)")
    if "eaux_awmc" in c:
        fond.append("bleu clair : eaux intérieures détaillées (AWMC, ODbL)")
    lig.append(("Fond", " ; ".join(fond)))
    rows = "".join(f'<tr><td style="padding:3px 10px 3px 0;vertical-align:top;font-weight:600;white-space:nowrap">'
                   f'{html.escape(t)}</td><td style="padding:3px 0">{d}</td></tr>' for t, d in lig)
    return (f'<div style="background:{theme.PARCHEMIN};border:1px solid #E4DCCB;border-radius:6px;padding:6px 12px;'
            f'font-size:0.84rem;color:{theme.NUIT};line-height:1.45"><table style="border:none;width:100%">{rows}</table></div>')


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


def _fleches(fig: go.Figure, d: dict, legs: list, col: str) -> None:
    """Sens de parcours : une pointe de flèche au milieu de chaque arc emprunté (annotation, la trace est inchangée)."""
    pos, arcs = _xy(d), {a["leg_id"]: a for a in d["arcs"]}
    for leg in legs:
        (x0, y0), (x1, y1) = pos[arcs[leg]["de"]], pos[arcs[leg]["vers"]]
        fig.add_annotation(x=x0 + 0.58 * (x1 - x0), y=y0 + 0.58 * (y1 - y0), ax=x0 + 0.42 * (x1 - x0),
                           ay=y0 + 0.42 * (y1 - y0), xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True,
                           arrowhead=2, arrowsize=1.3, arrowwidth=1.6, arrowcolor=col)


def fig_reseau(d: dict, t: dict, pareto: int | None = None, afficher=("duree", "deficit", "pareto"), hauteur: int = 520,
               titre: str = "", reference: dict | None = None) -> go.Figure:
    """Carte schématique d'un réseau abstrait et des trajectoires calculées (t = carto.trajectoires). `reference` :
    trajectoires du scénario de référence, superposées quand le scénario affiché est modifié (avant / après)."""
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
    if reference is not None and reference.get("duree_min", {}).get("faisable"):
        s = reference["duree_min"]
        traces.append((s, REF, 7.5, "dot", f"référence (toutes contraintes) : jour {s['arrivee']}, {s['deficit']} j sans eau"))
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
        if col != REF:
            _fleches(fig, d, s["arcs"], col)
        for n, j in s.get("attentes", []):          # annotation de l'attente au nœud où elle a lieu
            if j and (n, j) not in attentes_vues and n in pos and col != REF:
                attentes_vues.add((n, j))
                fig.add_annotation(x=pos[n][0], y=pos[n][1], text=f"attente {j} j", showarrow=True, arrowhead=0,
                                   ax=0, ay=-34 - 16 * (len(attentes_vues) - 1), font=dict(size=11, color=col),
                                   bgcolor="rgba(255,255,255,0.85)", bordercolor=col, borderwidth=1)
    if "duree" in afficher and not (t.get("duree_min") or {}).get("faisable"):
        # aucun itinéraire à dessiner : le dire dans la figure elle-même, avec la cause lue dans le diagnostic
        diag = t.get("diagnostic") or []
        if statuts.infaisabilite_prouvee(t.get("statut")):
            txt = "<b>Aucun itinéraire faisable</b> dans ce scénario"
            if diag and diag[0].get("causes"):
                txt += f"<br>{diag[0]['itineraire']} : {diag[0]['causes'][0]}"
        else:
            txt = f"<b>Aucun itinéraire à afficher</b> : {statuts.libelle(t.get('statut')).lower()}"
        fig.add_annotation(xref="paper", yref="paper", x=0.5, y=0.86, text=txt, showarrow=False, align="center",
                           font=dict(size=12, color=FERME), bgcolor="rgba(255,255,255,0.92)", bordercolor=FERME,
                           borderwidth=1, borderpad=6)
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


# ============================================================================================== vue d'ensemble (19 réseaux)
def fig_vue_ensemble(lignes: list[dict]) -> go.Figure:
    """Comparaison des solutions calculées sur les réseaux abstraits (une ligne par réseau ; valeurs des solveurs).

    lignes : dicts produits par la page (net_id, ref, sans, info_a) où ref, sans et info_a sont des sorties de
    carto.trajectoires : scénario de référence, toutes contraintes désactivées, configuration A (sans SUBJECT_TO, plan
    rejoué sous les vraies contraintes). Chaque marqueur porte le réseau en customdata (clic : ouvrir le réseau)."""
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04, column_widths=[0.6, 0.4],
                        subplot_titles=("jour d'arrivée", "jours sans eau"))
    ids = [x["net_id"] for x in lignes]

    def serie(f, col, nom, symbole, taille, colonne, texte=None, montrer=True):
        xs, ys, cd, tx = [], [], [], []
        for x in lignes:
            v = f(x)
            if v is not None:
                xs.append(v)
                ys.append(x["net_id"])
                cd.append(x["net_id"])
                tx.append(texte(x) if texte else "")
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", name=nom, customdata=cd, legendgroup=nom, showlegend=montrer,
                                 marker=dict(color=col, symbol=symbole, size=taille, line=dict(width=1.2, color="white")),
                                 text=tx, hovertemplate="%{customdata} — " + nom + " : %{x}<br>%{text}<extra></extra>"),
                      row=1, col=colonne)

    def it(s):
        return " → ".join(s["arcs"]) if s.get("faisable") else "—"
    # arrivée : configuration A (plan puis rejeu réel), sans contraintes, référence (durée min, déficit min)
    for x in lignes:
        rj = (x["info_a"].get("rejeu") or {}).get("duree_min")
        a = x["info_a"]["duree_min"]
        if rj and a.get("faisable") and rj["arrivee_reelle"] is not None and rj["arrivee_reelle"] != a["arrivee"]:
            fig.add_trace(go.Scatter(x=[a["arrivee"], rj["arrivee_reelle"]], y=[x["net_id"]] * 2, mode="lines",
                                     showlegend=False, hoverinfo="skip", line=dict(color="#B0A9A0", width=1.5, dash="dot")),
                          row=1, col=1)
    serie(lambda x: x["info_a"]["duree_min"]["arrivee"] if x["info_a"]["duree_min"].get("faisable") else None, "#B0A9A0",
          "configuration A : plan sans SUBJECT_TO", "x-thin-open", 11, 1, lambda x: it(x["info_a"]["duree_min"]))
    def rejeu(x, realisable):
        r = (x["info_a"].get("rejeu") or {}).get("duree_min") or {}
        return r.get("arrivee_reelle") if r and bool(r.get("realisable")) == realisable else None

    def detail_rejeu(x):
        r = x["info_a"]["rejeu"]["duree_min"]
        return (f"{'réalisable' if r['realisable'] else 'IRRÉALISABLE'} ; {r['violations']} arc(s) fermé(s) emprunté(s) ; "
                f"{r['jours_sans_vivres']} j sans vivres")
    serie(lambda x: rejeu(x, True), "#8D8A85", "configuration A rejouée : réalisable (arrivée réelle)", "x", 10, 1,
          detail_rejeu)
    serie(lambda x: rejeu(x, False), FERME, "configuration A rejouée : IRRÉALISABLE (arrivée réelle)", "x", 11, 1,
          detail_rejeu)
    serie(lambda x: x["sans"]["duree_min"]["arrivee"] if x["sans"] and x["sans"]["duree_min"].get("faisable") else None,
          "#78909C", "toutes contraintes désactivées", "circle-open", 13, 1, lambda x: it(x["sans"]["duree_min"]))
    serie(lambda x: x["ref"]["deficit_min"]["arrivee"] if x["ref"]["deficit_min"].get("faisable") else None, DEFICIT,
          "référence : déficit minimal", "diamond", 11, 1, lambda x: it(x["ref"]["deficit_min"]))
    serie(lambda x: x["ref"]["duree_min"]["arrivee"] if x["ref"]["duree_min"].get("faisable") else None, DUREE,
          "référence : durée minimale", "circle", 12, 1, lambda x: it(x["ref"]["duree_min"]))
    # jours sans eau : front de Pareto complet, durée minimale, déficit minimal
    xs, ys, cd, tx = [], [], [], []
    for x in lignes:
        for i, s in enumerate(x["ref"]["front"]):
            xs.append(s["deficit"])
            ys.append(x["net_id"])
            cd.append(x["net_id"])
            tx.append(f"point {i + 1} du front : jour {s['arrivee']}, {s['deficit']} j sans eau")
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", name="points du front de Pareto (exact)", customdata=cd, text=tx,
                             marker=dict(color=PARETO, size=8, symbol="circle"),
                             hovertemplate="%{customdata} — %{text}<extra></extra>"), row=1, col=2)
    serie(lambda x: x["ref"]["deficit_min"]["deficit"] if x["ref"]["deficit_min"].get("faisable") else None, DEFICIT,
          "référence : déficit minimal", "diamond", 11, 2, montrer=False)
    serie(lambda x: x["ref"]["duree_min"]["deficit"] if x["ref"]["duree_min"].get("faisable") else None, DUREE,
          "référence : durée minimale", "circle-open", 13, 2, montrer=False)
    inf = [x for x in lignes if not x["ref"]["duree_min"].get("faisable")]
    if inf:                       # mention placée après les marqueurs éventuels de la ligne (configuration A, sans contraintes)
        def fin(x):
            v = [x["info_a"]["duree_min"].get("arrivee"), ((x["info_a"].get("rejeu") or {}).get("duree_min") or {}).get("arrivee_reelle"),
                 (x["sans"] or {}).get("duree_min", {}).get("arrivee")]
            return max([a for a in v if a is not None] or [0]) + 4
        fig.add_trace(go.Scatter(x=[fin(x) for x in inf], y=[x["net_id"] for x in inf], mode="text",
                                 text=["référence : infaisable (démontré)"] * len(inf), textposition="middle right",
                                 showlegend=False, hoverinfo="skip", textfont=dict(color=FERME, size=11)), row=1, col=1)
    fig.update_yaxes(categoryorder="array", categoryarray=list(reversed(ids)), tickfont=dict(size=11), row=1, col=1)
    fig.update_xaxes(rangemode="tozero", gridcolor="#ECE6DA", zeroline=False)
    fig.update_layout(height=max(460, 30 * len(ids) + 170), margin=dict(l=8, r=8, t=30, b=8), plot_bgcolor="white",
                      legend=dict(orientation="h", yanchor="top", y=-0.07, x=0, font=dict(size=11)),
                      clickmode="event+select")
    return fig
