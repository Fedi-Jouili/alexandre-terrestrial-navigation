"""Toute la campagne (334–323) : meilleur ordre des villes et meilleur chemin. Construction, import Neo4j, calcul.

    python tools/build_campagne.py                 # corridors, import idempotent, solutions, contrôles, synthèse
    python tools/build_campagne.py --sans-import   # recalcul des solutions depuis la base déjà importée

Chaîne : extraits d'Arrien vérifiés mot pour mot → lieux Pleiades manquants importés dans Neo4j → lieux relus par
Cypher → corridors de moindre coût sur le relief continu (src/retro/campagne.corridors) → import (GeoParameters,
GeoSegment, GEO_STEP du réseau CAMP-RELIEF ; GeoScenario CAMP-334-323 et son ordre documenté VIA ; TravelObservation
CX…) → solveur alimenté UNIQUEMENT par Cypher (src/graphs/campagne.py) → GeoSolution CAMP:… réécrites dans Neo4j.
Contrôles enregistrés : extraits, exactitude du solveur (recherche locale indépendante), résolution (mailles de 1′
contre 2′ sur huit paires, dont Alexandrie → Siwa dans le désert), accord avec l'optimum des réseaux de tronçons
(hors neige).
Synthèse : results/alexandre/campagne/synthese.json et synthese.csv. Analyse exploratoire : verdict conditionnel.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from src.graphs import campagne as GK  # noqa: E402
from src.graphs.neo4j_client import connect  # noqa: E402
from src.retro import alexandre as A, campagne as K  # noqa: E402

OUT = ROOT / "results" / "alexandre" / "campagne"
TEXTES = ROOT / "Data" / "raw" / "historical_texts"
PLEIADES = ROOT / "Data" / "raw" / "pleiades" / "pleiades-places-latest.csv.gz"
# Paires du contrôle de résolution, et paires communes avec les réseaux des tronçons (solution (a), mois sans neige)
RESOLUTION = [("BAB", "SUS"), ("ALC", "DRA"), ("ORA", "PUR"), ("ILI", "SAR"), ("GAZ", "MEM"), ("BAC", "MAR"),
              ("ECB", "ART"), ("ALE", "SIW")]
TRONCONS = {"A2": ("BAB", "SUS", 11), "A3E": ("DRA", "ALC", 6), "A4": ("ORA", "PUR", 10)}


def pleiades_campagne() -> dict:
    """Lieux Pleiades déclarés (« place ») : titre et coordonnées ; l'emplacement doit être précis."""
    ids = {int(v["place"].split(":")[1]) for v in K.LIEUX.values() if "place" in v}
    p = pd.read_csv(PLEIADES, low_memory=False, usecols=["id", "title", "reprLat", "reprLong", "locationPrecision"])
    p = p[p.id.isin(ids)].set_index("id")
    if set(p.index) != ids:
        raise ValueError(f"lieux Pleiades introuvables : {sorted(ids - set(p.index))}")
    flous = p[p.locationPrecision != "precise"]
    if len(flous):
        raise ValueError(f"emplacement non précis : {flous.title.tolist()}")
    return {f"pleiades:{i}": dict(title=str(r.title), lon=float(r.reprLong), lat=float(r.reprLat))
            for i, r in p.iterrows()}


def construire_corridors(lx: dict) -> dict:
    """Corridors entre lieux uniques (Babylone 331 et 323 : un seul lieu) ; tracé allégé pour l'affichage."""
    coords = {}
    for c in K.ORDRE_DOCUMENTE:
        coords.setdefault(lx[c]["lieu"], (lx[c]["lon"], lx[c]["lat"]))
    t0 = time.perf_counter()
    res = K.corridors(coords)
    arcs = {k: dict(x, trace=K.simplifier(x["coords"])) for k, x in res["arcs"].items()}
    for x in arcs.values():
        del x["coords"]
    return dict(emprise=res["emprise"], maille_arcmin=res["maille_arcmin"], mailles=res["mailles"],
                terre=res["terre"], arcs=arcs, secondes=round(time.perf_counter() - t0, 1), coords=coords)


def controle_resolution(lx: dict, corr: dict) -> list:
    """Même paire, mailles de 1′ (emprise de la paire) contre 2′ (emprise de la campagne) : heures de marche."""
    out = []
    for a, b in RESOLUTION:
        la, lb = lx[a]["lieu"], lx[b]["lieu"]
        fin = K.corridors({la: (lx[a]["lon"], lx[a]["lat"]), lb: (lx[b]["lon"], lx[b]["lat"])}, facteur=2)
        x1, x2 = fin["arcs"][(la, lb)], corr["arcs"][(la, lb)]
        j1, j2 = K.jours(x1["heures_marche"], x1["heures_gue"]), K.jours(x2["heures_marche"], x2["heures_gue"])
        out.append(dict(paire=f"{K.LIEUX[a]['nom']} → {K.LIEUX[b]['nom']}", jours_1min=round(j1, 2),
                        jours_2min=round(j2, 2), ecart_pct=round(100 * (j2 - j1) / j1, 1),
                        km_1min=round(x1["km"], 1), km_2min=round(x2["km"], 1)))
    return out


