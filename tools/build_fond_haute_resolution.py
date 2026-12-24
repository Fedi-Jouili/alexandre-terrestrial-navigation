"""Données du fond de carte haute résolution (cartes des tronçons, de l'ordre des conquêtes et carte historique).

    python tools/build_fond_haute_resolution.py

Les cartes du tableau de bord ne dilatent plus une image unique de toute la région : chaque carte reçoit un fond
calculé pour son propre cadre (src/maps/fond_relief.py), à partir de deux jeux de données produits ici, dans
Data/processed/cartographie/fond/ :

- relief_2min_emprise.npz : altitudes GMTED2010 (moyenne, 30″) agrégées en mailles de 2′ sur toute l'emprise de la
  carte (12–88° E, 8–53° N) ; hors des tuiles téléchargées (au sud de 10° N, au nord de 50° N), valeur absente. Le
  fond utilise en priorité le relief à 1′ de la zone de la campagne (Data/processed/geo/relief_gmted2010_1min.tif) ;
- vecteurs_10m.npz : terres, lacs et fleuves Natural Earth 1:10 m découpés sur l'emprise, simplifiés à 0,0015°
  (≈ 150 m, en deçà d'un pixel d'écran aux échelles affichées), en tableaux compacts.

Sources : GMTED2010 (USGS / NGA, domaine public) ; Natural Earth 1:10 m (domaine public). Aucune donnée n'est créée :
agrégation, découpage et simplification seulement.
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.geonet import relief as R  # noqa: E402  (lecture des tuiles GMTED2010, sans modification)

NE = ROOT / "Data" / "raw" / "natural_earth"
OUT = ROOT / "Data" / "processed" / "cartographie" / "fond"
EMPRISE = dict(ouest=12.0, est=88.0, sud=8.0, nord=53.0)       # celle de src/maps/carte_historique.EMPRISE
COUVERT = dict(sud=10.0, nord=50.0)                            # tuiles GMTED2010 téléchargées (10–50° N, 0–90° E)
TOLERANCE = 0.0015                                             # degrés


def relief_2min() -> dict:
    g = R.grille(EMPRISE["ouest"], EMPRISE["est"], COUVERT["sud"], COUVERT["nord"], facteur=4)   # 4 × 30″ = 2′
    pas = g["pas"]
    lignes_nord = round((EMPRISE["nord"] - COUVERT["nord"]) / pas)
    lignes_sud = round((COUVERT["sud"] - EMPRISE["sud"]) / pas)
    z = np.round(g["z"]).astype(np.int16)
    vide = np.int16(-32768)
    z = np.vstack([np.full((lignes_nord, z.shape[1]), vide, np.int16), z,
                   np.full((lignes_sud, z.shape[1]), vide, np.int16)])
    return dict(z=z, ouest=EMPRISE["ouest"], nord=EMPRISE["nord"], pas=pas, nodata=-32768)


def _lire(nom: str) -> gpd.GeoDataFrame:
    with zipfile.ZipFile(NE / f"{nom}.zip") as z:
        shp = next(n for n in z.namelist() if n.endswith(".shp"))
    return gpd.read_file(f"zip://{(NE / f'{nom}.zip').as_posix()}!{shp}")


def _anneaux(gdf: gpd.GeoDataFrame) -> tuple[list[np.ndarray], list[int]]:
    """Anneaux (lon, lat) des polygones découpés et simplifiés ; drapeau 1 = extérieur, 0 = trou."""
    cadre = box(EMPRISE["ouest"] - 1, EMPRISE["sud"] - 1, EMPRISE["est"] + 1, EMPRISE["nord"] + 1)
    out, ext = [], []
    for geom in gdf.geometry.intersection(cadre).simplify(TOLERANCE, preserve_topology=True):
        if geom is None or geom.is_empty:
            continue
        for p in getattr(geom, "geoms", [geom]):
            if p.geom_type != "Polygon" or p.is_empty:
                continue
            out.append(np.asarray(p.exterior.coords, np.float32)[:, :2])
            ext.append(1)
            for h in p.interiors:
                out.append(np.asarray(h.coords, np.float32)[:, :2])
                ext.append(0)
    return out, ext


def _lignes(gdf: gpd.GeoDataFrame) -> tuple[list[np.ndarray], list[int]]:
    cadre = box(EMPRISE["ouest"] - 1, EMPRISE["sud"] - 1, EMPRISE["est"] + 1, EMPRISE["nord"] + 1)
    out, rang = [], []
    for geom, sr in zip(gdf.geometry.intersection(cadre).simplify(TOLERANCE), gdf["scalerank"]):
        if geom is None or geom.is_empty:
            continue
        for ln in getattr(geom, "geoms", [geom]):
            if ln.geom_type == "LineString" and len(ln.coords) > 1:
                out.append(np.asarray(ln.coords, np.float32)[:, :2])
                rang.append(int(sr))
    return out, rang


def _empaqueter(parties: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    longueurs = np.array([len(p) for p in parties], np.int32)
    return (np.concatenate(parties) if parties else np.zeros((0, 2), np.float32)), longueurs


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rel = relief_2min()
    p_rel = OUT / "relief_2min_emprise.npz"
    np.savez_compressed(p_rel, z=rel["z"], ouest=rel["ouest"], nord=rel["nord"], pas=rel["pas"], nodata=rel["nodata"])
    terres, ext = _anneaux(_lire("ne_10m_land"))
    lacs, _ = _anneaux(_lire("ne_10m_lakes"))
    fleuves, rang = _lignes(_lire("ne_10m_rivers_lake_centerlines"))
    t_xy, t_n = _empaqueter(terres)
    l_xy, l_n = _empaqueter(lacs)
    f_xy, f_n = _empaqueter(fleuves)
    p_vec = OUT / "vecteurs_10m.npz"
    np.savez_compressed(p_vec, terres_xy=t_xy, terres_n=t_n, terres_ext=np.array(ext, np.int8), lacs_xy=l_xy,
                        lacs_n=l_n, fleuves_xy=f_xy, fleuves_n=f_n, fleuves_rang=np.array(rang, np.int8))
    meta = dict(emprise=EMPRISE, relief=dict(fichier=p_rel.name, pas_deg=rel["pas"], forme=list(rel["z"].shape),
                                            couverture=f"{COUVERT['sud']}–{COUVERT['nord']}° N",
                                            source="GMTED2010, altitude moyenne 30″ (USGS/NGA, domaine public)"),
                vecteurs=dict(fichier=p_vec.name, tolerance_deg=TOLERANCE, points_terres=int(len(t_xy)),
                              points_lacs=int(len(l_xy)), points_fleuves=int(len(f_xy)),
                              source="Natural Earth 1:10 m : land, lakes, rivers_lake_centerlines (domaine public)"),
                empreintes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (p_rel, p_vec)})
    (OUT / "fond_haute_resolution.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    for p in (p_rel, p_vec):
        print(f"{p.name} : {p.stat().st_size / 1e6:.2f} Mo")
    print(json.dumps(meta["vecteurs"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
