"""Figures de la comparaison des tronçons d'Alexandre (rapport final et poster).

    python tools/figures_alexandre.py           # Neo4j en service ; après tools/build_alexandre.py

Entrées : tracés lus dans Neo4j (GEO_STEP, GeoSegment, par src.graphs.alexandre.geometrie), valeurs calculées lues
dans results/alexandre/synthese.json (sortie de tools/build_alexandre.py). Sorties (PDF et PNG) dans
results/final/figures/ :
- alexandre_troncons : tracé optimal (a) de chaque tronçon, (b) pour A1, lieux documentés, sur fond de relief ;
- alexandre_neige : Hindou Kouch au printemps, durée minimale par mois sous les deux règles de neige ;
- alexandre_pareto : front (durée, jours secs) de Babylone → Suse en novembre, points supportés ou non.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LightSource, LinearSegmentedColormap  # noqa: E402

from src.geonet import relief as R  # noqa: E402
from src.graphs import alexandre as GA  # noqa: E402
from src.graphs.neo4j_client import connect  # noqa: E402
from src.maps.carte_historique import lat_de_merc_deg, merc_deg  # noqa: E402

FIG = ROOT / "results" / "final" / "figures"
SYN = ROOT / "results" / "alexandre" / "synthese.json"
# Palette catégorielle vérifiée (séparation daltonisme ΔE ≥ 16,8 ; contraste ≥ 3:1 sur blanc), la même qu'à l'écran.
BLEU, OCRE, BRIQUE, VIOLET, NUIT, GRIS = "#0B4F9C", "#C28A12", "#973E35", "#7A2E8E", "#142C3D", "#7B8794"
PALETTE = LinearSegmentedColormap.from_list("relief_ro", ["#b3d3bc", "#dee4bd", "#f4dda7", "#deb387", "#b49378", "#faf7ea"])
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
plt.rcParams.update({"font.size": 10, "text.color": NUIT, "axes.labelcolor": NUIT, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlecolor": NUIT,
                     "axes.edgecolor": "#ACB9BD", "xtick.color": NUIT, "ytick.color": NUIT})
# Noms lisibles des lieux (titres Pleiades doubles ou point de région) ; identifiants inchangés dans Neo4j.
NOMS = {"Alexandria/Kapisa": "Alexandrie du Caucase", "Alexandria/Rhambakia": "Ora (Rhambakia)",
        "Gedrosia": "Pura (point de région)", "Pella/Diokletianoupolis": "Pella", "Babylon": "Babylone",
        "Susa": "Suse", "Susa/Seleucia ad Eulaeum": "Suse", "Abdera": "Abdère", "Maroneia": "Maronée"}
ASPECT = 1.55                     # largeur / hauteur de chaque panneau (unités de Mercator) : panneaux de même forme
PANNEAUX = [("A1", "A1 · Pella → Sestos (mars 334)"), ("A2", "A2 · Babylone → Suse (nov. 331)"),
            ("A3P", "A3 · Hindou Kouch (329 et 327)"), ("A4", "A4 · Gédrosie (oct. 325)")]


def enregistrer(fig, nom):
    FIG.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIG / f"{nom}.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _xy(coords):
    a = np.asarray(coords, dtype=float)
    return a[:, 0], np.array([merc_deg(v) for v in a[:, 1]])


def _relief(ax, o, e, s, n):
    """Relief ombré (GMTED2010) et eaux (Natural Earth), reprojetés en ordonnées de Web Mercator."""
    from PIL import Image  # noqa: F401  (dépendance du projet, comme figures_civiles)
    from scipy.ndimage import map_coordinates
    cadre = tuple(f(x * 60) / 60 for f, x in zip((np.floor, np.ceil, np.floor, np.ceil), (o, e, s, n)))
    g = R.grille(*cadre)
    masque = R.masques(cadre)
    rgb = LightSource(azdeg=315, altdeg=44).shade(g["z"], cmap=PALETTE, vmin=0, vmax=4500, dx=1500, dy=1850,
                                                  vert_exag=5, blend_mode="soft")[:, :, :3]
    rgb[~masque["terre"]] = (.67, .82, .88)
    rgb[masque["fleuve"]] = (.37, .64, .77)
    o, e, s, n = cadre
    ordonnees = np.linspace(merc_deg(n), merc_deg(s), int((merc_deg(n) - merc_deg(s)) * 60), endpoint=False)
    j = (n - np.array([lat_de_merc_deg(x - (1 / 120)) for x in ordonnees])) * 60 - .5
    ij = np.broadcast_arrays(j[:, None], np.arange(g["z"].shape[1])[None, :])
    image = np.stack([map_coordinates(c, ij, order=1, mode="nearest") for c in rgb.transpose(2, 0, 1)], axis=-1)
    ax.imshow(image.clip(0, 1), extent=(o, e, merc_deg(s), merc_deg(n)), interpolation="bilinear")
    R.masques.cache_clear()
    R.grille.cache_clear()


def fig_troncons(g, S):
    scen = {r["code"]: r for r in g.run("""
        MATCH (s:GeoScenario)-[:DEPARTS_FROM]->(o:Place), (s)-[:ARRIVES_AT]->(d:Place)
        WHERE s.scenario_id STARTS WITH 'ALX-'
        OPTIONAL MATCH (s)-[v:VIA]->(w:Place) WITH s, o, d, v, w ORDER BY v.order
        RETURN substring(s.scenario_id, 4) AS code, s.network AS reseau, o.title AS o_nom, o.lon AS o_lon,
               o.lat AS o_lat, d.title AS d_nom, d.lon AS d_lon, d.lat AS d_lat,
               [x IN collect({nom: v.name, lon: w.lon, lat: w.lat}) WHERE x.nom IS NOT NULL] AS etapes""")}
    sols = {(r["code"], r["kind"]): r["legs"] for r in g.run("""
        MATCH (s:GeoScenario)-[:HAS_SOLUTION]->(x:GeoSolution) WHERE s.scenario_id STARTS WITH 'ALX-'
          AND x.kind IN ['a', 'b'] AND x.month = s.month AND x.pace = 30.0
        RETURN substring(s.scenario_id, 4) AS code, x.kind AS kind, x.legs AS legs""")}
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.4))
    for ax, (code, titre) in zip(axes.flat, PANNEAUX):
        t = scen[code]
        tr = {}
        for kind in ("a", "b"):
            legs = sols.get((code, kind))
            if legs:
                parts = GA.geometrie(g, t["reseau"], legs)
                xy = []
                for k in legs:
                    for r in parts[k]:
                        c = list(zip(r["lon"], r["lat"]))
                        xy.extend(c[1:] if xy else c)
                tr[kind] = xy
        lieux = [(t["o_nom"], t["o_lon"], t["o_lat"])] + [(e["nom"], e["lon"], e["lat"]) for e in t["etapes"]] + \
                [(t["d_nom"], t["d_lon"], t["d_lat"])]
        lon = [p[0] for p in tr["a"]] + [p[1] for p in lieux]
        lat = [p[1] for p in tr["a"]] + [p[2] for p in lieux]
        cx, cy = (min(lon) + max(lon)) / 2, (merc_deg(min(lat)) + merc_deg(max(lat))) / 2
        w = max(np.ptp(lon) * 1.3, 1.6)
        h = max(merc_deg(max(lat)) - merc_deg(min(lat)), 0.5) * 1.35
        w, h = max(w, h * ASPECT), max(h, w / ASPECT)          # même rapport largeur / hauteur pour tous les panneaux
        o, e = cx - w / 2, cx + w / 2
        s, n = lat_de_merc_deg(cy - h / 2), lat_de_merc_deg(cy + h / 2)
        _relief(ax, o, e, s, n)
        a = S[code]["a"]
        x, y = _xy(tr["a"])
        ax.plot(x, y, color=BLEU, lw=3.2, label=f"(a) optimum : {a['T']} j, {a['km']:.0f} km", zorder=3)
        if "b" in tr:
            b = S[code]["b"]
            x, y = _xy(tr["b"])
            ax.plot(x, y, color=OCRE, lw=1.6, ls="--", label=f"(b) par les étapes : {b['T']} j, {b['km']:.0f} km",
                    zorder=4)
        px, py = np.array([p[1] for p in lieux]), np.array([merc_deg(p[2]) for p in lieux])
        ax.scatter(px, py, color=BRIQUE, edgecolor="white", s=46, zorder=5,
                   label=f"(c) lieux documentés : {S[code]['jours_documentes']} j rapportés")
        for nom, lo, la in lieux:
            ax.annotate(NOMS.get(nom, nom), (lo, merc_deg(la)), xytext=(4, 5), textcoords="offset points", size=8,
                        weight="bold", bbox=dict(boxstyle="round,pad=.12", fc="#fffdf4", ec="none", alpha=.85))
        if code == "A3P":
            e3 = S["A3E"]
            ax.plot([], [], " ", label=f"327, sens inverse : {e3['jours_documentes']} j rapportés, {e3['a']['T']} j "
                                       f"optimum (juin)")
        ax.set_xlim(o, e)
        ax.set_ylim(merc_deg(s), merc_deg(n))
        ax.set_aspect("equal")
        ax.set_title(titre, loc="left", fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.legend(loc="lower left", fontsize=7.5, framealpha=.94)
    fig.suptitle("Trajet le plus rapide selon le modèle (30 km/j, mois documenté) et lieux nommés par les sources",
                 x=.02, ha="left", fontsize=12, weight="bold", color=NUIT)
    fig.text(.02, .005, "Tracés calculés (simulations du modèle), pas des routes attestées. Relief GMTED2010 ; eaux "
                        "Natural Earth. A4 : l'arrivée est un point de région (Pura non localisée).", size=8, color=GRIS)
    fig.tight_layout(rect=(0, .02, 1, .97))
    enregistrer(fig, "alexandre_troncons")


def fig_neige(S):
    s = S["A3P"]
    m = list(range(1, 13))
    ralenti = [s["mois_par_mois"][str(k)]["a"] for k in m]                    # clés JSON : chaînes
    strict = [(s["mois_par_mois_strict"][str(k)] or {}).get("T") for k in m]
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.axhspan(s["jours_documentes"], s.get("jours_variante") or s["jours_documentes"], color=BRIQUE, alpha=.18, lw=0)
    ax.axhline(s["jours_documentes"], color=BRIQUE, lw=1.6, ls="--")
    ax.annotate(f"durée rapportée (Diodore, Quinte-Curce) : {s['jours_documentes']}–{s.get('jours_variante')} j",
                (12, s.get("jours_variante") or s["jours_documentes"]), xytext=(0, 5), textcoords="offset points",
                ha="right", color=BRIQUE, size=9)
    ax.plot(m, ralenti, color=BLEU, lw=2, marker="o", ms=6, label="la neige ralentit (règle retenue)")
    xs = [k for k, v in zip(m, strict) if v is not None]
    ax.plot(xs, [v for v in strict if v is not None], color=VIOLET, lw=2, marker="s", ms=6,
            label="fermeture stricte des cols enneigés (≥ 2 200 m)")
    for k, v in zip(m, strict):
        if v is None:
            ax.annotate("aucun\ntrajet", (k, 2), ha="center", size=7.5, color=VIOLET)
    k = s["mois"]
    ax.annotate(f"avril : {strict[k - 1]} j", (k, strict[k - 1]), xytext=(8, 4), textcoords="offset points",
                color=VIOLET, size=9, weight="bold")
    ax.annotate(f"avril : {ralenti[k - 1]} j", (k, ralenti[k - 1]), xytext=(-12, 9), textcoords="offset points",
                ha="right", color=BLEU, size=9, weight="bold")
    ax.set_xticks(m, MOIS)
    ax.set_ylim(0, max(v for v in strict + ralenti if v) * 1.12)
    ax.set_ylabel("durée minimale (jours)")
    ax.set_xlabel("mois de départ (Alexandrie du Caucase → Drapsaka, 30 km/j)")
    ax.grid(axis="y", color="#E6E9ED")
    ax.legend(loc="center right", fontsize=8.5, framealpha=.95)
    ax.set_title("Hindou Kouch : la fermeture stricte des cols contredit la traversée de 329", loc="left", fontsize=11)
    enregistrer(fig, "alexandre_neige")


def fig_pareto(S):
    s = S["A2"]
    P = s["front_a_points"]
    T = np.array([p["T"] for p in P])
    E = np.array([p["E_jours"] for p in P])
    sup = np.array([p["supporte"] for p in P])
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    h = np.flatnonzero(sup)
    ax.plot(T[h], E[h], color=GRIS, lw=1.2, ls=":", label="enveloppe convexe : seuls points qu'une somme pondérée "
                                                          "peut atteindre")
    ax.scatter(T[sup], E[sup], s=70, color=BLEU, zorder=4, label=f"supportés ({int(sup.sum())})")
    ax.scatter(T[~sup], E[~sup], s=70, facecolor="white", edgecolor=VIOLET, lw=2, zorder=4,
               label=f"non supportés ({int((~sup).sum())}) : aucune pondération ne les trouve")
    cap = 0.5
    ok = [p for p in P if p["E_jours"] <= cap]
    ch = min(ok, key=lambda p: p["T"])
    ax.axhline(cap, color=BRIQUE, lw=1.2, ls="--")
    ax.annotate(f"plafond ε = {cap:g}".replace(".", ",") + f" j sec : {ch['T']} j, {ch['km']:.0f} km (attente {ch['attente']} j)",
                (ch["T"], cap), xytext=(-250, 14), textcoords="offset points", color=BRIQUE, size=8.5,
                arrowprops=dict(arrowstyle="->", color=BRIQUE, lw=1))
    f0 = P[0]
    ax.annotate(f"le plus rapide : {f0['T']} j, {f0['E_jours']:.1f}".replace(".", ",") + " j secs", (f0["T"], f0["E_jours"]),
                xytext=(12, -18), textcoords="offset points", size=8.5, color=BLEU)
    ax.set_xlabel("durée (jours, attente comprise)")
    ax.set_ylabel("jours de marche en mois sec")
    ax.set_ylim(0, max(E) * 1.15)
    ax.grid(color="#E6E9ED")
    ax.legend(loc="upper right", fontsize=8, framealpha=.95)
    ax.set_title(f"Babylone → Suse, départ en novembre : front de Pareto exact ({len(P)} compromis)", loc="left",
                 fontsize=11)
    enregistrer(fig, "alexandre_pareto")


def main() -> int:
    S = json.loads(SYN.read_text(encoding="utf-8"))["synthese"]
    fig_neige(S)
    fig_pareto(S)
    with connect() as g:
        fig_troncons(g, S)
    print("figures écrites dans", FIG.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