def sensibilite_deserts(lx: dict, corr: dict) -> dict:
    """Test de sensibilité : vitesse × 0,5 dans les déserts (Natural Earth). Mêmes villes, mêmes ordres comparés ;
    on regarde si le verdict (rang et écart par phase, borne libre) change. Ce n'est pas le modèle retenu."""
    sens = K.corridors_sensibilite(corr["coords"])
    lieu = {c: lx[c]["lieu"] for c in K.LIEUX}

    def M_de(arcs):
        return {a: {b: (0.0 if lieu[a] == lieu[b] else K.jours(arcs[(lieu[a], lieu[b])]["heures_marche"],
                                                               arcs[(lieu[a], lieu[b])]["heures_gue"]))
                    for b in K.LIEUX} for a in K.LIEUX}
    r0, r1 = K.campagne(M_de(corr["arcs"])), K.campagne(M_de(sens["arcs"]))
    return dict(deserts=sens["deserts"], s=sens["s"],
                phases=[dict(phase=k, rang=r1["phases"][k]["rang"], rang_reference=r0["phases"][k]["rang"],
                             ordres=r1["phases"][k]["n_ordres"], ecart_jours=round(r1["phases"][k]["ecart"], 2),
                             ecart_jours_reference=round(r0["phases"][k]["ecart"], 2),
                             meme_optimum=r1["phases"][k]["optimum"] == r0["phases"][k]["optimum"])
                        for k in K.PHASES],
                trajectoire=round(r1["documente"]["cout"], 2), trajectoire_reference=round(r0["documente"]["cout"], 2),
                par_phases=round(r1["par_phases"]["cout"], 2),
                libre_documente=round(r1["libre"]["cout_documente"], 2),
                libre_optimum=round(r1["libre"]["cout_optimum"], 2), libre_ecart_pct=round(r1["libre"]["ecart_pct"], 2),
                libre_meme_optimum=r1["libre"]["optimum"] == r0["libre"]["optimum"])


def controle_troncons(g, ch: dict) -> list:
    """Accord avec l'optimum (a) des réseaux de tronçons, au même rythme, un mois sans neige (lu dans Neo4j)."""
    M = GK.matrice(ch)
    out = []
    for code, (a, b, mois) in TRONCONS.items():
        r = g.run("MATCH (x:GeoSolution {solution_id:$id}) RETURN x.days AS j, x.km AS km",
                  id=f"ALX-{code}:a:m{mois:02d}:p{int(A.RYTHME_REFERENCE)}")
        if r:
            out.append(dict(troncon=code, paire=f"{K.LIEUX[a]['nom']} → {K.LIEUX[b]['nom']}", mois=mois,
                            jours_reseau=r[0]["j"], km_reseau=r[0]["km"], jours_relief=round(M[a][b], 1),
                            km_relief=round(ch["arcs"][(ch["lieu"][a], ch["lieu"][b])]["km"], 1)))
    return out


