"""Harmonisation des sources brutes de l'extension géographique (sorties dans Data/processed/geo/).

Conventions communes à toutes les sorties :
- système de coordonnées : WGS 84 géographique (EPSG:4326) ; longueurs géodésiques sur l'ellipsoïde WGS 84 (pyproj) ;
- altitudes en mètres, températures en °C, précipitations en mm/mois (WorldClim) ou mm/jour (POWER), distances en km ;
- chaque ligne porte `source_id` et, quand c'est possible, l'identifiant d'origine ; Data/processed/geo/provenance.json
  liste les fichiers bruts lus (chemin, SHA-256), le script, la date et les paramètres ;
- statut d'incertitude (1 à 7, src/geodata/zone.py) attribué à chaque enregistrement ;
- une valeur absente de la source reste absente (NaN), jamais imputée.
"""
from __future__ import annotations

import json
import re
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.geodata import zone as Z
from src.geodata.collecte import sha256

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "Data" / "raw"
OUT = ROOT / "Data" / "processed" / "geo"
AWMC_ROUTES = RAW / "awmc" / "Cultural-Data__roads__roads.geojson"
AWMC_EMPIRE = RAW / "awmc" / "Cultural-Data__political_shading__alexanders_empire__alexanders_empire.geojson"
AWMC_PERSE = RAW / "awmc" / "Cultural-Data__political_shading__persian_extent__extent_of_the_persian_empire.geojson"
PLEIADES = RAW / "pleiades" / "pleiades-places-latest.csv.gz"
PERIODES_TTL = RAW / "pleiades" / "time-periods.ttl"
_LUS: dict[str, str] = {}                      # fichiers bruts lus pendant l'exécution → SHA-256


def lu(path: Path) -> Path:
    """Enregistre un fichier brut lu (provenance)."""
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    if rel not in _LUS:
        _LUS[rel] = sha256(path)
    return path


def geod_km(geom) -> float:
    """Longueur géodésique (km, WGS 84) d'une ligne ou multiligne."""
    from pyproj import Geod
    return Geod(ellps="WGS84").geometry_length(geom) / 1000.0


def _boite():
    from shapely.geometry import box
    o, e, s, n = Z.EMPRISE
    return box(o, s, e, n)


# ------------------------------------------------------------------------------------------------- zone d'étude
def zone_etude():
    """Couches : emprise, empire d'Alexandre (AWMC), empire perse (AWMC), régions d'analyse (convention)."""
    import geopandas as gpd
    from shapely.geometry import box
    o, e, s, n = Z.EMPRISE
    emp = gpd.read_file(lu(AWMC_EMPIRE))
    per = gpd.read_file(lu(AWMC_PERSE))
    a, b = Z.LIMITES_REGIONS
    regions = gpd.GeoDataFrame(dict(region=list(Z.REGIONS), lon_min=[o, a, b], lon_max=[a, b, e],
                                    statut=[6, 6, 6], definition="convention d'analyse (bandes de longitude)"),
                               geometry=[box(o, s, a, n), box(a, s, b, n), box(b, s, e, n)], crs=Z.CRS)
    emprise = gpd.GeoDataFrame(dict(nom=["zone d'étude"], ouest=[o], est=[e], sud=[s], nord=[n],
                                    definition=["polygone AWMC de l'empire d'Alexandre arrondi, étendu à 76° E"]),
                               geometry=[box(o, s, e, n)], crs=Z.CRS)
    empire = gpd.GeoDataFrame(dict(nom=["empire d'Alexandre (AWMC)"], source_id=["awmc"], statut=[4]),
                              geometry=[emp.union_all()], crs=Z.CRS)
    perse = gpd.GeoDataFrame(dict(nom=["empire perse (AWMC)"], source_id=["awmc"], statut=[4]),
                             geometry=[per.union_all()], crs=Z.CRS)
    return dict(emprise=emprise, empire_alexandre=empire, empire_perse=perse, regions=regions)


