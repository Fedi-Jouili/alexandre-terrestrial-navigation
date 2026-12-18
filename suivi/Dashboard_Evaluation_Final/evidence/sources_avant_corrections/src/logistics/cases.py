"""Climat, terrain et réseaux des trois cas d'étude (protocole v3, sections C et D–E, figées avant ce code).

    python -m src.logistics.cases

Sorties (Data/processed/) :
- climate_monthly.csv   normales mensuelles NASA POWER par point (étapes, lieux de passage, corridor), altitude ;
                        tmax_c / tmin_c = moyennes des maxima / minima JOURNALIERS 2001–2025, calculées sur les séries
                        journalières POWER ; tmax_abs_c = maximum absolu (T2M_MAX de la climatologie), pour information.
                        Correctif du 2026-12-13 : voir experiments/PROTOCOL_v3_ecarts.md
- climate_alerts.csv    alertes déclarées (chaleur, neige, fortes pluies, altitude) par point et par mois
- case_nodes.csv        nœuds des réseaux : lieu Pleiades (ou point de région déclaré), eau et vivres disponibles
- case_legs.csv         arcs : variante documentée ou corridor modélisé, distance, altitude maximale, points climat
- case_validation.csv   durées rapportées par les sources pour chaque cas (extraits vérifiés ailleurs)

Rien n'est une route attestée : un « corridor modélisé » relie deux lieux attestés par une droite géodésique et un
facteur de détour déclaré ; une « variante documentée » est une route que les sources nomment, sans tracé connu.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, PROC = ROOT / "Data" / "raw" / "logistics", ROOT / "Data" / "processed"
MOIS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
SEUILS = dict(chaleur_tmax=35.0, neige_mm_j=1.0, pluie_mm_j=5.0, col_m=3000.0)       # protocole, section C
DETOUR = (1.2, 1.5)                                                                     # protocole, section D–E


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    p = math.pi / 180
    a = math.sin((lat2 - lat1) * p / 2) ** 2 + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def daily_means(point_id: str) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Moyennes mensuelles des maxima et minima journaliers (séries POWER 2001–2025, valeur manquante -999 exclue),
    et écart-type interannuel de la moyenne mensuelle des maxima (sensibilité au climat, phase G)."""
    d = json.loads((RAW / "climate" / f"nasa_power_daily_{point_id}.json").read_text(encoding="utf-8"))
    out = []
    for k in ("T2M_MAX", "T2M_MIN"):
        x = pd.Series(d["properties"]["parameter"][k], dtype=float).replace(-999.0, float("nan"))
        x.index = pd.to_datetime(x.index, format="%Y%m%d")
        if x.index.min().year != 2001 or x.index.max().year != 2025:
            raise ValueError(f"{point_id} : série journalière incomplète")
        out.append(x.groupby(x.index.month).mean())
        if k == "T2M_MAX":
            sd = x.groupby([x.index.year, x.index.month]).mean().groupby(level=1).std(ddof=1)
    return out[0], out[1], sd


def climate() -> pd.DataFrame:
    pts = pd.read_csv(RAW / "climate" / "points.csv")
    elev = json.loads((RAW / "terrain" / "open_meteo_elevation.json").read_text(encoding="utf-8"))["elevation"]
    pts["altitude_m"] = elev
    rows = []
    for r in pts.itertuples():
        j = json.loads((RAW / "climate" / f"nasa_power_{r.point_id}.json").read_text(encoding="utf-8"))
        par = j["properties"]["parameter"]
        tmax, tmin, tsd = daily_means(r.point_id)
        for i, m in enumerate(MOIS):
            rows.append(dict(point_id=r.point_id, nom=r.nom, type=r.type, place_id=r.place_id, lat=r.lat, lon=r.lon,
                             altitude_m=r.altitude_m, mois=i + 1, tmax_c=round(tmax[i + 1], 2), tmoy_c=par["T2M"][m],
                             tmin_c=round(tmin[i + 1], 2), tmax_sd_c=round(tsd[i + 1], 2),
                             tmax_abs_c=par["T2M_MAX"][m],
                             pluie_mm_j=par["PRECTOTCORR"][m], neige_mm_j=par["PRECSNOLAND"][m]))
    df = pd.DataFrame(rows)
    df = df.replace(-999.0, float("nan"))
    df["alerte_chaleur"] = df.tmax_c >= SEUILS["chaleur_tmax"]
    df["alerte_neige"] = df.neige_mm_j >= SEUILS["neige_mm_j"]
    df["alerte_pluie"] = df.pluie_mm_j >= SEUILS["pluie_mm_j"]
    df["alerte_altitude"] = df.altitude_m >= SEUILS["col_m"]
    return df


