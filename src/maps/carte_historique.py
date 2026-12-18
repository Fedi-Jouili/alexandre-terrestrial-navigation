"""Lecture et géométrie de la carte historique (page Cartographie), sans Streamlit ni bibliothèque de tracé.

Tout part des données lues dans Neo4j (ou de l'instantané des mêmes requêtes) :
- numéro chronologique d'un épisode : position dans la chaîne FOLLOWED_BY de la base ;
- période : intervalle d'années av. J.-C. contenant l'année de l'épisode (bornes fixes, déclarées ci-dessous) ;
- itinéraires : tronçons dans l'ordre HAS_LEG.ordre de la base, reliés SEULEMENT quand l'arrivée d'un tronçon est le
  départ du suivant (aucune continuité supposée) ;
- succession narrative : segments NarrativeSegment, interrompus dès qu'un épisode n'est pas localisé ou pas affiché ;
- sens des déplacements : pointe de flèche calculée sur chaque segment, du départ vers l'arrivée ;
- cadrage : boîte englobant les objets affichés, calculée en projection de Mercator (celle de la carte).
Aucune coordonnée n'est créée : les flèches et les cadres sont des constructions graphiques sur des points de la base.
"""
from __future__ import annotations

import base64
import functools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOND = ROOT / "Data" / "processed" / "cartographie" / "fond"
# Bornes des périodes (années av. J.-C., incluses). Découpage purement chronologique, sans interprétation.
PERIODES = (("334–333 av. J.-C.", 334, 333), ("332–331 av. J.-C.", 332, 331), ("330–328 av. J.-C.", 330, 328),
            ("327–326 av. J.-C.", 327, 326), ("325–323 av. J.-C.", 325, 323))
EMPRISE = dict(ouest=12.0, est=88.0, sud=8.0, nord=53.0)    # emprise du fond hors ligne (tools/build_fond_carte.py)


# ------------------------------------------------------------------------------------------------ chronologie
def periode(annee) -> int | None:
    """Indice de la période contenant l'année (av. J.-C.), ou None."""
    for i, (_, debut, fin) in enumerate(PERIODES):
        if annee is not None and fin <= annee <= debut:
            return i
    return None


def numeros(h: dict) -> dict[str, int]:
    """Rang chronologique de chaque épisode (1 = premier) : année décroissante (av. J.-C.), puis identifiant de la base,
    qui suit l'ordre du récit. Ce rang respecte les relations FOLLOWED_BY de la base (vérifié par les tests) ; la chaîne
    FOLLOWED_BY saute les épisodes non localisés (E17 → E19), qui gardent néanmoins leur rang (n° 18)."""
    return {e["event_id"]: i + 1 for i, e in enumerate(sorted(h["evenements"], key=lambda e: (-e["annee"], e["event_id"])))}


def etiquettes_numeros(episodes: list[dict], num: dict[str, int]) -> list[str]:
    """Texte du numéro de chaque épisode affiché. Plusieurs épisodes au même lieu (même point Pleiades) partagent une
    étiquette « 13·25 » portée par le premier : les numéros ne se superposent jamais."""
    groupes: dict[tuple, list[str]] = {}
    for e in episodes:
        groupes.setdefault((round(e["lat"], 4), round(e["lon"], 4)), []).append(e["event_id"])
    out = []
    for e in episodes:
        g = sorted(groupes[(round(e["lat"], 4), round(e["lon"], 4))], key=lambda a: num.get(a, 0))
        out.append("·".join(str(num.get(a, "?")) for a in g) if g[0] == e["event_id"] else "")
    return out


def rang_troncon(ordre) -> str:
    """Position d'un tronçon dans son itinéraire, d'après HAS_LEG.ordre (compté à partir de 0 dans la base)."""
    if ordre is None:
        return "position non documentée"
    return "1ᵉʳ tronçon de l'itinéraire" if int(ordre) == 0 else f"{int(ordre) + 1}ᵉ tronçon de l'itinéraire"


