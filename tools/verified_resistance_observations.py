"""Résistance des 12 épisodes de confrontation : valeurs des critères R1–R5 (protocole v3, section A).

    python tools/verified_resistance_observations.py

Relecture ciblée du 2026-12-13 (assistant d'IA ; à relire par l'équipe) des chapitres de chaque épisode dans
Arrien, Diodore, Quinte-Curce (sans les suppléments modernes), Plutarque et Justin. Chaque NOUVELLE valeur porte
un ou plusieurs extraits originaux, vérifiés mécaniquement dans le chapitre cité ; les valeurs DÉJÀ vérifiées
(Data/metadata/verified_event_observations.csv, verified_segment_observations.csv, historical_observations.csv)
sont reprises par leur identifiant, sans être recopiées comme nouvelles.

Sorties (Data/metadata/) :
- resistance_observations.csv    une ligne par valeur (épisode, critère, bornes, périmètre, tradition, preuve)
- resistance_defense_coding.csv  cote R5 de chaque épisode et extrait qui la justifie
Règles de codage : experiments/PROTOCOL_v3_logistique_resistance.md, section A (figée avant ce script).
"""
from __future__ import annotations

import sys
from pathlib import Path

import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import verified_event_observations as veo  # noqa: E402  (chargeurs de chapitres et normalisation)

META = ROOT / "Data" / "metadata"
LU = "relecture ciblée du 2026-12-13 (assistant d'IA ; à relire par l'équipe)"
TRAD = {"arrien": "Arrien (Ptolémée, Aristobule)", "diodore": "vulgate (Diodore, Quinte-Curce, Justin)",
        "curce": "vulgate (Diodore, Quinte-Curce, Justin)", "justin": "vulgate (Diodore, Quinte-Curce, Justin)",
        "plutarque": "Plutarque (sources multiples)"}
AUTEUR = {"arrien": "Arrien", "diodore": "Diodore de Sicile", "curce": "Quinte-Curce", "justin": "Justin",
          "plutarque": "Plutarque"}
TOTAL = "total"   # périmètre retenu pour chaque critère (tous les combattants, tous les tués…)

