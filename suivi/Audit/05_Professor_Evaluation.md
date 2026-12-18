# 05 — Évaluation de type professeur

> **Avertissement.** Cette évaluation est **indicative**. Elle applique un barème construit pour l'audit et
> explicité ci-dessous ; elle **ne remplace pas le barème officiel du professeur**, qui peut pondérer très
> différemment la problématique, le poster ou l'oral. L'évaluateur est aussi l'auteur du travail évalué : les
> chiffres ont été recalculés indépendamment (`02_Complete_Scientific_Audit.md`, §14), mais le jugement global
> reste exposé à ce biais.

## 1. Barème utilisé

Dix-huit dimensions notées sur 20, regroupées en huit blocs pondérés. Les poids reflètent ce qu'un cours de
recherche opérationnelle attend en priorité : modélisation et méthodes (40 %), puis problématique et données.

| Bloc | Poids | Dimensions (moyenne simple à l'intérieur du bloc) |
|---|---|---|
| B1 Problématique | 15 % | pertinence de la problématique, originalité, cohérence globale |
| B2 Données | 15 % | sources et qualité des données, analyse exploratoire |
| B3 Modélisation | 20 % | rigueur mathématique, optimisation multicritère |
| B4 Méthodes et résultats | 20 % | algorithmes, protocole expérimental, validité des conclusions |
| B5 Graphes | 10 % | théorie des graphes, Neo4j |
| B6 Histoire | 5 % | validité historique |
| B7 Ingénierie | 5 % | qualité du code, reproductibilité |
| B8 Communication | 10 % | rapport, poster, documentation |

## 2. Notes par dimension

| Dimension | Note | Points forts vérifiés | Ce qui retient la note | Problèmes |
|---|---|---|---|---|
| Pertinence de la problématique | **11** | question historique réelle, résultat négatif honnête | le titre promet un test que le projet ne fait pas ; la reformulation n'est pas assumée | P0-01 |
| Originalité | **13** | sujet peu traité ; croisement données historiques tracées / RO multicritère | littérature non positionnée ; modèle standard (OP tri-objectif) | P2-11 |
| Cohérence globale | **12** | chiffres rapport–poster–résultats testés automatiquement | rupture titre ↔ conclusion ; incohérences de documentation | P0-01, P2-06, P2-02 |
| Sources et données | **13** | SHA-256, provenance ligne par ligne ; effectifs Pleiades et citations recalculés à l'identique | aucune donnée sur P et D (normal) ; filtre temporel large ; licences non vérifiées ; table mal nommée | P2-07, P2-09, P2-10, P2-19 |
| Analyse exploratoire | **12** | mesurabilité des critères examinée une à une (fonde la conclusion) | entités non ponctuelles traitées comme des sites ; exemple extrême présenté comme typique | P2-08, P2-17 |
| Rigueur mathématique | **14** | PLNE + MTZ correcte (preuve), validée 20/20 contre l'énumération ; ablation MTZ | adéquation du modèle à la campagne non discutée ; normalisation non définie dans le rapport | P1-06, P2-06, P3-06 |
| Optimisation multicritère | **14** | fronts exacts (15/15 recalculés), hypervolume (0,03 %), points non supportés trouvés par ε | « ε atteint tout le front » ; grille ε oracle ; écart de la somme pondérée mal attribué | P1-05, P2-03, P2-04 |
| Algorithmes | **12** | implémentations correctes, solutions toutes admissibles | heuristiques inutiles à cette échelle ; voisinage sans réordonnancement ; recuit lancé une fois | P2-01, P2-02 |
| Protocole expérimental | **11** | plan factoriel, graines, journal de configuration, reproduction exacte | deux problèmes de nature différente agrégés ; scénario dégénéré ; pas d'intervalles | P1-02, P2-12 |
| Validité des conclusions | **12** | chiffres exacts et reproductibles | trois conclusions non étayées ou fausses : corrélation, « incertitude réaliste », « tout le front » | P1-03, P1-04, P1-05 |
| Théorie des graphes | **11** | graphe orienté bien défini ; Dijkstra validé ; composantes calculées | peu de théorie des graphes mobilisée au-delà du modèle ; graphe historique des alternatives non défini | P1-06 |
| Neo4j | **10** | schéma propre, contraintes, import idempotent | sous-exploité (aucune requête réellement graphe) ; contrôle de provenance trompeur ; écarts non journalisés | P1-07, P2-15, P2-16 |
| Validité historique | **14** | chronologie conforme ; datations attiques conservées ; aucune confusion Rome/Alexandre ; limites des sources exposées | Babylone visitée deux fois non relevée ; dépendance quasi exclusive à Arrien | P1-06, P2-08 |
| Qualité du code | **14** | modulaire, documenté, sans secret, notebooks générés par scripts, 33 tests | tests absents pour ε-contrainte, sensibilité, import Neo4j | P3-05 |
| Reproductibilité | **13** | **reproduction exacte** dans une copie propre : pipeline, benchmark complet, fronts, notebooks 05–09 | `requirements.txt` incomplet ; dépendance au notebook 01 ; pas de Git ; fichiers `quick` périmés | P1-01, P2-18, P2-19, P3-02 |
| Rapport | **12** | complet, compilé proprement, chiffres testés | formulations excessives (7 lignes) ; revue mince ; bibliographie mal rendue | P1-03/04/05/07, P2-11, P3-01 |
| Poster | **11** | structure claire, palette cohérente, chiffres testés | ni références ni auteurs ; figures illisibles à l'impression ; deux formulations excessives | P1-08, P2-13 |
| Documentation | **13** | six documents exacts, réponses de soutenance utiles | chiffres saisis à la main ; Q14 reprend l'erreur P1-04 ; 10 questions par notebook absentes | P3-03, P2-14 |

## 3. Calcul

| Bloc | Poids | Moyenne du bloc | Contribution |
|---|---|---|---|
| B1 | 0,15 | (11 + 13 + 12) / 3 = 12,00 | 1,80 |
| B2 | 0,15 | (13 + 12) / 2 = 12,50 | 1,88 |
| B3 | 0,20 | (14 + 14) / 2 = 14,00 | 2,80 |
| B4 | 0,20 | (12 + 11 + 12) / 3 = 11,67 | 2,33 |
| B5 | 0,10 | (11 + 10) / 2 = 10,50 | 1,05 |
| B6 | 0,05 | 14,00 | 0,70 |
| B7 | 0,05 | (14 + 13) / 2 = 13,50 | 0,68 |
| B8 | 0,10 | (12 + 11 + 13) / 3 = 12,00 | 1,20 |
| **Total** | 1,00 | | **≈ 12,4 / 20** |

**Fourchette plausible : 11,5 à 13,5.** Un professeur qui pondère fortement la problématique (B1 à 25 %) ou qui
découvre P1-02 en ouvrant le CSV descend vers 11,5 ; un professeur qui valorise surtout la rigueur et la
reproductibilité monte vers 13,5.

### Projection après corrections (mêmes poids)

| Scénario | Notes modifiées (hypothèses) | Total |
|---|---|---|
| Actuel | — | **≈ 12,4** |
| Après l'étape 1 du plan (P0 + P1) | pertinence 14, cohérence 14, rigueur 15, multicritère 15, protocole 13, validité 14, Neo4j 11, reproductibilité 15, rapport 14, poster 13 | **≈ 13,4** |
| Après les étapes 1 et 2 | en plus : données 14, EDA 13, originalité 14, algorithmes 13, protocole 14, graphes 12, Neo4j 13, histoire 15, rapport 15, poster 15, documentation 15 | **≈ 14,1** |

**Plafond réaliste ≈ 14–15.** Il tient à deux limites de fond qui ne disparaissent pas avec les corrections : la
question initiale reste sans réponse positive (le résultat est méthodologique), et Neo4j reste un registre plutôt
qu'un outil d'analyse. Aller au-delà demanderait une contribution nouvelle (par exemple, optimisation robuste avec
paramètres par intervalles, évoquée dans les perspectives) ; je ne la recommande pas avant la présentation.

## 4. Appréciation générale (style jury)

*Professeur de recherche opérationnelle.* « Le modèle est juste et bien validé, la chaîne est reproductible au bit
près, c'est rare. Mais votre benchmark mélange un problème trivial et un problème difficile, et vous en tirez une
explication causale qui ne tient pas. Les heuristiques ne servent à rien à n = 60. »

*Historien de l'Antiquité.* « Les données sont tracées avec un soin remarquable et la chronologie est juste. En
revanche, votre modèle impose un chemin élémentaire alors qu'Alexandre revient à Babylone ; et je ne vois pas d'où
vient votre “incertitude réaliste”. »

*Méthodologue.* « Le résultat négatif est le vrai apport, mais le titre annonce le contraire. Assumez-le : “à
quelles conditions peut-on juger l'optimalité d'une campagne antique ?” est une bonne question, à laquelle vous
répondez. »

---

## 5. Réponses aux quinze questions finales

**1. Notre projet répond-il réellement à sa problématique ?**
À la problématique **initiale**, non : aucune partie ne confronte le modèle aux choix d'Alexandre, et ce n'est pas
possible sous les contraintes du cahier des charges (pas de P, D, C sur des villes réelles ; pas d'itinéraires
alternatifs). À la problématique **reformulée** (conditions de données d'un jugement d'optimalité), oui en
partie : la non-mesurabilité de P et D est solidement établie (notebook 03) ; l'instabilité des conclusions
d'optimalité est démontrée **sur le modèle**, conditionnellement à un niveau d'incertitude supposé (P1-04). La
reformulation n'est pas reportée dans le titre, le §3 et le poster (P0-01).

**2. Est-il scientifiquement crédible ?**
Oui pour ses composants : données tracées et recalculées à l'identique, modèle prouvé et validé, résultats
reproduits exactement. Non, aujourd'hui, pour quatre conclusions écrites : effet de la corrélation (P1-03),
« incertitude réaliste » (P1-04), « tout le front » (P1-05), « zéro relation sans provenance » (P1-07). Ces
défauts sont des défauts de **formulation**, corrigeables sans nouveau calcul.

**3. Le modèle mathématique est-il correct ?**
Oui. Tout chemin élémentaire s–t est admissible et aucun sous-tour n'est possible (preuve au §6.1 de l'audit) ; la
PLNE concorde avec l'énumération sur 20 instances sur 20 ; l'ablation montre des sous-tours sur 18 instances sur
30 sans MTZ. Deux réserves : son **adéquation** à la campagne n'est pas discutée (Babylone visitée deux fois,
destination non fixée, décisions séquentielles : P1-06), et la normalisation de la somme pondérée rend un des deux
scénarios dégénéré (P1-02), ce qui relève du protocole, pas du modèle.

