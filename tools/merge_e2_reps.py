"""Fusion des répétitions calculées par tools/run_e2_reps_parallel.py dans les fichiers de cellule d'E2 (A4).

Pour chaque cellule : lit results/v2/e2/instances/<cellule>.jsonl, vérifie que chaque ligne se lit (une ligne
incomplète, par exemple après l'arrêt d'un processus pendant l'écriture, est déplacée dans
rep_parallel/lignes_incompletes.txt et signalée, jamais effacée sans trace), puis ajoute les lignes de
rep_parallel/<cellule>__rNN.json dont la répétition manque. Une répétition présente des deux côtés n'est pas
dupliquée ; si les deux lignes diffèrent hors durée, l'écart est signalé (il ne devrait pas exister).
Ensuite : python experiments/run_e2.py --cells <cellules> --workers 3 calcule les décisions multiples.

Usage : python tools/merge_e2_reps.py c1,c2,c3
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E2 = ROOT / "results" / "v2" / "e2"
RP = E2 / "rep_parallel"


def canon(r):
    return json.dumps({k: v for k, v in r.items() if k != "seconds"}, sort_keys=True, ensure_ascii=False)


def merge(key):
    f = E2 / "instances" / f"{key}.jsonl"
    good, bad = [], []
    for line in f.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            good.append(json.loads(line))
        except json.JSONDecodeError:
            bad.append(line)
    if bad:
        with (RP / "lignes_incompletes.txt").open("a", encoding="utf-8") as fh:
            for b in bad:
                fh.write(f"{key}\t{b}\n")
    have = {r["rep"]: r for r in good}
    added, conflicts = [], []
    for p in sorted(RP.glob(f"{key}__r*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        if r["rep"] in have:
            if canon(r) != canon(have[r["rep"]]):
                conflicts.append(r["rep"])
            continue
        have[r["rep"]] = r
        added.append(r["rep"])
    rows = [have[k] for k in sorted(have)]
    backup = RP / f"avant_fusion_{key}.jsonl"           # copie intégrale du fichier d'origine, conservée
    if not backup.exists():
        backup.write_bytes(f.read_bytes())
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{key} : {len(rows)} répétitions ; ajoutées {added} ; lignes incomplètes {len(bad)} ; "
          f"conflits {conflicts} ; manquantes {[k for k in range(30) if k not in have]}")


if __name__ == "__main__":
    for k in sys.argv[1].split(","):
        merge(k)
