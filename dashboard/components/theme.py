"""Identité visuelle du dashboard : palette, typographie, modèle Plotly, badges de nature des résultats."""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

NUIT, OR, PARCHEMIN, VERT, BRIQUE = "#142C3D", "#B39457", "#F5F0E6", "#346B5B", "#973E35"
GRIS, FOND = "#6B7B8C", "#FBF8F1"
TEXTE2 = "#4F5D6B"   # gris des textes secondaires : contraste ≥ 4,5:1 sur tous les fonds (correctif D-36)
SERIES = [NUIT, BRIQUE, VERT, OR, GRIS, "#7A5C8E", "#2F7FA8"]

# Nature de chaque résultat affiché : distinguer historique, synthétique, démonstration, exploratoire, confirmatoire.
NATURES = {
    "historique": ("Données historiques", VERT),
    "synthetique": ("Expérience sur instances synthétiques", NUIT),
    "demonstration": ("Démonstration mathématique (graphe fictif)", OR),
    "exploratoire": ("Résultat exploratoire", GRIS),
    "confirmatoire": ("Résultat confirmatoire (protocole gelé)", BRIQUE),
}

CSS = f"""
<style>
  .block-container {{ padding-top: 1.6rem; max-width: 1350px; }}
  h1, h2, h3 {{ color: {NUIT}; letter-spacing: 0.01em; }}
  h1 {{ border-bottom: 2px solid {OR}; padding-bottom: 0.35rem; }}
  h2 {{ margin-top: 1.4rem; }}
  .ro-sub {{ color: {TEXTE2}; font-size: 1.08rem; margin-top: -0.4rem; margin-bottom: 0.6rem; }}
  .ro-badge {{ display: inline-block; padding: 0.12rem 0.55rem; margin: 0 0.35rem 0.35rem 0; border-radius: 3px;
               font-size: 0.82rem; font-weight: 600; color: white; }}
  .ro-box {{ border-left: 4px solid {OR}; background: #F3EDDF; padding: 0.7rem 0.95rem; margin: 0.4rem 0 0.9rem 0; }}
  .ro-box.limite {{ border-left-color: {BRIQUE}; background: #F7ECE8; }}
  .ro-box.lecture {{ border-left-color: {VERT}; background: #EAF1EC; }}
  .ro-box p {{ margin: 0.15rem 0; }}
  .ro-source {{ color: {TEXTE2}; font-size: 0.82rem; margin-top: -0.4rem; }}
  .ro-kpi {{ border: 1px solid #D9CDB4; background: white; padding: 0.6rem 0.8rem; min-height: 6.1rem;
            margin-bottom: 0.5rem; }}
  .ro-kpi .v {{ font-size: 1.7rem; font-weight: 700; color: {NUIT}; line-height: 1.15; }}
  .ro-kpi .l {{ font-size: 0.86rem; color: {TEXTE2}; }}
  .ro-question {{ border: 1px solid #D9CDB4; background: white; padding: 0.7rem 0.9rem; height: 100%; }}
  .ro-question b {{ color: {BRIQUE}; }}
  div[data-testid="stMetricValue"] {{ color: {NUIT}; }}
@media (max-width: 700px) {{
  [data-testid="stMainBlockContainer"] {{ padding-inline: 1rem; min-width: 0; }}
  [data-testid="stMain"] :is([data-testid="stVerticalBlock"], [data-testid="stColumn"],
      [data-testid="stElementContainer"], [data-testid="stMarkdownContainer"]) {{
    min-width: 0; max-width: 100%; overflow-wrap: anywhere;
  }}
  [data-testid="stMain"] :is(.katex-display, [data-testid="stTable"], [data-testid="stMarkdownContainer"],
      [data-testid="stLatex"], [data-testid="stPlotlyChart"], [role="tablist"]) {{
    max-width: 100%; overflow-x: auto;
  }}
  [data-testid="stMain"] :is(pre, table) {{ display: block; max-width: 100%; overflow-x: auto; }}
  [data-testid="stMain"] :is(p, li, td, th) {{ overflow-wrap: anywhere; }}
}}
</style>
"""

# Polices des graphiques = polices de la page (Streamlit : Source Sans pour le texte, Source Serif pour les titres) :
# les figures font corps avec le texte qui les entoure.
SANS = '"Source Sans 3", "Source Sans Pro", "Segoe UI", Helvetica, Arial, sans-serif'
SERIF = '"Source Serif 4", "Source Serif Pro", Georgia, "Times New Roman", serif'
POLICE_GRAS = SANS
_AXE = dict(gridcolor="#EEE7D7", gridwidth=1, zeroline=False, showline=True, linecolor="#CDBF9F", linewidth=1,
            ticks="outside", tickcolor="#CDBF9F", ticklen=4, tickfont=dict(size=12, color=TEXTE2),
            title=dict(font=dict(size=13, color=TEXTE2), standoff=10), automargin=True)

_template = go.layout.Template()
_template.layout = go.Layout(
    font=dict(family=SANS, size=14, color=NUIT),
    title=dict(font=dict(family=SERIF, size=17, color=NUIT), x=0.0, xanchor="left", xref="paper"),
    colorway=SERIES, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
    xaxis=_AXE, yaxis=_AXE,
    legend=dict(bgcolor="rgba(255,255,255,0.85)", borderwidth=0, font=dict(size=12, color=NUIT),
                title=dict(font=dict(size=12, color=TEXTE2))),
    hoverlabel=dict(bgcolor="white", bordercolor="#CDBF9F", font=dict(size=13, family=SANS, color=NUIT)),
    margin=dict(l=56, r=20, t=56, b=50),
    bargap=0.32, bargroupgap=0.08,
    separators=", ",  # virgule décimale, espace des milliers
)
# Marques : barres séparées par un liseré blanc (2 px de fond entre deux aplats) ; marqueurs jamais coupés par l'axe.
_template.data.bar = [go.Bar(marker=dict(line=dict(width=1.5, color="white")), cliponaxis=False,
                             textfont=dict(size=12), outsidetextfont=dict(size=12, color=NUIT))]
_template.data.scatter = [go.Scatter(cliponaxis=False)]
pio.templates["ro"] = _template
pio.templates.default = "plotly_white+ro"