# --------------------------------------------------------------------------------------------- cas d'étude
# Nœuds : (cas, id, nom, point climat/altitude, eau, vivres, justification). eau/vivres : "oui", "non", "inconnu".
NODES = [
    ("HK", "KAP", "Alexandrie du Caucase (Kapisa)", "P59668", "oui", "oui", "ville fondée et quartiers d'hiver (Arrien 3.28) ; fleuve"),
    ("HK", "HK4", "Col (milieu du corridor modélisé)", "HK4", "inconnu", "non", "point d'échantillonnage, pas un lieu attesté"),
    ("HK", "DRA", "Drapsaka", "P971746", "oui", "oui", "« having there given his army a rest » (Arrien 3.29)"),
    ("HK", "AOR", "Aornos (Bactriane)", "P971696", "oui", "oui", "« the largest cities in the land of the Bactrians » (Arrien 3.29)"),
    ("HK", "BAC", "Bactres", "P961886", "oui", "oui", "idem"),
    ("GD", "PAT", "Patala", "P59987", "oui", "oui", "delta de l'Indus ; base de départ"),
    ("GD", "ARA", "Arabis (fleuve)", "P59690", "oui", "inconnu", "fleuve"),
    ("GD", "RHA", "Rhambakia (Orites, « Ora »)", "P59675", "inconnu", "inconnu", "point de départ des 60 jours (Arrien 6.24 : « from Ora »)"),
    ("GD", "GED", "Gédrosie (point de région, pour Pura non localisée)", "E23", "non", "non",
     "« in many places there was no water for the army » (Arrien 6.23) ; Pura n'est pas localisée dans Pleiades"),
    ("GD", "CAR", "Carmanie (point de région)", "P29517", "oui", "oui", "vivres demandés « to the gates of Carmania » (Diodore 17.105)"),
    ("GD", "KAN", "Vieux Kandahar (Arachosie)", "P630721027", "inconnu", "inconnu", "route de Cratère (Arrien 6.17 : « Arachotians »)"),
    ("GD", "PRO", "Prophthasia (Drangiane)", "P29718", "inconnu", "inconnu", "route de Cratère (Arrien 6.17 : « Zarangians »)"),
    ("PG", "SUS", "Suse", "E14", "oui", "oui", "prise de Suse ; trésor et vivres"),
    ("PG", "PGA", "Portes persiques", "E15", "inconnu", "non", "défilé barré d'un mur (Arrien 3.18)"),
    ("PG", "PER", "Persépolis", "E16", "oui", "oui", "capitale ; quatre mois de séjour (Plutarque 37)"),
]
# Arcs : (cas, id, de, vers, nature, option, points climat traversés, justification ou source)
LEGS = [
    ("HK", "HK-a", "KAP", "HK4", "corridor modélisé", "traversée", ["P59668", "HK1", "HK2", "HK3", "HK4"],
     "traversée du « Caucase » (Arrien 3.28 ; Diodore 17.83 ; Quinte-Curce 7.3) ; tracé non documenté"),
    ("HK", "HK-b", "HK4", "DRA", "corridor modélisé", "traversée", ["HK4", "HK5", "HK6", "HK7", "P971746"], "idem"),
    ("HK", "HK-c", "DRA", "AOR", "corridor modélisé", "Bactriane", ["P971746", "P971696"], "Arrien 3.29"),
    ("HK", "HK-d", "AOR", "BAC", "corridor modélisé", "Bactriane", ["P971696", "P961886"], "Arrien 3.29"),
    ("GD", "GD-c1", "PAT", "ARA", "corridor modélisé", "route côtière (Alexandre)", ["P59987", "P59690"], "Arrien 6.21"),
    ("GD", "GD-c2", "ARA", "RHA", "corridor modélisé", "route côtière (Alexandre)", ["P59690", "P59675"], "Arrien 6.21–22"),
    ("GD", "GD-c3", "RHA", "GED", "corridor modélisé", "route côtière (Alexandre)", ["P59675", "E23"], "60 jours d'Ora à Pura (Arrien 6.24)"),
    ("GD", "GD-c4", "GED", "CAR", "corridor modélisé", "route côtière (Alexandre)", ["E23", "P29517"], "Arrien 6.27–28"),
    ("GD", "GD-i1", "PAT", "KAN", "corridor modélisé", "route intérieure (Cratère)", ["P59987", "P630721027"],
     "« the route through the lands of the Arachotians and Zarangians » (Arrien 6.17) ; départ réel de Cratère plus au nord"),
    ("GD", "GD-i2", "KAN", "PRO", "corridor modélisé", "route intérieure (Cratère)", ["P630721027", "P29718"], "idem"),
    ("GD", "GD-i3", "PRO", "CAR", "corridor modélisé", "route intérieure (Cratère)", ["P29718", "P29517"], "idem"),
    ("PG", "PG-1", "SUS", "PGA", "variante documentée", "par les Portes (Alexandre)", ["E14", "E15"],
     "Arrien 3.18 ; Diodore 17.68 et Quinte-Curce 5.3.17 : défilé atteint le cinquième jour, compté depuis l'Uxiane et non depuis Suse (durée non comparable à cet arc)"),
    ("PG", "PG-2", "PGA", "PER", "variante documentée", "par les Portes (Alexandre)", ["E15", "E16"],
     "contournement de nuit dans la neige (Arrien 3.18 ; Diodore 17.68)"),
    ("PG", "PG-3", "SUS", "PER", "variante documentée", "route des chariots (Parménion)", ["E14", "E16"],
     "« along the carriage road leading into that country » (Arrien 3.18) ; « campestri itinere » (Quinte-Curce 5.3.16) ; tracé inconnu ; Suse–Persépolis : 4 200 stades d'après Ératosthène (Strabon 15.3.1)"),
]
# Durées rapportées (validation, protocole G) : (cas, arcs couverts, durée en jours, saison, source, rôle)
VALIDATION = [
    ("HK", "HK-a;HK-b", 16, "printemps 329 (neige)", "Diodore 17.83 : « In sixteen days he marched across this range »", "calage du facteur de neige"),
    ("HK", "HK-a;HK-b", 17, "printemps 329 (neige)", "Quinte-Curce 7.3 : « XVII dierum spatio Caucasum superavit exercitus »", "calage du facteur de neige"),
    ("HK", "HK-b;HK-a", 10, "fin de printemps ou été 327 (sens inverse)", "Arrien 4.22 : « He crossed the Caucasus in ten days »", "validation sans neige"),
    ("GD", "GD-c3", 60, "automne 325", "Arrien 6.24 : « he arrived there in sixty days after starting from Ora »", "ordre de grandeur"),
]


