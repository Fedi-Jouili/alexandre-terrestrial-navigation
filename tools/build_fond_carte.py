"""Fond de la carte historique (page Cartographie) : relief hors ligne et toponymie, à partir des données brutes.

    python tools/fetch_natural_earth_relief.py     # une fois : téléchargements journalisés (Natural Earth)
    python tools/build_fond_carte.py

Produit dans Data/processed/cartographie/fond/ :
- relief_ombre_{ecran,impression}.jpg   : relief ombré Natural Earth (SR_50M) sur terres « parchemin », mers et lacs
                                           Natural Earth (1:10 m) ;
- relief_couleur_{ecran,impression}.jpg : teintes hypsométriques, relief ombré et eau Natural Earth (HYP_50M_SR_W) ;
- terres_etendues.geojson               : terres Natural Earth sur toute l'emprise (fond « sans relief ») ;
- toponymes.json                        : étiquettes, toutes lues dans les sources (aucune position saisie à la main) :
    mers et golfes (Natural Earth, name_fr), chaînes, déserts et plateaux (Natural Earth, name_fr), fleuves (Natural
    Earth, name_fr), grandes régions antiques (AWMC, linéaires d'étiquettes dérivés du Barrington Atlas) ;
- fond_meta.json                        : emprise, tailles, empreintes SHA-256, sources et licences.

Les images sont en projection Web Mercator (celle de la carte MapLibre) : chaque ligne de l'image correspond à une
latitude calculée exactement, pour que le relief se superpose aux lieux sans décalage.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import time
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, MultiLineString, box

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
NE = ROOT / "Data" / "raw" / "natural_earth"
AWMC = ROOT / "Data" / "raw" / "awmc"
OUT = ROOT / "Data" / "processed" / "cartographie" / "fond"
EMPRISE = dict(ouest=12.0, est=88.0, sud=8.0, nord=53.0)       # couvre tout cadrage possible de la carte (voir carto.cadrage)
ZONE_ETIQUETTES = box(20, 20, 82, 46)                          # étiquettes : seulement autour de la campagne
SRC_PPD = 30                                                   # rasters Natural Earth 1:50 m : 1/30 de degré par pixel
PARCHEMIN, MER, LAC = (239, 232, 216), (214, 228, 236), (200, 220, 232)

# Grandes régions antiques retenues parmi les étiquettes AWMC (sélection éditoriale : satrapies et pays traversés par la
# campagne ; les positions et les noms sont ceux d'AWMC). Absentes d'AWMC : Gédrosie, Carmanie, Arie, Drangiane, Parthie.
REGIONS_ANTIQUES = {"Ionia": "Ionia", "Lydia/Maionia": "Lydia", "Caria": "Caria", "Phrygia": "Phrygia",
                    "Cappadocia": "Cappadocia", "Cilicia": "Cilicia", "Armenia": "Armenia", "Phoenice": "Phoenice",
                    "Mesopotamia": "Mesopotamia", "Babylonia": "Babylonia", "Elymais/Susiana": "Susiana",
                    "Persis/Pars": "Persis", "Media/Mad(aya)": "Media", "Bactria": "Bactria", "Sogdiana": "Sogdiana",
                    "Arachosia": "Arachosia", "Margiana/Margush/Merv": "Margiana", "Gandaris": "Gandaris", "India": "India"}
# Quelques valeurs name_fr de Natural Earth sont des traductions erronées : corrigées ici, explicitement.
CORRECTIONS_FR = {"Alborz Mountains": "Elbourz", "Montagne de Sulaiman-Too": "monts Sulaiman",
                  "Central Makran Range": "Makran central"}


def merc(lat: float) -> float:
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def lat_de_merc(y: float) -> float:
    return math.degrees(2 * math.atan(math.exp(y)) - math.pi / 2)


def taille(ppd: int) -> tuple[int, int]:
    w = round((EMPRISE["est"] - EMPRISE["ouest"]) * ppd)
    h = round(w * (merc(EMPRISE["nord"]) - merc(EMPRISE["sud"])) / math.radians(EMPRISE["est"] - EMPRISE["ouest"]))
    return w, h


def raster_mercator(zip_nom: str, tif: str, ppd: int) -> np.ndarray:
    """Découpe le raster mondial (équirectangulaire, 1/30°) sur l'emprise et le reprojette en Web Mercator."""
    im = Image.open(io.BytesIO(zipfile.ZipFile(NE / zip_nom).read(tif)))
    c0, c1 = round((EMPRISE["ouest"] + 180) * SRC_PPD), round((EMPRISE["est"] + 180) * SRC_PPD)
    r0, r1 = round((90 - EMPRISE["nord"]) * SRC_PPD), round((90 - EMPRISE["sud"]) * SRC_PPD)
    a = np.asarray(im.crop((c0, r0, c1, r1))).astype(np.float32)
    w, h = taille(ppd)
    yn, ys = merc(EMPRISE["nord"]), merc(EMPRISE["sud"])
    lats = np.array([lat_de_merc(yn - (j + 0.5) / h * (yn - ys)) for j in range(h)])
    src = (EMPRISE["nord"] - lats) * SRC_PPD - 0.5                  # ligne source (centre des pixels)
    i0 = np.clip(np.floor(src).astype(int), 0, a.shape[0] - 1)
    i1 = np.clip(i0 + 1, 0, a.shape[0] - 1)
    t = np.clip(src - np.floor(src), 0, 1).reshape(-1, *([1] * (a.ndim - 1)))
    rows = a[i0] * (1 - t) + a[i1] * t                              # interpolation linéaire en latitude
    img = Image.fromarray(np.clip(rows, 0, 255).astype(np.uint8))
    return np.asarray(img.resize((w, h), Image.LANCZOS)).astype(np.float32)


