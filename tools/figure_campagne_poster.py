"""Carte de toute la campagne pour le poster : ordre suivi par Alexandre et meilleur ordre des mêmes lieux.

    python tools/figure_campagne_poster.py      → results/final/figures/campagne_ordre.png

Même lecture que la carte résumée du tableau de bord (page « Les choix d'Alexandre ») : trois traits sans recouvrement,
gris pour le chemin commun aux deux ordres, rouge pour l'ordre suivi là où il diffère, bleu pour le meilleur ordre
(bornes imposées respectées) là où il diffère ; mêmes couleurs (dashboard/components/alexandre). L'ordre libre, qui
porte sur un autre ensemble de villes (batailles et Hyphase retirées), n'est pas tracé : le poster le chiffre à part.

Données lues dans Neo4j (Cypher) : ordre documenté (GeoScenario CAMP-334-323), solutions au rythme de 30 km/j
(GeoSolution CAMP:…, dont l'écart de la Haute-Asie), tracés des corridors (GeoSegment CAMP-RELIEF) et tronçon A1
Pella → Sestos (optimum (a) du réseau du tronçon, mois documenté), commun aux deux ordres. Fond : relief GMTED2010,
eau et fleuves Natural Earth (src/maps/fond_relief), en projection de Mercator comme les cartes du tableau de bord.
Aucune donnée n'est saisie à la main, sauf l'emplacement des noms de régions et de mers (étiquettes de lecture).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager, patheffects  # noqa: E402
from PIL import Image  # noqa: E402

from dashboard.components.alexandre import COUL, GRIS_COMMUN, ROLES_CAMPAGNE, cle_troncon  # noqa: E402
from src.graphs import alexandre as GA, campagne as GK  # noqa: E402
from src.graphs.neo4j_client import connect  # noqa: E402
from src.maps import fond_relief as FR  # noqa: E402
from src.retro import campagne as K  # noqa: E402

OUT = ROOT / "results" / "final" / "figures" / "campagne_ordre.png"
EMPRISE = (19.5, 78.5, 22.2, 44.6)                 # ouest, est, sud, nord (degrés)
LARGEUR_PX = 4200                                  # ≈ 320 dpi sur 33 cm
NUIT = "#142C3D"
ROUGE, BLEU, GRIS = COUL["c"], COUL["a"], GRIS_COMMUN      # couleurs des traits du tableau de bord
# Étiquettes encadrées : code → décalage (lon, lat) du texte par rapport au lieu, en degrés
ETIQUETTES = {"ILI": (-3.0, -0.8), "SAR": (-3.0, -0.9), "ISS": (1.1, 0.9), "TYR": (-2.7, 0.0), "MEM": (0.5, -1.1),
              "ALE": (-3.9, 1.1), "SIW": (-1.6, -1.3), "GAZ": (0.9, -1.0),
              "GAU": (0.6, 1.0), "BAB": (-3.9, -1.0), "SUS": (0.6, 0.8), "PER": (0.5, -1.2), "ECB": (0.2, 1.1),
              "ART": (-3.2, -1.6), "BAC": (-3.9, -0.1), "MAR": (-3.3, 0.5), "ALC": (-4.2, -1.6), "TAX": (0.9, 0.5),
              "HYP": (-0.8, -1.3), "PAT": (0.8, -0.8), "PUR": (-1.4, -1.4), "OPI": (0.8, 0.3)}
NOMS_COURTS = {"ART": "Hérat (Artacoana)", "MAR": "Maracanda", "ALC": "Alex. du Caucase", "PUR": "Pura",
               "HYP": "Hyphase", "HYD": "Hydaspe", "SIW": "Siwa"}
REGIONS = [("MACÉDOINE", 21.4, 40.1), ("ANATOLIE", 35.2, 39.8), ("ÉGYPTE", 29.6, 26.3), ("ARABIE", 43.5, 25.0),
           ("MÉSOPOTAMIE", 41.6, 33.6), ("MÉDIE", 47.6, 36.4), ("PERSE", 55.2, 31.6), ("ARACHOSIE", 66.6, 31.0),
           ("BACTRIANE", 64.9, 37.9), ("SOGDIANE", 66.8, 41.4), ("GÉDROSIE", 61.5, 26.9), ("INDE", 75.0, 28.2)]
MERS = [("Mer Méditerranée", 27.8, 33.6), ("Mer Noire", 34.5, 43.3), ("Mer\nCaspienne", 50.9, 41.3),
        ("Golfe\nPersique", 51.3, 27.0), ("Mer d'Arabie", 63.5, 23.2)]


def police(nom: str) -> str | None:
    try:
        return font_manager.findfont(nom, fallback_to_default=False)
    except ValueError:
        return None


def fond() -> Image.Image:
    """Relief en couleurs, eau et fleuves, rendu en Mercator pour l'emprise (même composition que fond_relief)."""
    o, e, s, n = EMPRISE
    b = dict(west=o, east=e, south=s, north=n)
    w = LARGEUR_PX
    h = round(w * (FR.merc(n) - FR.merc(s)) / (e - o))
    rgb = FR._relief_rgb(o, e, s, n, w, h, "couleur")
    terre, trait = FR._masque_eau(b, w, h)
    t = terre[..., None]
    rgb = rgb * t + np.array(FR.EAU, np.float32) * (1 - t)
    c = 0.65 * trait[..., None]
    rgb = rgb * (1 - c) + np.array(FR.COTE, np.float32) * c
    fl = 0.9 * (FR._masque_fleuves(b, w, h, e - o) * terre)[..., None]
    rgb = rgb * (1 - fl) + np.array(FR.FLEUVE, np.float32) * fl
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def lire() -> dict:
    with connect() as g:
        lieux = [dict(r) for r in g.run(GK.Q_ORDRE, id=K.SCENARIO)]
        sol = {(r["v"], r["k"]): r for r in g.run(
            "MATCH (:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x:GeoSolution) WHERE x.pace = 30.0 "
            "RETURN x.variant AS v, x.kind AS k, x.legs AS legs, x.gap_days AS ecart", id=K.SCENARIO)}
        l_doc, l_opt = sol[("trajectoire", "documente")]["legs"], sol[("phases", "optimum")]["legs"]
        tous = list(dict.fromkeys([*l_doc, *l_opt]))
        troncons = {tous[r["i"]]: list(zip(r["lon"], r["lat"]))      # chaque corridor séparément
                    for r in g.run(GK.Q_TRACE, net=K.RESEAU, legs=tous)}
        a1 = g.run("MATCH (x:GeoSolution {solution_id:'ALX-A1:a:m03:p30'}) RETURN x.legs AS legs")
        pella = g.run("MATCH (s:GeoScenario {scenario_id:'ALX-A1'})-[:DEPARTS_FROM]->(p:Place) "
                      "RETURN p.lon AS lon, p.lat AS lat")[0]
        sestos = g.run("MATCH (s:GeoScenario {scenario_id:'ALX-A1'})-[:ARRIVES_AT]->(p:Place) "
                       "RETURN p.lon AS lon, p.lat AS lat")[0]
        parts = GA.geometrie(g, "ALX-A1", a1[0]["legs"]) if a1 else {}
    coords_a1 = []
    for leg in (a1[0]["legs"] if a1 else []):
        for r in parts.get(leg, []):
            c = list(zip(r["lon"], r["lat"]))
            coords_a1.extend(c[1:] if coords_a1 else c)
    return dict(lieux=lieux, l_doc=l_doc, l_opt=l_opt, troncons=troncons, ecart_p4=sol[("P4", "optimum")]["ecart"],
                ecart_p2=sol[("P2", "optimum")]["ecart"],
                a1=coords_a1, pella=pella, sestos=sestos)


