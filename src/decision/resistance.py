"""Classement de la résistance des épisodes de confrontation (protocole v3, section A, figée avant ce code).

    python -m src.decision.resistance

Entrées : Data/metadata/resistance_observations.csv et resistance_defense_coding.csv
(tools/verified_resistance_observations.py). Sorties (Data/processed/) :
- resistance_intervals.csv   intervalle de chaque critère, par scénario (enveloppe, Arrien, vulgate)
- resistance_smaa.csv        SMAA-2 : acceptabilité des rangs, rang moyen, intervalles, par scénario et variante
- resistance_dominance.csv   paires en dominance nécessaire et arêtes du diagramme de Hasse
- resistance_D.csv           intervalle de difficulté D de chaque épisode (pour le modèle d'itinéraire)
- resistance_comparisons.csv comparaisons entre sources, critère par critère (règle des 10 %)
- resistance_summary.json    synthèse (classables, τ de Kendall, erreurs de Monte-Carlo…)

Rappels du protocole : aucune valeur manquante imputée ; une borne absente est prise dans l'étendue observée du
critère (hypothèse déclarée) ; le classement décrit une résistance observée dans les sources, sans valeur de
recommandation.
"""
from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
META, PROC = ROOT / "Data" / "metadata", ROOT / "Data" / "processed"
CRITERES = ["R1", "R2", "R3", "R4", "R5"]
LIBELLES = {"R1": "durée de la résistance (jours)", "R2": "effectifs adverses", "R3": "pertes macédoniennes",
            "R4": "pertes adverses", "R5": "nature de la défense (1–5)"}
LOG = {"R1", "R2", "R3", "R4"}
BATAILLES_JOUR_UNIQUE = ["E02", "E07", "E12", "E20"]       # A.3 : engagement unique → R1 = 1 jour (règle de codage)
EPISODES = ["E02", "E04", "E05", "E07", "E08", "E09", "E12", "E15", "E18", "E19", "E20", "E22"]
SEUIL = 3
SEED, N_DRAWS = 20261213, 20000
TRADITIONS = {"enveloppe": None, "arrien": "Arrien (Ptolémée, Aristobule)",
              "vulgate": "vulgate (Diodore, Quinte-Curce, Justin)"}
VARIANTES = {"principale": CRITERES, "V1_sans_R4": ["R1", "R2", "R3", "R5"], "V2_sans_R5": ["R1", "R2", "R3", "R4"],
             "V3_sans_R1_batailles": CRITERES}
TOL = 0.10


def load():
    obs = pd.read_csv(META / "resistance_observations.csv")
    obs = obs[obs.retenu]
    dfn = pd.read_csv(META / "resistance_defense_coding.csv").set_index("episode")
    ev = pd.read_csv(PROC / "historical_events.csv").set_index("event_id")
    return obs, dfn, ev


def intervals(obs: pd.DataFrame, dfn: pd.DataFrame, scenario: str, battle_rule: bool = True) -> pd.DataFrame:
    """Intervalle brut [bas, haut] de chaque (épisode, critère) ; None = borne inconnue ; documente = au moins une
    valeur (ou la règle de codage, ou la cote R5)."""
    trad = TRADITIONS[scenario]
    o = obs if trad is None else obs[obs.tradition == trad]
    rows = []
    for ep in EPISODES:
        for c in CRITERES:
            if c == "R5":
                v = float(dfn.loc[ep, "cote_R5"])
                rows.append(dict(episode=ep, critere=c, documente=True, bas=v, haut=v, n=1, sources="cote R5 (Arrien)"))
                continue
            if c == "R1" and ep in BATAILLES_JOUR_UNIQUE:
                rows.append(dict(episode=ep, critere=c, documente=battle_rule, bas=1.0 if battle_rule else None,
                                 haut=1.0 if battle_rule else None, n=0, sources="règle : engagement unique"
                                 if battle_rule else "—"))
                continue
            x = o[(o.episode == ep) & (o.critere == c)]
            if x.empty:
                rows.append(dict(episode=ep, critere=c, documente=False, bas=None, haut=None, n=0, sources="—"))
                continue
            lows, highs = x.borne_basse, x.borne_haute
            bas = None if lows.isna().any() else float(lows.min())        # enveloppe : plus petite borne basse
            haut = None if highs.isna().any() else float(highs.max())     # … et plus grande borne haute
            rows.append(dict(episode=ep, critere=c, documente=True, bas=bas, haut=haut, n=len(x),
                             sources=", ".join(x.obs_id)))
    return pd.DataFrame(rows)


def classable(iv: pd.DataFrame, crits) -> dict:
    d = iv[iv.critere.isin(crits)].groupby("episode").documente.sum()
    return {ep: int(d.get(ep, 0)) >= SEUIL for ep in EPISODES}