def resume(r: dict) -> dict:
    """Synthèse d'un rythme (sans les tableaux de coûts de l'énumération)."""
    ph = {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in r["phases"].items()}
    lb = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r["libre"].items()}
    return dict(trajectoire_documentee=round(r["documente"]["cout"], 2), par_phases=round(r["par_phases"]["cout"], 2),
                sequence_par_phases=r["par_phases"]["sequence"], phases=ph, libre=lb,
                km={k: round(v, 1) for k, v in r["km"].items()})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sans-import", action="store_true")
    arg = ap.parse_args()
    K.coherent()
    ok = K.verifier_extraits(TEXTES)
    if not all(ok.values()):
        raise ValueError(f"extraits introuvables mot pour mot : {[k for k, v in ok.items() if not v]}")
    OUT.mkdir(parents=True, exist_ok=True)
    rapport = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), extraits_verifies=len(ok))
    with connect() as g:
        if not arg.sans_import:
            rapport["lieux_crees"] = GK.importer_lieux(g, pleiades_campagne())
            lx = GK.lieux(g)
            corr = construire_corridors(lx)
            print(f"corridors : {len(corr['arcs'])} en {corr['secondes']} s, emprise {corr['emprise']}", flush=True)
            with gzip.open(OUT / "corridors.json.gz", "wt", encoding="utf-8") as h:
                json.dump(dict({k: v for k, v in corr.items() if k not in ("arcs", "coords")},
                               arcs={f"{a}|{b}": x for (a, b), x in corr["arcs"].items()}), h, ensure_ascii=False)
            rapport["controle_resolution"] = res_ = controle_resolution(lx, corr)
            print(pd.DataFrame(res_).to_string(), flush=True)
            rapport["sensibilite_deserts"] = sd = sensibilite_deserts(lx, corr)
            print(pd.DataFrame(sd["phases"]).to_string(), "\n", {k: v for k, v in sd.items() if k != "phases"},
                  flush=True)
            params = dict(pace_reference=A.RYTHME_REFERENCE, hours=K.H_JOUR, kappa_build=A.KAPPA_CONSTRUCTION,
                          offroad=K.PHI_HORS_ROUTE, ford_hours=K.GUE_H, cell_arcmin=corr["maille_arcmin"],
                          extent=list(corr["emprise"]), cells=corr["mailles"], land_cells=corr["terre"],
                          build_seconds=corr["secondes"],
                          pace_source="Scheidel 2015 (ORBIS) : 30 km/j, « armies on the march »",
                          dem="GMTED2010 mea 30″ agrégé à 2′", tobler="6·exp(−3,5·|s+0,05|) km/h",
                          rivers="Natural Earth 1:10 m, rang ≤ 5, tracé fermé (4-connexe)", ready=True,
                          nature="relief continu de toute la campagne (analyse rétrospective exploratoire)",
                          # contrôle de résolution (mailles de 1′ contre 2′), relu par le tableau de bord
                          check_pairs=[r["paire"] for r in res_], check_days_1min=[r["jours_1min"] for r in res_],
                          check_days_2min=[r["jours_2min"] for r in res_],
                          check_gap_pct=[r["ecart_pct"] for r in res_],      # sur les durées non arrondies
                          # test de sensibilité des déserts (vitesse × 0,5), relu par le tableau de bord
                          desert_factor=sd["s"], desert_names=sd["deserts"],
                          desert_phase_rank=[p["rang"] for p in sd["phases"]],
                          desert_phase_gap_days=[p["ecart_jours"] for p in sd["phases"]],
                          desert_phase_same_optimum=[p["meme_optimum"] for p in sd["phases"]],
                          desert_trajectory_days=sd["trajectoire"], desert_phases_days=sd["par_phases"],
                          desert_free_documented_days=sd["libre_documente"], desert_free_optimum_days=sd["libre_optimum"],
                          desert_free_same_optimum=sd["libre_meme_optimum"])
            rapport["import"] = dict(GK.importer_corridors(g, corr["arcs"], params), **GK.importer_scenario(g, lx))
            rapport["construction"] = dict(emprise=corr["emprise"], maille_arcmin=corr["maille_arcmin"],
                                           mailles=corr["mailles"], corridors=len(corr["arcs"]),
                                           secondes=corr["secondes"])
        ch = GK.charger(g)
        t0 = time.perf_counter()
        res = GK.resoudre(g, ch=ch)
        rapport["calcul_s"] = round(time.perf_counter() - t0, 1)
        rapport["solutions_ecrites"] = GK.ecrire(g, GK.lignes_solutions(res))
        rapport["controle_troncons"] = controle_troncons(g, ch)
        rapport["rythmes"] = {str(int(p)): resume(r) for p, r in res["rythmes"].items()}
        rapport["neo4j"] = GK.inventaire(g)
    if arg.sans_import:
        ancien = OUT / "synthese.json"
        if ancien.exists():
            prec = json.loads(ancien.read_text(encoding="utf-8"))
            for k in ("lieux_crees", "import", "construction", "controle_resolution", "sensibilite_deserts"):
                if k in prec:
                    rapport[k] = prec[k]
    (OUT / "synthese.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str),
                                       encoding="utf-8")
    lignes = []
    for p, r in rapport["rythmes"].items():
        lignes.append(dict(rythme_kmj=p, variante="trajectoire documentée", jours=r["trajectoire_documentee"],
                           km=r["km"]["documente"]))
        lignes.append(dict(rythme_kmj=p, variante="meilleur ordre par phases", jours=r["par_phases"],
                           km=r["km"]["par_phases"]))
        lignes.append(dict(rythme_kmj=p, variante="ordre libre : ordre documenté", jours=r["libre"]["cout_documente"],
                           km=r["km"]["libre_documente"]))
        lignes.append(dict(rythme_kmj=p, variante="ordre libre : meilleur ordre", jours=r["libre"]["cout_optimum"],
                           km=r["km"]["libre_optimum"]))
        for k, ph in r["phases"].items():
            lignes.append(dict(rythme_kmj=p, variante=f"{k} {ph['nom']}", jours=ph["cout_documente"],
                               jours_optimum=ph["cout_optimum"], rang=ph["rang"], ordres=ph["n_ordres"]))
    pd.DataFrame(lignes).to_csv(OUT / "synthese.csv", index=False)
    r30 = rapport["rythmes"]["30"]
    print(json.dumps(dict(trajectoire=r30["trajectoire_documentee"], par_phases=r30["par_phases"],
                          libre=[r30["libre"]["cout_documente"], r30["libre"]["cout_optimum"]],
                          troncons=rapport["controle_troncons"], neo4j=rapport["neo4j"]), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