# ------------------------------------------------------------------------------------------------- périodes
def periodes_pleiades() -> pd.DataFrame:
    """Bornes (années astronomiques) de chaque période du vocabulaire Pleiades, lues dans time-periods.ttl
    (note skos:scopeNote « … [[début, fin]] », parfois écrite avec un seul crochet fermant)."""
    t = lu(PERIODES_TTL).read_text(encoding="utf-8")
    lignes = []
    for bloc in re.split(r"\n\s*\n", t):
        m = re.match(r"\s*<https?://pleiades\.stoa\.org/vocabularies/([\w\-.]+)> a ", bloc)
        if not m:
            continue
        lab = re.search(r'skos:prefLabel "([^"]*)"', bloc)
        b = re.search(r"\[\[\s*(-?\d+)\s*,\s*(-?\d+)\s*\]", bloc)
        libelle = lab.group(1) if lab else ""
        if b:
            debut, fin, origine = int(b.group(1)), int(b.group(2)), "scopeNote"
        else:
            debut, fin = _bornes_libelle(libelle)
            origine = "libellé" if pd.notna(debut) else "aucune"
        lignes.append(dict(cle=m.group(1), libelle=libelle, debut=debut, fin=fin, origine_bornes=origine))
    return pd.DataFrame(lignes, columns=["cle", "libelle", "debut", "fin", "origine_bornes"]).drop_duplicates("cle")


def _bornes_libelle(libelle: str) -> tuple:
    """Bornes écrites dans le libellé, ex. « Parthian (200 BCE - 224 CE) », « (AD 1200–1300) », « (540–330 BC) »."""
    ordinaux = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
                "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
                "eighteenth", "nineteenth", "twentieth", "twenty-first"]
    s = re.match(r"\s*([a-z\-]+)\s+century\s+(before|of)\s+the\s+common\s+era", libelle.lower())
    if s and s.group(1) in ordinaux:                     # même convention que les lieux Pleiades à clé unique
        k = ordinaux.index(s.group(1)) + 1
        if s.group(2) == "before":
            return -100 * k, -100 * (k - 1) - 1
        return (1, 99) if k == 1 else (100 * (k - 1), 100 * k - 1)
    m = re.search(r"\((?:[^():;]*[:;]\s*)?(AD\s*)?(?:ca\.?\s*)?(\d{1,5})\s*(BCE|BC|CE|AD)?\s*[–\-]\s*(AD\s*)?"
                  r"(\d{1,5})\s*(BCE|BC|CE/AD|CE|AD)?\s*\)", libelle)
    if not m:
        return np.nan, np.nan
    m = list(m.groups())
    m[5] = "CE" if m[5] == "CE/AD" else m[5]
    m = tuple(m)
    ad1, a, e1, ad2, b, e2 = m
    ere2 = "CE" if (ad2 or e2 in ("CE", "AD")) else ("BC" if e2 in ("BC", "BCE") else ("CE" if ad1 else None))
    ere1 = "CE" if (ad1 or e1 in ("CE", "AD")) else ("BC" if e1 in ("BC", "BCE") else ere2)
    if ere1 is None or ere2 is None:
        return np.nan, np.nan
    debut, fin = (-int(a) if ere1 == "BC" else int(a)), (-int(b) if ere2 == "BC" else int(b))
    return (debut, fin) if debut <= fin else (np.nan, np.nan)


