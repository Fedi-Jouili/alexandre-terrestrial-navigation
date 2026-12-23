"""Téléchargement journalisé des couches Natural Earth utiles à la carte historique (relief et toponymie physique).

    python tools/fetch_natural_earth_relief.py

Natural Earth est dans le domaine public (https://www.naturalearthdata.com/about/terms-of-use/).
- SR_50M            : relief ombré 1:50 m (niveaux de gris), fond « relief ombré » de la carte ;
- HYP_50M_SR_W      : teintes hypsométriques, relief ombré et eau 1:50 m, fond « relief en couleurs » ;
- geography_marine_polys  : noms des mers et golfes (champ name_fr) ;
- geography_regions_polys : noms des chaînes de montagnes, déserts et plateaux (champ name_fr).

Règles du projet : données brutes dans Data/raw/ ; fichier déjà présent jamais retéléchargé ; chaque téléchargement
(réussi ou non) est journalisé dans Data/metadata/download_log.csv avec sa taille et son SHA-256 ; archive vérifiée.
"""
from __future__ import annotations

import csv
import hashlib
import io
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "raw" / "natural_earth"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
FICHIERS = {
    "SR_50M.zip": "https://naciscdn.org/naturalearth/50m/raster/SR_50M.zip",
    "HYP_50M_SR_W.zip": "https://naciscdn.org/naturalearth/50m/raster/HYP_50M_SR_W.zip",
    "ne_10m_geography_marine_polys.zip": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_geography_marine_polys.zip",
    "ne_10m_geography_regions_polys.zip": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_geography_regions_polys.zip",
}


def journal(url: str, local: Path, statut: str, http: str = "", data: bytes = b"", ctype: str = "", msg: str = "ok",
            source: str = "natural_earth"):
    with LOG.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=["timestamp", "source_id", "url", "local_path", "status", "http_status", "size_bytes",
                                      "sha256", "content_type", "message"]).writerow(dict(
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%S"), source_id=source, url=url,
            local_path=str(local.relative_to(ROOT)).replace("/", "\\"), status=statut, http_status=http,
            size_bytes=len(data) if data else "", sha256=hashlib.sha256(data).hexdigest() if data else "",
            content_type=ctype, message=msg))


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    erreurs = 0
    for nom, url in FICHIERS.items():
        local = RAW / nom
        if local.exists():
            print(f"déjà présent, non retéléchargé : {local.relative_to(ROOT)}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (projet universitaire)"})
            with urllib.request.urlopen(req, timeout=600) as r:
                data, http, ctype = r.read(), str(r.status), r.headers.get("Content-Type", "")
            with zipfile.ZipFile(io.BytesIO(data)) as z:                     # archive lisible et complète
                bad = z.testzip()
            if bad is not None:
                raise ValueError(f"archive corrompue ({bad})")
            local.write_bytes(data)
            journal(url, local, "Téléchargé et validé", http, data, ctype)
            print(f"{nom} : {len(data) / 1e6:.1f} Mo, SHA-256 {hashlib.sha256(data).hexdigest()[:16]}…")
        except Exception as e:  # noqa: BLE001 — l'échec est journalisé, jamais masqué
            journal(url, local, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
            print(f"ÉCHEC {nom} : {type(e).__name__}: {e}", file=sys.stderr)
            erreurs += 1
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
