"""Vérification INDIVIDUELLE des mentions repérées par tools/extract_event_candidates.py (révision de la matrice de
testabilité, lecture du 2026-12-12 par l'assistant d'IA ; à relire par l'équipe) et des passages de Strabon et de
Pline lus directement.

Chaque observation retenue porte un extrait original (« repere ») ; le script vérifie MÉCANIQUEMENT que cet extrait
figure dans le texte source (candidat repéré, ou page brute pour Strabon et Pline) : aucune valeur sans sa preuve.
Les comparaisons entre sources (condition X) ne sont pas étiquetées à la main : elles sont calculées par une règle
déclarée (même grandeur et même périmètre : concordance si l'écart relatif est d'au plus 10 %, contradiction au-delà ;
périmètres différents : différence de contexte), et l'indépendance est comptée en traditions, pas en auteurs.

Géographie historique (lecture directe) : Hérodote 5.52–54 (Route royale, antérieure à 334) et Xénophon, Anabase I
(armée de Cyrus, 401) : indicateurs INDIRECTS (autres voyages, autres dates), jamais présentés comme des observations
de l'armée d'Alexandre ni comme des itinéraires alternatifs proposés.

Décisions et divisions de l'armée : chaque entrée porte des extraits vérifiés mécaniquement dans le chapitre cité.

Errata appliqués (2026-12-12) :
- N-15 : l'édition en ligne de Quinte-Curce insère des suppléments modernes (Freinsheim, Frobenius) ; ils sont retirés
  par tools/extract_event_candidates.py. A093 (Curt. 10.4, Sittacène → Sambana) en provenait : retiré, ainsi que la
  référence « Curt. 10.4 » de la décision D09 et la concordance X25. Les observations de Quinte-Curce qui reposent sur
  un mot restitué par un éditeur sont signalées (colonne restitution_editoriale).
- les séjours sont rattachés à H1 (additivité : durée non motrice), comme dans la matrice v1, et non à C-seg ;
- A050 (recul de 300 stades) décrit l'option RETENUE aux Portes persiques : G seulement, pas C-alt ;
- A102 (messagers à dromadaire) : vitesse sur la même route, C-unit et C-seg, pas une alternative.

Sorties (Data/metadata/) : verified_event_observations.csv, source_comparisons.csv, documented_decisions.csv,
army_divisions.csv, decision_evidence.csv (un extrait de preuve par ligne) ; et Data/interim/event_candidates_review.csv (statut de chaque candidat lu).
"""
from __future__ import annotations

import html
import re
import sys
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
META, INTERIM, RAW = ROOT / "Data" / "metadata", ROOT / "Data" / "interim", ROOT / "Data" / "raw" / "historical_texts"
LU = "lecture individuelle du contexte, 2026-12-12 (assistant d'IA ; à relire par l'équipe)"

# Traditions (pour compter des sources INDÉPENDANTES) : Arrien nomme ses sources (préface : Ptolémée, Aristobule) ;
# Diodore, Quinte-Curce et Justin forment la tradition dite « vulgate » (Quinte-Curce cite Clitarque, 9.8.15) ;
# Plutarque combine des sources multiples qu'il nomme parfois ; les distances de Strabon et Pline remontent aux
# bématistes d'Alexandre (Pline 6.61) ; Strabon 15.1.17 transmet Aristobule (même source qu'Arrien).
T = {"arr": "Arrien (Ptolémée, Aristobule)", "vul": "vulgate (Diodore, Quinte-Curce, Justin)",
     "plu": "Plutarque (sources multiples)", "bem": "bématistes (via Ératosthène–Strabon, Pline)",
     "ari": "Arrien (Ptolémée, Aristobule)", "str": "Strabon (sources non précisées)",
     "her": "Hérodote (Ve s. av. J.-C., avant la campagne)", "xen": "Xénophon (armée de Cyrus le Jeune, 401 av. J.-C.)"}
AUT = {"arrien": ("Arrien", "Anabase (trad. Chinnock, 1884)", "arr"),
       "diodore": ("Diodore de Sicile", "Bibliothèque historique XVII (trad. Welles, 1963)", "vul"),
       "curce": ("Quinte-Curce", "Histoires d'Alexandre (texte latin, LacusCurtius)", "vul"),
       "justin": ("Justin", "Abrégé de Trogue Pompée (trad. Watson, 1853)", "vul"),
       "plutarque": ("Plutarque", "Vie d'Alexandre (trad. Perrin, 1919)", "plu"),
       "strabon": ("Strabon", "Géographie (trad. Jones, LacusCurtius)", None),
       "pline": ("Pline l'Ancien", "Histoire naturelle VI (trad. Bostock et Riley, 1855)", "bem"),
       "herodote": ("Hérodote", "Histoires V (trad. Godley, 1920)", "her"),
       "xenophon": ("Xénophon", "Anabase I (trad. Brownson, 1922)", "xen")}