def lieux_pleiades():
    """Lieux Pleiades de la zone d'étude (coordonnées représentatives), avec compatibilité chronologique."""
    import geopandas as gpd
    o, e, s, n = Z.EMPRISE
    p = pd.read_csv(lu(PLEIADES), low_memory=False,
                    usecols=["id", "title", "reprLat", "reprLong", "featureTypes", "timePeriodsKeys",
                             "locationPrecision", "minDate", "maxDate", "connectsWith"])
    p = p[p.reprLong.between(o, e) & p.reprLat.between(s, n)].copy()
    bornes = periodes_pleiades().set_index("cle")
    a0, a1 = Z.ALEXANDRE

    def compat(keys):
        ks = [k for k in str(keys).split(",") if k and k != "nan"]
        if not ks:
            return "période inconnue", ""
        connus = [k for k in ks if k in bornes.index and pd.notna(bornes.loc[k, "debut"])]
        if not connus:
            return "période inconnue", ""
        rec = [k for k in connus if bornes.loc[k, "debut"] <= a1 and bornes.loc[k, "fin"] >= a0]
        if rec:
            return "compatible", ",".join(rec)
        if all(bornes.loc[k, "fin"] < a0 for k in connus):
            return "antérieure seulement", ""
        if all(bornes.loc[k, "debut"] > a1 for k in connus):
            return "postérieure seulement", ""
        return "antérieure et postérieure (continuité non attestée)", ""

    c = [compat(k) for k in p.timePeriodsKeys]
    p["compat_alexandre"], p["periodes_compatibles"] = [x[0] for x in c], [x[1] for x in c]
    p["place_id"] = "pleiades:" + p.id.astype(str)
    p["region"] = [Z.region(x) for x in p.reprLong]
    p["statut"] = [Z.statut_attestation(x) for x in p.compat_alexandre]
    p["incertitude_geo"] = p.locationPrecision.map({"precise": "précise", "rough": "approximative",
                                                    "related": "liée à un autre lieu", "unlocated": "non localisée"})
    p["source_id"] = "pleiades"
    p = p.rename(columns={"title": "nom", "reprLong": "lon", "reprLat": "lat", "featureTypes": "types",
                          "timePeriodsKeys": "periodes", "locationPrecision": "precision",
                          "minDate": "date_min", "maxDate": "date_max", "connectsWith": "connecte_a"})
    cols = ["place_id", "nom", "lon", "lat", "precision", "incertitude_geo", "types", "periodes", "date_min",
            "date_max", "compat_alexandre", "periodes_compatibles", "region", "statut", "connecte_a", "source_id"]
    return gpd.GeoDataFrame(p[cols].reset_index(drop=True), geometry=gpd.points_from_xy(p.lon, p.lat), crs=Z.CRS)


# ------------------------------------------------------------------------------------------------- routes
def routes_awmc():
    """Routes du Barrington Atlas (AWMC) découpées à la zone d'étude, périodes décodées."""
    import geopandas as gpd
    r = gpd.read_file(lu(AWMC_ROUTES))
    r = r[r.geometry.notna()]
    r = r[~r.geometry.is_empty].copy()
    r["geometrie_valide"] = r.geometry.is_valid
    r = r.clip(_boite())
    r = r[~r.geometry.is_empty].explode(index_parts=False).reset_index(names="awmc_index")
    dec = [Z.periodes_barrington(x) for x in r.timeperiod]
    r["periodes"] = [",".join(sorted(d[0])) for d in dec]
    r["periode_incertaine"] = [d[1] for d in dec]
    r["compat_alexandre"] = [Z.compatibilite_alexandre(d[0]) for d in dec]
    r["statut"] = [Z.statut_attestation(x) for x in r.compat_alexandre]
    r["majeure"] = r.Major_or_M.map({"1": True, "0": False, 1: True, 0: False}).astype("boolean")
    r["trace_connu"] = r.Known_or_a.map({"1": True, "0": False, 1: True, 0: False}).astype("boolean")
    r["km"] = [geod_km(g) for g in r.geometry]
    r["region"] = [Z.region(g.centroid.x) for g in r.geometry]
    r["route_id"] = [f"awmc:{i}:{k}" for k, i in enumerate(r.awmc_index)]
    r["source_id"] = "awmc"
    r = r.rename(columns={"Source": "carte_barrington", "Name": "nom", "timeperiod": "code_periode"})
    cols = ["route_id", "awmc_index", "nom", "carte_barrington", "code_periode", "periodes", "periode_incertaine",
            "compat_alexandre", "statut", "majeure", "trace_connu", "km", "region", "geometrie_valide", "source_id",
            "geometry"]
    return r[cols]


# ------------------------------------------------------------------------------------------------- relief
def relief_minute():
    """GMTED2010 (moyenne 30″) agrégé en mailles de 1′ sur la zone d'étude (lignes du nord au sud)."""
    from src.geonet.relief import DEM, grille
    for f in sorted(DEM.glob("*.tif")):
        lu(f)
    return grille(*Z.EMPRISE, 2)


