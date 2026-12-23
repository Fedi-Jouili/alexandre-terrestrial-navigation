# C1 · Le témoin ne fournit pas une distance unique

**Décision locale du 21 décembre 2026 — non concluant.** L’extraction ne permet pas de fixer le dénominateur de l’erreur. Aucune mesure n’a été retenue, aucun trajet de remplacement n’a été recherché. Aucune fiche indépendante n’était disponible à la date de clôture locale. L’absence de fiche est distincte d’un refus ou d’un désaccord.

## Ce qui était fixé avant la consultation

Le [protocole](00_Protocole_C.md) prévoit une seule tentative entre Flavia Neapolis en Samarie et Jérusalem. Ce couple diffère de ceux des quatre scénarios. La prévision a été produite avant l’examen des distances textuelles. Les empreintes locales permettent de vérifier le contenu, sans certifier la chronologie auprès d’un tiers. La [notice de la BnF](https://catalogue.bnf.fr/ark%3A/12148/cb17150675w) situe le pèlerinage en 333 de notre ère. Un accord éventuel aurait concerné la transposition géographique. La différence de période demeure importante pour un projet situé au IVe siècle avant notre ère.

[La prévision conservée](prediction.json) donne **52,113 km**, dont les accès aux centres de maille, pour 49,163 km à vol d’oiseau. Le [tracé](trace_c1.json) passe par 28 centres de maille de 1 minute. Les coordonnées de départ et d’arrivée sont celles des lieux 678301 et 687928 de Pleiades. [Le calcul](prediction.py) utilise la pente, huit voisins et les pénalités de franchissement du modèle. Il minimise un coût de déplacement et mesure la longueur du trajet obtenu. Les routes numérisées, les relations textuelles et les haltes intermédiaires sont exclues. Le calcul ne prédit ni les détours du pèlerin ni ses temps de déplacement.

## Lecture locale et décision

Dans le [texte latin, p. 9, §§ 587–589](https://zadborda.com/wp-content/uploads/2023/11/Itinerarium-Burd.pdf#page=9), les cinq distances depuis Césarée jusqu’à Neapolis donnent 18 + 10 + 12 + 16 + 15 = 71 milles. Les 15 derniers milles mesurent l’entrée à Neapolis. Ils ne font pas partie du segment testé. Le nombre de marches de la montagne ne mesure pas une distance en milles. Aucune longueur claire ne relie Neapolis au repère de Sechim. Deux indications locales d’un mille, près de Sechar et du lieu associé à Jacob, entourent une mention de 28 milles vers Bethar. Jérusalem est ensuite indiquée à 12 milles. La place exacte des deux mentions locales dans le trajet principal reste incertaine.

Le cumul Césarée–Jérusalem annoncé est de 116 milles. Le reste arithmétique de 45 milles diffère des deux additions locales. Dans le [texte extrait de l’autre édition, col. 789–790](https://www.documentacatholicaomnia.eu/02m/0333-0333%2C_Anonymus%2C_Itinerarium_a_Burdigala_Hierusalem_Usque%2C_MLT.pdf#page=4), les nombres en amont se lisent 17, 10, 12, 6 et 15 pour un même cumul de 116. Ce second reste est un contrôle de transcription, avec un risque d’erreur de numérisation. Il ne constitue aucune preuve sur la leçon d’un manuscrit. Les deux éditions renvoient à la même œuvre.

La conversion centrale de 1,48 km par mille correspond à mille doubles pas d’environ 1,48 m, selon la [note 21 de l’édition de Frontin](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Frontinus/De_Aquis/Rodgers/1%2A%2A.html). Les bornes de 1,47 à 1,49 sont des hypothèses de sensibilité. Le [calcul des variantes](codage.py) divise la valeur absolue de l’écart par la longueur de la lecture envisagée.

| Lecture de diagnostic | Milles | km à 1,48 | Écart relatif | Position par rapport à 15 % sur les trois conversions |
|---|---:|---:|---:|---|
| 28 + 12 | 40 | 59,20 | 11,97 % | En dessous |
| 1 + 28 + 1 + 12 | 42 | 62,16 | 16,16 % | Au-dessus |
| 116 − 71 | 45 | 66,60 | 21,75 % | Au-dessus |
| 116 − 60, seconde extraction | 56 | 82,88 | 37,12 % | Au-dessus |

Ces valeurs sont des diagnostics arithmétiques. Le choix de la lecture suffit à inverser la réponse au seuil. La règle d’exclusion pour segment ambigu s’applique avant la comparaison métrique. Le [fichier de décision](decision_temoin.json) conserve deux valeurs nulles pour la distance observée et le verdict. Les [douze calculs](variantes_lecture.csv) restent consultables.

## Condition de clôture externe

Ne remettre au codeur que [le lot aveugle](C1_codage_aveugle.zip) et son empreinte. Le présent document, la prévision et la synthèse révèlent les résultats. Vérifier l’indépendance, la date de lecture, les références, les segments et la motivation avant confrontation. Enregistrer toute divergence. Un retour concluant en faveur d’une autre lecture demande une justification documentaire explicite et la conservation des deux lectures. Une fiche indépendante confirmant l’ambiguïté clôturerait le contrôle documentaire avec impossibilité de valider la distance. Elle n’établirait aucun accord métrique.