def meme_lieu(h: dict, event_id: str) -> list[dict]:
    """Autres épisodes localisés au même point que event_id (même lieu Pleiades)."""
    e = next((x for x in h["evenements"] if x["event_id"] == event_id), None)
    if e is None or e["place_id"] is None:
        return []
    return [x for x in h["evenements"] if x["place_id"] == e["place_id"] and x["event_id"] != event_id]


# ------------------------------------------------------------------------------------------------ continuité
def chaines_succession(h: dict, visibles: set, num: dict[str, int]) -> list[dict]:
    """Succession narrative en chaînes continues (une couleur par période) : un segment n'est tracé que si ses deux
    épisodes sont affichés et localisés ; une chaîne s'interrompt dès qu'un épisode manque (jamais de raccourci)."""
    ev = {e["event_id"]: e for e in h["evenements"]}
    segs = sorted((s for s in h["segments"] if s["de"] in visibles and s["vers"] in visibles
                   and s["lat_de"] is not None and s["lat_vers"] is not None), key=lambda s: num.get(s["de"], 0))
    out: list[dict] = []
    for s in segs:
        p = periode(ev[s["de"]]["annee"])
        if out and out[-1]["episodes"][-1] == s["de"] and out[-1]["periode"] == p:
            out[-1]["episodes"].append(s["vers"])
            out[-1]["coords"].append((s["lon_vers"], s["lat_vers"]))
        else:
            out.append(dict(periode=p, episodes=[s["de"], s["vers"]],
                            coords=[(s["lon_de"], s["lat_de"]), (s["lon_vers"], s["lat_vers"])]))
    return out


def chaines_itineraires(h: dict, routes: set | None = None) -> list[dict]:
    """Itinéraires décrits, tronçons dans l'ordre de la base, en chaînes continues (arrivée = départ suivant)."""
    par_route: dict[str, list[dict]] = {}
    for r in h["itineraires"]:
        if routes is None or r["route_id"] in routes:
            par_route.setdefault(r["route_id"], []).append(r)
    out = []
    for rid, legs in sorted(par_route.items()):
        legs = sorted(legs, key=lambda r: (r["ordre"] if r["ordre"] is not None else 99, r["leg_id"]))
        for leg in legs:
            c = out[-1] if out and out[-1]["route_id"] == rid else None
            if c is not None and c["fin"] == leg["de_id"]:
                c["troncons"].append(leg["leg_id"])
                c["coords"].append((leg["lon_vers"], leg["lat_vers"]))
                c["fin"] = leg["vers_id"]
            else:
                out.append(dict(route_id=rid, route=leg["route"], alexandre="(Alexandre" in str(leg["route"]),
                                troncons=[leg["leg_id"]], fin=leg["vers_id"],
                                coords=[(leg["lon_de"], leg["lat_de"]), (leg["lon_vers"], leg["lat_vers"])]))
    return out


# ------------------------------------------------------------------------------------------------ géométrie
def merc_deg(lat: float) -> float:
    """Ordonnée de Mercator exprimée en « degrés » (même échelle que la longitude)."""
    lat = max(min(lat, 85.0), -85.0)
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def lat_de_merc_deg(y: float) -> float:
    return math.degrees(2 * math.atan(math.exp(math.radians(y))) - math.pi / 2)


def chevrons(coords: list[tuple], taille: float = 0.55, position: float = 0.56, ouverture: float = 27.0) -> list[list]:
    """Pointe de flèche (« V ») sur chaque segment d'une ligne, orientée du départ vers l'arrivée. Calcul dans le plan de
    Mercator pour suivre le trait affiché ; taille en degrés, bornée à 30 % de la longueur du segment."""
    out = []
    for (x0, la0), (x1, la1) in zip(coords, coords[1:]):
        y0, y1 = merc_deg(la0), merc_deg(la1)
        lg = math.hypot(x1 - x0, y1 - y0)
        if lg < 1e-6:
            continue
        s = min(taille, 0.3 * lg)
        ang = math.atan2(y1 - y0, x1 - x0)
        px, py = x0 + (x1 - x0) * position, y0 + (y1 - y0) * position
        ailes = [(px + s * math.cos(ang + math.pi + k * math.radians(ouverture)),
                  py + s * math.sin(ang + math.pi + k * math.radians(ouverture))) for k in (1, -1)]
        out.append([[ailes[0][0], lat_de_merc_deg(ailes[0][1])], [px, lat_de_merc_deg(py)],
                    [ailes[1][0], lat_de_merc_deg(ailes[1][1])]])
    return out