def main() -> int:
    d = lire()
    serif = police("Cambria") or police("DejaVu Serif")
    sans = police("Arial") or police("DejaVu Sans")
    fs = font_manager.FontProperties(fname=serif) if serif else None
    fss = font_manager.FontProperties(fname=sans) if sans else None
    o, e, s, n = EMPRISE
    y = lambda lat: FR.merc(np.asarray(lat, float))  # noqa: E731
    img = fond()
    larg_in = 13.0
    fig = plt.figure(figsize=(larg_in, larg_in * img.size[1] / img.size[0]))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(img, extent=(o, e, float(y(s)), float(y(n))), origin="upper", interpolation="lanczos")
    ax.set_xlim(o, e)
    ax.set_ylim(float(y(s)), float(y(n)))
    ax.axis("off")
    halo = [patheffects.withStroke(linewidth=3.2, foreground="white", alpha=0.85)]

    def ligne(xy, **kw):
        if xy:
            lon, lat = zip(*xy)
            ax.plot(lon, y(lat), solid_capstyle="round", **kw)
    # trois catégories de traits, comme sur le tableau de bord : gris commun, bleu large dessous (meilleur ordre là où
    # il diffère), rouge fin dessus (ordre suivi là où il diffère) ; un corridor parcouru dans les deux sens est commun
    kd, ko = {cle_troncon(x) for x in d["l_doc"]}, {cle_troncon(x) for x in d["l_opt"]}
    for leg in d["l_opt"]:
        if cle_troncon(leg) not in kd:
            ligne(d["troncons"].get(leg, []), color=BLEU, lw=4.4, zorder=4)
    for leg in d["l_doc"]:
        if cle_troncon(leg) in ko:
            ligne(d["troncons"].get(leg, []), color=GRIS, lw=2.4, zorder=5)
    for leg in d["l_doc"]:
        if cle_troncon(leg) not in ko:
            ligne(d["troncons"].get(leg, []), color=ROUGE, lw=2.2, zorder=6)
    # tronçon A1 (Pella → Sestos) puis traversée de l'Hellespont vers Ilion : communs aux deux ordres
    ilion = next(r for r in d["lieux"] if r["code"] == "ILI")
    ligne(d["a1"], color=GRIS, lw=2.4, zorder=5)
    ax.plot([d["sestos"]["lon"], ilion["lon"]], y([d["sestos"]["lat"], ilion["lat"]]), color=GRIS, lw=1.6,
            ls=(0, (1, 1.5)), zorder=5)
    # lieux, couleurs du tableau de bord : villes (nuit), bornes imposées (violet), départ et arrivée (vert) ; un seul
    # marqueur par emplacement (Babylone, prise en 331, est aussi l'arrivée de 323 : le dernier rôle l'emporte)
    par_lieu: dict = {}
    for r in d["lieux"]:
        par_lieu[(round(r["lon"], 4), round(r["lat"], 4))] = r
    for r in par_lieu.values():
        _, couleur, taille = ROLES_CAMPAGNE.get(r["role"], ROLES_CAMPAGNE["ville"])
        ax.scatter([r["lon"]], y([r["lat"]]), s=3.6 * taille, marker="o", facecolor=couleur, edgecolor="white",
                   linewidth=1.1, zorder=7)
    ax.scatter([d["pella"]["lon"]], y([d["pella"]["lat"]]), s=36, marker="o", facecolor=NUIT, edgecolor="white",
               linewidth=1.1, zorder=7)
    # le résultat écrit à l'endroit dont il parle (comme sur le tableau de bord), seulement si l'écart compte
    if d["ecart_p4"] is not None and d["ecart_p4"] >= 1:
        haute = [r for r in d["lieux"] if r["code"] in K.PHASES["P4"]["villes"]]
        ouest = min(haute, key=lambda r: r["lon"])
        lat_t = (ouest["lat"] + max(r["lat"] for r in haute)) / 2
        ecart = f"{d['ecart_p4']:.1f}".replace(".", ",")
        ax.text(ouest["lon"] - 0.5, float(y(lat_t)), f"Hindou Kouch franchi\ndeux fois par l'ordre suivi :\n+{ecart} j",
                fontproperties=fss, fontsize=10.5, fontweight="bold", color=ROUGE, ha="right", va="center",
                linespacing=1.05, zorder=9, path_effects=halo)
    if d["ecart_p2"] is not None and d["ecart_p2"] >= 1:      # Levant et Égypte : sous Siwa et Memphis, dans le désert
        eg = [r for r in d["lieux"] if r["code"] in K.PHASES["P2"]["villes"] and r["lat"] < 32]
        ecart = f"{d['ecart_p2']:.1f}".replace(".", ",")
        ax.text(sum(r["lon"] for r in eg) / len(eg), float(y(min(r["lat"] for r in eg) - 1.75)),
                f"Levant et Égypte :\n+{ecart} j pour l'ordre suivi", fontproperties=fss, fontsize=10.5,
                fontweight="bold", color=ROUGE, ha="center", va="center", linespacing=1.05, zorder=9, path_effects=halo)
    # étiquettes encadrées
    boite = dict(boxstyle="round,pad=0.22,rounding_size=0.15", fc="white", ec=NUIT, lw=0.9, alpha=0.96)
    vus = set()
    etiq = [("Pella", d["pella"]["lon"], d["pella"]["lat"], (0.4, 1.0))]
    for r in d["lieux"]:
        if r["code"] in ETIQUETTES and r["code"] not in vus and r["code"] != "BABF":
            vus.add(r["code"])
            etiq.append((NOMS_COURTS.get(r["code"], r["nom"]), r["lon"], r["lat"], ETIQUETTES[r["code"]]))
    hyd = next(r for r in d["lieux"] if r["code"] == "HYD")
    etiq.append(("Hydaspe", hyd["lon"], hyd["lat"], (-3.3, -0.75)))   # à l'ouest : ne cache pas Hyphase
    for nom, lon, lat, (dx, dy) in etiq:
        ax.annotate(nom, xy=(lon, float(y(lat))), xytext=(lon + dx, float(y(lat + dy))), fontproperties=fss, fontsize=8.6,
                    fontweight="bold", color=NUIT, bbox=boite, zorder=9, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", color=NUIT, lw=0.6, shrinkA=0, shrinkB=3))
    for nom, lon, lat in REGIONS:
        ax.text(lon, float(y(lat)), nom, fontproperties=fs, fontsize=10.5, color="#5B4A2E", ha="center", va="center",
                fontstyle="italic", zorder=3, path_effects=halo, alpha=0.9)
    for nom, lon, lat in MERS:
        ax.text(lon, float(y(lat)), nom, fontproperties=fs, fontsize=10, color="#2C5F86", ha="center", va="center",
                fontstyle="italic", zorder=3, linespacing=0.95)
    # flèche du nord et échelle (à 30° N, où 1° de longitude vaut 96,4 km)
    ax.annotate("", xy=(77.4, float(y(43.9))), xytext=(77.4, float(y(42.3))),
                arrowprops=dict(arrowstyle="-|>", color=NUIT, lw=1.6, mutation_scale=16), zorder=9)
    ax.text(77.4, float(y(44.05)), "N", fontproperties=fss, fontsize=11, fontweight="bold", color=NUIT, ha="center",
            va="bottom", zorder=9)
    km_deg = 111.32 * np.cos(np.radians(30))
    x0, yb = 20.0, float(y(23.1))
    for k, (a, b) in enumerate(((0, 250), (250, 500), (500, 1000))):
        ax.add_patch(plt.Rectangle((x0 + a / km_deg, yb), (b - a) / km_deg, 0.28, fc=NUIT if k % 2 == 0 else "white",
                                   ec=NUIT, lw=0.8, zorder=9))
    for v in (0, 500, 1000):
        ax.text(x0 + v / km_deg, yb - 0.25, f"{v:,}".replace(",", " "), fontproperties=fss, fontsize=7.5, color=NUIT,
                ha="center", va="top", zorder=9, path_effects=halo)
    ax.text(x0 + 1000 / km_deg + 0.4, yb + 0.14, "km (à 30° N)", fontproperties=fss, fontsize=7.5, color=NUIT,
            va="center", zorder=9, path_effects=halo)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=LARGEUR_PX / larg_in)
    plt.close(fig)
    print(OUT, Image.open(OUT).size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
