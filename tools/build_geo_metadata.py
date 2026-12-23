"""Métadonnées de l'extension géographique (Data/metadata/), régénérables et sans perte.

    python tools/build_geo_metadata.py --etape sources     # avant tools/prepare_geo_data.py
    python tools/build_geo_metadata.py                     # après : toutes les étapes

- chaque fichier existant est d'abord archivé une fois (Data/metadata/archive/*_avant_extension_geo_20261219.*) ;
- sources.csv : lignes du notebook 01 conservées ; nouvelles colonnes ; sources de l'extension ajoutées ou mises à
  jour (src/geodata/catalogue_sources.py) ; sources déjà collectées mais jamais inventoriées ajoutées (audit) ;
- data_inventory.csv : une ligne par source, calculée à partir du journal et des fichiers présents ;
- licenses.md, data_dictionary.md, data_quality_report.md : section « Extension géographique » encadrée par des
  marqueurs, remplacée à chaque exécution (le reste du fichier n'est pas modifié) ;
- geographical_data_availability.csv, uncertainty_register.csv : créés ;
- results/geo/chiffres_donnees_geo.json : chiffres calculés, utilisés par le notebook 16 et le rapport de faisabilité.
Relancer le notebook 01 réécrit sources.csv à partir de sa propre liste : relancer ensuite ce script.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.geodata import zone as Z  # noqa: E402
from src.geodata.catalogue_sources import LOT, MISES_A_JOUR, SOURCES_GEO  # noqa: E402

META = ROOT / "Data" / "metadata"
GEO = ROOT / "Data" / "processed" / "geo"
RES = ROOT / "results" / "geo"
SUFFIXE = "avant_extension_geo_20261219"
OKS = ("Téléchargé et validé", "Déjà disponible localement")
DEBUT, FIN = "<!-- extension-geo:debut -->", "<!-- extension-geo:fin -->"

# Sources collectées lors de missions antérieures (journalisées) mais absentes de sources.csv (constat d'audit).
AUDIT = {
    "nasa_power": ("NASA POWER — climatologie aux points des étapes", "NASA Langley Research Center",
                   "https://power.larc.nasa.gov/", "climat moderne aux étapes (logistique)", "logistics/climate"),
    "open_meteo_era5": ("ERA5 (réanalyse ECMWF) via l'API d'archives Open-Meteo", "Open-Meteo / ECMWF",
                        "https://open-meteo.com/", "contrôle croisé du climat (15 points)", "logistics/climate"),
    "open_meteo_elevation": ("Altitudes Open-Meteo (Copernicus GLO-90)", "Open-Meteo", "https://open-meteo.com/",
                             "altitude des étapes", "logistics/terrain"),
    "curtius_latin": ("Quinte-Curce, Historiae (latin), LacusCurtius", "Univ. de Chicago (B. Thayer)",
                      "https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Curtius/", "récit d'Alexandre",
                      "historical_texts"),
    "strabo_thayer": ("Strabon, Géographie (trad. H. L. Jones), LacusCurtius", "Univ. de Chicago (B. Thayer)",
                      "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/", "distances (Ératosthène)",
                      "historical_texts"),
    "pliny_perseus": ("Pline l'Ancien, Histoire naturelle VI (trad. Bostock et Riley), Perseus", "Perseus (Tufts)",
                      "https://www.perseus.tufts.edu/", "distances des bématistes", "historical_texts"),
    "thucydides_perseus": ("Thucydide 4.16, Perseus", "Perseus (Tufts)", "https://www.perseus.tufts.edu/", "rations",
                           "historical_texts"),
    "polybius_thayer": ("Polybe, livre VI (trad. Paton), LacusCurtius", "Univ. de Chicago (B. Thayer)",
                        "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Polybius/", "rations", "historical_texts"),
    "justin_tertullian": ("Justin, Abrégé de Trogue Pompée XI–XX (trad. Watson)", "tertullian.org",
                          "https://www.tertullian.org/fathers/", "récit d'Alexandre", "historical_texts"),
    "smith_dictionary": ("Smith, Dictionary of Greek and Roman Antiquities (1890), Perseus", "Perseus (Tufts)",
                         "https://www.perseus.tufts.edu/", "métrologie (pied, stade, chénice)", "logistics/metrology"),
    "who_water_2020": ("OMS, Domestic water quantity, service level and health (2e éd., 2020)", "OMS",
                       "https://www.who.int/", "besoins en eau", "logistics/needs"),
    "omafra_water_2023": ("OMAFRA, Water requirements of livestock (2023)", "Gouvernement de l'Ontario",
                          "https://www.ontario.ca/", "eau des animaux", "logistics/needs"),
    "fao_energy_2004": ("FAO/OMS/UNU, Human energy requirements (2004)", "FAO", "https://www.fao.org/",
                        "besoins énergétiques", "logistics/needs"),
    "usda_ah697": ("USDA, Agricultural Handbook 697 (1992)", "USDA ERS (copie AgEcon Search)",
                   "https://ageconsearch.umn.edu/", "masse volumique des grains", "logistics/needs"),
    "fdc_wheat": ("USDA FoodData Central — blé", "USDA", "https://fdc.nal.usda.gov/", "énergie des grains",
                  "logistics/needs"),
    "fdc_barley": ("USDA FoodData Central — orge", "USDA", "https://fdc.nal.usda.gov/", "énergie des grains",
                   "logistics/needs"),
}


def archiver(p: Path) -> None:
    if p.exists():
        cible = META / "archive" / f"{p.stem}_{SUFFIXE}{p.suffix}"
        if not cible.exists():
            shutil.copy2(p, cible)


def journal() -> pd.DataFrame:
    return pd.read_csv(META / "download_log.csv")


def fichiers_source(log: pd.DataFrame, sid: str) -> pd.DataFrame:
    g = log[(log.source_id == sid) & log.status.isin(OKS)].drop_duplicates("local_path", keep="last")
    return g[[(ROOT / p.replace("\\", "/")).exists() for p in g.local_path]]


# ------------------------------------------------------------------------------------------------- sources.csv
def etape_sources() -> pd.DataFrame:
    p = META / "sources.csv"
    archiver(p)
    src = pd.read_csv(p, dtype=str).fillna("")
    for c in ("reference_bibliographique", "taille", "methode_acquisition", "decision", "date_verification", "lot"):
        if c not in src:
            src[c] = ""
    src.loc[src.lot == "", "lot"] = "notebook 01 (2026-12-10)"
    nouvelles = {r["source_id"]: r for r in SOURCES_GEO}
    for sid, maj in MISES_A_JOUR.items():
        if maj and sid in set(src.source_id):
            for k, v in maj.items():
                src.loc[src.source_id == sid, k] = v
            src.loc[src.source_id == sid, "date_verification"] = "2026-12-19"
    src = src[~src.source_id.isin(nouvelles)]
    lignes = [pd.DataFrame(list(nouvelles.values()))]
    log = journal()
    for sid, (nom, inst, url, rel, sub) in AUDIT.items():
        if sid in set(src.source_id) or sid in nouvelles:
            continue
        g = log[log.source_id == sid]
        lignes.append(pd.DataFrame([dict(
            source_id=sid, name=nom, institution=inst, official_url=url, download_url=g.url.iloc[0] if len(g) else "",
            license="à vérifier", format="", geo_coverage="", time_coverage="", variables="", relevance=rel,
            limits="", confidence="", role="data", expected_status="", subdir=sub, licence_verifiee="à vérifier",
            reference_bibliographique="", taille="", methode_acquisition="téléchargement journalisé (mission antérieure)",
            decision="Intégré lors d'une mission antérieure (inventaire complété par l'audit du 2026-12-19)",
            date_verification="2026-12-19", lot="audit 2026-12-19 (collecte antérieure non inventoriée)")]))
    src = pd.concat([src, *lignes], ignore_index=True).fillna("")
    src.to_csv(p, index=False)
    return src


# ------------------------------------------------------------------------------------------------- inventaire
def etape_inventaire(src: pd.DataFrame) -> pd.DataFrame:
    p = META / "data_inventory.csv"
    archiver(p)
    inv = pd.read_csv(p, dtype=str).fillna("")
    log = journal()
    garder = inv[~inv.source_id.isin(set(src.source_id[src.lot != "notebook 01 (2026-12-10)"]))]
    lignes = []
    for s in src[src.lot != "notebook 01 (2026-12-10)"].itertuples():
        f = fichiers_source(log, s.source_id)
        g = log[log.source_id == s.source_id]
        if len(f):
            statut = "Téléchargé et validé" if (f.status == "Téléchargé et validé").any() else OKS[1]
        elif len(g):
            statut = sorted(set(g.status))[0]
        else:
            statut = s.expected_status or ("Non tenté" if s.role == "data" else "Source utile uniquement pour la "
                                           "méthodologie")
        taille = int(sum((ROOT / x.replace("\\", "/")).stat().st_size for x in f.local_path)) if len(f) else 0
        lignes.append(dict(source_id=s.source_id, dataset=s.name, institution=s.institution,
                           url_officielle=s.official_url, url_telechargement=s.download_url,
                           date_consultation="2026-12-19", date_telechargement=f.timestamp.max()[:10] if len(f) else "",
                           version="voir le fichier ou la notice", licence=s.license, licence_verifiee=s.licence_verifiee,
                           format=s.format, taille_octets=taille, n_observations="", couverture_geo=s.geo_coverage,
                           couverture_temp=s.time_coverage, variables=s.variables, pertinence=s.relevance,
                           limites=s.limits, confiance=s.confidence,
                           chemin_local=f"Data/raw/{s.subdir}" if len(f) else "",
                           sha256=f.sha256.iloc[0] if len(f) == 1 else ("plusieurs (download_log.csv)" if len(f) else ""),
                           n_fichiers=len(f), statut=statut))
    inv = pd.concat([garder, pd.DataFrame(lignes)], ignore_index=True)
    inv.to_csv(p, index=False)
    return inv


# ------------------------------------------------------------------------------------------------- sections Markdown
def remplacer_section(p: Path, contenu: str) -> None:
    archiver(p)
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    bloc = f"{DEBUT}\n{contenu.strip()}\n{FIN}\n"
    if DEBUT in t and FIN in t:
        t = t[: t.index(DEBUT)] + bloc + t[t.index(FIN) + len(FIN) + 1:]
    else:
        t = t.rstrip() + "\n\n" + bloc
    p.write_text(t, encoding="utf-8")


def etape_licences(src: pd.DataFrame) -> None:
    geo = src[src.lot.str.startswith(("extension", "audit")) | src.source_id.isin(["pleiades", "awmc"])]
    lignes = ["## Extension géographique et audit (2026-12-19)", "",
              "Licences lues sur les pages officielles le 2026-12-19 quand « Vérifiée » l'indique ; les autres restent "
              "à vérifier avant toute diffusion.", "",
              "| Source | Licence (citation de la page officielle quand vérifiée) | Vérifiée | URL |", "|---|---|---|---|"]
    for s in geo.itertuples():
        lignes.append(f"| {s.name} | {s.license} | {s.licence_verifiee} | {s.official_url} |")
    lignes += ["", "### Contraintes de diffusion qui en découlent", "",
               "- **WorldClim 2.1** : usage académique autorisé, redistribution interdite sans permission. Les archives "
               "brutes et les valeurs échantillonnées (`Data/processed/geo/climat_worldclim_points.parquet`) sont exclues "
               "du dépôt Git ; seules des cartes et statistiques agrégées sont publiées.",
               "- **AWMC (ODbL 1.0)** : une base dérivée diffusée publiquement (couche `awmc_barrington` de "
               "`routes_antiques.gpkg`) doit l'être sous ODbL, avec attribution.",
               "- **Copernicus DEM** : toute donnée dérivée porte la mention « produced using Copernicus WorldDEM-90 © DLR "
               "e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European "
               "Union and ESA; all rights reserved ».",
               "- **Pleiades (CC BY 3.0), ORBIS (CC BY 3.0), Itiner-e (CC BY 4.0), NASA POWER** : attribution.",
               "- **HydroRIVERS** : accord de licence HydroSHEDS (usage libre, attribution : Lehner et Grill 2013).",
               "- **Textes Perseus (canonical-greekLit)** : CC BY-SA 4.0 annoncée par le dépôt, à confirmer ; les "
               "traductions de Godley (1920) et Miller (1914) sont anciennes.",
               "- **Isidore de Charax, éd. Schoff (1914)** : publication de 1914, marquée « NOT_IN_COPYRIGHT » par "
               "Internet Archive pour l'exemplaire Google ; le statut de l'exemplaire IGNCA n'est pas indiqué."]
    remplacer_section(META / "licenses.md", "\n".join(lignes))


# ------------------------------------------------------------------------------------------------- chiffres
def chiffres() -> dict:
    import geopandas as gpd
    K: dict = {}
    L = gpd.read_file(GEO / "lieux_pleiades_zone.gpkg", layer="lieux")
    K["lieux_zone"] = len(L)
    pl = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", usecols=["id", "locationPrecision"])
    K["pleiades_total"] = len(pl)
    K["pleiades_non_localises_total"] = int((pl.locationPrecision == "unlocated").sum())
    K["lieux_approximatifs_par_region_pct"] = {r: round(100 * float(g.precision.isin(["rough", "related"]).mean()), 1)
                                               for r, g in L.groupby("region")}
    K["lieux_par_region"] = L.region.value_counts().to_dict()
    K["lieux_precision"] = L.precision.value_counts(dropna=False).to_dict()
    K["lieux_compat"] = L.compat_alexandre.value_counts().to_dict()
    Lc = L[(L.compat_alexandre == "compatible") & (L.precision == "precise")]
    K["lieux_compat_precis_par_region"] = Lc.region.value_counts().to_dict()
    from src.geonet.reseau import TYPES_HABITAT                   # mêmes types que les nœuds du réseau du pilote
    hab = Lc[Lc.types.fillna("").map(lambda x: bool(set(x.split(",")) & set(TYPES_HABITAT)))]
    K["types_noeuds"] = list(TYPES_HABITAT)
    K["lieux_habitat_compat_precis_par_region"] = hab.region.value_counts().to_dict()
    t = L.types.fillna("")
    K["points_eau_attestes_par_region"] = L[t.str.contains("spring|well|oasis") & (L.compat_alexandre == "compatible")
                                            ].region.value_counts().to_dict()
    K["stations_par_region"] = L[t.str.contains("station") & (L.compat_alexandre == "compatible")
                                 ].region.value_counts().to_dict()
    R = gpd.read_file(GEO / "routes_antiques.gpkg", layer="awmc_barrington")
    K["routes_awmc_km"] = round(float(R.km.sum()), 1)
    K["routes_awmc_km_par_region_compat"] = {f"{a}|{b}": round(float(v), 1) for (a, b), v in
                                             R.groupby(["region", "compat_alexandre"]).km.sum().items()}
    K["routes_awmc_km_par_region"] = {k: round(float(v), 1) for k, v in R.groupby("region").km.sum().items()}
    tc = R.trace_connu.map(lambda v: str(v).strip().lower() in ("true", "1", "1.0"))   # booléen relu en 0/1
    K["routes_awmc_trace_connu_pct"] = round(100 * float(tc.eq(True).mean()), 1)
    K["routes_awmc_trace_connu_km_pct"] = round(100 * float(R.km[tc.eq(True)].sum() / R.km.sum()), 1)
    K["routes_awmc_geom_invalides"] = int((~R.geometrie_valide.astype(bool)).sum())
    try:
        I = gpd.read_file(GEO / "routes_antiques.gpkg", layer="itinere")
        K["itinere_km_par_region"] = {k: round(float(v), 1) for k, v in I.groupby("region").km.sum().items()}
        K["itinere_troncons"] = len(I)
    except Exception:  # noqa: BLE001
        K["itinere_km_par_region"] = None
    A = gpd.read_file(GEO / "routes_antiques.gpkg", layer="orbis_aretes")
    rd = A[A["type"] == "road"]                # A.type serait le type de géométrie (GeoPandas)
    K["orbis_aretes_zone"] = len(A)
    prov = json.loads((GEO / "provenance.json").read_text(encoding="utf-8"))
    K["orbis_noeuds_sans_coordonnees"] = prov["sorties"].get("orbis_noeuds_sans_coordonnees")
    K["orbis_lon_max"] = round(float(gpd.read_file(GEO / "routes_antiques.gpkg", layer="orbis_noeuds").lon.max()), 2)
    K["orbis_km_par_jour_route"] = round(float((rd.km / rd.days).median()), 2) if len(rd) else None
    K["orbis_sinuosite_route_mediane"] = round(float(rd.sinuosite.median()), 3) if len(rd) else None
    M = pd.read_csv(GEO / "mnt_gmted_vs_copernicus.csv")
    if len(M):
        K["mnt_dalles"] = len(M)
        K["mnt_biais_median_m"] = round(float(M.biais_m.median()), 1) + 0.0          # évite « -0.0 »
        K["mnt_rmse_median_m"] = round(float(M.rmse_m.median()), 1)
        K["mnt_rmse_max_m"] = round(float(M.rmse_m.max()), 1)
        K["mnt_corr_min"] = round(float(M.correlation.min()), 4)
        K["mnt_sommet_sous_estime_median_m"] = round(float((M.alt_max_copernicus_3s - M.alt_max_gmted_30s).median()), 0)
    P = pd.read_parquet(GEO / "climat_power_grille.parquet")
    K["power_points"] = int(P[["lat", "lon"]].drop_duplicates().shape[0])
    K["power_manquants_pct"] = round(100 * float(P.valeur.isna().mean()), 2)
    K["power_manquants_par_variable_pct"] = {k: round(100 * float(v), 2) for k, v in
                                             P.groupby("variable").valeur.apply(lambda s: s.isna().mean()).items()}
    wc = GEO / "climat_worldclim_points.parquet"
    if wc.exists():
        W = pd.read_parquet(wc)
        K["worldclim_manquants_pct"] = round(100 * float(W.valeur.isna().mean()), 2)
        a = P[P.variable == "T2M"].set_index(["lat", "lon", "mois"]).valeur
        tmin = W[W.variable == "tmin"].set_index(["lat", "lon", "mois"]).valeur
        tmax = W[W.variable == "tmax"].set_index(["lat", "lon", "mois"]).valeur
        b = ((tmin + tmax) / 2).rename("wc")
        d = pd.concat([a.rename("power"), b], axis=1).dropna()
        K["t2m_power_vs_worldclim"] = dict(n=len(d), biais=round(float((d.power - d.wc).mean()), 2),
                                           correlation=round(float(d.power.corr(d.wc)), 3))
        pp = P[P.variable == "PRECTOTCORR"].set_index(["lat", "lon", "mois"]).valeur * 30.4
        wp = W[W.variable == "prec"].set_index(["lat", "lon", "mois"]).valeur
        e = pd.concat([pp.rename("power"), wp.rename("wc")], axis=1).dropna()
        K["prec_power_vs_worldclim"] = dict(n=len(e), biais_mm_mois=round(float((e.power - e.wc).mean()), 1),
                                            correlation=round(float(e.power.corr(e.wc)), 3))
    O = pd.read_csv(GEO / "observations_antiques.csv")
    K["observations"] = len(O)
    K["observations_verifiees"] = int(O.extrait_verifie.sum())
    hr = GEO / "hydrographie_hydrorivers.gpkg"
    if hr.exists():
        H = gpd.read_file(hr)
        K["hydro_troncons"] = len(H)
        K["hydro_km_par_region"] = {k: round(float(v), 0) for k, v in H.groupby("region").LENGTH_KM.sum().items()}
    ctl = json.loads((GEO / "neo4j" / "controle_integrite.json").read_text(encoding="utf-8"))
    K["neo4j_erreurs"] = len(ctl["erreurs"])
    K["neo4j_lieux_nouveaux"] = ctl["lieux_nouveaux"]
    K["neo4j_lieux_deja"] = ctl["lieux_deja_dans_le_graphe"]
    log = journal()
    for cle, debut, fin in (("journal_2026_12_18", "2026-12-18", "2026-12-19"), ("collecte_2026_12_19", "2026-12-19",
                                                                                   "2026-12-20")):
        g = log[(log.status == "Téléchargé et validé") & (log.timestamp >= debut) & (log.timestamp < fin)]
        g = g.drop_duplicates("local_path")
        K[f"fichiers_bruts_{cle}"] = int(len(g))
        K[f"octets_{cle}"] = int(g.size_bytes.astype(float).sum())
        K[f"sources_{cle}"] = g.source_id.value_counts().to_dict()
    return K


def ecrire_chiffres() -> dict:
    K = chiffres()
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "chiffres_donnees_geo.json").write_text(json.dumps(K, indent=1, ensure_ascii=False, default=float),
                                                   encoding="utf-8")
    return K


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--etape", default="tout", choices=["sources", "tout"])
    a = ap.parse_args()
    src = etape_sources()
    print(f"sources.csv : {len(src)} sources ({(src.lot == LOT).sum()} de l'extension)")
    if a.etape == "sources":
        return 0
    inv = etape_inventaire(src)
    print(f"data_inventory.csv : {len(inv)} lignes")
    etape_licences(src)
    K = ecrire_chiffres()
    from geo_documents import ecrire_documents  # noqa: E402  (dictionnaire, qualité, matrices, registre)
    ecrire_documents(K, src)
    print(json.dumps(K, indent=1, ensure_ascii=False, default=float)[:3000])
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    raise SystemExit(main())
