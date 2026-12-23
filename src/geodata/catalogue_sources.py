"""Sélection des sources de l'extension géographique (recherche documentaire du 2026-12-19).

Une ligne par source examinée, retenue ou rejetée, avec la décision et sa raison. Colonnes de Data/metadata/sources.csv
complétées par : reference_bibliographique, taille, methode_acquisition, decision, date_verification, lot.
`licence_verifiee` vaut « oui (date) » seulement si la licence a été lue sur la page officielle à cette date ;
sinon « à vérifier ». Aucune taille n'est indiquée sans avoir été mesurée (en-tête HTTP ou fichier).
"""
from __future__ import annotations

V = "oui (2026-12-19)"
LOT = "extension géographique 2026-12"


def S(source_id, name, institution, official_url, download_url, license, licence_verifiee, format, geo_coverage,
      time_coverage, variables, relevance, limits, confidence, role, subdir, reference, taille, methode, decision,
      expected_status=""):
    return dict(source_id=source_id, name=name, institution=institution, official_url=official_url,
                download_url=download_url, license=license, format=format, geo_coverage=geo_coverage,
                time_coverage=time_coverage, variables=variables, relevance=relevance, limits=limits,
                confidence=confidence, role=role, expected_status=expected_status, subdir=subdir,
                licence_verifiee=licence_verifiee, reference_bibliographique=reference, taille=taille,
                methode_acquisition=methode, decision=decision, date_verification="2026-12-19", lot=LOT)


