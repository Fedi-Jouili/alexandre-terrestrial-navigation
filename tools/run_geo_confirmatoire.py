"""Expériences de l'extension géographique selon experiments/PROTOCOL_geo.md (gelé avant toute exécution confirmatoire).

    python tools/run_geo_confirmatoire.py --essai                 # test de fonctionnement, trajet HORS protocole
    python tools/run_geo_confirmatoire.py S3 S2 S1 X1             # scénarios du protocole (après le gel)

Pour chaque scénario : réseau (lieux attestés compatibles avec 334–323, liaisons à quatre statuts), graphe d'étapes
(élagage exact pour la durée et l'exposition, src/geonet/bicritere.elaguer), exposition (mois secs de Gaussen, WorldClim ; variante POWER), puis, pour chaque jeu de paramètres et chaque
mois de départ (1, 4, 7, 10) : front de Pareto exact (durée, exposition) par programmation dynamique, arrivée au plus tôt
(contrôle indépendant), composition des itinéraires par statut de liaison. Contrôle PLNE ε-contrainte sur une instance
réduite ; test de proportionnalité ; validation par les distances antiques (registre métrologique) ; décisions H1–H5
selon les règles du protocole. Sorties : results/geo/confirmatoire/<scénario>/ et results/geo/confirmatoire/decisions.json.
"""
from __future__ import annotations

import argparse
import dataclasses
import gzip
import gc
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from src.geodata import metrologie as MET  # noqa: E402
from src.geonet import bicritere as B, modele as M, relief as R, reseau as RS  # noqa: E402
from src.logistics import model as lm  # noqa: E402

OUT = ROOT / "results" / "geo" / "confirmatoire"
MOIS = (1, 4, 7, 10)
MARGE = 3.0                                   # emprise = boîte des extrémités ± 3°
BASE = M.Parametres(kappa=0.75, h_jour=7.0, phi_hors_route=0.8, alt_col=2200.0, reseau="N1", seuil_neige=1.0)
S_NEIGE = 0.5
SENSIBILITE = [("kappa", 0.6), ("kappa", 0.9), ("h_jour", 6.0), ("h_jour", 8.0), ("phi_hors_route", 0.6),
               ("phi_hors_route", 1.0), ("alt_col", 1800.0), ("alt_col", 2600.0), ("seuil_neige", 0.5),
               ("seuil_neige", 2.0), ("s", 0.3), ("s", 0.7), ("reseau", "N2"), ("reseau", "N3"), ("source", "power")]
SCENARIOS = {
    "S1": dict(nom="Sardes → Suse", o="pleiades:550867", d="pleiades:912936", horizon=180, type="confirmatoire",
               validation=dict(auteur="Hérodote", stades=13500, ref="Hdt. 5.53 (450 parasanges = 13 500 stades)",
                               jours=90, ref_jours="Hdt. 5.53 : 90 jours, calculés par l'auteur à 150 stades par jour")),
    "S2": dict(nom="Suse → Persépolis", o="pleiades:912936", d="pleiades:922695", horizon=90, type="confirmatoire",
               validation=dict(auteur="Ératosthène (via Strabon)", stades=4200, ref="Strab. 15.3.1 (4 200 stades)")),
    "S3": dict(nom="Éphèse → Sardes", o="pleiades:599612", d="pleiades:550867", horizon=30, type="confirmatoire",
               validation=dict(auteur="Hérodote", stades=540, ref="Hdt. 5.54 (540 stades)", jours=3,
                               ref_jours="Hdt. 5.54 : la route est allongée de 3 jours")),
    "X1": dict(nom="Hécatompylos ? → Alexandrie d'Arie", o="pleiades:942276", d="pleiades:961874", horizon=150,
               type="exploratoire",
               validation=dict(auteur="Ératosthène (via Strabon)", stades=4530, ref="Strab. 11.8.9 (4 530 stades)")),
    # trajet de test HORS protocole (fonctionnement du script avant le gel) : Pergame → Smyrne
    "ESSAI": dict(nom="Pergame → Smyrne (essai technique)", o="pleiades:550812", d="pleiades:550893", horizon=20,
                  type="essai", validation=None),
}


