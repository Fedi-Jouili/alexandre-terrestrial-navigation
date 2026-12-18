"""Chiffres du rapport final et du dossier du poster, recalculés depuis les fichiers produits (aucune saisie).

Chaque entrée : valeur, unité, dénominateur, contexte, méthode, fichier source, statut, interprétation, limite.
`compute()` renvoie le dictionnaire complet ; `values()` les seules valeurs (clés utilisées dans le rapport).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _js(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _tests():
    p = ROOT / "results/final/evidence/pytest_final.log"
    txt = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    m = re.findall(r"(\d+) passed", txt)
    f = re.findall(r"(\d+) failed", txt)
    s = re.findall(r"(\d+) skipped", txt)
    return (int(m[-1]) if m else None, int(f[-1]) if f else 0, int(s[-1]) if s else 0)


def compute() -> dict:
    K = {}

    def add(key, valeur, unite, denominateur, contexte, methode, source, statut, interpretation, limite):
        K[key] = dict(valeur=valeur, unite=unite, denominateur=denominateur, contexte=contexte, methode=methode,
                      source=source, statut=statut, interpretation=interpretation, limite=limite)
    kn = _js("results/key_numbers.json")
    av = _js("Data/processed/availability_v2_summary.json")
    add("raw_files", kn["raw_files"], "fichiers", None, "données brutes téléchargées", "inventaire de Data/raw", "results/key_numbers.json",
        "vérifié (SHA-256, test)", "toutes les sources brutes sont journalisées", "—")
    add("sources_downloaded", kn["sources_downloaded"], "sources", None, "sources distinctes téléchargées", "journal des téléchargements",
        "results/key_numbers.json", "vérifié", "", "")
    add("observations_total", av["observations_total"], "observations", None, "observations historiques unifiées",
        "extraits vérifiés dans le chapitre cité", "Data/processed/availability_v2_summary.json", "vérifié",
        "chaque nombre historique a sa preuve textuelle", "une absence de mention n'est pas une absence de fait")
    add("observations_retenues", av["observations_retenues"], "observations", av["observations_total"], "après retrait des doublons",
        "doublons signalés", "Data/processed/availability_v2_summary.json", "vérifié", "", "")
    for key, f, sens in (("army_rows", "army_strength", "effectifs et renforts rapportés"),
                         ("supply_rows", "supply_observations", "observations de ravitaillement"),
                         ("weather_rows", "weather_observations", "épisodes météo rapportés"),
                         ("param_rows", "logistics_parameters", "paramètres de besoins")):
        add(key, len(pd.read_csv(ROOT / f"Data/metadata/{f}.csv")), "lignes", None, sens, "extraits vérifiés",
            f"Data/metadata/{f}.csv", "vérifié", "données descriptives", "n'alimentent aucune optimisation réelle")
    cl = pd.read_csv(ROOT / "Data/processed/climate_monthly.csv")
    al = pd.read_csv(ROOT / "Data/processed/climate_alerts.csv")
    add("climate_points", int(cl.point_id.nunique()), "points", None, "climat moderne NASA POWER 2001–2025",
        "moyenne des maxima journaliers (séries journalières)", "Data/processed/climate_monthly.csv", "vérifié",
        "contexte climatique des étapes", "approximation moderne, pas le climat antique")
    add("climate_alerts", int(len(al)), "mois-points", None, "alertes chaleur, neige, pluie, altitude", "seuils déclarés",
        "Data/processed/climate_alerts.csv", "vérifié", "", "")
    add("heat_alerts", int(al.alerte_chaleur.sum()), "mois-points", None, "alertes chaleur (≥ 35 °C)", "moyenne des maxima journaliers",
        "Data/processed/climate_alerts.csv", "vérifié", "", "le maximum absolu aurait donné 274")
    add("tmax_gap", round(float((cl.tmax_abs_c - cl.tmax_c).mean()), 1), "°C", None, "écart maximum absolu − moyenne des maxima journaliers",
        "moyenne sur 516 mois-points", "Data/processed/climate_monthly.csv", "vérifié", "justifie la correction de variable", "")
    vr = _js("neo4j/validation/validation_report.json")
    nodes, rels = sum(vr["comptes"]["noeuds"].values()), sum(vr["comptes"]["relations"].values())
    exp_nodes = sum(v for k, v in vr["comptes"]["noeuds"].items() if k.startswith("Net") or k == "Network")
    add("neo4j_nodes", nodes, "nœuds", None, "graphe Neo4j complet", "MATCH (n) RETURN count(n)", "neo4j/validation/validation_report.json",
        "vérifié", "", "")
    add("neo4j_rels", rels, "relations", None, "graphe Neo4j complet", "MATCH ()-[r]->() RETURN count(r)",
        "neo4j/validation/validation_report.json", "vérifié", "", "")
    add("neo4j_exp_nodes", exp_nodes, "nœuds", nodes, "réseaux expérimentaux (Network, Net*)", "comptes par étiquette",
        "neo4j/validation/validation_report.json", "vérifié", "espace expérimental séparé de l'historique", "")
    add("neo4j_checks_ok", len(vr["controles"]) - len(vr["echecs"]), "contrôles", len(vr["controles"]), "validation avec réimport",
        "tools/neo4j_validate.py --reimport", "neo4j/validation/validation_report.json", "vérifié",
        "comptes base = fichiers, provenance, idempotence, séparation", "")
    from src.graphs.queries import QUERIES
    add("cypher_queries", len(QUERIES), "requêtes", None, "catalogue documenté", "src/graphs/queries.py", "src/graphs/queries.py",
        "exécutées par la validation", "", "")
    man = _js("Data/experimental/networks/manifest.json")
    add("networks", len(man), "réseaux", None, "réseaux expérimentaux abstraits", "définitions + JSON + Neo4j",
        "Data/experimental/networks/manifest.json", "vérifié", "", "aucun lieu réel")
    S = _js("results/final/summary.json")
    A, Bc, Dy = S["abc"], S["banc"], S["dynamique"]
    add("abc_cases", A["cas"], "cas", None, "19 réseaux × 4 mois", "protocole figé", "results/final/summary.json", "confirmatoire", "", "")
    add("abc_bc_equal", A["solutions_B_egales_C"], "cas", A["cas"], "solutions B (fichiers) = C (Neo4j)", "même solveur, mêmes données",
        "results/final/abc.csv", "confirmatoire", "le support ne change pas l'optimum", "")
    add("abc_a_announced", A["A_faisables_annonces"], "plans", A["cas"], "plans A annoncés faisables", "étiquetage sans SUBJECT_TO saisonnier",
        "results/final/abc.csv", "confirmatoire", "", "")
    add("abc_a_unrealizable", A["A_irrealisables"], "plans", A["A_faisables_annonces"], "plans A irréalisables une fois rejoués",
        "rejeu sous les contraintes complètes", "results/final/abc.csv", "confirmatoire",
        "effet de l'information transmise par le graphe", "réseaux abstraits ; contraintes saisonnières déclarées")
    add("abc_a_violations", A["A_violations_total"], "arcs fermés empruntés", None, "plans A", "rejeu", "results/final/abc.csv",
        "confirmatoire", "", "")
    add("abc_a_delay_max", A["A_retard_max"], "jours", None, "retard maximal d'un plan A rejoué", "arrivée réelle − annoncée",
        "results/final/abc.csv", "confirmatoire", "", "")
    add("abc_extract_files_ms", round(1000 * A["extraction_s_fichiers_mediane"], 1), "ms", None, "extraction médiane, fichiers",
        "chronométrage", "results/final/abc.csv", "mesuré", "", "dépend de la machine")
    add("abc_extract_cypher_ms", round(1000 * A["extraction_s_cypher_mediane"], 1), "ms", None, "extraction médiane, Cypher (5 requêtes)",
        "chronométrage", "results/final/abc.csv", "mesuré", "le graphe coûte du temps d'extraction", "dépend de la machine")
    add("abc_labeling_milp", A["etiquetage_egal_plne"], "cas", A["plne_conclus"], "étiquetage = PLNE sur B, cas conclus par la PLNE",
        "PLNE SCIP, limite 120 s ; même (arrivée, déficit) ou infaisabilité prouvée par les deux", "results/final/abc.csv",
        "confirmatoire", "aucun désaccord", "les cas non conclus ne comptent ni comme accord ni comme désaccord")
    add("abc_milp_disagree", A["etiquetage_different_plne"], "cas", A["plne_conclus"], "désaccords étiquetage–PLNE", "",
        "results/final/abc.csv", "confirmatoire", "", "")
    add("abc_milp_optimal", A["plne_optimal"], "cas", A["cas"], "PLNE conclue : optimum prouvé", "SCIP", "results/final/abc.csv",
        "confirmatoire", "", "")
    add("abc_milp_infeasible", A["plne_infaisable_prouve"], "cas", A["cas"], "PLNE conclue : infaisabilité prouvée", "SCIP",
        "results/final/abc.csv", "confirmatoire", "", "")
    add("abc_milp_timeouts", A["plne_limite_atteinte"], "cas", A["cas"], "PLNE non conclue dans la limite de 120 s", "SCIP",
        "results/final/abc.csv", "confirmatoire", "rapportés, non retirés", "machine chargée pendant la mesure")
    hp = A["A_irrealisables_hors_fermeture_permanente_par_mois"]
    pm = {r["mois"]: r for r in A["A_irrealisables_par_mois"]}
    den = {m: pm[m]["cas"] - pm[m]["dont_fermeture_permanente"] for m in pm}
    add("abc_a_unreal_winter", hp["1"], "plans", den[1], "plans A irréalisables au départ de janvier, hors fermeture permanente",
        "rejeu sous les contraintes complètes", "results/final/abc.csv", "confirmatoire", "effet des contraintes saisonnières", "")
    add("abc_a_unreal_other", sum(hp[str(m)] for m in (4, 7, 10)), "plans", sum(den[m] for m in (4, 7, 10)),
        "plans A irréalisables au départ d'avril, juillet ou octobre, hors fermeture permanente", "rejeu",
        "results/final/abc.csv", "confirmatoire", "conforme au résultat attendu par le protocole", "")
    add("abc_a_permanent", sum(pm[m]["dont_fermeture_permanente"] for m in pm), "plans", A["A_faisables_annonces"],
        "plans A irréalisables à cause d'une fermeture permanente (NET-INCOMPATIBLE, chaque mois)", "rejeu",
        "results/final/abc.csv", "confirmatoire", "A ignore aussi les fermetures permanentes : l'attendu « 0 en été » ne vaut que hors ce cas", "")
    add("abc_a_food", A["A_irrealisables_causes"]["jours_sans_vivres"], "plans", A["A_irrealisables"],
        "plans A irréalisables comptant des jours sans vivres", "rejeu", "results/final/abc.csv", "confirmatoire", "", "")
    add("abc_b_infeasible_a_feasible", A["B_infaisables_A_faisables"], "cas", A["cas"],
        "cas où B prouve l'infaisabilité alors que A annonce un plan", "", "results/final/abc.csv", "confirmatoire", "", "")
    add("dyn_ok", sum(bool(v) for v in Dy["controles"].values()), "contrôles", len(Dy["controles"]),
        "mise à jour dynamique NET-DYN", "modification → Cypher → solveur → restauration", "results/final/dynamique.json",
        "confirmatoire", "", "réseau isolé")
    add("bench_cases", Bc["rcspp_cas"], "cas", None, "banc complémentaire RCSPP (6 à 22 nœuds)", "protocole figé",
        "results/final/banc_rcspp.csv", "confirmatoire", "", "")
    add("bench_feasible", Bc["rcspp_faisables"], "cas", Bc["rcspp_cas"], "cas faisables", "", "results/final/banc_rcspp.csv", "confirmatoire", "", "")
    add("bench_lab_milp", Bc["accord_etiq_plne"], "cas", Bc["plne_resolus"], "étiquetage = PLNE, cas conclus par la PLNE",
        "comparaison (arrivée, déficit) ou infaisabilité prouvée", "results/final/banc_rcspp.csv", "confirmatoire", "", "")
    add("bench_milp_timeouts", Bc["plne_limite_atteinte"], "cas", Bc["rcspp_cas"], "PLNE non conclue dans la limite de 120 s",
        "SCIP", "results/final/banc_rcspp.csv", "confirmatoire", "rapportés, non retirés", "machine chargée pendant la mesure")
    add("bench_verified", Bc["verifies_par_plne_ou_exhaustif"], "cas", Bc["rcspp_cas"],
        "étiquetage confirmé par la PLNE ou par l'exploration exhaustive", "", "results/final/banc_rcspp.csv", "confirmatoire", "", "")
    cp_ = ROOT / "results/final/complement_non_conclus_summary.json"
    if cp_.exists():
        Cm = _js("results/final/complement_non_conclus_summary.json")
        st_ = "complémentaire (hors protocole)"
        src_ = "results/final/complement_non_conclus.csv"
        add("compl_cases", Cm["cas"], "cas", None, "cas non conclus repris après l'expérience", "tools/verif_complementaire.py",
            src_, st_, "", "ne modifie pas les résultats confirmatoires")
        add("compl_confirmed", Cm["confirmes_par_au_moins_une_methode"], "cas", Cm["cas"],
            "étiquetage confirmé par l'exploration exhaustive (≤ 1 000 000 d'états) ou la PLNE (≤ 600 s)", "", src_, st_, "", "")
        add("compl_disagree", Cm["desaccords"], "cas", Cm["cas"], "désaccords", "", src_, st_, "", "")
        add("compl_milp_concluded", Cm["plne_conclus"], "cas", Cm["cas"], "PLNE conclue avec une limite de 600 s", "", src_, st_, "", "")
        add("compl_milp_under_120", Cm["plne_conclus_sous_120_s"], "cas", Cm["plne_conclus"],
            "PLNE conclue en moins de 120 s sur la machine moins chargée", "", src_, st_,
            ("une partie des limites atteintes tenait à la charge de la machine" if Cm["plne_conclus_sous_120_s"]
             else "les limites atteintes ne s'expliquent pas par la seule charge de la machine"),
            "2 processus en parallèle : temps indicatifs")
        add("compl_exh_concluded", Cm["exhaustif_conclus"], "cas", Cm["cas"], "exploration exhaustive conclue", "", src_, st_, "", "")
    add("bench_exh_run", Bc["exhaustif_execute"], "cas", Bc["rcspp_cas"], "exploration exhaustive exécutée (≤ 400 000 états)",
        "", "results/final/banc_rcspp.csv", "confirmatoire", "", "au-delà : non exécutée, jamais comptée comme accord")
    add("bench_exh_cap", Bc["exhaustif_plafond"], "cas", Bc["rcspp_cas"], "exploration exhaustive plafonnée (> 400 000 états)",
        "", "results/final/banc_rcspp.csv", "confirmatoire", "", "non exécutée : jamais comptée comme accord")
    add("bench_lab_exh", Bc["accord_etiq_exhaustif"], "cas", Bc["exhaustif_execute"], "étiquetage = exploration exhaustive",
        "", "results/final/banc_rcspp.csv", "confirmatoire", "", "")
    add("bench_dep_cases", Bc["depots_cas"], "chaînes", None, "banc dépôts (4 à 12 arcs)", "", "results/final/banc_depots.csv",
        "confirmatoire", "", "")
    add("bench_dep_feasible", Bc["depots_faisables"], "chaînes", Bc["depots_cas"], "PL faisable", "", "results/final/banc_depots.csv",
        "confirmatoire", "", "")
    add("bench_dep_bigm", Bc["depots_grand_M_egal"], "chaînes", Bc["depots_faisables"], "grand M = énumération", "",
        "results/final/banc_depots.csv", "confirmatoire", "", "")
    add("bench_dep_dual", Bc["depots_dualite_forte"], "chaînes", Bc["depots_faisables"], "dualité forte et écarts complémentaires",
        "dual écrit explicitement (HiGHS)", "results/final/banc_depots.csv", "confirmatoire", "", "")
    v3 = _js("results/v3/v3_summary.json")["abstrait"]
    add("v3_rcspp_agree", v3["banc_rcspp"]["accords"], "instances", v3["banc_rcspp"]["instances"], "étiquetage = PLNE = force brute",
        "petits réseaux, graine 20261216", "results/v3/abstract/banc_rcspp.csv", "vérifié", "", "réseaux de 3 à 4 nœuds")
    add("v3_dep_agree", v3["banc_depots"]["accords_grand_M"], "instances", v3["banc_depots"]["instances"], "grand M = énumération",
        "graine 20261217", "results/v3/abstract/banc_depots.csv", "vérifié", "", "")
    ind = _js("suivi/Final_Evaluation/evidence/E04_independent_verification.json")
    add("audit_rcspp", ind["rcspp"]["concordantes"], "instances", ind["rcspp"]["instances"], "contrôle indépendant : explorateur écrit à part",
        "audit indépendant", "suivi/Final_Evaluation/evidence/E04_independent_verification.json", "vérifié", "", "")
    add("audit_depots", ind["depots"]["grand_M_concordants"], "instances", ind["depots"]["instances"], "contrôle indépendant PL et grand M",
        "audit indépendant", "suivi/Final_Evaluation/evidence/E04_independent_verification.json", "vérifié", "", "")
    ex = _js("results/v3/abstract/exemples_manuels.json")
    add("m3_cost", round(ex["M3"]["glop"]["cout"]), "jour·km", None, "exemple des dépôts, coût du PL (modèle M2, NET-RESSOURCES)", "simplexe GLOP = dual = calcul manuel",
        "results/v3/abstract/exemples_manuels.json", "vérifié", "", "")
    e2 = _js("results/v2/e2/analysis/summary.json")
    e1 = _js("results/v2/e1/analysis/summary.json")
    add("e2_instances", e2["N_instances"], "instances", None, "expérience de testabilité (protocole gelé)", "", "results/v2/e2/analysis/summary.json",
        "confirmatoire (gelé)", "", "instances synthétiques")
    add("e2_lr_r1", round(e2["LR_I0_principal"]["T-PE_OWS_vs_R1"]["mediane"], 2), "rapport de vraisemblance", None,
        "T-PE, O-WS contre R1 (médiane)", "", "results/v2/e2/analysis/summary.json", "confirmatoire (gelé)", "", "")
    add("e2_lr_r2", round(e2["LR_I0_principal"]["T-PE_OWS_vs_R2"]["mediane"], 2), "rapport de vraisemblance", None,
        "T-PE, O-WS contre R2 (médiane)", "", "results/v2/e2/analysis/summary.json", "confirmatoire (gelé)", "", "")
    add("e2_unsupported_pct", round(100 * (1 - e2["part_efficaces_supportes"]), 1), "%", None, "chemins efficaces non supportés", "",
        "results/v2/e2/analysis/summary.json", "confirmatoire (gelé)", "invisibles à toute somme pondérée", "")
    add("e1_couples", e1["N_couples_analyses"], "couples", None, "comparaison d'algorithmes (instance, problème)", "",
        "results/v2/e1/analysis/summary.json", "confirmatoire (gelé)", "", "")
    rs = _js("Data/processed/resistance_summary.json")
    s0 = rs["scenarios"]["enveloppe/principale"]
    add("res_classables", len(s0["classables"]), "épisodes", 12, "résistance rapportée (≥ 3 critères sur 5)", "", "Data/processed/resistance_summary.json",
        "vérifié", "description, pas une prédiction", "")
    add("res_tau", rs["kendall_arrien_vulgate"]["tau"], "τ", None, "accord Arrien / vulgate (n = 5)", "τ de Kendall",
        "Data/processed/resistance_summary.json", "vérifié", "", f"p = {rs['kendall_arrien_vulgate']['p']}")
    rv = _js("results/v3/historical/retrospective_validation.json")
    h = rv["hindou_kouch"]["validation_327"]
    add("hk_min", h["modele_min"], "jours", None, "Hindou Kouch 327 : calcul minimal (rapporté : 10 j)", "distance / vitesse",
        "results/v3/historical/retrospective_validation.json", "concordance descriptive", "", "plage large")
    add("hk_max", h["modele_max"], "jours", None, "Hindou Kouch 327 : calcul maximal", "", "results/v3/historical/retrospective_validation.json",
        "concordance descriptive", "", "")
    g = rv["gedrosie"]
    add("gd_speed_lo", g["vitesse_implicite_km_j"][0], "km/j", None, "Gédrosie : vitesse implicite des 60 jours", "distance / 60",
        "results/v3/historical/retrospective_validation.json", "désaccord", "", "Pura non localisée")
    add("gd_speed_hi", g["vitesse_implicite_km_j"][1], "km/j", None, "Gédrosie : vitesse implicite (borne haute)", "",
        "results/v3/historical/retrospective_validation.json", "désaccord", "", "")
    p, f, sk = _tests()
    # ---------------------------------------------------------------- améliorations des données (2026-12-17)
    stA = "amélioration (descriptive, hors protocole)"
    cg = ROOT / "Data/processed/climate_geography_enrichment_summary.json"
    if cg.exists():
        G = _js("Data/processed/climate_geography_enrichment_summary.json")
        src = "Data/processed/climate_geography_enrichment_summary.json"
        add("enr_alt_points", G["points_ecart_altitude_500m"], "points", G["points"], "écart d'altitude point – maille POWER ≥ 500 m",
            "Copernicus DEM contre altitude de la maille MERRA-2", src, stA, "les cols sont mal résolus par la maille", "")
        add("enr_alt_max", round(G["ecart_altitude_max_m"]), "m", None, "écart d'altitude maximal", "", src, stA, "", "")
        add("enr_heat_corr", G["alertes_chaleur_corrigees"], "mois-points", None, "alertes chaleur après correction d'altitude",
            "gradient −6,5 °C/km (sensibilité −5 à −8)", src, stA, "à comparer aux 116 alertes sans correction",
            "gradient de l'atmosphère type : hypothèse déclarée")
        add("enr_era5_points", G["era5_points"], "points", None, "contrôle croisé ERA5 (Open-Meteo, 1991–2020)", "", src, stA, "", "")
        add("enr_era5_abs", G["era5_ecart_tmax_abs_moyen_c"], "°C", None, "écart absolu moyen ERA5 – POWER (moyenne des maxima)",
            "moyenne sur 15 points × 12 mois", src, stA, "incertitude du climat MODERNE", "deux réanalyses ; aucune n'est le climat antique")
        add("enr_awmc_10km", G["etapes_eau_awmc_moins_10km"], "étapes", G["etapes"], "étapes à moins de 10 km d'une eau intérieure AWMC",
            "polygones dérivés du Barrington Atlas", src, stA, "", "indication géographique, pas une preuve d'eau disponible")
    bd = ROOT / "Data/processed/bematist_detour_summary.json"
    if bd.exists():
        Bm = _js("Data/processed/bematist_detour_summary.json")
        src = "Data/processed/bematist_detour.csv"
        add("bema_calc", Bm["calcules"], "segments", Bm["segments"], "distances des bématistes rattachées à deux lieux localisés",
            "Pleiades ; orthodromie WGS84", src, stA, "", "extrémités non localisées ou fluviales : non calculées")
        add("bema_fmin", Bm["f_min"], "", None, "facteur de détour implicite minimal", "", src, stA, "inférieur à 1 : identification ou nombre douteux", "")
        add("bema_fmax", Bm["f_max"], "", None, "facteur de détour implicite maximal", "", src, stA, "", "")
        add("bema_in_range", Bm["segments_dans_1_2_1_5"], "segments", Bm["calcules"], "segments compatibles avec f ∈ [1,2 ; 1,5]",
            "", src, stA, "le texte transmis n'étaye que partiellement la plage du protocole", "")
    r5 = ROOT / "Data/processed/r5_double_coding_summary.json"
    if r5.exists():
        R5 = _js("Data/processed/r5_double_coding_summary.json")
        src = "Data/processed/r5_double_coding.csv"
        add("r5_coders", len(R5["codeurs"]), "codeurs", None, "double codage aveugle de R5 (agents d'IA)", "", src, stA, "",
            "codeurs non humains : mesure surtout la clarté de l'échelle")
        add("r5_kappa_min", min(R5["kappa_pondere"].values()), "", None, "κ pondéré minimal (codeurs contre origine et entre eux)",
            "poids quadratiques", src, stA, "", "")
        add("r5_extracts", R5["extraits_verifies"], "extraits", R5["extraits"], "extraits des codeurs vérifiés mot pour mot", "", src, stA, "", "")
    rx = ROOT / "Data/processed/resistance_extension/extension_summary.json"
    if rx.exists():
        X = _js("Data/processed/resistance_extension/extension_summary.json")
        src = "Data/processed/resistance_extension/"
        add("ext_obs", X["observations_ajoutees"], "observations", None, "observations retenues pour 4 épisodes ajoutés",
            "extraits vérifiés mot pour mot", src, stA, "", "relevé par un agent d'IA")
        add("ext_classables", len(X["classables_16"]), "épisodes", X["episodes"], "épisodes classables sur 16", "SMAA-2, même graine",
            src, stA, "", "les résultats à 12 épisodes ne sont pas modifiés")
        add("ext_tau", X["kendall_ordre_12_episodes_avant_apres"], "", None, "τ de Kendall : ordre des 12 épisodes avant / après extension",
            "", src, stA, "classement stable", "")
    eq = ROOT / "Data/metadata/army_equipment_observations.csv"
    if eq.exists():
        E = pd.read_csv(eq)
        add("equip_rows", int(len(E)), "mentions", None, f"mentions d'équipement, bêtes, chariots et vivres (extraits vérifiés ; {int(E.valeur.notna().sum())} chiffrées)",
            "relevé puis vérification mécanique", "Data/metadata/army_equipment_observations.csv", stA, "", "descriptif")
    cb = ROOT / "Data/processed/cartographie/build_summary.json"
    if cb.exists():
        Cc = _js("Data/processed/cartographie/build_summary.json")["controles"]
        src = "Data/processed/cartographie/historique_instantane.json"
        add("carto_located", Cc["localises"], "épisodes", Cc["evenements"], "épisodes datés localisés sur la carte (Pleiades)",
            "requêtes Cypher de l'espace historique", src, "vérifié", "le Rocher sogdien, non localisé, n'est pas placé", "")
        add("carto_routes", Cc["itineraires"], "itinéraires", None, "itinéraires décrits par les sources (Route)", "", src,
            "vérifié", "", "segments schématiques, tracé inconnu")
        add("carto_legs", Cc["troncons"], "tronçons", None, "tronçons des itinéraires décrits (Leg)", "", src, "vérifié", "", "")
        add("carto_segments", Cc["segments_entre_lieux_localises"], "segments", Cc["segments"],
            "segments narratifs entre deux épisodes localisés", "", src, "vérifié", "", "les autres ne sont pas tracés")
    add("tests_passed", p, "tests", None, "suite complète", "python -m pytest tests dashboard/tests", "results/final/evidence/pytest_final.log",
        "exécuté", "", "des tests verts n'excluent pas toute erreur")
    add("tests_failed", f, "tests", None, "suite complète", "", "results/final/evidence/pytest_final.log", "exécuté", "", "")
    add("tests_skipped", sk, "tests", None, "suite complète", "", "results/final/evidence/pytest_final.log", "exécuté", "", "")
    return K


def values() -> dict:
    return {k: v["valeur"] for k, v in compute().items()}


def write() -> dict:
    K = compute()
    (ROOT / "results/final/key_numbers_final.json").write_text(json.dumps(K, indent=1, ensure_ascii=False), encoding="utf-8")
    return K


if __name__ == "__main__":
    for k, v in write().items():
        print(f"{k:24s} {v['valeur']}")