# ----------------------------------------------------------------------------------------- nouvelles valeurs
# (id, épisode, critère, source, [(chapitre, extrait), …], borne basse, borne haute, qualificatif, périmètre, remarque)
NEW = [
    ("R001", "E02", "R2", "diodore", [(19, "In all, the cavalry amounted to more than ten thousand"),
                                      (19, "The Persian foot soldiers were not fewer than one hundred thousand")],
     110000, None, "au moins", TOTAL, "plus de 10 000 cavaliers et au moins 100 000 fantassins"),
    ("R002", "E02", "R2", "justin", [((11, 6), "The Persian army consisted of six hundred thousand men")],
     600000, 600000, "exact", TOTAL, ""),
    ("R003", "E07", "R2", "arrien", [((2, 8), "The whole of the army with Darius was said to number about 600,000 fighting men")],
     600000, 600000, "rapporté", TOTAL, "« was said »"),
    ("R004", "E07", "R2", "diodore", [(31, "four hundred thousand"), (31, "not less than one hundred thousand cavalry")],
     500000, None, "au moins", TOTAL, "armée partie de Babylone pour la campagne d'Issos : plus de 400 000 fantassins et au moins 100 000 cavaliers"),
    ("R005", "E07", "R2", "plutarque", [(18, "for he was leading an army of six hundred thousand men")],
     600000, 600000, "exact", TOTAL, ""),
    ("R006", "E07", "R2", "justin", [((11, 9), "Meantime Darius advanced to battle with four hundred thousand foot and a hundred thousand horse")],
     500000, 500000, "exact", TOTAL, ""),
    ("R007", "E12", "R2", "arrien", [((3, 8), "The whole army of Darius was said to contain 40,000 cavalry, 1,000,000 infantry")],
     1040000, 1040000, "rapporté", TOTAL, "« was said » ; et 200 chars armés de faux"),
    ("R008", "E12", "R2", "diodore", [(53, "eight hundred thousand infantry and no less than two hundred thousand cavalry")],
     1000000, None, "au moins", TOTAL, ""),
    ("R009", "E12", "R2", "curce", [((4, 12), "Summa totius exercitus, equites XLV milia, pedestris acies DC milia expleverat")],
     645000, 645000, "exact", TOTAL, ""),
    ("R010", "E15", "R2", "arrien", [((3, 18), "with 40,000 infantry and 700 cavalry, had built a wall across the pass")],
     40700, 40700, "exact", TOTAL, ""),
    ("R011", "E15", "R2", "diodore", [(68, "Here the passage was held by Ariobarzanes with a force of twenty-five thousand infantry and three hundred cavalry")],
     25300, 25300, "exact", TOTAL, ""),
    ("R012", "E15", "R2", "curce", [((5, 3), "Ariobarzanes has cum XXV milibus peditum occupaverat")],
     25000, None, "au moins", TOTAL, "fantassins seulement : borne basse"),
    ("R013", "E18", "R2", "curce", [((7, 11), "Una erat petra, quam Arimazes Sogdianus XXX milibus armatorum obtinebat")],
     30000, 30000, "exact", TOTAL, "et des vivres pour deux ans (« per biennium »)"),
    ("R014", "E20", "R2", "arrien", [((5, 15), "He then took all his cavalry to the number of 4,000 men, all his chariots to the number of 300, with 200 of his elephants and 30,000 choice infantry")],
     34000, 34000, "exact", TOTAL, "chars et éléphants exclus (A.2)"),
    ("R015", "E20", "R2", "diodore", [(87, "He had more than fifty thousand infantry, about three thousand cavalry")],
     53000, None, "au moins", TOTAL, "et plus de 1 000 chars, 130 éléphants"),
    ("R016", "E20", "R2", "curce", [((8, 13), "peditum XXX fere milia"), ((8, 14), "C quadrigas et IIII milia equitum venienti agmini obiecit")],
     34000, 34000, "environ", TOTAL, "environ 30 000 fantassins (8.13) et 4 000 cavaliers (8.14)"),
    ("R017", "E22", "R2", "diodore", [(98, "He found them mobilized in force, eighty thousand infantry, ten thousand cavalry, and seven hundred chariots")],
     90000, 90000, "exact", TOTAL, "Sydraques et Malles"),
    ("R018", "E22", "R2", "curce", [((9, 4), "Nonaginta milia iuniorum peditum in armis erant, praeter hos equitum X milia nongentaeque quadrigae")],
     100000, 100000, "exact", TOTAL, "Sudraques et Malles"),
    ("R019", "E22", "R2", "justin", [((12, 9), "who met him with eighty thousand foot and sixty thousand horse")],
     140000, 140000, "exact", "Ambri et Sigambri (identification avec les Malles incertaine)",
     "périmètre différent : consigné, non retenu dans R2"),
    ("R020", "E08", "R4", "diodore", [(46, "all except a few were cut down fighting, in number more than seven thousand")],
     7000, None, "plus de", TOTAL, "et au moins 2 000 crucifiés, plus de 13 000 captifs (autres périmètres)"),
    ("R021", "E08", "R4", "curce", [((4, 4), "intra munimenta urbis VI milia armatorum trucidata sunt")],
     6000, 6000, "exact", TOTAL, "et 2 000 crucifiés (autre périmètre)"),
    ("R022", "E19", "R1", "diodore", [(85, "assaulting continuously for seven days and seven nights with relays of troops")],
     7, 7, "exact", TOTAL, "jours d'assaut"),
    ("R023", "E02", "R3", "arrien", [((1, 16), "Of the other cavalry over sixty were slain, and of the infantry, about thirty")],
     115, 115, "environ", TOTAL, "avec environ 25 Compagnons tués au premier choc (même chapitre) : 25 + 60 + 30 ; même total que la comparaison X01"),
    ("R024", "E05", "R3", "arrien", [((1, 20), "Of Alexander’s soldiers sixteen were killed and 300 wounded"),
                                     ((1, 22), "and of Alexander’s men about forty")],
     56, None, "au moins", TOTAL, "somme de deux sorties rapportées : borne basse du siège"),
    ("R025", "E05", "R4", "arrien", [((1, 20), "with about 170 others of the enemy"), ((1, 22), "Of the men in the city about one thousand were slain")],
     1170, None, "au moins", TOTAL, "somme de deux épisodes rapportés : borne basse du siège"),
]

