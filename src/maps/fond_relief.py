"""Fond de carte haute résolution, calculé pour le cadre de chaque carte (sans Streamlit ni bibliothèque de tracé).

L'ancien fond était une image unique de toute la région (≈ 5,5 km par pixel) que chaque carte agrandissait : une carte
de tronçon la dilatait 8 à 10 fois, d'où un relief flou et des côtes baveuses. Ici, le fond est rendu pour la boîte de
la carte, à la résolution de l'écran :

- relief : GMTED2010 à 1′ dans la zone de la campagne (19–76° E, 22–46° N), à 2′ ailleurs, interpolé (spline cubique)
  puis ombré (éclairage multidirectionnel), en projection Web Mercator ligne par ligne ;
- teintes : hypsométriques (altitude), sobres, accordées au fond « parchemin » du tableau de bord ;
- eau : terres et lacs Natural Earth 1:10 m dessinés à la résolution de l'image (côtes nettes, anticrénelées) ;
- fleuves : Natural Earth 1:10 m, épaisseur selon leur rang.

Données : tools/build_fond_haute_resolution.py. Aucune donnée n'est créée ; le rendu est purement graphique.
"""
from __future__ import annotations

import base64
import functools
import io
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
FOND = ROOT / "Data" / "processed" / "cartographie" / "fond"
DEM_1MIN = ROOT / "Data" / "processed" / "geo" / "relief_gmted2010_1min.tif"
Image.MAX_IMAGE_PIXELS = None

# Teintes hypsométriques (altitude en m → couleur) : basses terres légèrement verdies (vallées fluviales), plateaux
# beiges, montagnes brun-gris, hauts sommets clairs. Échelle sobre, en accord avec le fond parchemin du tableau de bord.
TEINTES = [(-450, (216, 222, 196)), (0, (214, 222, 192)), (150, (224, 226, 198)), (400, (231, 224, 196)),
           (800, (226, 212, 178)), (1300, (214, 196, 160)), (2000, (199, 180, 147)), (2800, (186, 170, 146)),
           (3600, (190, 182, 170)), (4500, (214, 210, 204)), (6000, (240, 238, 235))]
PARCHEMIN = (238, 232, 216)
EAU = (176, 205, 222)
COTE = (122, 160, 186)
FLEUVE = (96, 146, 189)
ZONE_1MIN = (19.0, 76.0, 22.0, 46.0)            # ouest, est, sud, nord du relief à 1′
# Mode léger (RO_MEMOIRE_LEGERE=1, hébergement à 512 Mo) : images moins larges, sans suréchantillonnage, cache réduit.
LEGER = os.environ.get("RO_MEMOIRE_LEGERE", "") == "1"
LARGEUR_MAX = 1100 if LEGER else 2200            # pixels
SUR = 1 if LEGER else 2


def merc(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def lat_de_merc(y):
    return np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)


# ------------------------------------------------------------------------------------------------ données
@functools.lru_cache(maxsize=1)
def _dem_1min() -> dict | None:
    if not DEM_1MIN.exists():
        return None
    with Image.open(DEM_1MIN) as im:
        tags = im.tag_v2
        z = np.asarray(im, dtype=np.float32)
        sx = tags[33550][0]
        tp = tags[33922]
    z = np.where(z <= -32000, np.nan, z)
    return dict(z=z, ouest=tp[3], nord=tp[4], pas=sx)


@functools.lru_cache(maxsize=1)
def _dem_2min() -> dict | None:
    p = FOND / "relief_2min_emprise.npz"
    if not p.exists():
        return None
    d = np.load(p)
    z = d["z"].astype(np.float32)
    z[d["z"] == int(d["nodata"])] = np.nan
    return dict(z=z, ouest=float(d["ouest"]), nord=float(d["nord"]), pas=float(d["pas"]))


def _parties(xy: np.ndarray, n: np.ndarray) -> list[np.ndarray]:
    return np.split(xy, np.cumsum(n)[:-1]) if len(n) else []


@functools.lru_cache(maxsize=1)
def _vecteurs() -> dict | None:
    p = FOND / "vecteurs_10m.npz"
    if not p.exists():
        return None
    d = np.load(p)
    return dict(terres=_parties(d["terres_xy"], d["terres_n"]), terres_ext=d["terres_ext"].tolist(),
                lacs=_parties(d["lacs_xy"], d["lacs_n"]), fleuves=_parties(d["fleuves_xy"], d["fleuves_n"]),
                fleuves_rang=d["fleuves_rang"].tolist())


