"""Étude complémentaire : l'ordre des conquêtes et le prix du détour côtier (334–330). Analyse EXPLORATOIRE.

Le modèle ne dit pas si Alexandre a choisi les « bonnes » villes : la valeur d'une ville (richesse, position, symbole)
n'est pas documentée, et l'étude de testabilité du projet la classe « non identifiable ». Il mesure ce que les choix
documentés ont coûté en jours de marche, sous les hypothèses du réseau reconstitué :

1. ordre : les villes prises étant fixées (avec le point de départ et le point d'arrivée de chaque phase), l'ordre suivi
   était-il le plus court ? Problème du voyageur de commerce à extrémités fixées, résolu exactement : énumération de
   tous les ordres pour une phase (au plus 8 villes), programmation dynamique de Held et Karp pour l'ensemble ;
2. détour côtier : combien de jours de marche la campagne Tyr → Gaza → Égypte a-t-elle ajoutés à une marche directe
   d'Issos à Gaugamèles, à côté des mois de siège et de la raison donnée par Alexandre lui-même (Arrien 2.17) ?

Coût d'une étape : heures de marche du réseau géographique (pente, gués, hors-route), au facteur de marche des réseaux
civils (κ = 0,75), converties en jours d'armée au rythme de base P : jours = heures × κ_réseau / κ(P) / 7 h. Le temps
de franchissement des fleuves est rééchelonné avec la marche (approximation déclarée). Les durées de siège et de séjour
ne dépendent pas de l'ordre : elles sortent de la comparaison des ordres.
"""
from __future__ import annotations

import html
import itertools
import re
from pathlib import Path

# Phases : départ et arrivée imposés (débarquement, batailles décidées par l'adversaire) ; villes prises entre les deux.
PHASES = {
    "P1": dict(nom="Asie Mineure (334–333)", debut="E01", fin="E07", villes=["E03", "E04", "E05", "E06"],
               reseaux=("GEO-S1",),
               note="Le Granique (bataille près d'un fleuve, juste après Ilion) n'est pas un lieu du réseau ; Issos, "
                    "point d'arrivée, est la bataille imposée par Darius."),
    "P2": dict(nom="Levant et Égypte (333–331)", debut="E07", fin="E12", villes=["E08", "E09", "E10"],
               reseaux=("GEO-S1",),
               note="L'aller-retour à l'oracle de Siwa est hors réseau et n'est pas compté ; Gaugamèles, point "
                    "d'arrivée, est la bataille imposée par Darius."),
    "P3": dict(nom="Cœur de l'Empire (331–330)", debut="E12", fin="E17", villes=["E13", "E14", "E16"],
               reseaux=("GEO-S1", "GEO-S2"),
               note="Les Portes persiques, sur le chemin de Persépolis, sont hors réseau."),
    "ENS": dict(nom="Ensemble 334–330 (villes seulement)", debut="E01", fin="E17",
                villes=["E03", "E04", "E05", "E06", "E08", "E09", "E10", "E13", "E14", "E16"],
                reseaux=("GEO-S1", "GEO-S2"),
                note="Les batailles (Issos, Gaugamèles) sont retirées : elles n'étaient pas des villes choisies. "
                     "L'optimum ignore la chronologie, l'armée perse, la flotte et les saisons : c'est une borne, "
                     "pas un plan praticable."),
}
# Noms français des lieux des épisodes (affichage seulement ; l'identifiant Pleiades vient de Neo4j).
VILLES = {"E01": "Ilion", "E03": "Sardes", "E04": "Milet", "E05": "Halicarnasse", "E06": "Gordion", "E07": "Issos",
          "E08": "Tyr", "E09": "Gaza", "E10": "Memphis", "E12": "Gaugamèles", "E13": "Babylone", "E14": "Suse",
          "E16": "Persépolis", "E17": "Ecbatane"}
# Détour côtier : itinéraire documenté (Arrien 2.13–3.7) contre la marche directe vers la bataille décisive.
DETOUR = dict(documente=["E07", "E08", "E09", "E10", "E08", "E12"], direct=["E07", "E12"], reseaux=("GEO-S1",))
SIEGES = {"E08": dict(ville="Tyr", mois=7, citation="Curt. 4.4.19", source="neo4j"),
          "E09": dict(ville="Gaza", mois=2, citation="Diod. XVII.48.7", source="fichier vérifié")}
DUREE_DOCUMENTEE_MOIS = 23          # Issos (Maimaktérion, archontat de Nicostratos) → Gaugamèles (Pyanepsion, 331)

