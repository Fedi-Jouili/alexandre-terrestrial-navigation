"""Carte des tronçons d'Alexandre (pages « Les choix d'Alexandre » et « Cartographie ») : fond de relief, tracés calculés,
lieux documentés, étapes de la marche. Les données viennent de dashboard/services/alexandre.py (Neo4j uniquement)."""
from __future__ import annotations

import html

import plotly.graph_objects as go

from src.maps import carte_historique as fond, fond_relief

# Palette catégorielle vérifiée (luminance, chroma, séparation daltonisme ΔE ≥ 16,8, contraste ≥ 3:1 sur fond blanc).
COUL = {"a": "#0B4F9C", "b": "#C28A12", "c": "#973E35", "w": "#7A2E8E"}
NUIT = "#142C3D"

# Noms lisibles des lieux : titres Pleiades doubles (« Pella/Diokletianoupolis »), formes françaises usuelles, point de
# région. L'identifiant Pleiades reste celui de Neo4j ; seul l'affichage change.
NOMS = {"Pella/Diokletianoupolis": "Pella", "Alexandria/Kapisa": "Alexandrie du Caucase",
        "Alexandria/Rhambakia": "Ora (Rhambakia)", "Gedrosia": "Pura (région de Gédrosie)", "Babylon": "Babylone",
        "Susa": "Suse", "Susa/Seleucia ad Eulaeum": "Suse", "Abdera": "Abdère", "Maroneia": "Maronée",
        "Thessalonica": "Thessalonique", "Bactra": "Bactres"}


def nom_lisible(titre: str | None) -> str | None:
    if not titre:
        return None
    return NOMS.get(titre, titre.split("/")[0].strip())


def lieux_documentes(t: dict) -> list[tuple]:
    """(rôle, nom, lon, lat) : départ, étapes nommées par la source, arrivée."""
    return ([("Départ", nom_lisible(t["o_nom"]), t["o_lon"], t["o_lat"])] +
            [("Étape documentée", nom_lisible(e["nom"]), e["lon"], e["lat"]) for e in t["etapes"]] +
            [("Arrivée", nom_lisible(t["d_nom"]), t["d_lon"], t["d_lat"])])


def carte(traces: list, lieux: list, hauteur: int = 520, largeur_min: float = 1.6, marge: float = 0.16,
          zoom: float = -0.5, nom_lieux: str = "lieux nommés par la source", etiquettes: bool = True,
          jalons: list | None = None, legende: bool = True, largeur_px: int = 1100) -> go.Figure:
    """traces : (nom, [(lon, lat), …], couleur, largeur) ; lieux : (rôle, nom, lon, lat) ;
    jalons : (nom, lon, lat, jour) des lieux traversés par la marche calculée."""
    f = go.Figure()
    pts = []
    for nom, xy, couleur, largeur in traces:
        if xy:                   # (None, None) sépare deux morceaux d'une même catégorie de traits
            lon, lat = zip(*xy)
            f.add_trace(go.Scattermap(lon=lon, lat=lat, mode="lines", name=nom, line=dict(width=largeur, color=couleur),
                                      hovertemplate=f"{html.escape(nom)}<extra></extra>"))
            pts += [p for p in xy if p[0] is not None]
    if jalons:
        f.add_trace(go.Scattermap(lon=[j[1] for j in jalons], lat=[j[2] for j in jalons],
                                  text=[f"j{j[3]} · {j[0]}" for j in jalons], mode="markers+text",
                                  textposition="bottom right", textfont=dict(size=11, color=NUIT),
                                  name="étapes de la marche (jour de départ)",
                                  marker=dict(size=8, color="white"),
                                  hovertext=[f"jour {j[3]} : départ de {j[0]}" for j in jalons],
                                  hovertemplate="%{hovertext}<extra></extra>"))
    if lieux:
        # étiquette du côté intérieur de la carte (un nom placé à droite du point le plus à l'est serait coupé)
        tous = [p[0] for p in pts] + [d[2] for d in lieux]
        cx = (min(tous) + max(tous)) / 2
        # Scattermap n'accepte qu'une position de texte par trace : une trace par côté, une seule entrée de légende.
        # hovertext et non customdata : sur la page Cartographie, customdata désigne la fiche ouverte par un clic
        cotes = [("top right", [d for d in lieux if d[2] <= cx]), ("top left", [d for d in lieux if d[2] > cx])]
        premier = True
        for pos, grp in cotes:
            if not grp:
                continue
            f.add_trace(go.Scattermap(lon=[d[2] for d in grp], lat=[d[3] for d in grp], text=[d[1] for d in grp],
                                      hovertext=[f"{d[0]} : {d[1]}" for d in grp],
                                      mode="markers+text" if etiquettes else "markers", textposition=pos,
                                      textfont=dict(size=13, color=NUIT), name=nom_lieux, legendgroup="lieux",
                                      showlegend=premier, marker=dict(size=13, color=COUL["c"]),
                                      hovertemplate="%{hovertext}<extra></extra>"))
            premier = False
    view = fond.cadrage(pts + [(d[2], d[3]) for d in lieux], largeur_min=largeur_min, marge=marge,
                        largeur_px=largeur_px)                      # zoom calculé pour la largeur réelle de la carte
    # fond haute résolution rendu pour ce cadre (relief GMTED2010, eau Natural Earth 1:10 m) ; repli : image régionale
    layers = [c for c in [fond_relief.couche(view["bounds"], largeur_px)] if c]
    if not layers and (img := fond.fond_image("relief_couleur")):
        layers.append(dict(sourcetype="image", type="raster", below="traces", source=img["source"],
                           coordinates=img["coordinates"], opacity=0.85))
    # Cadrage robuste à la largeur réelle de la carte (même mécanisme que la carte historique) : `bounds` sert de
    # maxBounds à MapLibre, qui zoome depuis le niveau 1 jusqu'à ce que la fenêtre tienne dans la boîte des données.
    # `zoom` (décalage) et `largeur_px` ne servent plus qu'à l'export hors navigateur.
    f.update_layout(map=dict(style="white-bg", layers=layers, center=view["center"], zoom=1.0, bounds=view["bounds"]),
                    height=hauteur, margin=dict(t=0, b=0, l=0, r=0), showlegend=legende,
                    legend=dict(x=0.01, y=0.99, xanchor="left", yanchor="top", bgcolor="rgba(255,255,255,0.88)",
                                bordercolor="#D9CDB4", borderwidth=1, font=dict(size=12)))
    return f