def cadrage(points: list[tuple], a_min: float = 0.45, a_max: float = 1.15, marge: float = 0.07,
            largeur_min: float = 12.0, largeur_px: int = 1100) -> dict:
    """Cadre de la carte sur les points affichés (lon, lat).

    `bounds` sert de maxBounds à MapLibre : la carte zoome jusqu'à ce que sa fenêtre tienne dans la boîte. La boîte a la
    largeur des données (marges comprises) et une hauteur d'au moins `a_max` fois cette largeur : pour toute fenêtre dont
    le rapport hauteur / largeur est compris entre `a_min` et `a_max`, c'est la largeur qui fixe le zoom, et tous les
    points restent visibles, quelle que soit la largeur de l'écran. `zoom` (pour une carte de `largeur_px` pixels) sert
    quand le cadrage automatique est désactivé."""
    if not points:
        points = [(EMPRISE["ouest"] + 14, EMPRISE["sud"] + 14), (EMPRISE["est"] - 10, EMPRISE["nord"] - 10)]
    xs = [p[0] for p in points]
    ys = [merc_deg(p[1]) for p in points]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w = max((x1 - x0) * (1 + 2 * marge), largeur_min)
    h = (y1 - y0) * (1 + 2 * marge)
    larg = max(w, h / a_min)
    haut = max(h, larg * a_max)
    ex0, ex1 = EMPRISE["ouest"], EMPRISE["est"]
    ey0, ey1 = merc_deg(EMPRISE["sud"]), merc_deg(EMPRISE["nord"])
    larg, haut = min(larg, ex1 - ex0), min(haut, ey1 - ey0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ouest = min(max(cx - larg / 2, ex0), ex1 - larg)
    sud = min(max(cy - haut / 2, ey0), ey1 - haut)
    zoom = math.log2(largeur_px * 360 / (512 * larg))
    return dict(bounds=dict(west=round(ouest, 4), east=round(ouest + larg, 4), south=round(lat_de_merc_deg(sud), 4),
                            north=round(lat_de_merc_deg(sud + haut), 4)),
                center=dict(lon=round(cx, 4), lat=round(lat_de_merc_deg(cy), 4)), zoom=round(zoom, 3),
                largeur_deg=round(larg, 3))


# ------------------------------------------------------------------------------------------------ fond hors ligne
@functools.lru_cache(maxsize=8)
def fond_image(nom: str, usage: str = "ecran") -> dict | None:
    """Image de relief (Web Mercator) prête pour une couche MapLibre : URI de données et coins (lon, lat)."""
    p = FOND / f"{nom}_{usage}.jpg"
    meta = FOND / "fond_meta.json"
    if not p.exists() or not meta.exists():
        return None
    coins = json.loads(meta.read_text(encoding="utf-8"))["coins"]
    return dict(source="data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode("ascii"), coordinates=coins,
                fichier=str(p.relative_to(ROOT)).replace("\\", "/"))


@functools.lru_cache(maxsize=1)
def toponymes() -> list[dict]:
    p = FOND / "toponymes.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


@functools.lru_cache(maxsize=1)
def terres_etendues() -> dict | None:
    p = FOND / "terres_etendues.geojson"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def incertitude(e: dict, etendu: bool) -> tuple[str, str]:
    """(classe, explication) de la localisation d'un épisode, d'après les champs Pleiades de la base."""
    if etendu:
        return ("entité étendue", f"point représentatif d'une entité étendue ({e.get('types_lieu')}) : le lieu exact "
                                  "de l'épisode n'est pas connu ; l'étendue réelle n'est pas quantifiée")
    if e.get("precision") not in ("precise", None):
        return ("approximative", f"localisation de précision « {e.get('precision')} » selon Pleiades")
    if e.get("precision") is None:
        return ("non documentée", "précision de la localisation non documentée")
    return ("précise", "lieu ponctuel localisé par Pleiades (précision « precise »)")
