# Le projet expliqué de bout en bout

Les chiffres cités ici proviennent de `results/key_numbers.json` (recalculé par le notebook 10).

## 1. L'idée
Peut-on dire, avec les outils de la recherche opérationnelle, si Alexandre a fait des choix « optimaux » ? Pour le
savoir, il faut (a) des données historiques fiables, (b) un modèle mathématique précis, (c) des algorithmes
validés, et (d) vérifier si les données permettent d'alimenter le modèle. Le projet fait les quatre et conclut
honnêtement.

## 2. Les deux volets, et pourquoi ils sont séparés
| | Volet historique | Volet expérimental |
|---|---|---|
| Données | réelles (Pleiades, Arrien, Plutarque, Diodore, ports, Natural Earth) | graphes **synthétiques** générés avec graine |
| Question | que documentent les sources ? | comment se comportent le modèle et les algorithmes ? |
| Où | notebooks 01–04, 09 ; `Data/raw`, `Data/processed` | notebooks 05–08 ; `Data/benchmarks`, `results` |

Séparer évite l'erreur la plus grave possible : inventer des « profits » et « difficultés » pour des villes réelles
puis présenter un itinéraire calculé comme une vérité historique.

## 3. Notebook par notebook
| # | Ce qu'on fait | Résultat principal |
|---|---|---|
| 01 | collecte, SHA-256, EDA | 10 sources sur 34 obtenues (290 Mo) ; Pleiades 42 545 lieux ; fort biais de couverture vers l'est |
| 02 | intégration tracée | 25 épisodes vérifiés dans Arrien, 24 localisés ; 8/8 observations retrouvées dans leur texte |
| 03 | statut des indicateurs | P et D non mesurables de façon homogène ; C partiel (bornes inférieures) |
| 04 | Neo4j | graphe avec provenance sur chaque relation ; 0 orphelin, 0 relation sans source |
| 05 | modèle | chemin s–t tri-objectif, PLNE + MTZ ; exemple jouet vérifié à la main |
| 06 | algorithmes | PLNE = énumération ; plus courts chemins = NetworkX ; heuristiques mesurées |
| 07 | multicritère | front exact ; ε-contrainte meilleure que la somme pondérée |
| 08 | benchmark | 120 instances, 960 exécutions ; PLNE optimale 240/240 |
| 09 | analyse historique, sensibilité | à ±20 % d'incertitude, même optimum dans 75 % des cas seulement |
| 10 | synthèse | figures, catalogue, chiffres clés |

## 4. Les trois résultats à retenir
1. **Données** : la séquence des épisodes est bien documentée ; la valeur et la difficulté des villes ne le sont pas.
2. **Méthodes** : la PLNE résout exactement nos instances (jusqu'à 60 sommets) ; les heuristiques sont rapides
   mais n'atteignent l'optimum que dans 37 à 49 % des cas ; l'ε-contrainte couvre 40 % du front exact contre 17 %
   pour la somme pondérée.
3. **Conclusion** : on ne peut ni affirmer ni infirmer l'optimalité des choix d'Alexandre ; les conclusions
   d'optimalité sont instables dès que l'incertitude sur les paramètres dépasse quelques dizaines de pour cent.

## 5. Ce qui fait la rigueur du projet
* Chaque fichier brut a une empreinte SHA-256 vérifiée par un test.
* Chaque citation saisie à la main est **recherchée automatiquement** dans le texte antique (cela a corrigé une
  attribution erronée : la durée du siège de Tyr n'est pas chez Arrien).
* Les homonymes ne sont jamais résolus automatiquement.
* Chaque algorithme est validé contre une référence indépendante (énumération, NetworkX, calcul à la main).
* Les chiffres du rapport et du poster sont générés depuis les résultats, et un test vérifie leur cohérence.

## 6. Glossaire minimal
**Graphe** : sommets reliés par des arcs. **PLNE** : programme linéaire à variables entières. **NP-difficile** :
pas d'algorithme rapide connu dans le pire cas. **Dominance de Pareto** : être au moins aussi bon partout et
meilleur quelque part. **Front de Pareto** : solutions non dominées. **Hypervolume** : volume de l'espace des
objectifs dominé par un ensemble de solutions. **Heuristique** : méthode rapide sans garantie d'optimalité.
**Provenance** : indication de la source d'une donnée.
