"""Contrôle mécanique des extraits cités (amélioration des données, 2026-12-16).

    python tools/verifier_extraits.py fichier.json [fichier2.json ...]

Chaque élément portant les champs source, livre, chapitre et extrait est confronté au texte du chapitre cité
(tools/verified_event_observations.chapter_texts, mêmes éditions que le reste du projet). L'extrait doit y figurer
mot pour mot, après normalisation des espaces, des numéros de page et des appels de note. Les guillemets typographiques
sont ramenés aux guillemets droits. Un extrait introuvable, ou trop court (moins de 25 caractères), est rejeté.
Le chapitre voisin n'est jamais accepté à la place du chapitre cité.
"""
from __future__ import annotations

import io
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
with redirect_stdout(io.StringIO()):
    import verified_event_observations as veo  # noqa: E402
    TEXTES = veo.chapter_texts()


def norm(s: str) -> str:
    s = re.sub(r"\bp\d{1,4}\b", " ", str(s))
    s = re.sub(r"\[\d{1,4}\]", " ", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def cle(source: str, livre, chapitre):
    return int(chapitre) if source in ("diodore", "plutarque") else (int(livre), int(chapitre))


def verifier(item: dict) -> tuple[bool, str]:
    src, ext = item.get("source"), item.get("extrait") or ""
    if src not in TEXTES:
        return False, f"source inconnue : {src}"
    if len(ext.strip()) < 25:
        return False, "extrait trop court"
    try:
        k = cle(src, item.get("livre"), item.get("chapitre"))
    except (TypeError, ValueError):
        return False, "référence de chapitre invalide"
    if k not in TEXTES[src]:
        return False, f"chapitre absent : {k}"
    return (norm(ext) in norm(TEXTES[src][k])), ("" if norm(ext) in norm(TEXTES[src][k]) else f"extrait absent du chapitre {k}")


def elements(o):
    if isinstance(o, dict):
        if "extrait" in o and "source" in o:
            yield o
        for v in o.values():
            yield from elements(v)
    elif isinstance(o, list):
        for v in o:
            yield from elements(v)


def main(argv) -> int:
    total = ok = 0
    for f in argv:
        for it in elements(json.loads(Path(f).read_text(encoding="utf-8"))):
            v, msg = verifier(it)
            it["verification_mecanique"] = "présent mot pour mot" if v else f"rejeté : {msg}"
            total += 1
            ok += v
        print(f, "→", ok, "/", total)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