def emprise(o: dict, d: dict) -> tuple:
    return (min(o["lon"], d["lon"]) - MARGE, max(o["lon"], d["lon"]) + MARGE,
            min(o["lat"], d["lat"]) - MARGE, max(o["lat"], d["lat"]) + MARGE)


def coord(pid: str) -> dict:
    import pandas as pd
    p = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", usecols=["id", "reprLat", "reprLong"],
                    low_memory=False)
    r = p[p.id == int(pid.split(":")[1])].iloc[0]
    return dict(lon=float(r.reprLong), lat=float(r.reprLat))


def reseau(code: str, sc: dict, dossier: Path) -> dict:
    f = dossier / "reseau.json.gz"
    if f.exists() and code != "ESSAI":
        with gzip.open(f, "rt", encoding="utf-8") as h:
            res = json.load(h)
        if res.get("gel") == empreinte():
            return res
    e = emprise(coord(sc["o"]), coord(sc["d"]))
    t0 = time.perf_counter()
    res = RS.construire(e, obligatoires=(sc["o"], sc["d"]), selection="protocole", points_eau_fleuves=False)
    assert not res["comptes"]["points_eau"]
    res["gel"] = empreinte() if code != "ESSAI" else None
    print(code, res["comptes"], flush=True)
    res["secondes"] = round(time.perf_counter() - t0, 1)
    f.write_bytes(gzip.compress(json.dumps(res, ensure_ascii=False).encode("utf-8")))
    return res


def empreinte():
    from tools.gel_geo import verifier
    return verifier()


def rejouer(net, sc, b, frac, x):
    arcs = {a.leg_id: a for a in net.arcs}
    u, t, e, w = net.origine, 0, 0, 0
    for leg, depart in zip(x["arcs"], x["departs"], strict=True):
        a = arcs[leg]
        if depart < t or u != a.de or a.ferme(lm.mois_du_jour(sc, depart)):
            raise ValueError("départ ou transition impossible")
        w += depart - t
        t = depart + lm.duree_arc(a, sc, b, depart)
        e += B.exposition(a, frac, sc, b, depart)
        u = a.vers
    if (u, t, e, w) != (net.destination, x["T"], x["E"], x["attente"]) or t > sc.horizon:
        raise ValueError("rejeu incohérent")


def fractions(et: dict, source: str) -> tuple[dict, float]:
    fr, manque = {}, []
    power = B.mois_secs_power(et["zones"]) if source == "power" else None
    for a in et["arcs"]:
        f, m = B.fractions_seches(a["coords"], source, et["zones"], power)
        if all(np.isfinite(f)):
            fr[a["leg_id"]] = f
        manque.append(m)
    return fr, float(np.mean(manque)) if manque else 0.0


def composition(et: dict, arcs: list) -> dict:
    a = {x["leg_id"]: x for x in et["arcs"]}
    km = {s: 0.0 for s in M.STATUTS}
    for leg in arcs:
        for s, v in a[leg]["km_par_statut"].items():
            km[s] += v
    tot = sum(km.values())
    return dict(km=round(tot, 1), km_par_statut={k: round(v, 1) for k, v in km.items()},
                part_par_statut={k: round(v / tot, 4) if tot else None for k, v in km.items()},
                alt_max=max((a[l]["alt_max"] for l in arcs), default=None))


