# 14. Vérification des chiffres et éléments obsolètes

Chaque valeur est recalculée par `src/evaluation/final_numbers.py` au moment de la construction ; le test
`tests/test_poster_package.py` vérifie que `key_numbers.csv` correspond au recalcul.

| Clé | Valeur | Source | Statut |
|---|---|---|---|
| raw_files | 561 | `results/key_numbers.json` | vérifié localement |
| raw_conformes | 558/561 | `results/final/evidence/controle_ro.json` | vérifié |
| sources_downloaded | 37 | `results/key_numbers.json` | vérifié |
| observations_total | 220 | `Data/processed/availability_v2_summary.json` | vérifié |
| observations_retenues | 214/220 | `Data/processed/availability_v2_summary.json` | vérifié |
| army_rows | 16 | `Data/metadata/army_strength.csv` | vérifié |
| supply_rows | 19 | `Data/metadata/supply_observations.csv` | vérifié |
| weather_rows | 15 | `Data/metadata/weather_observations.csv` | vérifié |
| param_rows | 22 | `Data/metadata/logistics_parameters.csv` | vérifié |
| climate_points | 43 | `Data/processed/climate_monthly.csv` | vérifié |
| climate_alerts | 152 | `Data/processed/climate_alerts.csv` | vérifié |
| heat_alerts | 116 | `Data/processed/climate_alerts.csv` | vérifié |
| tmax_gap | 9,0 | `Data/processed/climate_monthly.csv` | vérifié |
| neo4j_nodes | 117 980 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_rels | 400 808 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_exp_nodes | 701/117980 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_checks_ok | 18/18 | `neo4j/validation/validation_report.json` | vérifié |
| cypher_queries | 35 | `src/graphs/queries.py` | exécutées par la validation |
| networks | 19 | `Data/experimental/networks/manifest.json` | vérifié |
| abc_cases | 76 | `results/final/summary.json` | confirmatoire |
| abc_bc_equal | 76/76 | `results/final/abc.csv` | confirmatoire |
| abc_a_announced | 72/76 | `results/final/abc.csv` | confirmatoire |
| abc_a_unrealizable | 11/72 | `results/final/abc.csv` | confirmatoire |
| abc_a_violations | 14 | `results/final/abc.csv` | confirmatoire |
| abc_a_delay_max | 14 | `results/final/abc.csv` | confirmatoire |
| abc_extract_files_ms | 0,8 | `results/final/abc.csv` | mesuré |
| abc_extract_cypher_ms | 230,7 | `results/final/abc.csv` | mesuré |
| abc_labeling_milp | 58/58 | `results/final/abc.csv` | confirmatoire |
| abc_milp_disagree | 0/58 | `results/final/abc.csv` | confirmatoire |
| abc_milp_optimal | 50/76 | `results/final/abc.csv` | confirmatoire |
| abc_milp_infeasible | 8/76 | `results/final/abc.csv` | confirmatoire |
| abc_milp_timeouts | 18/76 | `results/final/abc.csv` | confirmatoire |
| abc_a_unreal_winter | 7/17 | `results/final/abc.csv` | confirmatoire |
| abc_a_unreal_other | 0/51 | `results/final/abc.csv` | confirmatoire |
| abc_a_permanent | 4/72 | `results/final/abc.csv` | confirmatoire |
| abc_a_food | 4/11 | `results/final/abc.csv` | confirmatoire |
| abc_b_infeasible_a_feasible | 4/76 | `results/final/abc.csv` | confirmatoire |
| dyn_ok | 7/7 | `results/final/dynamique.json` | confirmatoire |
| dyn_total | 7 | `results/final/dynamique.json` | confirmatoire |
| dyn_avant_j | 6 | `results/final/summary.json` | confirmatoire |
| dyn_ferme_j | 10 | `results/final/summary.json` | confirmatoire |
| dyn_restaure_j | 6 | `results/final/summary.json` | confirmatoire |
| bench_cases | 100 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_feasible | 92/100 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_lab_milp | 83/83 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_milp_timeouts | 17/100 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_verified | 99/100 | `results/final/banc_rcspp.csv` | confirmatoire |
| compl_cases | 19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| compl_confirmed | 19/19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| compl_disagree | 0/19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| compl_milp_concluded | 19/19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| compl_milp_under_120 | 15/19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| compl_exh_concluded | 17/19 | `results/final/complement_non_conclus.csv` | complémentaire (hors protocole) |
| bench_exh_run | 56/100 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_exh_cap | 44/100 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_lab_exh | 56/56 | `results/final/banc_rcspp.csv` | confirmatoire |
| bench_dep_cases | 50 | `results/final/banc_depots.csv` | confirmatoire |
| bench_dep_feasible | 32/50 | `results/final/banc_depots.csv` | confirmatoire |
| bench_dep_bigm | 32/32 | `results/final/banc_depots.csv` | confirmatoire |
| bench_dep_dual | 32/32 | `results/final/banc_depots.csv` | confirmatoire |
| v3_rcspp_agree | 300/300 | `results/v3/abstract/banc_rcspp.csv` | vérifié |
| v3_dep_agree | 60/60 | `results/v3/abstract/banc_depots.csv` | vérifié |
| audit_rcspp | 150/150 | `suivi/Final_Evaluation/evidence/E04_independent_verification.json` | vérifié |
| audit_depots | 120/120 | `suivi/Final_Evaluation/evidence/E04_independent_verification.json` | vérifié |
| m3_cost | 11 250 | `results/v3/abstract/exemples_manuels.json` | vérifié |
| e2_instances | 1 440 | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) |
| e2_lr_r1 | 5,63 | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) |
| e2_lr_r2 | 2,31 | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) |
| e2_unsupported_pct | 75,0 | `results/v2/e2/analysis/summary.json` | confirmatoire (gelé) |
| e1_couples | 1 440 | `results/v2/e1/analysis/summary.json` | confirmatoire (gelé) |
| res_classables | 9/12 | `Data/processed/resistance_summary.json` | vérifié |
| res_tau | 0,8 | `Data/processed/resistance_summary.json` | vérifié |
| hk_min | 8 | `results/v3/historical/retrospective_validation.json` | concordance descriptive |
| hk_max | 20 | `results/v3/historical/retrospective_validation.json` | concordance descriptive |
| gd_speed_lo | 5,2 | `results/v3/historical/retrospective_validation.json` | désaccord |
| gd_speed_hi | 6,5 | `results/v3/historical/retrospective_validation.json` | désaccord |
| enr_alt_points | 5/43 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| enr_alt_max | 1 631 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| enr_heat_corr | 126 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| enr_era5_points | 15 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| enr_era5_abs | 1,65 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| enr_awmc_10km | 3/15 | `Data/processed/climate_geography_enrichment_summary.json` | amélioration (descriptive, hors protocole) |
| bema_calc | 12/17 | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) |
| bema_fmin | 0,745 | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) |
| bema_fmax | 2,416 | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) |
| bema_in_range | 4/12 | `Data/processed/bematist_detour.csv` | amélioration (descriptive, hors protocole) |
| r5_coders | 2 | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) |
| r5_kappa_min | 1,0 | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) |
| r5_extracts | 24/24 | `Data/processed/r5_double_coding.csv` | amélioration (descriptive, hors protocole) |
| ext_obs | 18 | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) |
| ext_classables | 13/16 | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) |
| ext_tau | 0,889 | `Data/processed/resistance_extension/` | amélioration (descriptive, hors protocole) |
| equip_rows | 122 | `Data/metadata/army_equipment_observations.csv` | amélioration (descriptive, hors protocole) |
| carto_located | 24/25 | `Data/processed/cartographie/historique_instantane.json` | vérifié |
| carto_routes | 5 | `Data/processed/cartographie/historique_instantane.json` | vérifié |
| carto_legs | 14 | `Data/processed/cartographie/historique_instantane.json` | vérifié |
| carto_segments | 22/24 | `Data/processed/cartographie/historique_instantane.json` | vérifié |
| civil_cas | 256 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| civil_points | 87 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| civil_inf | 68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_inf | 0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_scip | 47/47 | `results/geo/confirmatoire/S1/resultats.json` | contrôle |
| S1_min | 82 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_max | 126 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_T | 99 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_E_j | 34,29 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_km | 2361,9 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_points | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_part_hyp | 63,08 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_min_E_j | 12,19 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_1_dernier_T | 103 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_T | 98 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_E_j | 56,64 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_km | 2345,5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_points | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_part_hyp | 48,34 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_min_E_j | 44,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_4_dernier_T | 106 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_T | 98 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_E_j | 98,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_km | 2339,5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_points | 42 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_part_hyp | 47,57 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_min_E_j | 11,41 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_7_dernier_T | 180 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_T | 98 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_E_j | 9,44 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_km | 2342,9 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_points | 3 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_part_hyp | 47,64 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S1_10_dernier_T | 100 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S2_inf | 64 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S2_scip | 0/0 | `results/geo/confirmatoire/S2/resultats.json` | contrôle |
| S3_inf | 0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_scip | 2/2 | `results/geo/confirmatoire/S3/resultats.json` | contrôle |
| S3_min | 4 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_max | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_km | 112,2 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_part_hyp | 21,68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_1_dernier_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_km | 112,2 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_part_hyp | 21,68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_4_dernier_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_E_j | 5,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_km | 112,2 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_part_hyp | 21,68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_min_E_j | 5,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_7_dernier_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_km | 112,2 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_part_hyp | 21,68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| S3_10_dernier_T | 5 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_inf | 4 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_scip | 10/10 | `results/geo/confirmatoire/X1/resultats.json` | contrôle |
| X1_min | 38 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_max | 83 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_km | 1034,3 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_part_hyp | 100,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_1_dernier_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_E_j | 22,58 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_km | 1034,3 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_points | 1 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_part_hyp | 100,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_min_E_j | 22,58 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_4_dernier_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_E_j | 49,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_km | 1034,3 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_points | 9 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_part_hyp | 100,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_min_E_j | 33,68 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_7_dernier_T | 150 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_T | 49 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_E_j | 41,99 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_km | 1039,3 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_points | 17 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_part_hyp | 100,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_min_E_j | 0,0 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| X1_10_dernier_T | 109 | `results/geo/confirmatoire/comparaison.csv` | simulation civile |
| budget_T | 153 | `results/geo/confirmatoire/S1/resultats.json` | simulation civile |
| budget_E | 46,93 | `results/geo/confirmatoire/S1/resultats.json` | simulation civile |
| budget_wait | 22 | `results/geo/confirmatoire/S1/resultats.json` | simulation civile |
| alx_a1_doc | 20 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_opt | 17 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_km | 542 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_gap | 18 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_sol | 27,1 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_p20 | 26 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_p12 | 47 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_base | 26 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_doc | 20 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_opt | 16 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_km | 396 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_gap | 25 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_sol | 19,8 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_p20 | 24 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_p12 | 41 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_base | 25 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_doc | 16 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_opt | 18 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_km | 208 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_gap | -11 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_sol | 13,0 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_p20 | 28 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_p12 | 46 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_base | 36 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_doc | 10 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_opt | 9 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_km | 208 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_gap | 11 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_sol | 20,8 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_p20 | 14 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_p12 | 23 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3e_base | 29 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_doc | 60 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_opt | 12 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_km | 281 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_gap | 400 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_sol | — | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_p20 | 18 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_p12 | 30 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a4_base | — | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_b_opt | 18 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_b_km | 541 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a1_trace_pct | -0,1 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_doc_var | 17 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_strict_T | 39 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_strict_km | 601 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_strict_wait | 13 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a3p_strict_none | 3/12 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_front | 9 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_supported | 4/9 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_unsupported | 5/9 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_u_T | 38 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_u_E | 8,0 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_fast_E | 13,47 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_cap_T | 47 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_cap_km | 432 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_cap_wait | 30 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_a2_cap_E | 0,47 | `results/alexandre/synthese.json` | exploratoire (conditionnel au modèle) |
| alx_neo4j_nodes | 28 177 | `results/alexandre/synthese.json` | vérifié |
| alx_steps | 99 711 | `results/alexandre/synthese.json` | vérifié |
| alx_solutions | 89 | `results/alexandre/synthese.json` | vérifié |
| alx_equiv_ok | 144/144 | `results/alexandre/evidence/equivalence_front_couches_20261223.log` | vérifié |
| alx_equiv_speedup | 19 | `results/alexandre/evidence/equivalence_front_couches_20261223.log` | mesuré |
| camp_etapes | 34 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_lieux | 33 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_villes | 27 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_traj_j | 657 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_traj_km | 15 539 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_phases_j | 636 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_prix_j | 20 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_prix_pct | 3,2 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_libre_doc_j | 623 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_libre_opt_j | 552 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_libre_gain_j | 71 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_libre_gain_pct | 12,8 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_libre_km | 13 058 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_inverse_j | 0,1 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p4_rang | 28/362880 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p4_ordres | 362 880 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p4_ecart_j | 15,6 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p2_rang | 11/120 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p2_ordres | 120 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_p2_ecart_j | 4,8 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_phases_opt | 3/5 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_phases_var | 5 | `results/alexandre/campagne/synthese.json` | exploratoire (conditionnel au modèle) |
| camp_res_max | 1,8 | `results/alexandre/campagne/synthese.json` | contrôle |
| camp_desert_meme | 6/6 | `results/alexandre/campagne/synthese.json` | contrôle |
| tests_passed | 571 | `results/final/evidence/pytest_final.log` | exécuté |
| tests_failed | 0 | `results/final/evidence/pytest_final.log` | exécuté |
| tests_skipped | 0 | `results/final/evidence/pytest_final.log` | exécuté |
| tests_total | 571 | `results/final/evidence/pytest_final.log` | exécuté |