def ecrire_geotiff(path: Path, z: np.ndarray, ouest: float, nord: float, pas: float, nodata: float = -32768.0):
    """GeoTIFF float32 géoréférencé (EPSG:4326, PixelIsArea) écrit avec Pillow (balises GeoTIFF 33550, 33922, 34735)."""
    from PIL import Image, TiffImagePlugin, TiffTags
    a = np.where(np.isfinite(z), z, nodata).astype(np.float32)
    im = Image.fromarray(a, mode="F")
    ifd = TiffImagePlugin.ImageFileDirectory_v2()
    ifd[33550] = (pas, pas, 0.0)
    ifd.tagtype[33550] = TiffTags.DOUBLE
    ifd[33922] = (0.0, 0.0, 0.0, ouest, nord, 0.0)
    ifd.tagtype[33922] = TiffTags.DOUBLE
    ifd[34735] = (1, 1, 0, 3, 1024, 0, 1, 2, 1025, 0, 1, 1, 2048, 0, 1, 4326)
    ifd.tagtype[34735] = TiffTags.SHORT
    ifd[42113] = str(nodata)
    ifd.tagtype[42113] = TiffTags.ASCII
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, tiffinfo=ifd, compression="tiff_adobe_deflate")


def lire_geotiff(path: Path) -> dict:
    """Lecture d'un GeoTIFF nord-ouest (balises 33550 / 33922) : tableau et géoréférencement."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(path) as im:
        tags = im.tag_v2
        a = np.asarray(im, dtype=np.float32)
        sx, sy = tags[33550][:2]
        tp = tags[33922]
        nodata = tags.get(42113)
    if nodata is not None:
        a = np.where(a == float(str(nodata).strip("\x00 ")), np.nan, a)
    return dict(z=a, ouest=tp[3] - tp[0] * sx, nord=tp[4] + tp[1] * sy, pas_x=sx, pas_y=sy)


# ------------------------------------------------------------------------------------------------- climat
POWER_DIR = RAW / "logistics" / "climate" / "grille"
MOIS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def climat_power() -> pd.DataFrame:
    """Climatologie NASA POWER (2001–2025) sur la grille de 2° : format long (un point × mois × variable)."""
    lignes = []
    for f in sorted(POWER_DIR.glob("power_clim_*.json")):
        d = json.loads(lu(f).read_text(encoding="utf-8"))
        lon, lat = d["geometry"]["coordinates"][:2]
        if not (Z.EMPRISE[0] <= lon <= Z.EMPRISE[1] and Z.EMPRISE[2] <= lat <= Z.EMPRISE[3]):
            continue
        fill = d.get("header", {}).get("fill_value", -999.0)
        for var, vals in d["properties"]["parameter"].items():
            for i, m in enumerate(MOIS, start=1):
                v = vals.get(m)
                lignes.append(dict(lat=lat, lon=lon, mois=i, variable=var,
                                   valeur=np.nan if v is None or v == fill else float(v),
                                   unite={"T2M": "°C", "PRECTOTCORR": "mm/jour", "PRECSNOLAND": "mm/jour"}.get(var, ""),
                                   source_id="nasa_power_grille", periode="2001-2025", statut=3))
    return pd.DataFrame(lignes)


WORLDCLIM = RAW / "logistics" / "climate" / "worldclim"


def worldclim_mois(variable: str, mois: int) -> dict:
    """Une grille mensuelle WorldClim 2.1 (10′) lue dans l'archive brute, recadrée sur la zone d'étude."""
    from PIL import Image
    zp = lu(WORLDCLIM / f"wc2.1_10m_{variable}.zip")
    nom = f"wc2.1_10m_{variable}_{mois:02d}.tif"
    with zipfile.ZipFile(zp) as z, z.open(nom) as h:
        import io
        im = Image.open(io.BytesIO(h.read()))
        nodata = float(str(im.tag_v2.get(42113)).strip("\x00 "))  # GDAL_NODATA : −32768 (prec), −3,4e38 (tmin, tmax)
        a = np.asarray(im, dtype=np.float32)
    a = np.where((a == np.float32(nodata)) | (a < -1e30), np.nan, a)          # mer et terres sans donnée
    pas = 1 / 6
    o, e, s, n = Z.EMPRISE
    r0, r1 = round((90 - n) / pas), round((90 - s) / pas)
    c0, c1 = round((o + 180) / pas), round((e + 180) / pas)
    return dict(z=a[r0:r1, c0:c1], ouest=o, nord=n, pas=pas)


def climat_worldclim_aux_points(points: pd.DataFrame) -> pd.DataFrame:
    """WorldClim échantillonné aux points de la grille POWER : moyenne des mailles de 10′ dans la maille native POWER
    (0,5° × 0,625° centrée sur le point) — comparaison à résolution commune."""
    lignes = []
    for var, unite in (("prec", "mm/mois"), ("tmin", "°C"), ("tmax", "°C")):
        for m in range(1, 13):
            g = worldclim_mois(var, m)
            z = g["z"]
            for lat, lon in points[["lat", "lon"]].drop_duplicates().itertuples(index=False):
                r0 = int(np.floor((g["nord"] - (lat + 0.25)) / g["pas"]))
                r1 = int(np.ceil((g["nord"] - (lat - 0.25)) / g["pas"]))
                c0 = int(np.floor((lon - 0.3125 - g["ouest"]) / g["pas"]))
                c1 = int(np.ceil((lon + 0.3125 - g["ouest"]) / g["pas"]))
                bloc = z[max(r0, 0):max(r1, 0), max(c0, 0):max(c1, 0)]
                n_ok = int(np.isfinite(bloc).sum())
                lignes.append(dict(lat=lat, lon=lon, mois=m, variable=var,
                                   valeur=float(np.nanmean(bloc)) if n_ok else np.nan, unite=unite,
                                   n_mailles_terre=n_ok, source_id="worldclim_21", periode="1970-2000", statut=3))
    return pd.DataFrame(lignes)


# ------------------------------------------------------------------------------------------------- provenance
def provenance(sorties: dict, parametres: dict) -> dict:
    return dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), script="tools/prepare_geo_data.py",
                module="src/geodata/harmonise.py", crs=Z.CRS, emprise=list(Z.EMPRISE),
                limites_regions=list(Z.LIMITES_REGIONS), parametres=parametres,
                fichiers_bruts=dict(sorted(_LUS.items())), sorties=sorties)


# ------------------------------------------------------------------------------------------------- ORBIS
ORBIS = RAW / "logistics" / "orbis"


def orbis():
    """ORBIS v2 (réseau romain modélisé, v. 200 apr. J.-C.) : nœuds et arêtes touchant la zone d'étude.
    Attention : dans orbis_nodes_0514.csv, la colonne « x » contient la LATITUDE et « y » la LONGITUDE (vérifié :
    Roma x = 41,892, y = 12,486). Les arêtes n'ont pas de géométrie : segment droit entre les nœuds (représentation)."""
    import geopandas as gpd
    from shapely.geometry import LineString
    n = pd.read_csv(lu(ORBIS / "orbis_nodes_0514.csv")).rename(columns={"x": "lat", "y": "lon", "label": "nom"})
    e = pd.read_csv(lu(ORBIS / "orbis_edges_0514.csv"))
    o, es, s, no = Z.EMPRISE
    # (0, 0) est un marqueur de localisation manquante dans ce corpus romain.
    invalide = ~n.lat.between(-90, 90) | ~n.lon.between(-180, 180)
    sentinelle = n.lat.eq(0) & n.lon.eq(0)
    sans_coord = set(n.loc[invalide | sentinelle, "id"])
    n["dans_zone"] = n.lon.between(o, es) & n.lat.between(s, no)
    zone_ids = set(n.id[n.dans_zone])
    e = e[(e.source.isin(zone_ids) | e.target.isin(zone_ids)) & ~e.source.isin(sans_coord)
          & ~e.target.isin(sans_coord)].merge(
        n[["id", "lat", "lon"]].add_prefix("a_"), left_on="source", right_on="a_id").merge(
        n[["id", "lat", "lon"]].add_prefix("b_"), left_on="target", right_on="b_id")
    from src.geonet.relief import haversine
    e["km_orthodromique"] = haversine(e.a_lon, e.a_lat, e.b_lon, e.b_lat)
    e["sinuosite"] = e.km / e.km_orthodromique
    e["km_par_jour"] = e.km / e.days
    e["edge_id"] = [f"orbis:{a}-{b}-{t}" for a, b, t in zip(e.source, e.target, e.type)]
    e["source_id"], e["periode"], e["statut"] = "orbis_v2", "romaine (v. 200 apr. J.-C.)", 5
    e["geometrie"] = "segment droit entre nœuds (géométrie non fournie par ORBIS)"
    aretes = gpd.GeoDataFrame(e.drop(columns=["a_id", "b_id"]), geometry=[LineString([(a, b), (c, d)]) for a, b, c, d
                              in zip(e.a_lon, e.a_lat, e.b_lon, e.b_lat)], crs=Z.CRS)
    nz = n[n.dans_zone | n.id.isin(set(e.source) | set(e.target))].copy()
    nz["region"] = [Z.region(x) for x in nz.lon]
    nz["source_id"], nz["statut"] = "orbis_v2", 2
    noeuds = gpd.GeoDataFrame(nz, geometry=gpd.points_from_xy(nz.lon, nz.lat), crs=Z.CRS)
    aretes.attrs["noeuds_sans_coordonnees"] = len(sans_coord)
    aretes.attrs["sentinelles_orbis"] = int(sentinelle.sum())
    return noeuds, aretes


