"""Préparation des couches de la page « Cartographie et comparaison des trajectoires » (page 18).

    python tools/build_cartographie.py

Le conteneur du tableau de bord n'a ni GeoPandas ni shapely. Tout le traitement géographique est donc fait ici, une
fois, et la page ne lit que du GeoJSON simplifié (Data/processed/cartographie/) :
- land, lakes, rivers  : Natural Earth 10 m (domaine public), découpés à la zone de la campagne et simplifiés ;
- awmc_eau            : eaux intérieures AWMC (dérivées du Barrington Atlas, ODbL) ;
- empires             : étendues des empires perse et d'Alexandre (AWMC, déjà préparées pour l'atlas) ;
- regions_lieux.csv   : région la plus proche de chaque lieu affiché, parmi les étiquettes AWMC « classique ou
                        achéménide » (approximation déclarée, pour le filtre par région) ;
- historique_instantane.json : copie des 5 requêtes historiques, servie seulement si Neo4j est arrêté.
Aucune coordonnée n'est créée : tous les points viennent de Neo4j (Pleiades ou points déclarés des cas d'étude).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point, box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.graphs.neo4j_client import connect  # noqa: E402
from src.maps import carto  # noqa: E402

BBOX = box(18, 18, 82, 46)
FOND = box(0, 5, 100, 60)                       # cadre du fond de carte (terres et mer), plus large que la campagne
NE = ROOT / "Data" / "raw" / "natural_earth"


def ecrire(gdf: gpd.GeoDataFrame, nom: str, tol: float, cols=(), cadre=BBOX) -> int:
    g = gdf.to_crs(4326)
    g["geometry"] = g.geometry.make_valid()                  # géométries sources invalides réparées (sans modifier le brut)
    g = g.clip(cadre)
    g = g[~g.geometry.is_empty & g.geometry.notna()].copy()
    g["geometry"] = g.geometry.simplify(tol, preserve_topology=True)
    g = g[~g.geometry.is_empty][list(cols) + ["geometry"]]
    p = carto.CARTO / f"{nom}.geojson"
    p.write_text(g.to_json(drop_id=True, to_wgs84=True), encoding="utf-8")
    return p.stat().st_size


def main() -> int:
    carto.CARTO.mkdir(parents=True, exist_ok=True)
    tailles = {}
    land = gpd.read_file(f"zip://{NE / 'ne_10m_land.zip'}").to_crs(4326)
    tailles["land"] = ecrire(land, "land", 0.03, cadre=FOND)
    mer = gpd.GeoDataFrame(geometry=[FOND.difference(land.geometry.make_valid().clip(FOND).union_all())], crs=4326)
    tailles["mer"] = ecrire(mer, "mer", 0.03, cadre=FOND)
    tailles["lakes"] = ecrire(gpd.read_file(f"zip://{NE / 'ne_10m_lakes.zip'}"), "lakes", 0.02, ["name"])
    tailles["rivers"] = ecrire(gpd.read_file(f"zip://{NE / 'ne_10m_rivers_lake_centerlines.zip'}"), "rivers", 0.02, ["name"])
    aw = gpd.read_file(ROOT / "Data/raw/awmc/Physical Data__inland_water__inland-water-OSM.geojson")
    aw = aw.rename(columns={"TYPE": "type"})
    aw = aw[aw.to_crs(4326).geometry.make_valid().area >= 0.002]   # plans d'eau de plus de ~20 km² (lisibilité, poids)
    tailles["awmc_eau"] = ecrire(aw, "awmc_eau", 0.015, ["type"])
    emp = gpd.read_file(ROOT / "Data/processed/territories.geojson")
    tailles["empires"] = ecrire(emp, "empires", 0.02, ["couche", "libelle"])

    with connect() as g:
        h = carto.lire_historique(g.driver)
    carto.ecrire_instantane(h)

    # région la plus proche (étiquettes AWMC de l'époque classique ou achéménide) et appartenance à l'empire d'Alexandre
    lab = pd.read_csv(ROOT / "Data/processed/region_labels.csv")
    lab = lab[(lab.type == "région") & (lab.epoque == "classique ou achéménide")].reset_index(drop=True)
    alex = emp[emp.couche == "empire_alexandre"].to_crs(4326).geometry.make_valid().union_all()
    pts = {}
    for e in h["evenements"]:
        if e["lat"] is not None:
            pts[e["place_id"]] = (e["lieu"], e["lat"], e["lon"])
    for r in h["itineraires"]:
        pts[r["de_id"]] = (r["de"], r["lat_de"], r["lon_de"])
        pts[r["vers_id"]] = (r["vers"], r["lat_vers"], r["lon_vers"])
    rows = []
    for pid, (nom, lat, lon) in pts.items():
        d = np.hypot((lab.lon - lon) * np.cos(np.radians(lat)), lab.lat - lat) * 111.2
        i = int(np.argmin(d))
        rows.append(dict(place_id=pid, lieu=nom, region=lab.nom[i], distance_etiquette_km=round(float(d[i]), 1),
                         dans_empire_alexandre=bool(alex.contains(Point(lon, lat)))))
    pd.DataFrame(rows).to_csv(carto.CARTO / "regions_lieux.csv", index=False, encoding="utf-8")
    ctl = carto.controles_historiques(h)
    S = dict(couches_ko={k: round(v / 1024) for k, v in tailles.items()}, lieux=len(rows), controles=ctl,
             instantane=h["meta"], licences=dict(natural_earth="domaine public", awmc="ODbL-1.0"))
    (carto.CARTO / "build_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(S, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
