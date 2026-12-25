# POSTER MASTER BRIEF — dossier définitif

Ce document est **autonome** : il suffit pour concevoir un poster A1 scientifiquement correct sans accéder au dépôt.
Il ne contient pas le poster. Tous les chiffres sont recalculés depuis les fichiers (`src/evaluation/final_numbers.py`).

## 1. Identité
- **Titre** : Alexandre le Grand a-t-il choisi le bon trajet ?
- **Sous-titre** : Graphe de connaissances Neo4j et recherche opérationnelle pour la navigation terrestre.
- **Auteur** : Fedi Jouili — 2e année, groupe A.
- **Établissement** : École Supérieure de la Statistique et de l'Analyse de l'Information (ESSAI) — Université de
  Carthage.
- **Encadrement** : ne rien mentionner.
- **Logos** : ESSAI et Université de Carthage à ajouter ; ils ne sont pas dans le dépôt (voir `assets/README.md`).

## 2. Problématique (formulation de travail, sous réserve de validation par l'enseignant)
> Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?

## 3. Message central (chaîne de preuve)
**Données → Graphe → Cypher → Modèles → Résultats → Aide à la décision.**
1. Les contraintes de navigation (neige, fermetures saisonnières, autonomies en eau et en vivres) sont des nœuds Neo4j
   reliés aux segments (SUBJECT_TO) et au véhicule (APPLIES_TO).
2. Cinq requêtes Cypher les transmettent à un adaptateur, puis aux solveurs exacts : étiquetage, PLNE (SCIP), PL
   (GLOP), grand M.
3. Le tableau de bord compare deux scénarios et explique les différences. Une modification dans Neo4j change le
   résultat affiché.