def vers_pixels(lon, lat, w, h):
    yn, ys = merc(EMPRISE["nord"]), merc(EMPRISE["sud"])
    x = (lon - EMPRISE["ouest"]) / (EMPRISE["est"] - EMPRISE["ouest"]) * w
    y = (yn - merc(max(min(lat, 85), -85))) / (yn - ys) * h
    return x, y


def masque(gdf: gpd.GeoDataFrame, w: int, h: int, sur: int = 3) -> np.ndarray:
    """Masque (0–1) des polygones, rendu sur-échantillonné puis réduit (bords lissés)."""
    im = Image.new("L", (w * sur, h * sur), 0)
    d = ImageDraw.Draw(im)
    for geom in gdf.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            if poly.is_empty:
                continue
            ext = [vers_pixels(x, y, w * sur, h * sur) for x, y in poly.exterior.coords]
            d.polygon(ext, fill=255)
            for hole in poly.interiors:
                d.polygon([vers_pixels(x, y, w * sur, h * sur) for x, y in hole.coords], fill=0)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0


def relief_ombre(ppd: int, terres, lacs) -> Image.Image:
    sr = raster_mercator("SR_50M.zip", "SR_50M.tif", ppd)
    w, h = taille(ppd)
    m_terre = masque(terres, w, h)[..., None]
    m_lac = masque(lacs, w, h)[..., None]
    ombre = np.clip(sr / 206.0, 0.35, 1.22)[..., None]              # 206 : valeur des surfaces planes dans SR_50M
    terre = np.array(PARCHEMIN, np.float32) * np.where(ombre < 1, ombre ** 1.15, 1 + (ombre - 1) * 0.55)
    out = terre * m_terre + np.array(MER, np.float32) * (1 - m_terre)
    out = out * (1 - m_lac) + np.array(LAC, np.float32) * m_lac
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def relief_couleur(ppd: int) -> Image.Image:
    hyp = raster_mercator("HYP_50M_SR_W.zip", "HYP_50M_SR_W.tif", ppd)
    return Image.fromarray(np.clip(hyp * 0.88 + 255 * 0.12, 0, 255).astype(np.uint8))   # légèrement éclairci


def _point_ligne(geom):
    """Point médian de la plus longue partie d'une ligne (position d'étiquette)."""
    parts = list(geom.geoms) if isinstance(geom, MultiLineString) else [geom]
    lg = max(parts, key=lambda g: g.length)
    return lg.interpolate(0.5, normalized=True)


