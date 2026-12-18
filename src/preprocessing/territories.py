"""Couches territoriales des cartes (AWMC) : emprises des empires et noms de régions datés.

    python -m src.preprocessing.territories        (après tools/fetch_awmc_territories.py)

Entrées : Data/raw/awmc/Cultural-Data__political_shading__*.geojson et
          Data/raw/awmc/Cultural-Data__regional_name_linework__regional_names_linework.geojson (AWMC, ODbL 1.0,
          d'après le Barrington Atlas) ; Data/processed/historical_events.csv et places.csv.
Sorties : Data/processed/territories.geojson        emprises de l'empire perse et de l'empire d'Alexandre
          Data/processed/region_labels.csv           noms de régions et de peuples datables de 334–323 av. J.-C.
          Data/processed/territories_summary.json    provenance (SHA-256), comptes, contrôle des lieux d'épisodes

Ce sont des reconstructions cartographiques modernes : aucune limite n'est une ligne attestée, le contrôle d'un empire
était inégal, et la date de référence des emprises n'est pas précisée dans les fichiers AWMC. Les attributs AREA et
PERIMETER des fichiers sources sont périmés (même valeur pour les deux empires) : ils ne sont pas utilisés.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pandas as pd
from shapely.geometry import Point, shape
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[2]
RAW, PROC = ROOT / "Data" / "raw" / "awmc", ROOT / "Data" / "processed"
LAYERS = {
    "empire_perse": ("Empire perse achéménide",
                     "Cultural-Data__political_shading__persian_extent__extent_of_the_persian_empire.geojson"),
    "empire_alexandre": ("Empire d'Alexandre",
                         "Cultural-Data__political_shading__alexanders_empire__alexanders_empire.geojson"),
}
LABELS = "Cultural-Data__regional_name_linework__regional_names_linework.geojson"
PERIOD = (-334, -323)                       # années de la campagne (av. J.-C. en négatif)
WINDOW = dict(lon=(10.0, 92.0), lat=(12.0, 52.0))
LABEL_TYPES = {"region": "région", "people, tribe": "peuple"}
# Un nom est retenu s'il est attesté par Pleiades à l'une de ces périodes (plus strict qu'un simple chevauchement
# de dates, cf. P2-07). Faute de fiche Pleiades, on utilise les dates de la couche AWMC ; 0.0/0.0 = non renseigné.
PERIOD_KEYS = {"classical", "achaemenid-middle-east", "hellenistic-republican"}
PLEIADES_DUMP = ROOT / "Data" / "raw" / "pleiades" / "pleiades-places-latest.csv.gz"


def _round(coords, nd: int = 3):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], nd), round(coords[1], nd)]
    return [_round(c, nd) for c in coords]


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2 - lon1)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _bbox(geoms) -> list[float]:
    b = unary_union(geoms).bounds
    return [round(v, 2) for v in b]


def load_layers() -> tuple[dict, dict]:
    """FeatureCollection des deux emprises (propriétés traduites, coordonnées arrondies) et leurs géométries."""
    feats, geoms = [], {}
    for key, (label, fname) in LAYERS.items():
        d = json.loads((RAW / fname).read_text(encoding="utf-8"))
        geoms[key] = []
        for i, ft in enumerate(d["features"]):
            g = ft["geometry"]
            geoms[key].append(shape(g))
            feats.append(dict(type="Feature", id=f"{key}_{i}",
                              properties=dict(fid=f"{key}_{i}", couche=key, libelle=label,
                                              source=f"AWMC geodata, {fname.replace('__', '/')}", licence="ODbL-1.0"),
                              geometry=dict(type=g["type"], coordinates=_round(g["coordinates"]))))
    return dict(type="FeatureCollection", features=feats), geoms


def _anchor(geom) -> tuple[float, float, float]:
    """Point au milieu (en longueur) de la plus longue partie d'une ligne, et longueur totale en degrés."""
    parts = list(geom.geoms) if geom.geom_type == "MultiLineString" else [geom]
    longest = max(parts, key=lambda p: p.length)
    pt = longest.interpolate(0.5, normalized=True)
    return pt.x, pt.y, sum(p.length for p in parts)


