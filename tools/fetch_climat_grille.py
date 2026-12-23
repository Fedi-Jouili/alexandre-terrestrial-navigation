"""Climatologie NASA POWER sur une grille régulière, pour le réseau géographique (cols saisonniers, chaleur).

    python tools/fetch_climat_grille.py --ouest 26 --est 50 --sud 28 --nord 42 --pas 2

NASA POWER (réanalyse MERRA-2, normales mensuelles), API de climatologie, une requête par point ; données ouvertes de
la NASA. Paramètres : PRECSNOLAND (chute de neige sur terre, mm/jour), T2M (température moyenne à 2 m, °C),
PRECTOTCORR (précipitations, mm/jour). Résolution native ≈ 0,5° × 0,625° : un point représente une maille, pas un col.
Le climat est MODERNE (2001–2025) : ce n'est pas une reconstitution du climat antique.

Règles du projet : fichier présent non retéléchargé ; journal Data/metadata/download_log.csv (SHA-256) ; échec journalisé.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_natural_earth_relief import ROOT, journal  # noqa: E402

URL = ("https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=PRECSNOLAND,T2M,PRECTOTCORR"
       "&community=AG&longitude={lon}&latitude={lat}&format=JSON")
RAW = ROOT / "Data" / "raw" / "logistics" / "climate" / "grille"


def telecharger_point(lat: float, lon: float, tentatives: int = 3) -> bool:
    """Télécharge la climatologie d'un point (idempotent : un fichier présent est un fichier déjà validé)."""
    local = RAW / f"power_clim_{lat:+06.1f}_{lon:+06.1f}.json"
    if local.exists():
        return True
    RAW.mkdir(parents=True, exist_ok=True)
    url = URL.format(lat=lat, lon=lon)
    for essai in range(1, tentatives + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (projet universitaire)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data, http = r.read(), str(r.status)
            json.loads(data)["properties"]["parameter"]["PRECSNOLAND"]          # réponse complète
            local.write_bytes(data)
            journal(url, local, "Téléchargé et validé", http, data, "application/json", source="nasa_power_grille")
            time.sleep(1.0)
            return True
        except Exception as e:  # noqa: BLE001
            if essai < tentatives:
                time.sleep(5.0 * essai)
                continue
            journal(url, local, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}", source="nasa_power_grille")
            print(f"ÉCHEC {lat} {lon} : {type(e).__name__}", file=sys.stderr)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    for k, v in (("ouest", 26), ("est", 50), ("sud", 28), ("nord", 42), ("pas", 2)):
        ap.add_argument(f"--{k}", type=float, default=v)
    a = ap.parse_args()
    pts = [(round(a.sud + i * a.pas, 3), round(a.ouest + j * a.pas, 3))
           for i in range(int((a.nord - a.sud) / a.pas) + 1) for j in range(int((a.est - a.ouest) / a.pas) + 1)]
    erreurs = sum(not telecharger_point(lat, lon) for lat, lon in pts)
    print(f"{len(pts)} points, {erreurs} échec(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