def build() -> dict:
    cl = climate()
    pts = cl.drop_duplicates("point_id").set_index("point_id")
    nodes = pd.DataFrame(NODES, columns=["cas", "node_id", "nom", "point_id", "eau", "vivres", "justification"])
    nodes = nodes.join(pts[["place_id", "lat", "lon", "altitude_m"]], on="point_id")
    legs = []
    for cas, lid, a, b, nature, option, cpts, just in LEGS:
        na, nb = nodes.set_index("node_id").loc[a], nodes.set_index("node_id").loc[b]
        d = haversine_km(na.lat, na.lon, nb.lat, nb.lon)
        legs.append(dict(cas=cas, leg_id=lid, de=a, vers=b, nature=nature, option=option, points_climat=";".join(cpts),
                         distance_orthodromique_km=round(d, 1), distance_bas_km=round(d * DETOUR[0], 1),
                         distance_haut_km=round(d * DETOUR[1], 1),
                         altitude_max_m=float(max(pts.loc[p, "altitude_m"] for p in cpts)), justification=just))
    legs = pd.DataFrame(legs)
    val = pd.DataFrame(VALIDATION, columns=["cas", "arcs", "duree_jours", "saison", "source", "role"])
    alerts = cl[cl.alerte_chaleur | cl.alerte_neige | cl.alerte_pluie | cl.alerte_altitude]
    PROC.mkdir(parents=True, exist_ok=True)
    cl.to_csv(PROC / "climate_monthly.csv", index=False, encoding="utf-8")
    alerts.to_csv(PROC / "climate_alerts.csv", index=False, encoding="utf-8")
    nodes.to_csv(PROC / "case_nodes.csv", index=False, encoding="utf-8")
    legs.to_csv(PROC / "case_legs.csv", index=False, encoding="utf-8")
    val.to_csv(PROC / "case_validation.csv", index=False, encoding="utf-8")
    return dict(points=int(cl.point_id.nunique()), alertes=int(len(alerts)), noeuds=len(nodes), arcs=len(legs))


if __name__ == "__main__":
    print(build())
    print(pd.read_csv(PROC / "case_legs.csv")[["leg_id", "option", "distance_orthodromique_km", "distance_bas_km",
                                                "distance_haut_km", "altitude_max_m"]].to_string(index=False))