# ------------------------------------------------------------------------------------------------- Itiner-e
ITINERE = RAW / "roads" / "itiner_e" / "itinere_roads.gpkg"


def routes_itinere():
    """Itiner-e (routes de l'Empire romain, v. 300 av.–300 apr. J.-C., version statique 2024) dans la zone d'étude."""
    import geopandas as gpd
    import pyogrio
    import shapely
    couche = pyogrio.list_layers(lu(ITINERE))[0][0]
    r = gpd.read_file(ITINERE, layer=couche)                  # EPSG:3395 (Mercator), lignes 3D
    r = r[r.geometry.notna()]
    r = r[~r.geometry.is_empty].copy()
    r["geometry"] = shapely.force_2d(r.geometry.values)
    r = r.to_crs(Z.CRS)
    r["geometrie_valide"] = r.geometry.is_valid
    r = r.clip(_boite())
    r = r[~r.geometry.is_empty].copy()
    r["km"] = [geod_km(g) for g in r.geometry]
    r["region"] = [Z.region(g.centroid.x) for g in r.geometry]
    r["source_id"], r["periode"] = "itiner_e", "romaine (v. 300 av.–300 apr. J.-C.)"
    r["statut"] = 2
    r = r.rename(columns={"Segment_s": "certitude", "Type": "type_route", "Name": "nom"})
    return r.reset_index(drop=True)