def _pleiades() -> tuple[dict[str, set], dict[str, str]]:
    """Périodes d'attestation et titre de chaque fiche Pleiades (dump brut, lecture seule)."""
    pl = pd.read_csv(PLEIADES_DUMP, usecols=["id", "title", "timePeriodsKeys"], dtype={"id": str})
    periods = {i: set(str(k).split(",")) - {"nan", ""} for i, k in zip(pl.id, pl.timePeriodsKeys)}
    return periods, dict(zip(pl.id, pl.title.astype(str)))


EARLY = "classique ou achéménide"
LATE = "hellénistique seulement (après 330)"


def _dating(p: dict, periods: dict[str, set]) -> tuple[bool | None, str, str]:
    """(compatible avec 334–323 ?, provenance de la datation, époque d'attestation) ; None si non daté.

    « classique ou achéménide » : nom attesté avant 330, donc en usage pendant la campagne. « hellénistique
    seulement » : attesté entre 330 et 30 sans plus de précision ; le nom peut être postérieur à Alexandre
    (ex. la Galatie, après 278) : à n'afficher qu'avec cet avertissement."""
    pid = str(p.get("PID") or "").split(".")[0]
    keys = periods.get(pid, set())
    if keys:
        hit = sorted(keys & PERIOD_KEYS)
        epoque = EARLY if keys & {"classical", "achaemenid-middle-east"} else LATE
        return bool(hit), "Pleiades " + pid + " : " + (", ".join(hit) if hit else "hors période"), epoque
    try:
        lo, hi = float(p.get("P_MIN_DATE")), float(p.get("P_MAX_DATE"))
    except (TypeError, ValueError):
        return None, "non daté", ""
    if lo == 0.0 and hi == 0.0:                             # valeur manquante codée 0 dans la couche : non datée
        return None, "non daté", ""
    return (lo <= PERIOD[1] and hi >= PERIOD[0]), f"AWMC : {int(lo)} à {int(hi)}", (EARLY if lo < -330 else LATE)


def region_labels(empires: dict) -> pd.DataFrame:
    d = json.loads((RAW / LABELS).read_text(encoding="utf-8"))
    union = {k: unary_union(v) for k, v in empires.items()}
    periods, titles = _pleiades()
    rows = []
    for ft in d["features"]:
        p = ft["properties"]
        kind = LABEL_TYPES.get(str(p.get("TYPE")).strip())
        if kind is None or not ft.get("geometry"):
            continue
        ok, dating, epoque = _dating(p, periods)
        if not ok:                                          # hors période, ou non daté : écarté (aucune date inventée)
            continue
        x, y, length = _anchor(shape(ft["geometry"]))
        if not (WINDOW["lon"][0] <= x <= WINDOW["lon"][1] and WINDOW["lat"][0] <= y <= WINDOW["lat"][1]):
            continue
        pid = str(p.get("PID") or "").split(".")[0]
        rows.append(dict(nom=str(p["TITLE"]).strip(), type=kind, pleiades_id=pid, fiche_pleiades=titles.get(pid, ""),
                         datation=dating, epoque=epoque, lon=round(x, 3), lat=round(y, 3),
                         longueur_deg=round(length, 3),
                         dans_empire_alexandre=union["empire_alexandre"].contains(Point(x, y)),
                         dans_empire_perse=union["empire_perse"].contains(Point(x, y))))
    df = pd.DataFrame(rows)
    # un même nom peut être tracé plusieurs fois : on garde le tracé le plus long
    return (df.sort_values("longueur_deg", ascending=False).drop_duplicates(["nom", "type"])
            .sort_values(["type", "longueur_deg"], ascending=[True, False]).reset_index(drop=True))


