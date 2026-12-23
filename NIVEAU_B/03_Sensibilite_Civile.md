# B1 et B2 · Ce qui change quand on modifie le calendrier ou le tracé

La [règle de calcul](00_Protocole_B1_B2.md) est enregistrée dans l’[état de départ](etat_initial.json) avant les essais. Elle s’applique au graphe d’étapes construit pour les scénarios civils. Les graphes fins, les attestations et les expériences gelées restent inchangés. Les données climatiques sont modernes. X1 demeure exploratoire.

## B1 · Temps de marche et incertitude

Les 87 vecteurs (durée, exposition) de la référence sont retrouvés sur les quatre scénarios et les quatre mois. Le contrôle porte sur **1 712 occurrences d’étapes**. Les occurrences d’un arc commun à plusieurs solutions sont répétées intentionnellement. Le [fichier par étape](etapes_v1.csv) indique le rang à partir de zéro, le jour du départ, l’attente préalable, les heures et le résidu signé en heures, h − 7d. Les durées strictes utilisent les heures archivées au centième.

### Trois lectures de S1 en juillet

| Question | Résultat |
|---|---:|
| Quel est le temps nominal minimal selon la règle gelée ? | 98 jours |
| Que donne un plafond de 7 h sur chacune des 22 étapes du même témoin, hors ralentissement et attente ? | 114 jours |
| Quel est le minimum après réoptimisation sur le graphe disponible avec ce plafond par étape et le calendrier au départ ? | **107 jours** |

La pénalité de 16 jours sur le témoin initial se réduit à 9 après réoptimisation. Dijkstra confirme l’arrivée en 107 jours indépendamment de la programmation dynamique de B1. Il n’y a ni report du reliquat horaire à l’étape suivante ni nouveau découpage du graphe fin. Les 107 jours décrivent ce modèle discret. Les heures ne sont pas des observations de voyage.

| Minimum après plafonnement | Janvier | Avril | Juillet | Octobre |
|---|---:|---:|---:|---:|
| S1 | 111 | 107 | 107 | 107 |
| S2 | Aucun | Aucun | Aucun | Aucun |
| S3 | 6 | 6 | 6 | 6 |
| X1 | 52 | 52 | 52 | 52 |

[Les seize contrôles d’arrivée](plafonds_dijkstra.csv) conservent les absences de solution. Les 75 dépassements nominaux identifiés sur les 87 témoins en A restent une limite de la convention de référence.

### Passage de mois et mailles de neige

On compte **135 franchissements de mois** pendant la marche, en comparant le premier et le dernier jour occupés. Sur les départs archivés, 90 expositions d’étape changent avec l’application du climat de chaque jour. Aucune fermeture nouvelle ni variation du nombre de jours enneigés n’apparaît dans ces 1 712 occurrences. Les tests sur cas construits vérifient aussi le passage décembre–janvier, une fermeture en cours de marche, une arrivée exacte à la frontière et plusieurs mois successifs.

Le [calcul de voisinage](entrees.py) reconstitue les positions de chaque étape depuis les segments fins et retrouve à l’identique la maille sélectionnée au départ, sur les 149 258 étapes candidates. Parmi 241 cellules, 20 sont dépourvues de série nivale valide. Pour les points concernés, la variante utilise la deuxième cellule complète la plus proche. Le maximum de neige annuelle est ensuite repris sur les positions d’échantillonnage.

| Réseau | Étapes étudiées | Touchées par un manque | Maille finale différente | États de fermeture modifiés par changement de maille | Avec altitude −400 / +400 m |
|---|---:|---:|---:|---:|---:|
| S1 | 117 050 | 30 645 | 9 651 | 8 | 418 / 3 606 |
| S2 | 626 | 6 | 0 | 0 | 0 / 0 |
| S3 | 31 306 | 0 | 0 | 0 | 0 / 0 |
| X1 | 276 | 0 | 0 | 0 | 16 / 16 |

Les changements de fermeture comptent des couples étape–mois sur les douze normales, y compris hors des trajets retenus. La distance maximale entre centre de maille manquante et première cellule complète atteint 222,39 km. Les valeurs constituent un test de sensibilité. Un décalage uniforme de 400 m ne borne pas l’erreur du relief réel. Voir les [totaux](synthese_temps.json) et les tables [S1](mailles_S1.csv), [S2](mailles_S2.csv), [S3](mailles_S3.csv), [X1](mailles_X1.csv).

### Comparaisons appariées aux sept budgets

Le [tableau par scénario](comparaison_B1.csv) regroupe 112 demandes pour chaque variante. Un couple est amélioré si T diminue ou si T reste identique et E diminue. Les trois dernières variantes concernent séparément la neige et l’altitude. Leurs effets ne se cumulent pas.

