# 14. Vérification des chiffres et éléments obsolètes

Chaque valeur est recalculée par `src/evaluation/final_numbers.py` au moment de la construction ; le test
`tests/test_poster_package.py` vérifie que `key_numbers.csv` correspond au recalcul.

| Clé | Valeur | Source | Statut |
|---|---|---|---|
| raw_files | 278 | `results/key_numbers.json` | vérifié (SHA-256, test) |
| sources_downloaded | 29 | `results/key_numbers.json` | vérifié |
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
| neo4j_nodes | 10 974 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_rels | 38 299 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_exp_nodes | 701/10974 | `neo4j/validation/validation_report.json` | vérifié |
| neo4j_checks_ok | 15/15 | `neo4j/validation/validation_report.json` | vérifié |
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
| tests_passed | 336 | `results/final/evidence/pytest_final.log` | exécuté |
| tests_failed | 0 | `results/final/evidence/pytest_final.log` | exécuté |
| tests_skipped | 0 | `results/final/evidence/pytest_final.log` | exécuté |

## Éléments obsolètes à exclure
| Élément | Raison | Action |
|---|---|---|
| poster/poster.pdf (dépôt) | poster initial : problématique « conquérant optimal ? », sans auteurs ni couplage | exclure |
| Poster_Package_V3/, Poster_Package_Final/ | antérieurs au couplage Neo4j–solveurs et à l'expérience A/B/C | exclure |
| 10 268 / 10 273 nœuds ; 35 552 / 35 571 relations | comptes avant l'import des réseaux expérimentaux | remplacer par les comptes actuels |
| « 183 tests » | compte avant les tests du couplage et du rapport | remplacer par le compte actuel |
| « démonstrations sur un réseau figé de 4 nœuds » | la page d'aide à la décision lit 19 réseaux dans Neo4j | remplacer |
| « l'ε-contrainte atteint tout le front » ; « incertitude réaliste » | affirmations fausses du rapport initial | ne jamais reprendre |
| carte avec segments entre lieux réels | contraire à la règle : aucun itinéraire tracé sur une géographie réelle | exclure |
| T2M_MAX comme température maximale | maximum absolu ; la moyenne des maxima journaliers est utilisée | exclure |
