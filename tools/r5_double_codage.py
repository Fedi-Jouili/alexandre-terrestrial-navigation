"""Double codage en aveugle de R5 (« nature de la défense ») — amélioration des données, 2026-12-16.

    python tools/r5_double_codage.py

Deux codeurs indépendants ont coté les 12 épisodes sur l'échelle R5 du protocole figé, sans accès aux cotes
d'origine (Data/metadata/resistance_defense_coding.csv), en lisant seulement Arrien. Leurs réponses brutes sont dans
Data/metadata/ameliorations/r5_codeur_*.json.

**Nature des codeurs** : agents d'IA (même famille de modèles que l'assistant qui a fait le codage d'origine). Un
accord élevé mesure surtout la clarté de l'échelle et du texte ; il ne remplace pas un second codeur humain.

Mesures :
- extrait vérifié mot pour mot dans le chapitre cité (tools/verifier_extraits.py) ;
- accord brut ;
- κ de Cohen pondéré (poids quadratiques, échelle ordinale 1–5) entre chaque codeur et le codage d'origine, et entre
  les deux codeurs.

Les cotes d'origine ne sont pas modifiées (protocole figé).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import verifier_extraits as ve  # noqa: E402

AM = ROOT / "Data" / "metadata" / "ameliorations"


def kappa_pondere(a, b, k=5) -> float:
    a, b = np.asarray(a) - 1, np.asarray(b) - 1
    O = np.zeros((k, k))
    for x, y in zip(a, b):
        O[x, y] += 1
    W = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)]) / (k - 1) ** 2
    E = np.outer(O.sum(1), O.sum(0)) / O.sum()
    return float(1 - (W * O).sum() / (W * E).sum()) if (W * E).sum() else float("nan")


def main() -> int:
    orig = pd.read_csv(ROOT / "Data/metadata/resistance_defense_coding.csv").set_index("episode")
    rows, codes = [], {}
    for f in sorted(AM.glob("r5_codeur_*.json")):
        J = json.loads(f.read_text(encoding="utf-8"))
        k = J["codeur"]
        codes[k] = {}
        for c in J["codes"]:
            m = re.match(r"Arr\. Anab\. (\d+)\.(\d+)", c["citation"])
            ok, msg = ve.verifier(dict(source="arrien", livre=m.group(1), chapitre=m.group(2), extrait=c["extrait"])) if m else (False, "citation illisible")
            codes[k][c["episode"]] = c["cote"]
            rows.append(dict(codeur=k, episode=c["episode"], cote=c["cote"], cote_origine=int(orig.loc[c["episode"], "cote_R5"]),
                             accord=c["cote"] == int(orig.loc[c["episode"], "cote_R5"]), citation=c["citation"],
                             extrait=c["extrait"], extrait_verifie=ok, verification=msg or "présent mot pour mot",
                             confiance=c["confiance"], justification=c["justification"]))
    D = pd.DataFrame(rows)
    D.to_csv(ROOT / "Data/processed/r5_double_coding.csv", index=False, encoding="utf-8")
    eps = list(orig.index)
    o = [int(orig.loc[e, "cote_R5"]) for e in eps]
    S = dict(nature_des_codeurs="agents d'IA aveugles (sans accès aux cotes d'origine) ; un second codeur humain reste recommandé",
             episodes=len(eps), codeurs=sorted(codes),
             extraits_verifies=int(D.extrait_verifie.sum()), extraits=len(D),
             accord_brut={f"codeur_{k}_contre_origine": float(np.mean([codes[k][e] == oo for e, oo in zip(eps, o)])) for k in codes},
             kappa_pondere={f"codeur_{k}_contre_origine": round(kappa_pondere(o, [codes[k][e] for e in eps]), 3) for k in codes},
             desaccords=D[~D.accord][["codeur", "episode", "cote", "cote_origine"]].to_dict("records"),
             confiance_moyenne_ou_faible=sorted(set(D[D.confiance != "forte"].episode)))
    if len(codes) >= 2:
        k1, k2 = sorted(codes)[:2]
        S["kappa_pondere"][f"codeur_{k1}_contre_codeur_{k2}"] = round(kappa_pondere([codes[k1][e] for e in eps], [codes[k2][e] for e in eps]), 3)
    (ROOT / "Data/processed/r5_double_coding_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(S, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
