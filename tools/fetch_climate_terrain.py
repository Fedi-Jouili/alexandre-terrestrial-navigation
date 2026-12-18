"""Climat mensuel et relief aux étapes de la campagne et aux lieux de passage des cas d'étude (phase C).

    python tools/fetch_climate_terrain.py

- Climat : NASA POWER, API de climatologie (réanalyse MERRA-2, normales mensuelles 2001–2025), paramètres T2M_MAX
  (température maximale à 2 m), T2M (température moyenne), PRECTOTCORR (précipitations, mm/jour), PRECSNOLAND
  (chute de neige sur terre, mm/jour). Choisie à la place de l'API Open-Meteo Archive (ERA5) prévue par la mission :
  des séries journalières de 30 ans pour ~40 lieux dépassent le quota quotidien gratuit d'Open-Meteo ; NASA POWER
  fournit directement la climatologie mensuelle, une requête par lieu. Écart consigné dans suivi/Audit/16.
- Correctif du 2026-12-13 (avant tout calcul logistique) : dans la climatologie POWER, T2M_MAX est le MAXIMUM
  ABSOLU de la période (« the maximum hourly air temperature … in the period of interest »), pas la moyenne des
  maxima journaliers visée par le protocole. T2M_MAX_AVG (fichiers nasa_power_avg_<point>.json) ne l'est pas non
  plus : contrôle sur les séries journalières, c'est la moyenne interannuelle du maximum du mois. La moyenne des
  maxima journaliers est donc calculée sur les séries JOURNALIÈRES POWER 2001–2025 (T2M_MAX, T2M_MIN ; fichiers
  nasa_power_daily_<point>.json). Le dictionnaire officiel des paramètres est conservé
  (power_parameters_climatology_AG.json). Aucun fichier antérieur n'est supprimé.
- Relief : API d'élévation d'Open-Meteo (Copernicus DEM GLO-90), une requête pour tous les points.

Le climat moderne n'est qu'une approximation DÉCLARÉE du climat de 334–323 av. J.-C.
Règles : fichier présent non retéléchargé ; journal Data/metadata/download_log.csv (SHA-256) ; échec journalisé.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "raw" / "logistics"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
POWER = ("https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M_MAX,T2M,PRECTOTCORR,PRECSNOLAND"
         "&community=AG&longitude={lon}&latitude={lat}&format=JSON")
# Lieux de passage des cas d'étude (identifiants et coordonnées Pleiades vérifiés dans le dump local)
WAYPOINTS = [
    ("pleiades:59668", "Alexandrie du Caucase (Kapisa)", 34.992542, 69.310488),
    ("pleiades:971746", "Drapsaka", 36.7169365, 68.8607435),
    ("pleiades:971696", "Aornos (Bactriane)", 36.683333, 67.683333),
    ("pleiades:961886", "Bactres (Zariaspa)", 36.7679408775, 66.9010967796),
    ("pleiades:59987", "Patala", 24.72237, 68.065079),
    ("pleiades:59690", "Arabis (fleuve)", 24.9697618302, 66.8130000046),
    ("pleiades:59675", "Rhambakia (Orites)", 26.1307298982, 66.4596675625),
    ("pleiades:59881", "Kokala", 25.6558, 66.455092),
    ("pleiades:29586", "Harmozeia", 27.161555, 56.22236),
    ("pleiades:29517", "Carmanie (région)", 27.4992930482, 57.0291406073),
    ("pleiades:630721027", "Vieux Kandahar (Arachosie)", 31.6026085582, 65.6588689353),
    ("pleiades:29718", "Prophthasia (Drangiane)", 32.3821190109, 62.1116528744),
]
POWER_AVG = ("https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M_MAX_AVG,T2M_MIN_AVG"
             "&community=AG&longitude={lon}&latitude={lat}&format=JSON")
POWER_DAILY = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MAX,T2M_MIN"
               "&community=AG&longitude={lon}&latitude={lat}&start=20010101&end=20251231&format=JSON")
POWER_PARAMS = "https://power.larc.nasa.gov/api/system/manager/parameters?community=AG&temporal=climatology"
N_SAMPLES = 9   # points du corridor Kapisa → Drapsaka (traversée de l'Hindou Kouch), extrémités comprises


def log(sid, url, rel, status, data=b"", msg="ok"):
    with LOG.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=["timestamp", "source_id", "url", "local_path", "status", "http_status",
                                      "size_bytes", "sha256", "content_type", "message"]).writerow(dict(
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%S"), source_id=sid, url=url, local_path=("Data/raw/logistics/" + rel).replace("/", "\\"),
            status=status, http_status="", size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest() if data else "",
            content_type="", message=msg))


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (projet universitaire)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def points() -> pd.DataFrame:
    ev = pd.read_csv(ROOT / "Data" / "processed" / "historical_events.csv")
    pl = pd.read_csv(ROOT / "Data" / "processed" / "places.csv", usecols=["place_id", "lat", "lon"])
    e = ev.merge(pl, on="place_id", how="left").dropna(subset=["lat"])
    rows = [dict(point_id=r.event_id, nom=r.label_fr, place_id=r.place_id, lat=r.lat, lon=r.lon, type="étape (épisode)")
            for r in e.itertuples()]
    rows += [dict(point_id=pid.replace("pleiades:", "P"), nom=n, place_id=pid, lat=la, lon=lo, type="lieu de passage")
             for pid, n, la, lo in WAYPOINTS]
    a, b = WAYPOINTS[0], WAYPOINTS[1]
    for k in range(1, N_SAMPLES - 1):
        t = k / (N_SAMPLES - 1)
        rows.append(dict(point_id=f"HK{k}", nom=f"corridor Kapisa → Drapsaka, point {k}", place_id="",
                         lat=a[2] + t * (b[2] - a[2]), lon=a[3] + t * (b[3] - a[3]),
                         type="point d'échantillonnage (corridor modélisé)"))
    df = pd.DataFrame(rows).drop_duplicates("point_id")
    df["lat"], df["lon"] = df.lat.round(4), df.lon.round(4)
    return df


def main() -> int:
    pts = points()
    (RAW / "climate").mkdir(parents=True, exist_ok=True)
    pts.to_csv(RAW / "climate" / "points.csv", index=False, encoding="utf-8")
    ok = True
    rel = "climate/power_parameters_climatology_AG.json"
    if not (RAW / rel).exists():
        try:
            data = get(POWER_PARAMS)
            j = json.loads(data)
            if "average of the daily maximum" not in j["T2M_MAX_AVG"]["definition"]:
                raise ValueError("définition de T2M_MAX_AVG inattendue")
            (RAW / rel).write_bytes(data)
            log("nasa_power", POWER_PARAMS, rel, "Téléchargé et validé", data)
            print("dictionnaire des paramètres POWER")
        except Exception as e:  # noqa: BLE001
            ok = False
            log("nasa_power", POWER_PARAMS, rel, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
            print("ÉCHEC dictionnaire", e)
    jobs = [(f"climate/nasa_power_{r.point_id}.json", POWER.format(lat=r.lat, lon=r.lon), "T2M_MAX", r)
            for r in pts.itertuples()]
    jobs += [(f"climate/nasa_power_avg_{r.point_id}.json", POWER_AVG.format(lat=r.lat, lon=r.lon), "T2M_MAX_AVG", r)
             for r in pts.itertuples()]
    jobs += [(f"climate/nasa_power_daily_{r.point_id}.json", POWER_DAILY.format(lat=r.lat, lon=r.lon), "T2M_MAX", r)
             for r in pts.itertuples()]
    for rel, url, key, r in jobs:
        dest = RAW / rel
        if dest.exists():
            continue
        try:
            data = get(url)
            j = json.loads(data)
            if key not in j["properties"]["parameter"]:
                raise ValueError(f"réponse sans {key}")
        except Exception as e:  # noqa: BLE001
            ok = False
            log("nasa_power", url, rel, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
            print("ÉCHEC", r.point_id, e)
            continue
        dest.write_bytes(data)
        log("nasa_power", url, rel, "Téléchargé et validé", data)
        print("climat :", r.point_id, r.nom)
        time.sleep(1.0)
    rel = "terrain/open_meteo_elevation.json"
    dest = RAW / rel
    if not dest.exists():
        url = ("https://api.open-meteo.com/v1/elevation?latitude=" + ",".join(map(str, pts.lat))
               + "&longitude=" + ",".join(map(str, pts.lon)))
        try:
            data = get(url)
            if len(json.loads(data).get("elevation", [])) != len(pts):
                raise ValueError("nombre d'altitudes inattendu")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            log("open_meteo_elevation", url[:200], rel, "Téléchargé et validé", data)
            print("altitudes :", len(pts), "points")
        except Exception as e:  # noqa: BLE001
            ok = False
            log("open_meteo_elevation", url[:200], rel, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
            print("ÉCHEC altitudes", e)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
