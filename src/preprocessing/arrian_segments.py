"""Volet historique (DM2, Q1/Q4) : repérage des mentions quantitatives dans Arrien (trad. Chinnock, Gutenberg 46976).

Étape AUTOMATIQUE de repérage uniquement : chaque candidat est ensuite vérifié INDIVIDUELLEMENT à la lecture du
passage (fichier de vérification manuelle `Data/metadata/verified_segment_observations.csv`). Un candidat non
vérifié n'est jamais utilisé. Aucun calcul d'optimisation n'est fait sur ces données ; aucune valeur n'est
attribuée à une ville ; aucun itinéraire n'est construit.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = ROOT / "Data" / "raw" / "historical_texts" / "gutenberg_46976.txt"

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
NUMWORDS = ("one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
            "seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
            "a few|several|many")
NUM = rf"(?:\d[\d,]*|(?:{NUMWORDS})(?:[\s-]+(?:{NUMWORDS}|and))*)"
PATTERNS = {
    "distance_stades": rf"\b{NUM}\s+stades?\b",
    "distance_parasanges": rf"\b{NUM}\s+parasangs?\b",
    "duree_jours": rf"\b{NUM}\s+days?(?:[’']s?)?(?:\s+march)?\b",
    "duree_mois": rf"\b{NUM}\s+months?\b",
    "pertes": rf"\b{NUM}\s+(?:men|horsemen|foot-soldiers|infantry|cavalry)?\s*(?:were\s+)?(?:killed|slain|fell|perished|lost)\b",
    "tresor_talents": rf"\b{NUM}\s+talents\b",
}


def roman(s: str) -> int:
    v = [ROMAN[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def chapters() -> list[dict]:
    """Découpe le texte en (livre, chapitre, texte). On ignore la table des matières (avant la 2e occurrence de
    « BOOK I. ») ; les renvois de notes [123] sont retirés."""
    lines = TEXT.read_text(encoding="utf-8").splitlines()
    starts = [i for i, l in enumerate(lines) if l.strip() == "BOOK I."]
    body = lines[starts[1]:]
    out, book, chap, buf = [], None, None, []

    def flush():
        if book and chap:
            txt = re.sub(r"\[\d+\]", "", " ".join(buf))
            out.append(dict(book=book, chapter=chap, text=re.sub(r"\s+", " ", txt)))

    for l in body:
        m_b = re.match(r"^\s*BOOK ([IVXL]+)\.\s*$", l)
        m_c = re.match(r"^\s*CHAPTER ([IVXL]+)\.\s*$", l)
        if m_b:
            flush()
            book, chap, buf = roman(m_b.group(1)), None, []
        elif m_c:
            flush()
            chap, buf = roman(m_c.group(1)), []
        elif re.match(r"^\s*FOOTNOTES", l) or "END OF THE PROJECT GUTENBERG" in l:
            flush()
            break
        else:
            buf.append(l)
    return out


def candidates(chaps: list[dict], book: int, ch_from: int, ch_to: int, width: int = 220) -> list[dict]:
    res = []
    for c in chaps:
        if c["book"] != book or not (ch_from <= c["chapter"] <= ch_to):
            continue
        for kind, pat in PATTERNS.items():
            for m in re.finditer(pat, c["text"], flags=re.I):
                a, b = max(0, m.start() - width), min(len(c["text"]), m.end() + width)
                res.append(dict(book=book, chapter=c["chapter"], kind=kind, match=m.group(0),
                                context=c["text"][a:b]))
    return res
