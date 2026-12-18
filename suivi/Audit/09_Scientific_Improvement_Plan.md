# 09 — Plan d'amélioration scientifique

> Document de diagnostic et de stratégie, rédigé le 2026-12-11 **avant toute modification**. Aucun fichier existant
> du projet n'a été modifié. Les calculs exploratoires cités ont été exécutés dans un répertoire temporaire, hors du
> projet, à partir du code et des instances existants. Les décisions méthodologiques de la section 10 attendent
> votre validation, une par une.
>
> **Mise à jour du 2026-12-11 — DM1 validée** (option D, titre conservé, problématique et sous-questions Q1–Q4 du
> §4). Exigences ajoutées à la validation : §12. Correction d'analyse : la dégénérescence de la pondération égale
> est structurelle (§5, S3). Protocole proposé pour DM2 : `10_DM2_Experimental_Protocol.md`. Suivi :
> `08_Correction_Tracking.md`.

## Sommaire

1. Ce qui a été réexaminé et nouveaux constats
2. Diagnostic approfondi de P0-01
3. Comparaison des options A, B, C et d'une option D
4. Problématique définitive proposée
5. Améliorations scientifiques proposées (S1–S9)
6. Ce qui ne sera pas fait, et pourquoi
7. Traitement des 35 problèmes et des nouveaux constats
8. Dépendances entre les corrections
9. Valeur académique : ce qui sépare le projet actuel d'un excellent projet
10. Décisions méthodologiques à valider
11. Effort, risques et calendrier
12. Exigences ajoutées lors de la validation de DM1

---

## 1. Ce qui a été réexaminé et nouveaux constats

**Réexaminé** : générateur d'instances (`src/optimization/instance.py`), formulation (`exact.py`), heuristiques,
benchmark et ses 960 exécutions, fronts, analyse de sensibilité (`tools/build_nb09.py`), tables traitées
(épisodes, observations), textes antiques bruts (`Data/raw/historical_texts/`), grille de mesurabilité du notebook
03, `suivi/PROJECT_PLAN.md`, `suivi/PROJECT_STATUS.md`, dossier `suivi/Audit/` complet, état du conteneur Neo4j. `CLAUDE.md`
n'existe pas.

**Nouveaux constats** (absents du premier audit, vérifiés) :

| ID | Constat | Preuve |
|---|---|---|
| N-01 | Le paramètre « corrélation » du générateur est un **coefficient de mélange**, pas un coefficient de corrélation : D = c·P + (1 − c)·U. La corrélation de Pearson réelle vaut c / √(c² + (1 − c)²) : **0,92 pour « 0,7 »**, 0,71 pour « 0,5 ». Tous les textes qui parlent de « corrélation 0,7 » sont inexacts. | `instance.py` l. 91 ; mesuré sur les 60 instances à c = 0,7 du benchmark : Pearson moyen 0,916 (théorique 0,919) |
| N-02 | L'analyse de sensibilité du notebook 09 utilise la **même pondération égale dégénérée** que le benchmark (P1-02) : ses taux de « même solution » (93,7 → 48,0 %) portent en partie sur des optima égaux au plus court chemin. | `tools/build_nb09.py` : `Scalarization(1, 1, 1, ΣP, ΣD, n·C̄)` |
| N-03 | Les textes antiques déjà téléchargés sont **très sous-exploités** : 8 observations extraites, alors que la traduction d'Arrien contient 47 mentions de stades, environ 60 durées en jours, 11 en mois, environ 85 formules de pertes et 66 effectifs chiffrés ; Diodore XVII : 27 stades, 84 « jours », 24 « mois », 54 grands nombres ; Plutarque : 48 « jours », 16 « mois ». Le notebook 03 l'admet (« pertes humaines : non extraites » ; « durée de marche : non extrait systématiquement »). | comptages par expressions régulières sur `gutenberg_46976.txt`, `diodorus_xvii_*_thayer.html`, `tlg0007.tlg047.perseus-eng2.xml` (comptages bruts, à trier : tous ne concernent pas un épisode) |
| N-04 | Neo4j : les données sont dans un volume Docker nommé (`ro_neo4j_data`) ; `RO/neo4j/data/` est donc bien un résidu d'un ancien montage. Les ports 7474 et 7687 sont publiés sur **toutes les interfaces** (`0.0.0.0`). | `docker inspect ro-neo4j` (lecture seule) |
| N-05 | Précision sur P2-05 : la part moyenne de chemins Pareto-optimaux par instance est de **61 %** à n = 9, 17 % à n = 11 et 3,1 % à n = 13 (le premier audit citait un rapport de médianes, 40 %). | `results/front_quality_raw.csv` |