def executer(code: str, sc: dict, p: M.Parametres, s_neige: float, source: str, res: dict, zones: list,
             cache: dict) -> dict:
    cle = (p.kappa, p.h_jour, p.phi_hors_route, p.reseau)                   # le graphe d'étapes ne dépend que de ça
    if cle not in cache:
        t0 = time.perf_counter()
        et = M.etapes(res, p, zones, elaguer_arcs=False)
        cache[cle] = dict(et=et, secondes=round(time.perf_counter() - t0, 1), fr={})
    c = cache[cle]
    if source not in c["fr"]:
        c["fr"][source] = fractions(c["et"], source)
    frac, manque = c["fr"][source]
    valide = dict(c["et"], arcs=[a for a in c["et"]["arcs"] if a["leg_id"] in frac])
    if (p.seuil_neige, source) not in c.setdefault("elague", {}):          # élagage exact (durée, exposition)
        c["elague"][(p.seuil_neige, source)] = B.elaguer(valide, p.seuil_neige, frac)
    et = c["elague"][(p.seuil_neige, source)]
    if p == BASE and s_neige == S_NEIGE and source == "worldclim":
        # Le stockage des fractions par arc reste strictement local.
        with gzip.open(OUT / code / "entrees.json.gz", "wt", encoding="utf-8", compresslevel=2) as h:
            json.dump(dict(et=valide, fractions=frac), h, ensure_ascii=False)
    net, b = M.vers_modele(et, p, sc["o"], sc["d"], cas=code)
    out = dict(exclus_sans_climat=len(c["et"]["arcs"])-len(frac), arcs_etapes=len(c["et"]["arcs"]), arcs_apres_elagage=len(et["arcs"]), noeuds_etapes=len(et["noeuds"]),
               secondes_etapes=c["secondes"], part_sans_climat=round(manque, 4), mois={})
    for mois in MOIS:
        s = M.scenario(mois, horizon=sc["horizon"], s=s_neige, attente=True)
        t0 = time.perf_counter()
        fr = B.front_pd(net, s, b, frac)
        dt = time.perf_counter() - t0
        for x in fr["points"]:
            rejouer(net, s, b, frac, x)
        pts = [dict(departs=x["departs"], T=x["T"], E=x["E"], attente=x["attente"], arcs=x["arcs"], **composition(et, x["arcs"]))
               for x in fr["points"]]
        out["mois"][mois] = dict(points=pts, plus_tot=B.plus_tot(net, s, b), secondes_pd=round(dt, 2))
    print(code, cle, source, p.seuil_neige, p.alt_col, s_neige, len(et["arcs"]), flush=True)
    return out


def plne_reduite(et: dict, sc: dict, p: M.Parametres, frac: dict, points_par_mois: dict, rayon_km: float = 80.0) -> dict:
    """Instance réduite : étapes à moins de rayon_km d'un nœud d'un itinéraire du front ; PD et PLNE y sont comparées."""
    a_by = {a["leg_id"]: a for a in et["arcs"]}
    pos = {n["node_id"]: (n["lon"], n["lat"]) for n in et["noeuds"]}
    proches = set()
    for pts in points_par_mois.values():
        for x in pts:
            for leg in x["arcs"]:
                proches |= {a_by[leg]["de"], a_by[leg]["vers"]}
    proches.update((sc["o"], sc["d"]))
    lon = np.array([pos[k][0] for k in proches])
    lat = np.array([pos[k][1] for k in proches])
    garde = {k for k, (x, y) in pos.items() if np.min(R.haversine(lon, lat, x, y)) <= rayon_km}
    et_r = dict(noeuds=[n for n in et["noeuds"] if n["node_id"] in garde], zones=et["zones"],
                arcs=[a for a in et["arcs"] if a["de"] in garde and a["vers"] in garde])
    net, b = M.vers_modele(et_r, p, sc["o"], sc["d"])
    controles = []
    for mois in (1, 7):
        s = M.scenario(mois, horizon=sc["horizon"], s=S_NEIGE, attente=True)
        fr = B.front_pd(net, s, b, frac)
        for x in fr["points"]:
            rejouer(net, s, b, frac, x)
            r = B.plne_epsilon(net, s, b, frac, x["E"], limite_s=600, borne_rejouee=x["T"])
            print("SCIP", mois, x["T"], x["E"], r, flush=True)
            controles.append(dict(mois=mois, T_pd=x["T"], E_pd=x["E"], **{f"{k}_plne": v for k, v in r.items()},
                                  accord=r["statut"] == "optimal" and (r.get("T"), r.get("E")) == (x["T"], x["E"])))
    return dict(noeuds=len(et_r["noeuds"]), arcs=len(et_r["arcs"]), controles=controles,
                accord=all(c["accord"] for c in controles) and {c["mois"] for c in controles} == {1, 7})