SOURCES_GEO = [
    # ---------------------------------------------------------------------------------- A. géographie physique
    S("gmted2010", "GMTED2010 — Global Multi-resolution Terrain Elevation Data 2010 (moyenne, 30″)", "USGS / NGA",
      "https://www.usgs.gov/coastal-changes-and-impacts/gmted2010",
      "https://edcintl.cr.usgs.gov/downloads/sciweb1/shared/topo/downloads/GMTED/Global_tiles_GMTED/300darcsec/mea/",
      "Domaine public (données de l'USGS)", "à vérifier", "GeoTIFF (int16)", "Mondial ; 6 tuiles 10–50° N, 0–90° E",
      "Moderne (sources 1990–2010, surtout SRTM 2000)", "altitude moyenne (m)",
      "MNT principal : pentes, coût de marche (Tobler), cols", "Moyenne de 30″ : lisse crêtes et cols ; altitude moderne",
      "Élevé", "data", "dem/gmted2010",
      "Danielson J. J., Gesch D. B. (2011). Global multi-resolution terrain elevation data 2010 (GMTED2010). "
      "U.S. Geological Survey Open-File Report 2011–1073.", "6 × 17,3 Mo (mesuré)", "HTTP direct (tools/fetch_gmted2010.py)",
      "Intégré (pilote) : MNT de référence de l'extension"),
    S("srtm", "SRTM (Shuttle Radar Topography Mission) 1″/3″", "NASA / USGS",
      "https://www.earthdata.nasa.gov/data/instruments/srtm", "—", "Données NASA : accès par compte Earthdata",
      "à vérifier", "HGT / GeoTIFF", "60° N – 56° S", "Février 2000", "altitude",
      "Alternative au MNT", "Compte requis (version NASA) ; GMTED2010 dérive déjà de SRTM dans la zone ; Copernicus "
      "GLO-90 plus récent et libre", "Élevé", "manual", "dem/srtm",
      "Farr T. G. et al. (2007). The Shuttle Radar Topography Mission. Reviews of Geophysics 45, RG2004.",
      "non mesurée (non téléchargé)", "—", "Rejeté : redondant avec GMTED2010 (même source) et Copernicus ; compte requis",
      "Authentification nécessaire"),
    S("copernicus_dem", "Copernicus DEM GLO-90 (3″, DSM)", "ESA / Commission européenne (Copernicus) ; AWS Open Data",
      "https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/"
      "collections-description/COP-DEM", "https://copernicus-dem-90m.s3.amazonaws.com/",
      "« The GLO-30 and GLO-90 datasets are available worldwide with a free license » ; attribution "
      "« produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 "
      "provided under COPERNICUS by the European Union and ESA »", V, "GeoTIFF COG (float32), dalles 1°×1°",
      "Mondial", "Acquisitions TanDEM-X 2011–2015", "altitude de surface (m)",
      "Contrôle indépendant de GMTED2010 (biais, erreur) sur un échantillon stratifié", "Modèle de SURFACE (végétation, "
      "bâti) ; ≈ 4,5 Mo par dalle : mosaïque complète (≈ 1 100 dalles) jugée inutilement volumineuse", "Élevé", "data",
      "dem/copernicus_glo90", "European Space Agency (2021). Copernicus Global Digital Elevation Model. "
      "doi:10.5270/ESA-c5d3d65", "16 dalles ≈ 4,5 Mo chacune + tileList.txt 1,1 Mo (mesuré)",
      "HTTP direct sur le compartiment public AWS, sans compte ; échantillon initial stratifié (graine 20261219) et quatre dalles supplémentaires",
      "Intégré (échantillon) : validation du MNT"),
    S("geonames", "GeoNames — base de toponymes", "GeoNames", "https://www.geonames.org/export/",
      "https://download.geonames.org/export/dump/", "CC BY (« cc-by licence (creative commons attribution license) »)",
      V, "TSV", "Mondial", "Moderne", "toponymes, coordonnées, population",
      "Toponymie moderne", "Lieux MODERNES : risque de confusion avec les lieux antiques ; Pleiades suffit", "Moyen",
      "method", "geonames", "GeoNames (consulté le 2026-12-19). https://www.geonames.org/",
      "non mesurée (non téléchargé)", "—", "Rejeté : hors objet (géographie moderne des lieux habités)"),
    S("hydrorivers", "HydroRIVERS v1.0", "WWF / McGill University (HydroSHEDS)",
      "https://www.hydrosheds.org/products/hydrorivers", "https://data.hydrosheds.org/file/HydroRIVERS/",
      "« freely available for scientific, educational and commercial use » ; accord de licence HydroSHEDS "
      "(documentation technique)", V, "Shapefile (zip)", "Régions eu (Europe, Moyen-Orient) et as (Asie)",
      "Moderne (dérivé de SRTM ; débits modélisés 1971–2000)", "tronçons, ordre de Strahler, débit moyen (m³/s)",
      "Franchissements et proximité de l'eau ; homogène d'ouest en est (contrairement à Natural Earth)",
      "Hydrographie et débits MODERNES et modélisés ; ne dit rien de la potabilité ni de l'accès", "Élevé", "data",
      "hydrography/hydrorivers", "Lehner B., Grill G. (2013). Global river hydrography and network routing: baseline "
      "data and new approaches to study the world's large river systems. Hydrological Processes 27(15): 2171–2186.",
      "eu 67,6 Mo ; as 90,5 Mo ; doc. 0,5 Mo (mesuré)", "HTTP direct", "Intégré : régions eu et as (l'Afrique non "
      "téléchargée : le Nil est couvert par Natural Earth)"),
    S("hydrolakes", "HydroLAKES v1.0", "WWF / McGill University (HydroSHEDS)",
      "https://www.hydrosheds.org/products/hydrolakes", "—", "Accord de licence HydroSHEDS", "à vérifier",
      "Shapefile", "Mondial", "Moderne", "lacs ≥ 10 ha", "Obstacles et points d'eau lacustres",
      "Lacs modernes (dont réservoirs) ; les grands lacs sont déjà dans Natural Earth 1:10 m", "Élevé", "method",
      "hydrography/hydrolakes", "Messager M. L. et al. (2016). Estimating the volume and age of water stored in global "
      "lakes using a geo-statistical approach. Nature Communications 7: 13603.", "non mesurée (non téléchargé)", "—",
      "Rejeté : redondant à l'échelle des étapes (Natural Earth) ; réservoirs modernes hors sujet"),
    # ---------------------------------------------------------------------------------- B. géographie historique
    S("pleiades_vocabulaires", "Pleiades — vocabulaire des périodes (time-periods.ttl)", "ISAW (NYU) / Pleiades",
      "https://github.com/isawnyu/pleiades.datasets",
      "https://raw.githubusercontent.com/isawnyu/pleiades.datasets/main/data/rdf/time-periods.ttl",
      "CC BY 3.0 (licence des données Pleiades)", V, "Turtle (RDF)", "—", "Périodes de −10 000 à aujourd'hui",
      "clé, libellé, bornes de chaque période", "Dater les attestations des lieux (compatibilité avec 334–323)",
      "Bornes conventionnelles des périodes", "Élevé", "data", "pleiades",
      "Pleiades (2026). Time periods vocabulary. https://pleiades.stoa.org/vocabularies/time-periods",
      "0,1 Mo (mesuré)", "HTTP direct (dépôt GitHub)", "Intégré"),
    S("barrington_atlas", "Barrington Atlas of the Greek and Roman World", "Princeton University Press / AWMC",
      "https://awmc.unc.edu/", "—", "Atlas imprimé ; données numériques diffusées par l'AWMC (ODbL) et Pleiades",
      "à vérifier", "Atlas imprimé", "Monde gréco-romain jusqu'à l'Indus", "Archaïque à antiquité tardive",
      "lieux, routes, codes de période (A, C, H, R, L)", "Source des routes AWMC et de nombreux lieux Pleiades",
      "Superpose plusieurs périodes : une route n'est datée que par son code de période", "Élevé", "method", "awmc",
      "Talbert R. J. A. (dir.) (2000). Barrington Atlas of the Greek and Roman World. Princeton University Press.",
      "—", "Indirecte (AWMC, Pleiades)", "Intégré indirectement"),
    S("itiner_e", "Itiner-e — routes de l'Empire romain (version statique 2024, v1.3)", "Univ. d'Aarhus et al.",
      "https://itiner-e.org/", "https://zenodo.org/records/17122148", "CC BY 4.0 (notice Zenodo)", V, "GeoPackage",
      "Empire romain", "v. 300 av. – 300 apr. J.-C.", "tronçons, certitude du tracé, type",
      "Comparaison du tracé et de la certitude des routes de l'ouest de la zone", "Réseau ROMAIN : jamais utilisé comme "
      "réseau de l'époque d'Alexandre", "Élevé", "data", "roads/itiner_e",
      "de Soto P., Pažout A., Brughmans T. et al. (2025). Itiner-e: A high-resolution dataset of roads of the Roman "
      "Empire. Scientific Data 12: 1731. doi:10.1038/s41597-025-06140-z ; données : doi:10.5281/zenodo.17122148",
      "33,6 Mo (mesuré)", "HTTP direct (Zenodo)", "Intégré pour comparaison seulement"),
    S("orbis_v2", "ORBIS (v2) — tables des nœuds et arêtes", "Stanford University",
      "https://purl.stanford.edu/mn425tz9757", "https://stacks.stanford.edu/file/mn425tz9757/",
      "« Creative Commons Attribution 3.0 Unported license (CC BY) »", V, "CSV", "Empire romain",
      "v. 200 apr. J.-C.", "nœuds, arêtes, km, jours, coût, mode", "Vitesses et coûts d'un modèle de référence "
      "(comparaison)", "Réseau ROMAIN modélisé ; arêtes sans géométrie ; colonnes x = latitude, y = longitude", "Élevé",
      "data", "logistics/orbis", "Scheidel W. (2015). Orbis: the Stanford geospatial network model of the Roman world. "
      "Princeton/Stanford Working Papers in Classics, version 1.0 ; Meeks E., Scheidel W., Weiland J., Arcenas S. (2014).",
      "nœuds 20,6 ko ; arêtes 91,5 ko (mesuré)", "HTTP direct", "Intégré pour comparaison seulement"),
    S("achemenides_litterature", "Littérature sur les routes achéménides", "—", "—", "—", "Publications (droits des "
      "éditeurs)", "—", "Articles", "Empire achéménide", "550–330 av. J.-C.", "routes, relais, rations de voyage",
      "Justifier le réseau administratif (Route royale, Suse–Persépolis)", "Pas de données géoréférencées ouvertes "
      "identifiées ; localisation des relais débattue", "Moyen", "method", "—",
      "Graf D. F. (1994). The Persian royal road system. Achaemenid History VIII: 167–189 ; Colburn H. P. (2013). "
      "Connectivity and communication in the Achaemenid Empire. JESHO 56: 29–52 ; Velázquez Muñoz J. (2013). "
      "Problemas en torno al camino real aqueménida entre Susa y Persépolis: rutas y estaciones. Gerión 31: 147–178.",
      "—", "Lecture (références vérifiées le 2026-12-19)", "Référence méthodologique ; aucune donnée extraite"),
    # ---------------------------------------------------------------------------------- C. climat
    S("worldclim_21", "WorldClim 2.1 — normales mensuelles 1970–2000 (10′)", "WorldClim (Fick & Hijmans)",
      "https://www.worldclim.org/data/worldclim21.html", "https://geodata.ucdavis.edu/climate/worldclim/2_1/base/",
      "« The data are freely available for academic use and other non-commercial use. Redistribution or commercial "
      "use is not allowed without prior permission. »", V, "GeoTIFF (zip)", "Mondial (terres)", "1970–2000",
      "précipitations (mm/mois), températures minimale et maximale (°C)",
      "Climat moderne à ≈ 18 km : aridité, chaleur, froid le long des liaisons ; comparaison avec POWER",
      "Climat MODERNE ; pas de neige ; fichiers bruts non redistribuables (exclus du dépôt Git)", "Élevé", "data",
      "logistics/climate/worldclim", "Fick S. E., Hijmans R. J. (2017). WorldClim 2: new 1-km spatial resolution "
      "climate surfaces for global land areas. International Journal of Climatology 37(12): 4302–4315.",
      "prec 7,3 Mo ; tmin et tmax ≈ 37 Mo chacun (mesuré)", "HTTP direct", "Intégré (10′ ; tavg non téléchargé : "
      "moyenne de tmin et tmax)"),
    S("nasa_power_grille", "NASA POWER — climatologie mensuelle (grille de 2°)", "NASA Langley Research Center",
      "https://power.larc.nasa.gov/", "https://power.larc.nasa.gov/api/temporal/climatology/point",
      "Sans restriction d'usage, citation demandée (CC BY 4.0 selon le registre AWS Open Data)", V, "JSON (API)",
      "Zone d'étude (points terrestres de la grille de 2°)", "2001–2025 (en-tête des fichiers)",
      "neige (PRECSNOLAND), température (T2M), précipitations (PRECTOTCORR)",
      "Seule source ouverte de la neige mensuelle : fermeture saisonnière des cols", "Réanalyse MERRA-2 "
      "(≈ 0,5° × 0,625°) : un point représente une maille, pas un col ; climat MODERNE", "Élevé", "data",
      "logistics/climate/grille", "NASA POWER Project (2026). Prediction Of Worldwide Energy Resources, Climatology "
      "API v2.10. https://power.larc.nasa.gov/", "≈ 7 ko par point (mesuré)", "API, un point par requête",
      "Intégré (grille étendue à toute la zone d'étude)"),
    S("era5_cds", "ERA5 / ERA5-Land (Copernicus Climate Data Store)", "ECMWF / Copernicus C3S",
      "https://cds.climate.copernicus.eu/", "—", "Licence Copernicus ; compte CDS requis", "à vérifier", "NetCDF / GRIB",
      "Mondial", "1940–présent (ERA5), 1950–présent (ERA5-Land)", "neige, température, précipitations",
      "Réanalyse horaire ou mensuelle", "Compte requis (aucun compte n'est créé sans l'accord de l'utilisateur) ; "
      "des extraits ERA5 par Open-Meteo existent déjà pour 15 points", "Élevé", "manual", "logistics/climate",
      "Hersbach H. et al. (2020). The ERA5 global reanalysis. QJRMS 146: 1999–2049 ; Muñoz-Sabater J. et al. (2021). "
      "ERA5-Land. Earth System Science Data 13: 4349–4383.", "non mesurée (non téléchargé)", "—",
      "Non collecté : authentification nécessaire", "Authentification nécessaire"),
    S("chelsa", "CHELSA v2.1 — climatologies 1981–2010 (30″)", "WSL (Suisse)", "https://chelsa-climate.org/", "—",
      "à vérifier", "à vérifier", "GeoTIFF", "Mondial", "1981–2010", "températures, précipitations",
      "Climat moderne à 1 km", "Fichiers mondiaux à 30″ (un par mois et par variable) : volume disproportionné pour "
      "l'échelle d'étude ; redondant avec WorldClim", "Élevé", "method", "logistics/climate/chelsa",
      "Karger D. N. et al. (2017). Climatologies at high resolution for the earth's land surface areas. Scientific "
      "Data 4: 170122.", "non mesurée (non téléchargé)", "—", "Rejeté : redondant et volumineux"),
    S("chelsa_trace21k", "CHELSA-TraCE21k — paléoclimat par tranches de 100 ans", "WSL (Suisse)",
      "https://cp.copernicus.org/articles/19/439/2023/", "EnviDat (chelsa_trace)", "CC BY-SA selon la notice EnviDat "
      "(non lue sur la page officielle)", "à vérifier", "GeoTIFF", "Mondial", "21 000 ans → aujourd'hui (pas de 100 ans)",
      "températures, précipitations (simulées)", "Seule reconstitution spatialisée couvrant le IVe s. av. J.-C.",
      "Climat SIMULÉ (TraCE-21k, CCSM3) puis réduit d'échelle : incertitude de modèle non quantifiée à l'échelle "
      "d'un siècle ; fichiers mondiaux volumineux", "Moyen", "method", "logistics/climate/chelsa_trace",
      "Karger D. N., Nobis M. P., Normand S., Graham C. H., Zimmermann N. E. (2023). CHELSA-TraCE21k – high-resolution "
      "(1 km) downscaled transient temperature and precipitation data since the Last Glacial Maximum. Climate of the "
      "Past 19: 439–456. doi:10.5194/cp-19-439-2023", "non mesurée (non téléchargé)", "—",
      "Non collecté : à envisager seulement pour une analyse de sensibilité « anomalie 2300 BP »"),
    S("paleoclimat_litterature", "Synthèses paléoclimatiques (Méditerranée orientale, Proche-Orient)", "—", "—", "—",
      "Publications", "—", "Article", "Méditerranée orientale et régions voisines", "6 000 dernières années",
      "humidité, température (proxies)", "Justifier l'usage du climat moderne comme approximation déclarée",
      "Synthèses régionales : pas de valeurs mensuelles utilisables directement", "Moyen", "method", "—",
      "Finné M., Holmgren K., Sundqvist H. S., Weiberg E., Lindblom M. (2011). Climate in the eastern Mediterranean, "
      "and adjacent regions, during the past 6000 years – A review. Journal of Archaeological Science 38(12): "
      "3153–3173. doi:10.1016/j.jas.2011.05.007", "—", "Lecture", "Référence méthodologique"),
    # ---------------------------------------------------------------------------------- D. sources antiques
    S("herodotus_perseus", "Hérodote, Histoires (TEI Perseus : grec et trad. Godley 1920)", "Perseus (Tufts) / "
      "PerseusDL canonical-greekLit", "https://github.com/PerseusDL/canonical-greekLit",
      "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0016/tlg001/", "CC BY-SA 4.0 "
      "(dépôt canonical-greekLit)", "à vérifier", "TEI XML", "—", "v. 430 av. J.-C. (antérieure à Alexandre)",
      "unités (parasange, schène, stade), journée de marche, Route royale, poste royale",
      "Unités et validation (Route royale Sardes–Suse)", "Source antérieure ; traduction qui convertit parfois les "
      "unités (contrôle sur le grec)", "Élevé", "data", "historical_texts",
      "Herodotus, ed. and trans. A. D. Godley (1920). Loeb Classical Library. Harvard University Press.",
      "anglais 3,8 Mo ; grec 3,0 Mo (mesuré)", "HTTP direct (GitHub)", "Intégré"),
    S("xenophon_perseus", "Xénophon, Cyropédie (TEI Perseus : grec et trad. Miller 1914)", "Perseus (Tufts) / "
      "PerseusDL canonical-greekLit", "https://github.com/PerseusDL/canonical-greekLit",
      "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0032/tlg007/", "CC BY-SA 4.0 "
      "(dépôt canonical-greekLit)", "à vérifier", "TEI XML", "—", "v. 370 av. J.-C. (antérieure)",
      "relais de la poste royale", "Contexte des relais (Cyr. 8.6.17–18)", "Œuvre en partie romancée ; l'Anabase "
      "(marche militaire) n'est pas utilisée pour calibrer des déplacements civils", "Moyen", "data", "historical_texts",
      "Xenophon, Cyropaedia, trans. W. Miller (1914). Loeb Classical Library.", "anglais 0,9 Mo ; grec 1,1 Mo (mesuré)",
      "HTTP direct (GitHub)", "Intégré"),
    S("isidore_schoff_1914", "Isidore de Charax, Étapes parthes (éd. et trad. W. H. Schoff, 1914)",
      "Internet Archive (exemplaires numérisés)", "https://archive.org/details/in.gov.ignca.21244",
      "https://archive.org/download/in.gov.ignca.21244/", "Hors droits (publication de 1914 ; « NOT_IN_COPYRIGHT » "
      "pour l'exemplaire Google)", "à vérifier", "Texte OCR et PDF", "De Zeugma à Alexandrie d'Arachosie",
      "Ier s. av. – Ier s. apr. J.-C. (postérieure d'environ 300 ans)", "étapes et distances en schènes",
      "Seul itinéraire civil continu de l'est de la zone", "Postérieur ; schène de longueur variable ; OCR imparfait ; "
      "le premier exemplaire téléchargé (Google) est incomplet et n'est pas utilisé", "Moyen", "data",
      "historical_texts", "Schoff W. H. (1914). Parthian Stations by Isidore of Charax. Philadelphia: Commercial Museum.",
      "OCR 0,1 Mo ; PDF texte 2,9 Mo (mesuré)", "HTTP direct (Internet Archive)",
      "Intégré : totaux par section (les étapes détaillées demandent une relecture de l'OCR)"),
    # ---------------------------------------------------------------------------------- E. paramètres de transport
    S("transport_litterature", "Littérature sur la marche, les caravanes et les modèles de coût de déplacement",
      "—", "—", "—", "Publications", "—", "Articles et rapports", "—", "—",
      "vitesse de marche selon la pente ; vitesses journalières par mode", "Bornes des paramètres (statut 5)",
      "Valeurs romaines ou modernes ; jamais des observations de l'époque d'Alexandre", "Moyen", "method", "—",
      "Tobler W. (1993). Three presentations on geographical analysis and modeling. NCGIA Technical Report 93-1 ; "
      "Herzog I. (2014). Least-cost paths – some methodological issues. Internet Archaeology 36 ; Scheidel W. (2015), "
      "voir orbis_v2 ; Barjamovic G., Chaney T., Coşar K., Hortaçsu A. (2019). Trade, merchants, and the lost cities "
      "of the Bronze Age. Quarterly Journal of Economics 134(3): 1455–1503.", "—", "Lecture (références vérifiées le "
      "2026-12-19 ; Tobler 1993 : référence d'origine de la fonction, notice contrôlée sur eScholarship ; vitesses "
      "d'ORBIS lues dans Scheidel 2015)", "Référence méthodologique"),
]

# Sources déjà présentes dans sources.csv dont le statut change avec cette mission (mêmes colonnes, valeurs à jour).
MISES_A_JOUR = {
    "pleiades": dict(license="« Sharing and remixing permitted under terms of the Creative Commons Attribution 3.0 "
                             "License (cc-by) »", licence_verifiee=V,
                     reference_bibliographique="Pleiades: A Gazetteer of Past Places (2026). Versions numérotées : "
                                               "doi:10.5281/zenodo.1193921"),
    "awmc": dict(license="ODbL 1.0 (README du dépôt) ; données dérivées du Barrington Atlas et d'OpenStreetMap",
                 licence_verifiee="oui (2026-12-12)"),
    "copernicus_dem": None,          # remplacée par la ligne de SOURCES_GEO (même identifiant)
    "hydrorivers": None,
    "itiner_e": None,
    "darmc": dict(decision="Rejeté pour la collecte : routes romaines, comparaison assurée par Itiner-e"),
    "orbis": dict(decision="Méthodologie ; les tables du réseau sont collectées sous orbis_v2"),
}
