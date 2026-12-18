"""Chiffres clés du projet, recalculés depuis les fichiers produits (source unique pour rapport et poster)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def compute() -> dict:
    D, R = ROOT / "Data", ROOT / "results"
    log = pd.read_csv(D / "metadata" / "download_log.csv")
    ok = log[log.status.isin(["Téléchargé et validé", "Déjà disponible localement"])]
    raw_files = [p for p in (D / "raw").rglob("*") if p.is_file()]
    places = pd.read_csv(D / "processed" / "places.csv")
    ev = pd.read_csv(D / "processed" / "historical_events.csv")
    obs = pd.read_csv(D / "processed" / "historical_observations.csv")
    conn = pd.read_csv(D / "processed" / "historical_connections.csv")
    b = pd.read_csv(R / "benchmark_raw.csv")
    b["opt"] = (b.ref_score - b.score).abs() < 1e-6
    fq = pd.read_csv(R / "front_quality_raw.csv")
    k = {
        "raw_files": len(raw_files),
        "raw_size_mb": round(sum(p.stat().st_size for p in raw_files) / 1e6, 1),
        "sources_downloaded": int(ok.source_id.nunique()),
        "pleiades_places_total": int(len(pd.read_csv(D / "raw/pleiades/pleiades-places-latest.csv.gz", usecols=["id"]))),
        "places_in_scope": int(len(places)),
        "places_compatible": int((places.temporal_status == "compatible").sum()),
        "places_uncertain_date": int((places.temporal_status == "datation incertaine").sum()),
        "events": int(len(ev)),
        "events_toponym_verified": int(ev.toponym_in_cited_text.sum()),
        "events_located": int(ev.place_id.notna().sum()),
        "events_located_unique": int((ev.match_method == "nom unique").sum()),
        "events_located_resolved": int((ev.match_method == "résolution manuelle documentée").sum()),
        "observations": int(len(obs)),
        "observations_verified": int(obs.evidence_phrase_found.sum()),
        "succession_km_total": int(round(conn[conn.relation == "SUCCESSION_NARRATIVE"].great_circle_km.sum())),
        "bench_instances": int(b.groupby(["n", "density", "correlation", "seed"]).ngroups),
        "bench_runs": int(len(b)),
        "bench_milp_optimal": int((b[b.method.str.startswith("PLNE")].milp_status == "Optimal").sum()),
        "bench_milp_total": int(b.method.str.startswith("PLNE").sum()),
        "bench_milp_median_s_n60": round(float(b[(b.method.str.startswith("PLNE")) & (b.n == 60)].time_s.median()), 2),
        "bench_n_max": int(b.n.max()),
    }
    for m in ("Glouton", "Recherche locale", "Recuit simulé"):
        k[f"opt_rate_{m}"] = round(100 * float(b[b.method == m].opt.mean()), 1)
    for m, key in (("Epsilon-contrainte (PLNE)", "eps"), ("Somme pondérée (PLNE)", "ws"), ("Somme pondérée (recherche locale)", "ws_ls")):
        s = fq[fq.method == m]
        k[f"front_{key}_coverage_pct"] = round(100 * float(s.coverage.mean()), 1)
        k[f"front_{key}_hv"] = round(float(s.hv_ratio.mean()), 3)
    k["front_instances"] = int(fq[["n", "seed"]].drop_duplicates().shape[0])
    # exemple jouet (graphe fictif à 5 sommets, résolu à la main dans le notebook 05)
    from src.optimization.exact import exact_front_enumeration
    from src.optimization.instance import toy_instance
    front, n_paths = exact_front_enumeration(toy_instance())
    k["toy_paths"], k["toy_front_size"] = int(n_paths), int(len(front))
    mtz = R / "mtz_ablation.csv"
    if mtz.exists():
        m = pd.read_csv(mtz)
        k["mtz_instances"] = int(len(m))
        k["mtz_instances_with_subtour"] = int((m.cycles_parasites > 0).sum())
    sens = R / "sensitivity_summary.csv"
    if sens.exists():
        s = pd.read_csv(sens).set_index("eps")
        for e in s.index:
            k[f"sens_same_solution_pct_eps{int(round(100 * e))}"] = round(float(s.loc[e, "même_solution_pct"]), 1)
            k[f"sens_pareto_survival_pct_eps{int(round(100 * e))}"] = round(float(s.loc[e, "survie_pareto_moy_pct"]), 1)
    return k


def write() -> dict:
    k = compute()
    (ROOT / "results" / "key_numbers.json").write_text(json.dumps(k, indent=1, ensure_ascii=False), encoding="utf-8")
    return k


if __name__ == "__main__":
    for key, v in write().items():
        print(f"{key:40s} {v}")
