"""Relief et surface de coût de déplacement à pied ou en caravane.

Modèle numérique de terrain : GMTED2010, altitude moyenne, 30″ (tools/fetch_gmted2010.py), agrégée en mailles de 1′
(≈ 1,85 km nord-sud) pour le calcul des corridors. La moyenne lisse les crêtes : altitude des cols et pentes locales
sous-estimées (limite déclarée).

Vitesse de marche : fonction de Tobler (1993), v(s) = 6·exp(−3,5·|s + 0,05|) km/h, s = pente (dénivelé / distance).
Pour CHERCHER un corridor, la pente est traitée symétriquement (temps moyen aller-retour) ; la durée d'une liaison est
ensuite calculée dans chaque sens sur son profil. Mers et lacs sont infranchissables ; entrer dans une maille de grand
fleuve coûte un temps de franchissement (hypothèse H-GUE).
"""
from __future__ import annotations

import functools
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.csgraph import dijkstra

ROOT = Path(__file__).resolve().parents[2]
DEM = ROOT / "Data" / "raw" / "dem" / "gmted2010"
NE = ROOT / "Data" / "raw" / "natural_earth"
Image.MAX_IMAGE_PIXELS = None
R_TERRE = 6371.0088


def tobler(s):
    """Vitesse de marche (km/h) pour une pente s (dénivelé / distance horizontale), fonction de Tobler."""
    return 6.0 * np.exp(-3.5 * np.abs(np.asarray(s) + 0.05))


def heures_profil(km: np.ndarray, dz_m: np.ndarray) -> float:
    """Heures de marche (Tobler, à pied) le long d'un profil : longueurs de pas (km) et dénivelés (m), dans ce sens."""
    km = np.asarray(km, float)
    s = np.where(km > 0, np.asarray(dz_m, float) / 1000.0 / np.maximum(km, 1e-9), 0.0)
    return float(np.sum(km / tobler(s)))


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * R_TERRE * np.arcsin(np.sqrt(a))


def _tuile(lat0: int, lon0: int) -> Path:
    return DEM / f"{abs(lat0):02d}{'N' if lat0 >= 0 else 'S'}{lon0:03d}E_20101117_gmted_mea300.tif"


@functools.lru_cache(maxsize=4)
def grille(ouest: float, est: float, sud: float, nord: float, facteur: int = 2) -> dict:
    """Altitudes sur l'emprise, en mailles de facteur × 30″ (moyenne des cellules), lignes du nord vers le sud."""
    n30 = 120                                                   # cellules de 30″ par degré
    cols, rows = round((est - ouest) * n30), round((nord - sud) * n30)
    z = np.full((rows, cols), np.nan, np.float32)
    for lat0 in (10, 30):
        for lon0 in (0, 30, 60):
            if est <= lon0 or ouest >= lon0 + 30 or nord <= lat0 or sud >= lat0 + 20:
                continue
            a = np.asarray(Image.open(_tuile(lat0, lon0)), dtype=np.float32)   # 2 400 × 3 600, coin nord-ouest
            r0, r1 = round((lat0 + 20 - min(nord, lat0 + 20)) * n30), round((lat0 + 20 - max(sud, lat0)) * n30)
            c0, c1 = round((max(ouest, lon0) - lon0) * n30), round((min(est, lon0 + 30) - lon0) * n30)
            R0, C0 = round((nord - min(nord, lat0 + 20)) * n30), round((max(ouest, lon0) - ouest) * n30)
            z[R0:R0 + r1 - r0, C0:C0 + c1 - c0] = a[r0:r1, c0:c1]
    if np.isnan(z).any():
        raise ValueError("emprise non couverte par les tuiles GMTED2010 téléchargées")
    k = facteur
    z = z[: rows // k * k, : cols // k * k].reshape(rows // k, k, cols // k, k).mean(axis=(1, 3))
    pas = k / n30
    return dict(z=z, ouest=ouest, nord=nord, pas=pas, emprise=(ouest, est, sud, nord))


def _raster(geoms, g: dict, ligne: bool = False, largeur: int = 1) -> np.ndarray:
    """Masque booléen des géométries (lon, lat) sur la grille g (polygones remplis ou lignes)."""
    h, w = g["z"].shape
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    def px(c):
        return [((x - g["ouest"]) / g["pas"], (g["nord"] - y) / g["pas"]) for x, y in c]
    for geom in geoms:
        for part in getattr(geom, "geoms", [geom]):
            if ligne:
                d.line(px(part.coords), fill=1, width=largeur)
            else:
                d.polygon(px(part.exterior.coords), fill=1)
                for hole in part.interiors:
                    d.polygon(px(hole.coords), fill=0)
    return np.asarray(im, dtype=bool)


@functools.lru_cache(maxsize=4)
def masques(emprise: tuple, facteur: int = 2, rang_fleuves: int = 5) -> dict:
    """Terre (Natural Earth 1:10 m), lacs, grands fleuves (rang ≤ rang_fleuves) sur la grille."""
    import geopandas as gpd
    from shapely.geometry import box
    g = grille(*emprise, facteur)
    b = box(emprise[0] - 0.5, emprise[2] - 0.5, emprise[1] + 0.5, emprise[3] + 0.5)
    terre = gpd.read_file(f"zip://{NE / 'ne_10m_land.zip'}").clip(b)
    lacs = gpd.read_file(f"zip://{NE / 'ne_10m_lakes.zip'}").clip(b)
    fl = gpd.read_file(f"zip://{NE / 'ne_10m_rivers_lake_centerlines.zip'}")
    fl = fl[(fl.featurecla.str.startswith("River")) & (fl.scalerank <= rang_fleuves)].clip(b)
    return dict(terre=_raster(terre.geometry, g) & ~_raster(lacs.geometry, g), fleuve=_raster(fl.geometry, g, ligne=True))


def graphe_cout(emprise: tuple, facteur: int = 2, gue_h: float = 3.0) -> dict:
    """Graphe des mailles (8 voisins) pondéré par le temps de marche symétrique (heures, à pied, Tobler).
    Entrer dans une maille de grand fleuve ajoute gue_h heures (hypothèse H-GUE : franchissement par gué ou bac)."""
    g = grille(*emprise, facteur)
    m = masques(emprise, facteur)
    z, (h, w) = g["z"], g["z"].shape
    ok = m["terre"]
    lat = g["nord"] - (np.arange(h) + 0.5) * g["pas"]
    dy = g["pas"] * math.pi / 180 * R_TERRE
    dx = dy * np.cos(np.radians(lat))[:, None] * np.ones((1, w))
    idx = np.arange(h * w).reshape(h, w)
    src, dst, wt = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, h - di), slice(max(0, -dj), w - max(0, dj)))
        b = (slice(di, h), slice(max(0, dj), w - max(0, -dj)))
        dist = np.sqrt((dj * dx[a]) ** 2 + (di * dy) ** 2) if dj else np.full(dx[a].shape, dy * di)
        dz = (z[b] - z[a]) / 1000.0
        t = dist * 0.5 * (1 / tobler(dz / dist) + 1 / tobler(-dz / dist))
        sel = ok[a] & ok[b]
        for u, v, enter in ((idx[a], idx[b], m["fleuve"][b] & ~m["fleuve"][a]), (idx[b], idx[a], m["fleuve"][a] & ~m["fleuve"][b])):
            src.append(u[sel]); dst.append(v[sel]); wt.append((t + gue_h * enter)[sel])
    G = sparse.csr_matrix((np.concatenate(wt), (np.concatenate(src), np.concatenate(dst))), shape=(h * w, h * w))
    return dict(G=G, grille=g, masques=m, dx=dx, dy=dy)