**4. Les données sont-elles suffisamment fiables ?**
Pour ce qu'elles mesurent (lieux, séquence, dates conventionnelles, citations), oui : tout a été retrouvé ou
recalculé. Pour l'objet de la problématique, il n'existe **aucune** donnée de P ou de D, ce que le projet établit
correctement. Réserves : 10,8 % des lieux de contexte sont datés trop largement (P2-07), 6 épisodes sont localisés
par une entité étendue (P2-08), la table « économique » ne l'est pas (P2-09).

**5. Les résultats sont-ils vérifiables ?**
Oui, et c'est le point le plus fort : dans une copie propre, pipeline, benchmark complet (960 exécutions, 1 397
points de fronts), ablation MTZ et sensibilité ont été régénérés **à l'identique**. Seule réserve importante :
`requirements.txt` incomplet (P1-01), qui empêche aujourd'hui un tiers de relancer sans aide.

**6. Neo4j est-il correctement exploité ?**
Correctement **implémenté** (schéma, contraintes, index, import idempotent), mais **sous-exploité** : aucune
requête n'exploite la structure de graphe au-delà de jointures simples, l'optimisation n'utilise pas la base, et
le contrôle de provenance est trompeur (23 relations « inconnue » non comptées). Son rôle réel — registre de
provenance interrogeable — est légitime mais doit être assumé (P2-16, P1-07, P2-15).