# ------------------------------------------------------------------------------------------------- hydrographie
HYDRO = RAW / "hydrography" / "hydrorivers"
SEUIL_DEBIT = 1.0                                     # m³/s, débit moyen modélisé (DIS_AV_CMS)


def rivieres():
    """HydroRIVERS v1.0 (régions eu et as) dans la zone d'étude, tronçons de débit moyen ≥ SEUIL_DEBIT m³/s.
    Hydrographie MODERNE dérivée de SRTM et d'un modèle de débit (statut 3/4) : ni le tracé ni le débit antiques."""
    import geopandas as gpd
    parts = []
    for reg in ("eu", "as"):
        zp = lu(HYDRO / f"HydroRIVERS_v10_{reg}_shp.zip")
        with zipfile.ZipFile(zp) as z:
            shp = next(x for x in z.namelist() if x.endswith(".shp"))
        g = gpd.read_file(f"zip://{zp.as_posix()}!{shp}",
                          bbox=(Z.EMPRISE[0], Z.EMPRISE[2], Z.EMPRISE[1], Z.EMPRISE[3]))
        g["region_hydrosheds"] = reg
        parts.append(g)
    r = pd.concat(parts, ignore_index=True)
    r = gpd.GeoDataFrame(r, geometry="geometry", crs=parts[0].crs)
    r = r.drop_duplicates("HYRIV_ID")
    tot = len(r)
    r = r[r.DIS_AV_CMS >= SEUIL_DEBIT].copy()
    r["region"] = [Z.region(g.centroid.x) for g in r.geometry]
    r["source_id"], r["statut"] = "hydrorivers", 3
    r.attrs["n_avant_filtre"] = tot
    return r


# ------------------------------------------------------------------------------------------------- MNT
COPERNICUS = RAW / "dem" / "copernicus_glo90"


def lire_copernicus(path: Path) -> dict:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(lu(path)) as im:
        a = np.asarray(im, dtype=np.float32)
        tags = im.tag_v2
        sx, sy = tags[33550][:2]
        tp = tags[33922]
    return dict(z=a, ouest=tp[3] - tp[0] * sx, nord=tp[4] + tp[1] * sy, pas_x=sx, pas_y=sy)