# --------------------------------------------------------------------------------------------- observations
# (oid, cid ou source, citation, portée, conditions, cible, valeur, unité, qualificatif, repère, remarque[, tradition])
O = [
    # --- 334 : Granique, Sardes, Halicarnasse
    ("A001", "V0019", "Arr. Anab. 1.14", "forces_adverses", "D", "E02", "20000+20000", "cavaliers + fantassins (environ)", "environ", "The Persian cavalry were about 20,000 in number", "indicateur indirect de difficulté (forces affrontées)"),
    ("A002", "V0399", "Diod. XVII.21", "pertes_ennemies", "D", "E02", "10000+2000", "fantassins + cavaliers perses tués", "plus de", "The total of the Persian infantry killed was more than ten thousand", "suite : « of the cavalry not less than two thousand »"),
    ("A003", "V0513", "Plut. Alex. 16", "pertes_ennemies", "D", "E02", "20000+2500", "fantassins + cavaliers perses tués", "rapporté", "twenty thousand footmen fell, and twenty-five hundred horsemen", "« we are told »"),
    ("A004", "V0514", "Plut. Alex. 16", "pertes_propres", "D", "E02", "34", "morts (dont 9 fantassins)", "rapporté", "thirty-four dead in all, of whom nine were footmen", "d'après Aristobule", "ari"),
    ("A005", "V0761", "Just. 11.6", "pertes_propres", "D", "E02", "9+120", "fantassins + cavaliers tués", "exact", "there fell only nine foot-soldiers, and a hundred and twenty horse", ""),
    ("A006", "V0026", "Arr. Anab. 1.17", "trajet_partiel", "C-seg", "E03->E04", "4", "jours (Sardes → Éphèse)", "exact", "On the fourth day Alexander arrived at Ephesus", ""),
    ("A007", "V0031", "Arr. Anab. 1.20", "pertes_ennemies", "D", "E05", "170", "assiégés tués (sortie)", "environ", "with about 170 others of the enemy", ""),
    ("A008", "V0036", "Arr. Anab. 1.22", "pertes_ennemies", "D", "E05", "1000", "assiégés tués", "environ", "Of the men in the city about one thousand were slain", ""),
    ("A009", "V0042", "Arr. Anab. 1.28", "pertes_intermediaires", "D", "E05->E06 (Sagalassos)", "500", "Pisidiens tués", "environ", "after about 500 of them had been killed", "épisode intermédiaire, hors corpus"),
    ("A010", "V0043", "Arr. Anab. 1.28", "pertes_intermediaires", "D", "E05->E06 (Sagalassos)", "21", "Macédoniens tués (Cléandre et une vingtaine)", "environ", "Cleander, the general of the archers, and about twenty others were slain", "épisode intermédiaire, hors corpus"),
    ("A011", "V0044", "Arr. Anab. 1.29", "trajet_partiel", "C-seg", "E05->E06", "5", "jours (→ Célènes)", "exact", "On the fifth day of his march, he arrived at Celaenae", ""),
    # --- 333 : Tarse, Issos, Damas
    ("A012", "V0048", "Arr. Anab. 2.5", "trajet_partiel", "C-seg", "E06->E07", "1", "jour (Tarse → Anchialos)", "exact", "on the first day arrived at the city of Anchialus", ""),
    ("A013", "V0592", "Curt. 3.6", "sejour", "H1", "E06->E07", "3", "jours (maladie d'Alexandre à Tarse)", "exact", "post diem tertium medicamentum", "arrêt de l'armée ; Arrien (2.4) mentionne la maladie sans durée"),
    ("A014", "V0784", "Just. 11.8", "trajet_partiel", "C-seg", "E06->E07", "500", "stades (une marche forcée, Taurus)", "exact", "five hundred stadia", ""),
    ("A015", "V0596", "Curt. 3.7", "butin", "P", "E06->E07 (Soles)", "200", "talents (amende)", "exact", "ducentis talentis multae nomine exactis", "lieu intermédiaire, hors corpus ; concorde avec Arrien 2.5 (K0024)"),
    ("A016", "V0056", "Arr. Anab. 2.10", "pertes_propres", "D", "E07", "120", "Macédoniens de marque tués", "environ", "about one hundred and twenty other Macedonians of no mean repute", "périmètre : hommes de marque seulement"),
    ("A017", "V0057", "Arr. Anab. 2.11", "pertes_ennemies", "D", "E07", "100000", "Perses tués (dont plus de 10 000 cavaliers)", "environ", "besides about 100,000 of the private soldiers", ""),
    ("A018", "V0409", "Diod. XVII.36", "pertes_ennemies", "D", "E07", "100000+10000", "fantassins + cavaliers perses tués", "plus de", "there died on the Persian side more than one hundred thousand infantry", ""),
    ("A019", "V0410", "Diod. XVII.36", "pertes_propres", "D", "E07", "300+150", "fantassins + cavaliers macédoniens", "exact", "the casualties were three hundred infantry and one hundred and fifty cavalry", ""),
    ("A020", "V0519", "Plut. Alex. 20", "pertes_ennemies", "D", "E07", "110000", "ennemis tués", "plus de", "destroyed more than a hundred and ten thousand of his enemies", ""),
    ("A021", "V0599", "Curt. 3.11.27", "pertes_ennemies", "D", "E07", "100000+10000", "fantassins + cavaliers perses tués", "exact", "caesa sunt Persarum peditum C milia, decem equitum", ""),
    ("A022", "V0600", "Curt. 3.11.27", "pertes_propres", "D", "E07", "302+150", "fantassins disparus + cavaliers tués (et 4 500 blessés)", "exact", "ex peditibus CCC omnino et duo desiderati sunt, equitum centum quinquaginta interfecti", "et « ad quattuor milia quingenti saucii »"),
    ("A023", "V0786", "Just. 11.9", "pertes_ennemies", "D", "E07", "61000+10000", "fantassins + cavaliers perses tués (40 000 prisonniers)", "exact", "sixty-one thousand infantry and ten thousand horse", ""),
    ("A024", "V0787", "Just. 11.9", "pertes_propres", "D", "E07", "130+150", "fantassins + cavaliers tués", "exact", "a hundred and thirty foot and a hundred and fifty horse", ""),
    ("A025", "V0603", "Curt. 3.13.16", "butin", "P", "E07 (Damas)", "2600", "talents monnayés (et 500 livres d'argent travaillé)", "exact", "talentum II milia et sescenta", "trésor de Damas saisi par Parménion : périmètre différent du camp (Arrien 2.11)"),
    ("A026", "V0602", "Curt. 3.13", "expedition_annexe", "U", "E07 (Damas)", "4", "jours (colonne de Parménion)", "exact", "quarto die ad urbem pervenit", "colonne détachée : armée divisée"),
    # --- 332 : Tyr, Gaza, Égypte
    ("A027", "V0067", "Arr. Anab. 2.24", "pertes_ennemies", "D", "E08", "8000", "Tyriens tués", "environ", "About 8,000 of the Tyrians were killed", ""),
    ("A028", "V0069", "Arr. Anab. 2.24", "pertes_propres", "D", "E08", "400", "Macédoniens tués (tout le siège)", "environ", "In the whole siege about 400 Macedonians were slain", ""),
    ("A029", "V0609", "Curt. 4.4", "duree_evenement", "D", "E08", "7", "mois (prise au septième mois)", "exact", "Tyros septimo mense, quam oppugnari coepta", ""),
    ("A030", "V0613", "Curt. 4.6", "pertes_ennemies", "D", "E09", "10000", "Perses et Arabes tués", "environ", "Cecidere Persarum Arabumque circa X milia", "« nec Macedonibus incruenta victoria fuit »"),
    ("A031", "V0612", "Curt. 4.6", "blessure_roi", "D", "E09", "2", "blessures d'Alexandre pendant le siège", "exact", "duo in obsidione urbis eius vulnera acceperat", ""),
    ("A032", "V0075", "Arr. Anab. 3.1", "trajet_partiel", "C-seg", "E09->E10", "7", "jours (Gaza → Péluse)", "exact", "on the seventh day he arrived at Pelusium", ""),
    ("A033", "V0614", "Curt. 4.7", "trajet_partiel", "C-seg", "E09->E10", "7", "jours (Gaza → Égypte)", "exact", "septimo die, postquam a Gaza copias moverat", ""),
    ("A034", "V0615", "Curt. 4.7", "butin", "P", "E10", "800", "talents remis par Mazakès", "exact", "octingenta talenta Alexandro", ""),
    ("A035", "V0420", "Diod. XVII.49", "trajet_partiel", "C-seg", "E10->E11", "4", "jours de désert (vers Ammon)", "exact", "marched for four days and came out of the desert", ""),
    # --- 331 : Gaugamèles, Arbèles, Babylone, Suse
    ("A036", "V0430", "Diod. XVII.61", "pertes_ennemies", "D", "E12", "90000", "Perses tués", "plus de", "more than ninety thousand", ""),
    ("A037", "V0431", "Diod. XVII.61", "pertes_propres", "D", "E12", "500", "Macédoniens tués (très nombreux blessés)", "environ", "About five hundred of the Macedonians were killed", ""),
    ("A038", "V0629", "Curt. 4.16.26", "pertes_ennemies", "D", "E12", "40000", "Perses tués (comptés par les vainqueurs)", "exact", "milia XL", ""),
    ("A039", "V0629", "Curt. 4.16.26", "pertes_propres", "D", "E12", "300", "Macédoniens disparus", "moins de", "Macedonum minus quam CCC desiderati sunt", ""),
    ("A040", "V0790", "Just. 11.12", "forces_adverses", "D", "E12", "400000+100000", "fantassins + cavaliers de Darius", "exact", "four hundred thousand infantry and a hundred thousand cavalry", ""),
    ("A041", "V0434", "Diod. XVII.64", "butin", "P", "E12 (Arbèles)", "3000", "talents d'argent", "exact", "three thousand talents of silver", ""),
    ("A042", "V0630", "Curt. 5.1", "butin", "P", "E12 (Arbèles)", "4000", "talents", "exact", "IIII milia talentum fuere", ""),
    ("A043", "V0793", "Just. 11.14", "sejour", "H1", "E13", "34", "jours de repos (Babylone)", "exact", "allowing them to recruit their strength for thirty-four days", ""),
    ("A044", "V0438", "Diod. XVII.65", "trajet_partiel", "C-seg", "E13->E14", "6", "jours (→ Sittacène)", "exact", "on the sixth day crossed over into the province of Sittacenê", ""),
    ("A045", "V0439", "Diod. XVII.66", "butin", "P", "E14", "40000+9000", "talents (lingots d'or et d'argent + dariques d'or)", "plus de", "more than forty thousand talents of gold and silver bullion", "suite : « nine thousand talents of minted gold in the form of darics »"),
    ("A046", "V0538", "Plut. Alex. 36", "butin", "P", "E14", "40000", "talents monnayés", "exact", "forty thousand talents of coined money", ""),
    ("A047", "V0637", "Curt. 5.2", "butin", "P", "E14", "50000", "talents d'argent non monnayé", "exact", "L milia talentum argenti non signati", ""),
    ("A048", "V0794", "Just. 11.14", "butin", "P", "E14", "40000", "talents", "exact", "forty thousand talents in the city of Susa", ""),
    # --- 330 : Portes persiques, Persépolis, Ecbatane
    ("A049", "V0443", "Diod. XVII.68", "trajet_partiel", "C-seg", "E14->E15", "5", "jours (→ roches susiennes)", "exact", "on the fifth day", ""),
    ("A050", "V0445", "Diod. XVII.68", "alternative_documentee", "G", "E15", "300", "stades de recul pour chercher une autre route", "exact", "Withdrawing from the pass for a distance of three hundred furlongs", "« sought to learn whether there was any other route through the hills » ; coût de l'option RETENUE (recherche d'un autre chemin), pas de l'option rejetée ; contournement « at the cost of several days' travel » (non chiffré)"),
    ("A051", "V0448", "Diod. XVII.71", "butin", "P", "E16", "120000", "talents (or estimé en argent)", "exact", "one hundred and twenty thousand talents", ""),
    ("A052", "V0645", "Curt. 5.6", "butin", "P", "E16", "120000", "talents", "exact", "C et XX milia talentum", "le mot « milia » est restitué par l'éditeur (italique dans l'édition) : sans lui, le texte transmis dit « C et XX talentum » ; la concordance avec Diodore (X12) ne confirme donc pas la valeur de façon indépendante"),
    ("A053", "V0646", "Curt. 5.6", "butin", "P", "E16 (Pasargades)", "6000", "talents", "exact", "sex milia talentum", ""),
    ("A054", "V0540", "Plut. Alex. 37", "sejour", "H1", "E16", "4", "mois (repos d'hiver)", "exact", "he spent four months in that place", ""),
    ("A055", "V0649", "Curt. 5.7", "alternative_documentee", "G", "E15", "30", "talents au guide lycien du chemin de Perside", "exact", "XXX talenta dono dedit", "récompense du guide de la route de contournement"),
    ("A056", "V0097", "Arr. Anab. 3.19", "butin", "P", "E17", "7000", "talents emportés par Darius", "exact", "taking with him 7,000 talents of money", ""),
    ("A057", "V?", "Just. 12.1", "butin", "P", "E17", "190000", "talents réunis à Ecbatane", "exact", "a hundred and ninety thousand talents", ""),
    # --- 330–327 : poursuite de Darius, Asie centrale, rocher sogdien
    ("A058", "V0122", "Arr. Anab. 4.3", "pertes_intermediaires", "D", "E17->E18 (Cyropolis)", "8000", "ennemis tués", "environ", "about 8,000 of the enemy were killed", "épisode intermédiaire"),
    ("A059", "V0128", "Arr. Anab. 4.6", "pertes_intermediaires", "D", "E17->E18 (Polytimète)", "340", "survivants macédoniens (40 cavaliers et 300 fantassins)", "pas plus de", "not more than forty horsemen and 300 foot preserved their lives", "désastre du détachement macédonien"),
    ("A060", "V0136", "Arr. Anab. 4.16", "pertes_intermediaires", "D", "E17->E18", "7+60", "Compagnons + cavaliers mercenaires tués", "exact", "they lost seven of the Companions and sixty of the mercenary cavalry", ""),
    ("A061", "V0138", "Arr. Anab. 4.17", "pertes_intermediaires", "D", "E17->E18", "25+12", "cavaliers + fantassins de Coenus tués", "exact", "Coenus lost 25 horsemen and twelve foot-soldiers", ""),
    ("A062", "V0141", "Arr. Anab. 4.19", "pertes_propres", "D", "E18", "30", "grimpeurs morts sur 300", "exact", "Thirty of them perished in the ascent", ""),
    ("A063", "V0139", "Arr. Anab. 4.18", "prime", "P", "E18", "12", "talents au premier grimpeur", "exact", "a reward of twelve talents", ""),
    ("A064", "V0700", "Curt. 7.11", "prime", "P", "E18", "10", "talents au premier grimpeur", "exact", "talenta X", ""),
    # --- 327–326 : Paropamisades, Aornos, Hydaspe, Hyphase
    ("A065", "V0148", "Arr. Anab. 4.22", "expedition_annexe", "U", "E18->E19 (Peucélaotis)", "30", "jours de siège (colonne d'Héphestion)", "exact", "after a siege of thirty days", "colonne détachée sur une autre route vers l'Indus"),
    ("A066", "V0151", "Arr. Anab. 4.24", "trajet_partiel", "C-seg", "E18->E19", "2", "jours", "exact", "he arrived at the city on the second day", ""),
    ("A067", "V0156", "Arr. Anab. 4.27", "pertes_intermediaires", "D", "E18->E19 (Massaga)", "25", "Macédoniens tués (tout le siège)", "exact", "In the whole siege five-and-twenty of Alexander", ""),
    ("A068", "V0704", "Curt. 8.4", "sejour", "H1", "E18->E19", "3", "mois (départ des quartiers d'hiver au 3e mois)", "exact", "tertio mense ex hibernis movit exercitum", ""),
    ("A069", "V0718", "Curt. 8.11", "alternative_documentee", "G", "E19", "80", "talents promis au guide de l'accès au rocher", "exact", "LXXX talenta constituit daturum Alexander", ""),
    ("A070", "V0173", "Arr. Anab. 5.18", "pertes_propres", "D", "E20", "80+10+20+200", "fantassins + archers montés + Compagnons + autres cavaliers", "environ", "about 80 of the 6,000 foot-soldiers who were engaged in the first attack, were killed", "suite : « about 20 of the Companion cavalry, and about 200 of the other horsemen »"),
    ("A071", "V0473", "Diod. XVII.89", "pertes_ennemies", "D", "E20", "12000", "Indiens tués", "plus de", "there fell in the battle more than twelve thousand", ""),
    ("A072", "V0474", "Diod. XVII.89", "pertes_propres", "D", "E20", "280+700", "cavaliers + fantassins macédoniens", "plus de", "two hundred and eighty cavalry and more than seven hundred infantry", ""),
    ("A073", "V0180", "Arr. Anab. 5.22", "trajet_partiel", "C-seg", "E20->E21", "2", "jours (Hydraote → Pimprama)", "exact", "on the second day after starting from the river Hydraotes", ""),
    ("A074", "V0185", "Arr. Anab. 5.24", "pertes_intermediaires", "D", "E20->E21 (Sangala)", "100", "Macédoniens tués (et plus de 1 200 blessés)", "moins de", "a little less than 100 of Alexander", ""),
    ("A075", "V0477", "Diod. XVII.93", "cout_alternative", "C-alt", "E21 (au-delà de l'Hyphase)", "12", "jours de désert, puis le Gange (32 stades de large)", "rapporté", "there was a desert to traverse for twelve days", "information transmise à Alexandre par Phégée"),
    ("A076", "V0730", "Curt. 9.2", "cout_alternative", "C-alt", "E21 (au-delà de l'Hyphase)", "12", "jours de désert au-delà du fleuve", "rapporté", "XII dierum ultra flumen per vastas solitudines iter", "information transmise par Phégée"),
    ("A077", "V0731", "Curt. 9.2", "difficulte_alternative", "C-alt;D", "E21 (au-delà de l'Hyphase)", "20000+200000", "cavaliers + fantassins annoncés (Gandarides, Prasiens)", "rapporté", "XX milibus equitum ducentisque peditum", ""),
    ("A078", "V0556", "Plut. Alex. 62", "difficulte_alternative", "C-alt;D", "E21 (au-delà de l'Hyphase)", "80000+200000", "cavaliers + fantassins annoncés", "rapporté", "for they were told that the kings of the Ganderites and Praesii were awaiting them with eighty thousand horsemen", "et 8 000 chars, 6 000 éléphants ; Gange large de 32 stades"),
    ("A079", "V0736", "Curt. 9.3", "vitesse", "C-unit", "E21->E22", "40", "stades par jour (descente du fleuve)", "environ", "quadraginta ferme stadia singulis diebus procedens", ""),
    ("A080", "V0196", "Arr. Anab. 6.4", "trajet_partiel", "C-seg", "E21->E22", "5", "jours (→ confluent Hydaspe–Acésinès)", "exact", "on the fifth day reached the junction of the Hydaspes and Acesines", ""),
    ("A081", "V0207", "Arr. Anab. 6.7", "pertes_ennemies", "D", "E22", "5000", "Malles tués", "environ", "About 5,000 in all were killed", ""),
    ("A082", "V0737", "Curt. 9.4", "trajet_partiel", "C-seg", "E21->E22", "250", "stades", "exact", "CC et L stadia excessit", ""),
    # --- 325–323 : Indus, Gédrosie, Carmanie, Opis, Babylone
    ("A083", "V0563", "Plut. Alex. 66", "trajet_partiel", "C-seg", "E22->E23", "7", "mois (descente des fleuves jusqu'à la mer)", "exact", "His descent of the rivers to the sea consumed seven months", ""),
    ("A084", "V0745", "Curt. 9.8", "pertes_intermediaires", "D", "E22->E23", "80000", "Indiens tués (selon Clitarque)", "rapporté", "LXXX milia Indorum in ea regione caesa Clitarchus est auctor", "Quinte-Curce nomme sa source"),
    ("A085", "V0483", "Diod. XVII.102", "pertes_intermediaires", "D", "E22->E23", "80000", "indigènes tués", "plus de", "killed more than eighty thousand of the natives", ""),
    ("A086", "V0564", "Plut. Alex. 66", "pertes_propres", "D", "E23", "0.25", "part au plus de la force combattante ramenée d'Inde", "moins de", "not even the fourth part of his fighting force was brought back from India", "ordre de grandeur rapporté, sans décompte"),
    ("A087", "V0485", "Diod. XVII.106", "trajet_partiel", "C-seg", "E23->E24", "7", "jours (procession en Carmanie)", "exact", "for seven days proceeded with his troops in festive dress", ""),
    ("A088", "V0566", "Plut. Alex. 67", "trajet_partiel", "C-seg", "E23->E24", "7", "jours (traversée de la Carmanie)", "exact", "marched for seven days through Carmania", ""),
    ("A089", "V0754", "Curt. 9.10", "trajet_partiel", "C-seg", "E23->E24", "7", "jours (cortège de Carmanie)", "exact", "per dies VII bacchabundum agmen incessit", "Arrien (6.28) juge ce récit peu crédible"),
    ("A090", "V0489", "Diod. XVII.110", "trajet_partiel", "C-seg", "E24->E25", "4", "jours (Sittacène → Sambana)", "exact", "for four days he marched through Sittacenê", ""),
    ("A091", "V0490", "Diod. XVII.110", "sejour", "H1", "E24->E25", "7", "jours (Sambana)", "exact", "There he remained seven days", ""),
    ("A092", "V0491", "Diod. XVII.110", "sejour", "H1", "E24->E25", "30", "jours, puis 7 jours jusqu'à Ecbatane", "exact", "After a stay of thirty days", ""),
    # A093 (Curt. 10.4, « quadriduo per Sittacenen … Sambana ») retiré : supplément de Freinsheim (erratum N-15)
    ("A094", "V0496", "Diod. XVII.112", "alternative_documentee", "G", "E25", "200", "stades : camp à l'écart de Babylone (route modifiée)", "exact", "altered his own route so as to avoid the city", "après l'avertissement des Chaldéens"),
    # --- Strabon et Pline (lecture directe des passages)
    ("A095", "strabon:15C", "Strab. 15.3.9", "butin", "P", "E14;E16", "40000", "talents (Suse et Perside ; « certains disent 50 000 »)", "fourchette", "the value of those in Susa and Persis alone was reckoned at forty thousand talents, though some say fifty", "", "str"),
    ("A096", "strabon:15C", "Strab. 15.3.9", "butin", "P", "E17", "180000", "talents réunis à Ecbatane", "rapporté", "brought together at Ecbatana and that they were valued at one hundred and eighty thousand talents", "« others have reported »", "str"),
    ("A097", "strabon:15C", "Strab. 15.3.9", "butin", "P", "E17", "8000", "talents emportés avec Darius", "exact", "eight thousand talents in value", "", "str"),
    ("A098", "strabon:15C", "Strab. 15.3.1", "distance_geographique", "C-seg;C-unit", "E14->E15;E15->E16", "4200", "stades (Suse → Persépolis, largeur de la Perside)", "exact", "from Susa to Persepolis, is four thousand two hundred stadia", "distance géographique, pas l'itinéraire suivi (route des chariots ou Portes persiques)", "str"),
    ("A099", "strabon:15B", "Strab. 15.2.4", "trajet_partiel", "C-seg", "E23", "500", "stades au plus de la mer (route de Gédrosie)", "au plus", "He kept away from the sea no more than five hundred stadia at most", "", "str"),
    ("A100", "strabon:15B", "Strab. 15.2.6", "vitesse", "C-unit;D", "E23", "200-300 (parfois 600)", "stades par étape, surtout de nuit", "fourchette", "long marches of two hundred or three hundred stadia, and sometimes even six hundred", "", "str"),
    ("A101", "strabon:15B", "Strab. 15.2.6", "trajet_partiel", "C-seg", "E23", "7", "jours le long du rivage", "exact", "kept close to shore for seven days", "", "str"),
    ("A102", "strabon:15B", "Strab. 15.2.10", "vitesse", "C-unit;C-seg", "E17->E18 (Drangiane → Ecbatane)", "11 au lieu de 30–40", "jours (messagers à dromadaire)", "fourchette", "completed in eleven days a journey of thirty days, or even forty", "vitesse d'un message, pas de l'armée", "str"),
    ("A103", "strabon:15A1", "Strab. 15.1.17", "trajet_partiel", "C-seg", "E22->E23", "10", "mois (de l'Hydaspe à la Patalène)", "exact", "the voyage down to the seacoast therefore took ten months", "d'après Aristobule", "ari"),
    ("A104", "strabon:11H", "Strab. 11.8.9", "distance_geographique", "C-seg;C-unit", "E17->E18", "1960;4530;1600 (1500);4120;2000;1000", "stades : Portes Caspiennes → Hécatompylos → Alexandrie d'Arie → Prophthasia → Arachotoi → Ortospana → Inde", "fourchette", "To Hecatompylus, they say one thousand nine hundred and sixty stadia", "itinéraire d'Ératosthène ; 15 300 stades au total", "bem"),
    ("A105", "pline:17", "Plin. NH 6.44", "distance_geographique", "C-seg;C-unit", "E17->E18", "133", "milles (Portes Caspiennes → Hécatompylos)", "exact", "is distant from the Caspian Gates one hundred and thirty-three miles", ""),
    ("A106", "pline:17", "Plin. NH 6.45", "distance_geographique", "C-seg;C-alt", "E17->E18", "15680;3700;5000", "stades : Portes Caspiennes → frontière de l'Inde ; → Bactres ; Bactres → Iaxarte", "exact", "fifteen thousand six hundred and eighty", "« itineraries of Alexander » ; itinéraire Portes Caspiennes → Bactres : rattachement à une route non suivie incertain"),
    ("A107", "pline:21", "Plin. NH 6.61", "distance_geographique", "C-seg;C-unit", "E17->E18;E18->E19", "575;199;565;175;50;237", "milles : Hécatompylos → Alexandrie d'Arie → Prophthasia → Arachosie → Ortospanum → Alexandrie du Caucase → Peucolaïtis", "exact", "the distance is five hundred and seventy-five miles", "mesures des bématistes Diognète et Baeton ; « dans certaines copies les nombres diffèrent »"),
    ("A108", "pline:21", "Plin. NH 6.62", "trajet_partiel", "C-seg", "E19->E20", "60;120", "milles (Peucolaïtis → Taxila ; Taxila → Hydaspe)", "exact", "from thence to the famous river Hydaspes", ""),
    ("A109", "pline:21", "Plin. NH 6.62", "segment_complet", "C-seg", "E20->E21", "290", "milles et 390 pas (Hydaspe → Hyphase)", "exact", "two hundred and ninety miles, and three hundred and ninety paces", "« les dépêches écrites sur ordre du roi concordent »"),
    ("A110", "pline:21", "Plin. NH 6.60", "vitesse", "C-unit;C-seg", "E22->E23", "600", "stades par jour au moins ; plus de cinq mois jusqu'à l'embouchure de l'Indus", "au moins", "on no one day did Alexander the Great sail less than six hundred stadia", ""),
    # --- segments sans épisode propre dans certaines sources (lus le même jour)
    ("A112", "V?", "Plut. Alex. 42", "trajet_partiel", "C-seg;C-unit", "E17->E18", "3300", "stades en 11 jours (poursuite de Darius)", "exact", "in eleven days he rode thirty-three hundred furlongs", "« most of his horsemen gave out, and chiefly for lack of water »"),
    ("A113", "V?", "Diod. XVII.80", "butin", "P", "E17", "180000", "talents gardés à Ecbatane", "exact", "the royal treasures in Ecbatana, amounting to one hundred and eighty thousand talents", ""),
    ("A114", "V?", "Diod. XVII.75", "trajet_partiel", "C-seg", "E17->E18 (Hyrcanie)", "150", "stades", "exact", "advancing one hundred and fifty furlongs, he encamped near a huge rock", ""),
    ("A115", "V?", "Curt. 6.4", "trajet_partiel", "C-seg", "E17->E18 (Hyrcanie)", "150", "stades", "exact", "CL stadia emensus", ""),
    ("A116", "V?", "Curt. 7.3", "sejour", "H1", "E17->E18 (Évergètes)", "60", "jours", "exact", "LX diebus gentem Euergetarum ordinavit", ""),
    ("A117", "V?", "Curt. 7.5", "trajet_partiel", "C-seg;D", "E17->E18 (vers l'Oxus)", "400", "stades sans eau", "exact", "Per CCCC stadia ne modicus quidem humor existit", ""),
    ("A118", "V?", "Curt. 7.6", "trajet_partiel", "C-seg", "E17->E18 (→ Maracanda)", "4", "jours", "exact", "quarto die ad urbem Maracanda perventum est", ""),
    ("A119", "V?", "Curt. 7.9", "pertes_intermediaires", "D", "E17->E18 (Iaxarte)", "60+100", "cavaliers + fantassins macédoniens tués (1 000 blessés)", "environ", "Ceciderunt autem Macedonum equites LX , pedites C fere, mille saucii fuerunt", ""),
    ("A120", "V?", "Curt. 7.10", "trajet_partiel", "C-seg", "E17->E18 (→ Oxus)", "4", "jours", "exact", "quarto die ad flumen Oxum perventum est", ""),
    ("A121", "V?", "Curt. 4.9", "trajet_partiel", "C-seg", "E11->E12", "80", "stades", "environ", "octoginta fere stadia progressus", ""),
    # --- géographie historique (lecture directe, 2026-12-12) : indicateurs INDIRECTS, autres voyages et autres dates
    ("A122", "herodote:52", "Hdt. 5.52", "route_documentee", "G;C-alt", "E03->E14 (Route royale, Sardes → Suse)", "20/94,5 ; 28/104 ; 3/15,5 ; 15/56,5 ; 34/137 ; 11/42,5", "relais / parasanges par région (Lydie-Phrygie ; Cappadoce ; Cilicie ; Arménie ; Matiène ; Cissie)", "exact", "Its course through Lydia and Phrygia is of the length of twenty stages, and ninety-four and a half parasangs", "route décrite au Ve siècle, non suivie telle quelle par l'armée ; les six étapes régionales sont vérifiées une à une et leurs sommes (111 relais, 450 parasanges) concordent avec le total de 5.53", "her"),
    ("A123", "herodote:53", "Hdt. 5.53", "route_documentee", "G;C-alt;C-unit", "E03->E14 (Route royale, Sardes → Suse)", "450 parasanges = 13500", "stades (parasange de 30 stades)", "exact", "there are thirteen thousand and five hundred furlongs, the number of parasangs being four hundred and fifty", "conversion déclarée par l'auteur : « the parasang is of thirty furlongs' length, which assuredly it is »", "her"),
    ("A124", "herodote:53", "Hdt. 5.53", "vitesse", "C-unit", "E03->E14 (Route royale, Sardes → Suse)", "150", "stades par jour (convention de l'auteur : 90 jours)", "hypothèse de l'auteur", "If each day's journey is one hundred and fifty furlongs, then the sum of days spent is ninety", "vitesse POSÉE par hypothèse (« if »), pas observée", "her"),
    ("A125", "herodote:54", "Hdt. 5.54", "distance_geographique", "C-seg;C-unit", "E03->E04 (Éphèse ↔ Sardes)", "540", "stades (Éphèse → Sardes)", "exact", "for there are five hundred and forty furlongs from Ephesus to Sardis", "même portion qu'Arr. 1.17 (Éphèse atteinte le 4e jour depuis Sardes, A006) si la route est la même : hypothèse ; la traduction écrit ensuite « fourteen thousand and forty stages » pour un total qui est en stades (13 500 + 540)", "her"),
    ("A126", "xenophon:2", "Xen. Anab. 1.2.23", "route_documentee", "C-seg", "E06->E07 (Portes de Cilicie → Tarse)", "4 / 25", "étapes / parasanges (armée de Cyrus, 401)", "exact", "After descending he marched through this plain four stages, twenty-five parasangs, to Tarsus", "autre armée, 68 ans plus tôt ; même col (Arr. 2.4), tracé de la descente non vérifiable", "xen"),
    ("A127", "xenophon:4", "Xen. Anab. 1.4.1", "route_documentee", "C-seg", "E06->E07 (Tarse → Psaros)", "2 / 10", "étapes / parasanges (armée de Cyrus, 401)", "exact", "Thence he marched two stages, ten parasangs, to the Psarus river", "Alexandre suivit en partie la côte (Anchialos, Soles, Mallos : Arr. 2.5–2.6) : tracé en partie différent", "xen"),
    ("A128", "xenophon:4", "Xen. Anab. 1.4.1", "route_documentee", "C-seg", "E06->E07 (Psaros → Pyrame)", "1 / 5", "étapes / parasanges (armée de Cyrus, 401)", "exact", "From there he marched one stage, five parasangs, to the Pyramus river", "idem", "xen"),
    ("A129", "xenophon:4", "Xen. Anab. 1.4.1", "route_documentee", "C-seg", "E06->E07 (Pyrame → Issos)", "2 / 15", "étapes / parasanges (armée de Cyrus, 401)", "exact", "From there he marched two stages, fifteen parasangs, to Issus", "idem", "xen"),
    ("A130", "xenophon:4", "Xen. Anab. 1.4.4", "route_documentee", "C-seg", "E07->E08 (Issos → Portes de Cilicie et de Syrie)", "1 / 5", "étapes / parasanges (armée de Cyrus, 401)", "exact", "Thence he marched one stage, five parasangs, to the Gates between Cilicia and Syria", "autre armée, 68 ans plus tôt", "xen"),
    ("A131", "xenophon:4", "Xen. Anab. 1.4.6", "route_documentee", "C-seg", "E07->E08 (Portes → Myriandros)", "1 / 5", "étapes / parasanges (armée de Cyrus, 401)", "exact", "Thence Cyrus marched one stage, five parasangs, to Myriandus", "Alexandre campa à Myriandros avant Issos (Arr. 2.6)", "xen"),
    # --- valeur chiffrée de l'option REJETÉE à la décision D03 (offres de Darius) : information économique sur une alternative
    ("A132", "V?", "Arr. Anab. 2.25", "valeur_alternative", "P;G", "E08 (offre reçue pendant le siège de Tyr)", "10000", "talents (rançon proposée par Darius)", "exact", "he would give him ten thousand talents", "et les terres à l'ouest de l'Euphrate ; offre refusée"),
    ("A133", "V?", "Plut. Alex. 29", "valeur_alternative", "P;G", "E11->E12 (offre reçue après l'Égypte)", "10000", "talents (rançon proposée par Darius)", "exact", "begging him to accept ten thousand talents as ransom for the captives", "offre refusée"),
    ("A134", "V?", "Diod. XVII.54", "valeur_alternative", "P;G", "E11->E12 (seconde ambassade)", "30000", "talents d'argent (offre de Darius)", "exact", "thirty thousand talents of silver", "Diodore rappelle une première offre de 20 000 talents (« twenty thousand talents of silver ») ; offre refusée"),
    ("A135", "V?", "Curt. 4.11", "valeur_alternative", "P;G", "E11->E12 (ambassade avant Gaugamèles)", "30000", "talents d'or (offre de Darius)", "exact", "XXX milia talentum auri", "offre refusée"),
    ("A136", "V?", "Just. 11.12", "valeur_alternative", "P;G", "E11->E12 (troisième ambassade)", "30000", "talents (offre de Darius)", "exact", "thirty thousand talents for the other prisoners", "offre refusée"),
    ("A111", "pline:17", "Plin. NH 6.43", "distance_geographique", "C-seg", "E17->E18", "20", "milles (Ecbatane → Portes Caspiennes)", "exact", "twenty miles from the Caspian Gates", "incompatible avec Arrien 3.19–20 (onze jours jusqu'à Rhagae, puis une étape) ; Pline attribue aussi la fondation d'Ecbatane à Séleucos : fiabilité douteuse"),
]

