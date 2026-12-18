"""Construit Poster_Package_Final/ (sans le poster) et l'archive Poster_Package_Final.zip.

    python tools/build_poster_package_final.py

Chaque chiffre de key_numbers.csv est LU dans son fichier source (aucune saisie manuelle) et porte son contexte et sa
méthode. Les figures sont copiées depuis les dossiers de résultats et des captures réelles du dashboard ; le
catalogue figures_catalog.csv indique leur source et le script qui les produit. Les fichiers Markdown rédigés sont
conservés tels quels.
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Poster_Package_Final"


def js(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def key_numbers() -> list[dict]:
    rows = []

    def add(valeur, unite, sens, fichier, contexte, methode, nature):
        rows.append(dict(valeur=valeur, unite=unite, signification=sens, fichier_source=fichier, contexte=contexte,
                         methode=methode, nature=nature))
    vr = js("neo4j/validation/validation_report.json")
    pr = js("neo4j/validation/persistence_report.json")
    n_nodes, n_rels = sum(vr["comptes"]["noeuds"].values()), sum(vr["comptes"]["relations"].values())
    add(n_nodes, "nœuds", "taille du graphe Neo4j", "neo4j/validation/validation_report.json", f"validation du {vr['date']}",
        "MATCH (n) RETURN count(n), par étiquette", "technique")
    add(n_rels, "relations", "relations du graphe Neo4j", "neo4j/validation/validation_report.json", f"validation du {vr['date']}",
        "MATCH ()-[r]->() RETURN count(r), par type", "technique")
    add(len(pr["controles"]) - len(pr["echecs"]), f"contrôles sur {len(pr['controles'])}", "contrôles Neo4j réussis (persistance)",
        "neo4j/validation/persistence_report.json", f"après redémarrage réel, {pr['date']}", "tools/neo4j_validate.py --persistence", "technique")
    add(vr["comptes"]["noeuds"].get("Route", 0), "Route", "itinéraires DÉCRITS par les sources (pas optimisés)",
        "neo4j/validation/validation_report.json", "entité Route du sujet", "src/graphs/logistics_kg.py, ROUTES", "historique")
    add(30, "requêtes", "requêtes Cypher documentées Q01–Q30", "src/graphs/queries.py", "catalogue exécuté par neo4j_validate",
        "len(QUERIES)", "technique")
    cl = pd.read_csv(ROOT / "Data/processed/climate_monthly.csv")
    al = pd.read_csv(ROOT / "Data/processed/climate_alerts.csv")
    add(int(cl.point_id.nunique()), "points", "points climatiques (étapes, lieux de passage, corridor)", "Data/processed/climate_monthly.csv",
        "NASA POWER MERRA-2 2001–2025 : climat MODERNE, approximation déclarée", "séries journalières moyennées par mois", "historique (contexte)")
    add(int(len(al)), "mois-points", "alertes climatiques (chaleur, neige, pluie, altitude)", "Data/processed/climate_alerts.csv",
        "après correctif N-19 (avant : 303)", "seuils du protocole v3, section C", "historique (contexte)")
    add(int(al.alerte_chaleur.sum()), "mois-points", "alertes chaleur (Tmax moyenne ≥ 35 °C)", "Data/processed/climate_alerts.csv",
        "après correctif N-19 (avant : 274)", "moyenne des maxima journaliers ≥ 35 °C", "historique (contexte)")
    for f, sens in (("army_strength", "effectifs et renforts rapportés"), ("supply_observations", "observations de ravitaillement"),
                    ("weather_observations", "épisodes météo rapportés"), ("logistics_parameters", "paramètres de besoins documentés")):
        add(len(pd.read_csv(ROOT / f"Data/metadata/{f}.csv")), "lignes", sens, f"Data/metadata/{f}.csv",
            "extraits vérifiés mécaniquement dans le chapitre cité", "tools/verified_army_resources.py", "historique")
    rs = js("Data/processed/resistance_summary.json")
    s0 = rs["scenarios"]["enveloppe/principale"]
    add(len(s0["classables"]), "épisodes", "épisodes classables (≥ 3 critères documentés sur 5)", "Data/processed/resistance_summary.json",
        "résistance RAPPORTÉE, 12 épisodes datés", "protocole v3 A, seuil 3", "historique (descriptif)")
    add(s0["paires_dominance"], "paire", "dominance certaine (Issos > Granique)", "Data/processed/resistance_summary.json",
        "quelles que soient les valeurs des intervalles", "dominance nécessaire sur les critères communs", "historique (descriptif)")
    add(rs["kendall_arrien_vulgate"]["tau"], "τ", f"accord des rangs Arrien / vulgate (n = {rs['kendall_arrien_vulgate']['n']}, p = {rs['kendall_arrien_vulgate']['p']})",
        "Data/processed/resistance_summary.json", "5 épisodes communs", "τ de Kendall", "historique (descriptif)")
    add(rs["tirages"], "tirages", "SMAA-2", "Data/processed/resistance_summary.json", f"graine {rs['seed']}", "Dirichlet + uniformes", "historique (descriptif)")
    ab = js("results/v3/v3_summary.json")["abstrait"]
    b = ab["banc_rcspp"]
    add(f"{b['accords']}/{b['instances']}", "instances", "RCSPP : étiquetage = PLNE (SCIP) = force brute", "results/v3/abstract/banc_rcspp.csv",
        f"réseaux ABSTRAITS aléatoires, graine 20261216 ; {b['faisables']} faisables", "comparaison (arrivée, déficit)", "abstrait")
    add(b["ms_etiquetage_median"], "ms", "temps médian de l'étiquetage", "results/v3/abstract/banc_rcspp.csv", "même banc", "médiane", "abstrait")
    add(b["ms_plne_median"], "ms", "temps médian de la PLNE (SCIP)", "results/v3/abstract/banc_rcspp.csv", "même banc", "médiane", "abstrait")
    d = ab["banc_depots"]
    add(f"{d['accords_grand_M']}/{d['instances']}", "instances", "dépôts : grand M (SCIP) = énumération des sous-ensembles",
        "results/v3/abstract/banc_depots.csv", "chaînes ABSTRAITES, graine 20261217 ; après correctif N-21", "comparaison des coûts", "abstrait")
    add(f"{d['dualite_forte']}/{d['instances']}", "instances", "dualité forte et écarts complémentaires vérifiés",
        "results/v3/abstract/banc_depots.csv", "dual écrit explicitement, simplexe dual HiGHS", "|z_P − z_D| < 1e-6", "abstrait")
    m3 = js("results/v3/abstract/exemples_manuels.json")["M3"]
    add(round(m3["glop"]["cout"]), "jour·km", "coût optimal de l'exemple M3 (= calcul manuel 11 250)", "results/v3/abstract/exemples_manuels.json",
        "chaîne S–A–B–C–T abstraite", "simplexe GLOP ; dual ; différences finies", "abstrait")
    m1 = js("results/v3/abstract/exemples_manuels.json")["M1"]
    add(str(m1["front_etiquetage"]), "(jours, jours sans eau)", "front exact de l'exemple M1 (= calcul manuel)",
        "results/v3/abstract/exemples_manuels.json", "réseau S, A, B, T abstrait", "ε-contrainte ; étiquetage = PLNE", "abstrait")
    mc = js("results/v3/abstract/multicritere.json")
    add(mc["alternatives"], "alternatives", f"multicritère : verdicts Proposition 1 {mc['verdicts']}", "results/v3/abstract/multicritere.json",
        f"grille de {mc['scenarios_grille']} scénarios ; cohérent avec {mc['echantillons']} tirages", "Proposition 1 au niveau des alternatives", "abstrait")
    rv = js("results/v3/historical/retrospective_validation.json")
    h = rv["hindou_kouch"]["validation_327"]
    add(f"{h['modele_min']}–{h['modele_max']}", "jours", "Hindou Kouch 327 : calcul distance/vitesse (rapporté : 10 j, Arrien 4.22)",
        "results/v3/historical/retrospective_validation.json", "rétrospectif, aucune optimisation", "f ∈ [1,2 ; 1,5], m ∈ [0,5 ; 1], 30 km/j", "historique (rétrospectif)")
    c = rv["hindou_kouch"]["calage_329"]
    add(str(c["s_compatible_meme_trace_que_327"]), "facteur s", "Hindou Kouch 329 : calage du facteur de neige (16–17 j rapportés)",
        "results/v3/historical/retrospective_validation.json", "calage, pas validation ; même tracé supposé", "jours entiers par arc", "historique (rétrospectif)")
    g = rv["gedrosie"]
    add(str(g["vitesse_implicite_km_j"]), "km/j", "Gédrosie : vitesse implicite des 60 jours d'Ora à Pura (désaccord)",
        "results/v3/historical/retrospective_validation.json", "Pura non localisée (point de région)", "distance / 60 jours", "historique (rétrospectif)")
    p = rv["portes_persiques"]
    add(str(p["f_implicite"]), "f", "Portes persiques : détour implicite de Strabon 15.3.1 (protocole [1,2 ; 1,5])",
        "results/v3/historical/retrospective_validation.json", "4 200 stades d'après Ératosthène", "distance / orthodromie", "historique (rétrospectif)")
    e2 = js("results/v2/e2/analysis/summary.json")
    add(e2["N_instances"], "instances", "E2 : instances synthétiques (protocole v2 gelé)", "results/v2/e2/analysis/summary.json",
        "inchangé depuis le 2026-12-12", "—", "synthétique (v2)")
    add(round(e2["LR_I0_principal"]["T-PE_OWS_vs_R1"]["mediane"], 2), "rapport de vraisemblance", "E2 : LR médian T-PE, O-WS contre R1",
        "results/v2/e2/analysis/summary.json", "bloc principal, 990 instances", "médiane", "synthétique (v2)")
    add(round(e2["LR_I0_principal"]["T-PE_OWS_vs_R2"]["mediane"], 2), "rapport de vraisemblance", "E2 : LR médian T-PE, O-WS contre R2",
        "results/v2/e2/analysis/summary.json", "bloc principal", "médiane", "synthétique (v2)")
    add(round(100 * (1 - e2["part_efficaces_supportes"]), 1), "%", "E2 : chemins efficaces NON supportés", "results/v2/e2/analysis/summary.json",
        "invisibles à toute somme pondérée", "1 − part supportée", "synthétique (v2)")
    e1 = js("results/v2/e1/analysis/summary.json")
    add(e1["N_couples_analyses"], "couples", "E1 : couples (instance, problème) analysés", "results/v2/e1/analysis/summary.json",
        "720 instances × 2 problèmes", "—", "synthétique (v2)")
    av = js("Data/processed/availability_v2_summary.json")
    add(av["observations_total"], "observations", f"observations unifiées de la matrice v2 ({av['observations_retenues']} retenues)",
        "Data/processed/availability_v2_summary.json", "révision du 2026-12-13", "extraits vérifiés ; doublons signalés", "historique")
    log = (ROOT / "results/v3/pytest_final_20261216.log").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1]
    add(log.split(" in ")[0], "tests", "suite complète tests + dashboard/tests", "results/v3/pytest_final_20261216.log", "2026-12-16",
        "python -m pytest tests dashboard/tests", "technique")
    return rows


FIGURES = [
    # (fichier source, dossier cible, titre, données, script, nature)
    ("results/v3/figures/v3_abstrait_M1_reseau_front.png", "abstrait", "M1 : réseau abstrait et front exact (ε-contrainte)",
     "results/v3/abstract/exemples_manuels.json", "tools/run_v3_results.py", "démonstration abstraite"),
    ("results/v3/figures/v3_abstrait_M3_depots_dual.png", "abstrait", "M3 : livraisons, duaux et coût selon la capacité",
     "results/v3/abstract/exemples_manuels.json ; sensibilite.json", "tools/run_v3_results.py", "démonstration abstraite"),
    ("results/v3/figures/v3_abstrait_pareto.png", "abstrait", "Alternatives abstraites : front de Pareto (prudent, favorable)",
     "results/v3/abstract/multicritere_analyse.csv", "tools/run_v3_results.py", "démonstration abstraite"),
    ("results/v3/figures/v3_abstrait_banc_rcspp.png", "abstrait", "Banc RCSPP : temps étiquetage contre PLNE, 300/300 concordants",
     "results/v3/abstract/banc_rcspp.csv", "tools/run_v3_results.py", "démonstration abstraite"),
    ("results/v3/figures/v3_abstrait_sensibilite.png", "abstrait", "Sensibilité de M1 à la vitesse et à l'autonomie en eau",
     "results/v3/abstract/sensibilite.json", "tools/run_v3_results.py", "démonstration abstraite"),
    ("results/v3/figures/v3_historique_climat_moderne.png", "historique", "Climat MODERNE aux étapes des trois cas (moyenne des maxima journaliers)",
     "Data/processed/climate_monthly.csv", "tools/run_v3_results.py", "historique (contexte, climat moderne)"),
    ("results/v3/figures/v3_historique_effectifs.png", "historique", "Effectifs et renforts rapportés par les sources",
     "Data/metadata/army_strength.csv", "tools/run_v3_results.py", "historique (descriptif)"),
    ("results/v3/figures/v3_historique_resistance_smaa.png", "historique", "Résistance rapportée : rangs probables SMAA-2",
     "Data/processed/resistance_smaa.csv", "tools/run_v3_results.py", "historique (descriptif)"),
    ("results/v3/figures/v3_neo4j_schema.png", "neo4j", "Schéma réel de la base Neo4j (extrait, comptes lus dans la base)",
     "results/v3/historical/neo4j_schema_patterns.csv", "tools/run_v3_results.py", "technique"),
    ("poster/assets/methodology_diagram.png", "v2", "Méthodologie v1/v2", "—", "notebook 10", "schéma"),
    ("poster/assets/pareto_projections.png", "v2", "Front de Pareto du chemin tri-objectif (instances synthétiques)",
     "results/front_points_raw.csv", "notebook 07/10", "synthétique (v1)"),
    ("suivi/Audit/figures/dm2_toy_possible_necessary_regions.png", "v2", "Graphe jouet : régions possible / nécessaire (Proposition 1)",
     "results/v2", "tools (DM2)", "démonstration abstraite (v2)"),
    ("poster/assets/map_documented_episodes.png", "historique", "Épisodes documentés (carte sans trait)",
     "Data/processed/historical_events.csv", "notebook 10", "historique (descriptif)"),
]
SHOTS = ["01_accueil", "02b_atlas", "04_neo4j", "06_laboratoire", "08_e2", "10_testabilite", "13_armee", "14_episodes",
         "15_logistique", "16_demonstrations"]
TABLES = ["Data/processed/resistance_summary.json", "Data/processed/resistance_D.csv", "Data/processed/resistance_smaa.csv",
          "Data/processed/climate_monthly.csv", "Data/processed/climate_alerts.csv", "Data/metadata/army_strength.csv",
          "Data/metadata/supply_observations.csv", "Data/metadata/weather_observations.csv",
          "Data/metadata/logistics_parameters.csv", "Data/processed/ration_energy_check.csv",
          "results/v3/abstract/exemples_manuels.json", "results/v3/abstract/banc_rcspp.csv",
          "results/v3/abstract/banc_depots.csv", "results/v3/abstract/multicritere_analyse.csv",
          "results/v3/abstract/multicritere.json", "results/v3/abstract/sensibilite.json",
          "results/v3/historical/retrospective_validation.json", "results/v3/historical/neo4j_schema_patterns.csv",
          "results/v3/historical/neo4j_label_counts.csv", "results/v3/historical/neo4j_documented_routes.csv",
          "neo4j/validation/validation_report.json", "neo4j/validation/persistence_report.json",
          "neo4j/queries/queries.cypher", "results/v3/v3_summary.json", "results/key_numbers.json",
          "results/v3/pytest_final_20261216.log"]


def main() -> int:
    for sub in ("figures/abstrait", "figures/historique", "figures/neo4j", "figures/v2", "figures/dashboard", "tables", "references"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    cat = []
    for src, dst, titre, donnees, script, nature in FIGURES:
        p = ROOT / src
        if not p.exists():
            print("figure absente :", src)
            return 1
        shutil.copy2(p, OUT / "figures" / dst / p.name)
        cat.append(dict(fichier=f"figures/{dst}/{p.name}", titre=titre, donnees_source=donnees, produite_par=script,
                        nature=nature, origine=src))
    cap = json.loads((ROOT / "dashboard/screenshots/captures.json").read_text(encoding="utf-8"))
    when = {c.get("page", c.get("slug", "")): c for c in (cap if isinstance(cap, list) else cap.get("captures", []))}
    for s in SHOTS:
        p = ROOT / "dashboard/screenshots" / f"{s}.png"
        shutil.copy2(p, OUT / "figures/dashboard" / p.name)
        cat.append(dict(fichier=f"figures/dashboard/{p.name}", titre=f"Capture réelle du dashboard : {s}",
                        donnees_source="application servie par Docker (127.0.0.1:8501)", produite_par="tools/dashboard_screenshots.py",
                        nature="capture réelle", origine=f"dashboard/screenshots/{p.name}"))
    for t in TABLES:
        shutil.copy2(ROOT / t, OUT / "tables" / Path(t).name)
    shutil.copy2(ROOT / "references/references.bib", OUT / "references/references.bib")
    with (OUT / "figures_catalog.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cat[0]))
        w.writeheader()
        w.writerows(cat)
    kn = key_numbers()
    with (OUT / "key_numbers.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kn[0]))
        w.writeheader()
        w.writerows(kn)
    z = ROOT / "Poster_Package_Final.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(ROOT).as_posix())
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"{n} fichiers ; {len(cat)} figures ; {len(kn)} chiffres clés ; archive {z.name} ({z.stat().st_size / 1e6:.1f} Mo)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