**7. Quelles sont les trois plus grandes faiblesses ?**
1. La problématique initiale n'est pas traitée et le titre promet un test qui n'existe pas (P0-01).
2. Des conclusions plus fortes que les preuves : scénario dégénéré agrégé et effet de corrélation mal expliqué
   (P1-02, P1-03), « incertitude réaliste » (P1-04), « tout le front » (P1-05).
3. L'écart entre le modèle et la campagne réelle n'est pas discuté (P1-06), alors qu'il est l'argument le plus fort
   en faveur de la conclusion du projet.

**8. Quelles sont ses trois principales contributions ?**
1. Un registre historique tracé et vérifiable : 25 épisodes référencés à Arrien, 8 observations retrouvées mot
   pour mot, 9 040 lieux Pleiades filtrés de façon reproductible, provenance SHA-256, graphe de provenance.
2. Une chaîne d'optimisation tri-objectif correcte et validée : PLNE prouvée, fronts exacts, hypervolume, test de
   supportabilité, benchmark reproductible au bit près.
3. Un résultat négatif argumenté : les sources ne permettent pas de mesurer P et D de façon homogène, et les
   conclusions d'optimalité du modèle sont sensibles aux paramètres. C'est une réponse quantifiée, sur le modèle,
   à la question « à quelles conditions peut-on juger l'optimalité d'une campagne antique ? ».

