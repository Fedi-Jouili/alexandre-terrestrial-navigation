"""Style graphique commun (palette du poster) et export PNG 300 dpi + PDF vectoriel."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

PALETTE = {"nuit": "#142C3D", "or": "#B39457", "parchemin": "#F5F0E6", "vert": "#346B5B", "brique": "#973E35"}
SERIES = [PALETTE["nuit"], PALETTE["brique"], PALETTE["vert"], PALETTE["or"], "#6B7B8C"]
ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "Data" / "figures"


def setup() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler(color=SERIES), "axes.titleweight": "bold",
        "axes.grid": True, "grid.alpha": 0.25,
    })


def save(fig, phase: str, name: str, nature: str, caption: str = "") -> Path:
    """Enregistre la figure en PNG + PDF et ajoute une ligne au catalogue.

    nature ∈ {"historique", "expérimental (synthétique)", "illustratif"} — affichée en pied de figure.
    """
    d = FIG_DIR / phase
    d.mkdir(parents=True, exist_ok=True)
    fig.text(0.995, 0.005, f"Nature : {nature}", ha="right", va="bottom", fontsize=7, color="#666")
    png = d / f"{name}.png"
    fig.savefig(png, bbox_inches="tight")
    fig.savefig(d / f"{name}.pdf", bbox_inches="tight")
    # Catalogue : une ligne par figure (remplacée à chaque nouvelle exécution, quel que soit le format d'écriture)
    import pandas as pd
    cat = FIG_DIR / "figure_catalog.csv"
    key = f"{phase}/{name}"
    df = pd.read_csv(cat) if cat.exists() else pd.DataFrame(columns=["figure", "nature", "caption"])
    df = pd.concat([df[df.figure != key], pd.DataFrame([{"figure": key, "nature": nature, "caption": caption}])],
                   ignore_index=True)
    for ext in ("png", "pdf"):
        if ext in df.columns:
            df[ext] = df.figure.map(lambda f: (FIG_DIR / f"{f}.{ext}").exists())
    df.to_csv(cat, index=False)
    return png
