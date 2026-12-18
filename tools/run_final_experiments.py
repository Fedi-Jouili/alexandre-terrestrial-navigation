"""Expériences confirmatoires du protocole experiments/PROTOCOL_couplage_ABC.md (figé, empreinte vérifiée).

    docker compose up -d neo4j
    python tools/run_final_experiments.py            # A/B/C, mise à jour dynamique, banc d'essai

Sorties : results/final/ (CSV, JSON, figures). Réseaux abstraits uniquement.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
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

from src.graphs.neo4j_client import Neo4jUnavailable, connect  # noqa: E402
from src.logistics import coupling as cp  # noqa: E402
from src.logistics import demos  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.logistics import networks as nw  # noqa: E402

OUT = ROOT / "results" / "final"
NUIT, OR, VERT, BRIQUE, GRIS = "#142C3D", "#B39457", "#346B5B", "#973E35", "#6B7B8C"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def protocole_intact() -> str:
    h = hashlib.sha256((ROOT / "experiments/PROTOCOL_couplage_ABC.md").read_bytes()).hexdigest()
    ref = (ROOT / "experiments/PROTOCOL_couplage_ABC_SHA256.txt").read_text(encoding="utf-8").split()[0]
    if h != ref:
        raise SystemExit("protocole modifié après son gel : calcul confirmatoire refusé")
    return h


def save(fig, name):
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figures" / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return f"results/final/figures/{name}.png"


def abc(drv) -> dict:
    nets = [m["net_id"] for m in nw.manifeste()]
    df = cp.comparer(drv, nets, mois_list=(1, 4, 7, 10))
    # contrôle PLNE sur B (limite 120 s)
    ctrl = []
    for r in df.itertuples():
        net, b, d, _ = cp.charger(r.reseau, "B")
        sc = nw.scenario_defaut(d, mois=r.mois)
        t0 = time.perf_counter()
        p = lm.plne(net, sc, b, limite_s=120)
        ctrl.append(dict(plne_faisable=p.faisable, plne_arrivee=p.arrivee, plne_deficit=p.deficit, plne_statut=p.statut,
                         s_plne=round(time.perf_counter() - t0, 3)))
    df = pd.concat([df, pd.DataFrame(ctrl)], axis=1)
    df["etiquetage_egal_plne"] = [accord_plne(*r) for r in zip(df.B_faisable, df.B_arrivee, df.B_deficit, df.plne_statut,
                                                                df.plne_arrivee, df.plne_deficit)]
    df.to_csv(OUT / "abc.csv", index=False, encoding="utf-8")
    return resumer_abc(df)


def _vrai(v) -> bool:
    return v is not None and v == v and str(v) == "True"


def accord_plne(b_faisable, b_arrivee, b_deficit, statut, p_arrivee, p_deficit):
    """Accord étiquetage–PLNE sur B. None : la PLNE n'a pas conclu dans la limite (cas « non conclu », jamais compté
    comme un accord ni comme un désaccord). Vrai : les deux méthodes prouvent l'infaisabilité, ou trouvent la même
    (arrivée, déficit). Comparer les tuples bruts ne convient pas : NaN != NaN."""
    if statut == "limite de temps":
        return None
    if statut == "infaisable":
        return not bool(b_faisable)
    return bool(b_faisable) and (float(b_arrivee), float(b_deficit)) == (float(p_arrivee), float(p_deficit))


def fermetures_permanentes(net_id: str) -> set:
    """Arcs fermés les douze mois (contrainte de type fermeture), lus dans le fichier du réseau."""
    d = nw.lire_fichier(net_id)
    return {leg for c in d["contraintes"] if c["type"] == "fermeture"
            for leg, mois in c["arcs"].items() if set(mois) == set(range(1, 13))}


TEMPS_INDICATIFS = ("Temps mesurés pendant l'exécution simultanée des deux parties (A/B/C et banc d'essai) sur la même "
                    "machine (16 cœurs logiques, mémoire chargée à plus de 90 %), alors qu'un service tiers consommait "
                    "une part importante du processeur : ils sont indicatifs et ne se comparent qu'entre eux.")


def resumer_abc(df: pd.DataFrame) -> dict:
    """Résumé entièrement dérivé de abc.csv (aucun solveur relancé) ; trace aussi la figure abc_comparaison."""
    fa = df[df.A_faisable_annonce.astype(bool)].copy()
    fa["irr"] = ~fa.A_realisable.astype(bool)
    perm = {nid: fermetures_permanentes(nid) for nid in df.reseau.unique()}
    horizon = {nid: nw.lire_fichier(nid)["horizon"] for nid in df.reseau.unique()}

    def legs_violes(r):
        return [v.split(" (")[0] for v in str(r.A_detail_violations).split(";") if v and v != "nan"]

    fa["permanente"] = [bool(set(legs_violes(r)) & perm[r.reseau]) for r in fa.itertuples()]
    par_mois = fa.groupby("mois").agg(cas=("reseau", "size"), irrealisables=("irr", "sum"),
                                      dont_fermeture_permanente=("permanente", "sum"),
                                      retard_moyen=("A_retard", "mean")).reset_index()
    par_reseau = fa.groupby("reseau").agg(cas=("mois", "size"), irrealisables=("irr", "sum")).reset_index()
    irr = fa[fa.irr]
    causes = dict(fermeture_violee=int((irr.A_violations > 0).sum()),
                  jours_sans_vivres=int((irr.A_jours_sans_vivres > 0).sum()),
                  horizon_depasse=int(sum(r.A_arrivee_reelle > horizon[r.reseau] for r in irr.itertuples())),
                  sans_fermeture_violee=int((irr.A_violations == 0).sum()))
    statut = df.plne_statut
    acc = df.etiquetage_egal_plne
    S = dict(protocole_sha256=protocole_intact(), cas=len(df), reseaux=df.reseau.nunique(),
             donnees_B_egales_C=int(df.donnees_B_egales_C.sum()), solutions_B_egales_C=int(df.B_egal_C.sum()),
             B_faisables=int(df.B_faisable.sum()),
             plne_optimal=int((statut == "optimal").sum()), plne_infaisable_prouve=int((statut == "infaisable").sum()),
             plne_limite_atteinte=int((statut == "limite de temps").sum()),
             plne_conclus=int((statut != "limite de temps").sum()),
             etiquetage_egal_plne=int(sum(_vrai(v) for v in acc)),
             etiquetage_different_plne=int(sum(str(v) == "False" for v in acc)),
             etiquetage_egal_plne_definition=("accord sur les cas que la PLNE a conclus dans la limite de 120 s : même "
                                              "(arrivée, déficit), ou infaisabilité prouvée par les deux méthodes"),
             A_faisables_annonces=int(len(fa)), A_irrealisables=int(fa.irr.sum()),
             A_irrealisables_causes=causes,
             A_meme_plan_que_B=int(fa.A_meme_plan_que_B.astype(bool).sum()),
             A_violations_total=int(fa.A_violations.sum()), A_retard_max=int(fa.A_retard.max()) if len(fa) else None,
             A_irrealisables_par_mois=[{k: (int(v) if k != "retard_moyen" else round(float(v), 3)) for k, v in r.items()}
                                       for r in par_mois.to_dict("records")],
             A_irrealisables_par_reseau=[{k: (v if k == "reseau" else int(v)) for k, v in r.items()}
                                         for r in par_reseau.to_dict("records")],
             A_irrealisables_hors_fermeture_permanente_par_mois={int(m): int(g.irr.sum() - (g.irr & g.permanente).sum())
                                                                 for m, g in fa.groupby("mois")},
             B_infaisables_A_faisables=int(((~df.B_faisable.astype(bool)) & df.A_faisable_annonce.astype(bool)).sum()),
             extraction_s_fichiers_mediane=round(float(df.s_extraction_fichiers.median()), 4),
             extraction_s_cypher_mediane=round(float(df.s_extraction_cypher.median()), 4),
             resolution_s_B_mediane=round(float(df.s_resolution_B.median()), 4),
             plne_s_max=round(float(df.s_plne.max()), 2), temps_indicatifs=TEMPS_INDICATIFS)
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
    xs = [lm.MOIS_FR[m - 1] for m in par_mois.mois]
    perm_part = par_mois.dont_fermeture_permanente / par_mois.cas
    ax[0].bar(xs, perm_part, color=GRIS, label="fermeture permanente (NET-INCOMPATIBLE)")
    ax[0].bar(xs, (par_mois.irrealisables - par_mois.dont_fermeture_permanente) / par_mois.cas, bottom=perm_part,
              color=BRIQUE, label="contraintes saisonnières")
    ax[0].set(title="Plans A irréalisables une fois rejoués", ylabel="part des plans A annoncés faisables", ylim=(0, 1))
    ax[0].legend(frameon=False, fontsize=8, loc="upper right")
    ax[1].hist(fa.A_retard.dropna(), bins=20, color=OR)
    ax[1].set(title="Retard du plan A rejoué (jours)", xlabel="arrivée réelle − annoncée", ylabel="cas")
    ax[2].boxplot([df.s_extraction_fichiers * 1000, df.s_extraction_cypher * 1000], tick_labels=["B fichiers", "C Cypher"])
    ax[2].set(title="Temps d'extraction (ms)", yscale="log")
    S["figure"] = save(fig, "abc_comparaison")
    (OUT / "abc_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return S


def dynamique(drv) -> dict:
    r = cp.experience_dynamique(drv)
    (OUT / "dynamique.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return dict(tout_ok=r["tout_ok"], controles=r["controles"],
                arrivees=[(e["etape"], e["arrivee"], e["arcs"]) for e in r["journal"]])


def banc() -> dict:
    rows = []
    for n in (6, 10, 14, 18, 22):
        for k in range(10):
            g = 50_000 + 100 * n + k
            d = nw.genere(f"BANC-{n}-{k}", n, g)
            nw.valider(d)
            net, b = nw.vers_modele(d)
            for mois in (1, 7):
                sc = nw.scenario_defaut(d, mois=mois)
                t0 = time.perf_counter(); e = lm.etiquetage(net, sc, b); te = time.perf_counter() - t0
                t0 = time.perf_counter(); p = lm.plne(net, sc, b, limite_s=120); tp = time.perf_counter() - t0
                t0 = time.perf_counter(); x, n_etats = lm.exhaustif(net, sc, b); tx = time.perf_counter() - t0
                ref = None if x is None else (x if x != "plafond" else "plafond")
                pe = (e.arrivee, e.deficit) if e.faisable else None
                pp = (p.arrivee, p.deficit) if p.faisable else None
                rows.append(dict(n=n, graine=g, mois=mois, arcs=len(net.arcs), chemins=len(net.chemins()),
                                 faisable=e.faisable, etiquetage=pe, plne=pp, plne_statut=p.statut, exhaustif=ref,
                                 accord_etiq_plne=(None if p.statut == "limite de temps" else pe == pp), accord_etiq_exhaustif=(None if ref == "plafond" else pe == ref),
                                 etats_exhaustif=n_etats, etiquettes=e.taille, variables_plne=p.taille,
                                 ms_etiquetage=round(1000 * te, 2), ms_plne=round(1000 * tp, 1), ms_exhaustif=round(1000 * tx, 1)))
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "banc_rcspp.csv", index=False, encoding="utf-8")
    drows = []
    for K in (4, 6, 8, 10, 12):
        for k in range(10):
            g = 70_000 + 100 * K + k
            rng = random.Random(g)
            kms = [round(rng.uniform(90, 950), 1) for _ in range(K)]
            nodes = ["S"] + [f"N{j}" for j in range(K - 1)] + ["T"]
            viv = {nd: "oui" for nd in ("S", "T")} | {nodes[j]: ("oui" if rng.random() < 0.2 else "non") for j in range(1, K)}
            arcs = [demos.arc(j, nodes[j], nodes[j + 1], kms[j]) for j in range(K)]
            net = demos.reseau(arcs, {nd: "oui" for nd in nodes}, viv)
            sc = lm.Scenario(f=1.0)
            t0 = time.perf_counter(); pl = lm.depots_pl(net, sc, demos.B, arcs); tpl = time.perf_counter() - t0
            fr = lm.depots_front(net, sc, demos.B, arcs) if pl["faisable"] else []
            t0 = time.perf_counter(); bf = lm.depots_force_brute(net, sc, demos.B, arcs) if pl["faisable"] else []; tbf = time.perf_counter() - t0
            dual = None
            if pl["faisable"]:
                cum = np.concatenate([[0.0], np.cumsum([a.ortho_km for a in arcs])])[:K]
                pdl = demos.primal_dual(pl["jours_arcs"], 30, cum.tolist(), [viv[nodes[j]] == "oui" for j in range(K)])
                dual = bool(pdl["ecart_dualite"] < 1e-6 and abs(pdl["primal"] - pl["cout"]) < 1e-6
                            and pdl["ecarts_complementaires_max"] < 1e-6)
            ok = all(x["faisable"] == y["faisable"] and (not x["faisable"] or abs(x["cout"] - y["cout"]) < 1e-6)
                     for x, y in zip(fr, bf))
            drows.append(dict(K=K, graine=g, faisable=pl["faisable"], arcs_trop_longs=";".join(pl["arcs_trop_longs"]),
                              cout=pl.get("cout"), dualite_forte=dual, grand_M_egal_enumeration=ok if pl["faisable"] else None,
                              candidats=len(fr) - 1 if fr else 0, ms_pl=round(1000 * tpl, 1), ms_enumeration=round(1000 * tbf, 1)))
    D = pd.DataFrame(drows)
    D.to_csv(OUT / "banc_depots.csv", index=False, encoding="utf-8")
    ex = R[R.exhaustif.astype(str) != "plafond"]
    S = dict(rcspp_cas=len(R), rcspp_faisables=int(R.faisable.sum()),
             accord_etiq_plne=int(R.accord_etiq_plne.fillna(False).astype(bool).sum()),
             plne_resolus=int(R.accord_etiq_plne.notna().sum()),
             plne_limite_atteinte=int((R.plne_statut == "limite de temps").sum()),
             exhaustif_execute=int(len(ex)), exhaustif_plafond=int((R.exhaustif.astype(str) == "plafond").sum()),
             accord_etiq_exhaustif=int(ex.accord_etiq_exhaustif.astype(bool).sum()),
             par_taille=R.groupby("n").agg(arcs=("arcs", "mean"), faisables=("faisable", "sum"),
                                           ms_etiquetage_med=("ms_etiquetage", "median"), ms_plne_med=("ms_plne", "median"),
                                           ms_plne_max=("ms_plne", "max")).round(2).reset_index().to_dict("records"),
             depots_cas=len(D), depots_faisables=int(D.faisable.sum()),
             depots_dualite_forte=int(D.dualite_forte.fillna(False).astype(bool).sum()),
             depots_grand_M_egal=int(D.grand_M_egal_enumeration.fillna(False).astype(bool).sum()),
             depots_infaisables_arc_trop_long=int((~D.faisable.astype(bool)).sum()))
    S["figure"] = figure_banc(R, D)
    (OUT / "banc_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return S


def figure_banc(R: pd.DataFrame, D: pd.DataFrame) -> str:
    """Figure du banc, tracée à partir des CSV (régénérable sans relancer les solveurs)."""
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    g = R.groupby("n")
    for col, lab, c in (("ms_etiquetage", "étiquetage", VERT), ("ms_plne", "PLNE (SCIP, limite 120 s)", NUIT),
                        ("ms_exhaustif", "exhaustif (plafond 400 000 états)", GRIS)):
        ax[0].plot(g[col].median().index, g[col].median().values, marker="o", label=lab, color=c)
    ax[0].set(yscale="log", xlabel="nœuds", ylabel="temps médian (ms)", title="RCSPP : temps médian selon la taille")
    ax[0].legend(frameon=False, fontsize=8)
    ks = sorted(D.K.unique())
    gd = D.groupby("K")
    w = 0.38
    ax[1].bar([i - w / 2 for i in range(len(ks))], gd.ms_enumeration.median().values, width=w, color=OR, label="énumération")
    ax[1].bar([i + w / 2 for i in range(len(ks))], gd.ms_pl.median().values, width=w, color=VERT, label="PL (GLOP)")
    ax[1].set_xticks(range(len(ks)), [str(k) for k in ks])
    ax[1].set(yscale="log", xlabel="arcs de la chaîne", ylabel="temps médian (ms)", title="Dépôts : énumération et PL")
    ax[1].legend(frameon=False, fontsize=8)
    return save(fig, "banc_temps")


def abc_depuis_csv() -> dict:
    """Recalcule le résumé A/B/C à partir de abc.csv, sans relancer de solveur. La colonne dérivée
    etiquetage_egal_plne est recalculée avec accord_plne ; le CSV d'origine est d'abord archivé dans evidence/."""
    src = OUT / "abc.csv"
    arch = OUT / "evidence" / "abc_avant_recalcul_accord.csv"
    if not arch.exists():
        arch.write_bytes(src.read_bytes())
    df = pd.read_csv(src)
    df["etiquetage_egal_plne"] = [accord_plne(*r) for r in zip(df.B_faisable, df.B_arrivee, df.B_deficit, df.plne_statut,
                                                                df.plne_arrivee, df.plne_deficit)]
    df.to_csv(src, index=False, encoding="utf-8")
    return resumer_abc(df)


def banc_complement() -> dict:
    """Ventilation dérivée de banc_rcspp.csv : statut de la PLNE et vérification indépendante de l'étiquetage."""
    R = pd.read_csv(OUT / "banc_rcspp.csv")
    pc = R.plne_statut != "limite de temps"
    xc = R.exhaustif.astype(str) != "plafond"
    return dict(plne_optimal=int((R.plne_statut == "optimal").sum()), plne_infaisable_prouve=int((R.plne_statut == "infaisable").sum()),
                verifies_par_plne_ou_exhaustif=int((pc | xc).sum()), non_verifies=int((~pc & ~xc).sum()),
                verifies_par_les_deux=int((pc & xc).sum()), temps_indicatifs=TEMPS_INDICATIFS)