# Doublons d'observations déjà vérifiées (DM2) : ne sont pas recomptés.
DUP = {"V0020": "K0001", "V0021": "K0002", "V0022": "K0002", "V0023": "K0003", "V0024": "K0004", "V0029": "K0009",
       "V0032": "K0011", "V0045": "K0021", "V0050": "K0024", "V0051": "K0023", "V0053": "K0025", "V0058": "K0026",
       "V0087": "K0042", "V0088": "K0043", "V0089": "K0044", "V0090": "K0045", "V0091": "K0046", "V0094": "K0055",
       "V0096": "K0058", "V0103": "K0068", "V0107": "K0070", "V0108": "K0072", "V0110": "K0071", "V0116": "K0076",
       "V0129": "K0083", "V0147": "K0093", "V0171": "K0105", "V0201": "K0115", "V0202": "K0116", "V0208": "K0117",
       "V0213": "K0119", "V0225": "K0127", "V0229": "K0129", "V0417": "X001", "V0418": "X002", "V0421": "X003",
       "V0422": "X003", "V0423": "X005", "V0441": "X006", "V0524": "X018"}

# --------------------------------------------------------------------------------------------- comparaisons (X)
# (groupe, sujet, condition, [(id, valeur numérique, périmètre)]) : les paires sont qualifiées par la règle.
G = [
    ("X01", "Granique : pertes macédoniennes", "D", [("K0002", 115, "tués"), ("A004", 34, "tués"), ("A005", 129, "tués")]),
    ("X02", "Granique : pertes perses", "D", [("K0001", 1000, "cavaliers tués"), ("A002", 12000, "tués (total)"), ("A003", 22500, "tués (total)")]),
    ("X03", "Issos : pertes perses", "D", [("A017", 100000, "tués (total)"), ("A018", 110000, "tués (total)"), ("A020", 110000, "tués (total)"), ("A021", 110000, "tués (total)"), ("A023", 71000, "tués (total)")]),
    ("X04", "Issos : pertes macédoniennes", "D", [("A016", 120, "hommes de marque"), ("A019", 450, "tués (total)"), ("A022", 452, "tués (total)"), ("A024", 280, "tués (total)")]),
    ("X05", "Issos : trésor saisi", "P", [("K0026", 3000, "camp de Darius"), ("A025", 2600, "Damas")]),
    ("X06", "Tyr : durée du siège", "D", [("O01", 7, "mois"), ("O02", 7, "mois"), ("A029", 7, "mois")]),
    ("X07", "Gaza → Égypte : durée de marche", "C-seg", [("A032", 7, "jours"), ("A033", 7, "jours")]),
    ("X08", "Gaugamèles : pertes macédoniennes", "D", [("K0043", 100, "tués"), ("A037", 500, "tués"), ("A039", 300, "tués")]),
    ("X09", "Gaugamèles : pertes perses", "D", [("K0044", 300000, "tués"), ("A036", 90000, "tués"), ("A038", 40000, "tués")]),
    ("X10", "Arbèles : trésor", "P", [("A041", 3000, "talents"), ("A042", 4000, "talents")]),
    ("X11", "Suse : trésor", "P", [("K0046", 50000, "talents (tout)"), ("A045", 49000, "talents (tout)"), ("A046", 40000, "talents monnayés"), ("A047", 50000, "talents (tout)"), ("A048", 40000, "talents (tout)"), ("A095", 40000, "Suse et Perside")]),
    ("X12", "Persépolis : trésor", "P", [("A051", 120000, "talents"), ("A052", 120000, "talents")]),
    ("X13", "Ecbatane : trésors réunis", "P", [("A096", 180000, "talents"), ("A057", 190000, "talents"), ("A113", 180000, "talents")]),
    ("X32", "Hyrcanie : étape", "C-seg", [("A114", 150, "stades"), ("A115", 150, "stades")]),
    ("X33", "Poursuite de Darius : durée", "C-seg", [("K0066", 11, "jours jusqu'à Rhagae"), ("A112", 11, "jours de poursuite")]),
    ("X14", "Trésor emporté par Darius", "P", [("A056", 7000, "talents"), ("A097", 8000, "talents")]),
    ("X15", "Rocher sogdien : prime du premier grimpeur", "P", [("A063", 12, "talents"), ("A064", 10, "talents")]),
    ("X16", "Hydaspe : pertes macédoniennes", "D", [("A070", 310, "tués"), ("A072", 980, "tués")]),
    ("X17", "Hydaspe : pertes indiennes", "D", [("K0105", 23000, "tués"), ("A071", 12000, "tués")]),
    ("X18", "Au-delà de l'Hyphase : désert à traverser", "C-alt", [("A075", 12, "jours"), ("A076", 12, "jours")]),
    ("X19", "Au-delà de l'Hyphase : cavalerie annoncée", "C-alt", [("A077", 20000, "cavaliers"), ("A078", 80000, "cavaliers")]),
    ("X20", "Descente des fleuves jusqu'à la mer", "C-seg", [("A083", 7, "mois depuis le départ"), ("A103", 10, "mois depuis le départ"), ("A110", 5, "mois sur l'Indus seulement")]),
    ("X21", "Pays de Musicanos et Sambos : tués", "D", [("A084", 80000, "tués"), ("A085", 80000, "tués")]),
    ("X22", "Gédrosie : durée de la traversée", "D", [("K0127", 60, "jours"), ("X020", 60, "jours")]),
    ("X23", "Gédrosie : jours le long du rivage", "C-seg", [("K0129", 7, "jours"), ("A101", 7, "jours")]),
    ("X24", "Carmanie : jours de procession", "C-seg", [("A087", 7, "jours"), ("A088", 7, "jours"), ("A089", 7, "jours")]),
    # X25 (Sittacène → Sambana, A090 / A093) retiré : A093 venait du supplément de Freinsheim (erratum N-15)
    ("X26", "Portes Caspiennes → Hécatompylos (stades / milles × 8)", "C-unit", [("A104", 1960, "stades"), ("A105", 1064, "stades")]),
    ("X27", "Hécatompylos → Alexandrie d'Arie (stades / milles × 8)", "C-unit", [("A104", 4530, "stades"), ("A107", 4600, "stades")]),
    ("X28", "Alexandrie d'Arie → Prophthasia (stades / milles × 8)", "C-unit", [("A104", 1600, "stades"), ("A107", 1592, "stades")]),
    ("X29", "Prophthasia → Arachosie (stades / milles × 8)", "C-unit", [("A104", 4120, "stades"), ("A107", 4520, "stades")]),
    ("X30", "Portes Caspiennes → frontière de l'Inde", "C-unit", [("A104", 15300, "stades"), ("A106", 15680, "stades")]),
    ("X31", "Ecbatane → Portes Caspiennes", "C-seg", [("A111", 20, "milles"), ("K0066", 11, "jours jusqu'à Rhagae")]),
    ("X34", "Offres de Darius : rançon proposée (option rejetée, D03)", "P", [("A132", 10000, "offre de 332 (siège de Tyr)"), ("A133", 10000, "offre de 331"), ("A134", 30000, "offre de 331"), ("A135", 30000, "offre de 331"), ("A136", 30000, "offre de 331")]),
]
TOL = 0.10

