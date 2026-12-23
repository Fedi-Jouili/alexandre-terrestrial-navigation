"""Collecte des sources de l'extension géographique (déplacements civils dans l'espace d'Alexandre).

    python tools/fetch_geo_sources.py --liste                 # catalogue, sans rien télécharger
    python tools/fetch_geo_sources.py                         # tous les groupes
    python tools/fetch_geo_sources.py --groupes textes,orbis  # groupes choisis

Chaque fichier passe par src/geodata/collecte.py : reprise après interruption, nouvelles tentatives, validation du
format, SHA-256, journal Data/metadata/download_log.csv, détection des doublons ; un fichier présent et valide n'est
jamais retéléchargé. Les sources rejetées (SRTM, GeoNames, HydroLAKES, CHELSA, ERA5 via le CDS…) et les raisons du
rejet sont dans Data/metadata/sources.csv.

| Groupe | Source (licence vérifiée le 2026-12-19) | Pourquoi |
|---|---|---|
| worldclim | WorldClim 2.1, 10′, prec/tmin/tmax 1970–2000 (usage académique ; redistribution interdite) | climat moderne à ≈ 18 km |
| hydrorivers | HydroRIVERS v1.0, régions eu et as (libre, attribution) + documentation technique | débit, ordre de Strahler |
| copernicus | Copernicus DEM GLO-90, échantillon stratifié de 12 dalles 1°×1° (licence libre mondiale) | contrôle de GMTED2010 |
| itinere | Itiner-e, version statique 2024 (CC BY 4.0) | certitude des routes romaines (comparaison) |
| orbis | ORBIS v2, tables des nœuds et arêtes (CC BY 3.0) | réseau romain modélisé (comparaison) |
| pleiades_vocab | Pleiades, vocabulaire des périodes (time-periods.ttl, dépôt isawnyu/pleiades.datasets) | bornes des périodes |
| textes | Hérodote (Godley) et Xénophon, Cyropédie (Miller), TEI Perseus (CC BY-SA 4.0), grec et anglais | unités, relais |
| isidore | Isidore de Charax, Étapes parthes, éd. Schoff 1914 (Internet Archive, hors droits) | itinéraire civil oriental |
| power | NASA POWER, climatologie 2001–2025, grille de 2° étendue à toute la zone d'étude (CC BY 4.0) | neige, chaleur |
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import numpy as np  # noqa: E402

from src.geodata import zone  # noqa: E402
from src.geodata.collecte import RAW, Fichier, telecharger  # noqa: E402

WC = "https://geodata.ucdavis.edu/climate/worldclim/2_1/base"
HY = "https://data.hydrosheds.org/file"
ZEN = "https://zenodo.org/records/17122148/files"
GL = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data"
COP = "https://copernicus-dem-90m.s3.amazonaws.com"
IA = "https://archive.org/download/parthianstation00schogoog"
GRAINE_COPERNICUS = 20261219
DALLES_PAR_STRATE = 3

CATALOGUE: dict[str, list[Fichier]] = {
    "worldclim": [Fichier("worldclim_21", f"{WC}/wc2.1_10m_{v}.zip", f"logistics/climate/worldclim/wc2.1_10m_{v}.zip",
                          "zip", membres=tuple(f"wc2.1_10m_{v}_{m:02d}.tif" for m in range(1, 13)))
                  for v in ("prec", "tmin", "tmax")],
    "hydrorivers": [Fichier("hydrorivers", f"{HY}/HydroRIVERS/HydroRIVERS_v10_{r}_shp.zip",
                            f"hydrography/hydrorivers/HydroRIVERS_v10_{r}_shp.zip", "zip",
                            membres=(f"HydroRIVERS_v10_{r}.shp", f"HydroRIVERS_v10_{r}.dbf")) for r in ("eu", "as")]
                   + [Fichier("hydrorivers", f"{HY}/technical-documentation/HydroRIVERS_TechDoc_v10.pdf",
                              "hydrography/hydrorivers/HydroRIVERS_TechDoc_v10.pdf", "pdf")],
    "itinere": [Fichier("itiner_e", f"{ZEN}/itinere_roads.gpkg?download=1", "roads/itiner_e/itinere_roads.gpkg", "gpkg"),
                Fichier("itiner_e", f"{ZEN}/Data%20field%20description.docx?download=1",
                        "roads/itiner_e/Data_field_description.docx", "docx")],
    "orbis": [Fichier("orbis_v2", f"https://stacks.stanford.edu/file/mn425tz9757/orbis_{t}_0514.csv",
                      f"logistics/orbis/orbis_{t}_0514.csv", "csv") for t in ("edges", "nodes")],
    "textes": [Fichier("herodotus_perseus", f"{GL}/tlg0016/tlg001/{n}", f"historical_texts/{n}", "xml")
               for n in ("tlg0016.tlg001.perseus-eng2.xml", "tlg0016.tlg001.perseus-grc2.xml")]
              + [Fichier("xenophon_perseus", f"{GL}/tlg0032/tlg007/{n}", f"historical_texts/{n}", "xml")
                 for n in ("tlg0032.tlg007.perseus-eng2.xml", "tlg0032.tlg007.perseus-grc2.xml")],
    "pleiades_vocab": [Fichier("pleiades_vocabulaires",
                               "https://raw.githubusercontent.com/isawnyu/pleiades.datasets/main/data/rdf/time-periods.ttl",
                               "pleiades/time-periods.ttl", "txt", marqueur="achaemenid-middle-east")],
    "isidore": [Fichier("isidore_schoff_1914", f"{IA}/parthianstation00schogoog_djvu.txt",
                        "historical_texts/isidore_parthian_stations_schoff1914_djvu.txt", "txt", marqueur="schoeni"),
                Fichier("isidore_schoff_1914", f"{IA}/parthianstation00schogoog.pdf",
                        "historical_texts/isidore_parthian_stations_schoff1914.pdf", "pdf"),
                # le scan Google ci-dessus est INCOMPLET (pages des étapes absentes) : exemplaire complet de l'IGNCA
                Fichier("isidore_schoff_1914", "https://archive.org/download/in.gov.ignca.21244/21244_djvu.txt",
                        "historical_texts/isidore_parthian_stations_schoff1914_ignca_djvu.txt", "txt",
                        marqueur="858 Schoeni"),
                Fichier("isidore_schoff_1914", "https://archive.org/download/in.gov.ignca.21244/21244_text.pdf",
                        "historical_texts/isidore_parthian_stations_schoff1914_ignca_text.pdf", "pdf")],
}
LISTE_COPERNICUS = Fichier("copernicus_dem_glo90", f"{COP}/tileList.txt", "dem/copernicus_glo90/tileList.txt", "txt",
                           marqueur="Copernicus_DSM_COG_30_")


def nom_dalle(lat0: int, lon0: int) -> str:
    return (f"Copernicus_DSM_COG_30_{'N' if lat0 >= 0 else 'S'}{abs(lat0):02d}_00_"
            f"{'E' if lon0 >= 0 else 'W'}{abs(lon0):03d}_00_DEM")


def dalles_copernicus(region: str | None = None, par_strate: int = DALLES_PAR_STRATE,
                     graine: int = GRAINE_COPERNICUS) -> list[tuple[int, int, int, float]]:
    """Échantillon stratifié et reproductible de dalles 1°×1° pour contrôler GMTED2010.

    Population : dalles de la zone d'étude dont ≥ 50 % des mailles sont des terres émergées (Natural Earth) et qui
    touchent le polygone AWMC de l'empire d'Alexandre. Strates : quartiles de l'écart type de l'altitude GMTED2010
    (mailles de 2′) dans la dalle. Tirage : DALLES_PAR_STRATE dalles par strate, graine fixe."""
    import geopandas as gpd
    from shapely.geometry import box

    from src.geonet.relief import grille, masques
    e = zone.EMPRISE
    g, m = grille(*e, 4), masques(e, 4)
    z, terre, k = g["z"], m["terre"], round(1 / g["pas"])
    emp = gpd.read_file(ROOT / "Data/raw/awmc/Cultural-Data__political_shading__alexanders_empire__alexanders_empire"
                                ".geojson").union_all()
    pop = []
    for i, lat0 in enumerate(range(int(e[3]) - 1, int(e[2]) - 1, -1)):
        for j, lon0 in enumerate(range(int(e[0]), int(e[1]))):
            bloc, t = z[i * k:(i + 1) * k, j * k:(j + 1) * k], terre[i * k:(i + 1) * k, j * k:(j + 1) * k]
            if region is not None and zone.region(lon0 + 0.5) != region:
                continue
            if t.mean() >= 0.5 and emp.intersects(box(lon0, lat0, lon0 + 1, lat0 + 1)):
                pop.append((lat0, lon0, float(np.std(bloc[t]))))
    ecarts = np.array([p[2] for p in pop])
    q = np.quantile(ecarts, [0.25, 0.5, 0.75])
    strate = np.searchsorted(q, ecarts, side="right")
    rng = np.random.default_rng(graine)
    choix = []
    for s in range(4):
        idx = np.flatnonzero(strate == s)
        for t in sorted(rng.choice(idx, size=par_strate, replace=False)):
            choix.append((pop[t][0], pop[t][1], s + 1, pop[t][2]))
    return choix


def points_power(pas: float = 2.0) -> list[tuple[float, float]]:
    """Points de la grille POWER (pas de 2°, alignée sur la grille du pilote) dont la maille de 2° contient des terres
    émergées et touche le polygone de l'empire élargi de 1°."""
    import geopandas as gpd
    from shapely.geometry import box
    e = zone.EMPRISE
    terre = gpd.read_file(f"zip://{ROOT / 'Data/raw/natural_earth/ne_10m_land.zip'}").clip(box(*e[::2], *e[1::2]))
    terre = terre.union_all()
    emp = gpd.read_file(ROOT / "Data/raw/awmc/Cultural-Data__political_shading__alexanders_empire__alexanders_empire"
                                ".geojson").union_all().buffer(1.0)
    pts = []
    for lat in np.arange(e[2], e[3] + 1e-9, pas):
        for lon in np.arange(e[0] + 1, e[1] + 1e-9, pas):          # longitudes paires (20, 22, …), comme le pilote
            c = box(lon - pas / 2, lat - pas / 2, lon + pas / 2, lat + pas / 2)
            if c.intersects(terre) and c.intersects(emp):
                pts.append((round(float(lat), 3), round(float(lon), 3)))
    return pts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--groupes",
                    default="pleiades_vocab,textes,isidore,orbis,itinere,worldclim,hydrorivers,copernicus,"
                            "copernicus_centre,power")
    ap.add_argument("--liste", action="store_true", help="afficher le catalogue sans télécharger")
    a = ap.parse_args()
    groupes = [x.strip() for x in a.groupes.split(",") if x.strip()]
    bilan: dict[str, int] = {}
    for gname in groupes:
        if gname in ("copernicus", "copernicus_centre"):
            fichiers = []
            if not a.liste:
                st = telecharger(LISTE_COPERNICUS)
                bilan[st] = bilan.get(st, 0) + 1
            existantes = set((RAW / LISTE_COPERNICUS.chemin).read_text(encoding="utf-8").split()) \
                if (RAW / LISTE_COPERNICUS.chemin).exists() else None
            # contrôle ciblé du centre (ajouté le 2026-12-19, règle fixée avant tout résultat) : aucune dalle du
            # premier tirage n'y tombait ; une dalle par quartile de relief des dalles du centre, graine 20261220
            tirage = dalles_copernicus() if gname == "copernicus" else dalles_copernicus("centre", 1, GRAINE_COPERNICUS + 1)
            for lat0, lon0, s, ec in tirage:
                n = nom_dalle(lat0, lon0)
                if existantes is not None and n not in existantes:
                    print(f"  dalle absente du catalogue Copernicus (mer ?) : {n}")
                    continue
                fichiers.append(Fichier("copernicus_dem_glo90", f"{COP}/{n}/{n}.tif",
                                        f"dem/copernicus_glo90/{n}.tif", "tif"))
                print(f"  strate {s} (écart type GMTED {ec:6.0f} m) : {n}")
        elif gname == "power":
            from fetch_climat_grille import RAW as RAWP
            from fetch_climat_grille import telecharger_point
            pts = points_power()
            nouveaux = [p for p in pts if not (RAWP / f"power_clim_{p[0]:+06.1f}_{p[1]:+06.1f}.json").exists()]
            print(f"[power] {len(pts)} points dans la zone, {len(nouveaux)} à télécharger")
            if not a.liste:
                ok = sum(telecharger_point(lat, lon) for lat, lon in nouveaux)
                bilan["power ok"] = bilan.get("power ok", 0) + ok
                bilan["power échecs"] = bilan.get("power échecs", 0) + len(nouveaux) - ok
            continue
        else:
            fichiers = CATALOGUE[gname]
        for f in fichiers:
            if a.liste:
                print(f"[{gname}] {f.source_id:22s} {f.chemin}")
                continue
            st = telecharger(f)
            bilan[st] = bilan.get(st, 0) + 1
            print(f"[{gname}] {st:28s} {f.chemin}")
    if not a.liste:
        print("Bilan :", bilan)
    return 1 if any(k in bilan for k in ("Échec", "Invalide (quarantaine)")) or bilan.get("power échecs") else 0


if __name__ == "__main__":
    raise SystemExit(main())
