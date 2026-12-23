"""Pilote de l'optimisation géographique : transport civil de Sardes à Suse (espace de la Route royale perse).

    python tools/run_pilote_geo.py                # construit le réseau s'il manque, puis calcule
    python tools/run_pilote_geo.py --reconstruire

Pilote EXPLORATOIRE, avant tout protocole gelé : il sert à juger la qualité du réseau et la pertinence des objectifs.
Sorties : results/geo/pilote/ (reseau.json.gz, etapes.json.gz, pilote.json, pilote.md).

Données de validation (jamais utilisées pour fixer un paramètre) : Hérodote, Histoires V, 52-54 (vers 430 av. J.-C.,
source ANTÉRIEURE à Alexandre) : de Sardes à Suse, 111 relais, 450 parasanges (13 500 stades), 90 jours à 150 stades
par jour. Le stade varie selon les auteurs modernes ; on retient l'intervalle 157–192 m (déclaré), soit 2 120 à 2 590 km.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.geonet import modele as M, reseau as N  # noqa: E402
from src.logistics import model as lm  # noqa: E402

OUT = ROOT / "results" / "geo" / "pilote"
EMPRISE = (25.5, 50.5, 28.5, 42.0)
SARDES, SUSE = "pleiades:550867", "pleiades:912936"
HERODOTE = dict(source="Hérodote, Histoires V, 52-54 (vers 430 av. J.-C., antérieur à Alexandre)", relais=111,
                parasanges=450, stades=13500, jours=90, stade_m=(157.0, 192.0))


def charge(p: Path):
    return json.loads(gzip.open(p, "rt", encoding="utf-8").read())


def ecrit(p: Path, d):
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def m1(et, p, mois, inconnu, **kw):
    net, b = M.vers_modele(et, p, SARDES, SUSE)
    sol = lm.etiquetage(net, M.scenario(mois, inconnu=inconnu, **kw), b)
    out = dict(mois=mois, inconnu=inconnu, faisable=sol.faisable, statut=sol.statut, secondes=round(sol.secondes, 2))
    if sol.faisable:
        out.update(arrivee=sol.arrivee, deficit=sol.deficit, attente=sol.attente, etapes=len(sol.arcs), arcs=sol.arcs,
                   **M.km_hypothetiques(et, sol))
    return out, sol


def dijkstra_etapes(et, origine, destination):
    """Plus court chemin en jours entiers sur le graphe d'étapes, sans ressource ni saison (référence exacte)."""
    ids = sorted({a["de"] for a in et["arcs"]} | {a["vers"] for a in et["arcs"]})
    pos = {k: i for i, k in enumerate(ids)}
    best = {}
    for a in et["arcs"]:
        k = (pos[a["de"]], pos[a["vers"]])
        best[k] = min(best.get(k, 1e9), a["jours"])
    G = csr_matrix((list(best.values()), ([k[0] for k in best], [k[1] for k in best])), shape=(len(ids), len(ids)))
    return float(dijkstra(G, indices=pos[origine])[pos[destination]])