def disponible() -> bool:
    return _dem_2min() is not None and _vecteurs() is not None


# ------------------------------------------------------------------------------------------------ calcul
def _echantillon(dem: dict, lons: np.ndarray, lats: np.ndarray) -> np.ndarray:
    """Altitudes (spline cubique) aux nœuds lons × lats ; NaN hors du relief."""
    z = dem["z"]
    cols = (lons - dem["ouest"]) / dem["pas"] - 0.5
    rows = (dem["nord"] - lats) / dem["pas"] - 0.5
    c0, c1 = max(int(np.floor(cols.min())) - 3, 0), min(int(np.ceil(cols.max())) + 4, z.shape[1])
    r0, r1 = max(int(np.floor(rows.min())) - 3, 0), min(int(np.ceil(rows.max())) + 4, z.shape[0])
    if c1 <= c0 or r1 <= r0:
        return np.full((len(lats), len(lons)), np.nan, np.float32)
    win = z[r0:r1, c0:c1]
    absent = np.isnan(win)
    rr, cc = np.meshgrid(rows - r0, cols - c0, indexing="ij")
    out = ndimage.map_coordinates(np.where(absent, 0.0, win), [rr, cc], order=3, mode="nearest").astype(np.float32)
    if absent.any():
        trou = ndimage.map_coordinates(absent.astype(np.float32), [rr, cc], order=1, mode="nearest") > 0.5
        out[trou] = np.nan
    dehors = (rr < -0.5) | (rr > win.shape[0] - 0.5) | (cc < -0.5) | (cc > win.shape[1] - 0.5)
    out[dehors] = np.nan
    return out


def _altitudes(lons: np.ndarray, lats: np.ndarray, fin: bool = True) -> np.ndarray:
    d2, d1 = _dem_2min(), _dem_1min()
    z = _echantillon(d2, lons, lats) if d2 else np.full((len(lats), len(lons)), np.nan, np.float32)
    o, e, s, n = ZONE_1MIN
    if fin and d1 is not None and lons.max() > o and lons.min() < e and lats.max() > s and lats.min() < n:
        z1 = _echantillon(d1, lons, lats)
        # fondu de 0,4° vers le bord de la zone à 1′ : aucune couture visible entre les deux résolutions
        fx = np.clip(np.minimum(lons - o, e - lons) / 0.4, 0, 1)[None, :]
        fy = np.clip(np.minimum(lats - s, n - lats) / 0.4, 0, 1)[:, None]
        w = np.where(np.isnan(z1), 0.0, fx * fy)
        z = np.where(np.isnan(z), z1, z)
        z = np.where(w > 0, w * np.nan_to_num(z1) + (1 - w) * z, z)
    return z


def _ombrage(z: np.ndarray, px_m: np.ndarray, exageration: float) -> np.ndarray:
    """Éclairage multidirectionnel (azimuts 225°, 270°, 315°, 360°, pondérés), hauteur du soleil 45° ; 0 à 1."""
    zz = np.nan_to_num(z, nan=0.0)
    gy, gx = np.gradient(zz)
    gx = gx / px_m[:, None] * exageration                    # vers l'est
    gy = -gy / px_m[:, None] * exageration                   # vers le nord (lignes du nord vers le sud)
    pente = np.arctan(np.hypot(gx, gy))
    orient = np.arctan2(gx, gy)                               # azimut de la ligne de plus grande pente montante
    zen = np.radians(45.0)
    total, poids = 0.0, 0.0
    for az, w in ((315, 0.4), (270, 0.2), (360, 0.2), (225, 0.2)):
        a = np.radians(az)
        h = np.cos(zen) * np.cos(pente) + np.sin(zen) * np.sin(pente) * np.cos(a - orient - np.pi)
        total = total + w * h
        poids += w
    return np.clip(total / poids, 0, 1)


def _teintes(z: np.ndarray) -> np.ndarray:
    alt = np.array([t[0] for t in TEINTES], float)
    rgb = np.array([t[1] for t in TEINTES], float)
    zz = np.nan_to_num(z, nan=0.0)
    return np.stack([np.interp(zz, alt, rgb[:, k]) for k in range(3)], axis=-1)


