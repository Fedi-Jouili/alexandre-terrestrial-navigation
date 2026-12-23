# C3 · Transfert spatial et stabilité des choix

La correction médiane améliore peu l’écart climatique agrégé. Le choix dépend surtout du budget et du scénario. Les incertitudes corrélées font baisser la fréquence globale des changements, tout en augmentant cette fréquence dans deux cas sur les trois où un choix existe. L’exercice reste interne, comme prévu en cas de témoin C1 non concluant.

## Accord entre produits hors de la zone d’apprentissage

Sur 241 positions, 220 disposent des températures et précipitations des deux produits pendant douze mois. L’exercice exige ces cinq variables, indépendamment de la disponibilité de la neige. Les marges sont exprimées en unités de l’indice mensuel P − 2T. WorldClim couvre 1970–2000 et utilise la moyenne des températures extrêmes. POWER couvre 2001–2025 et les précipitations journalières sont multipliées par 30,4. Une marge strictement négative désigne un mois sec.

Le [calcul des plis](hors_zone.py) réserve chaque région entière, sur tous les mois. Les limites sont 40° et 55° Est. L’apprentissage retient les longitudes au moins égales à 42° pour l’ouest, au plus égales à 38° ou au moins égales à 57° pour le centre, au plus égales à 53° pour l’est. À chaque mois, la médiane de POWER moins WorldClim calculée sur l’apprentissage est ajoutée à WorldClim dans la région réservée. Les moyennes ci-dessous pondèrent également chaque couple position–mois.

| Zone testée | Positions test / apprentissage / tampon | Couples | Écart absolu moyen brut → corrigé | Désaccords sec/humide bruts → corrigés |
|---|---:|---:|---:|---:|
| Ouest | 74 / 139 / 7 | 888 | 7,436 → 8,507 | 43 → 42 |
| Centre | 59 / 152 / 9 | 708 | 10,326 → 9,681 | 63 → 53 |
| Est | 87 / 126 / 7 | 1 044 | 10,199 → 9,650 | 98 → 91 |
| Ensemble | 220 positions testées une fois | 2 640 | 9,304 → 9,274 | 204 → 186 |

La réduction globale de l’écart moyen est de 0,030 unité. À l’ouest, il s’accroît de 1,071. Le taux de désaccord binaire passe de 7,73 % à 7,05 %. Une meilleure classification près du seuil peut coexister avec une dégradation des écarts en valeur absolue. Les deux sources diffèrent par leur période, leur résolution et leur mode de production. Ces écarts mesurent une divergence entre produits. Ils ne permettent pas d’estimer l’erreur d’un trajet antique. On conserve les [36 plis mensuels](plis_climat.csv) et le [bilan du transfert](hors_zone.json).

## Construction du stress

Le [recalcul des parcours](parcours.py) repart des polylignes du graphe fin, des dates enregistrées et des durées du [contrôle B](../NIVEAU_B/etapes_v1.csv). Chaque segment est affecté au pixel WorldClim de 10 minutes de son milieu et pondéré par sa longueur orthodromique. Le mois de départ de chaque étape détermine la fraction sèche. L’exposition de l’étape vaut sa durée multipliée par cette fraction et par 100, arrondie au centième de jour. L’attente contribue à la durée, avec exposition nulle.

Les douze fractions de chacun des 237 arcs distincts ont été contrôlées. Aucun tronçon de longueur positive n’est écarté pour données manquantes dans cet échantillon. Les **87 couples durée–exposition** ont été retrouvés avant perturbation sur 1 712 passages d’étapes. Les [parcours](verification_parcours.csv) se répartissent entre S1 (55), X1 (28) et S3 (4). Le menu S2 gelé est vide. Les options de C2 sont exclues de cette expérience afin d’isoler le changement climatique à réseau constant.

Pour chaque zone de pixel et chaque mois, les quantiles empiriques 5 et 95 % des différences POWER moins WorldClim apprises hors zone bornent une loi uniforme. On ajoute un seul écart tiré entre ces bornes à la marge WorldClim d’origine. On n’ajoute pas une seconde correction médiane. Les deux expériences emploient les mêmes bornes.

- **Indépendance** — un tirage par couple pixel–mois, soit 2 697 unités par répétition.
- **Blocs** — un quantile partagé par région, carré de 6° aligné sur zéro et saison météorologique, soit 52 unités par répétition. Décembre, janvier et février forment la même saison. Les bornes mensuelles subsistent à l’intérieur de chaque bloc.

