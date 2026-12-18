"""Effet de l'amendement A7 sur les résultats E2 : compare le résumé d'analyse archivé avant correction
(results/v2/e2/correction_A7/analyse_avant_A7/summary.json) au résumé corrigé (results/v2/e2/analysis/summary.json).

Sortie : results/v2/e2/correction_A7/effet_A7_resume.csv (toutes les valeurs numériques qui diffèrent, avec l'écart).
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEFORE = ROOT / "results" / "v2" / "e2" / "correction_A7" / "analyse_avant_A7" / "summary.json"
AFTER = ROOT / "results" / "v2" / "e2" / "analysis" / "summary.json"
OUT = ROOT / "results" / "v2" / "e2" / "correction_A7" / "effet_A7_resume.csv"


def flat(x, pre=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(flat(v, f"{pre}{k}."))
    elif isinstance(x, list):
        if x and all(isinstance(v, dict) and "scenario" in v and "bloc" in v for v in x):
            for v in x:
                out.update(flat({k: w for k, w in v.items() if k not in ("scenario", "bloc")},
                                f"{pre}{v['scenario']}.{v['bloc']}."))
        elif x and all(isinstance(v, dict) and "k" in v for v in x):
            for v in x:
                out.update(flat({k: w for k, w in v.items() if k != "k"}, f"{pre}k{v['k']}."))
        elif x and all(isinstance(v, dict) for v in x):
            for i, v in enumerate(x):
                out.update(flat(v, f"{pre}{i}."))
        else:
            for i, v in enumerate(x):
                out.update(flat(v, f"{pre}{i}."))
    else:
        out[pre.rstrip(".")] = x
    return out


def main():
    a = flat(json.loads(BEFORE.read_text(encoding="utf-8")))
    b = flat(json.loads(AFTER.read_text(encoding="utf-8")))
    rows = []
    for k in sorted(set(a) | set(b)):
        va, vb = a.get(k), b.get(k)
        num = isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool)
        if num:
            if (math.isnan(va) and math.isnan(vb)) or va == vb or abs(va - vb) <= 1e-12:
                continue
            rows.append(dict(cle=k, avant=va, apres=vb, ecart=vb - va))
        elif va != vb:
            rows.append(dict(cle=k, avant=va, apres=vb, ecart=""))
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["cle", "avant", "apres", "ecart"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} valeurs modifiées sur {len(set(a) | set(b))} ; fichier : {OUT.relative_to(ROOT)}")
    big = sorted((r for r in rows if r["ecart"] != ""), key=lambda r: -abs(r["ecart"]))[:25]
    for r in big:
        print(f"  {r['cle']}: {r['avant']:.6g} -> {r['apres']:.6g}  ({r['ecart']:+.3g})")
    for r in rows:
        if r["ecart"] == "":
            print("  NON NUMÉRIQUE", r)


if __name__ == "__main__":
    main()