## Éléments obsolètes à exclure
| Élément | Raison | Action |
|---|---|---|
| poster/poster.pdf (dépôt) | poster initial : problématique « conquérant optimal ? », sans auteurs ni couplage | exclure |
| Poster_Package_V3/, Poster_Package_Final/ | antérieurs au couplage Neo4j–solveurs et à l'expérience A/B/C | exclure |
| 10 268 / 10 273 nœuds ; 35 552 / 35 571 relations | comptes avant l'import des réseaux expérimentaux | remplacer par les comptes actuels |
| « 183 tests » | compte avant les tests du couplage et du rapport | remplacer par le compte actuel |
| « démonstrations sur un réseau figé de 4 nœuds » | la page d'aide à la décision lit 19 réseaux dans Neo4j | remplacer |
| « l'ε-contrainte atteint tout le front » ; « incertitude réaliste » | affirmations fausses du rapport initial | ne jamais reprendre |
| tracé calculé présenté comme historique | la géométrie des simulations civiles est hypothétique | exclure |
| T2M_MAX comme température maximale | maximum absolu ; la moyenne des maxima journaliers est utilisée | exclure |
| poster civil du 19/12 « Voyager dans l'espace d'Alexandre le Grand » | remplacé le 23/12 par le poster « Alexandre le Grand a-t-il choisi le bon trajet ? » | exclure |
| rapport final (reports/final/rapport_final.pdf) | retiré le 23/12 : non demandé ; archivé dans reports/archive_rapport_final_supprime_20261223/ | ne pas citer |
| transport civil présenté comme résultat principal | annexe de validation du solveur depuis le 23/12 ; le poster porte sur l'armée d'Alexandre | exclure du poster |
| « aucun itinéraire militaire n'est optimisé » | restriction levée le 22/12 : comparaison exploratoire, conditionnelle au modèle | remplacer |
| 88 663 nœuds ; 270 628 relations | comptes avant l'import des tronçons d'Alexandre | remplacer par les comptes actuels |
| « rythme de 36 km/j » sans précision (Hindou Kouch, 329) | rythme de base sur route plate ; la vitesse au sol est d'environ 13 km/j | toujours préciser les deux |
