"""Repérage AUTOMATIQUE des mentions quantitatives d'Arrien entre deux événements consécutifs du corpus curé
(Data/metadata/curated_events_arrian.csv). Sortie : Data/interim/segment_candidates.csv (non vérifié).
La vérification individuelle est faite à la lecture, dans Data/metadata/verified_segment_observations.csv."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.preprocessing.arrian_segments import candidates, chapters  # noqa: E402

ev = pd.read_csv(ROOT / "Data" / "metadata" / "curated_events_arrian.csv")
chs = chapters()
rows = []
for a, b in zip(ev.itertuples(), list(ev.itertuples())[1:]):
    seg = f"{a.event_id}->{b.event_id}"
    # passages du récit entre le début de l'événement a et le début de l'événement b (mêmes livres ou consécutifs)
    spans = []
    if a.arrian_book == b.arrian_book:
        spans.append((a.arrian_book, a.arrian_ch_from, b.arrian_ch_from))
    else:
        spans.append((a.arrian_book, a.arrian_ch_from, 99))
        for bk in range(a.arrian_book + 1, b.arrian_book):
            spans.append((bk, 1, 99))
        spans.append((b.arrian_book, 1, b.arrian_ch_from))
    for bk, c1, c2 in spans:
        for c in candidates(chs, bk, c1, c2):
            rows.append(dict(segment=seg, from_event=a.event_id, to_event=b.event_id, **c))
out = pd.DataFrame(rows)
out.insert(0, "cand_id", [f"K{i:04d}" for i in range(len(out))])
out["statut"] = "candidat non vérifié (repérage automatique)"
p = ROOT / "Data" / "interim" / "segment_candidates.csv"
out.to_csv(p, index=False, encoding="utf-8")
print(len(chs), "chapitres ;", len(out), "candidats ;", out.groupby("kind").size().to_dict())
print(out.groupby("segment").size().to_string())
