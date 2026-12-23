"""Harmonisation des données de l'extension géographique : Data/raw/ → Data/processed/geo/.

    python tools/prepare_geo_data.py

Sorties (WGS 84, EPSG:4326 ; provenance dans Data/processed/geo/provenance.json) :
- zone_etude.gpkg               emprise, empire d'Alexandre et empire perse (AWMC), régions d'analyse
- lieux_pleiades_zone.gpkg      lieux Pleiades de la zone, compatibilité chronologique, statut
- periodes_pleiades.csv         bornes des périodes (vocabulaire Pleiades)
- routes_antiques.gpkg          routes AWMC (Barrington), Itiner-e (romain), ORBIS (romain modélisé)
- hydrographie_hydrorivers.gpkg tronçons HydroRIVERS de débit moyen ≥ 1 m³/s
- relief_gmted2010_1min.tif     GMTED2010 agrégé à 1′
- mnt_gmted_vs_copernicus.csv   contrôle du MNT sur 12 dalles
- climat_power_grille.parquet   NASA POWER, normales mensuelles 2001–2025
- climat_worldclim_points.parquet  WorldClim 2.1 aux points POWER (NON redistribuable : exclu du dépôt Git)
- observations_antiques.csv     distances, durées, unités, relais (passages vérifiés)
- neo4j/*.csv, neo4j/geo_import.cypher  fichiers d'import PRÉPARÉS (non importés) et contrôles
Les données brutes ne sont jamais modifiées.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from src.geodata import harmonise as H  # noqa: E402
from src.geodata import neo4j_geo as N  # noqa: E402
from src.geodata import textes as T  # noqa: E402

OUT = H.OUT
warnings.filterwarnings("ignore", message=".*GeoSeries.notna.*")


def gpkg(couches: dict, nom: str) -> dict:
    p = OUT / nom
    if p.exists():
        p.unlink()                                # sortie dérivée, entièrement régénérée par ce script
    for c, g in couches.items():
        g.to_file(p, layer=c, driver="GPKG", engine="pyogrio")
    return {f"{nom}:{c}": len(g) for c, g in couches.items()}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sorties: dict = {}
    sorties |= gpkg(H.zone_etude(), "zone_etude.gpkg")
    per = H.periodes_pleiades()
    per.to_csv(OUT / "periodes_pleiades.csv", index=False)
    sorties["periodes_pleiades.csv"] = len(per)
    lieux = H.lieux_pleiades()
    sorties |= gpkg({"lieux": lieux}, "lieux_pleiades_zone.gpkg")
    routes = H.routes_awmc()
    couches = {"awmc_barrington": routes}
    noeuds, aretes = H.orbis()
    couches |= {"orbis_noeuds": noeuds, "orbis_aretes": aretes}
    sorties["orbis_noeuds_sans_coordonnees"] = aretes.attrs["noeuds_sans_coordonnees"]
    if H.ITINERE.exists():
        couches["itinere"] = H.routes_itinere()
    sorties |= gpkg(couches, "routes_antiques.gpkg")
    if all((H.HYDRO / f"HydroRIVERS_v10_{r}_shp.zip").exists() for r in ("eu", "as")):
        riv = H.rivieres()
        sorties |= gpkg({"hydrorivers": riv}, "hydrographie_hydrorivers.gpkg")
        sorties["hydrorivers_avant_filtre"] = riv.attrs["n_avant_filtre"]
    g = H.relief_minute()
    H.ecrire_geotiff(OUT / "relief_gmted2010_1min.tif", g["z"], g["ouest"], g["nord"], g["pas"])
    sorties["relief_gmted2010_1min.tif"] = list(g["z"].shape)
    mnt = H.comparer_mnt()
    mnt.to_csv(OUT / "mnt_gmted_vs_copernicus.csv", index=False)
    sorties["mnt_gmted_vs_copernicus.csv"] = len(mnt)
    power = H.climat_power()
    power.to_parquet(OUT / "climat_power_grille.parquet", index=False)
    sorties["climat_power_grille.parquet"] = len(power)
    if all((H.WORLDCLIM / f"wc2.1_10m_{v}.zip").exists() for v in ("prec", "tmin", "tmax")):
        wc = H.climat_worldclim_aux_points(power)
        wc.to_parquet(OUT / "climat_worldclim_points.parquet", index=False)
        sorties["climat_worldclim_points.parquet"] = len(wc)
    obs = pd.DataFrame(T.observations())
    for f in {*obs.fichier_traduction, *obs.fichier_original} - {""}:
        H.lu(ROOT / f)
    obs.to_csv(OUT / "observations_antiques.csv", index=False)
    sorties["observations_antiques.csv"] = len(obs)
    if not obs.extrait_verifie.all():
        print("ATTENTION : extrait non retrouvé :", obs.loc[~obs.extrait_verifie, "obs_id"].tolist())

    # Neo4j : préparation et contrôles (aucun import)
    src = pd.read_csv(ROOT / "Data" / "metadata" / "sources.csv")
    # WorldClim n'est pas redistribuable : les mailles climatiques exportées pour Neo4j ne portent que POWER (CC BY 4.0)
    tables = N.construire(lieux, routes, obs, power, src[["source_id", "name", "license"]])
    erreurs = N.controler(tables, set(src.source_id))
    d = OUT / "neo4j"
    d.mkdir(exist_ok=True)
    for nom, t in tables.items():
        t.to_csv(d / f"{nom}.csv", index=False)
    (d / "geo_import.cypher").write_text(";\n".join([*N.CONTRAINTES, *N.REQUETES.values(), N.STATUTS_CYPHER]) + ";\n", encoding="utf-8")
    controle = dict(erreurs=erreurs, tables={k: len(v) for k, v in tables.items()},
                    lieux_deja_dans_le_graphe=int(tables["nodes_place"].already_in_graph.sum()),
                    lieux_nouveaux=int((~tables["nodes_place"].already_in_graph).sum()))
    (d / "controle_integrite.json").write_text(json.dumps(controle, indent=1, ensure_ascii=False), encoding="utf-8")
    sorties["neo4j"] = controle["tables"]

    prov = H.provenance(sorties, dict(seuil_debit_m3s=H.SEUIL_DEBIT, agregation_relief="moyenne 2×2 de 30″ → 1′",
                                      worldclim="moyenne des mailles 10′ dans la maille POWER 0,5°×0,625°"))
    (OUT / "provenance.json").write_text(json.dumps(prov, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(sorties, indent=1, ensure_ascii=False))
    print("Contrôle Neo4j :", "aucune erreur" if not erreurs else erreurs)
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
