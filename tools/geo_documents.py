"""Documents de l'extension géographique générés à partir des données (appelé par tools/build_geo_metadata.py).

- data_dictionary.md        : section « Extension géographique » (colonnes, types, valeurs manquantes, définitions) ;
- data_quality_report.md    : section « Extension géographique » (mesures de qualité calculées) ;
- geographical_data_availability.csv : matrice de disponibilité par variable ;
- uncertainty_register.csv  : registre des incertitudes (statut 1–7, type, quantification, traitement).
Tous les nombres viennent de results/geo/chiffres_donnees_geo.json (calculé) ; aucune borne n'est inventée.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from build_geo_metadata import GEO, META, remplacer_section

DEFINITIONS = {
    "place_id": "identifiant Pleiades « pleiades:<id> » (même clé que le graphe Neo4j existant)",
    "precision": "précision de localisation Pleiades (precise, rough, related, unlocated)",
    "periodes": "clés de période Pleiades ou périodes Barrington décodées",
    "compat_alexandre": "compatibilité chronologique de l'attestation avec 334–323 av. J.-C.",
    "periodes_compatibles": "périodes de l'attestation qui chevauchent 334–323 av. J.-C.",
    "region": "région d'analyse (convention : ouest < 40° E ≤ centre < 55° E ≤ est)",
    "statut": "statut d'incertitude (1 attestée … 7 inconnue, voir uncertainty_register.csv)",
    "code_periode": "code de période du Barrington Atlas (A archaïque, C classique, H hellénistique, R romaine, "
                    "L tardive ; « ? » : incertain)",
    "trace_connu": "tracé connu (Known_or_assumed = 1) ou supposé (0) selon l'AWMC",
    "majeure": "route majeure (Major_or_Minor = 1) selon l'AWMC",
    "km": "longueur géodésique (WGS 84) en km",
    "certitude": "certitude du tracé selon Itiner-e (Certain, Conjectured, Hypothetical)",
    "km_par_jour": "vitesse implicite d'une arête ORBIS (km / jours)",
    "sinuosite": "longueur ORBIS / distance orthodromique entre les nœuds",
    "DIS_AV_CMS": "débit moyen modélisé (m³/s, HydroRIVERS, 1971–2000)",
    "ORD_STRA": "ordre de Strahler du tronçon (HydroRIVERS)",
    "valeur": "valeur de la normale mensuelle (unité dans la colonne unite)",
    "variable": "T2M température moyenne à 2 m ; PRECTOTCORR précipitations ; PRECSNOLAND neige (POWER) ; prec, tmin, "
                "tmax (WorldClim)",
    "n_mailles_terre": "nombre de mailles WorldClim (10′) moyennées dans la maille POWER",
    "biais_m": "moyenne de (GMTED2010 − Copernicus agrégé à 30″), m",
    "rmse_m": "écart quadratique moyen GMTED2010 – Copernicus (30″), m",
    "extrait_verifie": "l'extrait cité figure mot pour mot dans la traduction téléchargée",
    "extrait_grc_verifie": "l'extrait grec figure dans le texte grec téléchargé",
    "relation": "datation de la source par rapport à Alexandre (antérieure, contemporaine, postérieure)",
    "usage": "usage autorisé de l'observation (calibration, validation, contexte)",
}


def _profil(df: pd.DataFrame, titre: str) -> list[str]:
    out = [f"### {titre}", "", f"{len(df)} lignes.", "", "| Colonne | Type | Manquants | Exemple | Définition |",
           "|---|---|---|---|---|"]
    for c in df.columns:
        if c == "geometry":
            out.append(f"| geometry | {df.geom_type.mode().iloc[0] if len(df) else ''} | "
                       f"{df.geometry.isna().mean():.1%} | — | géométrie WGS 84 (EPSG:4326) |")
            continue
        s = df[c]
        ex = str(s.dropna().iloc[0])[:40].replace("|", "/") if s.notna().any() else ""
        out.append(f"| {c} | {s.dtype} | {s.isna().mean():.1%} | {ex} | {DEFINITIONS.get(c, '')} |")
    return out + [""]


def dictionnaire() -> None:
    import geopandas as gpd
    L = ["## Extension géographique (Data/processed/geo/, générée le 2026-12-19)", "",
         "Système de coordonnées : WGS 84 (EPSG:4326). Provenance : `Data/processed/geo/provenance.json`. Les colonnes "
         "d'origine conservées sans renommage gardent la définition de leur source (documentation technique).", ""]
    L += _profil(gpd.read_file(GEO / "lieux_pleiades_zone.gpkg"), "lieux_pleiades_zone.gpkg (couche lieux)")
    for c in ("awmc_barrington", "itinere", "orbis_aretes", "orbis_noeuds"):
        try:
            L += _profil(gpd.read_file(GEO / "routes_antiques.gpkg", layer=c), f"routes_antiques.gpkg (couche {c})")
        except Exception:  # noqa: BLE001
            pass
    if (GEO / "hydrographie_hydrorivers.gpkg").exists():
        L += _profil(gpd.read_file(GEO / "hydrographie_hydrorivers.gpkg"), "hydrographie_hydrorivers.gpkg")
    L += _profil(pd.read_parquet(GEO / "climat_power_grille.parquet"), "climat_power_grille.parquet")
    if (GEO / "climat_worldclim_points.parquet").exists():
        L += _profil(pd.read_parquet(GEO / "climat_worldclim_points.parquet"),
                     "climat_worldclim_points.parquet (non redistribuable)")
    L += _profil(pd.read_csv(GEO / "mnt_gmted_vs_copernicus.csv"), "mnt_gmted_vs_copernicus.csv")
    L += _profil(pd.read_csv(GEO / "observations_antiques.csv").drop(columns=["passage_original", "traduction"]),
                 "observations_antiques.csv (hors colonnes de texte passage_original et traduction)")
    L += ["### relief_gmted2010_1min.tif", "",
          "GeoTIFF float32, mailles de 1′ (moyenne 2 × 2 des cellules GMTED2010 de 30″), EPSG:4326, nodata −32768, "
          "lignes du nord au sud ; altitude en mètres.", ""]
    remplacer_section(META / "data_dictionary.md", "\n".join(L))


def qualite(K: dict) -> None:
    def kv(d):
        return " ; ".join(f"{k} : {v}" for k, v in (d or {}).items())
    L = ["## Extension géographique (2026-12-19)", "",
         "Mesures calculées par `tools/build_geo_metadata.py` (détail : `results/geo/chiffres_donnees_geo.json`).", "",
         "| Contrôle | Résultat |", "|---|---|",
         f"| Lieux Pleiades de la zone | {K['lieux_zone']} ; par région : {kv(K['lieux_par_region'])} |",
         f"| Précision de localisation | {kv(K['lieux_precision'])} |",
         f"| Compatibilité chronologique (334–323) | {kv(K['lieux_compat'])} |",
         f"| Lieux compatibles et précis par région | {kv(K['lieux_compat_precis_par_region'])} |",
         f"| Routes AWMC (km) par région | {kv(K['routes_awmc_km_par_region'])} |",
         f"| Routes AWMC (km) par région et compatibilité | {kv(K['routes_awmc_km_par_region_compat'])} |",
         f"| Routes AWMC : tracé connu | {K['routes_awmc_trace_connu_pct']} % des tronçons |",
         f"| Routes AWMC : géométries invalides | {K['routes_awmc_geom_invalides']} |",
         f"| Itiner-e (km) par région | {kv(K.get('itinere_km_par_region'))} |",
         f"| ORBIS : arêtes touchant la zone ; vitesse routière médiane ; sinuosité médiane | {K['orbis_aretes_zone']} ; "
         f"{K['orbis_km_par_jour_route']} km/j ; {K['orbis_sinuosite_route_mediane']} |",
         f"| ORBIS : nœuds sans coordonnées (arêtes exclues) ; longitude maximale | "
         f"{K.get('orbis_noeuds_sans_coordonnees')} ; {K.get('orbis_lon_max')}° E |",
         f"| MNT : dalles de contrôle ; biais médian ; RMSE médiane (max) ; corrélation minimale | {K.get('mnt_dalles')} ; "
         f"{K.get('mnt_biais_median_m')} m ; {K.get('mnt_rmse_median_m')} m ({K.get('mnt_rmse_max_m')} m) ; "
         f"{K.get('mnt_corr_min')} |",
         f"| MNT : sommet de dalle sous-estimé par GMTED 30″ (médiane) | {K.get('mnt_sommet_sous_estime_median_m')} m |",
         f"| Climat POWER : points ; valeurs manquantes | {K['power_points']} ; {K['power_manquants_pct']} % "
         f"({kv(K['power_manquants_par_variable_pct'])}) |",
         f"| Climat WorldClim : valeurs manquantes aux points POWER | {K.get('worldclim_manquants_pct')} % |",
         f"| Température POWER (2001–2025) − WorldClim (1970–2000) | {kv(K.get('t2m_power_vs_worldclim'))} |",
         f"| Précipitations POWER − WorldClim (mm/mois) | {kv(K.get('prec_power_vs_worldclim'))} |",
         f"| HydroRIVERS (≥ 1 m³/s) : tronçons ; km par région | {K.get('hydro_troncons')} ; "
         f"{kv(K.get('hydro_km_par_region'))} |",
         f"| Observations antiques : extraits vérifiés | {K['observations_verifiees']} / {K['observations']} |",
         f"| Préparation Neo4j : erreurs d'intégrité ; lieux nouveaux / déjà dans le graphe | {K['neo4j_erreurs']} ; "
         f"{K['neo4j_lieux_nouveaux']} / {K['neo4j_lieux_deja']} |", "",
         "### Limites", "",
         "- Les routes AWMC superposent plusieurs périodes : seul le code de période les date ; la majorité n'en a pas.",
         f"- Aucune route numérisée (AWMC, Itiner-e) à l'est de 55° E ; entre 40 et 55° E, "
         f"{K['routes_awmc_km_par_region'].get('centre', 0):.0f} km (AWMC, sans période) contre "
         f"{K['routes_awmc_km_par_region'].get('ouest', 0):.0f} km à l'ouest.",
         "- Neige POWER : valeur absente (−999) aux points dont la maille MERRA-2 est maritime ; WorldClim : aucune "
         "maille de terre dans la fenêtre de certains points côtiers.",
         "- ORBIS : 55 nœuds sans coordonnées dans la table source (arêtes correspondantes exclues).",
         "- Contrôle du MNT : 16 dalles dont 4 ciblées au centre. Les maxima locaux restent lissés.",
         "- GMTED2010 (moyenne 30″) lisse les crêtes : les cols sont sous-estimés ; Copernicus est un modèle de surface.",
         "- Climat moderne (POWER 2001–2025, WorldClim 1970–2000) : approximation déclarée du climat antique.",
         "- HydroRIVERS : hydrographie moderne et débits modélisés ; la proximité d'un fleuve ne garantit pas l'eau "
         "potable ni l'accès.",
         "- Isidore de Charax : OCR imparfait ; seuls des totaux de section, vérifiés dans le texte, sont extraits."]
    remplacer_section(META / "data_quality_report.md", "\n".join(L))


def disponibilite(K: dict) -> pd.DataFrame:
    def pct(a, b):
        return f"{100 * a / b:.1f} %" if b else "—"
    lp, lc = K["lieux_precision"], K["lieux_compat"]
    n = K["lieux_zone"]
    km = K["routes_awmc_km_par_region"]
    kmc = K["routes_awmc_km_par_region_compat"]
    inconnue = sum(v for k, v in kmc.items() if k.endswith("période inconnue"))
    lignes = [
        ("coord_lieux_antiques", "Coordonnées des lieux antiques", "nœuds du réseau", "M1–M3, Dijkstra, PLNE",
         "Pleiades (places)", "zone entière, inégale", "attestations −3000 → 640", "point (précision variable)",
         f"{pct(K['pleiades_non_localises_total'], K['pleiades_total'])} des lieux Pleiades non localisés (non "
         f"attribuables à une région)", f"précis : {pct(lp.get('precise', 0), n)} ; approximatifs par région (%) : "
         f"{K['lieux_approximatifs_par_region_pct']}", "géographique",
         "non", "—", 1),
        ("periode_attestation", "Période d'attestation des lieux", "écarter les lieux non attestés à l'époque",
         "construction du réseau", "Pleiades (timePeriodsKeys) + vocabulaire", "zone entière",
         "périodes conventionnelles", "période", pct(lc.get("période inconnue", 0), n) + " période inconnue",
         f"compatibles : {pct(lc.get('compatible', 0), n)}", "historique", "non", "—", 2),
        ("routes_trace", "Tracé des routes documentées", "liaisons « documentées »", "réseau, Dijkstra",
         "AWMC (Barrington)", f"ouest {km.get('ouest', 0):.0f} km ; centre {km.get('centre', 0):.0f} km ; "
         f"est {km.get('est', 0):.0f} km", "plusieurs périodes superposées", "ligne (1:1 000 000)",
         "est : 100 % (aucune route)", f"tracé connu : {K['routes_awmc_trace_connu_pct']} % des tronçons",
         "géographique, historique", "oui (est et centre) : aucune source ouverte identifiée", "haute", 2),
        ("routes_periode", "Période des routes", "dater le réseau", "réseau (classes de liaisons)",
         "AWMC (code timeperiod)", "ouest surtout", "A, C, H, R, L", "tronçon",
         f"{inconnue:.0f} km sur {K['routes_awmc_km']:.0f} sans période", "compatibles : ouest seulement",
         "historique", "oui (lecture experte)", "haute", 2),
        ("routes_certitude_romaine", "Certitude des tracés romains", "comparer la précision des tracés",
         "analyse de sensibilité", "Itiner-e", "ouest (Empire romain)", "v. 300 av.–300 apr. J.-C.", "tronçon",
         "centre et est : non couverts", "certain / conjecturé / hypothétique", "géographique", "non", "basse", 2),
        ("altitude", "Altitude", "pentes, coût de marche, cols", "coût des arcs (Tobler)", "GMTED2010 (30″ → 1′)",
         "zone entière", "moderne", "30″ (≈ 0,9 km)", "0 %",
         f"RMSE médiane {K.get('mnt_rmse_median_m')} m vs Copernicus", "mesure", "non", "—", 3),
        ("altitude_cols", "Altitude des cols", "fermeture saisonnière", "M1 (neige, fermeture)",
         "GMTED2010 ; Copernicus (échantillon)", "zone entière / 16 dalles", "moderne", "30″ / 3″", "0 %",
         f"sommets sous-estimés (médiane {K.get('mnt_sommet_sous_estime_median_m')} m)", "mesure, modèle",
         "éventuelle (Copernicus le long des corridors retenus)", "moyenne", 4),
        ("temperature", "Température mensuelle", "chaleur, froid", "critère d'exposition (proposé)",
         "POWER T2M ; WorldClim tmin/tmax", "zone entière", "2001–2025 ; 1970–2000", "≈ 0,5° ; 10′",
         f"{K['power_manquants_par_variable_pct'].get('T2M', '—')} %", f"accord POWER–WorldClim : "
         f"r = {(K.get('t2m_power_vs_worldclim') or {}).get('correlation')}", "modèle (climat moderne)", "non", "—", 3),
        ("precipitations", "Précipitations mensuelles", "aridité", "critère d'exposition (proposé)",
         "POWER PRECTOTCORR ; WorldClim prec", "zone entière", "2001–2025 ; 1970–2000", "≈ 0,5° ; 10′",
         f"{K['power_manquants_par_variable_pct'].get('PRECTOTCORR', '—')} %",
         f"r = {(K.get('prec_power_vs_worldclim') or {}).get('correlation')}", "modèle (climat moderne)", "non", "—", 3),
        ("neige", "Chute de neige mensuelle", "fermeture des cols", "M1", "POWER PRECSNOLAND", "zone entière (terres)",
         "2001–2025", "≈ 0,5°", f"{K['power_manquants_par_variable_pct'].get('PRECSNOLAND', '—')} %",
         "une seule source", "modèle (climat moderne)", "non (ERA5-Land exigerait un compte)", "basse", 3),
        ("climat_antique", "Climat du IVe s. av. J.-C.", "corriger le climat moderne", "tous",
         "aucune série mensuelle collectée ; synthèses de proxies (Finné et al. 2011)", "—", "—", "—", "100 %",
         "—", "historique, modèle", "à discuter (CHELSA-TraCE21k, simulé)", "basse", 7),
        ("fleuves", "Grands fleuves et débits", "franchissements, eau probable", "réseau (H-GUE, H-E4)",
         "Natural Earth ; HydroRIVERS", "zone entière", "moderne", "1:10 m ; 15″", "0 %",
         "HydroRIVERS homogène d'ouest en est", "mesure, historique (lits mobiles)", "non", "—", 3),
        ("points_eau_attestes", "Points d'eau attestés", "ravitaillement en eau", "M1 (autonomie en eau)",
         "Pleiades (spring, well, oasis)", " ; ".join(f"{k} {v}" for k, v in K["points_eau_attestes_par_region"].items()),
         "attestations compatibles", "point", "inconnu (absence d'attestation ≠ absence d'eau)",
         "très peu nombreux", "historique", "oui : aucune source ouverte systématique", "haute", 7),
        ("relais_stations", "Relais et stations", "étapes du réseau administratif", "réseau, validation",
         "Hérodote 5.52–53 (111 relais, non localisés) ; Pleiades (station)",
         " ; ".join(f"{k} {v}" for k, v in K["stations_par_region"].items()), "v. 430 av. J.-C.", "itinéraire",
         "localisation des 111 relais inconnue", "attestation textuelle", "historique, géographique",
         "oui (littérature spécialisée, lecture experte)", "moyenne", 1),
        ("distances_antiques", "Distances antiques attestées", "validation des longueurs", "validation",
         "Hérodote ; Strabon (Ératosthène) ; Pline ; Isidore de Charax", "Route royale ; est (Isidore, bématistes)",
         "v. 430 av. J.-C. → Ier s.", "itinéraire", f"{K['observations_verifiees']}/{K['observations']} extraits "
         "vérifiés", "unités de longueur incertaines", "mesure, historique", "non", "—", 1),
        ("unite_stade", "Longueur du stade", "convertir les distances", "validation",
         "Smith (1890) : 600 pieds de 295,7 à 333 mm", "—", "—", "—", "0 %", "intervalle 177,4–199,8 m",
         "mesure", "non", "—", 5),
        ("vitesse_caravane", "Vitesse journalière d'une caravane", "durée des arcs", "M1, Dijkstra",
         "Scheidel 2015 (ORBIS : 20 à 30 km/j selon la charge) ; Hérodote 5.53 (150 stades/j) ; 4.101 (200 stades/j)",
         "—", "romaine (ORBIS) ; v. 430 av. J.-C.", "—", "0 %", "valeurs de littérature, pas des mesures", "modèle",
         "non", "—", 5),
        ("capacite_charge", "Charge transportable", "coût par unité transportée", "extension multicritère",
         "aucune source collectée", "—", "—", "—", "100 %", "—", "modèle", "oui (littérature)", "basse", 7),
        ("ravitaillement_vivres", "Ravitaillement en vivres", "autonomie en vivres", "M1",
         "aucune donnée directe ; hypothèse H-E1 (villes)", "—", "—", "—", "100 %", "—", "historique", "non disponible",
         "—", 6),
        ("securite_acces", "Sécurité, péages, accès politique", "contraintes d'accès", "—", "aucune",
         "—", "—", "—", "100 %", "—", "historique", "non disponible en données ouvertes", "—", 7),
        ("cout_monetaire", "Coût monétaire du transport", "critère de coût", "multicritère",
         "ORBIS (romain, modélisé)", "ouest", "v. 200 apr. J.-C.", "arête", "achéménide : 100 %",
         "romain seulement", "modèle, historique", "non disponible pour l'époque", "—", 7),
    ]
    cols = ["variable", "nom", "utilite_scientifique", "modele_concerne", "source_existante", "couverture_geographique",
            "couverture_temporelle", "resolution", "taux_valeurs_manquantes", "qualite", "incertitude",
            "collecte_complementaire", "priorite", "statut"]
    d = pd.DataFrame(lignes, columns=cols)
    d.insert(1, "definition", d.pop("nom"))
    d.to_csv(META / "geographical_data_availability.csv", index=False)
    return d


def registre(K: dict) -> pd.DataFrame:
    L = [
        ("U01", "Lieux Pleiades : coordonnées", 1, "géographique", "précision « rough » ou « related » pour une partie "
         "des lieux", f"précision : {K['lieux_precision']}", "Pleiades (locationPrecision)",
         "seuls les lieux « precise » servent de nœuds ; les autres sont signalés"),
        ("U02", "Lieux Pleiades : existence en 334–323", 2, "historique", "l'attestation dans une période ne prouve "
         "pas l'occupation continue", f"compatibilité : {K['lieux_compat']}", "vocabulaire des périodes Pleiades",
         "statut 1 si une période chevauche 334–323, sinon 2"),
        ("U03", "Routes AWMC : période", 2, "historique", "carte multipériode ; la plupart des routes sans code ou "
         "romaines", f"km par région et compatibilité : {K['routes_awmc_km_par_region_compat']}",
         "AWMC (timeperiod)", "classe « documentée » limitée aux routes compatibles dans le protocole confirmatoire"),
        ("U04", "Routes AWMC : tracé", 2, "géographique", "tracé connu ou supposé ; numérisation au 1:1 000 000",
         f"tracé connu : {K['routes_awmc_trace_connu_pct']} %", "AWMC (Known_or_assumed)", "attribut conservé"),
        ("U05", "Itiner-e : tracé romain", 2, "géographique", "certitude Certain / Conjectured / Hypothetical ; "
         "Certain : écart < 50 m en montagne, < 200 m en plaine", f"km : {K.get('itinere_km_par_region')}",
         "Itiner-e (Data field description)", "comparaison seulement"),
        ("U06", "Altitude GMTED2010", 3, "mesure", "lissage des crêtes (moyenne 30″) ; écart à Copernicus",
         f"RMSE médiane {K.get('mnt_rmse_median_m')} m, max {K.get('mnt_rmse_max_m')} m",
         "comparaison Copernicus GLO-90 (16 dalles)", "sensibilité du seuil de col (ALT_COL)"),
        ("U07", "Altitude Copernicus", 3, "mesure", "modèle de surface (végétation, bâti)", "non quantifiée ici",
         "notice Copernicus", "utilisé comme contrôle, pas comme vérité"),
        ("U08", "Climat moderne utilisé pour l'Antiquité", 6, "modèle", "le climat de 334–323 n'est pas connu au pas "
         "mensuel", "non quantifiable avec les données collectées", "Finné et al. 2011 (synthèse de proxies)",
         "hypothèse H-CLIMAT déclarée ; résultats conditionnels"),
        ("U09", "POWER vs WorldClim", 3, "mesure", "deux climatologies modernes de périodes et méthodes différentes",
         f"température : {K.get('t2m_power_vs_worldclim')} ; précipitations : {K.get('prec_power_vs_worldclim')}",
         "comparaison aux points de la grille", "écart traité comme incertitude de mesure"),
        ("U10", "Neige (POWER)", 3, "modèle", "réanalyse ≈ 0,5° : un point n'est pas un col", "source unique",
         "NASA POWER", "seuil de neige et altitude de col en sensibilité"),
        ("U11", "Longueur du stade", 5, "mesure", "le stade vaut 600 pieds, le pied varie", "177,4 à 199,8 m",
         "Smith (1890) : pied attique 295,7 mm, éginétique 333 mm",
         "intervalle propagé ; l'intervalle 157–192 m du pilote, non sourcé, est abandonné"),
        ("U12", "Distances d'Hérodote (Route royale)", 1, "historique", "durée calculée par l'auteur (150 stades/j), "
         "pas observée ; source antérieure d'un siècle", "13 500 stades → 2 395 à 2 697 km (U11)", "Hdt. 5.53",
         "validation seulement, jamais calibration"),
        ("U13", "Journée de marche d'Hérodote", 1, "historique", "convention de l'auteur (200 stades) ≠ 150 stades de "
         "la Route royale", "150 à 200 stades/j", "Hdt. 4.101 ; 5.53", "intervalle de littérature"),
        ("U14", "Isidore de Charax", 2, "mesure", "schène variable ; source postérieure de ≈ 300 ans ; OCR",
         "non converti en km", "Schoff (1914)", "rapports de distances seulement, à l'est, exploratoire"),
        ("U15", "Vitesses de caravane", 5, "modèle", "valeurs romaines ou modernes", "20–30 km/j (ORBIS)",
         "Scheidel 2015", "plage de sensibilité ; aucune calibration sur Hérodote"),
        ("U16", "Fonction de Tobler", 5, "modèle", "relation empirique moderne pour un marcheur", "non quantifiée ici",
         "Tobler 1993 ; Herzog 2014", "facteur de caravane κ en sensibilité"),
        ("U17", "Points d'eau et ravitaillement", 7, "historique", "absence d'attestation ≠ absence de ressource",
         "aucune borne", "—", "statut « inconnu » ; scénarios favorable et prudent, jamais d'imputation"),
        ("U18", "Sécurité, péages, accès", 7, "historique", "aucune donnée", "aucune borne", "—", "non modélisé"),
        ("U19", "Régions ouest / centre / est", 6, "modèle", "découpage conventionnel par longitude", "—",
         "convention du projet", "résultats aussi présentés sans découpage"),
        ("U20", "Fleuves (HydroRIVERS, Natural Earth)", 3, "historique", "lits et débits modernes ; barrages et "
         "irrigation modernes", "non quantifiable", "Lehner et Grill 2013", "statut « inconnu » pour l'eau"),
    ]
    from src.geodata.zone import STATUTS
    d = pd.DataFrame(L, columns=["id", "donnee", "statut", "type_incertitude", "description", "quantification",
                                 "source_quantification", "traitement"])
    d.insert(3, "statut_libelle", d.statut.map(STATUTS))
    d.to_csv(META / "uncertainty_register.csv", index=False)
    return d


def ecrire_documents(K: dict, src: pd.DataFrame) -> None:
    dictionnaire()
    qualite(K)
    disponibilite(K)
    registre(K)
    print("documents écrits : data_dictionary.md, data_quality_report.md, geographical_data_availability.csv, "
          "uncertainty_register.csv")