# --------------------------------------------------------------------------------------------- décisions (G, K, W)
D = [
    # (did, cible, segment de décision, choix, option retenue, sources, décideur, remarque, information chiffrée sur l'option rejetée)
    ("D01", "E07->E08", "E07->E08", "après Issos : poursuivre Darius vers Babylone, ou d'abord la côte (Phénicie, Égypte)", "la côte", "Arr. Anab. 2.17", "Alexandre (discours aux officiers)", "« nor is it a safe course … to pursue Darius »", "aucune"),
    ("D02", "E08", "E08->E09", "lever le siège de Tyr pour marcher sur l'Égypte, ou le poursuivre", "poursuivre le siège", "Diod. XVII.45", "Alexandre", "« His first impulse was to break off the siege and march on to Egypt »", "aucune"),
    ("D03", "E08->E12", "E08->E09", "accepter les offres de Darius (rançon, terres à l'ouest de l'Euphrate) ou les refuser", "refuser", "Arr. Anab. 2.25 ; Plut. Alex. 29 ; Diod. XVII.54 ; Curt. 4.11 ; Just. 11.12", "Alexandre (contre l'avis prêté à Parménion)", "rançon : 10 000 talents (Arrien, offre de 332 ; Plutarque, offre de 331), 30 000 (Diodore, Quinte-Curce, Justin, offre de 331 ; Diodore rappelle une première offre de 20 000)", "valeur (P) : A132–A136"),
    ("D04", "E15", "E15->E16", "forcer les Portes persiques, ou chercher un autre chemin", "chemin de contournement par la montagne (guide)", "Arr. Anab. 3.18 ; Diod. XVII.68 ; Curt. 5.4", "Alexandre", "recul de 300 stades (Diodore) ; contournement possible « at the cost of several days' travel » (Diodore, non chiffré) ; route par la Médie « tutum apertumque » (Quinte-Curce)", "aucune (coût qualitatif seulement)"),
    ("D05", "E17->E18", "E17->E18", "poursuivre Darius par la route principale, ou par un raccourci sans eau", "raccourci (400 stades de nuit)", "Arr. Anab. 3.21", "Alexandre", "« a country which was desert through lack of water »", "aucune"),
    ("D06", "E17->E18", "E17->E18", "marcher vers Bactres, ou revenir sur Artacoana après la révolte de Satibarzane", "Artacoana", "Arr. Anab. 3.25", "Alexandre", "600 stades en deux jours", "indirecte et incertaine : Portes Caspiennes → Bactres, 3 700 stades (Plin. 6.45, A106), depuis un autre point de départ"),
    ("D07", "E21", "E21->E22", "franchir l'Hyphase vers le Gange, ou rebrousser chemin", "rebrousser chemin (refus de l'armée)", "Arr. Anab. 5.27–5.28 ; Diod. XVII.93 ; Curt. 9.2 ; Plut. Alex. 62", "l'armée, contre Alexandre", "coût annoncé de l'alternative : 12 jours de désert, Gange de 32 stades, forces adverses", "coût partiel (C-alt) et difficulté (D) : A075–A078"),
    ("D08", "E23", "E22->E23", "route de Gédrosie, ou route intérieure (Arachosie, Drangiane)", "Gédrosie pour Alexandre ; route intérieure pour Cratère", "Arr. Anab. 6.17 ; 6.24 ; Strab. 15.2.5", "Alexandre", "motifs rapportés par Néarque : surpasser Sémiramis et Cyrus, et ravitailler la flotte", "aucune (la route de Cratère n'est pas chiffrée)"),
    ("D09", "E25", "E24->E25", "entrer dans Babylone malgré l'avertissement des Chaldéens, ou l'éviter", "route modifiée, camp à 200 stades, puis entrée", "Arr. Anab. 7.16 ; Diod. XVII.112", "Alexandre", "la mention parallèle de Quinte-Curce (10.4) appartient au supplément de Freinsheim : retirée (N-15)", "aucune"),
    ("D10", "E24->E25", "E24->E25", "suivre la route principale vers Ecbatane, ou s'en écarter pour visiter la Bagistanè", "détour (« for the purpose of sight-seeing »)", "Diod. XVII.110", "Alexandre", "motif rapporté : la curiosité, sans lien avec la valeur, la difficulté ou le coût (W)", "aucune"),
]
# Motif rapporté par les sources (lecture des extraits de DEV ; « non rapporté » si aucun extrait retenu ne le dit).
MOTIF = {"D01": "sécurité (flotte perse, Tyr, Égypte : « nor is it a safe course »)",
         "D02": "gloire (« disgraceful to leave the Tyrians with all the glory »)",
         "D03": "non rapporté dans les extraits retenus",
         "D04": "militaire (franchir le passage)", "D05": "militaire (rattraper Darius)",
         "D06": "militaire (révolte de Satibarzane)", "D07": "refus de l'armée (discours de Coenus)",
         "D08": "émulation (Sémiramis, Cyrus) et ravitaillement de la flotte",
         "D09": "présage (avertissement des Chaldéens)", "D10": "curiosité (« sight-seeing »)"}