def to_scale(c: str, v):
    return None if v is None or pd.isna(v) else (float(np.log10(v)) if c in LOG else float(v))


def normalized(iv: pd.DataFrame, crits, cls: dict) -> dict:
    """Bornes transformées puis normalisées [0, 1] par critère, sur l'étendue observée des épisodes classables ;
    une borne inconnue prend la borne de l'étendue (hypothèse A.3)."""
    out = {}
    eps = [e for e in EPISODES if cls[e]]
    for c in crits:
        sub = iv[(iv.critere == c) & iv.episode.isin(eps)]
        vals = [to_scale(c, v) for v in list(sub.bas) + list(sub.haut)]
        vals = [v for v in vals if v is not None]
        lo, hi = (min(vals), max(vals)) if vals else (0.0, 1.0)
        span = hi - lo if hi > lo else 1.0
        for r in sub.itertuples():
            if not r.documente:
                out[(r.episode, c)] = (0.0, 1.0, False)
                continue
            b = to_scale(c, r.bas)
            h = to_scale(c, r.haut)
            b = lo if b is None else b
            h = hi if h is None else h
            out[(r.episode, c)] = ((b - lo) / span, (h - lo) / span, True)
    return out


def necessary_dominance(norm: dict, crits, cls: dict) -> list[tuple]:
    eps = [e for e in EPISODES if cls[e]]
    pairs = []
    for a in eps:
        for b in eps:
            if a == b:
                continue
            common = [c for c in crits if norm[(a, c)][2] and norm[(b, c)][2]]
            if len(common) < SEUIL:
                continue
            if all(norm[(a, c)][0] >= norm[(b, c)][1] - 1e-12 for c in common) and \
                    any(norm[(a, c)][0] > norm[(b, c)][1] + 1e-12 for c in common):
                pairs.append((a, b, len(common)))
    return pairs


def hasse(pairs) -> list[tuple]:
    import networkx as nx
    g = nx.DiGraph()
    g.add_edges_from((a, b) for a, b, _ in pairs)
    if not nx.is_directed_acyclic_graph(g):
        raise ValueError("la dominance nécessaire contient un cycle : incohérence des données")
    return sorted(nx.transitive_reduction(g).edges())


def smaa(norm: dict, crits, cls: dict, seed: int = SEED, n: int = N_DRAWS):
    """SMAA-2 : poids Dirichlet(1,…,1), valeurs uniformes dans les intervalles normalisés."""
    eps = [e for e in EPISODES if cls[e]]
    rng = np.random.default_rng(seed)
    K, E = len(crits), len(eps)
    w = rng.dirichlet(np.ones(K), size=n)                                   # (n, K)
    lo = np.array([[norm[(e, c)][0] for c in crits] for e in eps])          # (E, K)
    hi = np.array([[norm[(e, c)][1] for c in crits] for e in eps])
    x = lo[None] + (hi - lo)[None] * rng.random((n, E, K))                  # (n, E, K)
    score = np.einsum("nek,nk->ne", x, w)
    order = np.argsort(-score, axis=1, kind="stable")
    ranks = np.empty_like(order)
    ranks[np.arange(n)[:, None], order] = np.arange(1, E + 1)[None]
    acc = np.stack([(ranks == r).mean(axis=0) for r in range(1, E + 1)], axis=1)   # (E, E) : b_i^r
    return eps, ranks, score, acc


def comparisons(obs: pd.DataFrame) -> pd.DataFrame:
    """Règle déclarée : deux valeurs ponctuelles de même périmètre concordent si l'écart relatif ≤ 10 % ; une borne
    et une valeur sont compatibles si la valeur respecte la borne."""
    rows = []
    for (ep, c), g in obs.groupby(["episode", "critere"]):
        for a, b in combinations(g.itertuples(), 2):
            pa = a.borne_basse == a.borne_haute and pd.notna(a.borne_basse)
            pb = b.borne_basse == b.borne_haute and pd.notna(b.borne_basse)
            if pa and pb:
                gap = abs(a.borne_basse - b.borne_basse) / max(a.borne_basse, b.borne_basse)
                verdict = "concordance" if gap <= TOL else "contradiction"
            else:
                al, ah = (a.borne_basse if pd.notna(a.borne_basse) else -np.inf), (a.borne_haute if pd.notna(a.borne_haute) else np.inf)
                bl, bh = (b.borne_basse if pd.notna(b.borne_basse) else -np.inf), (b.borne_haute if pd.notna(b.borne_haute) else np.inf)
                gap = None
                verdict = "compatible (bornes)" if max(al, bl) <= min(ah, bh) else "incompatible (bornes)"
            rows.append(dict(episode=ep, critere=c, a=a.obs_id, b=b.obs_id, tradition_a=a.tradition,
                             tradition_b=b.tradition, independantes=a.tradition != b.tradition,
                             ecart_relatif=None if gap is None else round(gap, 3), verdict=verdict))
    return pd.DataFrame(rows)


