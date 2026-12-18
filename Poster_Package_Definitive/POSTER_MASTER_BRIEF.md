# POSTER MASTER BRIEF — dossier définitif

Ce document est **autonome** : il suffit pour concevoir un poster A1 scientifiquement correct sans accéder au dépôt.
Il ne contient pas le poster. Tous les chiffres sont recalculés depuis les fichiers (`src/evaluation/final_numbers.py`).

## 1. Identité
- **Titre** : Aide à la navigation terrestre par la recherche opérationnelle
- **Sous-titre** : Alexandre le Grand (334–323 av. J.-C.) : graphes de connaissances, climat et optimisation multicritère.
- **Auteur** : Fedi Jouili — 2e année, groupe A.
- **Établissement** : École Supérieure de la Statistique et de l'Analyse de l'Information (ESSAI) — Université de
  Carthage.
- **Encadrement** : ne rien mentionner.
- **Logos** : ESSAI et Université de Carthage à ajouter ; ils ne sont pas dans le dépôt (voir `assets/README.md`).

## 2. Problématique (formulation de travail, sous réserve de validation par l'enseignant)
> Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin d'éclairer la prise de décision ?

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
- **Historique** : sources antiques lues, descriptif et rétrospectif. Aucun classement de cible, aucun itinéraire
  militaire optimisé.
- **Climat moderne** : NASA POWER 2001–2025, approximation déclarée.
- **Expérimental abstrait** : réseaux S, A, B, N07…, sans lieu réel ; toutes les optimisations y tournent.
- **Synthétique** : comparaison d'algorithmes et expérience de testabilité sur instances générées (protocoles gelés).

## 5. Chiffres clés (à utiliser tels quels)
| Clé | Valeur | Unité | Contexte | Méthode | Fichier source | Statut | Interprétation | Limite |
|---|---|---|---|---|---|---|---|---|
| raw_files | 278 | fichiers | données brutes téléchargées | inventaire de Data/raw | `results/key_numbers.json` | vérifié (SHA-256, test) | toutes les sources brutes sont journalisées | — |
| sources_downloaded | 29 | sources | sources distinctes téléchargées | journal des téléchargements | `results/key_numbers.json` | vérifié | — | — |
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
| neo4j_nodes | 10 974 | nœuds | graphe Neo4j complet | MATCH (n) RETURN count(n) | `neo4j/validation/validation_report.json` | vérifié | — | — |
| neo4j_rels | 38 299 | relations | graphe Neo4j complet | MATCH ()-[r]->() RETURN count(r) | `neo4j/validation/validation_report.json` | vérifié | — | — |
| neo4j_exp_nodes | 701/10974 | nœuds | réseaux expérimentaux (Network, Net*) | comptes par étiquette | `neo4j/validation/validation_report.json` | vérifié | espace expérimental séparé de l'historique | — |
| neo4j_checks_ok | 15/15 | contrôles | validation avec réimport | tools/neo4j_validate.py --reimport | `neo4j/validation/validation_report.json` | vérifié | comptes base = fichiers, provenance, idempotence, séparation | — |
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
| tests_passed | 336 | tests | suite complète | python -m pytest tests dashboard/tests | `results/final/evidence/pytest_final.log` | exécuté | — | des tests verts n'excluent pas toute erreur |
| tests_failed | 0 | tests | suite complète |  | `results/final/evidence/pytest_final.log` | exécuté | — | — |
| tests_skipped | 0 | tests | suite complète |  | `results/final/evidence/pytest_final.log` | exécuté | — | — |

## 6. Structure recommandée (A1 paysage, 841 × 594 mm, trois colonnes, fond blanc ou ivoire)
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
