"""Graphiques réutilisables (Plotly) : réseau, triangle des pondérations, diagramme en forêt, barres avec IC."""
from __future__ import annotations

import math

import networkx as nx
import numpy as np
import plotly.graph_objects as go

from . import theme

SQ3 = math.sqrt(3) / 2


# ------------------------------------------------------------------------------------------- triangle des poids
def to_xy(w_d: float, w_c: float) -> tuple[float, float]:
    """Coordonnées (w_D, w_C) du simplexe → triangle équilatéral : sommets P (bas gauche), D (bas droite), C (haut)."""
    return w_d + w_c / 2, w_c * SQ3


def triangle_figure(regions: list[dict], point=None, title: str = "", height: int = 470) -> go.Figure:
    """regions : dicts {name, poly (liste de (w_D, w_C)), color, highlight}. point : poids (w_P, w_D, w_C)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 1, 0.5, 0], y=[0, 0, SQ3, 0], mode="lines", line=dict(color=theme.NUIT, width=2),
                             hoverinfo="skip", showlegend=False))
    for rg in regions:
        if not rg["poly"]:
            continue
        xs, ys = zip(*[to_xy(*q) for q in list(rg["poly"]) + [rg["poly"][0]]])
        fig.add_trace(go.Scatter(x=xs, y=ys, fill="toself", mode="lines", name=rg["name"],
                                 line=dict(color=rg["color"], width=3 if rg.get("highlight") else 1),
                                 fillcolor=rg["color"], opacity=0.85 if rg.get("highlight") else 0.35,
                                 hovertemplate=f"{rg['name']}<extra></extra>"))
    if point is not None:
        x, y = to_xy(point[1], point[2])
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", name="pondération choisie",
                                 marker=dict(symbol="x", size=15, color=theme.BRIQUE, line=dict(width=2, color="white")),
                                 hovertemplate=f"w = ({point[0]:.2f} ; {point[1]:.2f} ; {point[2]:.2f})<extra></extra>"))
    for txt, (x, y), pos in (("Valeur P", (0, 0), "bottom left"), ("Difficulté D", (1, 0), "bottom right"),
                             ("Coût C", (0.5, SQ3), "top center")):
        fig.add_annotation(x=x, y=y, text=f"<b>{txt}</b>", showarrow=False,
                           yshift=-18 if "bottom" in pos else 16, xshift=-10 if "left" in pos else 10 if "right" in pos else 0)
    fig.update_layout(title=title, height=height, xaxis=dict(visible=False, range=[-0.12, 1.12]),
                      yaxis=dict(visible=False, range=[-0.12, SQ3 + 0.1], scaleanchor="x"),
                      plot_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h", y=-0.05))
    return fig


# ------------------------------------------------------------------------------------------- réseau
def graph_figure(nodes: dict, edges: list, highlight: list | None = None, title: str = "", height: int = 460,
                 node_color=None, directed: bool = True, seed: int = 4, overlays: list | None = None) -> go.Figure:
    """nodes : {id: {"label": str, "hover": str, "pos": (x, y) facultatif, "group": str}} ; edges : [(a, b, texte)].
    highlight : liste d'identifiants de nœuds formant un chemin, tracé en couleur.
    overlays : chemins supplémentaires [(nœuds, couleur, nom, tirets)] tracés par-dessus, avec légende."""
    G = nx.DiGraph() if directed else nx.Graph()
    G.add_nodes_from(nodes)
    G.add_edges_from((a, b) for a, b, _ in edges)
    pos = {k: v["pos"] for k, v in nodes.items() if v.get("pos") is not None}
    if len(pos) < len(nodes):
        pos = nx.spring_layout(G, seed=seed, k=1.4 / max(1, math.sqrt(len(nodes))))
    hl = set(zip(highlight, highlight[1:])) if highlight else set()
    # Étiquettes courtes (« 1 », « S ») dans le nœud ; longues (« NetLeg (345) ») dans une pastille au-dessus du nœud.
    court = all(len(str(v["label"])) <= 5 for v in nodes.values())
    taille = {k: (34 if court else 16) + (6 if highlight and k in highlight else 0) for k in nodes}
    fig = go.Figure()
    for a, b, txt in edges:
        on = (a, b) in hl or (not directed and (b, a) in hl)
        (x0, y0), (x1, y1) = pos[a], pos[b]
        fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", hoverinfo="skip", showlegend=False,
                                 line=dict(color=theme.BRIQUE if on else "#C3B79F", width=4 if on else 1.6)))
        if directed:                       # la pointe s'arrête au bord du nœud d'arrivée
            fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                               arrowhead=2, arrowsize=1.2, arrowwidth=2.2 if on else 1.3, standoff=taille[b] / 2 + 2,
                               startstandoff=taille[a] / 2 + 1, arrowcolor=theme.BRIQUE if on else "#A0937A", text="")
        if txt:
            fig.add_annotation(x=(x0 + x1) / 2, y=(y0 + y1) / 2, text=txt, showarrow=False,
                               font=dict(size=11, color=theme.TEXTE2), bgcolor="rgba(251,248,241,0.95)",
                               borderpad=2)
    for k_, (path, color, name, dash) in enumerate(overlays or []):
        off = 0.012 * (1 if k_ % 2 else -1)                       # léger décalage : deux chemins restent visibles
        xs, ys = [], []
        for a, b in zip(path, path[1:]):
            (x0, y0), (x1, y1) = pos[a], pos[b]
            xs += [x0 + off, x1 + off, None]
            ys += [y0 + off, y1 + off, None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, hoverinfo="skip",
                                 line=dict(color=color, width=5, dash="dash" if dash else "solid")))
    groups = {}
    for k, v in nodes.items():
        groups.setdefault(v.get("group", ""), []).append(k)
    for i, (gname, ks) in enumerate(groups.items()):
        color = node_color(gname) if node_color else theme.SERIES[i % len(theme.SERIES)]
        fig.add_trace(go.Scatter(
            x=[pos[k][0] for k in ks], y=[pos[k][1] for k in ks], mode="markers+text" if court else "markers",
            name=gname or "nœuds", text=[nodes[k]["label"] for k in ks] if court else None,
            textposition="middle center", textfont=dict(size=12, color="white", family=theme.POLICE_GRAS),
            hovertext=[nodes[k].get("hover", nodes[k]["label"]) for k in ks], hoverinfo="text", cliponaxis=False,
            marker=dict(size=[taille[k] for k in ks], color=color, line=dict(width=2, color="white"))))
    if not court:                          # pastilles lisibles, jamais chevauchées par les arêtes
        for k, v in nodes.items():
            fig.add_annotation(x=pos[k][0], y=pos[k][1], text=str(v["label"]), showarrow=False, yshift=taille[k] / 2 + 11,
                               font=dict(size=12, color=theme.NUIT), bgcolor="rgba(251,248,241,0.95)",
                               bordercolor="#D9CDB4", borderwidth=1, borderpad=3)
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    dx, dy = (max(xs) - min(xs)) or 1.0, (max(ys) - min(ys)) or 1.0
    fig.update_layout(title=title, height=height,
                      xaxis=dict(visible=False, range=[min(xs) - 0.1 * dx, max(xs) + 0.1 * dx]),
                      yaxis=dict(visible=False, range=[min(ys) - 0.12 * dy, max(ys) + (0.22 if not court else 0.12) * dy]),
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=len(groups) > 1 or bool(overlays),
                      legend=dict(orientation="h", y=-0.04, x=0.5, xanchor="center"),
                      margin=dict(l=10, r=10, t=48 if title else 16, b=10))
    return fig


# ------------------------------------------------------------------------------------------- statistiques
_DECADES = (1e-4, 1e-3, 0.01, 0.1, 1, 10, 100, 1000, 1e4, 1e5)
_STEPS = (1e-4, 2e-4, 5e-4, 1e-3, 2e-3, 5e-3, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500,
          1000, 2000, 5000, 1e4, 2e4, 5e4, 1e5)


def fr_num(x: float) -> str:
    """Nombre court au format français (0,1 ; 2 ; 1 000)."""
    if x >= 1000:
        return f"{x:,.0f}".replace(",", " ")
    return f"{x:g}".replace(".", ",")


def log_ticks(lo: float, hi: float) -> list[float]:
    """Graduations 1-2-5 entre lo et hi, réduites aux puissances de 10 si elles sont trop nombreuses."""
    ticks = [t for t in _STEPS if lo <= t <= hi]
    return ticks if len(ticks) <= 9 else [t for t in _DECADES if lo <= t <= hi]


def forest_figure(labels, est, lo, hi, ref: float = 0.0, log: bool = False, title: str = "", xtitle: str = "",
                  colors=None, height: int | None = None) -> go.Figure:
    fig = go.Figure()
    est, lo, hi = map(np.asarray, (est, lo, hi))
    fig.add_trace(go.Scatter(x=est, y=list(labels), mode="markers", marker=dict(size=12, color=colors or theme.NUIT),
                             error_x=dict(type="data", symmetric=False, array=hi - est, arrayminus=est - lo,
                                          thickness=2, width=6, color=theme.NUIT),
                             hovertemplate="%{y} : %{x:.3g}<extra></extra>", showlegend=False))
    fig.add_vline(x=ref, line=dict(color=theme.BRIQUE, dash="dash"))
    fig.update_layout(title=title, xaxis_title=xtitle, height=height or 120 + 46 * len(est),
                      xaxis_type="log" if log else "linear", yaxis=dict(autorange="reversed"))
    a, b = min(float(np.nanmin(lo)), ref), max(float(np.nanmax(hi)), ref)
    if log:
        a, b = a / 1.4, b * 1.4
        ticks = log_ticks(a, b)
        fig.update_xaxes(range=[math.log10(a), math.log10(b)], tickmode="array", tickvals=ticks,
                         ticktext=[fr_num(t) for t in ticks])
    else:
        pad = 0.06 * (b - a or 1)
        fig.update_xaxes(range=[a - pad, b + pad])
    return fig


def bars_ci(df, x: str, y: str, lo: str, hi: str, color: str | None = None, title: str = "", ytitle: str = "",
            percent: bool = True, height: int = 430) -> go.Figure:
    fig = go.Figure()
    groups = [None] if color is None else list(dict.fromkeys(df[color]))
    for i, gname in enumerate(groups):
        d = df if gname is None else df[df[color] == gname]
        k = 100 if percent else 1
        fig.add_trace(go.Bar(x=d[x], y=d[y] * k, name=str(gname) if gname is not None else y,
                             marker_color=theme.SERIES[i % len(theme.SERIES)],
                             error_y=dict(type="data", symmetric=False, array=(d[hi] - d[y]) * k,
                                          arrayminus=(d[y] - d[lo]) * k, thickness=1.5, color=theme.NUIT),
                             hovertemplate="%{x} : %{y:.1f}" + (" %" if percent else "") + "<extra>" + str(gname) + "</extra>"))
    fig.update_layout(barmode="group", title=title, yaxis_title=ytitle, height=height,
                      legend=dict(orientation="h", y=1.08, x=0))
    return fig
