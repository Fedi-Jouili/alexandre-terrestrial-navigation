"""Tests d'intégrité des données historiques (raw, processed) et de cohérence des livrables."""
import hashlib
import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
D = ROOT / "Data"
PROC = D / "processed"

needs_processed = pytest.mark.skipif(not (PROC / "places.csv").exists(), reason="pipeline non exécuté")


def test_raw_files_match_logged_sha256():
    log = pd.read_csv(D / "metadata" / "download_log.csv")
    ok = log[log.status == "Téléchargé et validé"].dropna(subset=["sha256"])
    checked = 0
    for r in ok.drop_duplicates("local_path", keep="last").itertuples():
        p = ROOT / r.local_path.replace("\\", "/")
        if not p.exists():
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        assert h == r.sha256, f"fichier brut modifié : {r.local_path}"
        checked += 1
    assert checked >= 10


@needs_processed
def test_places_ids_and_coordinates():
    p = pd.read_csv(PROC / "places.csv")
    assert p.place_id.is_unique
    c = p.dropna(subset=["lat", "lon"])
    assert c.lat.between(20, 48).all() and c.lon.between(15, 80).all()
    assert set(p.temporal_status) <= {"compatible", "datation incertaine"}


@needs_processed
def test_events_are_cited_verified_and_chronological():
    ev = pd.read_csv(PROC / "historical_events.csv")
    assert ev.event_id.is_unique
    assert ev.toponym_in_cited_text.all()
    assert ev.year_bce.between(323, 334).all()
    assert ev.sort_values("event_id").year_bce.is_monotonic_decreasing   # ordre chronologique du registre
    assert (ev.year_ce_astronomical == 1 - ev.year_bce).all()


@needs_processed
def test_event_places_exist_and_resolutions_are_candidates():
    ev = pd.read_csv(PROC / "historical_events.csv")
    places = set(pd.read_csv(PROC / "places.csv").place_id)
    assert set(ev.place_id.dropna()) <= places
    res = pd.read_csv(D / "metadata" / "match_resolutions.csv")
    cands = ev.set_index("event_id").candidates
    for r in res.itertuples():
        assert r.chosen_place_id in str(cands[r.event_id]).split(";")


@needs_processed
def test_observations_all_verified_in_text():
    obs = pd.read_csv(PROC / "historical_observations.csv")
    assert obs.evidence_phrase_found.all()


@needs_processed
def test_connections_reference_known_events():
    conn = pd.read_csv(PROC / "historical_connections.csv")
    ev = set(pd.read_csv(PROC / "historical_events.csv").event_id)
    s = conn[conn.relation == "SUCCESSION_NARRATIVE"]
    assert set(s.from_event) <= ev and set(s.to_event) <= ev
    assert (s.great_circle_km > 0).all()


def test_haversine_known_distance():
    from src.preprocessing.pipeline import haversine_km
    # Paris (48.8566, 2.3522) – Londres (51.5074, -0.1278) ≈ 344 km
    assert abs(haversine_km(48.8566, 2.3522, 51.5074, -0.1278) - 344) < 3


def test_name_normalisation():
    from src.preprocessing.pipeline import norm
    assert norm("Halikarnassós") == "halikarnassos"
    assert norm("Tyrus/Col. Septimia") == "tyruscolseptimia"


KEYS = ROOT / "results" / "key_numbers.json"


@pytest.mark.skipif(not KEYS.exists(), reason="chiffres clés non calculés")
def test_report_and_poster_quote_current_key_numbers():
    """Les chiffres du rapport et du poster doivent être ceux de key_numbers.json (aucune saisie manuelle)."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_report import fmt
    K = json.loads(KEYS.read_text(encoding="utf-8"))
    from src.evaluation.key_numbers import compute
    fresh = compute()
    assert fresh == K, "key_numbers.json n'est plus à jour : relancer le notebook 10"
    # Toutes les clés citées dans les sources (motif volontairement large, indépendant de celui des scripts de
    # génération) doivent être remplacées par leur valeur courante dans les documents produits.
    rep = ROOT / "reports" / "rapport.md"     # rapport initial archivé (reports/archive_rapport_initial/) : ignoré
    if rep.exists():
        txt = rep.read_text(encoding="utf-8")
        src = (ROOT / "reports" / "report_source.md").read_text(encoding="utf-8")
        used = {k for k in re.findall(r"\{([^{}$\\]+)\}", src) if k in K}
        assert len(used) >= 20, "trop peu de clés détectées dans report_source.md"
        for k in used:
            assert "{" + k + "}" not in txt, f"clé {k} non remplacée dans le rapport"
            assert fmt(K[k]) in txt, f"{k} absent ou obsolète dans le rapport"
        body = txt.split("Chiffres clés")[0]           # l'annexe A liste les noms de clés : elle est exclue
        for k in (k for k in K if "_" in k):          # « events », « observations » sont aussi des mots courants
            assert k not in body, f"nom de clé brut « {k} » dans le texte du rapport"
    pos = ROOT / "poster" / "poster.tex"
    if pos.exists():
        txt = pos.read_text(encoding="utf-8")
        tpl = (ROOT / "poster" / "poster_template.tex").read_text(encoding="utf-8")
        used = set(re.findall(r"<<([^<>\s][^<>]*)>>", tpl))
        assert used and used <= set(K), f"clés inconnues dans le gabarit du poster : {used - set(K)}"
        assert not re.search(r"<<[^<>\s][^<>]*>>", txt), "marqueur non remplacé dans poster.tex"
        for k in used:
            assert fmt(K[k]).replace(" ", "~") in txt, f"{k} absent ou obsolète dans le poster"


@pytest.mark.skipif(not (D / "figures" / "figure_catalog.csv").exists(), reason="aucune figure produite")
def test_figure_catalog_one_row_per_existing_figure():
    cat = pd.read_csv(D / "figures" / "figure_catalog.csv")
    assert not cat.figure.duplicated().any(), "figure cataloguée plusieurs fois"
    for f in cat.figure:
        assert (D / "figures" / f"{f}.png").exists(), f"PNG manquant : {f}"