4. Expérience A/B/C (protocole figé), sur 76 cas :
   - sans les contraintes du graphe, **11 plans sur 72** annoncés
     faisables sont irréalisables (effet de l'information) ;
   - avec les mêmes informations, fichiers et Neo4j donnent la **même solution dans 76/76
     cas** (le support ne change pas l'optimum).

## 4. Séparation obligatoire des natures
- **Historique** : sources antiques lues, descriptif. Aucun classement de cible.
- **Comparaison des tronçons d'Alexandre** (exploratoire, conditionnelle au modèle ; `figures/alexandre/`) :
  durée documentée contre optimum du modèle à 30 km/j. Pella → Sestos : 20 j contre 17 j,
  route par les étapes à -0.1 % de longueur de l'optimum. Hindou Kouch 329 : 16–17 j
  contre 18 j ; il faut un **rythme de base** de 36 km/j **sur route plate**, soit
  **13.0 km/j au sol**. Gédrosie : 60 j contre 12 j, aucun rythme plausible.
  Deux résultats : (i) la fermeture stricte des cols (39 j en avril) est réfutée par la traversée
  de 329 ; (ii) sur Babylone → Suse, une somme pondérée n'atteint que 4 des 9
  compromis du front, le plafond de jours secs les atteint tous. Toujours écrire « sous les hypothèses du modèle ».
- **Climat moderne** : NASA POWER 2001–2025, approximation déclarée.
- **Expérimental abstrait** : réseaux S, A, B, N07…, sans lieu réel, pour les expériences contrôlées.
- **Transport de l'armée d'Alexandre** : durée minimale de chaque tronçon selon la charge de l'armée (troupe en
  marche 30 km/j, armée chargée 20 km/j, convoi lourd 12 km/j) ; par exemple Babylone → Suse : 16,
  24 et 41 jours (source : 20 jours). Plan de marche jour par jour dans
  l'onglet « Transport de l'armée d'Alexandre » de la cartographie (`figures/dashboard/18_cartographie_alexandre.png`).
- **Validation du solveur (annexe, hors poster)** : trajets civils fictifs, protocole confirmatoire gelé
  (`tables/comparaison.csv`, `tables/hypotheses.csv`). Ce n'est pas un résultat sur Alexandre.
- **Synthétique** : comparaison d'algorithmes et expérience de testabilité sur instances générées (protocoles gelés).

## 5. Chiffres clés (à utiliser tels quels)
| Clé | Valeur | Unité | Contexte | Méthode | Fichier source | Statut | Interprétation | Limite |
|---|---|---|---|---|---|---|---|---|
| raw_files | 561 | fichiers | inventaire local | inventaire de Data/raw | `results/key_numbers.json` | vérifié localement | inventaire distinct du journal | provenance partielle de trois fichiers |
| raw_conformes | 558/561 | fichiers | intégrité | SHA-256 | `results/final/evidence/controle_ro.json` | vérifié | empreinte conforme au journal | trois empreintes locales seules |
| sources_downloaded | 37 | sources | sources distinctes téléchargées | journal des téléchargements | `results/key_numbers.json` | vérifié | — | — |
| observations_total | 220 | observations | observations historiques unifiées | extraits vérifiés dans le chapitre cité | `Data/processed/availability_v2_summary.json` | vérifié | chaque nombre historique a sa preuve textuelle | une absence de mention n'est pas une absence de fait |
| observations_retenues | 214/220 | observations | après retrait des doublons | doublons signalés | `Data/processed/availability_v2_summary.json` | vérifié | — | — |
| army_rows | 16 | lignes | effectifs et renforts rapportés | extraits vérifiés | `Data/metadata/army_strength.csv` | vérifié | données descriptives | n'alimentent aucune optimisation réelle |
| supply_rows | 19 | lignes | observations de ravitaillement | extraits vérifiés | `Data/metadata/supply_observations.csv` | vérifié | données descriptives | n'alimentent aucune optimisation réelle |
| weather_rows | 15 | lignes | épisodes météo rapportés | extraits vérifiés | `Data/metadata/weather_observations.csv` | vérifié | données descriptives | n'alimentent aucune optimisation réelle |
| param_rows | 22 | lignes | paramètres de besoins | extraits vérifiés | `Data/metadata/logistics_parameters.csv` | vérifié | données descriptives | n'alimentent aucune optimisation réelle |
| climate_points | 43 | points | climat moderne NASA POWER 2001–2025 | moyenne des maxima journaliers (séries journalières) | `Data/processed/climate_monthly.csv` | vérifié | contexte climatique des étapes | approximation moderne, pas le climat antique |
| climate_alerts | 152 | mois-points | alertes chaleur, neige, pluie, altitude | seuils déclarés | `Data/processed/climate_alerts.csv` | vérifié | — | — |
| heat_alerts | 116 | mois-points | alertes chaleur (≥ 35 °C) | moyenne des maxima journaliers | `Data/processed/climate_alerts.csv` | vérifié | — | le maximum absolu aurait donné 274 |
| tmax_gap | 9,0 | °C | écart maximum absolu − moyenne des maxima journaliers | moyenne sur 516 mois-points | `Data/processed/climate_monthly.csv` | vérifié | justifie la correction de variable | — |
| neo4j_nodes | 117 980 | nœuds | graphe Neo4j complet | MATCH (n) RETURN count(n) | `neo4j/validation/validation_report.json` | vérifié | — | — |
| neo4j_rels | 400 808 | relations | graphe Neo4j complet | MATCH ()-[r]->() RETURN count(r) | `neo4j/validation/validation_report.json` | vérifié | — | — |
| neo4j_exp_nodes | 701/117980 | nœuds | réseaux expérimentaux (Network, Net*) | comptes par étiquette | `neo4j/validation/validation_report.json` | vérifié | espace expérimental séparé de l'historique | — |
| neo4j_checks_ok | 18/18 | contrôles | validation avec réimport | tools/neo4j_validate.py --reimport | `neo4j/validation/validation_report.json` | vérifié | comptes base = fichiers, provenance, idempotence, séparation | — |
| cypher_queries | 35 | requêtes | catalogue documenté | src/graphs/queries.py | `src/graphs/queries.py` | exécutées par la validation | — | — |
| networks | 19 | réseaux | réseaux expérimentaux abstraits | définitions + JSON + Neo4j | `Data/experimental/networks/manifest.json` | vérifié | — | aucun lieu réel |
| abc_cases | 76 | cas | 19 réseaux × 4 mois | protocole figé | `results/final/summary.json` | confirmatoire | — | — |
| abc_bc_equal | 76/76 | cas | solutions B (fichiers) = C (Neo4j) | même solveur, mêmes données | `results/final/abc.csv` | confirmatoire | le support ne change pas l'optimum | — |
| abc_a_announced | 72/76 | plans | plans A annoncés faisables | étiquetage sans SUBJECT_TO saisonnier | `results/final/abc.csv` | confirmatoire | — | — |
| abc_a_unrealizable | 11/72 | plans | plans A irréalisables une fois rejoués | rejeu sous les contraintes complètes | `results/final/abc.csv` | confirmatoire | effet de l'information transmise par le graphe | réseaux abstraits ; contraintes saisonnières déclarées |
| abc_a_violations | 14 | arcs fermés empruntés | plans A | rejeu | `results/final/abc.csv` | confirmatoire | — | — |
| abc_a_delay_max | 14 | jours | retard maximal d'un plan A rejoué | arrivée réelle − annoncée | `results/final/abc.csv` | confirmatoire | — | — |
| abc_extract_files_ms | 0,8 | ms | extraction médiane, fichiers | chronométrage | `results/final/abc.csv` | mesuré | — | dépend de la machine |
| abc_extract_cypher_ms | 230,7 | ms | extraction médiane, Cypher (5 requêtes) | chronométrage | `results/final/abc.csv` | mesuré | le graphe coûte du temps d'extraction | dépend de la machine |
| abc_labeling_milp | 58/58 | cas | étiquetage = PLNE sur B, cas conclus par la PLNE | PLNE SCIP, limite 120 s ; même (arrivée, déficit) ou infaisabilité prouvée par les deux | `results/final/abc.csv` | confirmatoire | aucun désaccord | les cas non conclus ne comptent ni comme accord ni comme désaccord |
| abc_milp_disagree | 0/58 | cas | désaccords étiquetage–PLNE |  | `results/final/abc.csv` | confirmatoire | — | — |
| abc_milp_optimal | 50/76 | cas | PLNE conclue : optimum prouvé | SCIP | `results/final/abc.csv` | confirmatoire | — | — |
| abc_milp_infeasible | 8/76 | cas | PLNE conclue : infaisabilité prouvée | SCIP | `results/final/abc.csv` | confirmatoire | — | — |
| abc_milp_timeouts | 18/76 | cas | PLNE non conclue dans la limite de 120 s | SCIP | `results/final/abc.csv` | confirmatoire | rapportés, non retirés | machine chargée pendant la mesure |
| abc_a_unreal_winter | 7/17 | plans | plans A irréalisables au départ de janvier, hors fermeture permanente | rejeu sous les contraintes complètes | `results/final/abc.csv` | confirmatoire | effet des contraintes saisonnières | — |
| abc_a_unreal_other | 0/51 | plans | plans A irréalisables au départ d'avril, juillet ou octobre, hors fermeture permanente | rejeu | `results/final/abc.csv` | confirmatoire | conforme au résultat attendu par le protocole | — |
| abc_a_permanent | 4/72 | plans | plans A irréalisables à cause d'une fermeture permanente (NET-INCOMPATIBLE, chaque mois) | rejeu | `results/final/abc.csv` | confirmatoire | A ignore aussi les fermetures permanentes : l'attendu « 0 en été » ne vaut que hors ce cas | — |
| abc_a_food | 4/11 | plans | plans A irréalisables comptant des jours sans vivres | rejeu | `results/final/abc.csv` | confirmatoire | — | — |
| abc_b_infeasible_a_feasible | 4/76 | cas | cas où B prouve l'infaisabilité alors que A annonce un plan |  | `results/final/abc.csv` | confirmatoire | — | — |
| dyn_ok | 7/7 | contrôles | mise à jour dynamique NET-DYN | modification → Cypher → solveur → restauration | `results/final/dynamique.json` | confirmatoire | — | réseau isolé |
| dyn_total | 7 | contrôles | mise à jour dynamique NET-DYN : contrôles prévus |  | `results/final/dynamique.json` | confirmatoire | — | — |
| dyn_avant_j | 6 | jours | NET-DYN, arrivée avant | fermeture saisie dans Neo4j, relue par Cypher | `results/final/summary.json` | confirmatoire | — | réseau isolé |
| dyn_ferme_j | 10 | jours | NET-DYN, arrivée après modification | fermeture saisie dans Neo4j, relue par Cypher | `results/final/summary.json` | confirmatoire | — | réseau isolé |
| dyn_restaure_j | 6 | jours | NET-DYN, arrivée après restauration | fermeture saisie dans Neo4j, relue par Cypher | `results/final/summary.json` | confirmatoire | — | réseau isolé |
| bench_cases | 100 | cas | banc complémentaire RCSPP (6 à 22 nœuds) | protocole figé | `results/final/banc_rcspp.csv` | confirmatoire | — | — |
| bench_feasible | 92/100 | cas | cas faisables |  | `results/final/banc_rcspp.csv` | confirmatoire | — | — |
| bench_lab_milp | 83/83 | cas | étiquetage = PLNE, cas conclus par la PLNE | comparaison (arrivée, déficit) ou infaisabilité prouvée | `results/final/banc_rcspp.csv` | confirmatoire | — | — |
| bench_milp_timeouts | 17/100 | cas | PLNE non conclue dans la limite de 120 s | SCIP | `results/final/banc_rcspp.csv` | confirmatoire | rapportés, non retirés | machine chargée pendant la mesure |
| bench_verified | 99/100 | cas | étiquetage confirmé par la PLNE ou par l'exploration exhaustive |  | `results/final/banc_rcspp.csv` | confirmatoire | — | — |
| compl_cases | 19 | cas | cas non conclus repris après l'expérience | tools/verif_complementaire.py | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | — | ne modifie pas les résultats confirmatoires |
| compl_confirmed | 19/19 | cas | étiquetage confirmé par l'exploration exhaustive (≤ 1 000 000 d'états) ou la PLNE (≤ 600 s) |  | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | — | — |
| compl_disagree | 0/19 | cas | désaccords |  | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | — | — |
| compl_milp_concluded | 19/19 | cas | PLNE conclue avec une limite de 600 s |  | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | — | — |
| compl_milp_under_120 | 15/19 | cas | PLNE conclue en moins de 120 s sur la machine moins chargée |  | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | une partie des limites atteintes tenait à la charge de la machine | 2 processus en parallèle : temps indicatifs |
| compl_exh_concluded | 17/19 | cas | exploration exhaustive conclue |  | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) | — | — |
| bench_exh_run | 56/100 | cas | exploration exhaustive exécutée (≤ 400 000 états) |  | `results/final/banc_rcspp.csv` | confirmatoire | — | au-delà : non exécutée, jamais comptée comme accord |
| bench_exh_cap | 44/100 | cas | exploration exhaustive plafonnée (> 400 000 états) |  | `results/final/banc_rcspp.csv` | confirmatoire | — | non exécutée : jamais comptée comme accord |
| bench_lab_exh | 56/56 | cas | étiquetage = exploration exhaustive |  | `results/final/banc_rcspp.csv` | confirmatoire | — | — |
| bench_dep_cases | 50 | chaînes | banc dépôts (4 à 12 arcs) |  | `results/final/banc_depots.csv` | confirmatoire | — | — |
| bench_dep_feasible | 32/50 | chaînes | PL faisable |  | `results/final/banc_depots.csv` | confirmatoire | — | — |
| bench_dep_bigm | 32/32 | chaînes | grand M = énumération |  | `results/final/banc_depots.csv` | confirmatoire | — | — |
| bench_dep_dual | 32/32 | chaînes | dualité forte et écarts complémentaires | dual écrit explicitement (HiGHS) | `results/final/banc_depots.csv` | confirmatoire | — | — |
| v3_rcspp_agree | 300/300 | instances | étiquetage = PLNE = force brute | petits réseaux, graine 20261216 | `results/v3/abstract/banc_rcspp.csv` | vérifié | — | réseaux de 3 à 4 nœuds |
| v3_dep_agree | 60/60 | instances | grand M = énumération | graine 20261217 | `results/v3/abstract/banc_depots.csv` | vérifié | — | — |
| audit_rcspp | 150/150 | instances | contrôle indépendant : explorateur écrit à part | audit indépendant | `suivi/Final_Evaluation/evidence/E04_independent_verification.json` | vérifié | — | — |
| audit_depots | 120/120 | instances | contrôle indépendant PL et grand M | audit indépendant | `suivi/Final_Evaluation/evidence/E04_independent_verification.json` | vérifié | — | — |
| m3_cost | 11 250 | jour·km | exemple des dépôts, coût du PL (modèle M2, NET-RESSOURCES) | simplexe GLOP = dual = calcul manuel | `results/v3/abstract/exemples_manuels.json` | vérifié | — | — |
| e2_instances | 1 440 | instances | expérience de testabilité (protocole gelé) |  | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) | — | instances synthétiques |
| e2_lr_r1 | 5,63 | rapport de vraisemblance | T-PE, O-WS contre R1 (médiane) |  | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) | — | — |
| e2_lr_r2 | 2,31 | rapport de vraisemblance | T-PE, O-WS contre R2 (médiane) |  | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) | — | — |
| e2_unsupported_pct | 75,0 | % | chemins efficaces non supportés |  | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) | invisibles à toute somme pondérée | — |
| e1_couples | 1 440 | couples | comparaison d'algorithmes (instance, problème) |  | `results/v2/e1/analysis/summary.json` | confirmatoire (gelé) | — | — |
| res_classables | 9/12 | épisodes | résistance rapportée (≥ 3 critères sur 5) |  | `Data/processed/resistance_summary.json` | vérifié | description, pas une prédiction | — |
| res_tau | 0,8 | τ | accord Arrien / vulgate (n = 5) | τ de Kendall | `Data/processed/resistance_summary.json` | vérifié | — | p = 0.083 |
| hk_min | 8 | jours | Hindou Kouch 327 : calcul minimal (rapporté : 10 j) | distance / vitesse | `results/v3/historical/retrospective_validation.json` | concordance descriptive | — | plage large |
| hk_max | 20 | jours | Hindou Kouch 327 : calcul maximal |  | `results/v3/historical/retrospective_validation.json` | concordance descriptive | — | — |
| gd_speed_lo | 5,2 | km/j | Gédrosie : vitesse implicite des 60 jours | distance / 60 | `results/v3/historical/retrospective_validation.json` | désaccord | — | Pura non localisée |
| gd_speed_hi | 6,5 | km/j | Gédrosie : vitesse implicite (borne haute) |  | `results/v3/historical/retrospective_validation.json` | désaccord | — | — |
| enr_alt_points | 5/43 | points | écart d'altitude point – maille POWER ≥ 500 m | Copernicus DEM contre altitude de la maille MERRA-2 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | les cols sont mal résolus par la maille | — |
| enr_alt_max | 1 631 | m | écart d'altitude maximal |  | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | — | — |
| enr_heat_corr | 126 | mois-points | alertes chaleur après correction d'altitude | gradient −6,5 °C/km (sensibilité −5 à −8) | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | à comparer aux 116 alertes sans correction | gradient de l'atmosphère type : hypothèse déclarée |
| enr_era5_points | 15 | points | contrôle croisé ERA5 (Open-Meteo, 1991–2020) |  | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | — | — |
| enr_era5_abs | 1,65 | °C | écart absolu moyen ERA5 – POWER (moyenne des maxima) | moyenne sur 15 points × 12 mois | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | incertitude du climat MODERNE | deux réanalyses ; aucune n'est le climat antique |
| enr_awmc_10km | 3/15 | étapes | étapes à moins de 10 km d'une eau intérieure AWMC | polygones dérivés du Barrington Atlas | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) | — | indication géographique, pas une preuve d'eau disponible |
| bema_calc | 12/17 | segments | distances des bématistes rattachées à deux lieux localisés | Pleiades ; orthodromie WGS84 | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) | — | extrémités non localisées ou fluviales : non calculées |
| bema_fmin | 0,745 |  | facteur de détour implicite minimal |  | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) | inférieur à 1 : identification ou nombre douteux | — |
| bema_fmax | 2,416 |  | facteur de détour implicite maximal |  | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) | — | — |
| bema_in_range | 4/12 | segments | segments compatibles avec f ∈ [1,2 ; 1,5] |  | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) | le texte transmis n'étaye que partiellement la plage du protocole | — |
| r5_coders | 2 | codeurs | double codage aveugle de R5 (agents d'IA) |  | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) | — | codeurs non humains : mesure surtout la clarté de l'échelle |
| r5_kappa_min | 1,0 |  | κ pondéré minimal (codeurs contre origine et entre eux) | poids quadratiques | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) | — | — |
| r5_extracts | 24/24 | extraits | extraits des codeurs vérifiés mot pour mot |  | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) | — | — |
| ext_obs | 18 | observations | observations retenues pour 4 épisodes ajoutés | extraits vérifiés mot pour mot | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) | — | relevé par un agent d'IA |
| ext_classables | 13/16 | épisodes | épisodes classables sur 16 | SMAA-2, même graine | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) | — | les résultats à 12 épisodes ne sont pas modifiés |
| ext_tau | 0,889 |  | τ de Kendall : ordre des 12 épisodes avant / après extension |  | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) | classement stable | — |
| equip_rows | 122 | mentions | mentions d'équipement, bêtes, chariots et vivres (extraits vérifiés ; 101 chiffrées) | relevé puis vérification mécanique | `Data/metadata/army_equipment_observations.csv` | amélioration (descriptive, hors protocole) | — | descriptif |
| carto_located | 24/25 | épisodes | épisodes datés localisés sur la carte (Pleiades) | requêtes Cypher de l'espace historique | `Data/processed/cartographie/historique_instantane.json` | vérifié | le Rocher sogdien, non localisé, n'est pas placé | — |
| carto_routes | 5 | itinéraires | itinéraires décrits par les sources (Route) |  | `Data/processed/cartographie/historique_instantane.json` | vérifié | — | segments schématiques, tracé inconnu |
| carto_legs | 14 | tronçons | tronçons des itinéraires décrits (Leg) |  | `Data/processed/cartographie/historique_instantane.json` | vérifié | — | — |
| carto_segments | 22/24 | segments | segments narratifs entre deux épisodes localisés |  | `Data/processed/cartographie/historique_instantane.json` | vérifié | — | les autres ne sont pas tracés |
| civil_cas | 256 | cas | quatre scénarios, quatre mois et seize réglages | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| civil_points | 87 | points | fronts de base | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| civil_inf | 68 | cas | absence de chemin | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_inf | 0 | cas | S1 sans chemin | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_scip | 47/47 | accords | S1 janvier et juillet | PLNE à budget fixé | `results/geo/confirmatoire/S1/resultats.json` | contrôle | — | instance réduite |
| S1_min | 82 | j | S1 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_max | 126 | j | S1 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_T | 99 | j | S1, mois 1, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_E_j | 34,29 | j exposés | S1, mois 1, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_km | 2361,9 | km | S1, mois 1, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_points | 5 | solutions | S1, mois 1, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_part_hyp | 63,08 | % | S1, mois 1, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_min_E_j | 12,19 | j exposés | S1, mois 1, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_1_dernier_T | 103 | j | S1, mois 1, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_T | 98 | j | S1, mois 4, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_E_j | 56,64 | j exposés | S1, mois 4, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_km | 2345,5 | km | S1, mois 4, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_points | 5 | solutions | S1, mois 4, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_part_hyp | 48,34 | % | S1, mois 4, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_min_E_j | 44,0 | j exposés | S1, mois 4, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_4_dernier_T | 106 | j | S1, mois 4, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_T | 98 | j | S1, mois 7, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_E_j | 98,0 | j exposés | S1, mois 7, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_km | 2339,5 | km | S1, mois 7, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_points | 42 | solutions | S1, mois 7, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_part_hyp | 47,57 | % | S1, mois 7, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_min_E_j | 11,41 | j exposés | S1, mois 7, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_7_dernier_T | 180 | j | S1, mois 7, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_T | 98 | j | S1, mois 10, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_E_j | 9,44 | j exposés | S1, mois 10, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_km | 2342,9 | km | S1, mois 10, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_points | 3 | solutions | S1, mois 10, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_part_hyp | 47,64 | % | S1, mois 10, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_min_E_j | 0,0 | j exposés | S1, mois 10, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S1_10_dernier_T | 100 | j | S1, mois 10, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S2_inf | 64 | cas | S2 sans chemin | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S2_scip | 0/0 | accords | S2 janvier et juillet | PLNE à budget fixé | `results/geo/confirmatoire/S2/resultats.json` | contrôle | — | instance réduite |
| S3_inf | 0 | cas | S3 sans chemin | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_scip | 2/2 | accords | S3 janvier et juillet | PLNE à budget fixé | `results/geo/confirmatoire/S3/resultats.json` | contrôle | — | instance réduite |
| S3_min | 4 | j | S3 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_max | 5 | j | S3 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_T | 5 | j | S3, mois 1, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_E_j | 0,0 | j exposés | S3, mois 1, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_km | 112,2 | km | S3, mois 1, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_points | 1 | solutions | S3, mois 1, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_part_hyp | 21,68 | % | S3, mois 1, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_min_E_j | 0,0 | j exposés | S3, mois 1, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_1_dernier_T | 5 | j | S3, mois 1, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_T | 5 | j | S3, mois 4, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_E_j | 0,0 | j exposés | S3, mois 4, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_km | 112,2 | km | S3, mois 4, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_points | 1 | solutions | S3, mois 4, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_part_hyp | 21,68 | % | S3, mois 4, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_min_E_j | 0,0 | j exposés | S3, mois 4, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_4_dernier_T | 5 | j | S3, mois 4, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_T | 5 | j | S3, mois 7, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_E_j | 5,0 | j exposés | S3, mois 7, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_km | 112,2 | km | S3, mois 7, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_points | 1 | solutions | S3, mois 7, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_part_hyp | 21,68 | % | S3, mois 7, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_min_E_j | 5,0 | j exposés | S3, mois 7, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_7_dernier_T | 5 | j | S3, mois 7, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_T | 5 | j | S3, mois 10, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_E_j | 0,0 | j exposés | S3, mois 10, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_km | 112,2 | km | S3, mois 10, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_points | 1 | solutions | S3, mois 10, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_part_hyp | 21,68 | % | S3, mois 10, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_min_E_j | 0,0 | j exposés | S3, mois 10, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| S3_10_dernier_T | 5 | j | S3, mois 10, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_inf | 4 | cas | X1 sans chemin | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_scip | 10/10 | accords | X1 janvier et juillet | PLNE à budget fixé | `results/geo/confirmatoire/X1/resultats.json` | contrôle | — | instance réduite |
| X1_min | 38 | j | X1 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_max | 83 | j | X1 extrême sur 64 réglages et mois | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_T | 49 | j | X1, mois 1, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_E_j | 0,0 | j exposés | X1, mois 1, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_km | 1034,3 | km | X1, mois 1, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_points | 1 | solutions | X1, mois 1, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_part_hyp | 100,0 | % | X1, mois 1, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_min_E_j | 0,0 | j exposés | X1, mois 1, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_1_dernier_T | 49 | j | X1, mois 1, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_T | 49 | j | X1, mois 4, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_E_j | 22,58 | j exposés | X1, mois 4, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_km | 1034,3 | km | X1, mois 4, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_points | 1 | solutions | X1, mois 4, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_part_hyp | 100,0 | % | X1, mois 4, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_min_E_j | 22,58 | j exposés | X1, mois 4, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_4_dernier_T | 49 | j | X1, mois 4, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_T | 49 | j | X1, mois 7, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_E_j | 49,0 | j exposés | X1, mois 7, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_km | 1034,3 | km | X1, mois 7, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_points | 9 | solutions | X1, mois 7, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_part_hyp | 100,0 | % | X1, mois 7, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_min_E_j | 33,68 | j exposés | X1, mois 7, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_7_dernier_T | 150 | j | X1, mois 7, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_T | 49 | j | X1, mois 10, base, T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_E_j | 41,99 | j exposés | X1, mois 10, base, E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_km | 1039,3 | km | X1, mois 10, base, km | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_points | 17 | solutions | X1, mois 10, base, points | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_part_hyp | 100,0 | % | X1, mois 10, base, part_hyp | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_min_E_j | 0,0 | j exposés | X1, mois 10, base, min_E_j | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| X1_10_dernier_T | 109 | j | X1, mois 10, base, dernier_T | PD et Dijkstra | `results/geo/confirmatoire/comparaison.csv` | simulation civile | — | graphe discrétisé, climat moderne |
| budget_T | 153 | j | S1 juillet sous plafond de 50 j secs | PD et Dijkstra | `results/geo/confirmatoire/S1/resultats.json` | simulation civile | — | graphe discrétisé, climat moderne |
| budget_E | 46,93 | j | S1 juillet sous plafond de 50 j secs | PD et Dijkstra | `results/geo/confirmatoire/S1/resultats.json` | simulation civile | — | graphe discrétisé, climat moderne |
| budget_wait | 22 | j | S1 juillet sous plafond de 50 j secs | PD et Dijkstra | `results/geo/confirmatoire/S1/resultats.json` | simulation civile | — | graphe discrétisé, climat moderne |
| alx_a1_doc | 20 | jours | Pella → Sestos (334 av. J.-C.) : durée rapportée | Arr. Anab. 1.11.3–5 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_opt | 17 | jours | Pella → Sestos (334 av. J.-C.) : optimum (a), 30 km/j, mois documenté | front de Pareto exact, arrivée la plus rapide | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_km | 542 | km | Pella → Sestos (334 av. J.-C.) : longueur du tracé (a) | segments GeoSegment | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_gap | 18 | % | Pella → Sestos (334 av. J.-C.) : écart (c) / (a) | (jours documentés − T(a)) / T(a) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_sol | 27,1 | km/j | Pella → Sestos (334 av. J.-C.) : vitesse au sol | longueur de (a) / jours documentés | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | tracé réel inconnu |
| alx_a1_p20 | 26 | jours | Pella → Sestos (334 av. J.-C.) : optimum (a) au rythme de base de 20 km/j | Armée chargée (20 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_p12 | 47 | jours | Pella → Sestos (334 av. J.-C.) : optimum (a) au rythme de base de 12 km/j | Convoi lourd (12 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_base | 26 | km/j | Pella → Sestos (334 av. J.-C.) : rythme de base équivalent sur route plate | plus grand rythme (6 à 40 km/j) pour lequel T(a) ≥ durée documentée | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_doc | 20 | jours | Babylone → Suse (331 av. J.-C.) : durée rapportée | Arr. Anab. 3.16.7 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_opt | 16 | jours | Babylone → Suse (331 av. J.-C.) : optimum (a), 30 km/j, mois documenté | front de Pareto exact, arrivée la plus rapide | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_km | 396 | km | Babylone → Suse (331 av. J.-C.) : longueur du tracé (a) | segments GeoSegment | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_gap | 25 | % | Babylone → Suse (331 av. J.-C.) : écart (c) / (a) | (jours documentés − T(a)) / T(a) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_sol | 19,8 | km/j | Babylone → Suse (331 av. J.-C.) : vitesse au sol | longueur de (a) / jours documentés | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | tracé réel inconnu |
| alx_a2_p20 | 24 | jours | Babylone → Suse (331 av. J.-C.) : optimum (a) au rythme de base de 20 km/j | Armée chargée (20 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_p12 | 41 | jours | Babylone → Suse (331 av. J.-C.) : optimum (a) au rythme de base de 12 km/j | Convoi lourd (12 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_base | 25 | km/j | Babylone → Suse (331 av. J.-C.) : rythme de base équivalent sur route plate | plus grand rythme (6 à 40 km/j) pour lequel T(a) ≥ durée documentée | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_doc | 16 | jours | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : durée rapportée | Diod. 17.83.1 ; Curt. 7.3.22 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_opt | 18 | jours | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : optimum (a), 30 km/j, mois documenté | front de Pareto exact, arrivée la plus rapide | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_km | 208 | km | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : longueur du tracé (a) | segments GeoSegment | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_gap | -11 | % | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : écart (c) / (a) | (jours documentés − T(a)) / T(a) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_sol | 13,0 | km/j | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : vitesse au sol | longueur de (a) / jours documentés | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | tracé réel inconnu |
| alx_a3p_p20 | 28 | jours | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : optimum (a) au rythme de base de 20 km/j | Armée chargée (20 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_p12 | 46 | jours | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : optimum (a) au rythme de base de 12 km/j | Convoi lourd (12 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_base | 36 | km/j | Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329) : rythme de base équivalent sur route plate | plus grand rythme (6 à 40 km/j) pour lequel T(a) ≥ durée documentée | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_doc | 10 | jours | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : durée rapportée | Arr. Anab. 4.22.3–4 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_opt | 9 | jours | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : optimum (a), 30 km/j, mois documenté | front de Pareto exact, arrivée la plus rapide | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_km | 208 | km | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : longueur du tracé (a) | segments GeoSegment | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_gap | 11 | % | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : écart (c) / (a) | (jours documentés − T(a)) / T(a) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_sol | 20,8 | km/j | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : vitesse au sol | longueur de (a) / jours documentés | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | tracé réel inconnu |
| alx_a3e_p20 | 14 | jours | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : optimum (a) au rythme de base de 20 km/j | Armée chargée (20 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_p12 | 23 | jours | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : optimum (a) au rythme de base de 12 km/j | Convoi lourd (12 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3e_base | 29 | km/j | Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327) : rythme de base équivalent sur route plate | plus grand rythme (6 à 40 km/j) pour lequel T(a) ≥ durée documentée | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_doc | 60 | jours | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : durée rapportée | Arr. Anab. 6.24.1 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_opt | 12 | jours | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : optimum (a), 30 km/j, mois documenté | front de Pareto exact, arrivée la plus rapide | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_km | 281 | km | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : longueur du tracé (a) | segments GeoSegment | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | A4 : arrivée = point de région |
| alx_a4_gap | 400 | % | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : écart (c) / (a) | (jours documentés − T(a)) / T(a) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_sol | — | km/j | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : vitesse au sol | longueur de (a) / jours documentés | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | tracé réel inconnu |
| alx_a4_p20 | 18 | jours | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : optimum (a) au rythme de base de 20 km/j | Armée chargée (20 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_p12 | 30 | jours | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : optimum (a) au rythme de base de 12 km/j | Convoi lourd (12 km/j) | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a4_base | — | km/j | Gédrosie, Ora (≈ Rhambakia) → Pura (325) : rythme de base équivalent sur route plate | plus grand rythme (6 à 40 km/j) pour lequel T(a) ≥ durée documentée | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_b_opt | 18 | jours | A1 : optimum par les étapes documentées (b) | réseau par couches | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_b_km | 541 | km | A1 : longueur de (b) |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a1_trace_pct | -0,1 | % | A1 : écart de longueur (b) / (a) |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | le choix de route n'explique pas l'écart de durée | — |
| alx_a3p_doc_var | 17 | jours | A3 (329) : durée rapportée, variante | Diod. 17.83.1 ; Curt. 7.3.22 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_strict_T | 39 | jours | A3 (329) : optimum en avril sous fermeture stricte des cols | col enneigé au-dessus de 2 200 m fermé | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | incompatible avec les 16 à 17 jours rapportés | durées de 329 déjà utilisées pour caler un facteur de neige (ancien protocole) |
| alx_a3p_strict_km | 601 | km | A3 (329) : détour sous fermeture stricte |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_strict_wait | 13 | jours | A3 (329) : attente sous fermeture stricte |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a3p_strict_none | 3/12 | mois | A3 (329) : mois de départ sans aucun trajet sous fermeture stricte | horizon de 60 jours | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_front | 9 | points | A2, novembre : front de Pareto (durée, jours secs) | exact | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_supported | 4/9 | points | A2 : points supportés (somme pondérée) | enveloppe convexe exacte = programme linéaire | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_unsupported | 5/9 | points | A2 : points non supportés | aucune pondération ne les atteint ; l'ε-contrainte les atteint tous | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_u_T | 38 | jours | A2 : premier compromis non supporté, durée |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_u_E | 8,0 | jours secs | A2 : premier compromis non supporté, exposition |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_fast_E | 13,47 | jours secs | A2 : exposition du trajet le plus rapide |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_cap_T | 47 | jours | A2 : plafond de 0,5 jour sec, durée | ε-contrainte | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_cap_km | 432 | km | A2 : plafond de 0,5 jour sec, longueur (autre route) |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_a2_cap_wait | 30 | jours | A2 : plafond de 0,5 jour sec, attente |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | l'attente est gratuite dans le modèle | — |
| alx_a2_cap_E | 0,47 | jours secs | A2 : plafond de 0,5 jour sec, exposition |  | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| alx_neo4j_nodes | 28 177 | nœuds | nœuds ajoutés par la comparaison des tronçons | inventaire restreint ALX-/AX | `results/alexandre/synthese.json` | vérifié | — | — |
| alx_steps | 99 711 | étapes | étapes GEO_STEP des quatre réseaux de tronçons |  | `results/alexandre/synthese.json` | vérifié | — | — |
| alx_solutions | 89 | solutions | solutions réécrites dans Neo4j (GeoSolution ALX-) |  | `results/alexandre/synthese.json` | vérifié | — | — |
| alx_equiv_ok | 144/144 | cas | solveur vectorisé = programmation dynamique de référence | mêmes points, itinéraires, départs et attentes | `results/alexandre/evidence/equivalence_front_couches_20261223.log` | vérifié | — | — |
| alx_equiv_speedup | 19 | fois | accélération du solveur vectorisé | temps cumulé des 144 cas | `results/alexandre/evidence/equivalence_front_couches_20261223.log` | mesuré | — | dépend de la machine |
| camp_etapes | 34 | étapes | ordre documenté d'Ilion (334) à Babylone (323) | Babylone deux fois (331 et 323) | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_lieux | 33 | lieux | lieux distincts de la campagne | épisodes Neo4j et villes nommées par Arrien | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | Malles, Hyphase et Pura : points de peuple, de fleuve ou de région |
| camp_villes | 27 | villes | villes de l'ordre libre | batailles et Hyphase retirées | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_traj_j | 657 | jours | trajectoire documentée, 30 km/j | plus courts chemins sur le relief continu | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | sièges et séjours non comptés |
| camp_traj_km | 15 539 | km | trajectoire documentée |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_phases_j | 636 | jours | meilleur ordre, bornes imposées respectées | énumération exacte par phase | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_prix_j | 20 | jours | marche en plus pour l'ordre suivi |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_prix_pct | 3,2 | % | marche en plus pour l'ordre suivi |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_libre_doc_j | 623 | jours | mêmes villes dans l'ordre suivi |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_libre_opt_j | 552 | jours | meilleur ordre sans contrainte (borne) | PLNE exacte, coupes de Dantzig, Fulkerson et Johnson | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | ignore ennemis, chronologie et saisons |
| camp_libre_gain_j | 71 | jours | gain de la borne sur l'ordre suivi |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_libre_gain_pct | 12,8 | % | gain de la borne sur l'ordre suivi |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_libre_km | 13 058 | km | meilleur ordre sans contrainte |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_inverse_j | 0,1 | jour | même boucle dans l'autre sens |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | le sens de la boucle est indifférent | — |
| camp_p4_rang | 28/362880 | rang | Haute-Asie (330–326) : rang de l'ordre suivi | énumération de tous les ordres | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_p4_ordres | 362 880 | ordres | Haute-Asie : ordres possibles des 9 villes |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_p4_ecart_j | 15,6 | jours | Haute-Asie : écart au meilleur ordre |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | double traversée de l'Hindou Kouch | — |
| camp_p2_rang | 11/120 | rang | Levant et Égypte (333–331) : rang de l'ordre suivi | énumération de tous les ordres | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_p2_ordres | 120 | ordres | Levant et Égypte : ordres possibles des 5 villes |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_p2_ecart_j | 4,8 | jours | Levant et Égypte : écart au meilleur ordre |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | modèle sans ennemi : le siège de Gaza n'est pas compté |
| camp_phases_opt | 3/5 | phases | phases où l'ordre pouvait varier, ordre suivi optimal à 0,1 % |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_phases_var | 5 | phases | phases où l'ordre des villes pouvait varier |  | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) | — | — |
| camp_res_max | 1,8 | % | écart entre mailles de 1′ et de 2′ (huit paires) |  | `results/alexandre/campagne/synthese.json` | contrôle | — | — |
| camp_desert_meme | 6/6 | phases | sensibilité : déserts deux fois plus lents, même meilleur ordre |  | `results/alexandre/campagne/synthese.json` | contrôle | — | — |
| tests_passed | 571 | tests | suite complète | python -m pytest tests dashboard/tests | `results/final/evidence/pytest_final.log` | exécuté | — | des tests verts n'excluent pas toute erreur |
| tests_failed | 0 | tests | suite complète |  | `results/final/evidence/pytest_final.log` | exécuté | — | — |
| tests_skipped | 0 | tests | suite complète |  | `results/final/evidence/pytest_final.log` | exécuté | — | — |
| tests_total | 571 | tests | suite complète |  | `results/final/evidence/pytest_final.log` | exécuté | — | — |

## 6. Structure recommandée (A1 paysage, 841 × 594 mm, trois colonnes, fond blanc ou ivoire)
Le poster livré (`poster.pdf`) suit l'ordre : en-tête avec les logos officiels de l'ESSAI et de l'Université de
Carthage (`assets/`), bandeau de six chiffres clés et chaîne fonctionnelle (Neo4j → Cypher → Python → solveurs →
Streamlit) ; sections numérotées dans l'ordre de lecture : à gauche, 1 contexte, problématique et objectifs, 2 données
et sources, 3 graphe de connaissances (`figures/neo4j/schema_experimental.png`) et mise à jour dynamique ; au centre,
4 modèles M1 à M4 (`figures/modeles/v3_abstrait_M1_reseau_front.png`) et 5 validation numérique ; à droite, 6 toute la
campagne (`figures/alexandre/campagne_ordre.png` : mêmes trois traits et mêmes couleurs que la carte résumée du tableau
de bord ; légende, verdict, trois chiffres) et 7 tableau de bord (`figures/dashboard/tableau_de_bord_campagne.png`) ;
en bas, 8 conclusion et limites, références numérotées (citées [n] dans le texte, toutes dans
`references/references.bib` ou les fichiers bruts) et code QR du dépôt.
Autre organisation possible :
1. **Problématique**, avec la chaîne de preuve en bandeau (`figures/couplage/couplage.png`).
2. **Données et contraintes** : sources vérifiées, climat moderne déclaré, contraintes physiques adaptant la
   réglementation (`figures/historique/v3_historique_climat_moderne.png`).
3. **Neo4j et Cypher** : schéma réel (`figures/neo4j/schema_experimental.png`), une requête Q33, et les comptes.
4. **Modélisation** : trois blocs d'équations (`05_Mathematical_Models.md`).
5. **Couplage fonctionnel** : étapes exécutées, mise à jour dynamique.
6. **Résultats** : A/B/C (`figures/experiences/abc_comparaison.png`), front M1, PL et dual (M2), banc d'essai.
7. **Tableau de bord** : `figures/dashboard/16_decision.png` et `17_couplage.png`.
7 bis. **Cartographie** (page « Cartographie et trajectoires » du tableau de bord, en onglets) :
   - onglet « Carte historique », descriptif : carte en relief (`figures/cartographie/carte_historique_relief.png`,
     ou `carte_relief_hydrographie.png`) : 24 épisodes localisés sur 25, numérotés
     dans l'ordre chronologique et colorés par période, 5 itinéraires décrits avec le sens de leurs
     tronçons, segments **schématiques**, incertitudes de localisation ; capture `figures/dashboard/18_cartographie.png` ;
   - onglet « Vue d'ensemble des 19 réseaux » : solutions calculées par les solveurs
     (`figures/cartographie/solutions_abstraites_19_reseaux.png`, capture `18_cartographie_vue_ensemble.png`) ;
   - onglet « Réseau expérimental », les trajectoires calculées sur réseau abstrait (`figures/cartographie/trajectoires_reseau_abstrait.png`,
     `front_pareto_solutions.png`) ;
   - preuve du couplage dynamique : `figures/cartographie/avant_apres_neo4j.png`, et les captures
     `figures/dashboard/18_cartographie_neo4j_avant.png` / `18_cartographie_neo4j_apres.png` ;
   - carte historique : couleur = période (334–333 bleu nuit, 332–331 violet, 330–328 framboise, 327–326 orange,
     325–323 ocre) ; tirets foncés = itinéraires décrits ; pointillés = ordre chronologique (lien, pas un tracé) ;
   - réseaux abstraits : rouge = durée minimale ; vert = déficit minimal ; orange = point choisi du front ;
     gris = arc non sélectionné ; rouge foncé = arc fermé ; ardoise = référence (avant / après) ;
   - versions vectorielles (SVG, PDF) à côté de chaque PNG. Ne jamais superposer une trajectoire calculée à la carte
     historique.
8. **Validation** : tableau de concordance (`10_Validation.md`).
9. **Conclusion et limites** (`11_Conclusions_and_Limitations.md`) ; bibliographie compacte (`12_Bibliography.md`).

Les textes prêts à intégrer sont dans `13_Poster_Ready_Content.md`. Les éléments obsolètes à exclure sont dans
`14_Information_Verification.md`.
