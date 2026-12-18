"""Figures haute résolution de la cartographie pour le poster (PNG 300 dpi, SVG et PDF vectoriels).

    python tools/export_carto_figures.py          # Neo4j requis pour l'avant/après (modification puis restauration)

Sorties : results/final/figures/cartographie/. Mêmes données que la page 18 : couches préparées
(tools/build_cartographie.py), données historiques lues dans Neo4j (ou l'instantané), trajectoires calculées par les
solveurs (src/maps/carto.trajectoires). Aucune illustration générée : chaque élément vient d'un fichier ou d'un calcul.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.logistics import networks as nw  # noqa: E402
from src.maps import carto  # noqa: E402

OUT = ROOT / "results" / "final" / "figures" / "cartographie"
NUIT, OR, SUITE = "#142C3D", "#B39457", "#4C6E8C"
DUREE, DEFICIT, PARETO, NONSEL, FERME = "#C62828", "#2E7D32", "#EF8A17", "#B5B5B5", "#7A1212"
ZONES = {"Z-T": ("#E9DFC7", "zone fictive tempérée"), "Z-F": ("#CFE0EE", "zone fictive froide"),
         "Z-C": ("#F3D2B5", "zone fictive chaude")}
EXT = (22, 78, 22, 44)
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})


def sauver(fig, nom) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for ext, kw in (("png", dict(dpi=300)), ("svg", {}), ("pdf", {})):
        p = OUT / f"{nom}.{ext}"
        fig.savefig(p, bbox_inches="tight", **kw)
        out.append(str(p.relative_to(ROOT)).replace("\\", "/"))
    plt.close(fig)
    return out


def fond(ax, G, hydro=False, empire=True):
    ax.set_facecolor("#DCE7EE")
    G["land"].plot(ax=ax, color="#EFE8D8", linewidth=0)
    if empire:
        e = G["empires"][G["empires"].couche == "empire_alexandre"]
        e.plot(ax=ax, color=OR, alpha=0.12, linewidth=0)
        e.boundary.plot(ax=ax, color=OR, linewidth=0.5, alpha=0.7)
    if hydro:
        G["awmc_eau"].plot(ax=ax, color="#5C96C8", alpha=0.55, linewidth=0)
        G["lakes"].plot(ax=ax, color="#5C96C8", alpha=0.55, linewidth=0)
        G["rivers"].plot(ax=ax, color="#4A88BF", linewidth=0.7)
    ax.set_xlim(EXT[0], EXT[1])
    ax.set_ylim(EXT[2], EXT[3])
    ax.set_aspect(1 / math.cos(math.radians(33)))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")


def trajets(ax, h, labels=True):
    for r in h["itineraires"]:
        ax.plot([r["lon_de"], r["lon_vers"]], [r["lat_de"], r["lat_vers"]], color=NUIT, lw=1.8, ls=(0, (4, 2.5)), zorder=4)
    for s in h["segments"]:
        if s["lat_de"] is not None and s["lat_vers"] is not None:
            ax.plot([s["lon_de"], s["lon_vers"]], [s["lat_de"], s["lat_vers"]], color=SUITE, lw=1.0, ls=(0, (1, 2)), zorder=3)
    ev = [e for e in h["evenements"] if e["lat"] is not None]
    inc = [e for e in ev if carto.etendu(e["types_lieu"])]
    ax.scatter([e["lon"] for e in inc], [e["lat"] for e in inc], s=260, color=OR, alpha=0.28, zorder=4, lw=0)
    ax.scatter([e["lon"] for e in ev], [e["lat"] for e in ev], s=[18 + 6 * math.sqrt(e["n_observations"]) for e in ev],
               color=NUIT, edgecolor="white", lw=0.6, zorder=6)
    if labels:
        # un seul libellé par lieu (Babylone : 331 et 323) ; décalages alternés pour les lieux voisins
        par_lieu = {}
        for e in sorted(ev, key=lambda e: -e["annee"]):
            par_lieu.setdefault(e["place_id"], []).append(e)
        poses = []
        for groupe in par_lieu.values():
            e = groupe[0]
            txt = " ; ".join(f"{x['libelle']} ({x['annee']})" for x in groupe)
            voisins = sum(1 for (x, y) in poses if abs(x - e["lon"]) < 4.5 and abs(y - e["lat"]) < 1.2)
            dx, dy, ha = [(3, 3, "left"), (3, -9, "left"), (-3, 3, "right"), (-3, -9, "right")][voisins % 4]
            ax.annotate(txt, (e["lon"], e["lat"]), xytext=(dx, dy), textcoords="offset points", ha=ha,
                        fontsize=5.2, color=NUIT, zorder=7)
            poses.append((e["lon"], e["lat"]))


def legende_hist(ax, extra=()):
    h = [Line2D([], [], color=NUIT, lw=1.8, ls=(0, (4, 2.5)), label="itinéraires décrits (droites schématiques)"),
         Line2D([], [], color=SUITE, lw=1.0, ls=(0, (1, 2)), label="succession des épisodes (schématique)"),
         Line2D([], [], marker="o", color="w", markerfacecolor=NUIT, markersize=6, label="épisode daté (taille ∝ observations)"),
         Line2D([], [], marker="o", color="w", markerfacecolor=OR, alpha=0.5, markersize=10, label="localisation incertaine (entité étendue)")]
    ax.legend(handles=h + list(extra), loc="lower left", fontsize=6.3, frameon=True, framealpha=0.9)


def cartes_historiques(h, G) -> dict:
    out = {}
    fig, ax = plt.subplots(figsize=(11, 5.4))
    fond(ax, G)
    trajets(ax, h)
    legende_hist(ax)
    ax.set_title("Déplacements documentés d'Alexandre (334–323 av. J.-C.) — 24 épisodes localisés (Pleiades), "
                 "5 itinéraires décrits par les sources", fontsize=9.5, color=NUIT)
    ax.text(0.995, 0.01, "Segments : droites schématiques entre lieux attestés, jamais un tracé reconstitué. "
            "Rocher sogdien non localisé : absent.", transform=ax.transAxes, ha="right", fontsize=6, color="#555")
    out["carte_historique_complete"] = sauver(fig, "carte_historique_complete")

    fig, ax = plt.subplots(figsize=(11, 5.4))
    fond(ax, G)
    trajets(ax, h, labels=False)
    z = h["zones_climat"]
    sc = ax.scatter([x["lon"] for x in z], [x["lat"] for x in z], c=[x["tmax"][6] for x in z], cmap="RdYlBu_r",
                    vmin=-5, vmax=45, s=46, edgecolor="#333", lw=0.4, zorder=8)
    hot = [x for x in z if x["tmax"][6] >= 35]
    ax.scatter([x["lon"] for x in hot], [x["lat"] for x in hot], s=170, facecolor="none", edgecolor=DUREE, lw=1.2, zorder=9)
    cb = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.01)
    cb.set_label("Tmax moyenne de juillet (°C), NASA POWER 2001–2025")
    legende_hist(ax, [Line2D([], [], marker="o", color="w", markeredgecolor=DUREE, markerfacecolor="none", markersize=9,
                             label=f"alerte chaleur en juillet (≥ 35 °C) : {len(hot)} points")])
    ax.set_title("Climat MODERNE le long de la campagne (juillet) — approximation déclarée, pas le climat antique",
                 fontsize=9.5, color=NUIT)
    out["carte_historique_climat"] = sauver(fig, "carte_historique_climat")

    fig, ax = plt.subplots(figsize=(11, 5.4))
    fond(ax, G, hydro=True)
    trajets(ax, h, labels=False)
    for r in {x["de_id"]: x for x in h["itineraires"]}.values():
        ax.scatter([r["lon_de"]], [r["lat_de"]], s=14, color="white", edgecolor=NUIT, zorder=8)
    legende_hist(ax, [Line2D([], [], color="#4A88BF", lw=1, label="cours d'eau (Natural Earth 10 m, moderne)"),
                      Line2D([], [], marker="s", color="w", markerfacecolor="#5C96C8", markersize=8,
                             label="eaux intérieures AWMC (Barrington Atlas)")])
    ax.set_title("Hydrographie le long de la campagne — indication géographique, jamais une preuve d'eau disponible",
                 fontsize=9.5, color=NUIT)
    out["carte_historique_hydrographie"] = sauver(fig, "carte_historique_hydrographie")
    return out


def reseau(ax, d, t, pareto=None, afficher=("duree", "deficit", "pareto"), titre=""):
    pos = {x["node_id"]: (x["x"], x["y"]) for x in d["noeuds"]}
    for x in d["noeuds"]:
        ax.scatter(*pos[x["node_id"]], s=900, marker="s", color=ZONES[x["zone_id"]][0], zorder=1, lw=0)
    fermes = set(t.get("fermes", []))
    for a in d["arcs"]:
        (x0, y0), (x1, y1) = pos[a["de"]], pos[a["vers"]]
        f = a["leg_id"] in fermes
        ax.plot([x0, x1], [y0, y1], color=FERME if f else NONSEL, lw=1.8 if f else 1.2, ls=":" if f else "-", zorder=2)
    arcs = {a["leg_id"]: a for a in d["arcs"]}
    sols = []
    if "deficit" in afficher and t["deficit_min"].get("faisable"):
        sols.append((t["deficit_min"], DEFICIT, 7, "-"))
    if "duree" in afficher and t["duree_min"].get("faisable"):
        sols.append((t["duree_min"], DUREE, 3.2, "-"))
    if "pareto" in afficher and pareto is not None and t["front"]:
        sols.append((t["front"][pareto], PARETO, 2.2, "--"))
    for s, col, w, ls in sols:
        for leg in s["arcs"]:
            a = arcs[leg]
            ax.plot([pos[a["de"]][0], pos[a["vers"]][0]], [pos[a["de"]][1], pos[a["vers"]][1]], color=col, lw=w, ls=ls, zorder=3)
    for x in d["noeuds"]:
        od = x["node_id"] in (d["origine"], d["destination"])
        ax.scatter(*pos[x["node_id"]], s=260 if od else 170, marker="*" if od else "o", color=NUIT if od else "#55636F",
                   edgecolor="white", zorder=4)
        ax.annotate(x["node_id"], pos[x["node_id"]], ha="center", va="center", color="white", fontsize=6, zorder=5)
    ax.set_title(titre, fontsize=8.5, color=NUIT)
    ax.set_aspect("equal")
    ax.axis("off")


def legende_reseau(fig, fermes=True):
    h = [Line2D([], [], color=DUREE, lw=3, label="durée minimale"), Line2D([], [], color=DEFICIT, lw=6, label="déficit en eau minimal"),
         Line2D([], [], color=PARETO, lw=2, ls="--", label="point choisi du front"), Line2D([], [], color=NONSEL, lw=1.2, label="arc non sélectionné")]
    if fermes:
        h.append(Line2D([], [], color=FERME, lw=1.8, ls=":", label="arc fermé (contrainte lue dans Neo4j)"))
    h += [Line2D([], [], marker="s", color="w", markerfacecolor=c, markersize=10, label=l) for c, l in ZONES.values()]
    fig.legend(handles=h, loc="lower center", ncol=4, fontsize=6.5, frameon=False)


def figures_abstraites(drv) -> dict:
    out = {}
    d = nw.lire_neo4j(drv, "NET-SAISON")[0] if drv else nw.lire_fichier("NET-SAISON")
    t1, t7 = carto.trajectoires(d, dict(mois=1)), carto.trajectoires(d, dict(mois=7))
    fig, ax = plt.subplots(1, 2, figsize=(9, 4))
    reseau(ax[0], d, t1, titre=f"Scénario 1 : départ en janvier — durée min. jour {t1['duree_min']['arrivee']}, "
                               f"déficit min. jour {t1['deficit_min']['arrivee']} (après attente de la réouverture)")
    reseau(ax[1], d, t7, titre=f"Scénario 2 : départ en juillet — jour {t7['duree_min']['arrivee']}, "
                               f"{t7['duree_min']['deficit']} j sans eau")
    legende_reseau(fig)
    fig.suptitle("NET-SAISON (réseau abstrait, aucun lieu réel) : trajectoires calculées par les solveurs", fontsize=10, color=NUIT)
    fig.subplots_adjust(bottom=0.2)
    out["trajectoires_reseau_abstrait"] = sauver(fig, "trajectoires_reseau_abstrait")

    d = nw.lire_neo4j(drv, "NET-PARETO")[0] if drv else nw.lire_fichier("NET-PARETO")
    t = carto.trajectoires(d, dict(mois=int(d["mois"])))
    fr = t["front"]
    fig = plt.figure(figsize=(10, 3.8))
    for i, s in enumerate(fr):
        ax = fig.add_subplot(1, len(fr) + 1, i + 1)
        reseau(ax, d, t, pareto=i, afficher=("pareto",), titre=f"point {i + 1} : jour {s['arrivee']}, {s['deficit']} j sans eau")
    ax = fig.add_subplot(1, len(fr) + 1, len(fr) + 1)
    ax.plot([s["arrivee"] for s in fr], [s["deficit"] for s in fr], color=NONSEL, ls=":", marker="o", ms=7, mfc=PARETO, mec=PARETO)
    ax.scatter([t["duree_min"]["arrivee"]], [t["duree_min"]["deficit"]], s=160, facecolor="none", edgecolor=DUREE, lw=2, zorder=5, label="durée minimale")
    ax.scatter([t["deficit_min"]["arrivee"]], [t["deficit_min"]["deficit"]], s=160, facecolor="none", edgecolor=DEFICIT, lw=2, zorder=5, label="déficit minimal")
    ax.set(xlabel="arrivée (jour)", ylabel="jours sans eau", title="front exact (ε-contrainte)")
    ax.legend(fontsize=6.5, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("NET-PARETO : chaque solution efficace et sa place sur le front de Pareto", fontsize=10, color=NUIT)
    fig.tight_layout()
    out["front_pareto_solutions"] = sauver(fig, "front_pareto_solutions")

    if drv is not None:
        from src.logistics import coupling as cp
        avant_d = nw.lire_neo4j(drv, "NET-DYN")
        avant = carto.trajectoires(avant_d[0], dict(mois=1))
        try:
            cp.appliquer_modification(drv)
            apres_d = nw.lire_neo4j(drv, "NET-DYN")
            apres = carto.trajectoires(apres_d[0], dict(mois=1))
        finally:
            cp.restaurer(drv)
        fig, ax = plt.subplots(1, 2, figsize=(8, 3.6))
        reseau(ax[0], avant_d[0], avant, afficher=("duree",),
               titre=f"avant (version {avant_d[1].get('version')}) : jour {avant['duree_min']['arrivee']}, {' → '.join(avant['duree_min']['arcs'])}")
        t_ap = dict(apres, fermes=sorted(carto.arcs_fermes(apres_d[0], 1)))
        reseau(ax[1], apres_d[0], t_ap, afficher=("duree",),
               titre=f"après fermeture de d1 dans Neo4j (version {apres_d[1].get('version')}) : jour {apres['duree_min']['arrivee']}, "
                     f"{' → '.join(apres['duree_min']['arcs'])}")
        legende_reseau(fig)
        fig.suptitle("Mise à jour dynamique : la contrainte écrite dans Neo4j est relue par Cypher et change la solution "
                     "(état restauré ensuite)", fontsize=9.5, color=NUIT)
        fig.subplots_adjust(bottom=0.24)
        out["avant_apres_neo4j"] = sauver(fig, "avant_apres_neo4j")
    return out


def main() -> int:
    G = {k: gpd.read_file(carto.CARTO / f"{k}.geojson") for k in ("land", "lakes", "rivers", "awmc_eau", "empires")}
    drv_ctx = None
    try:
        from src.graphs.neo4j_client import connect
        drv_ctx = connect()
        g = drv_ctx.__enter__()
        drv = g.driver
        h = carto.lire_historique(drv)
    except Exception as err:  # noqa: BLE001
        print("Neo4j indisponible : instantané utilisé, pas d'avant/après :", type(err).__name__)
        drv, h = None, carto.lire_instantane()
    try:
        out = cartes_historiques(h, G)
        out.update(figures_abstraites(drv))
    finally:
        if drv_ctx is not None and drv is not None:
            drv_ctx.__exit__(None, None, None)
    (OUT / "figures_cartographie.json").write_text(json.dumps(dict(source_historique=h["meta"]["source"], fichiers=out),
                                                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