# Extraits vérifiés mécaniquement dans le chapitre cité (source, chapitre, extrait).
DEV = {
    "D01": [("arrien", (2, 17), "nor is it a safe course")],
    "D02": [("diodore", 45, "His first impulse was to break off the siege and march on to Egypt"),
            ("diodore", 45, "it would be disgraceful to leave the Tyrians with all the glory of the operation")],
    "D03": [("arrien", (2, 25), "he would give him ten thousand talents"), ("plutarque", 29, "begging him to accept ten thousand talents as ransom"),
            ("diodore", 54, "thirty thousand talents of silver"), ("diodore", 54, "twenty thousand talents of silver"),
            ("curce", (4, 11), "XXX milia talentum auri"), ("justin", (11, 12), "thirty thousand talents for the other prisoners")],
    "D04": [("arrien", (3, 18), "they could lead him round by another route"), ("diodore", 68, "sought to learn whether there was any other route through the hills"),
            ("diodore", 68, "it was possible to go around them at the cost of several days' travel"), ("curce", (5, 4), "per Mediam iter ostendebant tutum apertumque")],
    "D05": [("arrien", (3, 21), "a country which was desert through lack of water")],
    "D06": [("arrien", (3, 25), "having travelled 600 stades in two days came near Artacoana")],
    "D07": [("arrien", (5, 28), "he had resolved to march back again"), ("diodore", 93, "there was a desert to traverse for twelve days"),
            ("curce", (9, 2), "XII dierum ultra flumen per vastas solitudines iter"), ("plutarque", 62, "eighty thousand horsemen")],
    "D08": [("arrien", (6, 24), "seized with a desire of excelling Cyrus and Semiramis"), ("arrien", (6, 24), "for the purpose of conveying provisions near the fleet"),
            ("strabon:15B", "15.2.5", "conceived an ambition, in view of the prevailing opinion that Semiramis escaped in flight from India")],
    "D09": [("arrien", (7, 16), "do not at any rate enter the city looking towards the west"), ("diodore", 112, "altered his own route so as to avoid the city")],
    "D10": [("diodore", 110, "diverging from the main road"), ("diodore", 110, "for the purpose of sight-seeing he entered the region called Bagistan")],
}