def maille(g: dict, lon: float, lat: float) -> tuple[int, int]:
    h, w = g["z"].shape
    i = int(min(max((g["nord"] - lat) / g["pas"], 0), h - 1))
    j = int(min(max((lon - g["ouest"]) / g["pas"], 0), w - 1))
    return i, j


def centre(g: dict, i: int, j: int) -> tuple[float, float]:
    return g["ouest"] + (j + 0.5) * g["pas"], g["nord"] - (i + 0.5) * g["pas"]


def maille_terre(gc: dict, lon: float, lat: float, rayon: int = 3) -> tuple[int, int]:
    """Maille du lieu ; pour un lieu côtier dont la maille de 1′ tombe en mer, la maille de terre la plus proche (au plus
    `rayon` mailles). Une île reste inaccessible par voie de terre."""
    g, terre = gc["grille"], gc["masques"]["terre"]
    i, j = maille(g, lon, lat)
    if terre[i, j]:
        return i, j
    h, w = terre.shape
    cands = [(di * di + dj * dj, i + di, j + dj) for di in range(-rayon, rayon + 1) for dj in range(-rayon, rayon + 1)
             if 0 <= i + di < h and 0 <= j + dj < w and terre[i + di, j + dj]]
    return (min(cands)[1], min(cands)[2]) if cands else (i, j)


def corridors(gc: dict, source: tuple, cibles: list, limite_h: float = 60.0) -> list:
    """Corridors de moindre coût d'un lieu (lon, lat) vers des lieux cibles : liste de dicts ou None si inatteignable.
    Chaque corridor : coordonnées des centres de mailles, longueur (km), altitudes, durées à pied dans les deux sens."""
    g, G = gc["grille"], gc["G"]
    w = g["z"].shape[1]
    si, sj = maille_terre(gc, *source)
    dist, pred = dijkstra(G, indices=si * w + sj, limit=limite_h, return_predecessors=True)
    out = []
    for c in cibles:
        ci, cj = maille_terre(gc, *c)
        k = ci * w + cj
        if not np.isfinite(dist[k]):
            out.append(None)
            continue
        cells = [k]
        while cells[-1] != si * w + sj:
            cells.append(int(pred[cells[-1]]))
        cells.reverse()
        ii, jj = np.divmod(np.array(cells), w)
        out.append(profil([centre(g, i, j) for i, j in zip(ii, jj)], g, coords_maille=(ii, jj)))
    return out


def profil(coords: list, g: dict, coords_maille=None) -> dict:
    """Longueur, altitudes et durées à pied (Tobler, dans chaque sens) le long d'une polyligne (lon, lat)."""
    c = np.asarray(coords, float)
    if coords_maille is None:
        ij = np.array([maille(g, x, y) for x, y in c])
        ii, jj = ij[:, 0], ij[:, 1]
    else:
        ii, jj = coords_maille
    zz = g["z"][ii, jj].astype(float)
    km = haversine(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1]) if len(c) > 1 else np.zeros(0)
    dz = np.diff(zz)
    return dict(coords=[(round(float(x), 4), round(float(y), 4)) for x, y in c], km=float(km.sum()),
                alt_max=float(zz.max()), alt_min=float(zz.min()), montee_m=float(dz[dz > 0].sum()),
                descente_m=float(-dz[dz < 0].sum()), h_aller=heures_profil(km, dz), h_retour=heures_profil(km[::-1], -dz[::-1]))