EXCLUS = {"Pendjab": "classé « désert » par Natural Earth, ce qui est inexact (c'est une région)"}
DIST_FLEUVE, DIST_ETIQUETTE = 1.5, 7.0       # degrés : fleuves passant près des lieux de la campagne ; autres étiquettes


def lieux_campagne():
    """Lieux de la campagne enregistrés dans la base (épisodes localisés et étapes des itinéraires), d'après l'instantané
    des requêtes Cypher : seules les entités géographiques proches de ces lieux reçoivent une étiquette."""
    from shapely.geometry import MultiPoint
    h = json.loads((ROOT / "Data/processed/cartographie/historique_instantane.json").read_text(encoding="utf-8"))
    pts = {(e["lon"], e["lat"]) for e in h["evenements"] if e["lat"] is not None}
    for r in h["itineraires"]:
        pts |= {(r["lon_de"], r["lat_de"]), (r["lon_vers"], r["lat_vers"])}
    return MultiPoint(sorted(pts))


def toponymes() -> list[dict]:
    out = []
    emp = box(EMPRISE["ouest"], EMPRISE["sud"], EMPRISE["est"], EMPRISE["nord"])
    lieux = lieux_campagne()

    def proche(geom, d):
        return geom.distance(lieux) <= d
    mar = gpd.read_file(f"zip://{NE / 'ne_10m_geography_marine_polys.zip'}")
    mar.columns = [c.lower() for c in mar.columns]
    mar = mar[mar.featurecla.isin(["sea", "gulf", "ocean", "bay"]) & (mar.scalerank <= 4)]
    for r in mar.itertuples():
        g = r.geometry.intersection(emp)
        if g.is_empty:
            continue
        p = g.representative_point()
        if ZONE_ETIQUETTES.buffer(4).contains(p) and proche(p, DIST_ETIQUETTE + 3):
            out.append(dict(nom=r.name_fr or r.name, type="mer", lon=round(p.x, 3), lat=round(p.y, 3), rang=int(r.scalerank),
                            source="Natural Earth 1:10 m (geography_marine_polys, name_fr)", nom_source=r.name))
    reg = gpd.read_file(f"zip://{NE / 'ne_10m_geography_regions_polys.zip'}")
    reg.columns = [c.lower() for c in reg.columns]
    reg = reg[reg.featurecla.isin(["Range/mtn", "Desert", "Plateau"]) & (reg.scalerank <= 5)]
    for r in reg.itertuples():
        p = r.geometry.representative_point()
        if ZONE_ETIQUETTES.contains(p) and proche(p, DIST_ETIQUETTE) and r.name_fr not in EXCLUS:
            nom = CORRECTIONS_FR.get(r.name_fr, r.name_fr) or r.name
            out.append(dict(nom=nom, type="relief" if r.featurecla != "Desert" else "désert", lon=round(p.x, 3),
                            lat=round(p.y, 3), rang=int(r.scalerank),
                            source="Natural Earth 1:10 m (geography_regions_polys, name_fr)", nom_source=r.name))
    riv = gpd.read_file(f"zip://{NE / 'ne_10m_rivers_lake_centerlines.zip'}")
    riv = riv[riv.featurecla.str.startswith("River")].copy()
    riv["nom"] = riv.name_fr.fillna(riv.name)
    riv = riv.dropna(subset=["nom"]).clip(ZONE_ETIQUETTES)
    for nom, g in riv.dissolve(by="nom").geometry.items():
        if g.is_empty or g.length < 3.5 or not proche(g, DIST_FLEUVE):  # grands fleuves proches de la campagne
            continue
        p = _point_ligne(g)
        out.append(dict(nom=nom, type="fleuve", lon=round(p.x, 3), lat=round(p.y, 3), rang=0,
                        source="Natural Earth 1:10 m (rivers_lake_centerlines, name_fr)", nom_source=nom))
    aw = gpd.read_file(AWMC / "Cultural-Data__regional_name_linework__regional_names_linework.geojson")
    aw = aw[aw.TITLE.isin(REGIONS_ANTIQUES)]
    for titre, g in aw.groupby("TITLE"):
        lg = max(g.geometry, key=lambda x: x.length)
        p = _point_ligne(lg) if isinstance(lg, (LineString, MultiLineString)) else lg.representative_point()
        if not proche(p, DIST_ETIQUETTE):
            continue
        dates = g.iloc[0]
        out.append(dict(nom=REGIONS_ANTIQUES[titre], type="région antique", lon=round(p.x, 3), lat=round(p.y, 3), rang=0,
                        source="AWMC, regional_names_linework (Barrington Atlas), ODbL", nom_source=titre,
                        periode=f"{int(dates.P_MIN_DATE)} / {int(dates.P_MAX_DATE)}" if dates.P_MIN_DATE or dates.P_MAX_DATE
                        else "non datée dans AWMC"))
    return sorted(out, key=lambda x: (x["type"], x["nom"]))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    emp = box(EMPRISE["ouest"] - 1, EMPRISE["sud"] - 1, EMPRISE["est"] + 1, EMPRISE["nord"] + 1)
    terres = gpd.read_file(f"zip://{NE / 'ne_10m_land.zip'}").clip(emp)
    lacs = gpd.read_file(f"zip://{NE / 'ne_10m_lakes.zip'}").clip(emp)
    meta = dict(emprise=EMPRISE, projection="Web Mercator (EPSG:3857), lignes à latitude exacte",
                coins=[[EMPRISE["ouest"], EMPRISE["nord"]], [EMPRISE["est"], EMPRISE["nord"]],
                       [EMPRISE["est"], EMPRISE["sud"]], [EMPRISE["ouest"], EMPRISE["sud"]]],
                regles_toponymes=dict(fleuves=f"cours > 3,5° et à moins de {DIST_FLEUVE}° d'un lieu de la campagne",
                                      autres=f"point d'étiquette à moins de {DIST_ETIQUETTE}° (mers : "
                                             f"{DIST_ETIQUETTE + 3}°) d'un lieu de la campagne",
                                      exclus=EXCLUS, corrections_fr=CORRECTIONS_FR),
                sources=dict(relief_ombre="Natural Earth SR_50M (relief ombré 1:50 m) ; terres, lacs 1:10 m",
                             relief_couleur="Natural Earth HYP_50M_SR_W (teintes hypsométriques, relief ombré, eau)",
                             toponymes="Natural Earth 1:10 m (name_fr) ; AWMC (ODbL)"),
                licences=dict(natural_earth="domaine public", awmc="ODbL-1.0"), fichiers={},
                date=time.strftime("%Y-%m-%dT%H:%M:%S"))
    for ppd, suffixe, q in ((20, "ecran", 84), (30, "impression", 90)):
        for nom, img in (("relief_ombre", relief_ombre(ppd, terres, lacs)), ("relief_couleur", relief_couleur(ppd))):
            p = OUT / f"{nom}_{suffixe}.jpg"
            img.save(p, quality=q, optimize=True, progressive=True)
            meta["fichiers"][p.name] = dict(pixels=list(img.size), octets=p.stat().st_size,
                                            sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    t = terres.copy()
    t["geometry"] = t.geometry.simplify(0.03, preserve_topology=True)
    (OUT / "terres_etendues.geojson").write_text(t[["geometry"]].to_json(drop_id=True), encoding="utf-8")
    topo = toponymes()
    (OUT / "toponymes.json").write_text(json.dumps(topo, ensure_ascii=False, indent=1), encoding="utf-8")
    for nom in ("terres_etendues.geojson", "toponymes.json"):
        p = OUT / nom
        meta["fichiers"][nom] = dict(octets=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    meta["toponymes"] = {k: sum(1 for x in topo if x["type"] == k) for k in sorted({x["type"] for x in topo})}
    (OUT / "fond_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(fichiers={k: v["octets"] for k, v in meta["fichiers"].items()}, toponymes=meta["toponymes"]),
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