def _vers_pixels(xy: np.ndarray, b: dict, w: int, h: int, sur: int) -> np.ndarray:
    x = (xy[:, 0] - b["west"]) / (b["east"] - b["west"]) * w * sur
    ym0, ym1 = merc(b["north"]), merc(b["south"])
    y = (ym0 - merc(np.clip(xy[:, 1], -85, 85))) / (ym0 - ym1) * h * sur
    return np.stack([x, y], axis=1)


def _dans(xy: np.ndarray, b: dict, marge: float = 0.5) -> bool:
    return not (xy[:, 0].max() < b["west"] - marge or xy[:, 0].min() > b["east"] + marge or
                xy[:, 1].max() < b["south"] - marge or xy[:, 1].min() > b["north"] + marge)


def _masque_eau(b: dict, w: int, h: int, sur: int = SUR) -> tuple[np.ndarray, np.ndarray]:
    """(terre émergée hors lacs, trait de côte) : fractions 0–1 anticrénelées (suréchantillonnage × sur)."""
    v = _vecteurs()
    terre = Image.new("L", (w * sur, h * sur), 0)
    trait = Image.new("L", (w * sur, h * sur), 0)
    dt, dc = ImageDraw.Draw(terre), ImageDraw.Draw(trait)
    epaisseur = max(1, round(0.9 * sur))
    for xy, ext in zip(v["terres"], v["terres_ext"]):
        if len(xy) > 2 and _dans(xy, b):
            p = _vers_pixels(xy, b, w, h, sur).ravel().tolist()
            dt.polygon(p, fill=255 if ext else 0)
            dc.line(p, fill=255, width=epaisseur)
    for xy in v["lacs"]:
        if len(xy) > 2 and _dans(xy, b):
            p = _vers_pixels(xy, b, w, h, sur).ravel().tolist()
            dt.polygon(p, fill=0)
            dc.line(p, fill=255, width=epaisseur)
    f = lambda im: np.asarray(im.resize((w, h), Image.Resampling.BOX), np.float32) / 255.0  # noqa: E731
    return f(terre), f(trait)


def _masque_fleuves(b: dict, w: int, h: int, largeur_deg: float, sur: int = SUR) -> np.ndarray:
    v = _vecteurs()
    im = Image.new("L", (w * sur, h * sur), 0)
    d = ImageDraw.Draw(im)
    # rang Natural Earth : 0 = plus grand fleuve ; on n'affiche que les rangs lisibles à l'échelle de la carte
    rang_max = 6 if largeur_deg > 40 else 8 if largeur_deg > 15 else 10
    for xy, rang in zip(v["fleuves"], v["fleuves_rang"]):
        if rang > rang_max or len(xy) < 2 or not _dans(xy, b):
            continue
        ep = max(1, round(sur * (1.9 if rang <= 2 else 1.4 if rang <= 5 else 1.0)))
        d.line(_vers_pixels(xy, b, w, h, sur).ravel().tolist(), fill=255, width=ep, joint="curve")
    return np.asarray(im.resize((w, h), Image.Resampling.BOX), np.float32) / 255.0


def _relief_rgb(ouest: float, est: float, sud: float, nord: float, w: int, h: int, style: str) -> np.ndarray:
    """Teintes et ombrage calculés sur une grille ajustée à la résolution réelle du relief (≈ 2,2 points par maille),
    puis agrandis à la taille de l'image : aucun détail perdu, dix fois moins de calcul sur les vues rapprochées."""
    deg_px = (est - ouest) / w
    fin = deg_px < 0.012 and not LEGER                                  # le relief à 1′ n'apporte rien sur les vues d'ensemble
    pas = (1 / 60) if fin else (1 / 30)
    wr = int(min(w, max(64, math.ceil(2.2 * (est - ouest) / pas))))
    hr = max(2, round(h * wr / w))
    lons = ouest + (np.arange(wr) + 0.5) * (est - ouest) / wr
    lats = lat_de_merc(merc(nord) - (np.arange(hr) + 0.5) * (merc(nord) - merc(sud)) / hr)
    z = _altitudes(lons, lats, fin)
    px_m = (est - ouest) / wr * 111320.0 * np.cos(np.radians(lats))       # taille au sol d'un pixel, par ligne
    # exagération verticale croissante avec l'échelle : le relief reste lisible sur les vues d'ensemble
    exag = float(np.clip(2.1 * ((est - ouest) / 4.0) ** 0.3, 2.1, 5.0))
    ombre = _ombrage(z, px_m, exag)
    base = _teintes(z) if style == "couleur" else np.broadcast_to(np.array(PARCHEMIN, float), z.shape + (3,))
    # multiplication douce : les pentes à l'ombre s'assombrissent, les plats restent clairs
    lum = 0.56 + 0.54 * ombre
    rgb = np.clip(base * lum[..., None], 0, 255).astype(np.uint8)
    if (wr, hr) == (w, h):
        return rgb.astype(np.float32)
    im = Image.fromarray(rgb, "RGB").resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(im, np.float32)