# ----------------------------------------------------------------------------------- valeurs déjà vérifiées
# (identifiant existant, épisode, critère, borne basse, borne haute, qualificatif, périmètre, remarque)
OLD = [
    ("A004", "E02", "R3", 34, 34, "rapporté", TOTAL, "Plutarque d'après Aristobule"),
    ("A005", "E02", "R3", 129, 129, "exact", TOTAL, "9 fantassins + 120 cavaliers"),
    ("A002", "E02", "R4", 12000, None, "plus de", TOTAL, ""),
    ("A003", "E02", "R4", 22500, 22500, "rapporté", TOTAL, ""),
    ("K0001", "E02", "R4", 1000, 1000, "environ", "cavaliers seulement", "périmètre différent : non retenu dans R4"),
    ("A001", "E02", "R2", 40000, 40000, "environ", TOTAL, "20 000 cavaliers et un peu moins de 20 000 fantassins"),
    ("A016", "E07", "R3", 120, 120, "environ", "hommes de marque seulement", "périmètre différent : non retenu dans R3"),
    ("A019", "E07", "R3", 450, 450, "exact", TOTAL, ""),
    ("A022", "E07", "R3", 452, 452, "exact", TOTAL, ""),
    ("A024", "E07", "R3", 280, 280, "exact", TOTAL, ""),
    ("A017", "E07", "R4", 100000, 100000, "environ", TOTAL, ""),
    ("A018", "E07", "R4", 110000, None, "plus de", TOTAL, ""),
    ("A020", "E07", "R4", 110000, None, "plus de", TOTAL, ""),
    ("A021", "E07", "R4", 110000, 110000, "exact", TOTAL, ""),
    ("A023", "E07", "R4", 71000, 71000, "exact", TOTAL, ""),
    ("O01", "E08", "R1", 210, 210, "exact", TOTAL, "7 mois"),
    ("O02", "E08", "R1", 210, 210, "exact", TOTAL, "7 mois"),
    ("A029", "E08", "R1", 210, 210, "exact", TOTAL, "prise au 7e mois"),
    ("A028", "E08", "R3", 400, 400, "environ", TOTAL, "tout le siège"),
    ("A027", "E08", "R4", 8000, 8000, "environ", TOTAL, ""),
    ("O08", "E09", "R1", 60, 60, "exact", TOTAL, "2 mois"),
    ("A030", "E09", "R4", 10000, 10000, "environ", TOTAL, "Perses et Arabes"),
    ("A040", "E12", "R2", 500000, 500000, "exact", TOTAL, ""),
    ("K0043", "E12", "R3", 100, 100, "environ", TOTAL, ""),
    ("A037", "E12", "R3", 500, 500, "environ", TOTAL, ""),
    ("A039", "E12", "R3", None, 300, "moins de", TOTAL, ""),
    ("K0044", "E12", "R4", 300000, 300000, "rapporté", TOTAL, "« said to have been » : chiffre contesté"),
    ("A036", "E12", "R4", 90000, None, "plus de", TOTAL, ""),
    ("A038", "E12", "R4", 40000, 40000, "exact", TOTAL, "comptés par les vainqueurs"),
    ("A062", "E18", "R3", 30, 30, "exact", TOTAL, "les grimpeurs : seule action de vive force rapportée"),
    ("K0100", "E19", "R1", 4, None, "au moins", TOTAL, "au moins 4 jours de travaux"),
    ("A070", "E20", "R3", 310, 310, "environ", TOTAL, "80 + 10 + 20 + 200"),
    ("A072", "E20", "R3", 980, None, "plus de", TOTAL, "280 cavaliers et plus de 700 fantassins"),
    ("K0105", "E20", "R4", 23000, 23000, "environ", TOTAL, "20 000 fantassins et 3 000 cavaliers"),
    ("A071", "E20", "R4", 12000, None, "plus de", TOTAL, ""),
    ("A081", "E22", "R4", 5000, None, "au moins", TOTAL, "une seule place prise : borne basse de la campagne"),
]

