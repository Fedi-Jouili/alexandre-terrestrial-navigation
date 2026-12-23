"""Premier gel explicite ou contrôle des entrées de l'expérience civile."""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEL = ROOT / "experiments/PROTOCOL_geo_SHA256.txt"


def manifeste():
    fichiers = ["experiments/PROTOCOL_geo.md", "experiments/PROTOCOL_geo_deviations.md",
                "tools/run_geo_confirmatoire.py", "tools/gel_geo.py", "src/logistics/model.py",
                "src/geonet/*.py", "Data/processed/historical_connections.csv",
                "Data/raw/pleiades/pleiades-places-latest.csv.gz", "Data/raw/pleiades/time-periods.ttl",
                "Data/raw/awmc/Cultural-Data__roads__roads.geojson", "Data/raw/dem/gmted2010/*.tif",
                "Data/raw/logistics/climate/grille/power_clim_*.json", "Data/raw/logistics/climate/worldclim/*.zip",
                "Data/raw/natural_earth/ne_10m_*.zip", "Data/processed/geo/observations_antiques.csv",
                "Data/raw/logistics/metrology/smith_*.html"]
    fichiers.extend(f"src/geodata/{s}.py" for s in ("harmonise", "metrologie", "zone"))
    lignes = []
    for pattern in fichiers:
        paths = sorted(ROOT.glob(pattern))
        if not paths:
            raise FileNotFoundError(pattern)
        for p in paths:
            data = p.read_bytes()
            if p.suffix in (".py", ".md", ".csv", ".ttl", ".json", ".geojson", ".html"):
                data = data.replace(b"\r\n", b"\n")
            lignes.append(hashlib.sha256(data).hexdigest() + "  " + p.relative_to(ROOT).as_posix())
    return "\n".join(lignes) + "\n"


def verifier():
    if not GEL.exists() or GEL.read_text(encoding="utf-8") != manifeste():
        raise RuntimeError("Gel géographique absent ou divergent. Examiner les écarts avant de calculer.")
    return hashlib.sha256(GEL.read_text(encoding="utf-8").encode()).hexdigest()


if __name__ == "__main__":
    if sys.argv[1:] == ["--initial"]:
        contenu = manifeste()
        with GEL.open("x", encoding="utf-8", newline="\n") as f:
            f.write(contenu)
    print("Gel vérifié", verifier())
