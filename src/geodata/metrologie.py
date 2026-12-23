"""Métrologie antique : longueurs des unités, par auteur et par contexte, avec leur source exacte.

Référence savante : W. Smith, W. Wayte, G. E. Marindin (dir.), A Dictionary of Greek and Roman Antiquities, Londres,
John Murray, 1890 (3e éd.), articles MENSURA et STADIUM (Perseus, fichiers Data/raw/logistics/metrology/). Chaque
équivalence cite une phrase qui doit figurer mot pour mot dans le fichier téléchargé (test automatique).

Principe : AUCUNE conversion universelle. Le stade vaut toujours 600 pieds (Smith), mais le pied varie selon les cités
et les époques ; la longueur du stade d'un auteur n'est connue que par hypothèse. Chaque comparaison historique utilise
l'intervalle propre à l'auteur et le déclare ; une unité de longueur variable et non établie (schène d'Isidore) n'est
pas convertie.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MET = ROOT / "Data" / "raw" / "logistics" / "metrology"

# (identifiant, grandeur, valeur, unité, citation exacte, fichier, contexte)
EQUIVALENCES = [
    ("M01", "pied attique", 0.2957, "m", "the Attic foot was 295.7 mill", "smith_mensura.html",
     "Grèce propre ; mesure du Parthénon par Dörpfeld"),
    ("M02", "pied olympique", 0.3205, "m", "the Olympic foot to be 320.5 mill", "smith_mensura.html",
     "Grèce propre ; stade d'Olympie"),
    ("M03", "pied éginétique", 0.333, "m", "The Aeginetan foot, according to the temple measurements, 333 mill",
     "smith_mensura.html", "Grèce propre ; « presque identique » au pied ionien selon Smith"),
    ("M04", "pied phrygien", 0.2775, "m", "the Phrygian foot of 277.5 mill", "smith_mensura.html",
     "Asie Mineure intérieure (Phrygie)"),
    ("M05", "pied romain", 0.296, "m", "known to us from actual measures to be 296 mill", "smith_mensura.html",
     "Rome"),
    ("M06", "stade", 600, "pieds", "It always contained 100 orgyiae or 600 feet, no matter what the size of the foot "
     "might be", "smith_mensura.html", "tous auteurs grecs : la longueur dépend du pied"),
    ("M07", "stade d'Olympie (mesuré)", 192.27, "m", "From starting-point to goal the distance is 192.27 metres",
     "smith_stadium.html", "piste du stade d'Olympie"),
    ("M08", "stades par mille romain", 8, "stades", "the Roman mile contained 8 stadia", "smith_stadium.html",
     "équivalence d'époque romaine (Hérodote 2.149, Pline, Columelle, Strabon VII p. 497 cités par Smith)"),
    ("M09", "parasange", 30, "stades", "It contained 30 stades, or 4 Roman miles", "smith_mensura.html",
     "mesure perse employée par Hérodote et Xénophon"),
    ("M10", "schène (Égypte ptolémaïque)", 32, "stades", "but actually containing 32 stades of the common Greek "
     "standard", "smith_mensura.html", "Égypte ptolémaïque ; Hérodote 2.6 donne 60 stades pour l'Égypte"),
]

PIEDS = {"attique": 0.2957, "olympique": 0.3205, "eginetique": 0.333, "phrygien": 0.2775, "romain": 0.296}
STADE_PRINCIPAL = (600 * PIEDS["attique"], 600 * PIEDS["eginetique"])      # 177,42–199,80 m : Grèce propre
STADE_ETENDU = (600 * PIEDS["phrygien"], 600 * PIEDS["eginetique"])        # 166,50–199,80 m : avec le pied phrygien
STADE_STRABON = 5000 * PIEDS["romain"] / 8                                 # 185,0 m : 8 stades au mille romain
PARASANGE_SMITH_KM = 4 * 5000 * PIEDS["romain"] / 1000                     # 5,92 km : « 4 Roman miles »

# Conversion par auteur (stade ou parasange) : intervalle principal, intervalle étendu, valeurs ponctuelles citées
AUTEURS = {
    "Hérodote": dict(unite="stade", principal=STADE_PRINCIPAL, etendu=STADE_ETENDU,
                     ponctuel={"parasange = 4 milles romains (Smith) → stade de 197,3 m": PARASANGE_SMITH_KM * 1000 / 30},
                     statut=5, remarque="pied d'Hérodote inconnu (Halicarnasse : pied ionien possible, non démontré)"),
    "Strabon": dict(unite="stade", principal=STADE_PRINCIPAL, etendu=STADE_ETENDU,
                    ponctuel={"8 stades au mille romain (Strabon VII p. 497 selon Smith) → 185,0 m": STADE_STRABON},
                    statut=5, remarque="équivalence de Strabon lui-même"),
    "Ératosthène (via Strabon)": dict(unite="stade", principal=STADE_PRINCIPAL, etendu=STADE_ETENDU, ponctuel={},
                                      statut=6, remarque="stade d'Ératosthène non établi par les sources du projet : "
                                      "l'intervalle grec est une HYPOTHÈSE de comparaison"),
    "Isidore de Charax": dict(unite="schène", principal=None, etendu=None, ponctuel={}, statut=7,
                              remarque="schène variable (30, 32 ou 60 stades selon les sources) : non converti"),
}


def intervalle_km(stades: float, auteur: str, variante: str = "principal") -> tuple | None:
    """Distance antique (en stades) convertie en km selon l'auteur ; None si l'unité n'est pas convertible."""
    a = AUTEURS[auteur][variante]
    return None if a is None else (stades * a[0] / 1000, stades * a[1] / 1000)


def _texte(fichier: str) -> str:
    t = (MET / fichier).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def verifier() -> list[dict]:
    """Chaque citation de EQUIVALENCES est-elle retrouvée dans le fichier téléchargé ?"""
    cache: dict = {}
    out = []
    for i, g, v, u, cit, f, ctx in EQUIVALENCES:
        if f not in cache:
            cache[f] = _texte(f)
        out.append(dict(id=i, grandeur=g, valeur=v, unite=u, citation=cit, fichier=f"Data/raw/logistics/metrology/{f}",
                        contexte=ctx, verifiee=cit in cache[f]))
    return out