# --------------------------------------------------------------------------------------------- divisions (U)
U = [
    ("U01", "E07 (Damas)", "Parménion part seul vers Damas (4 jours)", "Curt. 3.13"),
    ("U02", "E15", "Parménion par la route des chariots, Alexandre par la montagne", "Arr. Anab. 3.18"),
    ("U03", "E18->E19", "Héphestion et Perdiccas par une autre route vers l'Indus (siège de Peucélaotis, 30 jours)", "Arr. Anab. 4.22"),
    ("U04", "E21->E22", "armée en trois corps, Héphestion cinq jours en avance", "Arr. Anab. 6.5"),
    ("U05", "E22->E23", "Léonnatos à travers l'île de Patala, flotte sur le fleuve", "Arr. Anab. 6.18"),
    ("U06", "E23", "Cratère par l'Arachosie et la Drangiane, Néarque par mer, Alexandre par la Gédrosie", "Arr. Anab. 6.17 ; Strab. 15.2.4"),
    ("U07", "E21", "décision imposée par l'armée (refus de franchir l'Hyphase)", "Arr. Anab. 5.27–5.28"),
    ("U08", "E24", "mutinerie d'Opis : l'armée conteste la décision royale", "Arr. Anab. 7.8–7.11"),
]
UEV = {
    "U01": [("curce", (3, 13), "quarto die ad urbem pervenit")],
    "U02": [("arrien", (3, 18), "to march into Persis along the carriage road leading into that country")],
    "U03": [("arrien", (4, 22), "sent Hephaestion and Perdiccas away into the land of Peucelaotis")],
    "U04": [("arrien", (6, 5), "He divided the rest of his army into three parts, and ordered Hephaestion to go five days in advance")],
    "U05": [("arrien", (6, 18), "sent him to march through the island of Patala")],
    "U06": [("arrien", (6, 17), "by the route through the lands of the Arachotians and Zarangians"),
            ("strabon:15B", "15.2.4", "The second division he sent forward through the interior under the command of Craterus")],
    "U07": [("arrien", (5, 27), "Coenus, son of Polemocrates, plucked up courage and spoke as follows"), ("arrien", (5, 28), "he had resolved to march back again")],
    "U08": [("arrien", (7, 8), "urged him to dismiss all of them from his army")],
}