**9. Quelles parties sont inutilement complexes ?**
* Trois heuristiques dont un recuit simulé, alors que la PLNE résout toutes les instances (n ≤ 60) en moins de
  10 s (P2-01).
* L'import de 9 040 lieux et 30 161 relations de période dans Neo4j, alors que l'analyse n'utilise que 24 lieux et
  25 épisodes, et qu'aucune requête n'exploite ce volume (P2-16).
* 210 Mio de données téléchargées et jamais lues (AWMC, archive SIG Pleiades, textes grecs) (P2-19).
* La somme pondérée par recherche locale dans la comparaison des fronts, qui n'apporte rien de plus que la
  somme pondérée exacte.

**10. Quelles parties doivent être développées davantage ?**
* La validité du modèle face à la campagne (P1-06) et la largeur des fronts (P2-05) : ce sont les arguments de la
  conclusion.
* L'analyse du benchmark par problème, avec intervalles de confiance (P1-02, P2-12).
* La revue de littérature et le positionnement (P2-11).
* La variabilité du recuit, si les heuristiques sont conservées (P2-02).

**11. Quelles erreurs risquent d'être détectées immédiatement par le professeur ?**
* Le titre « Le conquérant optimal ? » face à la conclusion « ni affirmer ni infirmer » (P0-01).
* « L'ε-contrainte atteint tout le front » à côté de « couverture 40,2 % » sur le poster (P1-05).
* `pip install -r requirements.txt` suivi d'un `ModuleNotFoundError: pulp` (P1-01).
* Des scores optimaux négatifs et un glouton « optimal » une fois sur deux parce que l'optimum est le plus court
  chemin (P1-02).
* Un poster sans références ni auteurs (P1-08).
* « Incertitude réaliste » sans source (P1-04).
* « Micha\l » et « A. B.. » dans la bibliographie (P3-01).

**12. Le rapport et le poster sont-ils prêts ?**
Non, pas encore. Techniquement, oui : ils compilent sans erreur et tous leurs chiffres sont exacts et testés. Mais
le rapport contient sept formulations à corriger et une problématique non alignée sur sa conclusion ; le poster
n'a ni références ni auteurs, et deux de ses figures sont illisibles à l'impression. Étape 1 du plan :
≈ 6 h 30 de travail, plus la régénération.

**13. Quelle note le projet mérite-t-il actuellement, selon ton barème ?**
**≈ 12,4/20** (fourchette 11,5–13,5), selon le barème indicatif du §1. Cette note ne remplace pas le barème
officiel du professeur.

**14. Quelles corrections permettraient d'améliorer significativement cette note ?**
Par ordre de rendement : (1) assumer la problématique reformulée (P0-01) ; (2) présenter le benchmark par problème
et corriger l'interprétation de la corrélation (P1-02, P1-03) ; (3) corriger les formulations P1-04, P1-05, P1-07 ;
(4) ajouter la discussion de validité du modèle (P1-06) ; (5) compléter `requirements.txt` (P1-01) ; (6) poster :
références, auteurs, polices (P1-08, P2-13). Ensemble : ≈ +1 point (≈ 13,4). Avec l'étape 2 (intervalles, recuit,
littérature, rôle de Neo4j) : ≈ 14,1.

**15. Si tu devais présenter ce projet demain, que modifierais-tu en priorité ?**
1. Le titre et le §3 : présenter la question initiale comme point de départ, montrer pourquoi elle n'est pas
   testable, et défendre la question reformulée (P0-01, option A).
2. Les quatre phrases fausses ou non étayées (P1-03, P1-04, P1-05, P1-07), dans le rapport et sur le poster.
3. Un tableau des taux d'optimum par problème, avec la part d'optima égaux au plus court chemin (P1-02).
4. Le poster : références et noms (que vous devez me fournir).
5. `requirements.txt`.
6. À l'oral : préparer la réponse sur Babylone et le chemin élémentaire (P1-06) et sur le rôle de Neo4j (P2-16).

Je **ne** ferais **pas** pour demain : le filtre temporel Pleiades (P2-07, cascade sur tous les effectifs), la
grille ε indépendante (P2-03), un nouveau mouvement de voisinage (P2-01, option).
