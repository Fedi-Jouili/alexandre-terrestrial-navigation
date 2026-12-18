"""Télécharge les couches territoriales de l'Ancient World Mapping Center (AWMC) dans Data/raw/awmc/.

    python tools/fetch_awmc_territories.py

Couches (dépôt https://github.com/AWMC/geodata, branche master, licence ODbL 1.0, données dérivées du Barrington
Atlas of the Greek and Roman World) :
- Cultural-Data/political_shading/alexanders_empire/alexanders_empire.geojson : emprise de l'empire d'Alexandre ;
- Cultural-Data/political_shading/persian_extent/extent_of_the_persian_empire.geojson : emprise de l'empire perse ;
- Cultural-Data/regional_name_linework/regional_names_linework.geojson : noms de régions, de peuples et de reliefs,
  avec les dates Pleiades de chaque nom ;
- Cultural-Data/roads/roads.geojson : routes antiques du Barrington Atlas (déjà présente avant cette révision ; ajoutée
  à la liste pour être contrôlée et journalisée). Sa datation (codes de période A, C, H, R, L) est examinée par
  src/graphs/availability_v2.py avant tout usage : une route romaine ou non datée n'est jamais une route de 334–323.

Règles du projet : un fichier brut déjà présent et valide n'est jamais retéléchargé ni modifié ; chaque fichier est
contrôlé (GeoJSON FeatureCollection lisible) et consigné dans Data/metadata/download_log.csv avec son empreinte
SHA-256. Les couches de la même source déjà présentes (littoraux, eaux intérieures, routes romaines) ne sont pas
touchées.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "raw" / "awmc"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
BASE = "https://raw.githubusercontent.com/AWMC/geodata/master/"
LAYERS = ["Cultural-Data/political_shading/alexanders_empire/alexanders_empire.geojson",
          "Cultural-Data/political_shading/persian_extent/extent_of_the_persian_empire.geojson",
          "Cultural-Data/regional_name_linework/regional_names_linework.geojson",
          # routes antiques (révision de la matrice de testabilité, condition G) : leur datation est examinée avant tout
          # usage ; une route non datée ou romaine n'est jamais présentée comme une route de 334–323
          "Cultural-Data/roads/roads.geojson"]


def local_name(path: str) -> str:
    """Même convention que les fichiers AWMC déjà téléchargés : « / » remplacé par « __ »."""
    return path.replace("/", "__")


def check_geojson(data: bytes) -> int:
    d = json.loads(data.decode("utf-8"))
    if d.get("type") != "FeatureCollection" or not d.get("features"):
        raise ValueError("pas une FeatureCollection non vide")
    return len(d["features"])


def log_row(**row) -> None:
    with LOG.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["timestamp", "source_id", "url", "local_path", "status", "http_status",
                                          "size_bytes", "sha256", "content_type", "message"])
        w.writerow(row)


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    failures = 0
    for path in LAYERS:
        url, dest = BASE + path, RAW / local_name(path)
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
        rel = str(dest.relative_to(ROOT)).replace("/", "\\")
        if dest.exists():
            data = dest.read_bytes()
            n = check_geojson(data)
            log_row(timestamp=stamp, source_id="awmc", url=url, local_path=rel, status="Déjà disponible localement",
                    http_status="", size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type="",
                    message=f"fichier valide réutilisé ({n} entités)")
            print(f"déjà présent : {dest.name} ({n} entités)")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ro-geodata/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "")
            n = check_geojson(data)
        except Exception as e:  # noqa: BLE001 - l'échec est consigné, rien n'est écrit dans Data/raw
            failures += 1
            log_row(timestamp=stamp, source_id="awmc", url=url, local_path=rel, status="Échec", http_status="",
                    size_bytes=0, sha256="", content_type="", message=f"{type(e).__name__}: {str(e)[:150]}")
            print(f"ÉCHEC : {path} — {e}")
            continue
        dest.write_bytes(data)
        log_row(timestamp=stamp, source_id="awmc", url=url, local_path=rel, status="Téléchargé et validé",
                http_status=status, size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type=ctype,
                message=f"ok ({n} entités)")
        print(f"téléchargé : {dest.name} ({len(data):,} octets, {n} entités)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