def scenario_complet(code: str) -> dict:
    sc = SCENARIOS[code]
    d = OUT / code
    d.mkdir(parents=True, exist_ok=True)
    res = reseau(code, sc, d)
    zones = M.climat_grille()
    cache: dict = {}
    t0 = time.perf_counter()
    base = executer(code, sc, BASE, S_NEIGE, "worldclim", res, zones, cache)
    sens = []
    ordre = sorted(SENSIBILITE, key=lambda kv: kv[0] in ("kappa","h_jour","phi_hors_route","reseau"))
    for k, v in ordre:
        p, s_neige, src = BASE, S_NEIGE, "worldclim"
        if k == "s":
            s_neige = v
        elif k == "source":
            src = v
        else:
            p = dataclasses.replace(BASE, **{k: v})
        sens.append(dict(parametre=k, valeur=v, **executer(code, sc, p, s_neige, src, res, zones, cache)))
        for key in list(cache):
            if key != (BASE.kappa, BASE.h_jour, BASE.phi_hors_route, BASE.reseau):
                del cache[key]
        gc.collect()
    sens.sort(key=lambda v: SENSIBILITE.index((v["parametre"], v["valeur"])))
    c0 = cache[(BASE.kappa, BASE.h_jour, BASE.phi_hors_route, BASE.reseau)]
    et0 = c0["elague"][(BASE.seuil_neige, "worldclim")]
    frac0 = c0["fr"]["worldclim"][0]
    net0, b0 = M.vers_modele(et0, BASE, sc["o"], sc["d"])
    prop = {m: B.proportionnalite(net0, M.scenario(m, horizon=sc["horizon"], s=S_NEIGE), b0, frac0, k=50) for m in MOIS}
    plne = plne_reduite(et0, sc, BASE, frac0, {m: base["mois"][m]["points"] for m in (1, 7)})
    cont = M.dijkstra_continu(res, BASE, sc["o"], sc["d"])
    distance = M.dijkstra_continu(res, BASE, sc["o"], sc["d"], "distance")
    out = dict(code=code, gel=res["gel"], distance_min_km=distance.get("km"),
               cout_distance_h=distance.get("heures"), cout_min_h=cont.get("heures"), **{k: v for k, v in sc.items()}, emprise=res["emprise"], comptes=res["comptes"],
               secondes_reseau=res.get("secondes"), base=base, sensibilite=sens, proportionnalite=prop, plne=plne,
               dijkstra_continu=dict(faisable=cont.get("faisable"), km=round(cont.get("km", 0), 1),
                                     jours=round(cont.get("jours_continus", 0), 2)),
               secondes_total=round(time.perf_counter() - t0, 1))
    out["validation_resultat"] = valider(out)
    # géométries des itinéraires du front (cas de base) pour les cartes et le tableau de bord
    a_by = {a["leg_id"]: a for a in et0["arcs"]}
    feats = []
    for m in MOIS:
        for i, x in enumerate(base["mois"][m]["points"]):
            coords = []
            for leg in x["arcs"]:
                c = a_by[leg]["coords"]
                coords += c if not coords else c[1:]
            feats.append(dict(type="Feature", geometry=dict(type="LineString", coordinates=coords),
                              properties=dict(scenario=code, mois=m, rang=i, T=x["T"], E_jours=x["E"] / 100,
                                              km=x["km"], **{f"km_{k}": v for k, v in x["km_par_statut"].items()},
                                              nature="simulation civile (calculée), pas un itinéraire attesté")))
    (d / "itineraires.geojson").write_text(json.dumps(dict(type="FeatureCollection", features=feats),
                                                      ensure_ascii=False), encoding="utf-8")
    (d / "resultats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return out


def valider(r: dict) -> dict | None:
    v = r.get("validation")
    if not v:
        return None
    lens = []
    for run in [r["base"], *r["sensibilite"]]:
        for m in MOIS:
            p = run["mois"][m]["points"]
            if p:
                lens.append(p[0]["km"])                                       # itinéraire le plus rapide
    if not lens:
        return dict(faisable=False)
    mod = (min(lens), max(lens))
    out = dict(longueur_modele_km=[round(x, 1) for x in mod], ref=v["ref"])
    for var in ("principal", "etendu"):
        iv = MET.intervalle_km(v["stades"], v["auteur"], var)
        out[var] = dict(intervalle_km=[round(x, 1) for x in iv], recouvrement=bool(mod[0] <= iv[1] and iv[0] <= mod[1]))
    out["ponctuel"] = {k: round(v["stades"] * x / 1000, 1) for k, x in MET.AUTEURS[v["auteur"]]["ponctuel"].items()}
    if v.get("jours"):
        out["duree"] = dict(ref=v["ref_jours"], jours_antiques=v["jours"],
                            jours_modele=[min(run["mois"][m]["points"][0]["T"] for run in [r["base"], *r["sensibilite"]]
                                              for m in MOIS if run["mois"][m]["points"]),
                                          max(run["mois"][m]["points"][0]["T"] for run in [r["base"], *r["sensibilite"]]
                                              for m in MOIS if run["mois"][m]["points"])])
    return out


def decisions(codes: list) -> dict:
    """Décisions H1–H5 selon les règles écrites dans le protocole (§ 7), à partir des résultats enregistrés."""
    out = {}
    for c in codes:
        f = OUT / c / "resultats.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text(encoding="utf-8"))
        runs = [r["base"], *r["sensibilite"]]
        h1 = all(run["mois"][m]["plus_tot"] == (run["mois"][m]["points"][0]["T"] if run["mois"][m]["points"] else None)
                 for run in runs for m in run["mois"]) and r["plne"]["accord"]
        b = r["base"]["mois"]
        mois_2pts = [m for m in b if len(b[m]["points"]) >= 2]
        prop = r["proportionnalite"]
        h2 = dict(mois_avec_front_a_plusieurs_points=mois_2pts,
                  proportionnels=[m for m in prop if prop[m].get("proportionnels")],
                  n_valides={m: prop[m]["n"] for m in prop},
                  accepte=False if not mois_2pts or any(x.get("proportionnels") and x["n"] == 50 for x in prop.values())
                  else (True if all(x["n"] == 50 for x in prop.values()) else None))
        v = r.get("validation_resultat") or {}
        h3 = dict(principal=v.get("principal", {}).get("recouvrement"), etendu=v.get("etendu", {}).get("recouvrement"))
        j, jl = b.get("1") or b.get(1), b.get("7") or b.get(7)
        h4 = None
        if j and jl and j["points"] and jl["points"]:
            h4 = (j["points"][0]["T"], j["points"][0]["arcs"]) != (jl["points"][0]["T"], jl["points"][0]["arcs"])
        n3 = next(s for s in r["sensibilite"] if s["parametre"] == "reseau" and s["valeur"] == "N3")
        h5 = [m for m in b if b[m]["points"] and n3["mois"][m]["points"]
              and n3["mois"][m]["points"][0]["T"] > b[m]["points"][0]["T"]]
        out[c] = dict(type=r["type"], H1_exactitude=h1, H2_non_redondance=h2 if h1 else None,
                      H3_longueurs=h3 if h1 else None, H4_saisonnalite=h4 if h1 else None,
                      H5_statut_liaisons=dict(mois_ou_N3_plus_long=h5, accepte=bool(h5)) if h1 else None)
    (OUT / "decisions.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios", nargs="*")
    ap.add_argument("--essai", action="store_true")
    a = ap.parse_args()
    codes = ["ESSAI"] if a.essai else (a.scenarios or ["S3", "S2", "S1", "X1"])
    if not a.essai:
        print(empreinte(), flush=True)
    for c in codes:
        t0 = time.perf_counter()
        r = scenario_complet(c)
        decisions(["S1", "S2", "S3", "X1"]) if not a.essai else None
        R.masques.cache_clear()
        R.grille.cache_clear()
        gc.collect()
        print(f"{c} terminé en {time.perf_counter() - t0:.0f} s ; validation : {r['validation_resultat']}")
    if not a.essai:
        print(json.dumps(decisions(["S1", "S2", "S3", "X1"]), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