def resume() -> dict:
    if (OUT / "abc.csv").exists():
        abc_depuis_csv()
    B = json.loads((OUT / "banc_summary.json").read_text(encoding="utf-8"))
    B.update(banc_complement())
    B["figure"] = figure_banc(pd.read_csv(OUT / "banc_rcspp.csv"), pd.read_csv(OUT / "banc_depots.csv"))
    (OUT / "banc_summary.json").write_text(json.dumps(B, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    S = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), protocole_sha256=protocole_intact(),
             abc=json.loads((OUT / "abc_summary.json").read_text(encoding="utf-8")),
             dynamique=json.loads((OUT / "dynamique_summary.json").read_text(encoding="utf-8")),
             banc=json.loads((OUT / "banc_summary.json").read_text(encoding="utf-8")))
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return S


def main(argv) -> int:
    """Parties : abc (A/B/C puis mise à jour dynamique), banc, resume (fusion), ou rien (tout, en séquence)."""
    OUT.mkdir(parents=True, exist_ok=True)
    protocole_intact()
    parts = argv or ["abc", "banc", "resume"]
    t0 = time.perf_counter()
    if "abc" in parts:
        try:
            with connect() as g:
                abc(g.driver)
                Dy = dynamique(g.driver)
                (OUT / "dynamique_summary.json").write_text(json.dumps(Dy, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        except Neo4jUnavailable as e:
            print("ÉCHEC : Neo4j indisponible :", e)
            return 1
    if "banc" in parts:
        banc()
    if "resume" in parts:
        print(json.dumps(resume(), indent=1, ensure_ascii=False, default=str)[:4000])
    print("secondes :", round(time.perf_counter() - t0, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