def events_check(empires: dict) -> list[dict]:
    """Chaque lieu d'épisode (Pleiades) tombe-t-il dans l'emprise AWMC ? Contrôle de cohérence entre deux sources."""
    ev = pd.read_csv(PROC / "historical_events.csv")
    pl = pd.read_csv(PROC / "places.csv", usecols=["place_id", "title", "lat", "lon"])
    m = ev.merge(pl, on="place_id", how="left")
    union = {k: unary_union(v) for k, v in empires.items()}
    out = []
    for r in m.itertuples():
        if pd.isna(r.lat):
            out.append(dict(event_id=r.event_id, localise=False))
            continue
        pt = Point(r.lon, r.lat)
        rec = dict(event_id=r.event_id, localise=True, lieu=str(r.title).strip())
        for k, u in union.items():
            rec[k] = bool(u.contains(pt))
            if not rec[k]:                                 # distance orthodromique au point le plus proche de l'emprise
                q = nearest_points(u, pt)[0]
                rec[f"{k}_distance_km"] = round(_haversine_km(r.lat, r.lon, q.y, q.x), 1)
        out.append(rec)
    return out


def build() -> dict:
    fc, geoms = load_layers()
    PROC.mkdir(parents=True, exist_ok=True)
    (PROC / "territories.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")),
                                              encoding="utf-8")
    labels = region_labels(geoms)
    labels.to_csv(PROC / "region_labels.csv", index=False, encoding="utf-8")
    checks = events_check(geoms)
    located = [c for c in checks if c["localise"]]
    summary = dict(
        avertissement=("Reconstructions cartographiques modernes (AWMC, d'après le Barrington Atlas) : limites "
                       "simplifiées, non attestées ; date de référence non précisée dans les fichiers ; attributs "
                       "AREA et PERIMETER des sources périmés, non utilisés."),
        sources={k: dict(fichier=f"Data/raw/awmc/{f}", sha256=_sha(RAW / f), entites=len(geoms[k]),
                         sommets=sum(len(g.exterior.coords) if g.geom_type == "Polygon" else
                                     sum(len(p.exterior.coords) for p in g.geoms) for g in geoms[k]),
                         emprise_lon_lat=_bbox(geoms[k]), licence="ODbL-1.0")
                 for k, (_, f) in LAYERS.items()},
        noms=dict(fichier=f"Data/raw/awmc/{LABELS}", sha256=_sha(RAW / LABELS),
                  periode=f"{-PERIOD[0]}–{-PERIOD[1]} av. J.-C.",
                  critere="attesté par Pleiades à une période classique, achéménide ou hellénistique ; à défaut, dates "
                          "de la couche AWMC recouvrant 334–323 ; les noms non datés sont écartés",
                  datation_pleiades=int(labels.datation.str.startswith("Pleiades").sum()), retenus=len(labels),
                  par_epoque=labels.epoque.value_counts().to_dict(),
                  par_type=labels.type.value_counts().to_dict()),
        lieux_episodes=dict(localises=len(located),
                            dans_empire_alexandre=sum(c["empire_alexandre"] for c in located),
                            dans_empire_perse=sum(c["empire_perse"] for c in located),
                            detail=checks),
    )
    (PROC / "territories_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


if __name__ == "__main__":
    s = build()
    print(json.dumps({k: v for k, v in s.items() if k != "lieux_episodes"}, ensure_ascii=False, indent=1)[:1500])
    le = s["lieux_episodes"]
    print(f"lieux d'épisodes localisés : {le['localises']} ; dans l'empire d'Alexandre : {le['dans_empire_alexandre']} ; "
          f"dans l'empire perse : {le['dans_empire_perse']}")
    for c in le["detail"]:
        if c["localise"] and not (c["empire_alexandre"] and c["empire_perse"]):
            print("   hors emprise :", c)
