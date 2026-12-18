"""Enrichissements des jeux de données climat et géographie (après la finalisation du 2026-12-16).

    python tools/enrich_climate_geography.py            # téléchargements journalisés + calculs
    python tools/enrich_climate_geography.py --calculs  # calculs seuls (fichiers bruts déjà présents)
    python tools/enrich_climate_geography.py --pause 65 # reprise lente après un refus HTTP 429 (fichiers présents ignorés)

1. Correction d'altitude des températures : la maille MERRA-2 (≈ 0,5° × 0,625°) a une altitude moyenne (fournie par
   POWER, geometry.coordinates[2]) qui peut différer fortement de celle du point (Copernicus DEM GLO-90). Correction
   par le gradient vertical de l'atmosphère type (−6,5 °C par 1 000 m, ISO 2533 / OACI) : hypothèse déclarée, le
   gradient réel varie (saison, humidité, inversions). Plage de sensibilité : −5 à −8 °C/km.
2. Vent à 2 m (WS2M) et humidité relative (RH2M) : climatologie NASA POWER 2001–2025.
3. Contrôle croisé ERA5 : archive Open-Meteo (modèle era5), 1991–2020, pour les 15 étapes des cas d'étude ; écart
   mensuel de la moyenne des maxima journaliers et des précipitations entre deux réanalyses (incertitude du climat
   MODERNE ; aucune des deux n'est le climat antique).
4. Hydrographie (Natural Earth 10 m, moderne : rivières et axes de lacs, lacs ; AWMC, polygones d'eaux intérieures
   dérivés du Barrington Atlas, ODbL) : distance de chaque étape au cours d'eau
   le plus proche ; cours d'eau coupés par la droite géodésique de chaque arc. Le réseau hydrographique a changé
   depuis l'Antiquité (delta de l'Indus, oueds) : indication géographique, jamais une preuve d'eau disponible.

Règles : fichier brut déjà présent non retéléchargé ; journal Data/metadata/download_log.csv ; échec journalisé ;
aucune valeur inventée ; les tables validées existantes ne sont pas modifiées (nouveaux fichiers seulement).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import fetch_climate_terrain as fct  # noqa: E402  (journal, téléchargement)

RAW = ROOT / "Data" / "raw" / "logistics"
PROC = ROOT / "Data" / "processed"
GRADIENT = -6.5 / 1000          # °C par mètre (atmosphère type)
GRADIENTS_SENS = (-5.0 / 1000, -8.0 / 1000)
POWER_WH = ("https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=WS2M,RH2M"
            "&community=AG&longitude={lon}&latitude={lat}&format=JSON")
ERA5 = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=1991-01-01"
        "&end_date=2020-12-31&daily=temperature_2m_max,precipitation_sum&models=era5&timezone=GMT")
PAUSE = 2.0                     # secondes entre requêtes (--pause N ; Open-Meteo limite le débit : HTTP 429)
MOIS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def telecharger() -> dict:
    pts = pd.read_csv(RAW / "climate" / "points.csv")
    case_pts = set(pd.read_csv(PROC / "case_nodes.csv").point_id)
    ok, fail = 0, []
    jobs = [(f"climate/nasa_power_vent_humidite_{r.point_id}.json", POWER_WH.format(lat=r.lat, lon=r.lon), "nasa_power",
             lambda j: "WS2M" in j["properties"]["parameter"]) for r in pts.itertuples()]
    jobs += [(f"climate/era5_openmeteo_{r.point_id}.json", ERA5.format(lat=r.lat, lon=r.lon), "open_meteo_era5",
              lambda j: len(j.get("daily", {}).get("time", [])) > 10000) for r in pts.itertuples() if r.point_id in case_pts]
    for rel, url, sid, valid in jobs:
        dest = RAW / rel
        if dest.exists():
            continue
        try:
            data = fct.get(url)
            if not valid(json.loads(data)):
                raise ValueError("réponse incomplète")
            dest.write_bytes(data)
            fct.log(sid, url, rel, "Téléchargé et validé", data)
            ok += 1
        except Exception as e:  # noqa: BLE001
            fct.log(sid, url, rel, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
            fail.append(rel)
        time.sleep(PAUSE)
    return dict(telecharges=ok, echecs=fail)


def climat() -> pd.DataFrame:
    cl = pd.read_csv(PROC / "climate_monthly.csv")
    rows = []
    for pid, g in cl.groupby("point_id"):
        j = json.loads((RAW / "climate" / f"nasa_power_{pid}.json").read_text(encoding="utf-8"))
        alt_maille = float(j["geometry"]["coordinates"][2])
        wh_path = RAW / "climate" / f"nasa_power_vent_humidite_{pid}.json"
        wh = json.loads(wh_path.read_text(encoding="utf-8"))["properties"]["parameter"] if wh_path.exists() else None
        for r in g.sort_values("mois").itertuples():
            dz = float(r.altitude_m) - alt_maille
            rows.append(dict(point_id=pid, nom=r.nom, mois=r.mois, altitude_point_m=r.altitude_m,
                             altitude_maille_m=round(alt_maille, 1), ecart_altitude_m=round(dz, 1),
                             tmax_c=r.tmax_c, tmax_corrige_c=round(r.tmax_c + GRADIENT * dz, 2),
                             tmax_corrige_bas_c=round(r.tmax_c + min(GRADIENTS_SENS[0] * dz, GRADIENTS_SENS[1] * dz), 2),
                             tmax_corrige_haut_c=round(r.tmax_c + max(GRADIENTS_SENS[0] * dz, GRADIENTS_SENS[1] * dz), 2),
                             tmin_corrige_c=round(r.tmin_c + GRADIENT * dz, 2),
                             vent_2m_m_s=None if wh is None else wh["WS2M"][MOIS[r.mois - 1]],
                             humidite_rel_pct=None if wh is None else wh["RH2M"][MOIS[r.mois - 1]]))
    out = pd.DataFrame(rows).replace(-999.0, np.nan)
    out["alerte_chaleur_corrigee"] = out.tmax_corrige_c >= 35.0
    out.to_csv(PROC / "climate_enrichment.csv", index=False, encoding="utf-8")
    return out


def era5() -> pd.DataFrame:
    cl = pd.read_csv(PROC / "climate_monthly.csv")
    rows = []
    for f in sorted((RAW / "climate").glob("era5_openmeteo_*.json")):
        pid = f.stem.replace("era5_openmeteo_", "")
        d = json.loads(f.read_text(encoding="utf-8"))["daily"]
        s = pd.DataFrame(d)
        s["time"] = pd.to_datetime(s.time)
        g = s.groupby(s.time.dt.month).agg(tmax=("temperature_2m_max", "mean"), pluie=("precipitation_sum", "mean"))
        for m in range(1, 13):
            p = cl[(cl.point_id == pid) & (cl.mois == m)].iloc[0]
            rows.append(dict(point_id=pid, nom=p.nom, mois=m, tmax_power_c=p.tmax_c, tmax_era5_c=round(float(g.loc[m, "tmax"]), 2),
                             ecart_tmax_c=round(float(g.loc[m, "tmax"]) - p.tmax_c, 2), pluie_power_mm_j=p.pluie_mm_j,
                             pluie_era5_mm_j=round(float(g.loc[m, "pluie"]), 2)))
    out = pd.DataFrame(rows)
    if len(out):
        out.to_csv(PROC / "climate_era5_crosscheck.csv", index=False, encoding="utf-8")
    return out


def hydrographie() -> tuple[pd.DataFrame, pd.DataFrame]:
    import geopandas as gpd
    from pyproj import Geod, Transformer
    from shapely.geometry import LineString, Point
    from shapely.ops import transform
    nat = ROOT / "Data" / "raw" / "natural_earth"
    riv = gpd.read_file(f"zip://{nat / 'ne_10m_rivers_lake_centerlines.zip'}")
    lak = gpd.read_file(f"zip://{nat / 'ne_10m_lakes.zip'}")
    riv = riv.to_crs(4326)
    lak = lak.to_crs(4326)
    awmc = gpd.read_file(ROOT / "Data" / "raw" / "awmc" / "Physical Data__inland_water__inland-water-OSM.geojson").to_crs(4326)
    nodes = pd.read_csv(PROC / "case_nodes.csv")
    legs = pd.read_csv(PROC / "case_legs.csv")
    geod = Geod(ellps="WGS84")

    def nearest(lon, lat, gdf, label):
        box = gdf.cx[lon - 4:lon + 4, lat - 4:lat + 4]
        if box.empty:
            return None, None
        tr = Transformer.from_crs(4326, f"+proj=aeqd +lat_0={lat} +lon_0={lon} +units=m", always_xy=True).transform
        pt = Point(0, 0)
        d = box.geometry.apply(lambda g: transform(tr, g).distance(pt))
        i = d.idxmin()
        return round(float(d.loc[i]) / 1000, 1), str(box.loc[i, label] if label in box.columns and pd.notna(box.loc[i, label]) else "sans nom")
    nrows = []
    for r in nodes.itertuples():
        dr, nr = nearest(r.lon, r.lat, riv, "name")
        dl, nl = nearest(r.lon, r.lat, lak, "name")
        da, ta = nearest(r.lon, r.lat, awmc, "TYPE")
        nrows.append(dict(cas=r.cas, node_id=r.node_id, nom=r.nom, eau_documentee=r.eau, riviere_la_plus_proche=nr,
                          distance_riviere_km=dr, lac_le_plus_proche=nl, distance_lac_km=dl,
                          distance_eau_awmc_km=da, type_eau_awmc=ta))
    pos = nodes.set_index("node_id")
    lrows = []
    for r in legs.itertuples():
        a, b = pos.loc[r.de], pos.loc[r.vers]
        pts = [(a.lon, a.lat)] + geod.npts(a.lon, a.lat, b.lon, b.lat, 60) + [(b.lon, b.lat)]
        line = LineString(pts)
        hit = riv[riv.intersects(line)]
        names = sorted({str(n) for n in hit.get("name", pd.Series(dtype=str)).dropna()})
        lrows.append(dict(cas=r.cas, leg_id=r.leg_id, de=r.de, vers=r.vers, cours_d_eau_coupes=len(hit),
                          noms=";".join(names), distance_orthodromique_km=r.distance_orthodromique_km))
    N, L = pd.DataFrame(nrows), pd.DataFrame(lrows)
    N.to_csv(PROC / "case_hydrography_nodes.csv", index=False, encoding="utf-8")
    L.to_csv(PROC / "case_hydrography_legs.csv", index=False, encoding="utf-8")
    return N, L


def main(argv) -> int:
    global PAUSE
    if "--pause" in argv:
        PAUSE = float(argv[argv.index("--pause") + 1])
    rep = {}
    if "--calculs" not in argv:
        rep["telechargements_de_cette_execution"] = telecharger()
    rep["fichiers_bruts_presents"] = dict(
        vent_humidite=len(list((RAW / "climate").glob("nasa_power_vent_humidite_*.json"))),
        era5=len(list((RAW / "climate").glob("era5_openmeteo_*.json"))))
    c = climat()
    e = era5()
    n, legs_ = hydrographie()
    big = c[c.ecart_altitude_m.abs() >= 500]
    rep.update(points=int(c.point_id.nunique()), points_ecart_altitude_500m=int(big.point_id.nunique()),
               ecart_altitude_max_m=float(c.ecart_altitude_m.abs().max()),
               alertes_chaleur_avant=int((c.tmax_c >= 35).sum()), alertes_chaleur_corrigees=int(c.alerte_chaleur_corrigee.sum()),
               era5_points=int(e.point_id.nunique()) if len(e) else 0,
               era5_ecart_tmax_moyen_c=round(float(e.ecart_tmax_c.mean()), 2) if len(e) else None,
               era5_ecart_tmax_abs_moyen_c=round(float(e.ecart_tmax_c.abs().mean()), 2) if len(e) else None,
               etapes=len(n), etapes_riviere_moins_10km=int((n.distance_riviere_km.fillna(1e9) < 10).sum()),
               etapes_sans_riviere_natural_earth_dans_4_degres=int(n.distance_riviere_km.isna().sum()),
               etapes_eau_awmc_moins_10km=int((n.distance_eau_awmc_km.fillna(1e9) < 10).sum()),
               arcs=len(legs_), arcs_coupant_un_cours_d_eau=int((legs_.cours_d_eau_coupes > 0).sum()))
    (PROC / "climate_geography_enrichment_summary.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str),
                                                                     encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