def build() -> dict:
    obs, dfn, ev = load()
    out_iv, out_smaa, out_dom, summary = [], [], [], dict(seed=SEED, tirages=N_DRAWS, seuil=SEUIL, scenarios={})
    mean_ranks = {}
    for scen in TRADITIONS:
        for var, crits in VARIANTES.items():
            if scen != "enveloppe" and var != "principale":
                continue                                  # variantes de sensibilité : sur l'enveloppe seulement
            iv = intervals(obs, dfn, scen, battle_rule=(var != "V3_sans_R1_batailles"))
            cls = classable(iv, crits)
            norm = normalized(iv, crits, cls)
            if var == "principale":
                out_iv.append(iv.assign(scenario=scen))
            pairs = necessary_dominance(norm, crits, cls)
            edges = set(hasse(pairs)) if pairs else set()
            out_dom += [dict(scenario=scen, variante=var, domine=a, est_domine=b, criteres_communs=k,
                             arete_hasse=(a, b) in edges) for a, b, k in pairs]
            eps, ranks, score, acc = smaa(norm, crits, cls)
            for i, e in enumerate(eps):
                row = dict(scenario=scen, variante=var, episode=e, libelle=ev.loc[e, "label_fr"],
                           annee=int(ev.loc[e, "year_bce"]), rang_moyen=round(float(ranks[:, i].mean()), 2),
                           rang_p05=int(np.percentile(ranks[:, i], 5)), rang_p95=int(np.percentile(ranks[:, i], 95)),
                           score_p05=round(float(np.percentile(score[:, i], 5)), 3),
                           score_p50=round(float(np.percentile(score[:, i], 50)), 3),
                           score_p95=round(float(np.percentile(score[:, i], 95)), 3),
                           criteres_documentes=int(iv[(iv.episode == e) & iv.critere.isin(crits)].documente.sum()))
                row.update({f"b{r + 1}": round(float(acc[i, r]), 4) for r in range(len(eps))})
                out_smaa.append(row)
            if var == "principale":
                mean_ranks[scen] = {e: float(ranks[:, i].mean()) for i, e in enumerate(eps)}
            summary["scenarios"][f"{scen}/{var}"] = dict(
                classables=[e for e in EPISODES if cls[e]], non_classables=[e for e in EPISODES if not cls[e]],
                paires_dominance=len(pairs), aretes_hasse=len(edges),
                erreur_mc_max=round(float(np.sqrt(0.25 / N_DRAWS)), 4))
    smaa_df = pd.DataFrame(out_smaa)
    # τ de Kendall entre Arrien et vulgate (épisodes classables dans les deux)
    from scipy.stats import kendalltau
    common = sorted(set(mean_ranks["arrien"]) & set(mean_ranks["vulgate"]))
    tau = kendalltau([mean_ranks["arrien"][e] for e in common], [mean_ranks["vulgate"][e] for e in common])
    summary["kendall_arrien_vulgate"] = dict(episodes=common, tau=round(float(tau.statistic), 3),
                                             p=round(float(tau.pvalue), 3), n=len(common))
    # intervalle de difficulté D (enveloppe, variante principale) ; non classable : [0 ; 1]
    main = smaa_df[(smaa_df.scenario == "enveloppe") & (smaa_df.variante == "principale")].set_index("episode")
    D = pd.DataFrame([dict(episode=e, libelle=ev.loc[e, "label_fr"], annee=int(ev.loc[e, "year_bce"]),
                           classable=e in main.index,
                           D_bas=float(main.loc[e, "score_p05"]) if e in main.index else 0.0,
                           D_haut=float(main.loc[e, "score_p95"]) if e in main.index else 1.0,
                           source="SMAA, enveloppe, quantiles 5 % et 95 %" if e in main.index
                           else "non classable : D inconnu dans [0 ; 1]") for e in EPISODES])
    comp = comparisons(obs)
    summary["comparaisons"] = comp.verdict.value_counts().to_dict()
    PROC.mkdir(parents=True, exist_ok=True)
    pd.concat(out_iv).to_csv(PROC / "resistance_intervals.csv", index=False, encoding="utf-8")
    smaa_df.to_csv(PROC / "resistance_smaa.csv", index=False, encoding="utf-8")
    pd.DataFrame(out_dom).to_csv(PROC / "resistance_dominance.csv", index=False, encoding="utf-8")
    D.to_csv(PROC / "resistance_D.csv", index=False, encoding="utf-8")
    comp.to_csv(PROC / "resistance_comparisons.csv", index=False, encoding="utf-8")
    (PROC / "resistance_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


if __name__ == "__main__":
    s = build()
    print(json.dumps(s, ensure_ascii=False, indent=1))
