"""Chargement centralisé, vérifié et mis en cache des résultats DÉFINITIFS du projet.

Règles : aucun chiffre n'est recopié à la main dans le dashboard ; tout vient de ces fichiers. Les archives v1
(results/archive_v1), les résultats d'avant correction A7 et les fichiers intermédiaires ne sont pas lus.
Un fichier absent ou une colonne manquante lève DataUnavailable, que les pages affichent explicitement.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]


class DataUnavailable(RuntimeError):
    pass


# Fichiers définitifs lus par le dashboard (chemins relatifs à la racine du projet).
FILES = {
    "e1_summary": "results/v2/e1/analysis/summary.json",
    "e1_rates": "results/v2/e1/analysis/taux_par_methode.csv",
    "e1_paired": "results/v2/e1/analysis/E1A_comparaisons_appariees.csv",
    "e1_gee": "results/v2/e1/analysis/E1B_gee_echangeable.csv",
    "e1_trivial": "results/v2/e1/analysis/trivialite_par_n.csv",
    "e1_times": "results/v2/e1/analysis/temps_medians.csv",
    "e1_gaps": "results/v2/e1/analysis/ecarts_relatifs.csv",
    "e1_placebo": "results/v2/e1/analysis/exploratoire_gee_par_probleme.csv",
    "e1_raw": "results/v2/e1/e1_raw.jsonl",
    "e1_retiming": "results/v2/validation/e1_recompute_repos.json",
    "e2_summary": "results/v2/e2/analysis/summary.json",
    "e2_cells": "results/v2/e2/analysis/taux_de_base_par_cellule.csv",
    "e2_instances": "results/v2/e2/analysis/instances_flat.csv",
    "e2_uncertainty": "results/v2/e2/analysis/incertitude_verdicts.csv",
    "e2_groups": "results/v2/e2/analysis/decisions_multiples.csv",
    "e2_a7": "results/v2/e2/correction_A7/effet_A7_resume.csv",
    "e2_validation": "results/v2/validation/e2_recompute.json",
    "events": "Data/processed/historical_events.csv",
    "places": "Data/processed/places.csv",
    "curated_obs": "Data/processed/historical_observations.csv",
    "mentions": "Data/metadata/verified_segment_observations.csv",
    "cross": "Data/metadata/verified_cross_source_observations.csv",
    "availability": "Data/processed/availability_matrix.csv",
    "coverage": "Data/processed/segment_information_coverage.csv",
    "avail_v2": "Data/processed/availability_matrix_v2.csv",
    "avail_components": "Data/processed/availability_components_v2.csv",
    "avail_summary": "Data/processed/availability_v2_summary.json",
    "unified_obs": "Data/processed/unified_observations.csv",
    "seg_cov_v2": "Data/processed/segment_coverage_v2.csv",
    "ev_cov_v2": "Data/processed/event_coverage_v2.csv",
    "methods_req": "Data/processed/method_requirements.csv",
    "comparisons": "Data/metadata/source_comparisons.csv",
    "decisions": "Data/metadata/documented_decisions.csv",
    "divisions": "Data/metadata/army_divisions.csv",
    "inventory": "Data/metadata/data_inventory.csv",
    "territories": "Data/processed/territories.geojson",
    "region_labels": "Data/processed/region_labels.csv",
    "territories_summary": "Data/processed/territories_summary.json",
    "transformations": "Data/processed/transformation_log.csv",
    "neo4j_import": "neo4j/validation/import_report.json",
    "neo4j_validation": "neo4j/validation/validation_report.json",
    "neo4j_queries": "neo4j/validation/query_results.json",
    "bib": "references/references.bib",
    # mission v3 : armée, résistance, logistique et climat
    "army_strength": "Data/metadata/army_strength.csv",
    "supply_obs": "Data/metadata/supply_observations.csv",
    "weather_obs": "Data/metadata/weather_observations.csv",
    "logistics_params": "Data/metadata/logistics_parameters.csv",
    "ration_check": "Data/processed/ration_energy_check.csv",
    "res_obs": "Data/metadata/resistance_observations.csv",
    "res_defense": "Data/metadata/resistance_defense_coding.csv",
    "res_intervals": "Data/processed/resistance_intervals.csv",
    "res_smaa": "Data/processed/resistance_smaa.csv",
    "res_dominance": "Data/processed/resistance_dominance.csv",
    "res_D": "Data/processed/resistance_D.csv",
    "res_comparisons": "Data/processed/resistance_comparisons.csv",
    "res_summary": "Data/processed/resistance_summary.json",
    "climate_monthly": "Data/processed/climate_monthly.csv",
    "climate_alerts": "Data/processed/climate_alerts.csv",
    "case_nodes": "Data/processed/case_nodes.csv",
    "case_legs": "Data/processed/case_legs.csv",
    "case_validation": "Data/processed/case_validation.csv",
    # v3, volet abstrait (aucun lieu réel) et volet historique rétrospectif (tools/run_v3_results.py)
    "v3_manuels": "results/v3/abstract/exemples_manuels.json",
    "v3_banc": "results/v3/abstract/banc_rcspp.csv",
    "v3_banc_depots": "results/v3/abstract/banc_depots.csv",
    "v3_mc": "results/v3/abstract/multicritere_analyse.csv",
    "v3_mc_info": "results/v3/abstract/multicritere.json",
    "v3_sens": "results/v3/abstract/sensibilite.json",
    "v3_retro": "results/v3/historical/retrospective_validation.json",
    "v3_summary": "results/v3/v3_summary.json",
    # expériences confirmatoires du couplage et banc complémentaire (tools/run_final_experiments.py)
    "final_summary": "results/final/summary.json",
    "final_abc": "results/final/abc.csv",
    "final_banc": "results/final/banc_rcspp.csv",
    "final_depots": "results/final/banc_depots.csv",
    "final_complement": "results/final/complement_non_conclus_summary.json",
    "amel_climat": "Data/processed/climate_geography_enrichment_summary.json",
    "amel_era5": "Data/processed/climate_era5_crosscheck.csv",
    "amel_hydro": "Data/processed/case_hydrography_nodes.csv",
    "amel_bematistes": "Data/processed/bematist_detour.csv",
    "amel_r5": "Data/processed/r5_double_coding_summary.json",
    "amel_extension": "Data/processed/resistance_extension/extension_summary.json",
    "amel_equipement": "Data/metadata/army_equipment_observations.csv",
}


def path(key: str) -> Path:
    return ROOT / FILES[key]


def _check(key: str) -> Path:
    p = path(key)
    if not p.exists():
        raise DataUnavailable(f"fichier absent : {FILES[key]}")
    return p


def _identite(key: str) -> tuple[str, int, int]:
    # Le dictionnaire FILES et le disque peuvent changer entre deux reruns.
    # Une entrée en cache ne doit jamais masquer un fichier absent ou remplacé.
    p = _check(key)
    stat = p.stat()
    return str(p), stat.st_mtime_ns, stat.st_size


@st.cache_data(show_spinner=False, max_entries=80)
def _json_cache(identite: tuple[str, int, int]) -> dict:
    return json.loads(Path(identite[0]).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False, max_entries=128)
def _csv_cache(identite: tuple[str, int, int], usecols: tuple | None) -> pd.DataFrame:
    return pd.read_csv(identite[0], usecols=list(usecols) if usecols else None)


def json_file(key: str) -> dict:
    return _json_cache(_identite(key))


def csv(key: str, required: tuple = (), usecols: tuple | None = None) -> pd.DataFrame:
    df = _csv_cache(_identite(key), usecols)
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise DataUnavailable(f"{FILES[key]} : colonnes manquantes {missing}")
    return df


csv.clear = _csv_cache.clear
json_file.clear = _json_cache.clear


def file_status() -> pd.DataFrame:
    rows = []
    for k, rel in FILES.items():
        p = ROOT / rel
        rows.append(dict(cle=k, fichier=rel, present=p.exists(),
                         modifie=time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime)) if p.exists() else None,
                         taille_ko=round(p.stat().st_size / 1024, 1) if p.exists() else None))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- E1
@st.cache_data(show_spinner=False)
def e1_runs() -> pd.DataFrame:
    """Une ligne par (instance, problème, méthode) : réussite moyenne (recuit : moyenne des 10 graines)."""
    rows = []
    for line in _check("e1_raw").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        for prob in ("OP-C", "OP-CD"):
            x = r[prob]
            base = dict(block=r["block"], n=r["n"], density=r["density"], rho=r["rho"], beta=r["beta"],
                        profit_dist=r["profit_dist"], seed=r["seed"], problem=prob, trivial=bool(x["trivial"]),
                        milp_time=x["milp"]["t_solve"], milp_status=x["milp"]["status"])
            by = {}
            for run in x["runs"]:
                by.setdefault(run["method"], []).append(run)
            for m, runs in by.items():
                rows.append(dict(base, method=m, success=sum(z["success"] for z in runs) / len(runs),
                                 time=sum(z["time"] for z in runs) / len(runs), runs=len(runs)))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- histoire
@st.cache_data(show_spinner=False)
def events() -> pd.DataFrame:
    ev = csv("events", required=("event_id", "label_fr", "event_type", "year_bce", "place_id", "citation"))
    pl = csv("places", required=("place_id", "title", "lat", "lon"),
             usecols=("place_id", "pleiades_id", "title", "lat", "lon", "location_precision", "temporal_status",
                      "feature_types"))
    out = ev.merge(pl, on="place_id", how="left")
    out["title"] = out.title.astype("string").str.strip()
    out["localise"] = out.lat.notna()
    # P2-08 : entité étendue (fleuve, peuple, région, col) que Pleiades ne localise que par un point représentatif.
    types = out.feature_types.fillna("").str.split(r",\s*")
    out["etendue"] = types.map(lambda t: bool(set(t) & {"river", "people", "region", "pass"})
                               and not set(t) & {"settlement", "urban", "fortified-settlement"})
    return out


@st.cache_data(show_spinner=False)
def bibliography() -> pd.DataFrame:
    """Entrées de references/references.bib (DOI vérifiés à la constitution du fichier)."""
    text = _check("bib").read_text(encoding="utf-8")
    rows = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, flags=re.S):
        kind, key, body = m.groups()
        f = dict(re.findall(r"(\w+)\s*=\s*\{(.*?)\},?\s*$", body, flags=re.M))
        rows.append(dict(cle=key, type=kind, auteur=_latex(f.get("author")).replace(" and ", " ; "),
                         annee=_latex(f.get("year")), titre=_latex(f.get("title")), doi=_latex(f.get("doi"))))
    return pd.DataFrame(rows)


_LATEX = ((r"{\l}", "ł"), (r"{\L}", "Ł"), (r"{\'e}", "é"), (r"\'e", "é"), (r'{\"o}', "ö"), (r'\"o', "ö"),
          (r'{\"u}', "ü"), (r'\"u', "ü"), (r"{\`e}", "è"), (r"\`e", "è"), (r"\&", "&"), ("--", "–"))


def _latex(s: str | None) -> str:
    """Champs BibTeX → texte : accents et lettres échappés, tiret demi-cadratin, accolades retirées."""
    s = s or ""
    for k, v in _LATEX:
        s = s.replace(k, v)
    return re.sub(r"[{}]|\\textsuperscript|\\url", "", s).strip()