PAGES = {"strabon:15C": "strabo_15C_jones_thayer.html", "strabon:15B": "strabo_15B_jones_thayer.html",
         "strabon:15A1": "strabo_15A1_jones_thayer.html", "strabon:11H": "strabo_11H_jones_thayer.html",
         "pline:17": "pliny_nh_6_17_bostock_riley_perseus.html", "pline:21": "pliny_nh_6_21_bostock_riley_perseus.html",
         "herodote:52": "herodotus_5_52_godley_perseus.html", "herodote:53": "herodotus_5_53_godley_perseus.html",
         "herodote:54": "herodotus_5_54_godley_perseus.html", "xenophon:2": "xenophon_anabasis_1_2_brownson_perseus.html",
         "xenophon:4": "xenophon_anabasis_1_4_brownson_perseus.html"}
DIRECT = ("strabon", "pline", "herodote", "xenophon")         # passages lus directement dans la page brute

# Étapes régionales de la Route royale (Hdt. 5.52), vérifiées une à une en plus du repère de A122 :
# (extrait, relais, parasanges). Leurs sommes doivent redonner le total de Hdt. 5.53 (111 relais, 450 parasanges).
ROUTE_ROYALE = [
    ("Its course through Lydia and Phrygia is of the length of twenty stages, and ninety-four and a half parasangs", 20, 94.5),
    ("the road in that land as far as the borders of Cilicia is of twenty-eight stages and one hundred and four parasangs", 28, 104),
    ("a journey through Cilica of three stages and fifteen and a half parasangs", 3, 15.5),
    ("In Armenia there are fifteen resting-stages and fifty-six and a half parasangs", 15, 56.5),
    ("in which there are thirty-four stages and one hundred and thirty-seven parasangs", 34, 137),
    ("where there are eleven stages and forty-two and a half parasangs", 11, 42.5),
]


def raw_text(kind: str) -> str:
    """Texte brut converti (Strabon, Pline, Hérodote, Xénophon) pour vérifier les extraits lus directement."""
    t = (RAW / PAGES[kind]).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def norm(s: str) -> str:
    return re.sub(r"[\s⁠º]+", " ", str(s)).replace("’", "'").strip().lower()


def chapter_texts() -> dict:
    """Chapitres de chaque œuvre (mêmes chargeurs que le repérage ; Quinte-Curce sans les passages non antiques)."""
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "tools"))
    from src.preprocessing.pipeline import arrian_chapters, diodorus_chapters
    import extract_event_candidates as xc
    return {"arrien": arrian_chapters(), "diodore": diodorus_chapters(), "plutarque": xc.plutarch_chapters(),
            "curce": xc.curtius_chapters(), "justin": xc.justin_chapters()}


def cite(src: str, key) -> str:
    """Citation normalisée d'un chapitre (même forme que les observations)."""
    if src.startswith("strabon"):
        return f"Strab. {key}"
    return {"arrien": "Arr. Anab. {}.{}", "curce": "Curt. {}.{}", "justin": "Just. {}.{}"}.get(src, "").format(*key) \
        if isinstance(key, tuple) else {"diodore": f"Diod. XVII.{key}", "plutarque": f"Plut. Alex. {key}"}[src]


SOURCE_ID = {"arrien": "arrian_gutenberg", "diodore": "diodorus_thayer", "plutarque": "plutarch_perseus",
             "curce": "curtius_thayer", "justin": "justin_tertullian", "strabon": "strabo_thayer"}
EVIDENCE: list[dict] = []          # une ligne par extrait de preuve (décisions et divisions), pour Neo4j


def check_evidence(items, texts, owner: str = "") -> tuple[str, int, list[str]]:
    """Vérifie chaque extrait dans le chapitre cité ; renvoie (preuves lisibles, nombre vérifié, erreurs)."""
    shown, ok, errs = [], 0, []
    for src, key, ex in items:
        t = raw_text(src) if src.startswith(DIRECT) else texts[src].get(key, "")
        where = cite(src, key)
        good = norm(ex) in norm(t)
        ok += good
        if not good:
            errs.append(f"{where} : « {ex} »")
        shown.append(f"{where} : « {ex} »")
        EVIDENCE.append(dict(id=owner, source_id=SOURCE_ID[src.split(":")[0]], citation=where, extrait=ex,
                             verifie=bool(good)))
    return " | ".join(shown), ok, errs


