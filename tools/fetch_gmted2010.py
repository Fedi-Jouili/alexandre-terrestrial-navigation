"""Téléchargement journalisé du modèle numérique de terrain GMTED2010 (USGS), pour l'optimisation géographique.

    python tools/fetch_gmted2010.py

Source : Global Multi-resolution Terrain Elevation Data 2010 (Danielson et Gesch, USGS Open-File Report 2011-1073),
https://www.usgs.gov/coastal-changes-and-impacts/gmted2010 ; données de l'USGS : domaine public.
Produit retenu : altitude MOYENNE (« mea »), 30 secondes d'arc (≈ 0,93 km nord-sud ; ≈ 0,75 km est-ouest à 37° N),
tuiles de 30° × 20°. Limites : la moyenne lisse les crêtes et les fonds de vallée (l'altitude des cols est sous-estimée,
les pentes locales aussi) ; l'erreur verticale annoncée est d'environ 25 à 30 m (RMSE) ; le relief est actuel.

Six tuiles couvrent l'espace de la campagne (12–88° E, 8–53° N). Règles du projet : données brutes dans Data/raw/,
fichier déjà présent jamais retéléchargé, chaque téléchargement journalisé avec sa taille et son SHA-256.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_natural_earth_relief import ROOT, journal  # noqa: E402  (même format de journal)

import hashlib  # noqa: E402
import urllib.request  # noqa: E402

BASE = "https://edcintl.cr.usgs.gov/downloads/sciweb1/shared/topo/downloads/GMTED/Global_tiles_GMTED/300darcsec/mea"
RAW = ROOT / "Data" / "raw" / "dem" / "gmted2010"
TUILES = [(lat, lon) for lat in ("10N", "30N") for lon in ("000E", "030E", "060E")]


def nom(lat: str, lon: str) -> str:
    return f"{lat}{lon}_20101117_gmted_mea300.tif"


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    erreurs = 0
    for lat, lon in TUILES:
        local = RAW / nom(lat, lon)
        url = f"{BASE}/E{lon[:3]}/{nom(lat, lon)}"
        if local.exists():
            print(f"déjà présent : {local.name}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (projet universitaire)"})
            with urllib.request.urlopen(req, timeout=600) as r:
                data, http, ctype = r.read(), str(r.status), r.headers.get("Content-Type", "")
            if not data.startswith((b"II*\x00", b"MM\x00*")):
                raise ValueError("le fichier reçu n'est pas un GeoTIFF")
            local.write_bytes(data)
            journal(url, local, "Téléchargé et validé", http, data, ctype, source="gmted2010")
            print(f"{local.name} : {len(data) / 1e6:.1f} Mo, SHA-256 {hashlib.sha256(data).hexdigest()[:16]}…")
        except Exception as e:  # noqa: BLE001 — l'échec est journalisé
            journal(url, local, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}", source="gmted2010")
            print(f"ÉCHEC {local.name} : {type(e).__name__}: {e}", file=sys.stderr)
            erreurs += 1
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
