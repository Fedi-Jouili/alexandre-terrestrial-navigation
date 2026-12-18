"""Extension du classement de résistance à 4 épisodes supplémentaires (amélioration des données, 2026-12-16).

    python tools/resistance_extension.py

Les 12 épisodes du protocole figé et leurs résultats (Data/processed/resistance_*.csv) ne sont PAS modifiés. Ce
script rejoue la même méthode (src/decision/resistance.py : intervalles, classabilité, dominance nécessaire, SMAA-2,
même graine) sur 16 épisodes, en mémoire. Ses sorties vont dans Data/processed/resistance_extension/.

Épisodes ajoutés : X01 Thèbes (335), X02 Cyropolis (329), X03 Massaga (327), X04 Sangala (326). Les observations
viennent de Data/metadata/ameliorations/episodes_supplementaires.json : relevé d'un agent d'IA, dont les 35 extraits
ont été vérifiés mot pour mot dans les chapitres cités (tools/verifier_extraits.py). Seules les observations
« retenu » entrent dans le calcul. Les cotes R5 viennent de l'extrait d'Arrien cité. Règle A.3 : les épisodes
partiels d'une même source sont sommés en borne inférieure (Sangala, Arrien : 17 000 + 500 tués).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from src.decision import resistance as rs  # noqa: E402
import verifier_extraits as ve  # noqa: E402

OUT = ROOT / "Data" / "processed" / "resistance_extension"
NOUVEAUX = {"X01": ("Prise de Thèbes", 335), "X02": ("Siège de Cyropolis", 329), "X03": ("Siège de Massaga", 327),
            "X04": ("Prise de Sangala", 326)}
TRAD = {"arrien": "Arrien (Ptolémée, Aristobule)", "vulgate": "vulgate (Diodore, Quinte-Curce, Justin)",
        "plutarque": "Plutarque (sources multiples)"}


def nouvelles_observations() -> tuple[pd.DataFrame, pd.DataFrame]:
    J = json.loads((ROOT / "Data/metadata/ameliorations/episodes_supplementaires.json").read_text(encoding="utf-8"))
    rows, r5, k = [], [], 0
    for e in J["episodes"]:
        for o in e["observations"]:
            ok, msg = ve.verifier(o)
            if not ok:
                raise SystemExit(f"extrait non vérifié ({e['episode']} {o['critere']}) : {msg}")
            if o["critere"] == "R5":
                r5.append(dict(episode=e["episode"], cote_R5=int(o["borne_basse"]), libelle="ville fortifiée",
                               citation=f"Arr. Anab. {o['livre']}.{o['chapitre']}", extrait=o["extrait"], verifie=True))
                continue
            k += 1
            cit = (f"{o['source']} {o['livre']}.{o['chapitre']}" if o["livre"] else f"{o['source']} {o['chapitre']}")
            rows.append(dict(obs_id=f"X{k:03d}", episode=e["episode"], critere=o["critere"], borne_basse=o["borne_basse"],
                             borne_haute=o["borne_haute"], qualificatif=o["qualificatif"], perimetre=o["perimetre"],
                             retenu=bool(o["retenu"]), tradition=TRAD[o["tradition"]], auteur=o["auteur"], citation=cit,
                             extraits=o["extrait"], origine="amélioration 2026-12-16 (agent d'IA, extrait vérifié)",
                             remarque=o["remarque"], verification="mot pour mot (tools/verifier_extraits.py)"))
    obs = pd.DataFrame(rows)
    # règle A.3 : somme des épisodes partiels de Sangala chez Arrien (prise : 17 000 ; sortie nocturne : 500)
    part = obs[(obs.episode == "X04") & (obs.critere == "R4") & obs.retenu & (obs.tradition == TRAD["arrien"])]
    assert sorted(part.borne_basse) == [500, 17000]
    somme = part.iloc[0].to_dict() | dict(obs_id="X-SOMME", borne_basse=17500.0, borne_haute=None,
                                         qualificatif="somme d'épisodes partiels (borne inférieure)",
                                         perimetre="prise (17 000) + sortie nocturne (500)", citation="arrien 5.24",
                                         extraits=" | ".join(part.extraits), remarque="règle A.3")
    obs = pd.concat([obs[~obs.obs_id.isin(part.obs_id)], pd.DataFrame([somme])], ignore_index=True)
    return obs, pd.DataFrame(r5).set_index("episode")


def main() -> int:
    obs0, dfn0, ev0 = rs.load()
    obsX, dfnX = nouvelles_observations()
    obs = pd.concat([obs0, obsX[obsX.retenu]], ignore_index=True)
    dfn = pd.concat([dfn0, dfnX])
    ev = pd.concat([ev0, pd.DataFrame([dict(event_id=k, label_fr=v[0], year_bce=v[1]) for k, v in NOUVEAUX.items()]).set_index("event_id")])
    base = json.loads((ROOT / "Data/processed/resistance_summary.json").read_text(encoding="utf-8"))
    base_smaa = pd.read_csv(ROOT / "Data/processed/resistance_smaa.csv")
    OUT.mkdir(parents=True, exist_ok=True)
    rs.EPISODES = rs.EPISODES + list(NOUVEAUX)
    rs.PROC = OUT
    rs.load = lambda: (obs, dfn, ev)
    S = rs.build()
    obsX.to_csv(OUT / "observations_supplementaires.csv", index=False, encoding="utf-8")
    ext = pd.read_csv(OUT / "resistance_smaa.csv")
    a = base_smaa[(base_smaa.scenario == "enveloppe") & (base_smaa.variante == "principale")].set_index("episode")
    b = ext[(ext.scenario == "enveloppe") & (ext.variante == "principale")].set_index("episode")
    rangs = [dict(episode=e, libelle=b.loc[e, "libelle"], rang_moyen_16=float(b.loc[e, "rang_moyen"]),
                  rang_moyen_12=(float(a.loc[e, "rang_moyen"]) if e in a.index else None)) for e in b.index]
    ordre12 = [e for e in a.sort_values("rang_moyen").index]
    ordre16_sur12 = [e for e in b.sort_values("rang_moyen").index if e in a.index]
    from scipy.stats import kendalltau
    tau = kendalltau([ordre12.index(e) for e in a.index], [ordre16_sur12.index(e) for e in a.index]).statistic
    R = dict(statut="extension hors protocole figé ; les résultats à 12 épisodes ne sont pas modifiés",
             episodes=len(rs.EPISODES), observations_ajoutees=int(obsX.retenu.sum()), observations_ecartees=int((~obsX.retenu).sum()),
             classables_12=base["scenarios"]["enveloppe/principale"]["classables"],
             classables_16=S["scenarios"]["enveloppe/principale"]["classables"],
             paires_dominance_12=base["scenarios"]["enveloppe/principale"]["paires_dominance"],
             paires_dominance_16=S["scenarios"]["enveloppe/principale"]["paires_dominance"],
             kendall_ordre_12_episodes_avant_apres=round(float(tau), 3),
             kendall_arrien_vulgate_16=S["kendall_arrien_vulgate"], rangs=rangs,
             nature="classement descriptif de la résistance rapportée par les sources ; aucune valeur de recommandation")
    (OUT / "extension_summary.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in R.items() if k != "rangs"}, indent=1, ensure_ascii=False, default=float))
    print(pd.DataFrame(rangs).sort_values("rang_moyen_16").to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
