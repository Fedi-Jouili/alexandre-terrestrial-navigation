"""Validation des modèles logistiques sur trois cas réels (protocole v3, section G ; mission, phase G).

Calage et validation sont séparés. Un accord est une cohérence, pas une preuve d'optimalité (E2). Un désaccord est
rapporté et analysé, jamais corrigé en modifiant les paramètres après coup.

- Hindou Kouch : la traversée de 327 (Arrien 4.22 : 10 jours, sens inverse, sans neige) VALIDE la vitesse de base
  et le facteur de montagne ; celle de 329 (Diodore 17.83 : 16 jours ; Quinte-Curce 7.3 : 17 jours ; neige rapportée)
  sert seulement à CALER le facteur de neige s.
- Gédrosie : ordre de grandeur (Arrien 6.24 : 60 jours d'Ora à Pura) ; pertes rapportées (Arrien 6.24–25,
  Plutarque 66) face aux déficits du modèle.
- Portes persiques : distance Suse–Persépolis d'Ératosthène (Strabon 15.3.1) face au facteur de détour f ; options
  (forcer ou contourner le passage, route des chariots) face aux faits rapportés.
- Sensibilité : rations (Hérodote, Polybe, Thucydide), climat (± 1 écart-type interannuel), vitesses (corpus).
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pandas as pd

from . import model as lm

F_GRID = np.round(np.linspace(*lm.F_PLAGE, 31), 3)
M_GRID = np.round(np.linspace(*lm.M_PLAGE, 51), 3)
S_GRID = np.round(np.linspace(*lm.S_PLAGE, 61), 3)


def _jours(arcs, f, m, s, v):
    """Jours de traversée (arrondi au jour supérieur par arc) ; s appliqué à chaque arc (neige RAPPORTÉE)."""
    return sum(max(1, math.ceil(a.ortho_km * f / (v * (m if a.alt_max >= lm.ALT_MONTAGNE else 1.0) * s) - 1e-9))
               for a in arcs)


def hindou_kouch(net: lm.Reseau, b: lm.Besoins) -> dict:
    cross = [a for a in net.arcs if a.leg_id in ("HK-a", "HK-b")]
    v = b.vitesse
    d327 = np.array([[_jours(cross, f, m, 1.0, v) for m in M_GRID] for f in F_GRID])
    ok327 = d327 == 10
    out = dict(
        validation_327=dict(source="Arrien 4.22 (10 jours, sens inverse, sans neige)", observe=10,
                            modele_min=int(d327.min()), modele_max=int(d327.max()),
                            dans_la_plage=bool(d327.min() <= 10 <= d327.max()),
                            part_plage_compatible=round(float(ok327.mean()), 3),
                            m_compatible=[float(M_GRID[ok327.any(0)].min()), float(M_GRID[ok327.any(0)].max())]
                            if ok327.any() else None,
                            m_continu_si_f=[round(f * sum(a.ortho_km for a in cross) / (v * 10), 3) for f in lm.F_PLAGE]))
    # calage de s sur 329 : (f, m) libres dans leurs plages ; puis (f, m) restreints à ceux compatibles avec 327
    libre, joint = [], []
    for s in S_GRID:
        d = np.array([[_jours(cross, f, m, s, v) for m in M_GRID] for f in F_GRID])
        hit = (d >= 16) & (d <= 17)
        if hit.any():
            libre.append(float(s))
        if (hit & ok327).any():
            joint.append(float(s))
    out["calage_329"] = dict(source="Diodore 17.83 (16 jours) ; Quinte-Curce 7.3 (17 jours) ; neige rapportée (WX01, WX02)",
                             observe=[16, 17], s_compatible_libre=[min(libre), max(libre)] if libre else None,
                             s_compatible_meme_trace_que_327=[min(joint), max(joint)] if joint else None,
                             s_continu_meme_trace=[round(10 / 17, 3), round(10 / 16, 3)],
                             remarque="hypothèse : même tracé, même f et même m en 329 et en 327 (non documentée)")
    alert = {lm.MOIS_FR[m - 1]: [a.leg_id for a in cross if a.neige_alerte(m)] for m in (2, 3, 4, 5)}
    out["regle_alerte_neige"] = dict(arcs_en_alerte_par_mois=alert,
                                     constat="les normales 2001–2025 ne signalent la neige (≥ 1 mm/j) qu'en hiver ; "
                                             "les sources décrivent une neige profonde au début du printemps 329")
    return out


def gedrosie(net: lm.Reseau, b: lm.Besoins, vitesses: dict) -> dict:
    a = next(x for x in net.arcs if x.leg_id == "GD-c3")
    rows = []
    for nom, v in vitesses.items():
        for f in lm.F_PLAGE:
            rows.append(dict(vitesse=nom, km_j=round(v, 1), f=f, jours=math.ceil(a.ortho_km * f / v - 1e-9)))
    lo, hi = a.ortho_km * lm.F_PLAGE[0], a.ortho_km * lm.F_PLAGE[1]
    return dict(source="Arrien 6.24 : 60 jours d'Ora (Rhambakia) à Pura", observe=60, arc="GD-c3", tableau=rows,
                vitesse_implicite_km_j=[round(lo / 60, 1), round(hi / 60, 1)],
                rapport_observe_modele=[round(60 / max(r["jours"] for r in rows), 1),
                                        round(60 / min(r["jours"] for r in rows), 1)],
                limite="Pura n'est pas localisée dans Pleiades : le point de région E23 la remplace, la distance du "
                       "tronçon en dépend ; Arrien 6.24 rapporte des étapes allongées par la recherche de l'eau (SU09)")


def portes_persiques(net: lm.Reseau, b: lm.Besoins) -> dict:
    a = next(x for x in net.arcs if x.leg_id == "PG-3")
    st_lo, st_hi = b.stade_km
    d_lo, d_hi = 4200 * st_lo, 4200 * st_hi
    return dict(source="Strabon 15.3.1 (d'après Ératosthène) : Suse–Persépolis, 4 200 stades",
                distance_km=[round(d_lo, 1), round(d_hi, 1)], orthodromie_km=a.ortho_km,
                f_implicite=[round(d_lo / a.ortho_km, 3), round(d_hi / a.ortho_km, 3)], f_protocole=list(lm.F_PLAGE),
                recouvrement=bool(d_lo / a.ortho_km <= lm.F_PLAGE[1]),
                neige_janvier_E15_mm_j=None)


def sensibilite(net: lm.Reseau, b: lm.Besoins, chemin: list, mois: int, vitesses: dict) -> pd.DataFrame:
    """Effet des rations, du climat et de la vitesse sur un itinéraire fixé (scénario milieu, sans attente)."""
    base = lm.Scenario(mois=mois, f=1.35, m=0.75, s=0.7, attente=False)
    rows = []

    def run(groupe, valeur, sc):
        r = lm.simuler(net, sc, b, chemin, vivres_dur=False)
        rows.append(dict(cas=net.cas, groupe=groupe, valeur=valeur, **{k: r[k] for k in (
            "duree", "deficit_eau", "deficit_vivres", "R_hommes", "R_chevaux", "jours_chaleur")}))
    for k, kg in b.rations.items():
        run("ration", f"{k} ({kg:.3f} kg/j)", replace(base, ration_kg=kg))
    for d in (-1.0, 0.0, 1.0):
        run("climat", f"Tmax {d:+.0f} écart-type", replace(base, dT_sd=d))
    for nom, v in vitesses.items():
        run("vitesse", f"{nom} ({v:.1f} km/j)", replace(base, vitesse=v))
    return pd.DataFrame(rows)
