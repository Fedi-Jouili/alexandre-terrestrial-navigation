"""Vérification INDIVIDUELLE des 137 candidats repérés automatiquement dans Arrien (Data/interim/segment_candidates.csv).

Chaque candidat a été lu dans son contexte (±220 caractères de la traduction Chinnock, Gutenberg 46976) le
2026-12-11. Le verdict ci-dessous est un jugement de lecture, consigné candidat par candidat ; il ne repose sur
aucune règle automatique. Limites : lecture de la traduction anglaise, pas du texte grec ; contexte court (le
chapitre entier a été consulté seulement lorsque le point de départ d'un trajet était ambigu, ce qui est signalé).

Catégories de portée :
  segment_complet   trajet de l'armée entre deux événements consécutifs du corpus, mesuré en entier
  trajet_partiel    portion du trajet d'un segment (ou marche d'Alexandre avec une partie de l'armée)
  hors_corpus       trajet ou lieu extérieur aux 25 événements curés
  duree_evenement   durée d'un événement du corpus (siège, traversée)
  sejour            arrêt (durée de repos), composante possible du temps de trajet
  pertes_propres    pertes de l'armée d'Alexandre lors d'un événement
  pertes_ennemies   pertes adverses (non utilisables comme difficulté subie)
  butin             richesse capturée lors d'un événement (indicateur possible de « valeur », non interprété)
  dimension_locale  distance ou dimension locale (camp, rempart, fleuve), pas un trajet
  divergence        valeurs différentes données par plusieurs auteurs
  conteste          valeur rapportée avec réserve explicite par Arrien
  expedition_annexe opération d'un détachement : l'armée n'est pas un seul « chemin »
  hors_sujet        sans rapport avec P, D ou C
  doublon           même passage repéré pour deux segments (chapitre frontière)
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

V = {  # cand_id: (portée, critère potentiel, segment ou événement concerné, valeur, unité, attribution, remarque)
    "K0000": ("hors_corpus", "C", "Macédoine→Sestos (avant E01)", "20", "jours", "Arrien", "« in twenty days altogether from the time of his starting from home »"),
    "K0001": ("pertes_ennemies", "-", "E02", "1000", "cavaliers perses tués", "Arrien", "« only about 1,000 were killed »"),
    "K0002": ("pertes_propres", "D", "E02", "60+30", "hommes (cavalerie hors Compagnons ; infanterie)", "Arrien", "« over sixty were slain, and of the infantry, about thirty » ; les 25 Compagnons sont cités plus haut dans le chapitre"),
    "K0003": ("dimension_locale", "-", "E03", "70", "stades", "Arrien", "distance à Sardes lors de la reddition"),
    "K0004": ("dimension_locale", "-", "E03", "20", "stades", "Arrien", "camp sur l'Hermos"),
    "K0005": ("doublon", "-", "K0003", "", "", "", ""),
    "K0006": ("doublon", "-", "K0004", "", "", "", ""),
    "K0007": ("hors_sujet", "-", "E04", "3", "jours", "Arrien", "avance de la flotte de Nicanor"),
    "K0008": ("doublon", "-", "K0007", "", "", "", ""),
    "K0009": ("dimension_locale", "-", "E05", "5", "stades", "Arrien", "camp devant Halicarnasse"),
    "K0010": ("hors_sujet", "-", "E05", "« a few days »", "", "Arrien", "intervalle imprécis pendant le siège"),
    "K0011": ("pertes_propres", "D", "E05 (un épisode)", "16 tués, 300 blessés", "hommes", "Arrien", "sortie nocturne : épisode, pas le siège entier"),
    "K0012": ("doublon", "-", "K0009", "", "", "", ""),
    "K0013": ("doublon", "-", "K0010", "", "", "", ""),
    "K0014": ("doublon", "-", "K0011", "", "", "", ""),
    "K0015": ("hors_sujet", "-", "E05", "« a few days »", "", "Arrien", "imprécis"),
    "K0016": ("hors_sujet", "-", "E05", "« a few days »", "", "Arrien", "imprécis"),
    "K0017": ("pertes_propres", "D", "E05 (un épisode)", "environ 40", "hommes", "Arrien", "et environ 1 000 assiégés tués ; épisode seulement"),
    "K0018": ("hors_sujet", "-", "", "1000", "talents", "Arrien", "offre de corruption"),
    "K0019": ("hors_corpus", "P?", "Aspendos", "50", "talents", "Arrien", "contribution imposée, lieu hors corpus"),
    "K0020": ("hors_corpus", "P?", "Aspendos", "100", "talents", "Arrien", "contribution portée à 100 talents"),
    "K0021": ("sejour", "C", "E05→E06 (Célènes)", "10", "jours", "Arrien", "« Remaining here ten days »"),
    "K0022": ("hors_sujet", "-", "", "1", "jour", "Arrien", "inscription de Sardanapale"),
    "K0023": ("expedition_annexe", "-", "E06→E07 (Cilicie)", "7", "jours", "Arrien", "expédition contre les montagnards, retour à Soloi"),
    "K0024": ("hors_corpus", "P?", "Soloi", "200", "talents", "Arrien", "amende imposée"),
    "K0025": ("hors_sujet", "-", "", "2", "jours de marche", "Arrien", "position de Darius par rapport aux Portes assyriennes"),
    "K0026": ("butin", "P?", "E07", "3000", "talents", "Arrien", "« no more than 3,000 talents were captured » dans le camp"),
    "K0027": ("hors_sujet", "-", "", "50", "talents", "Arrien", "remise d'amende"),
    "K0028": ("hors_sujet", "-", "", "30", "talents", "Arrien", "Agis (autre acteur)"),
    "K0029": ("expedition_annexe", "-", "E08 (Anti-Liban)", "10", "jours", "Arrien", "expédition pendant le siège de Tyr"),
    "K0030": ("hors_sujet", "-", "", "10 000", "talents", "Arrien", "offre diplomatique de Darius"),
    "K0031": ("doublon", "-", "K0030", "", "", "", ""),
    "K0032": ("dimension_locale", "-", "E09", "20", "stades", "Arrien", "Gaza à 20 stades de la mer"),
    "K0033": ("dimension_locale", "-", "E09", "2", "stades", "Arrien", "largeur du terrassement de siège"),
    "K0034": ("trajet_partiel", "C", "E10→E11", "1600", "stades", "Aristobule (rapporté par Arrien)", "le long de la côte jusqu'à Parétonion ; départ côtier, pas Memphis"),
    "K0035": ("doublon", "-", "K0034", "", "", "", ""),
    "K0036": ("dimension_locale", "-", "E11", "40", "stades", "Arrien", "largeur de l'oasis"),
    "K0037": ("divergence", "-", "Gaugamèles–Arbèles", "600", "stades", "Arrien 3.8", "à comparer à 6.11 (600 ou 500 selon les auteurs)"),
    "K0038": ("doublon", "-", "K0037", "", "", "", ""),
    "K0039": ("dimension_locale", "-", "E12", "60", "stades", "Arrien", "distance entre les armées"),
    "K0040": ("dimension_locale", "-", "E12", "30", "stades", "Arrien", "idem"),
    "K0041": ("sejour", "C", "E11→E12", "4", "jours", "Arrien", "repos avant Gaugamèles"),
    "K0042": ("trajet_partiel", "C", "E12→E13 (poursuite jusqu'à Arbèles)", "600", "stades", "Arrien", "« pursued altogether about 600 stades from the battle-field »"),
    "K0043": ("pertes_propres", "D", "E12", "environ 100 ; plus de 1000 chevaux", "hommes ; chevaux", "Arrien", ""),
    "K0044": ("conteste", "-", "E12", "300 000", "ennemis tués", "« said to have been »", "chiffre rapporté, invraisemblable, non retenu"),
    "K0045": ("segment_complet", "C", "E13→E14", "20", "jours", "Arrien", "« In twenty days the king arrived at Susa from Babylon »"),
    "K0046": ("butin", "P?", "E14", "50 000", "talents", "Arrien", "trésor de Suse"),
    "K0047": ("hors_sujet", "-", "", "3000", "talents", "Arrien", "fonds confiés à Ménès"),
    "K0048": ("doublon", "-", "K0045", "", "", "", ""), "K0049": ("doublon", "-", "K0046", "", "", "", ""),
    "K0050": ("doublon", "-", "K0047", "", "", "", ""), "K0051": ("doublon", "-", "K0045", "", "", "", ""),
    "K0052": ("doublon", "-", "K0046", "", "", "", ""), "K0053": ("doublon", "-", "K0047", "", "", "", ""),
    "K0054": ("pertes_ennemies", "-", "E14→E15 (Uxiens)", "« many »", "", "Arrien", "non chiffré"),
    "K0055": ("trajet_partiel", "C", "E15 (marche de contournement)", "100", "stades", "Arrien", "marche de nuit d'un détachement mené par Alexandre"),
    "K0056": ("doublon", "-", "K0055", "", "", "", ""), "K0057": ("doublon", "-", "K0055", "", "", "", ""),
    "K0058": ("trajet_partiel", "C", "E16→E17", "3", "jours restants", "Arrien", "« only three days' journey from Ecbatana » lors de la rencontre de Bistanès"),
    "K0059": ("hors_sujet", "-", "", "5", "jours", "Arrien", "fuite de Darius"),
    "K0060": ("hors_sujet", "-", "", "7000", "talents", "Arrien", "argent emporté par Darius"),
    "K0061": ("hors_sujet", "-", "", "2000", "talents", "Arrien", "gratification aux alliés"),
    "K0062": ("doublon", "-", "K0058", "", "", "", ""), "K0063": ("doublon", "-", "K0059", "", "", "", ""),
    "K0064": ("doublon", "-", "K0060", "", "", "", ""), "K0065": ("doublon", "-", "K0061", "", "", "", ""),
    "K0066": ("trajet_partiel", "C", "E17→E18 (jusqu'à Rhagae)", "11", "jours", "Arrien", "« on the eleventh day arrived at Rhagae » ; chapitre 3.20 relu en entier : départ implicite d'Ecbatane (suite de 3.19, non nommé dans la phrase) ; marche forcée d'une partie de l'armée ; pertes non chiffrées (« many of his soldiers were left behind … many of the horses died »)"),
    "K0067": ("sejour", "C", "E17→E18 (Rhagae)", "5", "jours", "Arrien", ""),
    "K0068": ("trajet_partiel", "C", "E17→E18 (poursuite de Darius)", "400", "stades (de nuit)", "Arrien", "détachement léger"),
    "K0069": ("hors_sujet", "-", "", "2", "jours de vivres", "Arrien", "logistique"),
    "K0070": ("sejour", "C", "E17→E18", "4", "jours", "Arrien", ""),
    "K0071": ("trajet_partiel", "C", "E17→E18 (vers Artacoana)", "600 stades en 2 jours", "stades ; jours", "Arrien", "marche forcée d'une partie de l'armée"),
    "K0072": ("sejour", "C", "E17→E18 (Zadracarta)", "15", "jours", "Arrien", ""),
    "K0073": ("doublon", "-", "K0071", "", "", "", ""),
    "K0074": ("dimension_locale", "-", "Oxus", "6", "stades (largeur)", "Arrien", "obstacle"),
    "K0075": ("trajet_partiel", "C", "E17→E18 (traversée de l'Oxus)", "5", "jours", "Arrien", "durée de franchissement"),
    "K0076": ("expedition_annexe", "-", "E17→E18 (Ptolémée)", "10 jours de marche en 4", "jours", "Arrien", "détachement de Ptolémée"),
    "K0077": ("doublon", "-", "K0076", "", "", "", ""),
    "K0078": ("hors_sujet", "-", "", "« a few days »", "", "Arrien", "imprécis"),
    "K0079": ("hors_corpus", "D?", "cinq cités de Sogdiane", "2", "jours", "Arrien", "titre de chapitre"),
    "K0080": ("doublon", "-", "K0079", "", "", "", ""),
    "K0081": ("hors_corpus", "D?", "cité de Sogdiane", "1", "jour de siège", "Arrien", "et environ 8 000 ennemis tués"),
    "K0082": ("hors_sujet", "-", "", "20", "jours", "Arrien", "fortification d'une ville"),
    "K0083": ("trajet_partiel", "C", "E17→E18 (vers Maracanda)", "1500 stades en 3 jours", "stades ; jours", "Arrien", "colonne légère"),
    "K0084": ("doublon", "-", "K0083", "", "", "", ""),
    "K0085": ("hors_sujet", "-", "", "3", "jours", "Arrien", "deuil après la mort de Cleitos"),
    "K0086": ("hors_sujet", "-", "", "« a few days »", "", "Arrien", "imprécis"),
    "K0087": ("pertes_ennemies", "-", "", "150", "cavaliers", "Arrien", "combat d'un autre commandant"),
    "K0088": ("pertes_ennemies", "-", "", "800 ; Coenus perd 25 + 12", "hommes", "Arrien", "combat de Coenus"),
    "K0089": ("hors_sujet", "-", "E18", "12", "talents (prime)", "Arrien", "récompense promise : indice qualitatif de difficulté, non chiffrable"),
    "K0090": ("doublon", "-", "K0089", "", "", "", ""),
    "K0091": ("dimension_locale", "-", "rocher de Chorienès (hors corpus)", "20 / 60", "stades (hauteur / circuit)", "Arrien", ""),
    "K0092": ("hors_sujet", "-", "", "2", "mois de vivres", "Arrien", ""),
    "K0093": ("trajet_partiel", "C", "E18→E19 (Bactres→Alexandrie du Caucase)", "10", "jours", "Arrien", "« crossed the Caucasus in ten days »"),
    "K0094": ("expedition_annexe", "-", "E18→E19 (Héphestion)", "30", "jours de siège", "Arrien", "détachement"),
    "K0095": ("dimension_locale", "-", "", "7", "stades", "Arrien", "tactique"),
    "K0096": ("dimension_locale", "D?", "E19", "200 / 11", "stades (circuit / hauteur)", "« is said »", "dimensions rapportées d'Aornos"),
    "K0097": ("doublon", "-", "K0096", "", "", "", ""), "K0098": ("doublon", "-", "K0096", "", "", "", ""),
    "K0099": ("doublon", "-", "K0096", "", "", "", ""),
    "K0100": ("duree_evenement", "D", "E19", "au moins 4", "jours de travaux", "Arrien", "durée partielle du siège d'Aornos"),
    "K0101": ("hors_sujet", "-", "", "200", "talents", "Arrien", "présents de Taxile"),
    "K0102": ("conteste", "-", "Indus", "40–100", "stades (largeur)", "Ctésias, mis en doute par Arrien", ""),
    "K0103": ("doublon", "-", "K0102", "", "", "", ""),
    "K0104": ("dimension_locale", "-", "E20", "150", "stades", "Arrien", "distance camp–promontoire (manœuvre)"),
    "K0105": ("pertes_ennemies", "-", "E20", "20 000 + 3 000", "hommes", "Arrien", ""),
    "K0106": ("dimension_locale", "-", "Acésinès", "15", "stades (largeur)", "Ptolémée", "pertes non chiffrées au franchissement"),
    "K0107": ("dimension_locale", "-", "Indus", "40", "stades (largeur moyenne)", "Arrien", ""),
    "K0108": ("doublon", "-", "K0107", "", "", "", ""),
    "K0109": ("hors_sujet", "-", "", "3", "jours", "Arrien", "décalage d'une colonne"),
    "K0110": ("dimension_locale", "-", "Hydaspe", "20", "stades (largeur)", "Arrien", ""),
    "K0111": ("sejour", "C", "E21→E22", "2", "jours", "Arrien", ""),
    "K0112": ("expedition_annexe", "-", "E21→E22", "3 / 5", "jours de décalage", "Arrien", "armée divisée en colonnes et flotte"),
    "K0113": ("doublon", "-", "K0112", "", "", "", ""), "K0114": ("doublon", "-", "K0112", "", "", "", ""),
    "K0115": ("trajet_partiel", "C", "E21→E22 (approche des Malles)", "100", "stades (1er jour)", "Arrien", "désert sans eau"),
    "K0116": ("trajet_partiel", "C", "E21→E22 (approche des Malles)", "400", "stades (jour et nuit)", "Arrien", ""),
    "K0117": ("sejour", "C", "E22", "1", "jour", "Arrien", ""),
    "K0118": ("sejour", "C", "E22", "1", "jour", "Arrien", ""),
    "K0119": ("divergence", "-", "Gaugamèles–Arbèles", "600 ou 500", "stades", "auteurs cités par Arrien 6.11", "« those who make Arbela most distant say … 600 … least distant, say … 500 »"),
    "K0120": ("doublon", "-", "K0119", "", "", "", ""),
    "K0121": ("dimension_locale", "-", "Indus", "100", "stades", "Arrien", ""),
    "K0122": ("dimension_locale", "-", "Indus", "200", "stades", "Arrien", "navigation"),
    "K0123": ("dimension_locale", "-", "Indus", "200", "stades", "Arrien", "navigation"),
    "K0124": ("dimension_locale", "-", "bouches de l'Indus", "1800", "stades", "Arrien", ""),
    "K0125": ("hors_sujet", "-", "", "3", "jours", "Arrien", "reconnaissance côtière"),
    "K0126": ("hors_sujet", "-", "", "4", "mois de vivres", "Arrien", ""),
    "K0127": ("duree_evenement", "C/D", "E23 (Ora→Poura)", "60", "jours", "Arrien", "« arrived there in sixty days after starting from Ora » ; Arrien signale que Néarque seul conteste l'ampleur des souffrances (divergence qualitative)"),
    "K0128": ("hors_sujet", "-", "", "20", "stades", "Arrien", "camp éloigné de l'eau"),
    "K0129": ("trajet_partiel", "C", "E23", "7", "jours le long de la côte", "Arrien", ""),
    "K0130": ("hors_sujet", "-", "", "20 000", "talents", "« said »", "dettes de l'armée"),
    "K0131": ("hors_sujet", "-", "", "60", "talents", "Arrien (discours)", ""),
    "K0132": ("hors_sujet", "-", "", "500", "talents", "Arrien (discours)", ""),
    "K0133": ("hors_sujet", "-", "", "800", "talents", "Arrien (discours)", ""),
    "K0134": ("hors_sujet", "-", "", "10", "mois", "Arrien", ""),
    "K0135": ("hors_sujet", "-", "", "10 000", "talents", "« some say »", "bûcher d'Héphestion"),
    "K0136": ("hors_sujet", "-", "", "« many days »", "", "Arrien", "imprécis"),
}

cand = pd.read_csv(ROOT / "Data" / "interim" / "segment_candidates.csv")
assert set(cand.cand_id) == set(V), "chaque candidat doit avoir un verdict de lecture"
rows = []
for c in cand.itertuples():
    portee, crit, cible, val, unit, attr, rem = V[c.cand_id]
    rows.append(dict(cand_id=c.cand_id, citation=f"Arr. Anab. {c.book}.{c.chapter}", segment_repere=c.segment,
                     repere=c.match, portee=portee, critere_potentiel=crit, cible=cible, valeur=val, unite=unit,
                     attribution=attr, remarque=rem, verification="lecture individuelle du contexte (trad. Chinnock), 2026-12-11"))
out = pd.DataFrame(rows)
out.to_csv(ROOT / "Data" / "metadata" / "verified_segment_observations.csv", index=False, encoding="utf-8")
print(out.portee.value_counts().to_string())
