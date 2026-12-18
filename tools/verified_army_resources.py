"""Ressources de l'armée et besoins (mission logistique, phase B) : effectifs, ravitaillement, rations, besoins.

    python tools/verified_army_resources.py

Toutes les valeurs portent un extrait original vérifié mécaniquement : dans le chapitre cité pour les auteurs
antiques (mêmes chargeurs que le repérage, Quinte-Curce sans les suppléments modernes), dans le fichier brut pour les
rations antiques, la métrologie et les références modernes (Data/raw/historical_texts/, Data/raw/logistics/,
tools/fetch_logistics_sources.py).

Sorties :
- Data/metadata/army_strength.csv          effectifs, renforts, démobilisations, sous-ensembles (avec date)
- Data/metadata/supply_observations.csv    vivres emportés, autonomie en eau, pénuries, bêtes de somme, séjours
- Data/metadata/weather_observations.csv   épisodes météo rapportés par les sources (neige, chaleur, pluies, crues)
- Data/metadata/logistics_parameters.csv   rations antiques, mesures, besoins modernes (hypothèses déclarées)
- Data/processed/ration_energy_check.csv   recoupement ration antique / besoin énergétique moderne
- Data/processed/logistics_parameters_summary.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import verified_event_observations as veo  # noqa: E402

META, PROC = ROOT / "Data" / "metadata", ROOT / "Data" / "processed"
RAWL, RAWT = ROOT / "Data" / "raw" / "logistics", ROOT / "Data" / "raw" / "historical_texts"
LU = "lecture du 2026-12-13 (assistant d'IA ; à relire par l'équipe)"
TRAD = {"arrien": "Arrien (Ptolémée, Aristobule)", "diodore": "vulgate (Diodore, Quinte-Curce, Justin)",
        "curce": "vulgate (Diodore, Quinte-Curce, Justin)", "justin": "vulgate (Diodore, Quinte-Curce, Justin)",
        "plutarque": "Plutarque (sources multiples)"}

# ------------------------------------------------------------------------------------------------ effectifs
# (id, rattachement, année, nature, source, chapitre, extrait, fantassins bas/haut, cavaliers bas/haut, remarque)
ARMY = [
    ("AR01", "E01", 334, "effectif au départ", "arrien", (1, 11),
     "He led not much above 30,000 infantry together with light-armed troops and archers, and more than 5,000 cavalry",
     30000, None, 5000, None, "« not much above » : fantassins un peu plus de 30 000"),
    ("AR02", "E01", 334, "effectif au départ", "diodore", 17, "making up a total of thirty-two thousand foot soldiers",
     32000, 32000, 4500, 4500, "cavalerie : « making a total of forty-five hundred cavalry » (même chapitre)"),
    ("AR03", "E01", 334, "effectif au départ", "plutarque", 15,
     "those who put it at the smallest figure mention thirty thousand foot and four thousand horse",
     30000, 43000, 4000, 5000, "fourchette des auteurs : « at the highest, forty-three thousand foot and five thousand horse »"),
    ("AR04", "E02", 334, "effectif au départ", "justin", (11, 6),
     "His army consisted of thirty-two thousand infantry, and four thousand five hundred cavalry",
     32000, 32000, 4500, 4500, "et 182 navires"),
    ("AR05", "E05->E06", 333, "renfort", "arrien", (1, 29),
     "This army consisted of 3,000 Macedonian foot-soldiers and 300 horse-soldiers, 200 Thessalian cavalry, and 150 Eleans",
     3000, 3000, 500, 500, "et 150 Éléens (arme non précisée)"),
    ("AR06", "E12", 331, "effectif engagé", "arrien", (3, 12),
     "The whole of Alexander’s army numbered 7,000 cavalry and about 40,000 infantry", 40000, 40000, 7000, 7000,
     "Gaugamèles"),
    ("AR07", "E13->E14", 331, "renfort", "diodore", 65,
     "five hundred Macedonian cavalry and six thousand infantry, six hundred Thracian cavalry and three thousand five hundred Trallians, and from the Peloponnese four thousand infantry and little less than a thousand cavalry",
     13500, 13500, 2000, 2100, "cavalerie : 500 + 600 + un peu moins de 1 000"),
    ("AR08", "E13", 331, "renfort", "curce", (5, 1),
     "Macedonum peditum VI milia adduxit, D praeterea eiusdem generis equites, cum his DC Thracas adiunctis peditibus suae gentis III milibus D et ex Peloponneso mercennarius miles ad IIII milia advenerat cum nongentis octoginta equitibus",
     13500, 13500, 2080, 2080, "même renfort que AR07 (vulgate) : 6 000 + 3 500 + 4 000 fantassins ; 500 + 600 + 980 cavaliers"),
    ("AR09", "E16->E18", 330, "renfort", "curce", (6, 6),
     "ex Lydia II milia et sexcenti, peregrinus miles, advenerant, CCC equites gentis eiusdem sequebantur",
     2600, 2600, 300, 300, ""),
    ("AR10", "E16->E18", 330, "sous-ensemble", "plutarque", 47,
     "twenty thousand foot and three thousand horse", 20000, 20000, 3000, 3000,
     "les meilleurs gardés avec lui en Hyrcanie, le reste en quartiers"),
    ("AR11", "E17->E18", 329, "renfort", "curce", (7, 10),
     "Ptolemaeus et Melamnidas peditum III milia et equites mille adduxerunt mercede militaturos",
     3000, 3000, 1000, 1000, "mercenaires"),
    ("AR12", "E21", 326, "renfort", "diodore", 95,
     "more than thirty thousand infantry and a little less than six thousand cavalry", 30000, None, None, 6000,
     "et des armures pour 25 000 fantassins (même chapitre)"),
    ("AR13", "E21", 326, "renfort", "curce", (9, 3),
     "Memnon ex Thracia in supplementum equitum V milia, praeter eos ab Harpalo peditum VII milia adduxerat armaque XXV milibus",
     7000, 7000, 5000, 5000, "armes pour 25 000 hommes : concorde avec Diodore 17.95 (même tradition)"),
    ("AR14", "E23", 325, "effectif engagé (maximum en Inde)", "plutarque", 66,
     "his infantry had once numbered a hundred and twenty thousand, and his cavalry fifteen thousand",
     120000, 120000, 15000, 15000, "« not even the fourth part of his fighting force was brought back from India »"),
    ("AR15", "E24", 324, "démobilisation", "diodore", 109,
     "He selected the oldest of his soldiers who were Macedonians and released them from service; there were ten thousand of these",
     None, None, None, None, "10 000 vétérans renvoyés (arme non précisée)"),
    ("AR16", "E24", 324, "effectif retenu", "curce", (10, 2),
     "XIII milia peditum et II milia equitum, quae in Asia retineret, eligi iussit", 13000, 13000, 2000, 2000,
     "garnison choisie pour rester en Asie"),
]

# ------------------------------------------------------------------------------------------- ravitaillement
# (id, rattachement, catégorie, source, chapitre, extrait, valeur, unité, remarque)
SUPPLY = [
    ("SU01", "E01", "vivres emportés", "plutarque", 15, "Duris speaks of maintenance for only thirty days", 30, "jours",
     "et « not more than seventy talents » selon Aristobule"),
    ("SU02", "E17->E18", "vivres emportés", "arrien", (3, 21),
     "His own men took with them nothing but their arms and provisions for two days", 2, "jours", "poursuite de Darius"),
    ("SU03", "E18", "vivres emportés", "curce", (7, 11), "Illi alimentis in biduum sumptis", 2, "jours",
     "les grimpeurs du Rocher sogdien"),
    ("SU04", "E10->E11", "autonomie en eau", "diodore", 49, "In four days their water had given out", 4, "jours",
     "marche vers Ammon (Siwa)"),
    ("SU05", "E17->E18", "pénurie (Hindou Kouch)", "arrien", (3, 28),
     "marching through deep snow and his soldiers experiencing scarcity of provisions and severe hardship", None, "", "neige"),
    ("SU06", "E17->E18", "bêtes de somme abattues (Hindou Kouch)", "curce", (7, 4),
     "iumenta, quibus onera portabant, caedere iussi sunt", None, "", "« inopia frumenti quoque prope ad famem ventum erat »"),
    ("SU07", "E23", "manque d'eau (Gédrosie)", "arrien", (6, 23), "in many places there was no water for the army", None, "", ""),
    ("SU08", "E23", "pertes dues à la chaleur et à la soif (Gédrosie)", "arrien", (6, 24),
     "The scorching heat and lack of water destroyed a great part of the army, and especially the beasts of burden", None, "", ""),
    ("SU09", "E23", "étapes allongées par le manque d'eau (Gédrosie)", "arrien", (6, 24),
     "the lack of water often compelled them to make the marches of unusual length", None, "", "marches de nuit"),
    ("SU10", "E23", "bêtes de somme abattues (Gédrosie)", "arrien", (6, 25),
     "slaughtered most of the horses and mules", None, "", ""),
    ("SU11", "E23", "crue subite (Gédrosie)", "arrien", (6, 25),
     "sweep away all the royal baggage as well as all the beasts of burden still remaining", None, "", ""),
    ("SU12", "E23", "camp à distance de l'eau (Gédrosie)", "arrien", (6, 25),
     "at a distance of about twenty stades from it", 20, "stades", "pour éviter les morts par excès de boisson"),
    ("SU13", "E23", "famine (Gédrosie)", "diodore", 105, "Many died of hunger", None, "", "chameaux chargés de vivres demandés"),
    ("SU14", "E23", "famine (Gédrosie)", "curce", (9, 10), "iumenta caedere adgressi ne equis quidem abstinebant", None, "", ""),
    ("SU15", "E23", "pertes (Gédrosie)", "plutarque", 66,
     "grievous diseases, wretched food, parching heats, and, worst of all, famine destroyed them", None, "", ""),
    ("SU16", "E12", "bagages déposés avant la bataille", "curce", (4, 9), "commeatuum sarcinarumque maiore parte deposita",
     None, "", "avant le passage du Lycus"),
    ("SU17", "E13", "séjour de ravitaillement", "diodore", 64,
     "remained more than thirty days in the city because food was plentiful", 30, "jours (au moins)", "Babylone"),
    ("SU18", "E20", "séjour de ravitaillement", "diodore", 89, "rested for thirty days in the midst of a vast plenty of provisions",
     30, "jours", "après l'Hydaspe"),
    ("SU19", "E17->E18", "manque d'eau (poursuite)", "plutarque", 42,
     "most of his horsemen gave out, and chiefly for lack of water", None, "", "3 300 stades en 11 jours"),
]

# ------------------------------------------------------------------------- épisodes météo rapportés (phase C)
# (id, rattachement, phénomène, saison rapportée, source, chapitre, extrait, remarque)
WEATHER = [
    ("WX01", "E17->E18", "neige profonde", "début du printemps 329 (traversée de l'Hindou Kouch)", "arrien", (3, 28),
     "both on account of the deep snow and from the want of necessaries", "et « marching through deep snow »"),
    ("WX02", "E17->E18", "neige et froid extrême", "329 (Paropamisades)", "diodore", 82,
     "it is snow-covered and not easily approached by other tribe because of the extreme cold", "aveuglement par la neige rapporté"),
    ("WX03", "E15", "neige profonde", "hiver 331–330 (contournement des Portes persiques)", "diodore", 68,
     "struggling through deep snow", "marche de nuit avec le guide"),
    ("WX04", "E16", "pluies, tempête et neige", "au coucher des Pléiades (vers novembre), 330", "curce", (5, 6),
     "multisque imbribus et prope intolerabili tempestate vexatus", "« ad iter perpetuis obsitum nivibus »"),
    ("WX05", "E16", "hiver", "hiver 330", "plutarque", 37, "for it was winter time", "quatre mois de repos à Persépolis"),
    ("WX06", "E18", "neige abondante", "plein hiver 328–327", "arrien", (4, 18),
     "The great quantity of snow which had fallen helped to make the approach more difficult to the Macedonians", ""),
    ("WX07", "E18->E19", "rigueur de l'hiver, neige", "hiver 328–327", "arrien", (4, 21),
     "the army suffered much hardship from the severity of the winter", ""),
    ("WX08", "E17->E18", "chaleur excessive", "été 329 (Iaxarte)", "arrien", (4, 4),
     "fatiguing on account of the excessive heat, the entire army was seized with thirst", ""),
    ("WX09", "E20", "fleuves en crue", "été 326 (Hydaspe)", "arrien", (5, 9),
     "at this season all the Indian rivers were flowing with swollen and turbid waters", "« in the winter they again subside »"),
    ("WX10", "E20", "pluies torrentielles", "326 (Hydaspe)", "plutarque", 60, "Here rain fell in torrents", ""),
    ("WX11", "E21", "pluies de mousson", "326 (Hyphase)", "diodore", 94, "These had been going on for seventy days", "« the season also … of the heavy rains »"),
    ("WX12", "E22->E23", "saison de navigation", "du coucher des Pléiades au solstice d'hiver", "arrien", (6, 21),
     "from the setting of the Pleiades until the winter solstice", "conditions de la flotte de Néarque"),
    ("WX13", "E23", "chaleur et soif", "325 (Gédrosie)", "arrien", (6, 24),
     "The scorching heat and lack of water destroyed a great part of the army", ""),
    ("WX14", "E23", "crue subite d'un torrent", "325 (Gédrosie)", "arrien", (6, 25),
     "swelled by the rains in the mountains which had fallen unperceived by the soldiers", ""),
    ("WX15", "E24->E25", "campagne d'hiver", "hiver 324–323 (Cosséens)", "arrien", (7, 15),
     "though he marched against them in the winter", ""),
]

# ------------------------------------------------------------------------- rations, mesures et besoins
# (id, groupe, paramètre, valeur, unité, fichier brut, extrait(s), statut, remarque)
PARAMS = [
    ("RA01", "ration antique", "blé par homme et par jour", 1, "chénice", "historical_texts/herodotus_7_187_godley_perseus.html",
     ["if each man received one choenix of wheat a day and no more"], "source antique", "Hérodote 7.187 (armée de Xerxès)"),
    ("RA02", "ration antique", "farine d'orge par homme et par jour", 2, "chénices", "historical_texts/thucydides_4_16_perseus.html",
     ["two quarts of barley meal, one pint of wine, and a piece of meat for each man, and half the same quantity for a servant"],
     "source antique", "Thucydide 4.16 ; la traduction rend la chénice par « quart » (Smith : la chénice est ce que reçoivent les esclaves, Thuc. 4.16)"),
    ("RA03", "ration antique", "blé d'un fantassin par mois", 2 / 3, "médimne attique",
     "historical_texts/polybius_6_paton_thayer.html", ["The allowance of corn to a foot-soldier is about two-thirds of an Attic medimnus a month"],
     "source antique", "Polybe 6.39.13 (armée romaine)"),
    ("RA04", "ration antique", "orge d'un cavalier par mois (chevaux compris)", 7, "médimnes",
     "historical_texts/polybius_6_paton_thayer.html", ["a cavalry-soldier receives seven medimni of barley and two of wheat"],
     "source antique", "Polybe 6.39.13 ; et 2 médimnes de blé"),
    ("ME01", "mesure", "chénice attique", 1.094, "litre", "logistics/metrology/smith_choenix.html",
     ["= 4 κοτύλαι = 1.094 lit", "minimum daily allowance on which a man could adequately live"], "référence savante",
     "Smith (1890), CHOENIX"),
    ("ME02", "mesure", "médimne attique", 52.53, "litres", "logistics/metrology/smith_medimnus.html",
     ["48 choenices", "=52,53 litres"], "référence savante", "Smith (1890), MEDIMNUS"),
    ("ME03", "mesure", "pied attique", 0.2957, "mètre", "logistics/metrology/smith_mensura.html",
     ["that the Attic foot was 295.7 mill"], "référence savante", "Smith (1890), MENSURA"),
    ("ME04", "mesure", "pied d'Égine (le plus long cité)", 0.333, "mètre", "logistics/metrology/smith_mensura.html",
     ["The Aeginetan foot, according to the temple measurements, 333 m"], "référence savante", "Smith (1890), MENSURA"),
    ("ME05", "mesure", "stade = 600 pieds", 600, "pieds", "logistics/metrology/smith_stadium.html",
     ["was always 600 (Greek) feet, but the foot unit varied in size"], "référence savante", "Smith (1890), STADIUM"),
    ("BE01", "besoin moderne", "eau d'hydratation, activité modérée au soleil, 25 °C", 4.5, "L/jour",
     "logistics/needs/who_domestic_water_2020_rsu.pdf", ["approximately 4.5 L would be required to maintain hydration"],
     "hypothèse déclarée (référence moderne)", "OMS (2020), d'après White, Bradley et White (1972)"),
    ("BE02", "besoin moderne", "eau d'hydratation, 30 °C ou travail dur à 25 °C", 6.0, "L/jour",
     "logistics/needs/who_domestic_water_2020_rsu.pdf", ["This would rise to about 6 L at 30"], "hypothèse déclarée (référence moderne)",
     "idem ; « as much as 25 L/day » dans les conditions extrêmes"),
    ("BE03", "besoin moderne", "eau d'hydratation, conditions extrêmes", 25.0, "L/jour (maximum)",
     "logistics/needs/who_domestic_water_2020_rsu.pdf", ["could rise to as much as 25 L/day"], "hypothèse déclarée (référence moderne)", "idem"),
    ("BE04", "besoin moderne", "eau d'un cheval de 1 000 livres", "26–39", "L/jour",
     "logistics/needs/omafra_water_livestock_2023.pdf", ["Medium (1,000 lb) 26–39 32.5"], "hypothèse déclarée (référence moderne)",
     "OMAFRA (2023), d'après NRC (1989) ; « They drink more in hot weather and while doing strenuous exercise »"),
    ("BE05", "besoin moderne", "métabolisme de base, homme de 18 à 30 ans (kcal/jour)", "15,057·masse + 692,2", "kcal/jour",
     "logistics/needs/fao_human_energy_2004.pdf", ["15.057kg + 692.2"], "hypothèse déclarée (référence moderne)",
     "FAO/OMS/UNU (2004), équation de Schofield"),
    ("BE06", "besoin moderne", "niveau d'activité physique d'un mode de vie vigoureux", "2,00–2,40", "× métabolisme de base",
     "logistics/needs/fao_human_energy_2004.pdf", ["Vigorous or vigorously active lifestyle 2.00-2.40"],
     "hypothèse déclarée (référence moderne)", "« PAL values > 2.40 are difficult to maintain over a long period of time »"),
    ("BE07", "besoin moderne", "masse d'un boisseau de blé", 27.2155, "kg", "logistics/needs/usda_ah697.pdf",
     ["60'pound bushel of wheat", "0.027 215 5 metric ton"], "référence moderne", "USDA AH-697 (1992)"),
    ("BE08", "besoin moderne", "masse d'un boisseau d'orge", 21.772, "kg", "logistics/needs/usda_ah697.pdf",
     ["48-pound bushel of barley", "0.021 772 metric ton"], "référence moderne", "USDA AH-697 (1992)"),
    ("BE09", "besoin moderne", "volume d'un boisseau", 35.23907, "litres", "logistics/needs/usda_ah697.pdf", ["35.239 07"],
     "référence moderne", "USDA AH-697 (1992)"),
    ("BE10", "vitesse", "route (réseau ORBIS)", 30, "km/jour", "logistics/orbis/orbis_v2_purl.html", ["30km/day speed (for roads)"],
     "référence moderne", "ORBIS v2 (Meeks, Scheidel, Weiland, Arcenas 2014) ; aucune vitesse propre à une armée dans les tables v2"),
]
FDC = [("BE11", "énergie du blé (dur rouge d'hiver)", "fdc_wheat.json", 168890),
       ("BE12", "énergie de l'orge (grain entier)", "fdc_barley.json", 170283),
       ("BE13", "énergie de la farine d'orge", "fdc_barley.json", 169739)]


def clean(s: str) -> str:
    """Normalisation : numéros de page de l'édition imprimée (« p181 ») et appels de note du traducteur (« [782] »)
    retirés."""
    return veo.norm(re.sub(r"\[\d{1,4}\]", "", re.sub(r"\bp\d{1,4}\b", " ", str(s))))


def raw_text(rel: str) -> str:
    p = ROOT / "Data" / "raw" / rel
    if p.suffix == ".pdf":
        import pypdf
        return " ".join((pg.extract_text() or "") for pg in pypdf.PdfReader(str(p)).pages)
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    import html
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def main() -> int:
    texts = veo.chapter_texts()
    err = []

    def check(src, key, ex, oid):
        if clean(ex) not in clean(texts[src].get(key, "")):
            err.append(f"{oid} : extrait introuvable dans {veo.cite(src, key)} « {ex} »")

    army = []
    for oid, att, year, nat, src, key, ex, il, ih, cl, ch, rem in ARMY:
        check(src, key, ex, oid)
        army.append(dict(obs_id=oid, rattachement=att, annee=year, nature=nat, auteur=src, tradition=TRAD[src],
                         citation=veo.cite(src, key), fantassins_bas=il, fantassins_haut=ih, cavaliers_bas=cl,
                         cavaliers_haut=ch, extrait=ex, remarque=rem, verification=LU))
    supply = []
    for oid, att, cat, src, key, ex, val, unit, rem in SUPPLY:
        check(src, key, ex, oid)
        supply.append(dict(obs_id=oid, rattachement=att, categorie=cat, auteur=src, tradition=TRAD[src],
                           citation=veo.cite(src, key), valeur=val, unite=unit, extrait=ex, remarque=rem, verification=LU))
    weather = []
    for oid, att, phen, saison, src, key, ex, rem in WEATHER:
        check(src, key, ex, oid)
        weather.append(dict(obs_id=oid, rattachement=att, phenomene=phen, saison=saison, auteur=src, tradition=TRAD[src],
                            citation=veo.cite(src, key), extrait=ex, remarque=rem, verification=LU))
    params, cache = [], {}
    for pid, grp, name, val, unit, rel, exs, status, rem in PARAMS:
        if rel not in cache:
            cache[rel] = re.sub(r"\s+", " ", raw_text(rel))
        for ex in exs:
            if re.sub(r"\s+", " ", ex) not in cache[rel]:
                err.append(f"{pid} : extrait introuvable dans {rel} « {ex} »")
        params.append(dict(param_id=pid, groupe=grp, parametre=name, valeur=val, unite=unit, fichier=f"Data/raw/{rel}",
                           extraits=" | ".join(exs), statut=status, remarque=rem))
    for pid, name, rel, fid in FDC:
        foods = json.loads((RAWL / "needs" / rel).read_text(encoding="utf-8"))["foods"]
        f = next((x for x in foods if x["fdcId"] == fid), None)
        kcal = None if f is None else next((n["value"] for n in f["foodNutrients"]
                                            if n["nutrientName"].startswith("Energy") and n.get("unitName") == "KCAL"), None)
        if kcal is None:
            err.append(f"{pid} : valeur FDC {fid} introuvable")
            continue
        params.append(dict(param_id=pid, groupe="besoin moderne", parametre=name, valeur=kcal, unite="kcal pour 100 g",
                           fichier=f"Data/raw/logistics/needs/{rel}", extraits=f"fdcId {fid} : {f['description']}",
                           statut="référence moderne", remarque="USDA FoodData Central, SR Legacy"))
    if err:
        print("ERREURS :\n  " + "\n  ".join(err))
        return 1
    P = {p["param_id"]: p["valeur"] for p in params}
    # recoupement ration antique / besoin énergétique (hypothèses déclarées : masse 60–70 kg, mois de 30 jours,
    # densité de la farine d'orge prise égale à celle du grain)
    wheat_kg_l = P["BE07"] / P["BE09"]
    barley_kg_l = P["BE08"] / P["BE09"]
    ch_l = P["ME01"]
    rations = [
        ("Hérodote 7.187 : 1 chénice de blé", ch_l * 1, wheat_kg_l, P["BE11"]),
        ("Polybe 6.39 : ⅔ de médimne de blé par mois (fantassin)", P["ME02"] * 2 / 3 / 30, wheat_kg_l, P["BE11"]),
        ("Thucydide 4.16 : 2 chénices de farine d'orge (et vin, viande)", ch_l * 2, barley_kg_l, P["BE13"]),
    ]
    need = [(m, 15.057 * m + 692.2) for m in (60, 70)]
    lo_need, hi_need = need[0][1] * 2.00, need[1][1] * 2.40
    rows = []
    for lab, litres, dens, kcal100 in rations:
        kg = litres * dens
        kcal = kg * 10 * kcal100
        rows.append(dict(ration=lab, litres_par_jour=round(litres, 3), kg_par_jour=round(kg, 3), kcal_par_jour=round(kcal),
                         besoin_bas_kcal=round(lo_need), besoin_haut_kcal=round(hi_need),
                         couverture_basse=round(kcal / hi_need, 2), couverture_haute=round(kcal / lo_need, 2)))
    check_df = pd.DataFrame(rows)
    stade = (600 * P["ME03"], 600 * P["ME04"])
    summary = dict(effectifs=len(army), ravitaillement=len(supply), parametres=len(params),
                   densite_ble_kg_l=round(wheat_kg_l, 4), densite_orge_kg_l=round(barley_kg_l, 4),
                   besoin_energetique_kcal=[round(lo_need), round(hi_need)],
                   hypotheses=["masse corporelle 60–70 kg (aucune source antique)", "mois de 30 jours",
                               "densité de la farine d'orge = densité du grain (approximation)",
                               "niveau d'activité « vigoureux » 2,00–2,40 pour une armée en campagne"],
                   stade_m=[round(stade[0], 1), round(stade[1], 1)],
                   orge_cavalier_kg_jour=round(P["RA04"] * P["ME02"] / 30 * barley_kg_l, 2),
                   eau_homme_L=dict(moderee_25C=P["BE01"], dure_25C_ou_30C=P["BE02"], extreme_max=P["BE03"]),
                   eau_cheval_L=[26, 39])
    pd.DataFrame(army).to_csv(META / "army_strength.csv", index=False, encoding="utf-8")
    pd.DataFrame(supply).to_csv(META / "supply_observations.csv", index=False, encoding="utf-8")
    pd.DataFrame(weather).to_csv(META / "weather_observations.csv", index=False, encoding="utf-8")
    pd.DataFrame(params).to_csv(META / "logistics_parameters.csv", index=False, encoding="utf-8")
    check_df.to_csv(PROC / "ration_energy_check.csv", index=False, encoding="utf-8")
    (PROC / "logistics_parameters_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1),
                                                             encoding="utf-8")
    print(f"{len(army)} effectifs, {len(supply)} observations de ravitaillement, {len(weather)} épisodes météo, "
          f"{len(params)} paramètres : extraits vérifiés")
    print(check_df.to_string(index=False))
    print(json.dumps({k: v for k, v in summary.items() if k not in ("hypotheses",)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