def comparer_mnt() -> pd.DataFrame:
    """Copernicus GLO-90 (3″, DSM 2011–2015) agrégé à 30″ et comparé à GMTED2010 (moyenne 30″), dalle par dalle.
    Les deux modèles sont modernes ; Copernicus sert ici de référence plus fine, pas de vérité antique.
    Les COG Copernicus sont en PixelIsPoint (point de calage au centre du premier pixel) : les blocs de 10 × 10 pixels
    sont décalés d'un demi-pixel de 3″ (≈ 46 m) par rapport aux mailles GMTED de 30″ (≈ 926 m), écart négligé."""
    from src.geonet.relief import DEM, _tuile
    from PIL import Image
    lignes = []
    for f in sorted(COPERNICUS.glob("Copernicus_DSM_COG_30_*.tif")):
        c = lire_copernicus(f)
        z = c["z"]
        h, w = z.shape
        fy, fx = round((1 / 120) / c["pas_y"]), round((1 / 120) / c["pas_x"])   # cellules Copernicus par 30″
        z = z[: h // fy * fy, : w // fx * fx].reshape(h // fy, fy, w // fx, fx).mean(axis=(1, 3))
        lat0, lon0 = round(c["nord"]) - 1, round(c["ouest"])
        t0lat, t0lon = (10 if lat0 < 30 else 30), (lon0 // 30) * 30
        g = np.asarray(Image.open(lu(_tuile(t0lat, t0lon))), dtype=np.float32)
        r0, c0 = round((t0lat + 20 - (lat0 + 1)) * 120), round((lon0 - t0lon) * 120)
        gz = g[r0:r0 + 120, c0:c0 + 120]
        n = min(gz.shape[0], z.shape[0]), min(gz.shape[1], z.shape[1])
        a, b = gz[: n[0], : n[1]], z[: n[0], : n[1]]
        ok = np.isfinite(a) & np.isfinite(b) & (b > -1000)
        d = (a - b)[ok]
        # échelle du modèle (mailles de 1′) : maximum Copernicus 3″ dans la maille − altitude GMTED de la maille
        # (moyenne 2×2 de 30″). Majorant du biais sur l'altitude d'un col (un col est un point bas d'une crête).
        # Au nord de 50° la maille en longitude peut être plus large.
        ky, kx = 2 * fy, 2 * fx
        zc = c["z"][: h // ky * ky, : w // kx * kx]
        cmax = zc.reshape(h // ky, ky, w // kx, kx).max(axis=(1, 3))
        g1 = gz[: gz.shape[0] // 2 * 2, : gz.shape[1] // 2 * 2]
        g1 = g1.reshape(g1.shape[0] // 2, 2, g1.shape[1] // 2, 2).mean(axis=(1, 3))
        m1 = min(cmax.shape[0], g1.shape[0]), min(cmax.shape[1], g1.shape[1])
        dmax = (cmax[: m1[0], : m1[1]] - g1[: m1[0], : m1[1]]).ravel()
        dmax = dmax[np.isfinite(dmax)]
        lignes.append(dict(dalle=f.stem, lat0=lat0, lon0=lon0, region=Z.region(lon0 + 0.5), n_mailles=int(ok.sum()),
                           max3s_moins_gmted1min_mediane_m=float(np.median(dmax)),
                           max3s_moins_gmted1min_p90_m=float(np.percentile(dmax, 90)),
                           max3s_moins_gmted1min_max_m=float(dmax.max()),
                           alt_moy_copernicus=float(b[ok].mean()), alt_moy_gmted=float(a[ok].mean()),
                           ecart_type_relief=float(b[ok].std()), biais_m=float(d.mean()), mae_m=float(np.abs(d).mean()),
                           rmse_m=float(np.sqrt((d ** 2).mean())), p95_abs_m=float(np.percentile(np.abs(d), 95)),
                           correlation=float(np.corrcoef(a[ok], b[ok])[0, 1]),
                           alt_max_copernicus_3s=float(np.nanmax(c["z"])), alt_max_gmted_30s=float(a[ok].max()),
                           source_id="copernicus_dem_glo90;gmted2010", statut=4))
    return pd.DataFrame(lignes)