def reduit(et: dict, arcs_sol: list, km_max: float = 80.0) -> dict:
    """Instance réduite autour d'une solution : lieux à moins de km_max d'un lieu du chemin (pour la PLNE)."""
    from src.geonet.relief import haversine
    noeuds = {n["node_id"]: n for n in et["noeuds"]}
    a = {x["leg_id"]: x for x in et["arcs"]}
    chemin = {a[l]["de"] for l in arcs_sol} | {a[l]["vers"] for l in arcs_sol}
    garde = {k for k, n in noeuds.items()
             if min(float(haversine(n["lon"], n["lat"], noeuds[c]["lon"], noeuds[c]["lat"])) for c in chemin) <= km_max}
    return dict(noeuds=[noeuds[k] for k in garde], zones=et["zones"],
                arcs=[x for x in et["arcs"] if x["de"] in garde and x["vers"] in garde])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reconstruire", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if args.reconstruire or not (OUT / "reseau.json.gz").exists():
        ecrit(OUT / "reseau.json.gz", N.construire(EMPRISE, obligatoires=(SARDES, SUSE)))
    res = charge(OUT / "reseau.json.gz")
    p = M.Parametres()
    zones = M.climat_grille()
    rep = dict(scenario="transport civil Sardes → Suse (pilote exploratoire)", emprise=EMPRISE, parametres=asdict(p),
               reseau=res["comptes"], validation=HERODOTE)
    # 1. Dijkstra en temps continu, sur le temps et sur la distance (non-dégénérescence)
    dj = {k: M.dijkstra_continu(res, p, SARDES, SUSE, k) for k in ("temps", "distance")}
    rep["dijkstra"] = {k: {x: v[x] for x in ("km", "heures", "jours_continus", "alt_max", "montee_m", "km_par_classe")}
                       for k, v in dj.items()}
    # 2. graphe d'étapes
    t = time.time()
    et = M.etapes(res, p, zones)
    ecrit(OUT / "etapes.json.gz", et)
    rep["etapes"] = dict(arcs=len(et["arcs"]), lieux=len(et["noeuds"]), secondes=round(time.time() - t, 1))
    # 3. M1 (étiquetage exact) selon le mois et le statut des ressources incertaines
    rep["m1"] = []
    sols = {}
    for mois in (1, 4, 7, 10):
        for inc in ("absent", "present"):
            r, s = m1(et, p, mois, inc)
            rep["m1"].append(r)
            sols[(mois, inc)] = s
    # 4. front (arrivée, jours sans eau), prudent, janvier et juillet
    net, b = M.vers_modele(et, p, SARDES, SUSE)
    rep["front"] = {}
    for mois in (1, 7):
        for inc in ("present", "absent"):
            fr = lm.front_rcspp(net, M.scenario(mois, inconnu=inc), b)
            rep["front"][f"{mois}-{inc}"] = [dict(arrivee=s.arrivee, deficit=s.deficit, **M.km_hypothetiques(et, s))
                                             for s in fr]
    # 5. réseau documenté seul (routes du Barrington Atlas et raccordements)
    pd_ = replace(p, classes=("documentée", "raccordement"))
    try:
        et_doc = M.etapes(res, pd_, zones)
        rep["documente_seul"] = [m1(et_doc, pd_, mois, "absent")[0] for mois in (1, 7)]
        rep["documente_seul_dijkstra"] = {x: M.dijkstra_continu(res, pd_, SARDES, SUSE).get(x)
                                          for x in ("faisable", "km", "heures", "jours_continus")}
    except Exception as e:  # noqa: BLE001 — consigné, pas masqué
        rep["documente_seul"] = f"non calculable : {type(e).__name__}: {e}"
    # 6. accord des solveurs
    sans = M.Parametres(autonomie_eau=10_000, autonomie_vivres=10_000, alt_col=1e9)
    net0, b0 = M.vers_modele(et, sans, SARDES, SUSE)
    s0 = lm.etiquetage(net0, M.scenario(4, inconnu="present", s=1.0), b0)
    rep["accord"] = dict(etiquetage_sans_contrainte=s0.arrivee, dijkstra_jours_entiers=dijkstra_etapes(et, SARDES, SUSE),
                         dijkstra_continu_jours=round(dj["temps"]["jours_continus"], 2))
    sref = sols[(1, "absent")]
    if sref.faisable:
        er = reduit(et, sref.arcs)
        netr, br = M.vers_modele(er, p, SARDES, SUSE)
        sc = M.scenario(1, inconnu="absent", horizon=sref.arrivee + 10)
        se, sp = lm.etiquetage(netr, sc, br), lm.plne(netr, sc, br, limite_s=120.0)
        rep["accord"]["instance_reduite"] = dict(lieux=len(er["noeuds"]), arcs=len(er["arcs"]),
                                                 etiquetage=[se.arrivee, se.deficit], plne=[sp.arrivee, sp.deficit],
                                                 plne_statut=sp.statut, plne_s=round(sp.secondes, 1),
                                                 complet=[sref.arrivee, sref.deficit])
    # 7. sensibilité (un paramètre à la fois ; janvier, prudent)
    rep["sensibilite"] = []
    for nom, vals in (("kappa", (0.6, 0.9)), ("h_jour", (6.0, 8.0)), ("phi_hors_route", (0.6, 1.0)),
                      ("autonomie_eau", (2, 5)), ("autonomie_vivres", (10, 30)), ("alt_col", (1800.0, 2600.0))):
        for v in vals:
            q = replace(p, **{nom: v})
            e_ = et if nom in ("autonomie_eau", "autonomie_vivres", "alt_col") else M.etapes(res, q, zones)
            for inc in ("present", "absent"):
                r, _ = m1(e_, q, 1, inc)
                rep["sensibilite"].append(dict(parametre=nom, valeur=v, inconnu=inc, **{k: r.get(k) for k in
                                               ("faisable", "arrivee", "deficit", "km", "part_non_documentee")}))
    # 8. validation : Hérodote (jamais utilisé pour fixer un paramètre)
    lo, hi = (HERODOTE["stades"] * s / 1000 for s in HERODOTE["stade_m"])
    rep["validation"]["km_herodote"] = [round(lo), round(hi)]
    rep["secondes"] = round(time.time() - t0, 1)
    (OUT / "pilote.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("dijkstra", "etapes", "accord")}, ensure_ascii=False, indent=1, default=str)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