# ----------------------------------------------------------------------------------------------- cotes R5
DEFENSE = [
    ("E02", 2, "arrien", (1, 13), "these banks are steep and in some places abrupt", "fleuve à franchir sous le feu"),
    ("E04", 3, "arrien", (1, 19), "He then stationed his military engines near the wall", "ville fortifiée"),
    ("E05", 3, "arrien", (1, 20), "leading his men up to the wall in the direction of the gate leading towards Mylasa", "ville fortifiée"),
    ("E07", 2, "arrien", (2, 8), "across the river Pinarus", "fleuve entre les armées"),
    ("E08", 4, "arrien", (2, 18), "the city was an island", "île fortifiée (« fortified all round with lofty walls »)"),
    ("E09", 3, "arrien", (2, 26), "had been built upon a lofty mound, around which a strong wall had been carried", "ville fortifiée sur une butte"),
    ("E12", 1, "arrien", (3, 8), "in a district everywhere level", "terrain ouvert, aplani pour les chars"),
    ("E15", 2, "arrien", (3, 18), "had built a wall across the pass", "col barré d'un mur"),
    ("E18", 5, "arrien", (4, 18), "he found it precipitous on all sides against assault", "rocher escarpé"),
    ("E19", 5, "arrien", (4, 28), "For stupendous is this rock in this land", "rocher (« impregnable even by Heracles »)"),
    ("E20", 2, "arrien", (5, 9), "being resolved to obstruct the passage of the Macedonians", "fleuve défendu"),
    ("E22", 3, "arrien", (6, 9), "abandoned the walls of the city and fled for safety into the citadel", "ville fortifiée et citadelle"),
]
EPISODES = ["E02", "E04", "E05", "E07", "E08", "E09", "E12", "E15", "E18", "E19", "E20", "E22"]


def cite(src, key) -> str:
    return veo.cite(src, key)


def clean(s: str) -> str:
    """Normalisation de veo.norm, plus le retrait des numéros de page de l'édition imprimée (« p181 »)."""
    return veo.norm(re.sub(r"\bp\d{1,4}\b", " ", str(s)))


def main() -> int:
    texts = veo.chapter_texts()
    errors, rows = [], []
    for rid, ep, crit, src, items, lo, hi, qual, per, rem in NEW:
        for key, ex in items:
            if clean(ex) not in clean(texts[src].get(key, "")):
                errors.append(f"{rid} : extrait introuvable dans {cite(src, key)} « {ex} »")
        rows.append(dict(obs_id=rid, episode=ep, critere=crit, borne_basse=lo, borne_haute=hi, qualificatif=qual,
                         perimetre=per, retenu=per == TOTAL, tradition=TRAD[src], auteur=AUTEUR[src],
                         citation=" ; ".join(dict.fromkeys(cite(src, k) for k, _ in items)),
                         extraits=" | ".join(ex for _, ex in items), origine="nouvelle lecture (vérifiée)",
                         remarque=rem, verification=LU))
    uni = pd.read_csv(ROOT / "Data" / "processed" / "unified_observations.csv").set_index("obs_id")
    for oid, ep, crit, lo, hi, qual, per, rem in OLD:
        if oid not in uni.index:
            errors.append(f"{oid} : observation existante introuvable")
            continue
        u = uni.loc[oid]
        rows.append(dict(obs_id=oid, episode=ep, critere=crit, borne_basse=lo, borne_haute=hi, qualificatif=qual,
                         perimetre=per, retenu=per == TOTAL, tradition=u.tradition, auteur=u.auteur,
                         citation=u.citation, extraits=str(u.repere), origine="observation déjà vérifiée",
                         remarque=f"valeur source : {u.valeur} {u.unite if isinstance(u.unite, str) else ''}".strip()
                                  + (f" ; {rem}" if rem else ""), verification="voir le fichier d'origine"))
    drows = []
    for ep, cote, src, key, ex, lab in DEFENSE:
        ok = clean(ex) in clean(texts[src].get(key, ""))
        if not ok:
            errors.append(f"R5 {ep} : extrait introuvable dans {cite(src, key)} « {ex} »")
        drows.append(dict(episode=ep, cote_R5=cote, libelle=lab, citation=cite(src, key), extrait=ex, verifie=ok))
    if errors:
        print("ERREURS :\n  " + "\n  ".join(errors))
        return 1
    obs = pd.DataFrame(rows)
    assert set(obs.episode) <= set(EPISODES) and obs.obs_id.is_unique
    obs.to_csv(META / "resistance_observations.csv", index=False, encoding="utf-8")
    pd.DataFrame(drows).to_csv(META / "resistance_defense_coding.csv", index=False, encoding="utf-8")
    kept = obs[obs.retenu]
    print(f"{len(obs)} valeurs ({int((obs.origine.str.startswith('nouvelle')).sum())} nouvelles, extraits vérifiés ; "
          f"{int((~obs.origine.str.startswith('nouvelle')).sum())} reprises) ; {len(kept)} retenues (même périmètre) ; "
          f"{len(drows)} cotes R5 vérifiées ; par critère : {kept.critere.value_counts().sort_index().to_dict()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