# Lieux de la campagne entière : rôle → (groupe de légende, couleur, taille). Les bornes sont imposées par l'adversaire
# (batailles, repli de Darius) ou par l'armée (Hyphase) ; les villes sont libres de changer de rang.
ROLES_CAMPAGNE = {"ville": ("villes (numéro : rang dans l'ordre documenté)", NUIT, 10),
                  "bataille": ("bornes imposées (batailles, repli de Darius, Hyphase)", COUL["w"], 12),
                  "poursuite": ("bornes imposées (batailles, repli de Darius, Hyphase)", COUL["w"], 12),
                  "demi-tour": ("bornes imposées (batailles, repli de Darius, Hyphase)", COUL["w"], 12),
                  "départ": ("départ (Ilion) et arrivée (Babylone)", "#1E6B52", 15),
                  "arrivée": ("départ (Ilion) et arrivée (Babylone)", "#1E6B52", 15)}


GRIS_COMMUN = "#4A5A68"


def cle_troncon(leg: str) -> str:
    """Corridor sans son sens : a>b et b>a sont le même chemin."""
    return ">".join(sorted(leg.split(">")))


def traits_compares(troncons: dict, l_doc, l_opt, noms=("ordre suivi par Alexandre, là où il diffère",
                                                         "meilleur ordre, là où il diffère")) -> list:
    """Trois catégories de traits, sans recouvrement : chemin commun aux deux ordres (gris), ordre suivi là où il
    diffère (rouge), meilleur ordre là où il diffère (bleu). troncons : {leg: [(lon, lat), …]}. Un corridor parcouru
    dans un sens par un ordre et dans l'autre sens par l'autre compte comme commun."""
    def joindre(legs):
        xy = []
        for g in legs:
            if xy:
                xy.append((None, None))
            xy += troncons.get(g, [])
        return xy
    kd, ko = {cle_troncon(g) for g in l_doc}, {cle_troncon(g) for g in l_opt}
    return [("chemin commun aux deux ordres", joindre([g for g in l_doc if cle_troncon(g) in ko]), GRIS_COMMUN, 3),
            # bleu large dessous, rouge fin dessus : là où les deux longent la même vallée, les deux restent visibles
            (noms[1], joindre([g for g in l_opt if cle_troncon(g) not in kd]), COUL["a"], 6),
            (noms[0], joindre([g for g in l_doc if cle_troncon(g) not in ko]), COUL["c"], 3)]


