"""Vérification INDIVIDUELLE des 23 repérages croisés (Data/interim/cross_source_candidates.csv), lus le 2026-12-11.

Le chapitre de Diodore est retrouvé automatiquement (dernier marqueur « NN 1 » de début de chapitre avant la
position), puis contrôlé à la lecture du contexte ; Plutarque est cité par chapitre quand le texte le permet.
Sortie : Data/metadata/verified_cross_source_observations.csv
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from cross_source_candidates import docs  # noqa: E402  (textes déjà nettoyés)

V = {  # xid: (verdict, relation avec Arrien, cible, valeur, remarque)
    "X000": ("dimension_locale", "—", "Tyr", "4 stades (furlongs)", "distance île–côte"),
    "X001": ("duree_evenement", "concordance (O01 Plutarque ; Arrien muet)", "E08", "7 mois", "déjà curé : O02"),
    "X002": ("duree_evenement", "source unique (Arrien muet)", "E09", "2 mois", "déjà curé : O08"),
    "X003": ("trajet_partiel", "complémentaire, non comparable (autre portion de route qu'Arrien 3.3)", "E10->E11",
             "100 stades puis 1 jour", "« proceeding another hundred furlongs … after a journey of one day »"),
    "X004": ("doublon", "—", "X003", "", ""),
    "X005": ("dimension_locale", "mesure différente d'Arrien 3.4 (largeur 40 stades) : non comparable", "E11",
             "50 stades (longueur et largeur)", ""),
    "X006": ("trajet_partiel", "nouveau (Arrien ne le chiffre pas)", "E14->E15", "4 jours (Suse → Tigre)",
             "« marching on with his army on the fourth day reached the Tigris River »"),
    "X007": ("hors_sujet", "—", "", "« a few days »", "imprécis"),
    "X008": ("trajet_partiel", "NON comparable à Arrien 4.22 : autre traversée (vers la Bactriane, 329) ; pas une divergence",
             "E17->E18", "16 jours", "« In sixteen days he marched across this range » ; un rapprochement automatique aurait créé une fausse divergence"),
    "X009": ("dimension_locale", "—", "", "10 / 4 stades", "rocher de Prométhée"),
    "X010": ("doublon", "—", "X009", "", ""),
    "X011": ("hors_sujet", "—", "", "", "note moderne de l'éditeur (Strabon), pas Diodore"),
    "X012": ("hors_sujet", "—", "", "", "note moderne de l'éditeur"),
    "X013": ("trajet_partiel", "nouveau (Diodore seul)", "E23->E24", "4 jours (Carae → Sambana)", "après le départ de Suse"),
    "X014": ("sejour", "nouveau (Diodore seul)", "E23->E24", "7 jours à Sambana, puis 3 jours jusqu'aux Célones", ""),
    "X015": ("hors_sujet", "—", "", "", "note moderne de l'éditeur"),
    "X016": ("hors_sujet", "—", "", "", "note moderne de l'éditeur"),
    "X017": ("hors_sujet", "—", "", "", "naissance d'Alexandre ; erratum N-14 (2026-12-12) : le repère vient d'une "
             "NOTE de l'éditeur (Perrin), pas du texte de Plutarque ; sans effet (hors sujet)"),
    "X018": ("duree_evenement", "concordance (Diodore) ; Arrien muet", "E08", "7 mois", "déjà curé : O01"),
    "X019": ("hors_sujet", "—", "E10->E11", "« many days »", "difficulté qualitative (manque d'eau), non chiffrée"),
    "X020": ("duree_evenement", "concordance numérique avec Arrien 6.24 (60 jours), cadrage géographique différent",
             "E23", "60 jours", "Plutarque situe les 60 jours avant l'arrivée en Gédrosie ; Arrien, d'Ora à Poura"),
    "X021": ("trajet_partiel", "nouveau (Plutarque seul)", "E23->E24", "7 jours (Carmanie)", ""),
    "X022": ("hors_sujet", "—", "", "", "concours de boisson"),
}


def chapter_guess(doc: str, pos: int):
    if not doc.startswith("diodore"):
        return None
    t = docs[doc][:pos]
    ms = list(re.finditer(r"(?<=\s)(\d{1,3}) 1 (?=[A-Z])", t))
    return int(ms[-1].group(1)) if ms else None


cand = pd.read_csv(ROOT / "Data" / "interim" / "cross_source_candidates.csv")
assert set(cand.xid) == set(V)
rows = []
for c in cand.itertuples():
    verdict, rel, cible, val, rem = V[c.xid]
    ch = chapter_guess(c.document, int(c.position))
    cit = (f"Diod. XVII.{ch}" if ch else f"Diod. XVII ({c.document})") if c.document.startswith("diodore") else "Plut. Alex."
    rows.append(dict(xid=c.xid, document=c.document, citation=cit, repere=c.repere, portee=verdict,
                     relation_arrien=rel, cible=cible, valeur=val, remarque=rem,
                     verification="lecture individuelle du contexte, 2026-12-11 ; chapitre de Diodore repéré automatiquement puis relu"))
out = pd.DataFrame(rows)
out.to_csv(ROOT / "Data" / "metadata" / "verified_cross_source_observations.csv", index=False, encoding="utf-8")
print(out[out.portee != "hors_sujet"][["xid", "citation", "portee", "cible", "valeur", "relation_arrien"]].to_string())