---

## 2. Diagnostic approfondi de P0-01

La rupture entre le volet historique et le volet RO a **trois causes**, qu'il faut distinguer, car elles n'appellent
pas le même remède.

1. **Cause épistémique (non corrigeable)** : P et D ne sont pas observés dans les sources (notebook 03). Les
   paramètres du modèle ne sont pas identifiables pour la campagne réelle.
2. **Cause normative (choix assumé)** : le projet s'interdit d'attribuer des paramètres à des villes réelles et de
   produire des itinéraires alternatifs. La comparaison « route observée / route optimale » est donc exclue.
3. **Cause méthodologique (corrigeable, et c'est la vraie erreur)** : le volet RO a été conçu comme une **étude
   d'algorithmes** (quelle méthode résout le mieux le problème ?) alors que la problématique appelle une **étude de
   la question** (que peut établir un test d'optimalité ?). Les instances synthétiques ne sont justifiées par
   rien de lié à la question, et la métrique principale (taux d'optimum des heuristiques) n'y répond pas.

**Conséquence décisive** : les causes 1 et 2 interdisent de *répondre* à la question sur les données réelles, mais
elles n'interdisent pas d'étudier, sur des instances abstraites, **à quelles conditions la question devient
répondable**. Le volet RO peut donc traiter le sujet sans attribuer aucun paramètre à une ville réelle. C'est la clé
du rapprochement.

**Pilote exploratoire** (hors projet ; 15 instances du benchmark de fronts, 20 décideurs simulés par instance et
par niveau de bruit ; à confirmer par une expérience complète). Un « décideur optimisateur » choisit le chemin
optimal pour une pondération tirée au hasard ; un « décideur aléatoire » choisit un chemin au hasard. L'analyste
observe le chemin et des paramètres bruités à ±ε, puis teste l'optimalité :

| n | chemins (médiane) | chemin aléatoire jugé Pareto-optimal | jugé optimal pour une pondération | optimisateur reconnu (Pareto), ε = 0,5 | région de pondérations compatibles (médiane) |
|---|---|---|---|---|---|
| 9 | 50 | **60 %** | 19 % | 97 % | 39 % du simplexe |
| 11 | 395 | 21 % | 6 % | 87 % | 43 % |
| 13 | 5 840 | 3 % | 0 % | 82 % | 22 % |

Lecture : (i) sur un petit graphe, le test de Pareto déclare « optimal » un itinéraire choisi au hasard dans 60 % des
cas : il ne prouve rien ; (ii) son pouvoir discriminant dépend du **nombre d'alternatives**, que l'on ne connaît pas
pour la campagne réelle ; (iii) même avec des données parfaites, un itinéraire unique laisse compatible une région
médiane de 20 à 40 % des pondérations : les **préférences** du décideur sont mal identifiées. Ces trois résultats
répondent directement, et quantitativement, à « Le conquérant optimal ? ».

---

## 3. Comparaison des options

| | A — Reformulation | B — Enrichissement historique | C — Intégration (votre formulation) | **D — Testabilité de l'optimalité (proposée)** |
|---|---|---|---|---|
| Idée | assumer la question des conditions | exploiter davantage les sources, de façon descriptive | combiner problématique, données, identifiabilité, robustesse, articulation | C, organisée autour d'**une** question RO centrale : *un test d'optimalité peut-il conclure, et à quelles conditions ?* |
| Ce que la RO démontre | inchangé (performance d'algorithmes) | inchangé | robustesse, identifiabilité | puissance et faux positifs des tests d'optimalité ; identifiabilité des pondérations ; seuils de précision requis |
| Lien histoire ↔ RO | rhétorique | descriptif | présent mais diffus | **quantitatif** : conditions mesurées en RO confrontées aux données mesurées dans les sources |
| Avantages | rapide, honnête | données réelles mieux exploitées ; incertitude documentaire mesurable | complet | contribution originale ; réutilise presque tout l'existant (énumération, fronts, supportabilité, PLNE, heuristiques) ; répond au titre sans attribuer de paramètres à des villes réelles |
| Insuffisances | aucune contribution nouvelle ; la RO reste déconnectée | ne relie pas la RO au sujet ; risque de dériver vers une étude historique | risque de « patchwork » d'analyses sans fil conducteur | demande une expérience nouvelle (S5) et un benchmark corrigé (S3) ; pilote seulement exploratoire à ce stade |
| Effort | ≈ 1 h | ≈ 6 h | ≈ 30 h | ≈ 35–45 h (C et D se recouvrent largement) |
| Effet attendu sur la note | faible | moyen | moyen à fort | **fort** sur pertinence, originalité, validité |

**Recommandation : option D**, qui est votre option C rendue cohérente par une question centrale. Elle contient le
meilleur de A (honnêteté de la question), de B (exploitation ciblée des sources, limitée à ce qui sert la
confrontation) et de C (identifiabilité, robustesse, justification des instances).

---

## 4. Problématique définitive proposée

**Titre conservé** : *Alexandre le Grand — Le conquérant optimal ?*

**Évaluation de votre formulation** : « Dans quelle mesure la théorie des graphes et l'optimisation multicritère
permettent-elles d'analyser les compromis entre valeur économique, difficulté historique et coût de déplacement
dans le contexte des conquêtes d'Alexandre le Grand, et quelles sont les limites d'une telle modélisation ? »

* *Points forts* : garde les trois dimensions ; met la RO au centre ; annonce les limites.
* *Ce qu'elle promet de trop* : « analyser les compromis… dans le contexte des conquêtes » laisse attendre une
  analyse des compromis **réels** d'Alexandre, que le projet ne peut pas faire (P et D non observés, contraintes
  éthiques du projet).
* *Ce qui manque* : « dans quelle mesure » est vague ; toute réponse convient ; on ne sait pas ce qui serait
  démontré ni comment.

**Formulation proposée** :

> *À quelles conditions la théorie des graphes et l'optimisation multicritère permettent-elles de tester si un
> itinéraire historique résulte d'un compromis optimal entre valeur, difficulté et coût de déplacement — et les
> sources sur la campagne d'Alexandre (334–323 av. J.-C.) satisfont-elles ces conditions ?*

Variante plus proche de la vôtre : *Dans quelle mesure la théorie des graphes et l'optimisation multicritère
permettent-elles de tester l'hypothèse d'un compromis optimal entre valeur, difficulté et coût dans les choix
d'Alexandre le Grand, et à quelles conditions de données ce test devient-il concluant ?*

**Sous-questions** (structure du rapport) :

| # | Sous-question | Volet | Réponse attendue (forme) |
|---|---|---|---|
| Q1 | Que documentent réellement les sources sur les trois dimensions, et avec quelle incertitude ? | histoire | matrice de disponibilité ; dispersion inter-sources mesurée |
| Q2 | Que signifie « optimal » pour un choix tri-objectif, et quelles solutions un critère donné peut-il rationaliser ? | RO, théorie | dominance, points supportés / non supportés, régions de pondérations |
| Q3 | À quelles conditions (alternatives, précision des paramètres, nombre de décisions observées, type de décideur) un test d'optimalité est-il discriminant ? | RO, expérience | puissance, faux positifs, seuils de précision |
| Q4 | Ces conditions sont-elles réunies pour la campagne d'Alexandre ? | confrontation | réponse argumentée, dimension par dimension |

Le point d'interrogation du titre est respecté : la réponse n'est pas présupposée, et elle peut être différenciée
(par exemple, « non pour la valeur et la difficulté, partiellement pour le coût »).

---

## 5. Améliorations scientifiques proposées

Chaque amélioration répond à une question précise ; l'ordre est celui des dépendances.

### S1 — Matrice de disponibilité et d'identifiabilité des paramètres (Q1, Q4)

* **Question** : pour chaque épisode et chaque dimension, l'information est-elle observée, indirecte,
  divergente ou absente, et selon quelle source ?
* **Méthode** : étendre la grille du notebook 03 (13 indicateurs × statut) en une matrice **épisode × indicateur ×
  source × statut** (25 épisodes), produite par une requête Cypher sur le graphe de provenance (S7) et vérifiée par
  un test. Une absence reste une absence : jamais une valeur nulle.
* **Résout** : P0-01 (pilier données), P2-09, P3-04 ; donne à Neo4j un rôle analytique (P2-16).

### S2 — Observations quantitatives multi-sources et incertitude documentaire mesurée (Q1, Q4)

* **Question** : quelle est l'incertitude **mesurée** des quantités que les sources rapportent sur les épisodes ?
  (Elle remplace l'« incertitude réaliste » non étayée, P1-04.)
* **Méthode** : extraire des textes **déjà téléchargés** les quantités rattachées aux 25 épisodes : durées de siège,
  durées de marche, distances en stades, effectifs et pertes rapportés. Chaque valeur est accompagnée de sa phrase
  exacte, retrouvée automatiquement dans le texte brut (comme les 8 observations actuelles). On mesure ensuite la
  **dispersion inter-sources** pour les quantités rapportées par au moins deux auteurs (rapport max/min,
  désaccords), et on compare les distances en stades aux distances orthodromiques lorsque les deux extrémités sont
  localisées (la longueur du stade est elle-même incertaine : elle sera traitée comme un intervalle).
* **Garde-fous** : statistiques **descriptives** sur des événements passés ; aucun score de « difficulté » par
  ville, aucun classement, aucun itinéraire alternatif ; les chiffres antiques (pertes, effectifs) sont présentés
  comme des affirmations des sources, pas comme des faits.
* **Résout** : P1-04 (sur le fond), N-03, une partie de P2-10 (attribution des traductions).

### S3 — Refonte du benchmark (Q3, prérequis de S4 et S5)

* **Cause mathématique de la dégénérescence** (à démontrer dans le rapport) : avec les échelles ΣP, ΣD et des poids
  égaux, la contribution d'un sommet visité vaut P_i/ΣP − D_i/ΣD, d'espérance ≈ 0 ; tout détour a un coût
  strictement positif. L'optimum n'inclut un sommet que si sa contribution dépasse son coût de détour. Comme
  D − P = (1 − c)(U − P), l'écart-type de cette contribution est proportionnel à (1 − c) : il est divisé par
  ≈ 3,3 à c = 0,7. Les sommets rentables deviennent rares et l'optimum tend vers le plus court chemin (73 % des
  cas à c = 0,7). L'Orienteering, lui, ignore D (w_D = 0) : l'effet de la corrélation y est nul, comme observé.
* **Correction d'analyse (2026-12-11)** : la dégénérescence est **structurelle**, pas un effet de normalisation.
  Vérifié sur 30 instances par cellule : avec la normalisation idéal–nadir, la part d'optima égaux au plus court
  chemin est même légèrement plus élevée (40–80 %) qu'avec ΣP/ΣD/n·C̄ (30–80 %). Changer de normalisation ne
  suffit donc pas ; la trivialité doit être traitée par le choix des problèmes testés et par la stratification
  (voir `10_DM2_Experimental_Protocol.md`).
* **Corrections** :
  1. générateur paramétré par la **corrélation de Pearson cible** ρ (coefficient de mélange calculé à partir de
     ρ) et étiquettes corrigées (N-01) ;
  2. normalisation **idéal–nadir** (standard en décision multicritère, Ehrgott 2005, déjà cité) adoptée pour sa
     clarté et documentée (P2-06), **sans la présenter comme un remède** à la dégénérescence ;
  3. indicateur de trivialité enregistré pour chaque exécution (optimum = plus court chemin ; part de profit
     collectée) et analyse **par classe** : triviales / non triviales (P1-02) ;
  4. analyse statistique **appariée** (toutes les méthodes sur les mêmes instances) : intervalles de Wilson,
     test de McNemar entre méthodes, régression logistique des facteurs (n, ρ, densité, problème, méthode) pour
     séparer leurs effets (P1-03, P2-12) ;
  5. recuit : 10 graines par instance (P2-02) ;
  6. heuristiques présentées pour ce qu'elles sont à cette échelle (points de comparaison), et réutilisées en S5
     comme **modèles de décideur à rationalité limitée** (P2-01) ;
  7. anciens résultats **archivés** (`results/archive_v1/`), jamais supprimés ; document de comparaison ancien /
     nouveau protocole, avec les conclusions abandonnées.

### S4 — Espace des pondérations, supportabilité et stabilité du front (Q2)

* **Question** : quelles solutions chaque critère peut-il atteindre, et avec quelle stabilité ?
* **Méthode** : décomposition du simplexe des pondérations en régions d'optimalité (instances énumérables) ; part
  de points supportés et non supportés ; ε-contrainte avec une grille **indépendante** du front exact (table des
  gains) ; stabilité du front et de la solution sous perturbation, recalculée avec la normalisation corrigée (N-02).
* **Résout** : P1-05 (avec une démonstration : l'ε-contrainte atteint les points non supportés, mesuré), P2-03,
  P2-04, P2-05.

### S5 — Testabilité de l'hypothèse d'optimalité (Q3) — cœur de la contribution

* **Question** : un observateur qui connaît l'itinéraire et des paramètres imprécis peut-il distinguer un décideur
  optimisateur d'un décideur myope ou aléatoire ? À quelle précision des paramètres, avec combien d'alternatives,
  avec combien de décisions observées ?
* **Décideurs simulés** : optimisateur par somme pondérée (pondérations tirées sur le simplexe) ; optimisateur par
  ε-contrainte (peut choisir des solutions non supportées) ; **décideur myope séquentiel** (choisit à chaque étape
  la meilleure ville suivante, modèle de rationalité limitée au sens de Simon, 1955) ; décideur aléatoire.
* **Tests d'optimalité** : efficacité de Pareto ; rationalisabilité par somme pondérée (programme linéaire
  d'**optimisation inverse** : existe-t-il des pondérations rendant l'itinéraire optimal ? Ahuja et Orlin, 2001 ;
  Chan, Mahmood et Zhu, 2025) ; distance au front.
* **Facteurs** : taille et densité du graphe (nombre d'alternatives), ρ, bruit ε sur les paramètres, nombre de
  décisions observées (segments).
* **Mesures** : puissance, taux de faux positifs, aire de la région de pondérations compatibles (identifiabilité des
  préférences), **seuil de précision** au-delà duquel le test cesse d'être concluant.
* **Ce que cela apporte** : une réponse quantitative à « Le conquérant optimal ? » sous la forme « voici ce qu'il
  faudrait savoir pour trancher » ; un rôle scientifique pour les heuristiques ; une prise en compte du caractère
  séquentiel des décisions (P1-06).
* **Coût de calcul** : faible (énumération à n ≤ 13 ; le pilote a tourné en moins de 2 minutes).

### S6 — Validité du modèle (Q2, Q4)

* Tableau des hypothèses (chemin élémentaire, destination fixée, statique, graphe des alternatives donné) et des
  écarts constatés (Babylone visitée en 331 et en 323 ; pas de destination fixée ; décisions séquentielles).
* Formulation par **graphe d'événements** (un sommet par passage daté, et non par lieu), qui lève l'objection du
  chemin élémentaire : présentée comme une discussion formelle, sans nouvelle implémentation.
* Lien explicite avec S5 : le graphe des alternatives historiques n'est pas défini, donc le taux de faux positifs du
  test ne peut pas être calculé pour la campagne réelle.
* **Résout** : P1-06.

### S7 — Neo4j recentré comme graphe de provenance analytique

* Requêtes conservées ou ajoutées uniquement si elles servent une question : matrice de disponibilité (S1) ;
  quantités rapportées par plusieurs sources et désaccords (S2) ; complétude des chaînes de provenance
  auteur → source → observation → épisode → lieu ; contrôles d'intégrité corrigés (`'inconnue'` compté, Q6
  remplacée par un contrôle qui peut échouer).
* Import : connexions écartées journalisées ; aucune observation créée pour une valeur inconnue ; type
  « économique » renommé. `GEOGRAPHIC_CONNECTION` documentée comme une proximité Pleiades, **jamais comme une
  route**.
* Architecture documentée : Neo4j (provenance historique) ↔ Python (analyse) ↔ instances synthétiques (aucun lien
  avec la base).
* **Résout** : P1-07, P2-15, P2-16, P3-04 ; N-04 (liaison des ports à `127.0.0.1` proposée, sans perte de données).

### S8 — Reproductibilité et ingénierie

* `requirements.txt` complet et figé, vérifié dans un environnement neuf (P1-01) ; dépendance au notebook 01
  documentée (P2-19) ; fichiers `*_quick` archivés puis régénérés (P3-02) ; tests ajoutés pour l'ε-contrainte,
  le générateur (ρ mesuré), S5 et la matrice S1 (P3-05) ; Git dédié si vous le validez (P2-18).

### S9 — Communication (après validation des résultats)

* Rapport réécrit selon la chaîne problématique → Q1 → Q2 → Q3 → Q4 → conclusion ; références vérifiées ;
  formulations corrigées.
* Poster refait après les résultats : identité visuelle conservée, RO dominante (S3–S5 au centre), références et
  noms.
* Documentation de soutenance et « 10 questions » par notebook (P2-14) mises à jour en dernier.

---

## 6. Ce qui ne sera pas fait, et pourquoi

| Idée écartée | Raison |
|---|---|
| Nouvelles métaheuristiques (algorithme génétique, NSGA-II) | aucune question scientifique ne les demande ; la PLNE et l'énumération suffisent aux tailles utiles |
| Passage à de très grandes tailles | la question centrale ne dépend pas de la vitesse de résolution ; un seul point de passage à l'échelle si P2-03 est retenu |
| Attribuer P, D ou C à des villes réelles, comparer l'itinéraire réel à des itinéraires alternatifs | interdit par vos contraintes ; et S5 montre qu'un tel test serait de toute façon peu concluant |
| Données ORBIS | réseau d'époque romaine impériale : temporellement incompatible avec 334–323 av. J.-C. |
| Nouvelles collectes (numismatique, modèle de terrain) | volume sans gain pour les sous-questions Q1–Q4 ; restent en perspectives |
| Benchmark public de l'Orienteering (Tsiligirides) | validation externe utile mais secondaire : la PLNE est déjà validée contre l'énumération ; **optionnel**, à décider |

---

## 7. Traitement des 35 problèmes et des nouveaux constats

Statut prévu après exécution ; le suivi réel sera tenu dans `suivi/Audit/08_Correction_Tracking.md`, créé après
validation de ce plan.

| ID | Traitement | Par | Dépend de |
|---|---|---|---|
| P0-01 | Problématique D ; RO recentrée sur la testabilité ; confrontation Q4 | S1–S6, S9 | DM1 |
| P1-01 | dépendances complètes, environnement neuf | S8 | — |
| P1-02 | cause démontrée ; normalisation idéal–nadir ; classes d'instances ; ancien / nouveau documentés | S3 | DM2 |
| P1-03 | effet de la corrélation réestimé par régression, avec ρ réel | S3 | DM2, N-01 |
| P1-04 | incertitude **mesurée** (S2) et seuils de précision (S5) ; formulation conditionnelle là où rien n'est mesuré | S2, S5 | DM3, DM4 |
| P1-05 | énoncé exact + mesure des points non supportés atteints | S4 | DM2 |
| P1-06 | hypothèses, graphe d'événements, décideur séquentiel | S5, S6 | DM3, DM6 |
| P1-07 | contrôles d'intégrité corrigés et vérifiés dans la base | S7 | DM5 |
| P1-08 | poster refait : références, noms fournis par vous | S9 | DM7 |
| P2-01 | heuristiques recadrées et réutilisées comme modèles de décideur | S3, S5 | DM2, DM3 |
| P2-02 | 10 graines par instance ; renvoi corrigé | S3 | DM2 |
| P2-03 | grille ε issue de la table des gains | S4 | DM2 |
| P2-04 | écart de la somme pondérée décomposé (théorie / grille) | S4 | — |
| P2-05 | largeur des fronts intégrée comme résultat (taux de faux positifs) | S4, S5 | — |
| P2-06 | normalisation définie et justifiée | S3 | DM2 |
| P2-07 | statut « compatible faible » pour les 880 lieux, sans suppression | S8 (données) | décision mineure |
| P2-08 | entités non ponctuelles distinguées (carte, distances) | S1, S9 | — |
| P2-09 | table renommée ou expliquée | S1, S7 | DM5 |
| P2-10 | licences vérifiées sur les pages officielles ; Diodore XVII corrigé | S2, S8 | — |
| P2-11 | revue : OP multi-objectif, optimisation inverse, rationalité limitée, quantitatif en histoire ancienne | S9 | DM1 |
| P2-12 | intervalles et tests appariés | S3 | DM2 |
| P2-13 | figures du poster regénérées à la bonne échelle | S9 | — |
| P2-14 | 10 questions par notebook | S9 | — |
| P2-15 | connexions écartées journalisées | S7 | — |
| P2-16 | Neo4j comme graphe de provenance analytique | S1, S7 | DM5 |
| P2-17 | distribution des effets d'homonymie, exemple plausible | S1 | — |
| P2-18 | dépôt Git dédié | S8 | DM7 |
| P2-19 | dépendances documentées ; volume utilisé distingué du volume téléchargé | S8 | DM7 (retrait éventuel) |
| P3-01 | bibliographie corrigée | S9 | — |
| P3-02 | résidus archivés, pas supprimés | S8 | DM7 |
| P3-03 | chiffres de la documentation générés ou testés | S9 | — |
| P3-04 | pas d'observation pour une valeur inconnue | S7 | — |
| P3-05 | tests ajoutés | S8 | — |
| P3-06 | terme de départage documenté | S9 | — |
| P3-07 | rapport restructuré | S9 | — |
| N-01 | générateur paramétré par ρ ; étiquettes corrigées | S3 | DM2 |
| N-02 | sensibilité recalculée avec la normalisation corrigée | S4 | DM2 |
| N-03 | extraction des observations quantitatives | S2 | DM4 |
| N-04 | ports liés à `127.0.0.1` (recréation du conteneur sur le même volume, sans perte) | S7 | DM7 |
| N-05 | chiffre corrigé dans le registre d'audit | — | — |

**Règle** : un problème n'est « corrigé et vérifié » que si son critère de vérification est satisfait par un test, un
recalcul ou une requête, jamais par la seule modification du texte.

---

## 8. Dépendances entre les corrections

```
Décisions DM1–DM7
   │
   ├─► S8 (environnement, Git, archives) ─────────────────────────────┐
   │                                                                   │
   ├─► S3 (générateur ρ, normalisation, classes, statistiques) ──┬─► S4 (pondérations, ε, stabilité)
   │                                                              └─► S5 (testabilité) ◄── S6 (validité du modèle)
   │                                                                   │
   ├─► S2 (observations multi-sources) ─► S7 (Neo4j) ─► S1 (matrice) ─┤
   │                                                                   ▼
   └──────────────────────────────────────────────► Q4 : confrontation (notebook 09)
                                                                       ▼
                                          S9 : notebook 10 → rapport → poster → documentation
                                                                       ▼
                                       Second audit indépendant (fichiers dédiés dans `suivi/Audit/`)
```

Points critiques : S3 doit précéder S4 et S5 (mêmes instances et même normalisation) ; S2 doit précéder S7 et S1 ;
le poster ne se fait qu'après les résultats finaux ; le second audit se fait sur l'état final régénéré.

---

## 9. Valeur académique : ce qui sépare le projet actuel d'un excellent projet

| Critère d'un excellent projet de RO | Aujourd'hui | Après le plan |
|---|---|---|
| Une question précise à laquelle la RO répond | non : la RO étudie des algorithmes, pas la question | oui : testabilité de l'optimalité (S5) |
| Expériences conçues pour la question, facteurs contrôlés | plan factoriel, mais dégénéré et mal étiqueté | classes d'instances, ρ réel, statistiques appariées (S3) |
| Résultat non trivial et original | résultat négatif qualitatif | seuils quantitatifs de testabilité ; identifiabilité des préférences |
| Données réelles utilisées pour ce qu'elles mesurent | oui, mais peu exploitées | incertitude documentaire mesurée et confrontée aux seuils (S1, S2) |
| Interprétations prouvées | quatre conclusions non étayées | chaque conclusion liée à un test ou un recalcul |
| Modèle discuté face à l'objet | non | hypothèses et écarts explicites (S6) |
| Positionnement bibliographique | mince | OP multi-objectif, optimisation inverse, rationalité limitée |
| Reproductibilité | exacte, mais installation incomplète | exacte et installable |

**Améliorations classées par valeur académique / effort** :

1. S5 Testabilité (valeur très forte ; ≈ 8 h).
2. S3 Benchmark corrigé (forte ; condition de validité de tout le reste ; ≈ 6 h + calcul).
3. S2 Incertitude documentaire mesurée (forte ; seul pont quantitatif avec les sources ; ≈ 5 h).
4. S6 Validité du modèle (forte, peu coûteuse ; ≈ 1 h 30).
5. S4 Pondérations et stabilité (moyenne à forte ; ≈ 3 h).
6. S1 + S7 Matrice et Neo4j analytique (moyenne ; ≈ 4 h).
7. S8 Reproductibilité (moyenne ; ≈ 2 h).
8. S9 Rapport, poster, documentation (indispensable ; ≈ 12 h).

**Potentiel** : je ne fixe pas de note cible. Si S3, S5, S2 et S6 sont exécutés et vérifiés, les dimensions
aujourd'hui les plus faibles (pertinence, protocole, validité, Neo4j) peuvent progresser nettement ; le second audit
appliquera le même barème et dira ce qu'il en est réellement.

---

## 10. Décisions méthodologiques à valider

Elles seront présentées une par une, dans cet ordre.

| # | Décision | Recommandation |
|---|---|---|
| DM1 | Stratégie et problématique | **validée le 2026-12-11** : option D ; formulation du §4 ; titre conservé |
| DM2 | Refonte du benchmark et protocole de testabilité | proposition détaillée : `10_DM2_Experimental_Protocol.md` (intègre le périmètre de DM3) |
| DM3 | Expérience de testabilité (S5) | décideurs, tests, facteurs et mesures du §5 |
| DM4 | Extraction des observations quantitatives (S2) | périmètre : 25 épisodes ; quantités : durées, distances, effectifs et pertes rapportés ; garde-fous du §5 |
| DM5 | Rôle de Neo4j | graphe de provenance analytique (S7) |
| DM6 | Validité du modèle | discussion formelle du graphe d'événements, sans implémentation |
| DM7 | Questions pratiques | Git dédié ; archivage des résidus ; noms des auteurs et de l'encadrant ; ports Neo4j sur `127.0.0.1` ; benchmark public optionnel |

Après validation de DM1 à DM7, je travaille de manière autonome sur les corrections approuvées, je tiens
`08_Correction_Tracking.md` à jour et je ne reviens vers vous que pour une décision qui modifierait la
problématique ou la méthodologie.

---

## 11. Effort, risques et calendrier

| Phase | Contenu | Effort estimé |
|---|---|---|
| 1 | S8 (environnement, archives, Git si validé) | 2 h |
| 2 | S3 benchmark corrigé et relancé ; comparaison ancien / nouveau | 6 h + ≈ 10 min de calcul |
| 3 | S4 et S5 | 11 h + calcul faible |
| 4 | S2, S7, S1 | 9 h |
| 5 | S6 ; notebooks 09–10 (confrontation Q4) | 4 h |
| 6 | S9 : rapport, poster, documentation | 12 h |
| 7 | Second audit indépendant | 4 h |
| **Total** | | **≈ 48 h de travail** |

**Risques** :

* *S5 donne des résultats moins nets que le pilote* : ils seront publiés tels quels ; la conclusion s'adapte aux
  résultats, pas l'inverse.
* *S2 donne peu de quantités rapportées par plusieurs sources* : la dispersion sera alors mesurée sur peu de cas et
  présentée avec cette limite ; aucune valeur ne sera complétée par hypothèse.
* *Les chiffres du rapport changent après S3* : c'est attendu ; les anciens résultats sont archivés et la différence
  est documentée.
* *Dérive de volume* : chaque ajout est rattaché à Q1–Q4 ; ce qui ne sert aucune sous-question est écarté.

---

## 12. Exigences ajoutées lors de la validation de DM1 (2026-12-11)

**Deux familles d'expériences, séparées** :

| Famille | But | Rôle dans le projet |
|---|---|---|
| E1 — comparaison d'algorithmes | performances des méthodes exactes et heuristiques sur des problèmes non triviaux | secondaire (Q2, rigueur du volet RO) |
| E2 — testabilité de l'optimalité | ce qu'un observateur peut conclure d'une décision observée | **contribution principale** (Q3, puis Q4) |

**Concepts à distinguer explicitement** (définis dans `10_DM2_Experimental_Protocol.md` §2) : Pareto-optimalité ;
optimalité pour une somme pondérée (solutions supportées) ; compatibilité d'une décision avec des préférences ;
identification des préférences ; discrimination optimisateur / aléatoire ; rationalité limitée ; optimalité
historique / optimalité mathématique.

**Questions scientifiques à traiter, par nature de preuve** :

| Question | Nature de la réponse | Où |
|---|---|---|
| Une solution Pareto-optimale prouve-t-elle la rationalité ? | démonstration (rapport de vraisemblance) + expérience | E2.1 |
| Quand un décideur aléatoire choisit-il une solution non dominée ? | calcul exact (taux de base sous deux modèles d'aléatoire) | E2.1 |
| Une décision suffit-elle à identifier des préférences ? | géométrie de la région compatible + expérience | E2.2 |
| Influence du nombre d'alternatives | expérience avec facteurs séparés (taille, densité, structure) | E2.1, E2.5 |
| Effet de l'incertitude | démonstration (efficacité possible / nécessaire sous intervalles) + expérience | E2.3 |
| Effet des données manquantes | même cadre, valeurs manquantes bornées | E2.3 |
| Plusieurs décisions identifient-elles mieux les préférences ? | intersection des régions compatibles ; cumul des rapports de vraisemblance | E2.2 |
| Informations minimales nécessaires | synthèse des seuils E2.1–E2.4 | E2.6 |
| Les sources antiques satisfont-elles ces exigences ? | analyse documentaire (S1, S2) confrontée à E2.6 | Q4, après DM4 |

**Sources** : réexaminer Arrien, Diodore, Plutarque et Quinte-Curce **si un texte libre de droits est disponible**
(non obtenu en phase 1) ; distinguer occurrence textuelle, observation exploitable, information redondante,
affirmation contestée, estimation, donnée manquante, information imprécise ; conserver passages, références et
unités d'origine ; ne pas convertir les divergences en lois de probabilité sans justification (DM4).
