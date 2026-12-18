"""Mentions chiffrées d'équipement, de bêtes de somme, de chariots et de vivres (amélioration, 2026-12-17).

    python tools/equipement_observations.py

Entrée : Data/metadata/ameliorations/equipement_releve_brut.json. Ce relevé a été fait par un agent d'IA en lecture
seule, dans Arrien, Plutarque, Diodore XVII, Quinte-Curce et Justin.
Sortie : Data/metadata/army_equipment_observations.csv.

Deux contrôles mécaniques :
1. l'extrait figure mot pour mot dans le chapitre cité (tools/verifier_extraits.py) ;
2. la valeur est lisible dans l'extrait : en chiffres, en toutes lettres (anglais) ou en chiffres romains (latin).
   Sinon, la ligne est marquée « à relire ».
Aucun vérificateur humain n'a relu la catégorie ni le rattachement : la table est descriptive. Elle n'alimente
aucun modèle, et aucune quantité n'est extrapolée à l'armée entière.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import verifier_extraits as ve  # noqa: E402

UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                     "fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
SCALES = {"hundred": 100, "thousand": 1000, "million": 1_000_000}
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
LATIN = {"duo": 2, "duae": 2, "tres": 3, "tria": 3, "tridui": 3, "triduum": 3, "biennium": 2, "biennio": 2, "sex": 6,
         "octo": 8, "decem": 10, "quindecim": 15, "viginti": 20, "triginta": 30, "centum": 100, "ducenti": 200,
         "ducentae": 200, "ducenta": 200, "trecenti": 300, "trecentae": 300, "sexcenti": 600, "sexcentae": 600,
         "nongenti": 900, "nongentae": 900, "nongentaeque": 900}


def nombres_anglais(t: str) -> set:
    out, cur, tot, on = set(), 0, 0, False
    for w in re.findall(r"[a-z]+", t.lower().replace("-", " ")) + ["_fin"]:
        if w in UNITS or w in TENS:
            cur += UNITS.get(w, 0) + TENS.get(w, 0)
            on = True
        elif w in SCALES and on:
            if w == "hundred":
                cur *= 100
            else:
                tot += cur * SCALES[w]
                cur = 0
        elif w == "and" and on:
            continue
        else:
            if on:
                out.add(tot + cur)
            cur, tot, on = 0, 0, False
    if "hundred" in t.lower():
        out.add(100)
    if "thousand" in t.lower():
        out.add(1000)
    return out


def romain(s: str) -> int | None:
    if not s or any(c not in ROMAN for c in s):
        return None
    v = 0
    for a, b in zip(s, s[1:] + " "):
        v += -ROMAN[a] if b in ROMAN and ROMAN[b] > ROMAN[a] else ROMAN[a]
    return v


def nombres(t: str) -> set:
    s = {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", t)}
    s |= nombres_anglais(t)
    for m in re.finditer(r"\b([IVXLCDM]+)\b\s*(milia|milibus|mil)?", t):
        v = romain(m.group(1))
        if v:
            s.add(v * (1000 if m.group(2) else 1))
    if re.search(r"\bmille\b", t, re.I):
        s.add(1000)
    for w in re.findall(r"[a-z]+", t.lower()):
        for x in (w, w[:-3] if w.endswith("que") else None):              # enclitique « -que » (trigintaque)
            if x in LATIN:
                s.add(LATIN[x])
    for m in re.finditer(r"\b([IVXLCDM]+)\s+et\s+([IVXLCDM]+)\b", t):          # « M et DCCC », « CLXXX et V »
        a_, b_ = romain(m.group(1)), romain(m.group(2))
        if a_ and b_:
            s.add(a_ + b_)
    return s


def main() -> int:
    J = json.loads((ROOT / "Data/metadata/ameliorations/equipement_releve_brut.json").read_text(encoding="utf-8"))
    rows = []
    for k, m in enumerate(J["mentions"], 1):
        ok, msg = ve.verifier(m)
        v = m.get("valeur")
        if v is None or (isinstance(v, float) and pd.isna(v)):
            ctl = "mention non chiffrée"
        else:
            ctl = "lisible dans l'extrait" if int(v) in nombres(m["extrait"]) else "à relire"
        rows.append(dict(eq_id=f"EQ{k:03d}", **{c: m.get(c) for c in ("categorie", "valeur", "unite", "qualificatif", "armee",
                                                                       "auteur", "source", "livre", "chapitre", "extrait",
                                                                       "contexte", "rattachement")},
                         extrait_verifie=ok, verification=msg or "présent mot pour mot", controle_valeur=ctl,
                         origine="relevé par un agent d'IA (2026-12-17), extrait vérifié mécaniquement"))
    D = pd.DataFrame(rows)
    D = D[D.extrait_verifie]                                     # un extrait non retrouvé n'est jamais gardé
    D.to_csv(ROOT / "Data/metadata/army_equipment_observations.csv", index=False, encoding="utf-8")
    print(len(D), D.controle_valeur.value_counts().to_dict())
    print(D[D.controle_valeur == "à relire"][["eq_id", "valeur", "source", "livre", "chapitre", "extrait"]].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
