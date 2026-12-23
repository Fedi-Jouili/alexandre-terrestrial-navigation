"""Vérifie la filiation d'une référence archivée, sans autoriser un calcul sous l'ancien gel."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from tools import gel_geo

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "NIVEAU_A" / "sources_avant.zip"
TRANSITION = ROOT / "NIVEAU_A" / "transition_geo.json"


def _lignes(texte):
    return dict((k, h) for h, k in (s.split("  ", 1) for s in texte.splitlines()))


def verifier_reference():
    """Vérifie données, protocoles, sources historiques et sources de lecture corrigées.

    Le résultat est l'identifiant des DONNÉES de référence. Un nouveau calcul
    reste interdit par tools.gel_geo.verifier si une source active a changé.
    """
    origine = gel_geo.GEL.read_text(encoding="utf8")
    attendu = _lignes(origine)
    actuel = _lignes(gel_geo.manifeste())
    if attendu == actuel:
        return gel_geo.verifier()
    recu = json.loads(TRANSITION.read_text(encoding="utf8"))
    if sha256(origine.encode()).hexdigest() != recu["gel"] or set(actuel) != set(attendu):
        raise ValueError("Périmètre du gel historique modifié")
    delta = {k: v for k, v in actuel.items() if attendu[k] != v}
    if delta != recu["sources_actives"] or not all(k.startswith("src/") and k.endswith(".py") for k in delta):
        raise ValueError("Écart non documenté au gel ou aux sources de niveau A")
    with ZipFile(ARCHIVE) as z:
        for k in delta:
            if sha256(z.read(k).replace(b"\r\n", b"\n")).hexdigest() != attendu[k]:
                raise ValueError("Source historique corrompue " + k)
    return recu["gel"]