| Variante | Réalisables des deux côtés | Absence des deux côtés | Réalisabilité perdue / gagnée | Meilleur / identique / dégradé | Séquence d’étapes différente |
|---|---:|---:|---:|---:|---:|
| Plafond strict | 77 | 34 | 1 / 0 | 0 / 0 / 77 | 37 sur 77, soit 48,1 % |
| Calendrier journalier | 77 | 34 | 1 / 0 | 15 / 44 / 18 | 8 sur 77, soit 10,4 % |
| Autre maille | 78 | 34 | 0 / 0 | 0 / 78 / 0 | 0 sur 78 |
| Altitude −400 m | 78 | 34 | 0 / 0 | 0 / 78 / 0 | 0 sur 78 |
| Altitude +400 m | 78 | 34 | 0 / 0 | 0 / 78 / 0 | 0 sur 78 |

Le calendrier journalier change 33 couples sur 77, soit 42,9 %. Pour les deux premières variantes, S1 en avril avec un budget de 45 jours exposés perd sa solution. Les 105 jours et 44,70 jours exposés initiaux n’étaient donc pas robustes. Le plafond strict accroît les durées de 1 à 43 jours parmi les cas communs. Le maximum concerne S1 juillet avec un budget de 99 jours exposés, où 98 jours deviennent 141. Cette contrainte explique pourquoi la différence peut dépasser l’effet du seul arrondi sur le trajet rapide.

Les trois variantes sans changement de choix ne garantissent aucune invariance pour d’autres seuils, mailles, régions ou horizons. Les sorties individuelles sont dans les tables B1 pour [S1](B1_S1.csv), [S2](B1_S2.csv), [S3](B1_S3.csv) et [X1](B1_X1.csv).

## B2 · Valeur conditionnelle de chaque liberté

La programmation dynamique travaille à date exacte. Un état initial virtuel distingue un report avant le premier mouvement d’une pause après un retour à l’origine. Un parcours fixé est indexé par numéro de visite. Pour chaque lieu et date, seule la moindre exposition est nécessaire pour calculer le front. Les durées sont positives et les futures transitions ne dépendent que du lieu, de la date et des libertés accordées. Une seconde séquence optimale est recherchée séparément.

Les 16 combinaisons de libertés, 16 couples scénario–mois et 7 budgets produisent **1 792 choix**. Les [32 contrastes](effets_B2.csv) ajoutent une seule liberté à chaque fois. Dans la colonne libertes, les quatre positions représentent dans l’ordre le tracé libre, le report initial de 0 à 29 jours, la pause intermédiaire et l’horizon complet au lieu de 80 %. Le temps passé avant départ reste inclus dans T. Les budgets sont calculés sur l’horizon complet pour les deux fenêtres.

| Liberté ajoutée | Demandes appariées | Deux absences | Nouveaux cas réalisables | Cas déjà réalisables | Améliorations strictes | Égalités |
|---|---:|---:|---:|---:|---:|---:|
| Tracé libre | 896 | 290 | 26 | 580 | 20 | 560 |
| Départ différé | 896 | 301 | 4 | 591 | 1 | 590 |
| Pauses intermédiaires | 896 | 296 | 14 | 586 | 2 | 584 |
| Horizon complet | 896 | 296 | 14 | 586 | 0 | 586 |

Aucune perte de faisabilité ni dégradation du meilleur couple lorsqu’on élargit le domaine. La prolongation de l’horizon rend possibles des arrivées tardives. Une arrivée déjà admissible à budget fixe ne peut être devancée par une arrivée ajoutée après la coupure. Les 896 contrastes par ligne réutilisent des cas. Ils n’ont pas valeur d’échantillon indépendant.

**Lorsque les trois autres libertés sont présentes**, le tracé libre donne 6 améliorations et un cas réalisable supplémentaire sur 112 demandes. Le report initial limité à 29 jours n’ajoute alors aucun gain. Les pauses donnent une amélioration et un cas supplémentaire. L’horizon complet donne deux cas supplémentaires. Le gain attribuable au tracé dépend donc du calendrier. Étendre aussi le départ au-delà de 29 jours jusqu’à la référence de B1 donne un cas réalisable supplémentaire et une amélioration. L’[essai interrompu](01_Journal.md) explique la distinction de périmètre.

### Ex æquo et conclusions historiques

Inverser l’ordre des arcs avec le moteur de référence donne exactement les [mêmes 87 représentants](temoins_alternatifs.csv). Ce test seul serait insuffisant pour établir leur unicité. Un [autre calcul](ex_aequo.py) conserve deux préfixes distincts lorsqu’ils existent à date et exposition égales. Il retrouve et rejoue **deux séquences d’étapes distinctes pour chacun des 87 couples** sur le graphe avant élagage de dominance. Les [174 témoins](doubles_temoins.csv) diffèrent aussi dans leur séquence de segments fins pour 76 des 87 paires. Dans les onze autres paires, la différence de découpage suffit à expliquer les deux tracés enregistrés. L’existence d’autres solutions n’est pas exclue. Aucun dénombrement exhaustif des chemins équivalents n’est revendiqué.

Le verdict historique H2 reste négatif. Le test H4 sur un représentant peut dépendre du départage. La variante N3 impose une pénalité de vitesse aux liaisons moins documentées et ne fait pas disparaître ces liaisons. Les constats archivés de S1 juillet, 104 jours sous N3 et 44 points avec POWER contre 42 en base, restent distincts de la nouvelle expérience. Aucune conclusion sur un itinéraire militaire ou une impossibilité physique ne se déduit de ces calculs.