@functools.lru_cache(maxsize=4 if LEGER else 48)
def _rendu(ouest: float, est: float, sud: float, nord: float, largeur: int, style: str,
           fleuves: bool) -> tuple[str, int, int]:
    b = dict(west=ouest, east=est, south=sud, north=nord)
    w = int(largeur)
    h = max(2, round(w * (merc(nord) - merc(sud)) / (est - ouest)))
    terre_rgb = _relief_rgb(ouest, est, sud, nord, w, h, style)
    terre, trait = _masque_eau(b, w, h)
    f32 = lambda c: np.array(c, np.float32)  # noqa: E731
    t = terre[..., None]
    rgb = terre_rgb * t + f32(EAU) * (1 - t)
    c = 0.65 * trait[..., None]
    rgb = rgb * (1 - c) + f32(COTE) * c
    if fleuves:
        fl = 0.9 * (_masque_fleuves(b, w, h, est - ouest) * terre)[..., None]
        rgb = rgb * (1 - fl) + f32(FLEUVE) * fl
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=84, method=2)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii"), w, h


def fond(bounds: dict, largeur_affichee: int = 1100, style: str = "couleur", facteur: float = 1.6,
         fleuves: bool = True) -> dict | None:
    """Image MapLibre (source, coordonnées des coins) couvrant exactement `bounds` (west, east, south, north), rendue à
    `facteur` × la largeur affichée de la carte (écrans à haute densité compris), plafonnée à LARGEUR_MAX ;
    style « couleur » (teintes hypsométriques) ou « ombre » (relief ombré sur parchemin)."""
    if not disponible():
        return None
    q = lambda x: round(float(x), 3)  # noqa: E731   (arrondi : des cadres presque égaux partagent le même rendu)
    o, e, s, n = q(bounds["west"]), q(bounds["east"]), q(bounds["south"]), q(bounds["north"])
    largeur = int(min(LARGEUR_MAX, max(400, round(largeur_affichee * facteur / 50) * 50)))
    src, _, _ = _rendu(o, e, s, n, largeur, style, bool(fleuves))
    return dict(source=src, coordinates=[[o, n], [e, n], [e, s], [o, s]])


def couche(bounds: dict, largeur_affichee: int = 1100, style: str = "couleur", fleuves: bool = True,
           opacite: float = 1.0) -> dict | None:
    """Couche Plotly (map.layers) du fond haute résolution, sous les tracés ; None si les données manquent."""
    r = fond(bounds, largeur_affichee, style, fleuves=fleuves)
    if r is None:
        return None
    return dict(sourcetype="image", type="raster", below="traces", source=r["source"], coordinates=r["coordinates"],
                opacity=opacite)


def elargir(bounds: dict, k: float, emprise: dict | None = None) -> dict:
    """Boîte agrandie k fois autour de son centre (en Mercator), bornée à l'emprise : pour les cartes dont le zoom
    laisse voir plus que leur cadre."""
    e = emprise or dict(ouest=12.0, est=88.0, sud=8.0, nord=53.0)
    cx = (bounds["west"] + bounds["east"]) / 2
    cy = (merc(bounds["north"]) + merc(bounds["south"])) / 2
    dx = (bounds["east"] - bounds["west"]) * k / 2
    dy = (merc(bounds["north"]) - merc(bounds["south"])) * k / 2
    return dict(west=float(max(e["ouest"], cx - dx)), east=float(min(e["est"], cx + dx)),
                south=float(max(e["sud"], lat_de_merc(cy - dy))), north=float(min(e["nord"], lat_de_merc(cy + dy))))