def curtius_marked() -> dict[int, str]:
    """Texte principal de Quinte-Curce où les mots restitués par un éditeur (italiques courtes) sont balisés ⟨…⟩ ;
    les longs passages non antiques sont retirés (même règle que le repérage)."""
    out = {}
    for f in sorted(RAW.glob("curtius_latin_book*_thayer.html")):
        b = int(re.search(r"book(\d+)", f.name).group(1))
        t = re.split(r"Vogel(?:'|&#8217;|’)s Apparatus", f.read_text(encoding="utf-8", errors="replace"))[0]
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r'(?is)onMouseOver="[^"]*"|onMouseOut="[^"]*"', " ", t)
        t = re.sub(r'(?is)<SPAN CLASS="pagenum">.*?</SPAN>|<A CLASS="sec"[^>]*>\d+</A>', " ", t)
        t = re.sub(r"(?s)<I>(.*?)</I>", lambda m: " " if len(re.sub(r"<[^>]+>", "", m.group(1))) >= 40
                   else "⟨" + m.group(1) + "⟩", t)
        out[b] = norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return out


def restitution(rep: str, book_text: str) -> str:
    pat = "[⟨⟩ ]*".join(re.escape(c) for c in norm(rep).replace(" ", ""))
    m = re.search(pat, book_text)
    if not m:
        return "non localisé"
    return "oui" if ("⟨" in m.group(0) or "⟩" in m.group(0)) else "non"


def main() -> int:
    cands = pd.read_csv(INTERIM / "event_candidates_v2.csv")
    cand_text = {r.cid: norm(str(r.contexte)) for r in cands.itertuples()}
    rows, errors = [], []
    SRC = {"Arr.": "arrien", "Diod.": "diodore", "Plut.": "plutarque", "Curt.": "curce", "Just.": "justin"}
    curt = curtius_marked()
    for o in O:
        oid, cid, cit, portee, cond, cible, val, unite, qual, rep, rem = o[:11]
        trad_key = o[11] if len(o) > 11 else None
        restit = ""
        if cid.startswith(DIRECT):
            src = cid.split(":")[0]
            ok = norm(rep) in norm(raw_text(cid))
        else:
            # le candidat est retrouvé par sa source, son chapitre et l'extrait (l'identifiant n'est qu'indicatif)
            src = SRC[cit.split()[0]]
            chap = ".".join(cit.split()[-1].split(".")[:2]) if src == "curce" else None
            want = (f"Curt. {chap}" if src == "curce" else cit)
            pool = cands[(cands.source == src) & (cands.ref == want)]
            hit = [r.cid for r in pool.itertuples() if norm(rep) in cand_text[r.cid]]
            ok = bool(hit)
            cid = hit[0] if hit else cid
            if src == "curce":
                restit = restitution(rep, curt[int(chap.split(".")[0])])
        if not ok:
            errors.append(f"{oid} ({cid}) : extrait introuvable « {rep} »")
        auteur, oeuvre, tk = AUT[src]
        rows.append(dict(oid=oid, cid=cid, auteur=auteur, oeuvre=oeuvre, tradition=T[trad_key or tk or "str"],
                         citation=cit, portee=portee, conditions=cond, cible=cible, valeur=val, unite=unite,
                         qualificatif=qual, repere=rep, remarque=rem, verification=LU, restitution_editoriale=restit))
    # étapes régionales de la Route royale : chaque extrait, puis la concordance interne avec le total de 5.53
    hdt = norm(raw_text("herodote:52"))
    errors += [f"A122 : étape introuvable « {e} »" for e, _, _ in ROUTE_ROYALE if norm(e) not in hdt]
    relais, parasanges = sum(r for _, r, _ in ROUTE_ROYALE), sum(p for _, _, p in ROUTE_ROYALE)
    if (relais, parasanges) != (111, 450):
        errors.append(f"Route royale : sommes {relais} relais / {parasanges} parasanges, différentes du total de Hdt. 5.53")
    if errors:
        print("EXTRAITS NON RETROUVÉS :\n  " + "\n  ".join(errors))
        return 1
    obs = pd.DataFrame(rows)
    obs.to_csv(META / "verified_event_observations.csv", index=False, encoding="utf-8")

    # statut de chaque candidat lu (même filtre que la lecture : familles D, P, ou C avec marche, distance ou durée)
    dist = r"(?:stad|furlong|mile|parasang|passuum)"
    march = r"(?:march|journey|arriv|reach|advanc|proceed|iter\b|pervenit|perven|processit|castra|month|mens)"
    lu = cands[cands.familles.str.contains("D|P") | (cands.familles.str.contains("C") & (
        cands.texte.str.contains(dist, case=False) | cands.texte.str.contains(march, case=False)))]
    kept = set(obs.cid)

    def statut(r) -> str:
        if r.source == "arrien" and r.rattachement == "après E25":
            return "exclu : appareil de notes du traducteur (fin du volume), pas le texte d'Arrien"
        if r.rattachement.startswith("avant E01"):
            return "exclu : hors période du corpus (campagnes de 335 et antérieures)"
        if r.cid in kept:
            return "retenu"
        return f"doublon de {DUP[r.cid]}" if r.cid in DUP else "lu, non retenu"
    review = lu.assign(statut=[statut(r) for r in lu.itertuples()])
    review[["cid", "source", "ref", "rattachement", "familles", "statut", "texte"]].to_csv(
        INTERIM / "event_candidates_review.csv", index=False, encoding="utf-8")

    # comparaisons : toutes les paires d'un groupe, qualifiées par la règle déclarée
    trad = dict(zip(obs.oid, obs.tradition))
    base = {"K": T["arr"], "O01": T["plu"], "O02": T["vul"], "X020": T["plu"]}
    comp = []
    for gid, sujet, cond, members in G:
        for (a, va, pa), (b, vb, pb) in combinations(members, 2):
            ta = trad.get(a) or base.get(a) or base.get(a[0])
            tb = trad.get(b) or base.get(b) or base.get(b[0])
            if pa != pb:
                verdict = "différence de contexte"
            else:
                gap = abs(va - vb) / max(va, vb)
                verdict = "concordance" if gap <= TOL else "contradiction"
            comp.append(dict(groupe=gid, sujet=sujet, condition=cond, a=a, valeur_a=va, perimetre_a=pa, tradition_a=ta,
                             b=b, valeur_b=vb, perimetre_b=pb, tradition_b=tb,
                             ecart_relatif=round(abs(va - vb) / max(va, vb), 3), verdict=verdict,
                             independantes=ta != tb))
    pd.DataFrame(comp).to_csv(META / "source_comparisons.csv", index=False, encoding="utf-8")

    # décisions et divisions : preuves vérifiées dans le chapitre cité
    texts = chapter_texts()
    drows, urows, ev_err = [], [], []
    for d in D:
        shown, ok, errs = check_evidence(DEV[d[0]], texts, d[0])
        ev_err += [f"{d[0]} : {e}" for e in errs]
        drows.append(dict(did=d[0], cible=d[1], segment_decision=d[2], choix=d[3], option_retenue=d[4], sources=d[5],
                          decideur=d[6], remarque=d[7], information_option_rejetee=d[8], motif_rapporte=MOTIF[d[0]], preuves=shown,
                          preuves_verifiees=f"{ok}/{len(DEV[d[0]])}"))
    for u in U:
        shown, ok, errs = check_evidence(UEV[u[0]], texts, u[0])
        ev_err += [f"{u[0]} : {e}" for e in errs]
        urows.append(dict(uid=u[0], cible=u[1], division=u[2], sources=u[3], preuves=shown,
                          preuves_verifiees=f"{ok}/{len(UEV[u[0]])}"))
    if ev_err:
        print("PREUVES NON RETROUVÉES :\n  " + "\n  ".join(ev_err))
        return 1
    pd.DataFrame(drows).to_csv(META / "documented_decisions.csv", index=False, encoding="utf-8")
    pd.DataFrame(urows).to_csv(META / "army_divisions.csv", index=False, encoding="utf-8")
    pd.DataFrame(EVIDENCE).to_csv(META / "decision_evidence.csv", index=False, encoding="utf-8")
    c = pd.DataFrame(comp)
    n_exclu = int(review.statut.str.startswith("exclu").sum())
    n_restit = obs.restitution_editoriale.value_counts().to_dict()
    print(f"{len(obs)} observations retenues (extraits vérifiés) ; candidats repérés : {len(review)}, dont "
          f"{n_exclu} exclus avec motif et {len(review) - n_exclu} lus un par un "
          f"(retenus {int((review.statut == 'retenu').sum())}, doublons {int(review.statut.str.startswith('doublon').sum())}) ; "
          f"comparaisons : {len(c)} paires ({c.verdict.value_counts().to_dict()}) ; décisions : {len(D)} ; divisions : {len(U)} ; "
          f"preuves des décisions et divisions : {sum(len(v) for v in DEV.values()) + sum(len(v) for v in UEV.values())} extraits vérifiés ; "
          f"Quinte-Curce, mot restitué par un éditeur : {n_restit}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
