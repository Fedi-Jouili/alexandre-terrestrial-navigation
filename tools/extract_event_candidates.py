"""Repérage AUTOMATIQUE des mentions chiffrées, épisode par épisode, dans toutes les sources lues (révision de la
matrice de testabilité, 2026-12-12). Rien n'est retenu sans lecture individuelle : la sortie est un fichier de
CANDIDATS (Data/interim/event_candidates_v2.csv), vérifiés ensuite un par un (tools/verified_event_observations.py).

Sources : Arrien (Anabase, trad. Chinnock 1884), Diodore XVII (trad. Welles 1963), Plutarque (Vie d'Alexandre,
trad. Perrin 1919), Quinte-Curce (texte latin, LacusCurtius), Justin (Abrégé, livres XI–XII, trad. Watson 1853).
Familles de mentions recherchées : difficulté (pertes, blessés, durées de siège), valeur (talents, trésors, butin),
coût de déplacement (stades, milles, jours ou mois de marche).

La table CHAPTERS rattache chaque épisode du corpus à ses chapitres dans chaque source (Arrien : registre vérifié des
épisodes) ; un chapitre situé entre deux épisodes est rattaché au segment narratif correspondant. Le rattachement
automatique est contrôlé à la lecture.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.preprocessing.pipeline import arrian_chapters, diodorus_chapters, roman_to_int  # noqa: E402

RAW = ROOT / "Data" / "raw" / "historical_texts"
OUT = ROOT / "Data" / "interim" / "event_candidates_v2.csv"
EVENTS = pd.read_csv(ROOT / "Data" / "metadata" / "curated_events_arrian.csv")

# Chapitres par épisode dans chaque source (lecture de la structure des œuvres ; Quinte-Curce : livres III–X
# seulement, I–II perdus ; Diodore XVII : lacune sur 329–327).
CHAPTERS = {
    "diodore": {"E01": (17, 18), "E02": (19, 21), "E04": (22, 22), "E05": (23, 27), "E07": (32, 36),
                "E08": (40, 46), "E09": (48, 48), "E10": (49, 49), "E11": (49, 51), "E12": (53, 61), "E13": (64, 64),
                "E14": (65, 66), "E15": (68, 68), "E16": (69, 72), "E19": (85, 85), "E20": (87, 89), "E21": (93, 95),
                "E22": (98, 99), "E23": (105, 105), "E24": (109, 109), "E25": (112, 118)},
    "plutarque": {"E01": (15, 15), "E02": (16, 16), "E05": (17, 17), "E06": (18, 18), "E07": (20, 20),
                  "E08": (24, 24), "E09": (25, 25), "E10": (26, 26), "E11": (27, 27), "E12": (31, 33), "E13": (35, 35),
                  "E14": (36, 36), "E16": (37, 38), "E18": (58, 58), "E20": (60, 60), "E21": (62, 62), "E22": (63, 63),
                  "E23": (66, 66), "E24": (71, 71), "E25": (73, 77)},
    "curce": {"E06": ((3, 1), (3, 1)), "E07": ((3, 8), (3, 13)), "E08": ((4, 2), (4, 4)), "E09": ((4, 6), (4, 6)),
              "E10": ((4, 7), (4, 7)), "E12": ((4, 12), (4, 16)), "E13": ((5, 1), (5, 1)), "E14": ((5, 2), (5, 2)),
              "E15": ((5, 3), (5, 4)), "E16": ((5, 6), (5, 7)), "E18": ((7, 11), (7, 11)), "E19": ((8, 11), (8, 11)),
              "E20": ((8, 13), (8, 14)), "E21": ((9, 2), (9, 3)), "E22": ((9, 4), (9, 5)), "E23": ((9, 10), (9, 10)),
              "E24": ((10, 2), (10, 4)), "E25": ((10, 5), (10, 5))},
    "justin": {"E01": ((11, 5), (11, 5)), "E02": ((11, 6), (11, 6)), "E06": ((11, 7), (11, 7)),
               "E07": ((11, 9), (11, 9)), "E08": ((11, 10), (11, 10)), "E11": ((11, 11), (11, 11)),
               "E12": ((11, 12), (11, 14)), "E17": ((12, 1), (12, 1)), "E19": ((12, 7), (12, 7)),
               "E20": ((12, 8), (12, 8)), "E22": ((12, 9), (12, 9)), "E23": ((12, 10), (12, 10)),
               "E24": ((12, 11), (12, 12)), "E25": ((12, 13), (12, 16))},
}

EN_NUM = (r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
          r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
          r"myriad|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d[\d,]*)\b")
EN_FAM = {"D": r"\b(slain|killed|fell|fallen|lost|loss|perished|died|dead|death|wounded|casualt|siege|besieg)",
          "P": r"\b(talents?|treasure|treasury|booty|spoils?|plunder|tribute|darics?|gold|silver)\b",
          "C": r"\b(stades?|stadia|furlongs?|miles?|parasangs?|days?|months?|march|journey)\b"}
LA_NUM = (r"\b(duo|duae|duobus|tres|tria|trium|tribus|quattuor|quinque|sex|septem|octo|novem|decem|undecim|duodecim|"
          r"tredecim|quindecim|sedecim|viginti|triginta|quadraginta|quinquaginta|sexaginta|septuaginta|octoginta|"
          r"nonaginta|centum|ducent\w*|trecent\w*|quadringent\w*|quingent\w*|sescent\w*|septingent\w*|octingent\w*|"
          r"mille|milia|milium|milibus|prim\w+|secund\w+|terti\w+|quart\w+|quint\w+|sext\w+|septim\w+|octav\w+|"
          r"decim\w+|vicesim\w+|tricesim\w+|[IVXLCDM]{2,}|\d+)\b")
LA_FAM = {"D": r"(caes[iaou]|cecider|occis|amiss|perier|interfect|desiderat|vulnerat|sauci|obsid)",
          "P": r"(talent|pecuni|argent|auri\b|aurum|praed|gaz[ae])",
          "C": r"(stadi|passuum|\bdie\b|diebus|\bdies\b|dierum|diem\b|mense|menses|mensibus|mensem|castra)"}


def sentences(text: str, words_only: bool = False) -> list[str]:
    """Phrases du texte, sans appels de note [12], marqueurs de page (p177) ni, pour Diodore (Welles écrit les
    nombres en toutes lettres), les numéros de section et appels de note en chiffres."""
    text = re.sub(r"\[\d+\]|\bp\d+\b", " ", re.sub(r"\s+", " ", text))
    if words_only:
        text = re.sub(r"\u2060?\s*\b\d+\b", " ", text)
    return [s for s in re.split(r"(?<=[.;:?!])\s+", text) if s.strip()]


def plutarch_chapters() -> dict[int, str]:
    """Vie d'Alexandre (Perseus, trad. Perrin) SANS les notes du traducteur (<note>), qui citent d'autres auteurs."""
    from lxml import etree
    t = etree.parse(str(RAW / "tlg0007.tlg047.perseus-eng2.xml"))
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    for n in t.xpath("//t:note", namespaces=ns):          # retirer la note SANS perdre le texte qui la suit
        parent, prev, tail = n.getparent(), n.getprevious(), n.tail or ""
        if prev is not None:
            prev.tail = (prev.tail or "") + tail
        else:
            parent.text = (parent.text or "") + tail
        parent.remove(n)
    return {int(d.get("n")): " ".join(d.itertext()) for d in t.xpath('//t:div[@subtype="chapter"]', namespaces=ns)}


# Passages NON antiques de l'édition en ligne de Quinte-Curce, retirés avant toute extraction (erratum N-15) :
# - suppléments modernes imprimés en italique dans le texte principal : Freinsheim (4.6.26 ; 10.1.45–10.2 ;
#   10.4.3–10.5.1, d'après les notes de l'éditeur « Supplementum Freinshemii », « Qua sequuntur ad 5.1 Freinshemii
#   sunt »), fin du livre V après 5.13.25 (le texte des manuscrits s'arrête au milieu de « ho-minis »), insertion de
#   Frobenius (10.3.14–10.4.1 : « Proxima ad quousque inseruit Frobenius ») ;
# - l'apparat critique de Vogel, en fin de page.
# Règle : tout passage en italique d'au moins 40 caractères dans le texte principal est retiré. Six passages : les
# cinq ci-dessus et une restitution de Vogel en 7.4.9 (« contrahant: Bessus eum intrepidum dicere iussit », sans
# donnée chiffrée). Les 217 italiques plus courtes sont des mots restitués par les éditeurs : elles sont conservées,
# et une observation qui en dépend est signalée (tools/verified_event_observations.py). La liste est contrôlée.
SUPPLEMENTS: list[tuple[int, str, int]] = []
SUPPLEMENTS_ATTENDUS = [4, 5, 7, 10, 10, 10]   # livres des six passages identifiés à la lecture du 2026-12-12


def curtius_chapters() -> dict[tuple[int, int], str]:
    out = {}
    SUPPLEMENTS.clear()
    for f in sorted(RAW.glob("curtius_latin_book*_thayer.html")):
        book = int(re.search(r"book(\d+)", f.name).group(1))
        t = f.read_text(encoding="utf-8", errors="replace")
        t = re.split(r"Vogel(?:'|&#8217;|’)s Apparatus", t)[0]

        def drop(m, book=book):
            body = re.sub(r"<[^>]+>", "", m.group(1))
            if len(body) >= 40:
                SUPPLEMENTS.append((book, re.sub(r"\s+", " ", body)[:70], len(body)))
                return " "
            return m.group(0)
        t = re.sub(r"(?s)<I>(.*?)</I>", drop, t)
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r'(?is)onMouseOver="[^"]*"|onMouseOut="[^"]*"', " ", t)
        t = re.sub(r"<[^>]+>", " ", t)
        import html as _h
        t = _h.unescape(t)
        secs = re.split(r"\n\s*(?=\d{1,3}\s{2})", t)
        ch, last = 0, 999
        for s in secs:
            m = re.match(r"\s*(\d{1,3})\s{2}(.*)", s, re.S)
            if not m:
                continue
            n = int(m.group(1))
            if n == 1 and n <= last:
                ch += 1
            last = n
            out.setdefault((book, ch), "")
            out[(book, ch)] += " " + m.group(2)
    return {k: re.sub(r"\s+|º|⁠", " ", v) for k, v in out.items() if k[1] > 0}


def justin_chapters() -> dict[tuple[int, int], str]:
    import html as _h
    t = (RAW / "justin_books11to20_watson_tertullian.htm").read_text(encoding="utf-8", errors="replace")
    t = _h.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)<br\s*/?>|</p>", "\n", t)))
    out, book = {}, 0
    parts = re.split(r"\n\s*BOOK ([XVI]+)\.\s*\n", t)
    for i in range(1, len(parts), 2):
        book = roman_to_int(parts[i])
        if book not in (11, 12):
            continue
        body = parts[i + 1]
        first = re.search(r"\n\s*I\.\s+[A-Z]{2,}", body)          # saute le sommaire du livre (« … XVI. »)
        body = body[first.start():] if first else body
        chs = re.split(r"\n\s*([IVX]+)\.\s+(?=[A-Z])", body)
        for j in range(1, len(chs), 2):
            out[(book, roman_to_int(chs[j]))] = re.sub(r"\|\d+\s*", " ", chs[j + 1])
    return out


def assign(source: str, key) -> str:
    """Épisode si le chapitre est dans une plage ; sinon segment entre les deux épisodes encadrants."""
    rng = CHAPTERS.get(source)
    if source == "arrien":
        rng = {r.event_id: ((r.arrian_book, r.arrian_ch_from), (r.arrian_book, r.arrian_ch_to)) for r in EVENTS.itertuples()}
    items = sorted(rng.items(), key=lambda kv: kv[1][0])
    prev = None
    for eid, (a, b) in items:
        if a <= key <= b:
            return eid
        if key < a:
            return f"{prev}->{eid}" if prev else f"avant {eid}"
        prev = eid
    return f"après {prev}"


def main() -> int:
    docs = {"arrien": arrian_chapters(), "diodore": diodorus_chapters(), "plutarque": plutarch_chapters(),
            "curce": curtius_chapters(), "justin": justin_chapters()}
    rows = []
    for src, chs in docs.items():
        latin = src == "curce"
        num, fam = (LA_NUM, LA_FAM) if latin else (EN_NUM, EN_FAM)
        for key, text in sorted(chs.items()):
            if src == "diodore" and not (17 <= key <= 118):
                continue
            ref = {"arrien": "Arr. Anab. {}.{}", "curce": "Curt. {}.{}", "justin": "Just. {}.{}"}.get(src)
            ref = ref.format(*key) if ref else ("Diod. XVII.{}" if src == "diodore" else "Plut. Alex. {}").format(key)
            sents = sentences(text, words_only=src == "diodore")
            for i, s in enumerate(sents):
                if not re.search(num, s, re.I):
                    continue
                fams = [f for f, rx in fam.items() if re.search(rx, s, re.I)]
                if fams:
                    ctx = " ".join(sents[max(0, i - 1): i + 2])          # phrase précédente et suivante
                    rows.append(dict(source=src, ref=ref, rattachement=assign(src, key), familles="".join(fams),
                                     texte=s[:600], contexte=ctx[:1200]))
    assert sorted(b for b, _, _ in SUPPLEMENTS) == SUPPLEMENTS_ATTENDUS, f"suppléments modernes inattendus : {SUPPLEMENTS}"
    df = pd.DataFrame(rows).drop_duplicates(["source", "ref", "texte"])
    df.insert(0, "cid", [f"V{i:04d}" for i in range(len(df))])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, encoding="utf-8")
    print(df.groupby(["source"]).size().to_dict(), "→", OUT.relative_to(ROOT).as_posix())
    print("passages non antiques retirés de Quinte-Curce :", [(b, n) for b, _, n in SUPPLEMENTS])
    return 0


if __name__ == "__main__":
    sys.exit(main())