Les trajets partageant un pixel et un mois voient la même réalisation. La [simulation](stabilite.py) utilise deux flux issus de la graine 20261221, dans l’ordre indépendance puis blocs. Il y a 2 000 répétitions pour chaque hypothèse. Les [expositions indépendantes](expositions_independant.csv) et [par blocs](expositions_blocs.csv) sont enregistrées en centièmes de jour, une ligne par réalisation et une colonne par option archivée. Les options gardent leur durée, leur calendrier, leur tracé et leur rang d’origine qui commence à zéro.

## Changement de décision

Pour chacun des 16 couples scénario–mois et des sept budgets, on retient le minimum selon la durée, l’exposition puis le rang. Le budget en centièmes vaut l’horizon en jours multiplié par le pourcentage entier. Les durées du menu sont strictement croissantes. La première option admissible est donc la meilleure. Le [contre-calcul exhaustif](contre_calcul.py) a refait la minimisation sur toutes les options pour les 448 000 comparaisons. Le rang −1 indique l’absence de solution dans le menu.

| Mesure par modèle | Indépendance | Blocs |
|---|---:|---:|
| Comparaisons | 224 000 | 224 000 |
| Deux absences | 68 000 | 68 000 |
| Apparitions d’un choix | 0 | 0 |
| Pertes de faisabilité | 12 245 | 10 463 |
| Autre choix réalisable | 9 601 | 10 295 |
| Même choix réalisable | 134 154 | 135 242 |
| Changements au total | 21 846 | 20 758 |
| Taux sur toutes les comparaisons | 9,75 % | 9,27 % |
| Taux hors doubles absences, sur 156 000 | **14,00 %** | **13,31 %** |

Les changements entre deux options peuvent porter sur l’horaire d’un même tracé. Le maintien du rang n’implique pas le maintien de l’exposition. Les 34 demandes sans choix dans les deux états comprennent les 28 demandes S2. Aucune réalisation n’a rendu une option disponible dans ces demandes.

| Cas | Comparaisons hors doubles absences par modèle | Changements indépendants | Changements par blocs |
|---|---:|---:|---:|
| S1 | 50 000 | 11 423 (22,85 %) | 11 661 (23,32 %) |
| S2 | 0 | Indéfini | Indéfini |
| S3 | 54 000 | 3 923 (7,26 %) | 2 171 (4,02 %) |
| X1, exploratoire | 52 000 | 6 500 (12,50 %) | 6 926 (13,32 %) |

La baisse totale de 1 088 changements se décompose en 1 752 de moins sur S3, 238 de plus sur S1 et 426 de plus sur X1. S3 n’offre qu’un parcours par mois. Ses pertes concernent avril et octobre à exposition autorisée nulle. Une seule maille sèche peut alors suffire à écarter un parcours. Sous l’hypothèse par blocs, moins de tirages distincts affectent ce trajet. Ce mécanisme est compatible avec les résultats et ne valide aucune structure réelle de corrélation.

| Budget en % de l’horizon | Comparaisons hors doubles absences par modèle | Changements indépendants | Changements par blocs |
|---:|---:|---:|---:|
| 0 | 12 000 | 9 667 | 6 683 |
| 25 | 24 000 | 7 223 | 9 544 |
| 40 | 24 000 | 2 959 | 2 929 |
| 50 | 24 000 | 1 997 | 1 602 |
| 55, 65 et 100 | 24 000 chacun | 0 | 0 |

À 25 %, la fréquence conditionnelle passe de 30,10 % à 39,77 %. Le sens de l’effet agrégé s’inverse. S1 en octobre au budget nul change dans 1 988 des 2 000 tirages par blocs, dont 1 971 pertes et 17 changements entre options réalisables. Les [résultats détaillés](decisions.csv), le [décompte par budget](par_budget.csv) et les [agrégats](stress.json) permettent d’isoler chaque demande.

## Portée des résultats

Les 112 demandes d’une réalisation partagent des données et des trajets. Pour mesurer le seul bruit de simulation, on calcule la proportion modifiée parmi les 112 demandes dans chaque répétition puis son écart-type divisé par la racine de 2 000. Les erreurs de Monte-Carlo du taux global sont de 0,025 et 0,035 point de pourcentage. La dispersion entre réalisations augmente avec les blocs, de 1,12 à 1,55 point. Ces mesures n’évaluent ni la représentativité des régions ni l’incertitude historique.

Le partage intégral d’un quantile dans un bloc et les bornes uniformes sont des hypothèses de sensibilité. Les fractions perturbées peuvent modifier les préférences au sein du menu. Des trajets dominés au départ, absents de ce menu, pourraient devenir préférables après changement du climat. La neige, les fermetures, l’attente et le réseau ne sont pas réoptimisés. Un rang stable au-delà de 55 % dans cette expérience n’établit aucune garantie universelle.
