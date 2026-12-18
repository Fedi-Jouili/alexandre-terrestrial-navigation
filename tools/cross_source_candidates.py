"""Repérage AUTOMATIQUE, dans Diodore XVII (trad. Welles, LacusCurtius) et la Vie d'Alexandre de Plutarque
(trad. Perrin, Perseus), des mentions chiffrées proches des lieux des observations clés d'Arrien, pour détecter
concordances et divergences. Sortie non vérifiée : Data/interim/cross_source_candidates.csv. Chaque ligne retenue
est ensuite vérifiée à la lecture (tools/verified_cross_source.py)."""
import html
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.preprocessing.arrian_segments import NUM  # noqa: E402

RAW = ROOT / "Data" / "raw" / "historical_texts"
KEYS = {  # observation d'Arrien -> mots-clés de lieu
    "K0045 Babylone→Suse": r"Susa|Susian",
    "K0034 Parétonion / Ammon": r"Paraetonium|Ammon",
    "K0127 Gédrosie": r"Gedros|Gadros|Ora\b|Pura",
    "K0037/K0119 Gaugamèles–Arbèles": r"Arbela|Gaugamela",
    "K0066 Rhagae / Portes caspiennes": r"Rhag|Caspian Gates",
    "K0093 Caucase / Parapamisades": r"Caucasus|Paropanisad|Parapamisad",
    "O01/O02 Tyr": r"Tyre|Tyrian",
    "O08 Gaza": r"Gaza",
}
QTY = rf"\b{NUM}\s+(?:stades?|furlongs?|days?|months?|parasangs?)\b"


def text_of(path):
    t = path.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


docs = {f"diodore_{p.stem[-8:-7]}": text_of(p) for p in sorted(RAW.glob("diodorus_xvii_*_thayer.html"))}
docs["plutarque"] = text_of(RAW / "tlg0007.tlg047.perseus-eng2.xml")
rows = []
for name, t in docs.items():
    for m in re.finditer(QTY, t, flags=re.I):
        ctx = t[max(0, m.start() - 350): m.end() + 350]
        for key, pat in KEYS.items():
            if re.search(pat, ctx):
                rows.append(dict(document=name, cle=key, repere=m.group(0), position=m.start(), contexte=ctx))
out = pd.DataFrame(rows).drop_duplicates(["document", "position", "cle"])
out.insert(0, "xid", [f"X{i:03d}" for i in range(len(out))])
out.to_csv(ROOT / "Data" / "interim" / "cross_source_candidates.csv", index=False, encoding="utf-8")
print(len(out), out.groupby(["cle", "document"]).size().to_string())