def carte_campagne(lieux: list[dict], traces: list, hauteur: int = 560, largeur_px: int = 1100,
                   noms: bool = False, marge: float = 0.06, legende: bool = True, numeros: bool = True,
                   etiquettes: tuple = ()) -> go.Figure:
    """Toute la campagne, ou une phase : tracés calculés et lieux numérotés dans l'ordre documenté.
    lieux : dicts (ordre, nom, role, annee, lon, lat, approximatif) ; traces : (nom, [(lon, lat), …], couleur, largeur).
    noms : nom à côté du numéro (vue d'une phase) ; sinon numéro seul, nom au survol (vue d'ensemble).
    numeros=False : marqueurs seuls, nom au survol (vue résumée). etiquettes : (lon, lat, texte) écrits sur la carte,
    à gauche du point."""
    f = go.Figure()
    pts = []
    for nom, xy, couleur, largeur in traces:
        if xy:                   # (None, None) sépare deux morceaux d'une même catégorie de traits
            lon, lat = zip(*xy)
            f.add_trace(go.Scattermap(lon=lon, lat=lat, mode="lines", name=nom, line=dict(width=largeur, color=couleur),
                                      hovertemplate=f"{html.escape(nom)}<extra></extra>"))
            pts += [p for p in xy if p[0] is not None]
    # un marqueur par lieu : Babylone, prise en 331 et point d'arrivée de 323, porte ses deux rangs
    par_lieu: dict = {}
    for l in lieux:
        par_lieu.setdefault((round(l["lon"], 4), round(l["lat"], 4)), []).append(l)
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2 if pts else 0
    vus = set()
    for role, (groupe, couleur, taille) in ROLES_CAMPAGNE.items():
        grp = [v for v in par_lieu.values() if v[-1]["role"] == role]
        if not grp:
            continue
        for pos in ("top right", "top left"):
            g2 = [v for v in grp if (v[0]["lon"] <= cx) == (pos == "top right")]
            if not g2:
                continue
            rangs = [" · ".join(str(x["ordre"]) for x in v) for v in g2]
            texte = [f"{r} {v[-1]['nom']}" if noms else r for r, v in zip(rangs, g2)] if numeros else None
            nom_groupe = groupe if numeros else groupe.split(" (numéro")[0]
            survol = ["<br>".join(f"{x['ordre']}. {html.escape(x['nom'])} ({x['annee']} av. J.-C.)"
                                  + (f" : {html.escape(x['approximatif'])}" if x.get("approximatif") else "")
                                  for x in v) for v in g2]
            f.add_trace(go.Scattermap(lon=[v[0]["lon"] for v in g2], lat=[v[0]["lat"] for v in g2], text=texte,
                                      hovertext=survol, mode="markers+text" if numeros else "markers",
                                      textposition=pos, textfont=dict(size=13 if noms else 12, color=NUIT),
                                      name=nom_groupe, legendgroup=groupe, showlegend=groupe not in vus,
                                      marker=dict(size=taille, color=couleur),
                                      hovertemplate="%{hovertext}<extra></extra>"))
            vus.add(groupe)
    for lon, lat, texte in etiquettes:          # message écrit sur la carte, à l'endroit dont il parle
        # une seule trace : MapLibre coupe lui-même le texte en lignes (≈ 10 caractères larges) ; « markers+text » avec
        # un marqueur transparent, car le mode « text » seul n'est pas dessiné sur ces cartes
        f.add_trace(go.Scattermap(lon=[lon], lat=[lat], mode="markers+text", marker=dict(size=1, color="rgba(0,0,0,0)"),
                                  text=[texte], textposition="middle left", textfont=dict(size=16, color=COUL["c"]),
                                  showlegend=False, hoverinfo="skip"))
    tous = pts + [(l["lon"], l["lat"]) for l in lieux]
    view = fond.cadrage(tous, largeur_min=3.0, marge=marge, largeur_px=largeur_px)
    layers = [c for c in [fond_relief.couche(view["bounds"], largeur_px)] if c]
    if not layers and (img := fond.fond_image("relief_couleur")):
        layers.append(dict(sourcetype="image", type="raster", below="traces", source=img["source"],
                           coordinates=img["coordinates"], opacity=0.85))
    f.update_layout(map=dict(style="white-bg", layers=layers, center=view["center"], zoom=1.0, bounds=view["bounds"]),
                    height=hauteur, margin=dict(t=0, b=64 if legende else 0, l=0, r=0), showlegend=legende,
                    legend=dict(orientation="h", x=0, xanchor="left", y=0, yanchor="top",   # sous la carte
                                bgcolor="rgba(255,255,255,0)", font=dict(size=12)))
    return f
