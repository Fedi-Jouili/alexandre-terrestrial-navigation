"""Figures haute résolution de la page Cartographie révisée, pour le poster (PNG 300 dpi, SVG et PDF).

    python tools/build_fond_carte.py          # fond de relief et toponymes (une fois)
    python tools/export_carte_poster.py       # Neo4j lu s'il répond (sinon instantané des mêmes requêtes, déclaré)

Sorties (ajoutées, rien n'est écrasé) : results/final/figures/cartographie/
- carte_historique_relief.*      : relief ombré, épisodes numérotés et colorés par période, ordre chronologique et
                                    itinéraires décrits avec leur sens, incertitudes, régions antiques, chronologie ;
- carte_relief_hydrographie.*    : teintes hypsométriques, fleuves et lacs (Natural Earth), eaux intérieures (AWMC) ;
- solutions_abstraites_19_reseaux.* : solutions calculées par les solveurs sur les 19 réseaux abstraits (référence,
                                    sans contraintes, configuration A rejouée, front de Pareto) ;
- figures_carte_poster.json      : provenance et valeurs des figures.
Mêmes données et mêmes fonctions que le tableau de bord (src/maps/carte_historique.py, carto.trajectoires) : aucune
illustration générée, aucune coordonnée créée ; les solutions abstraites ne sont jamais projetées sur la carte.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.logistics import networks as nw  # noqa: E402
from src.maps import carte_historique as CH, carto  # noqa: E402

OUT = ROOT / "results" / "final" / "figures" / "cartographie"
PER = ("#1A237E", "#6A1B9A", "#C2185B", "#E65100", "#8D6E00")          # mêmes couleurs que le tableau de bord
ENCRE, ENCRE_DET, ETAPE, ETAPE_ECH, HALO = "#2B2520", "#7A6650", "#37474F", "#90A4AE", (0.70, 0.58, 0.34, 0.40)
DUREE, DEFICIT, PARETO, FERME, GRIS = "#C62828", "#2E7D32", "#EF8A17", "#7A1212", "#78909C"
TOPO = {"région antique": ("#7B3F00", 10.5, "italic", "bold"), "mer": ("#2E5E85", 10, "italic", "normal"),
        "fleuve": ("#2F6FA8", 8, "italic", "normal"), "relief": ("#5E4E3A", 8, "normal", "bold"),
        "désert": ("#8A6D3B", 8, "italic", "normal")}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "none"})
Y = CH.merc_deg


def sauver(fig, nom: str) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for ext, kw in (("png", dict(dpi=300)), ("svg", {}), ("pdf", {})):
        p = OUT / f"{nom}.{ext}"
        fig.savefig(p, bbox_inches="tight", facecolor="white", **kw)
        out.append(str(p.relative_to(ROOT)).replace("\\", "/"))
    plt.close(fig)
    return out


def historique() -> tuple[dict, str]:
    try:
        from src.graphs.neo4j_client import connect
        with connect() as g:
            return carto.lire_historique(g.driver), "Neo4j (5 requêtes Cypher de l'espace historique)"
    except Exception as e:  # noqa: BLE001 — base arrêtée : instantané daté, déclaré dans la figure
        h = carto.lire_instantane()
        return h, f"instantané du {h['meta']['date']} (Neo4j indisponible : {type(e).__name__})"


def fond(ax, nom: str):
    meta = json.loads((CH.FOND / "fond_meta.json").read_text(encoding="utf-8"))
    e = meta["emprise"]
    img = Image.open(CH.FOND / f"{nom}_impression.jpg")
    ax.imshow(img, extent=[e["ouest"], e["est"], Y(e["sud"]), Y(e["nord"])], origin="upper", zorder=0,
              interpolation="lanczos")


def geojson_lignes(ax, gj, **kw):
    for f in gj["features"]:
        g = f["geometry"]
        parts = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]] if g["type"] == "LineString" else []
        for p in parts:
            ax.plot([c[0] for c in p], [Y(c[1]) for c in p], **kw)


def geojson_surfaces(ax, gj, **kw):
    from matplotlib.patches import Polygon
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]] if g["type"] == "Polygon" else []
        for poly in polys:
            ax.add_patch(Polygon([(c[0], Y(c[1])) for c in poly[0]], closed=True, **kw))


def tracer_ligne(ax, coords, couleur, lw, motif, z, fleches=True, taille=0.55):
    ax.plot([c[0] for c in coords], [Y(c[1]) for c in coords], color=couleur, lw=lw, ls=motif, zorder=z,
            solid_capstyle="round", dash_capstyle="round")
    if fleches:
        for v in CH.chevrons(coords, taille=taille):
            ax.plot([p[0] for p in v], [Y(p[1]) for p in v], color=couleur, lw=lw, zorder=z + 0.1, solid_capstyle="round")


def placer_etiquettes(fig, ax, candidats, obstacles_px):
    """Placement glouton : une étiquette qui chevauche une étiquette déjà placée ou un marqueur est écartée."""
    r = fig.canvas.get_renderer()
    places = list(obstacles_px)
    gardees = []
    for x, y, texte, (col, taille, style, poids) in candidats:
        t = ax.text(x, y, texte, color=col, fontsize=taille, fontstyle=style, fontweight=poids, ha="center", va="center",
                    zorder=6, clip_on=True)
        bb = t.get_window_extent(r).expanded(1.06, 1.25)
        axbb = ax.get_window_extent(r)
        dedans = axbb.x0 <= bb.x0 and bb.x1 <= axbb.x1 and axbb.y0 <= bb.y0 and bb.y1 <= axbb.y1
        if not dedans or any(bb.overlaps(o) for o in places):
            t.remove()
        else:
            places.append(bb)
            gardees.append(texte)
    return gardees


def cadre(points, rapport):
    """Cadre du poster : même règle que la page (CH.cadrage), au rapport hauteur / largeur de la figure."""
    cad = CH.cadrage(points, a_min=rapport, a_max=rapport, marge=0.05)
    b = cad["bounds"]
    larg = b["east"] - b["west"]
    cy = Y(cad["center"]["lat"])
    return b["west"], b["east"], cy - larg * rapport / 2, cy + larg * rapport / 2


def carte(h: dict, src: str, style: str) -> dict:
    """style : « ombre » (carte historique) ou « couleur » (relief et hydrographie)."""
    num = CH.numeros(h)
    ev = sorted([e for e in h["evenements"] if e["lat"] is not None], key=lambda e: -num[e["event_id"]])
    chaines = CH.chaines_itineraires(h)
    pts = [(e["lon"], e["lat"]) for e in ev] + [c for ch in chaines for c in ch["coords"]]
    largeur_carte, hauteur = 12.6, 6.9
    fig = plt.figure(figsize=(17.0 if style == "ombre" else largeur_carte + 0.4, hauteur + 1.75))
    ax = fig.add_axes([0.005, 0.135, largeur_carte / fig.get_figwidth(), hauteur / fig.get_figheight()])
    x0, x1, y0, y1 = cadre(pts, hauteur / largeur_carte)
    fond(ax, "relief_ombre" if style == "ombre" else "relief_couleur")
    G = {k: carto.couche(k) for k in ("rivers", "lakes", "awmc_eau")}
    if style == "couleur":
        geojson_surfaces(ax, G["awmc_eau"], facecolor=(0.36, 0.59, 0.78, 0.55), edgecolor="none", zorder=1)
        geojson_surfaces(ax, G["lakes"], facecolor=(0.36, 0.59, 0.78, 0.75), edgecolor="none", zorder=1)
        geojson_lignes(ax, G["rivers"], color="#1F5F99", lw=1.0, zorder=1.2)
    else:
        geojson_lignes(ax, G["rivers"], color="#4E8CC2", lw=0.7, alpha=0.85, zorder=1.2)
    # itinéraires décrits (droites schématiques, sens de la base) puis ordre chronologique (pointillés par période)
    for c in chaines:
        tracer_ligne(ax, c["coords"], ENCRE if c["alexandre"] else ENCRE_DET, 2.2 if c["alexandre"] else 1.8,
                     (0, (5, 2.5)) if c["alexandre"] else (0, (3, 2.2)), 3)
    vis = {e["event_id"] for e in ev}
    if style == "ombre":
        for c in CH.chaines_succession(h, vis, num):
            tracer_ligne(ax, c["coords"], PER[c["periode"]], 1.4, (0, (1.2, 2.2)), 2.6, taille=0.42)
    # étapes des itinéraires (lieux non porteurs d'épisode)
    lieux_ep = {e["place_id"] for e in ev}
    stops = {}
    for r in h["itineraires"]:
        for cote in ("de", "vers"):
            stops[r[f"{cote}_id"]] = (r[f"lon_{cote}"], r[f"lat_{cote}"], r[f"precision_{cote}"])
    for pid, (x, y, prec) in stops.items():
        if pid not in lieux_ep:
            ax.scatter([x], [Y(y)], s=34, color=ETAPE_ECH if (str(pid).startswith("echantillon:") or prec != "precise")
                       else ETAPE, edgecolors="white", linewidths=1.0, zorder=4)
    # incertitudes, puis épisodes numérotés
    for e in ev:
        if CH.incertitude(e, carto.etendu(e["types_lieu"]))[0] != "précise":
            ax.scatter([e["lon"]], [Y(e["lat"])], s=520, color=HALO, edgecolors="none", zorder=4.5)
    lab = dict(zip([e["event_id"] for e in ev], CH.etiquettes_numeros(ev, num)))
    groupe = {(round(e["lat"], 4), round(e["lon"], 4)): lab[e["event_id"]] for e in ev if lab[e["event_id"]]}
    obstacles = []
    fig.canvas.draw()
    for e in ev:
        t = lab[e["event_id"]]
        k = (round(e["lat"], 4), round(e["lon"], 4))
        taille = (8.5 + 2.6 * len(groupe[k])) if t == "" else 12.5
        ax.scatter([e["lon"]], [Y(e["lat"])], s=taille ** 2, color=PER[CH.periode(e["annee"])], edgecolors="white",
                   linewidths=1.3, zorder=5)
        if t:
            ax.text(e["lon"], Y(e["lat"]), t, color="white", fontsize=7.2 if len(t) <= 2 else 6.6, fontweight="bold",
                    ha="center", va="center", zorder=5.5)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    fig.canvas.draw()
    from matplotlib.transforms import Bbox
    for x, y in [(e["lon"], e["lat"]) for e in ev] + [(v[0], v[1]) for v in stops.values()]:
        px, py = ax.transData.transform((x, Y(y)))       # emprise des marqueurs (après fixation du cadre)
        obstacles.append(Bbox([[px - 13, py - 13], [px + 13, py + 13]]))
    ax.set_xticks([])
    ax.set_yticks([])
    for s_ in ax.spines.values():
        s_.set_edgecolor("#B39457")
        s_.set_linewidth(1.2)
    fig.canvas.draw()
    priorite = ["région antique", "mer", "fleuve", "relief", "désert"]
    topo = sorted(CH.toponymes(), key=lambda t: (priorite.index(t["type"]), t.get("rang", 0)))
    gardees = placer_etiquettes(fig, ax, [(t["lon"], Y(t["lat"]), t["nom"].upper() if t["type"] == "région antique"
                                           else t["nom"], TOPO[t["type"]]) for t in topo], obstacles)
    titre = ("Campagne d'Alexandre (334–323 av. J.-C.) : épisodes datés, ordre chronologique et itinéraires décrits"
             if style == "ombre" else "Relief et hydrographie de l'espace de la campagne (géographie physique actuelle)")
    fig.text(0.006, 0.992, titre, fontsize=13.5, fontweight="bold", color="#142C3D", va="top")
    # légende
    hd = [Line2D([], [], marker="o", ls="", ms=9, mfc=c, mec="white", label=CH.PERIODES[i][0]) for i, c in enumerate(PER)]
    if style == "ombre":
        hd += [Line2D([], [], color=PER[1], lw=1.4, ls=(0, (1.2, 2.2)), label="ordre chronologique (lien schématique)")]
    hd += [Line2D([], [], color=ENCRE, lw=2.2, ls=(0, (5, 2.5)), label="itinéraire décrit : armée d'Alexandre"),
           Line2D([], [], color=ENCRE_DET, lw=1.8, ls=(0, (3, 2.2)), label="itinéraire décrit : corps détaché"),
           Line2D([], [], marker="o", ls="", ms=6, mfc=ETAPE, mec="white", label="étape d'un itinéraire"),
           Line2D([], [], marker="o", ls="", ms=14, mfc=HALO, mec="none", label="localisation incertaine (taille symbolique)")]
    if style == "couleur":
        hd += [Line2D([], [], color="#1F5F99", lw=1.0, label="fleuves et lacs (Natural Earth)")]
    ax.legend(handles=hd, loc="upper center", bbox_to_anchor=(0.5, -0.012), ncol=4, fontsize=8, frameon=False,
              handlelength=2.6, columnspacing=1.4)
    pied = ("Lieux : Pleiades ; épisodes, ordre et itinéraires : base Neo4j du projet (" + src + "). Cercles numérotés : rang "
            "chronologique ; couleur : période ; flèches : sens (ordre des tronçons de la base, ordre du récit). Tous les "
            "traits sont des DROITES SCHÉMATIQUES entre lieux attestés, pas des routes reconstituées ; aucune liaison n'est "
            "tracée vers un épisode non localisé (n° 18, Rocher sogdien). Fond : "
            + ("relief ombré Natural Earth SR_50M (domaine public)" if style == "ombre" else "teintes hypsométriques "
               "Natural Earth HYP_50M_SR_W (domaine public, sans échelle chiffrée) ; eaux intérieures AWMC (ODbL)")
            + ", géographie physique actuelle ; régions antiques : AWMC, Barrington Atlas (ODbL).")
    fig.text(0.006, 0.012, pied, fontsize=7.2, color="#4F5D6B", wrap=True, va="bottom")
    if style == "ombre":                               # chronologie numérotée à droite de la carte
        cx = (largeur_carte + 0.35) / fig.get_figwidth()
        fig.text(cx, 0.93, "Chronologie (n° de la carte)", fontsize=10, fontweight="bold", color="#142C3D", va="top")
        y = 0.895
        for e in sorted(h["evenements"], key=lambda e: num[e["event_id"]]):
            p = CH.periode(e["annee"])
            col = PER[p] if e["lat"] is not None else "#9AA3AB"
            lib = e["libelle"] if len(e["libelle"]) <= 36 else e["libelle"][:34] + "…"
            fig.text(cx, y, f"{num[e['event_id']]:>2}", fontsize=7.6, fontweight="bold", color=col, va="top",
                     family="DejaVu Sans Mono")
            fig.text(cx + 0.022, y, f"{e['annee']} · {lib}" + ("  (non localisé)" if e["lat"] is None else ""),
                     fontsize=7.4, color="#142C3D" if e["lat"] is not None else "#7A8590", va="top")
            y -= 0.0300
    nom = "carte_historique_relief" if style == "ombre" else "carte_relief_hydrographie"
    return dict(fichiers=sauver(fig, nom), etiquettes_placees=len(gardees), etiquettes_candidates=len(topo),
                episodes=len(ev), itineraires=len({c["route_id"] for c in chaines}), source=src,
                cadre_lon=[round(x0, 3), round(x1, 3)])


def solutions_abstraites() -> dict:
    """Comparaison des solutions calculées (19 réseaux) : mêmes calculs que la vue d'ensemble du tableau de bord."""
    lignes, source = [], "fichiers JSON (Neo4j indisponible)"
    try:
        from src.graphs.neo4j_client import connect
        with connect() as g:
            reseaux = [nw.lire_neo4j(g.driver, m["net_id"])[0] for m in nw.manifeste()]
        source = "Neo4j"
    except Exception:  # noqa: BLE001
        reseaux = [nw.lire_fichier(m["net_id"]) for m in nw.manifeste()]
    for d in reseaux:
        p = dict(mois=int(d["mois"]))
        cons = tuple(sorted(c["c_id"] for c in d["contraintes"]))
        lignes.append(dict(net_id=d["net_id"], ref=carto.trajectoires(d, p),
                           sans=carto.trajectoires(carto.sans_contraintes(d, cons), p) if cons else None,
                           info_a=carto.trajectoires(d, p, complet=False)))
    ordre = sorted(lignes, key=lambda x: (len(x["net_id"]) > 9, x["net_id"]))
    ids = [x["net_id"] for x in ordre]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 8.2), sharey=True, gridspec_kw=dict(width_ratios=[1.55, 1], wspace=0.05))
    yy = {n: len(ids) - 1 - i for i, n in enumerate(ids)}
    valeurs = []
    for x in ordre:
        y = yy[x["net_id"]]
        r, s, a = x["ref"], x["sans"], x["info_a"]
        rj = (a.get("rejeu") or {}).get("duree_min")
        if a["duree_min"].get("faisable"):
            a1.scatter(a["duree_min"]["arrivee"], y, marker="x", s=46, color="#B0A9A0", zorder=3)
            if rj and rj.get("arrivee_reelle") is not None:
                a1.plot([a["duree_min"]["arrivee"], rj["arrivee_reelle"]], [y, y], ls=":", color="#B0A9A0", lw=1.2, zorder=2)
                a1.scatter(rj["arrivee_reelle"], y, marker="X" if not rj["realisable"] else "P", s=58,
                           color=FERME if not rj["realisable"] else "#8D8A85", zorder=3)
        if s and s["duree_min"].get("faisable"):
            a1.scatter(s["duree_min"]["arrivee"], y, s=95, facecolors="none", edgecolors=GRIS, linewidths=1.5, zorder=3)
        if r["duree_min"].get("faisable"):
            a1.scatter(r["deficit_min"]["arrivee"], y, marker="D", s=46, color=DEFICIT, edgecolors="white", zorder=4)
            a1.scatter(r["duree_min"]["arrivee"], y, s=70, color=DUREE, edgecolors="white", zorder=5)
            a2.scatter([f["deficit"] for f in r["front"]], [y] * len(r["front"]), s=26, color=PARETO, zorder=3)
            a2.scatter(r["deficit_min"]["deficit"], y, marker="D", s=46, color=DEFICIT, edgecolors="white", zorder=4)
            a2.scatter(r["duree_min"]["deficit"], y, s=95, facecolors="none", edgecolors=DUREE, linewidths=1.6, zorder=5)
        else:
            fin = max([v for v in (a["duree_min"].get("arrivee"), (rj or {}).get("arrivee_reelle"),
                                    (s or {}).get("duree_min", {}).get("arrivee")) if v is not None] or [0]) + 3
            a1.text(fin, y, "référence : infaisable (démontré)", color=FERME, va="center", fontsize=8.5)
        valeurs.append(dict(net_id=x["net_id"], statut=r.get("statut"),
                            duree_min=[r["duree_min"].get("arrivee"), r["duree_min"].get("deficit"), r["duree_min"].get("arcs")],
                            deficit_min=[r["deficit_min"].get("arrivee"), r["deficit_min"].get("deficit")],
                            front=[[f["arrivee"], f["deficit"]] for f in r["front"]],
                            sans_contraintes=(s or {}).get("duree_min", {}).get("arrivee"),
                            configuration_a=[a["duree_min"].get("arrivee"), (rj or {}).get("arrivee_reelle"),
                                             (rj or {}).get("realisable")]))
    for ax, t in ((a1, "jour d'arrivée"), (a2, "jours sans eau")):
        ax.set_title(t, fontsize=11, color="#142C3D")
        ax.grid(axis="x", color="#ECE6DA")
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.set_xlim(left=0)
    a1.set_yticks(range(len(ids)))
    a1.set_yticklabels(list(reversed(ids)), fontsize=9)
    hd = [Line2D([], [], marker="o", ls="", ms=8, mfc=DUREE, mec="white", label="référence : durée minimale"),
          Line2D([], [], marker="D", ls="", ms=6.5, mfc=DEFICIT, mec="white", label="référence : déficit minimal"),
          Line2D([], [], marker="o", ls="", ms=6, mfc=PARETO, mec=PARETO, label="points du front de Pareto (exact)"),
          Line2D([], [], marker="o", ls="", ms=9, mfc="none", mec=GRIS, label="toutes contraintes désactivées"),
          Line2D([], [], marker="x", ls="", ms=7, color="#B0A9A0", label="configuration A : plan sans SUBJECT_TO"),
          Line2D([], [], marker="P", ls="", ms=7.5, color="#8D8A85", label="configuration A rejouée : réalisable"),
          Line2D([], [], marker="X", ls="", ms=8, color=FERME, label="configuration A rejouée : irréalisable")]
    fig.legend(handles=hd, loc="lower center", ncol=4, fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.005))
    fig.suptitle("19 réseaux ABSTRAITS (aucun lieu réel) : solutions calculées par les solveurs, lues dans " + source,
                 fontsize=12.5, fontweight="bold", color="#142C3D", x=0.01, ha="left", y=0.995)
    fig.text(0.01, 0.955, "Étiquetage exact (programmation dynamique) et front de Pareto par ε-contrainte, au mois de départ "
             "de chaque réseau. Configuration A : le solveur ignore les contraintes saisonnières, puis le plan est rejoué "
             "sous les vraies contraintes du graphe.", fontsize=8.8, color="#4F5D6B")
    fig.subplots_adjust(left=0.1, right=0.99, top=0.91, bottom=0.12)
    return dict(fichiers=sauver(fig, "solutions_abstraites_19_reseaux"), source=source, reseaux=valeurs)


def main() -> int:
    h, src = historique()
    out = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), outil="tools/export_carte_poster.py",
               fond=json.loads((CH.FOND / "fond_meta.json").read_text(encoding="utf-8"))["sources"])
    out["carte_historique_relief"] = carte(h, src, "ombre")
    out["carte_relief_hydrographie"] = carte(h, src, "couleur")
    out["solutions_abstraites_19_reseaux"] = solutions_abstraites()
    for k in ("carte_historique_relief", "carte_relief_hydrographie", "solutions_abstraites_19_reseaux"):
        out[k]["sha256"] = {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in out[k]["fichiers"]}
    (OUT / "figures_carte_poster.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: (v.get("fichiers") if isinstance(v, dict) else v) for k, v in out.items() if k != "fond"},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