# Extraits vérifiés mot pour mot dans les textes téléchargés (Data/raw/historical_texts).
EXTRAITS = {
    "raison": ("Arr. Anab. 2.17", "gutenberg_46976.txt",
               "I see that an expedition to Egypt will not be safe for us, so long as the Persians retain the "
               "sovereignty of the sea"),
    "flotte": ("Arr. Anab. 2.20", "gutenberg_46976.txt", "so that about eighty Phoenician ships joined him"),
    "chypre": ("Arr. Anab. 2.20", "gutenberg_46976.txt",
               "the kings of Cyprus put into Sidon with about one hundred and twenty ships"),
    "retour": ("Arr. Anab. 3.6", "gutenberg_46976.txt", "When he arrived at Tyre, he found his fleet already there"),
    "issos": ("Arr. Anab. 2.11", "gutenberg_46976.txt", "in the month Maimacterion, when Nicostratus was archon"),
    "gaugameles": ("Arr. Anab. 3.15", "gutenberg_46976.txt",
                   "fought in the archonship of Aristophanes at Athens, in the month Pyanepsion"),
    "tyr": ("Curt. 4.4.19", "curtius_latin_book04_thayer.html", "Tyros septimo mense, quam oppugnari coepta"),
    "gaza": ("Diod. XVII.48.7", "diodorus_xvii_C_thayer.html", "took the city by storm after a siege of two months"),
}


def _normaliser(texte: str) -> str:
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = html.unescape(texte)
    texte = re.sub(r"\[\d+\]", "", texte)
    return re.sub(r"\s+", " ", texte).strip()


def verifier_extraits(dossier: Path) -> dict:
    """Chaque extrait cité doit figurer mot pour mot (espaces et balises normalisés) dans son texte téléchargé."""
    out = {}
    for cle, (citation, fichier, extrait) in EXTRAITS.items():
        p = dossier / fichier
        out[cle] = p.exists() and _normaliser(extrait) in _normaliser(p.read_text(encoding="utf-8", errors="replace"))
    return out


def jours_armee(heures: float, kappa_reseau: float, kappa_armee: float, h_jour: float = 7.0) -> float:
    """Heures de marche du réseau (facteur κ_réseau) → jours de marche de l'armée (facteur κ(P), h_jour heures/jour)."""
    return heures * kappa_reseau / kappa_armee / h_jour


def cout_ordre(M: dict, sequence: list) -> float:
    """Coût d'une séquence de villes : somme des plus courts chemins entre villes consécutives (M[a][b])."""
    return sum(M[a][b] for a, b in zip(sequence, sequence[1:]))


def tous_les_ordres(M: dict, debut, fin, villes: list) -> list[tuple]:
    """Tous les ordres de visite (au plus 8 villes), triés par coût croissant : [(coût, ordre), …]. Exact."""
    if len(villes) > 8:
        raise ValueError("énumération limitée à 8 villes : utiliser held_karp")
    return sorted((cout_ordre(M, [debut, *o, fin]), list(o)) for o in itertools.permutations(villes))


def held_karp(M: dict, debut, fin, villes: list) -> tuple[float, list]:
    """Plus court chemin hamiltonien de `debut` à `fin` par toutes les `villes` (programmation dynamique exacte de
    Held et Karp, O(2^n n²)). Renvoie (coût, ordre des villes)."""
    n = len(villes)
    if n == 0:
        return M[debut][fin], []
    # C[(S, j)] : coût minimal de debut → toutes les villes de S, en finissant par la ville j (j ∈ S)
    C = {(1 << j, j): (M[debut][villes[j]], None) for j in range(n)}
    for taille in range(2, n + 1):
        for S in (sum(1 << i for i in comb) for comb in itertools.combinations(range(n), taille)):
            for j in range(n):
                if not S & (1 << j):
                    continue
                R = S & ~(1 << j)
                C[(S, j)] = min(((C[(R, k)][0] + M[villes[k]][villes[j]], k) for k in range(n) if R & (1 << k)),
                                key=lambda x: x[0])
    plein = (1 << n) - 1
    cout, j = min(((C[(plein, j)][0] + M[villes[j]][fin], j) for j in range(n)), key=lambda x: x[0])
    ordre, S = [], plein
    while j is not None:
        ordre.append(villes[j])
        S, j = S & ~(1 << j), C[(S, j)][1]
    return cout, ordre[::-1]
