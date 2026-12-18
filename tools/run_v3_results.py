"""Résultats de la v3 (mission finale du 2026-12-16), en deux volets STRICTEMENT séparés.

    docker compose up -d neo4j
    python tools/run_v3_results.py

1. results/v3/abstract/   démonstrations des modèles de RO sur des réseaux ABSTRAITS (aucun lieu réel) :
   exemples calculables à la main, banc d'essai étiquetage = PLNE = force brute, PL des dépôts et dual, grand M,
   multicritère et Proposition 1, sensibilité.
2. results/v3/historical/ volet historique DESCRIPTIF et RÉTROSPECTIF : comparaison des durées rapportées par les
   sources avec un simple calcul distance / vitesse (aucun itinéraire optimisé), entrées lues dans Neo4j.
3. results/v3/figures/    figures (PNG) et results/v3/v3_summary.json (chiffres clés avec fichier source et méthode).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.graphs import logistics_kg as lkg  # noqa: E402
from src.graphs.neo4j_client import Neo4jUnavailable, connect  # noqa: E402
from src.logistics import demos  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.logistics import validation as lv  # noqa: E402

OUT = ROOT / "results" / "v3"
ABS, HIS, FIG = OUT / "abstract", OUT / "historical", OUT / "figures"
NUIT, OR, VERT, BRIQUE, GRIS = "#142C3D", "#B39457", "#346B5B", "#973E35", "#6B7B8C"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 110})


def save(fig, name: str) -> str:
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return f"results/v3/figures/{name}.png"


def dump(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


# ========================================================================================= volet abstrait
def abstract() -> dict:
    t0 = time.perf_counter()
    ex = demos.exemples_manuels()
    dump(ex, ABS / "exemples_manuels.json")
    bench = demos.banc_rcspp(300)
    bench.to_csv(ABS / "banc_rcspp.csv", index=False, encoding="utf-8")
    dep = demos.banc_depots(60)
    dep.to_csv(ABS / "banc_depots.csv", index=False, encoding="utf-8")
    df, an, info = demos.multicritere()
    df.to_csv(ABS / "multicritere_alternatives.csv", index=False, encoding="utf-8")
    an.to_csv(ABS / "multicritere_analyse.csv", index=False, encoding="utf-8")
    dump(info, ABS / "multicritere.json")
    sens = demos.sensibilite()
    dump(sens, ABS / "sensibilite.json")
    figs = []

    # ---- M1 : réseau et front
    net, manuel = demos.m1()
    pos = {"S": (0, 0), "A": (1, 0.8), "B": (1, -0.8), "T": (2, 0)}
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw=dict(width_ratios=[1.2, 1]))
    for a in net.arcs:
        (x0, y0), (x1, y1) = pos[a.de], pos[a.vers]
        ax[0].annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.4, shrinkA=14, shrinkB=14))
        ax[0].text((x0 + x1) / 2, (y0 + y1) / 2 + (0.09 if a.de != "S" or a.vers != "T" else -0.13),
                   f"{a.ortho_km:.0f} km", ha="center", fontsize=8, color=NUIT)
    for n, (x, y) in pos.items():
        water = net.eau[n] == "oui"
        ax[0].scatter(x, y, s=650, color=VERT if water else BRIQUE, zorder=3)
        ax[0].text(x, y, n, ha="center", va="center", color="white", fontweight="bold")
    ax[0].set_title("M1 — réseau abstrait (vert : eau, rouge : sans eau)", fontsize=10)
    ax[0].axis("off")
    for k, (d, w) in manuel.items():
        eff = k != "direct"
        ax[1].scatter(d, w, s=90, color=VERT if eff else GRIS, zorder=3)
        ax[1].annotate(k, (d, w), textcoords="offset points", xytext=(6, 5), fontsize=9)
    fr = ex["M1"]["front_etiquetage"]
    ax[1].step([p[0] for p in fr], [p[1] for p in fr], where="post", color=VERT, lw=1, ls="--")
    ax[1].set(xlabel="arrivée (jours)", ylabel="jours sans eau (déficit)", title="Front exact par ε-contrainte",
              xlim=(5, 9), ylim=(0, 5))
    figs.append(save(fig, "v3_abstrait_M1_reseau_front"))

    # ---- M3 : dépôts, duaux et sensibilité à la capacité
    m3 = ex["M3"]
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.4))
    noeuds = ["S", "A", "B", "C"]
    liv = [m3["glop"]["livraisons"].get(n, 0) for n in noeuds]
    ax[0].bar(noeuds, liv, color=OR)
    ax[0].set(title="Livraisons optimales (jours de vivres)", ylabel="jours")
    for i, v in enumerate(liv):
        ax[0].text(i, v + 0.3, f"{v:.0f}", ha="center")
    du = m3["glop"]["duaux_besoin"]
    ax[1].bar(list(du), list(du.values()), color=NUIT)
    ax[1].set(title="Dual : coût marginal d'un jour de besoin", ylabel="jour·km")
    caps = pd.DataFrame(sens["capacite"])
    ax[2].plot(caps.capacite, caps.cout, marker="o", color=BRIQUE)
    ax[2].set(title="Coût selon la capacité de portage", xlabel="jours de vivres emportés", ylabel="jour·km")
    figs.append(save(fig, "v3_abstrait_M3_depots_dual"))

    # ---- multicritère
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), sharey=False)
    for j, which in enumerate(("prudent", "favorable")):
        for opt, mk in zip(an.option.unique(), ("o", "D", "s")):
            d = an[an.option == opt]
            e = d[f"efficace_{which}"]
            ax[j].scatter(d[f"duree_{which}"], d[f"deficit_eau_{which}"], marker=mk, s=[70 if x else 25 for x in e],
                          c=[VERT if x else GRIS for x in e], label=opt, alpha=0.85)
        ax[j].set(title=f"Alternatives abstraites — scénario {which}", xlabel="durée (jours)",
                  ylabel="jours sans eau")
    ax[0].legend(fontsize=8, frameon=False)
    figs.append(save(fig, "v3_abstrait_pareto"))

    # ---- banc d'essai
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.scatter(bench.ms_etiquetage, bench.ms_plne, s=12, color=NUIT, alpha=0.6)
    ax.set(xscale="log", yscale="log", xlabel="étiquetage (ms)", ylabel="PLNE SCIP (ms)",
           title=f"{int(bench.accord.sum())}/{len(bench)} instances : étiquetage = PLNE = force brute")
    figs.append(save(fig, "v3_abstrait_banc_rcspp"))

    # ---- sensibilité
    it = pd.DataFrame(sens["itineraires"])
    piv = it.pivot(index="autonomie_eau", columns="vitesse", values="deficit")
    fig, ax = plt.subplots(figsize=(6, 3.6))
    im = ax.imshow(piv.values, cmap="YlOrBr", origin="lower", aspect="auto")
    ax.set_xticks(range(len(piv.columns)), piv.columns)
    ax.set_yticks(range(len(piv.index)), piv.index)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            r = it[(it.autonomie_eau == piv.index[i]) & (it.vitesse == piv.columns[j])].iloc[0]
            ax.text(j, i, f"{r.arrivee} j\n{r.itineraire.replace('par ', '')}", ha="center", va="center", fontsize=7)
    ax.set(xlabel="vitesse (km/jour)", ylabel="autonomie en eau (jours)", title="M1 : arrivée et itinéraire (couleur : déficit)")
    fig.colorbar(im, ax=ax, label="jours sans eau")
    figs.append(save(fig, "v3_abstrait_sensibilite"))

    return dict(secondes=round(time.perf_counter() - t0, 1), figures=figs,
                M1_accord=ex["M1"]["accord_front"] and ex["M1"]["accord_simulation"], M2_accord=ex["M2"]["accord"],
                M3_accord=ex["M3"]["accord"], M3_grand_M_accord=ex["M3"]["accord_grand_M"],
                banc_rcspp=dict(instances=len(bench), accords=int(bench.accord.sum()), faisables=int(bench.faisable.sum()),
                                ms_etiquetage_median=round(float(bench.ms_etiquetage.median()), 2),
                                ms_plne_median=round(float(bench.ms_plne.median()), 1)),
                banc_depots=dict(instances=len(dep), accords_grand_M=int(dep.accord_grand_M_force_brute.sum()),
                                 pl_faisables=int(dep.faisable_pl.sum()),
                                 dualite_forte=int(dep.dualite_forte.fillna(False).astype(bool).sum())),
                multicritere=info | dict(epsilon_contrainte=None), sensibilite_pente_duaux=sens["pente_egale_somme_des_duaux"])


# ========================================================================================= volet historique
def historical() -> dict:
    with connect() as g:
        b = lm.Besoins.from_dict(lkg.solver_parameters(g.driver))
        nets = {c: lm.Reseau.from_inputs(c, lkg.solver_inputs(g.driver, c)) for c in lm.CAS}
        speeds = lkg.reported_speeds(g.driver)
        schema = g.df("MATCH (a)-[r]->(c) RETURN labels(a)[0] AS de, type(r) AS relation, labels(c)[0] AS vers, "
                      "count(*) AS n ORDER BY n DESC")
        counts = g.df("MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY n DESC")
        routes = g.df("MATCH (r:Route)-[h:HAS_LEG]->(l:Leg) RETURN r.route_id AS route, r.nom AS nom, "
                      "collect(l.leg_id) AS arcs ORDER BY route")
    st = b.stade_km[0]
    vit = {"Hérodote 5.53 (150 stades/j)": 150 * st, "ORBIS (route)": b.vitesse,
           "Arrien 3.25 (marche forcée, 300 stades/j)": 300 * st}
    val = dict(nature="cohérence rétrospective des ordres de grandeur ; calcul distance / vitesse, aucun itinéraire "
                      "optimisé ni recommandé ; climat moderne = approximation déclarée",
               hindou_kouch=lv.hindou_kouch(nets["HK"], b), gedrosie=lv.gedrosie(nets["GD"], b, vit),
               portes_persiques=lv.portes_persiques(nets["PG"], b),
               vitesses_rapportees=speeds.to_dict("records"), vitesses_km_j={k: round(v, 1) for k, v in vit.items()},
               parametres=dict(vitesse_km_j=b.vitesse, ration_kg=round(b.ration_kg, 4), orge_kg=round(b.orge_kg, 3),
                               autonomie_eau=b.autonomie_eau, autonomie_vivres=b.autonomie_vivres,
                               rations=b.rations, stade_km=b.stade_km, provenance=b.provenance))
    pg2 = next(a for a in nets["PG"].arcs if a.leg_id == "PG-2")
    val["portes_persiques"]["neige_janvier_E15_mm_j"] = pg2.neige[0][0]
    dump(val, HIS / "retrospective_validation.json")
    schema.to_csv(HIS / "neo4j_schema_patterns.csv", index=False, encoding="utf-8")
    counts.to_csv(HIS / "neo4j_label_counts.csv", index=False, encoding="utf-8")
    routes.to_csv(HIS / "neo4j_documented_routes.csv", index=False, encoding="utf-8")
    figs = [fig_climate(), fig_army(), fig_resistance(), fig_schema(schema, counts)]
    return dict(figures=figs, validation=val)


def fig_climate() -> str:
    cl = pd.read_csv(ROOT / "Data" / "processed" / "climate_monthly.csv")
    nodes = pd.read_csv(ROOT / "Data" / "processed" / "case_nodes.csv")
    order = nodes.drop_duplicates("point_id")
    lab = [f"{r.cas} · {r.node_id}" for r in order.itertuples()]
    T = np.array([[cl[(cl.point_id == p) & (cl.mois == m)].tmax_c.iloc[0] for m in range(1, 13)] for p in order.point_id])
    S = np.array([[cl[(cl.point_id == p) & (cl.mois == m)].neige_mm_j.iloc[0] for m in range(1, 13)] for p in order.point_id])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    im = ax.imshow(T, cmap="RdYlBu_r", aspect="auto", vmin=0, vmax=50)
    for i in range(T.shape[0]):
        for j in range(12):
            ax.text(j, i, f"{T[i, j]:.0f}", ha="center", va="center", fontsize=7,
                    color="black", fontweight="bold" if T[i, j] >= 35 else "normal")
            if S[i, j] >= 1.0:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="#1f4e9c", lw=2))
    ax.set_xticks(range(12), ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
    ax.set_yticks(range(len(lab)), lab, fontsize=8)
    ax.set_title("Climat MODERNE (NASA POWER, 2001–2025) aux étapes des trois cas — moyenne des maxima journaliers (°C)\n"
                 "gras : ≥ 35 °C ; cadre bleu : neige ≥ 1 mm/j. Approximation déclarée, pas le climat de 334–323 av. J.-C.",
                 fontsize=9)
    fig.colorbar(im, ax=ax, label="°C")
    return save(fig, "v3_historique_climat_moderne")


def fig_army() -> str:
    a = pd.read_csv(ROOT / "Data" / "metadata" / "army_strength.csv")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for col, color, dx in (("fantassins", NUIT, -0.1), ("cavaliers", BRIQUE, 0.1)):
        d = a.dropna(subset=[f"{col}_bas"])
        hi = d[f"{col}_haut"].fillna(d[f"{col}_bas"])
        ax.errorbar(-d.annee + dx, d[f"{col}_bas"], yerr=[np.zeros(len(d)), hi - d[f"{col}_bas"]], fmt="o",
                    color=color, label=col, capsize=2, ms=5)
        for r in d.itertuples():
            ax.annotate(r.obs_id, (-r.annee + dx, getattr(r, f"{col}_bas")), fontsize=6, xytext=(3, 3),
                        textcoords="offset points", color=color)
    ax.set_yscale("log")
    ax.set_xticks(range(-334, -323), [str(y) for y in range(334, 323, -1)])
    ax.set(xlabel="année (av. J.-C.)", ylabel="hommes (échelle log)",
           title="Effectifs et renforts rapportés (16 passages vérifiés ; borne basse, trait jusqu'à la borne haute)")
    ax.legend(frameon=False)
    return save(fig, "v3_historique_effectifs")


def fig_resistance() -> str:
    s = pd.read_csv(ROOT / "Data" / "processed" / "resistance_smaa.csv")
    m = s[(s.scenario == "enveloppe") & (s.variante == "principale")].sort_values("rang_moyen")
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    y = np.arange(len(m))
    ax.hlines(y, m.rang_p05, m.rang_p95, color=GRIS, lw=3)
    ax.scatter(m.rang_moyen, y, color=NUIT, zorder=3)
    ax.set_yticks(y, [f"{r.libelle} ({r.annee})" for r in m.itertuples()], fontsize=8)
    ax.invert_yaxis()
    ax.set(xlabel="rang (1 = résistance rapportée la plus forte) ; trait : 5e–95e centile",
           title="Résistance RAPPORTÉE par les sources (SMAA-2, 20 000 tirages) — description, pas une prédiction")
    ax.title.set_fontsize(9)
    return save(fig, "v3_historique_resistance_smaa")


def fig_schema(schema: pd.DataFrame, counts: pd.DataFrame) -> str:
    """Extrait du schéma réel (motifs et comptes lus dans Neo4j) ; disposition fixe ; boucles listées sous le nœud."""
    P = {"Resource": (-2.4, 0), "Army": (0, 0), "Constraint": (0, 1.9), "Parameter": (-2.4, 1.9),
         "Route": (2.4, -1.4), "Leg": (2.4, 0.6), "WeatherZone": (2.4, 2.6), "Place": (5.0, 0.6),
         "HistoricalEvent": (7.6, 0.6), "ResistanceCriterion": (7.6, 2.6), "VerifiedObservation": (5.0, 3.9),
         "Passage": (2.4, 4.6), "Source": (-0.2, 4.0), "Author": (-2.4, 4.6)}
    sub = schema[schema.de.isin(P) & schema.vers.isin(P)]
    n_of = dict(zip(counts.type, counts.n))
    subject = {"Army", "Place", "Leg", "Route", "WeatherZone", "Constraint"}
    fig, ax = plt.subplots(figsize=(13, 7.4))
    pairs = {}
    for r in sub.itertuples():
        pairs.setdefault((r.de, r.vers), []).append(f"{r.relation} ({r.n})")
    for (a, b), labs in pairs.items():
        if a == b:
            x, y = P[a]
            ax.text(x, y - 0.72, "\n".join("↻ " + t for t in labs), ha="center", va="top", fontsize=7, color=GRIS)
            continue
        (x0, y0), (x1, y1) = P[a], P[b]
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.2, shrinkA=30,
                                                            shrinkB=30, connectionstyle="arc3,rad=0.08"))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.12, "\n".join(labs), ha="center", va="bottom", fontsize=7,
                color=NUIT, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    for n, (x, y) in P.items():
        ax.scatter(x, y, s=3300, color=OR if n in subject else "#D9E3EA", zorder=3, edgecolors="white")
        ax.text(x, y, f"{n}\n{n_of.get(n, 0):,}".replace(",", " "), ha="center", va="center", fontsize=8,
                zorder=4, fontweight="bold" if n in subject else "normal")
    ax.set_xlim(-3.4, 8.8)
    ax.set_ylim(-2.3, 5.4)
    ax.axis("off")
    ax.set_title("Schéma réel de la base Neo4j — extrait (or : entités du sujet ; comptes lus dans la base le "
                 f"{time.strftime('%Y-%m-%d')})", fontsize=10)
    return save(fig, "v3_neo4j_schema")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    a = abstract()
    try:
        h = historical()
    except Neo4jUnavailable as e:
        print(f"ÉCHEC : Neo4j indisponible ({e}) ; volet historique non produit (aucun repli).")
        return 1
    dump(dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), abstrait=a, historique=dict(figures=h["figures"])),
         OUT / "v3_summary.json")
    print(json.dumps(a, indent=1, ensure_ascii=False, default=str)[:2500])
    ok = all([a["M1_accord"], a["M2_accord"], a["M3_accord"], a["M3_grand_M_accord"],
              a["banc_rcspp"]["accords"] == a["banc_rcspp"]["instances"],
              a["banc_depots"]["accords_grand_M"] == a["banc_depots"]["instances"]])
    print("VALIDÉ" if ok else "ÉCARTS À EXAMINER")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
