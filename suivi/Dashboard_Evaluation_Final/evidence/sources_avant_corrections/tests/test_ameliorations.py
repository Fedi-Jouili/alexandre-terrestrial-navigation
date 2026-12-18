"""Améliorations des données (2026-12-17) : contrôles de provenance, d'honnêteté et de non-régression."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "Data" / "processed"
sys.path.insert(0, str(ROOT / "tools"))


def _js(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


needs = pytest.mark.skipif(not (PROC / "climate_geography_enrichment_summary.json").exists(), reason="enrichissements non calculés")


@needs
def test_enrichissement_climat_sans_valeur_inventee():
    e = pd.read_csv(PROC / "climate_enrichment.csv")
    assert e.point_id.nunique() == 43 and len(e) == 43 * 12
    assert not (e[["vent_2m_m_s", "humidite_rel_pct"]] == -999).any().any()          # sentinelle POWER jamais gardée
    # correction = gradient × écart d'altitude, exactement
    assert ((e.tmax_corrige_c - (e.tmax_c - 0.0065 * e.ecart_altitude_m)).abs() < 0.011).all()
    assert (e.tmax_corrige_bas_c <= e.tmax_corrige_c + 1e-9).all() and (e.tmax_corrige_c <= e.tmax_corrige_haut_c + 1e-9).all()


@needs
def test_era5_et_ecart_en_montagne_comme_ecrit_dans_le_rapport():
    x = pd.read_csv(PROC / "climate_era5_crosscheck.csv")
    assert x.point_id.nunique() == 15
    assert x.groupby("point_id").ecart_tmax_c.mean().abs().max() > 3          # « l'écart dépasse 3 °C en montagne »


@needs
def test_hydrographie_indique_la_source():
    n = pd.read_csv(PROC / "case_hydrography_nodes.csv")
    assert {"distance_riviere_km", "distance_eau_awmc_km", "eau_documentee"} <= set(n.columns)
    assert len(n) == 15


def test_bematistes_jamais_calcules_sans_localisation():
    d = pd.read_csv(PROC / "bematist_detour.csv")
    c, nc = d[d.statut == "calculé"], d[d.statut != "calculé"]
    assert c.de_pleiades.notna().all() and c.vers_pleiades.notna().all()
    assert nc.orthodromie_km.isna().all() if "orthodromie_km" in nc else True
    assert set(nc.raison.str.extract(r": (.*)$")[0]) <= {"non localisée", "fleuve", "région"}
    v = pd.read_csv(ROOT / "Data/metadata/verified_event_observations.csv").set_index("oid")
    for r in d.itertuples():
        assert str(r.valeur) in v.loc[r.observation, "valeur"]                # valeur reprise d'une observation vérifiée


def test_double_codage_r5_aveugle_et_verifie():
    s = _js("Data/processed/r5_double_coding_summary.json")
    assert "agents d'IA" in s["nature_des_codeurs"]
    assert s["extraits_verifies"] == s["extraits"] == 24
    d = pd.read_csv(PROC / "r5_double_coding.csv")
    o = pd.read_csv(ROOT / "Data/metadata/resistance_defense_coding.csv").set_index("episode")
    assert (d.cote_origine == d.episode.map(o.cote_R5)).all()                # cotes d'origine inchangées


def test_extension_resistance_sans_toucher_au_protocole_fige():
    import verifier_extraits as ve
    J = _js("Data/metadata/ameliorations/episodes_supplementaires.json")
    obs = [o for e in J["episodes"] for o in e["observations"]]
    assert all(ve.verifier(o)[0] for o in obs)                                 # 35 extraits mot pour mot
    base = _js("Data/processed/resistance_summary.json")
    assert len(base["scenarios"]["enveloppe/principale"]["classables"]) == 9   # résultats à 12 épisodes inchangés
    assert "X01" not in set(pd.read_csv(PROC / "resistance_smaa.csv").episode)
    x = _js("Data/processed/resistance_extension/extension_summary.json")
    assert x["episodes"] == 16 and "hors protocole" in x["statut"]
    # prisonniers et esclaves vendus jamais comptés comme tués
    for o in obs:
        if o["critere"] == "R4" and any(w in o["perimetre"].lower() for w in ("captur", "vendus", "esclave")):
            assert o["retenu"] is False


def test_verificateur_rejette_un_extrait_absent():
    import verifier_extraits as ve
    ok, _ = ve.verifier(dict(source="arrien", livre=4, chapitre=3, extrait="ceci n'est pas dans le texte d'Arrien, chapitre trois"))
    assert not ok
    ok, _ = ve.verifier(dict(source="arrien", livre=4, chapitre=2, extrait="Alexander encamped around these and besieged them for one day"))
    assert not ok                                                              # chapitre voisin refusé


def test_equipement_extraits_et_valeurs_controles():
    e = pd.read_csv(ROOT / "Data/metadata/army_equipment_observations.csv")
    assert e.extrait_verifie.all()
    assert set(e.controle_valeur) <= {"lisible dans l'extrait", "mention non chiffrée"}      # aucune valeur « à relire »
    assert (e[e.valeur.notna()].controle_valeur == "lisible dans l'extrait").all()
    d95 = e[(e.source == "diodore") & (e.chapitre == 95) & (e.valeur == 25000)]
    assert len(d95) == 1                                                                  # exemple cité dans le rapport
    assert len(e[(e.source == "plutarque") & (e.chapitre == 37)]) >= 1
