# 02 — Audit scientifique complet

> Audit indépendant réalisé le 2026-12-10 sur l'état du dossier `RO/` à cette date.
> **Aucun fichier du projet n'a été modifié, supprimé ou régénéré** : les vérifications ont été faites en lecture,
> dans une session Neo4j en lecture seule, et dans une **copie** du projet placée hors du dossier (répertoire
> temporaire de session). Seul le dossier `RO/Audit/` a été créé.
>
> Chaque constat porte un statut : **[C] confirmé** (vérification exécutée, résultat cité), **[R] risque potentiel**
> (plausible, non démontré) ou **[NV] non vérifiable** (information absente ou vérification impossible ici).
> Les identifiants P0-01…P3-07 renvoient au registre `03_Issues_Register.md` ; les identifiants V01…V40 renvoient au
> journal des vérifications (§14).
>
> L'auditeur est aussi l'auteur du travail audité (phase précédente). Pour limiter ce biais, chaque chiffre
> important a été **recalculé indépendamment** à partir des fichiers bruts ou des sorties, sans réutiliser le code
> d'analyse du projet lorsque c'était possible.

## Sommaire

1. Méthode de l'audit
2. Inventaire du projet
3. Problématique et objectifs
4. Sources et données
5. Analyse exploratoire
6. Modèle mathématique
7. Algorithmes
8. Graphes et Neo4j
9. Protocole expérimental et benchmark
10. Optimisation multicritère
11. Validité historique
12. Code, tests et reproductibilité
13. Rapport, poster, documentation et cohérence globale
14. Journal des vérifications
15. Limites de l'audit

---

## 1. Méthode de l'audit

* **Lecture intégrale** : rapport (`reports/report_source.md`, `rapport.md`, `rapport.pdf`), poster
  (`poster_template.tex`, `poster.pdf`), six documents de `documentation/`, `README.md`, `suivi/PROJECT_STATUS.md`,
  sources Python (`src/`, `tools/`, `experiments/`, `tests/`), sorties des dix notebooks.
* **Recalculs indépendants** : filtres Pleiades depuis le fichier brut ; taux d'optimalité et décompositions depuis
  `results/benchmark_raw.csv` ; fronts de Pareto par énumération écrite pour l'audit ; supportabilité des points
  par programmation linéaire ; hypervolume par Monte-Carlo ; recherche des phrases citées dans les textes bruts.
* **Reproduction** : copie du projet (121 Mo, sans `.venv`, sans `.env`, sans données Neo4j, sans `awmc/` ni
  archive SIG Pleiades) ; relance du pipeline, du benchmark réduit et complet, des notebooks 05–09 et des tests ;
  comparaison cellule par cellule avec les fichiers d'origine (tolérance 1e-9, colonnes de temps exclues).
* **Base Neo4j** : requêtes Cypher en **lecture seule** sur la base en service (`ro-neo4j`).
* **Bibliographie** : interrogation de Crossref et DataCite pour chaque DOI.
* **Hors périmètre** : voir §15.

## 2. Inventaire du projet

| Élément | Contenu constaté |
|---|---|
| Notebooks | 10 (`01`…`10`), tous exécutés, 0 erreur ; générés par `tools/build_nbXX.py` |
| Code | `src/` 16 fichiers / 1 142 lignes ; `tools/` 12 fichiers / 1 905 lignes ; `experiments/run_benchmark.py` |
| Tests | `tests/` 2 fichiers, 33 tests, tous réussis (V02) |
| Données | `Data/raw` 277 Mio (44 fichiers, SHA-256 journalisés) ; `Data/interim` 7,5 Mio ; `Data/processed` 6 Mio |
| Résultats | `results/` : benchmark (960 lignes), fronts, sensibilité, ablation MTZ, `key_numbers.json` |
| Livrables | rapport (MD, LaTeX, PDF 11 pages), poster A1 (LaTeX/PDF) + maquette Canva, `references.bib`, 6 documents |
| Neo4j | Docker `ro-neo4j` (5.26), mot de passe dans `.env` (non versionné, non affiché pendant l'audit) |
| Versionnement | aucun dépôt dédié ; la racine Git englobante est `C:/Users/MSI`, avec des modifications indexées d'un autre projet (P2-18) |
| Résidus | `neo4j/data/` (contient `dbms/auth.ini`), `notebooks/Data/` (76 Mo, doublon), `notebooks/requirements.txt` (doublon), `visualisations/` vide, `results/nbrun_*.err`, `results/*_quick.*` périmés (P3-02) |

**Appréciation.** L'organisation est claire et conforme au cahier des charges (chemin `Data/raw/` respecté, données
brutes intactes, secrets hors code). Les faiblesses d'inventaire sont mineures (résidus) sauf l'absence de
versionnement, qui empêche de tracer l'évolution du travail.

## 3. Problématique et objectifs

**Constat principal [C] — P0-01.** Le titre (« Le conquérant optimal ? ») et la problématique initiale
(rapport §3, l. 29–31 : *dans quelle mesure les choix historiques d'Alexandre peuvent-ils être expliqués par un
compromis entre valeur, difficulté et coût ?*) posent une question **explicative** sur des choix réels. Aucune
partie du projet ne confronte le modèle à ces choix :

* `src/optimization/` ne lit aucune table de `Data/processed/` (V31) ;
* le seul indicateur calculé sur les lieux réels est la somme des distances orthodromiques entre épisodes
  consécutifs (12 828 km, V22) ;
* la conclusion « ni affirmer ni infirmer » repose sur la non-mesurabilité de P et D (notebook 03) et sur une
  analyse de sensibilité **synthétique** (notebook 09).

Le rapport le reconnaît en fin de §14 (l. 171–173) en proposant une problématique « plus défendable », mais cette
reformulation n'est reportée ni dans le titre, ni au §3, ni dans le bloc « Problématique » du poster.

**Origine.** Le cahier des charges imposait deux volets séparés, interdisait d'attribuer P, D, C à des villes
réelles et interdisait de produire des itinéraires alternatifs. Sous ces contraintes, la question initiale **n'est
pas testable**. Le projet le constate honnêtement ; il ne l'assume pas dans sa présentation.

**Objectifs (rapport l. 32–36).** (1) collecter et documenter : atteint ; (2) évaluer la mesurabilité des
critères : atteint (c'est le résultat le plus solide du volet historique) ; (3) formuler rigoureusement : atteint ;
(4) implémenter, valider, comparer : atteint, avec les réserves de §7 et §9 ; (5) compromis multicritères :
atteint ; (6) « confronter ces outils aux observations historiques » : **non atteint** au sens propre — la
confrontation se limite à constater l'absence des paramètres nécessaires.

**Appréciation.** La pertinence du volet RO par rapport au sujet est le point le plus faible du projet. Il se
corrige surtout par la **présentation** (option A du registre), car le résultat négatif est défendable s'il est
présenté comme la contribution.

## 4. Sources et données

**Points forts [C].**

* Provenance exemplaire : chaque fichier brut a son URL, sa date et son empreinte SHA-256 ; un test vérifie que
  les empreintes correspondent (V02).
* Le recalcul indépendant des filtres Pleiades depuis le fichier brut reproduit exactement les effectifs publiés :
  42 545 lieux, 17 683 dans l'emprise, 8 132 compatibles, 908 incertains, 9 040 retenus (V21).
* Les 8 observations textuelles ont toutes été retrouvées mot pour mot dans les textes bruts (V23), par exemple
  « But Tyre he besieged for seven months » (Plutarque) et « He had reigned twelve years and these eight months »
  (Arrien, l. 11 685).
* Les valeurs inconnues sont laissées inconnues (altitudes `NaN` marquées « donnée inconnue ») et les données
  modernes sont étiquetées comme telles (distance à la côte « MODERNE »).

**Faiblesses.**

* **[C] P2-07** — filtre temporel par chevauchement des dates extrêmes : 880 des 8 132 lieux « compatibles »
  (10,8 %) n'ont aucune clé de période classique ou hellénistique. L'effet porte sur l'ensemble de contexte, pas sur
  les lieux d'épisodes.
* **[C] P2-09** — la table `economic_indicators.csv` (46 lignes) ne contient aucune donnée économique : seulement
  la présence d'un port antique à moins de 10 km et le type Pleiades. Le rapport §7 (l. 78) parle d'« indicateurs
  économiques ».
* **[C] P2-10** — `Data/metadata/licenses.md` marque toutes les licences « à vérifier » ; l. 34 attribue Diodore
  XVII à Oldfather, alors que LacusCurtius indique le volume VIII de la Loeb (1963, C. B. Welles), domaine public ;
  la géodatabase des ports a des conditions propres (« Custom terms », DataCite).
* **[C] P2-19** — environ 210 Mio téléchargés ne sont jamais lus (AWMC, archive SIG Pleiades, textes grecs), mais
  sont comptés dans les « 290,3 Mo » de sources vérifiées du rapport §5. Le pipeline dépend d'un fichier
  intermédiaire produit par le notebook 01 (téléchargements réseau).
* **[C] P3-04** — 23 observations « altitude » sans valeur sont créées (inconnu matérialisé par des nœuds vides).
* **[C]** — la fiabilité des **données réelles** est bonne pour ce qu'elles prétendent mesurer (lieux, séquence,
  citations) ; elles ne contiennent **aucune** mesure de P ou de D. Ce n'est pas un défaut de collecte : c'est le
  résultat, correctement établi au notebook 03.

## 5. Analyse exploratoire

**Points forts [C].** Couverture spatiale et temporelle des lieux, qualité de localisation (précis 7 510,
approximatif 1 197, relatif 333), distribution des distances, carte des épisodes avec étiquettes non superposées,
examen critère par critère de la mesurabilité de P, D et C (notebook 03), qui fonde la conclusion.

**Faiblesses.**

* **[C] P2-08** — six épisodes sur 24 localisés par le point représentatif d'une entité non ponctuelle : fleuves
  (E02 Granique, E20 Hydaspe, E21 Hyphase), peuple (E22 Malles), région (E23 Gédrosie), col identifié avec doute
  par Pleiades (E15 « Persides?/Susidae? Pylae »). Ces points entrent dans les 12 828 km sans traitement distinct.
* **[C]** — sur la carte, le segment rectiligne entre épisodes consécutifs traverse la lacune du Rocher sogdien
  (E18, non localisé) ; la figure ne signale pas la lacune.
* **[C] P2-17** — l'exemple d'homonymie retenu par le rapport (« près de 50 % », Gaza de Sogdiane : +48,2 %) est
  le cas extrême ; les autres substitutions testées donnent de 5,8 à 22,5 %.
* **[C] P2-06** — la normalisation ΣP / ΣD / n·C̄ est documentée au notebook 03 §6 ; `scalar.py` (l. 5) annonce une
  normalisation idéal–nadir ; le rapport ne la définit pas.

## 6. Modèle mathématique

### 6.1 Formulation (vérifiée à la main, `src/optimization/exact.py` l. 54–95)

Graphe orienté G = (V, A), |V| = n, source s, puits t ; P_i, D_i ≥ 0 sur les sommets, C_ij > 0 sur les arcs.
Variables x_ij ∈ {0,1}, y_i ∈ {0,1}, u_i ∈ [1, n] (continue).

* Degrés : Σ x_sj = 1, Σ x_is = 0, Σ x_it = 1, Σ x_tj = 0 ; pour i ∉ {s, t} : Σ_in x = Σ_out x = y_i ;
  y_s = y_t = 1.
* MTZ : u_s = 1 ; u_i − u_j + 1 ≤ (n − 1)(1 − x_ij) pour tout (i, j) ∈ A avec j ≠ s.
* Scalarisation : max w_P P/s_P − w_D D/s_D − w_C C/s_C + 10⁻⁴ (P/s_P − D/s_D − C/s_C) ; contraintes
  optionnelles C ≤ c_max, D ≤ d_max.

**Correction [C].**

* *Tout chemin élémentaire s–t est admissible* : u = 1, 2, …, k le long du chemin (k ≤ n) et u = 2 pour les sommets
  non visités. Pour un arc non utilisé, il faut u_i − u_j ≤ n − 2 ; le pire cas (u_i = k ≤ n, u_j = 2) donne
  k − 2 ≤ n − 2. Les arcs entrant en s, seuls cas où u_j = 1, n'existent pas (générateur) et sont de toute façon
  exclus par Σ x_is = 0.
* *Aucun sous-tour* : un cycle d'arcs à x = 1 imposerait u strictement croissant le long du cycle, ce qui est
  impossible. Les contraintes de degré font alors des arcs choisis exactement un chemin s–t.
* *Validation empirique* : PLNE = énumération exhaustive sur 20 instances sur 20 (notebook 06, V06) ; plus court
  chemin = NetworkX sur 20/20 (V07) ; l'ablation MTZ montre des sous-tours sur 18 instances sur 30 sans MTZ (V32,
  reproduit à l'identique).
* *Terme de départage* (10⁻⁴) : évite de renvoyer des solutions faiblement dominées ; l'écart d'optimalité est
  fixé à 10⁻⁹ pour qu'il ne masque pas ce terme (commentaire l. 49–50, correct). Effet vérifié nul sur le
  benchmark : aucune heuristique n'obtient un score supérieur à la PLNE (V08). Le terme n'est pas mentionné dans le
  rapport (P3-06).

**Appréciation.** Le modèle est **correct, standard et bien validé**. C'est le point le plus solide du projet.

### 6.2 Adéquation du modèle à l'objet étudié

* **[C] P1-06** — le modèle est un chemin **élémentaire** vers une destination **fixée**, **statique**, sur un
  graphe **donné**. La séquence documentée repasse par Babylone (E13 en 331, E25 en 323 → même identifiant
  `pleiades:893951`) : elle n'est pas un chemin élémentaire. Il n'existe pas de destination fixée a priori, les
  décisions étaient séquentielles et sous incertitude, et le graphe des alternatives historiques n'est défini
  nulle part. Ces écarts ne sont pas discutés dans le rapport.
* **[C] P2-05** — les fronts exacts sont très larges (médiane 20 points sur 50 chemins à n = 9, soit 40 %). Avec
  trois objectifs en conflit, « être Pareto-optimal » est un critère faible pour juger une décision. Cet argument
  renforce la conclusion du projet et n'est pas exploité.
* **[C] P1-02** — avec les échelles ΣP, ΣD, n·C̄ et des poids égaux, le gain moyen d'une visite est
  P_i/ΣP − D_i/ΣD ≈ 0, auquel s'ajoute un coût de détour : l'optimum est souvent le plus court chemin (49,2 %).
  Le scénario « somme pondérée égale » est donc en grande partie dégénéré (voir §9).

## 7. Algorithmes

| Méthode | Implémentation | Constat |
|---|---|---|
| PLNE (PuLP 4.3.1 + HiGHS 1.16.1) | `exact.py` | correcte (§6) ; optimale 240/240 ; médiane 1,61 s et maximum 9,80 s à n = 60 |
| Énumération DFS | `exact.py` l. 18–42 | correcte (concorde avec un code indépendant sur 15/15 fronts) ; exponentielle, limitée à n ≤ 13 |
| Plus court chemin (Dijkstra) | `shortest_paths.py` | concorde avec NetworkX 20/20 |
| Glouton par insertion | `heuristics.py` | part du plus court chemin, insère le meilleur sommet tant que le score augmente |
| Recherche locale | `heuristics.py` | INSERT / REMOVE / SWAP **à position fixe** ; aucun réordonnancement |
| Recuit simulé | `heuristics.py` | 3 000 itérations, t₀ = 0,5, α = 0,998 ; **une seule exécution** par instance (graine = graine de l'instance) |

**Faiblesses.**

* **[C] P2-01** — sur la plage testée, la PLNE est rapide (médiane globale 0,08 s, contre 0,40 s pour le recuit) :
  les heuristiques n'ont pas de justification pratique. Leur voisinage ne permet aucun réordonnancement (ni 2-opt
  ni relocalisation), ce qui limite structurellement la qualité : sur l'Orienteering à n = 60, aucune heuristique
  n'atteint l'optimum (0 %).
* **[C] P2-02** — recuit exécuté une fois par instance ; le notebook 08 §5 renvoie la variabilité intra-instance au
  notebook 09, qui ne contient aucun appel au recuit (`tools/build_nb09.py`, 0 occurrence).
* **[R]** — aucun réglage des paramètres du recuit n'est documenté (t₀, α et le nombre d'itérations sont fixés sans
  justification) ; l'effet sur les taux n'est pas mesuré.

**Appréciation.** Les méthodes sont correctement implémentées et validées, mais présentées comme des méthodes de
résolution alors que, à ces tailles, elles ne servent que de points de comparaison pédagogiques.

## 8. Graphes et Neo4j

**Contenu constaté (requêtes en lecture seule, V25).**

| Nœuds | Effectif | Relations | Effectif |
|---|---|---|---|
| Place | 9 040 | BELONGS_TO_PERIOD | 30 161 |
| HistoricalPeriod | 182 | GEOGRAPHIC_CONNECTION | 3 160 |
| Observation | 123 | HAS_OBSERVATION | 123 |
| HistoricalEvent | 25 | DOCUMENTED_BY | 25 |
| Source | 7 | OCCURRED_AT | 24 |
| Author | 7 | FOLLOWED_BY | 23 (somme 12 828 km) |
| | | MENTIONED_IN | 8 |
| | | WRITTEN_BY | 7 |

6 contraintes d'unicité, 10 index ; 673 lieux isolés ; les lieux d'épisodes portent 122 connexions géographiques.

**Points forts [C].** Schéma propre (contraintes, index), import idempotent (`MERGE`), séparation lieu / événement /
observation / source / auteur, distances sur `FOLLOWED_BY`, connexions Pleiades étiquetées « peut être romaine ».

**Faiblesses.**

* **[C] P1-07** — le contrôle de provenance compte `source_id IS NULL` (0) alors que l'import remplace une source
  absente par `'inconnue'` : 23 relations `HAS_OBSERVATION` sont dans ce cas. Le rapport §8 (l. 98) affirme « zéro
  relation sans provenance ». La requête Q6 ne peut pas échouer (seuls des lieux compatibles ou incertains sont
  importés). Les 46 observations « économique » ne sont pas économiques.
* **[C] P2-15** — sur 4 468 connexions du CSV, 3 174 ont leurs deux extrémités dans le périmètre (dont 19 paires en
  double) : 1 294 connexions sont écartées silencieusement par `MATCH`, sans journalisation.
* **[C] P2-16** — aucune requête n'exploite la structure de graphe au-delà de jointures simples ; aucun algorithme
  de graphe n'est exécuté dans Neo4j ; l'optimisation n'utilise pas la base. La valeur réelle de Neo4j ici est
  celle d'un **registre de provenance interrogeable**, ce qui est légitime mais doit être dit.
* **[C]** — les effectifs affichés par le notebook 04 (9 384 nœuds, 33 531 relations, 684 composantes) ne sont
  cités ni dans le rapport ni dans la documentation.

## 9. Protocole expérimental et benchmark

**Plan d'expérience (V35).** 6 tailles (10, 15, 20, 30, 40, 60) × 2 densités × 2 corrélations × 5 graines = 120
instances ; 2 scalarisations ; 4 méthodes, soit 960 exécutions. Il y a donc 20 instances par couple (taille,
problème). Fronts : n ∈ {9, 11, 13} × 5 graines, densité 0,35, corrélation 0,5.

**Reproduction des chiffres publiés [C] (V08–V14).** 960 lignes ; PLNE optimale 240/240 ; 0 solution heuristique
inadmissible ; taux d'optimum 36,7 / 40,4 / 48,8 % (glouton / recherche locale / recuit), identiques aux chiffres
du rapport.

**Constats.**

* **[C] P1-02 — scénario dégénéré.** L'optimum PLNE coïncide avec le plus court chemin dans 49,2 % des instances
  « somme pondérée égale » (73,3 % à corrélation 0,7 ; 25 % à corrélation 0), contre 10 % pour l'Orienteering.
  La part médiane du profit total collecté est de 0,142 (somme égale) contre 0,228 (Orienteering). Un arc direct
  s → t existe dans 15 % des instances. Comme le glouton **part** du plus court chemin, une partie de ses succès est
  mécanique.
* **[C] Taux par problème.** Orienteering : 18,3 / 23,3 / 38,3 % ; somme égale : 55,0 / 57,5 / 59,2 %. Les taux
  agrégés du rapport mélangent un problème difficile et un problème quasi trivial.
* **[C] P1-03 — effet de la corrélation.** Orienteering : 26,7 % (corr. 0) contre 26,7 % (corr. 0,7), aucun effet,
  ce qui est attendu puisque ce problème n'utilise pas D (w_D = 0). Somme égale : 33,9 % contre 80,6 %, effet
  entièrement expliqué par la dégénérescence. L'explication du rapport (« conflit plus faible, paysage plus
  simple », l. 150–151 ; notebook 08 §7) n'est pas démontrée.
* **[C] P2-12** — aucun intervalle de confiance. Avec 20 instances, un taux de 50 % a un intervalle de Wilson à
  95 % d'environ [30 % ; 70 %] ; plusieurs tendances commentées (« diminue globalement avec la taille ») sont dans
  cette marge.
* **[C]** — temps médians par méthode : glouton 0,0004 s, recherche locale 0,0005 s, PLNE 0,0785 s, recuit
  0,399 s. Médiane PLNE par taille (10 → 60) : 0,03 ; 0,03 ; 0,05 ; 0,09 ; 0,23 ; 1,61 s. Une seule machine
  (limite reconnue par le rapport).
* **[C]** — les résultats sont **déterministes** (hors temps) : voir §12.

**Appréciation.** Le protocole est propre et reproductible, mais l'analyse agrège des problèmes de nature
différente et en tire une interprétation causale non démontrée. Ce sont les erreurs les plus faciles à détecter
pour un professeur de RO qui ouvrirait le CSV.

## 10. Optimisation multicritère

**Reproduction [C] (V15–V19).**

| Méthode | Couverture moyenne | HV relatif | Points | Temps moyen |
|---|---|---|---|---|
| Énumération exacte | 1 | 1 | — | 0,82 s |
| ε-contrainte (PLNE, grille 8 × 8) | 0,402 | 0,959 | 17,9 | 4,18 s |
| Somme pondérée (PLNE, 55 poids) | 0,172 | 0,815 | 8,27 | 2,03 s |
| Somme pondérée (recherche locale) | 0,090 | 0,669 | 6,2 | — |

* Fronts exacts recalculés par un code d'énumération indépendant : identiques sur 15 instances sur 15.
* Hypervolume exact contre Monte-Carlo : 394 917 contre 394 785 (écart 0,03 %).
* Tailles des fronts (min / médiane / max) : n = 9 → 13/20/35 ; n = 11 → 32/53/97 ; n = 13 → 69/96/159 ; nombre
  médian de chemins : 50, 395, 5 840.
* Supportabilité (test par programmation linéaire) : 21,8 % des points exacts sont supportés ; la somme pondérée
  en trouve 61,8 % et **aucun** point non supporté (théorie confirmée) ; sur 268 points exacts trouvés par
  l'ε-contrainte, 145 (54 %) sont non supportés (propriété qualitative confirmée).

**Faiblesses.**

* **[C] P1-05** — « l'ε-contrainte atteint tout le front » (rapport l. 47, poster l. 107) : vrai en théorie avec
  une grille adaptée, faux comme description du résultat (40,2 %).
* **[C] P2-04** — l'écart de la somme pondérée est attribué à la seule théorie ; or elle manque aussi 38 % des
  points supportés, à cause de la grille de 55 poids.
* **[C] P2-03** — la grille ε est construite sur l'étendue du **front exact** (oracle) ; la comparaison est
  limitée à n ≤ 13, où l'énumération est plus rapide que l'ε-contrainte (0,82 s contre 4,18 s). Aucun passage à
  l'échelle n'est mesuré.
* **[C]** — l'analyse de sensibilité (notebook 09 : 10 instances, n = 12, corrélation 0,5, 30 tirages × 5 niveaux)
  est correcte et reproduite à l'identique ; « même solution » compare des **ensembles** de sommets, ce qui est un
  choix défendable mais non dit. Son interprétation pose problème (P1-04, §11).

## 11. Validité historique

**Points forts [C] (V22–V23).**

* Les 25 années conventionnelles concordent avec la chronologie standard (Granique 334, Issos 333, Tyr et Gaza
  332, Gaugamèles 331, Hydaspe 326, mort à Babylone 323) ; les années sont présentées comme des conversions
  modernes et les datations attiques d'origine sont conservées (Hécatombéon, Pyanepsion, Maimaktérion).
* Les références à l'*Anabase* (livre, chapitre) sont exactes pour les épisodes vérifiés ; les citations ont été
  retrouvées dans les textes bruts.
* Aucune confusion entre Alexandre et Rome n'a été trouvée ; les biais romains des sources de données (ports de
  Graauw, connexions Pleiades) sont signalés. Les géographies antique et moderne sont distinguées (côtes modernes
  marquées). Les ambiguïtés d'identification sont signalées (Rocher sogdien non localisé, Portes persiques
  incertaines).
* Les limites des sources sont correctement exposées (Arrien, IIe s. apr. J.-C. ; Plutarque, biographie morale ;
  Diodore, compilateur).

**Faiblesses.**

* **[C] P1-04** — « incertitude réaliste » (conclusion l. 189, poster l. 133) et « vraisemblablement au moins de
  cet ordre » (l. 169) : aucune source ni mesure ne fixe l'ordre de grandeur de l'incertitude sur des paramètres
  antiques. P et D n'ont d'ailleurs aucune valeur mesurée : leur « incertitude » n'est pas définie. La phrase la
  plus importante de la conclusion est donc une hypothèse présentée comme un fait.
* **[C] P1-06** — voir §6.2 (Babylone visitée deux fois ; pas de destination fixée).
* **[C] P2-08**, **P2-17** — voir §5.
* **[R]** — le registre dépend d'Arrien pour 25 épisodes sur 25 ; Plutarque et Diodore n'apportent que des
  observations ponctuelles. Les divergences entre sources (durée du siège de Tyr, par exemple) sont relevées mais
  pas analysées.
* **[NV]** — la concordance avec Bosworth (1988) en particulier n'a pas été vérifiée dans l'ouvrage lui-même ;
  la vérification porte sur la chronologie standard.

## 12. Code, tests et reproductibilité

**Qualité du code [C].** Code modulaire, fonctions documentées, graines explicites, aucun secret dans le code
(lecture des variables d'environnement), chemins relatifs à la racine. Les notebooks sont générés par des scripts
(`tools/build_nbXX.py`) : leurs sorties sont reproductibles.

**Reproduction dans une copie propre [C] (V32–V34).**

| Étape | Résultat |
|---|---|
| Pipeline (phase 02) | 8 tables traitées **identiques** à l'original (15 s) |
| Benchmark réduit (`--quick`) | `benchmark_raw_quick` identique ; fichiers de fronts **différents** : les fichiers d'origine sont périmés (antérieurs aux dernières modifications du code, V33) |
| Benchmark complet | 960 exécutions, 60 lignes de qualité de fronts, 1 397 points : **identiques** (443 s ; temps à ±3 %) |
| Notebooks 05–09 | exécutés sans erreur (44, 44, 96, 26, 301 s) ; `mtz_ablation`, `sensitivity_raw`, `sensitivity_summary` **identiques** |
| Tests dans la copie | 32 réussis, 1 échec attendu : la copie exclut 210 Mio de fichiers bruts inutilisés, ce qui change `raw_files` et `raw_size_mb` |

**Faiblesses.**

* **[C] P1-01** — `requirements.txt` ne liste ni `pulp`, ni `highspy`, ni `networkx`, ni `neo4j`, ni `lxml`, ni
  `openpyxl`, ni `pytest`, ni les outils Jupyter ; aucun paquet listé ne les installe par dépendance. Le README
  affirme que les versions sont figées dans ce fichier. **Déduit, non observé** : l'installation dans un
  environnement neuf n'a pas été exécutée (§15).
* **[C] P2-19** — la chaîne complète dépend du notebook 01 (téléchargements) pour le fichier intermédiaire Pleiades.
* **[C] P3-05** — pas de test pour `epsilon_constraint_front`, la sensibilité ou l'import Neo4j.
* **[C] P2-18** — aucun versionnement.
* **[C] P3-02** — résidus, dont `neo4j/data/dbms/auth.ini` dans le dossier du projet (ignoré par `.gitignore`,
  mais présent sur disque et à exclure de toute archive remise).

## 13. Rapport, poster, documentation et cohérence globale

### 13.1 Rapport

* **[C]** — 11 pages ; compilation sans débordement ni référence indéfinie ; tous les chiffres viennent de
  `key_numbers.json` (testé).
* **[C]** — formulations excessives : l. 47 (P1-05), l. 98 (P1-07), l. 150–151 (P1-03), l. 164 (P2-17), l. 169
  et l. 189 (P1-04), l. 78 (P2-09).
* **[C] P2-11** — revue de littérature en un paragraphe ; absences notables : Orienteering multi-objectif (par
  exemple Schilde et al., 2009, DOI vérifié), approches quantitatives et réseaux en histoire ancienne (ORBIS est
  inventorié dans les données mais absent de la revue).
* **[C] P3-01** — bibliographie : « Micha\l » non converti, « A. B.. », « and » dans une bibliographie française ;
  Bosworth : la DOI renvoie à l'édition 1993 pour une entrée datée 1988 ; de Graauw : 3 créateurs, 2013,
  « Harbours » (DataCite). 15 DOI sur 18 concordent exactement avec Crossref.
* **[C] P3-07** — méthodologie détaillée courte ; annexe B réduite à un renvoi.

### 13.2 Poster

* **[C] P1-08** — ni références ni noms (auteurs, encadrant, établissement non fournis) ; formulations P1-05
  (l. 107) et P1-04 (l. 133).
* **[C] P2-13** — texte des figures ≈ 5–6 pt une fois imprimé (diagramme méthodologique, projections de Pareto),
  contre ≈ 14–16 pt recommandés pour une lecture à 1 m.
* **[C]** — structure lisible (trois colonnes), palette cohérente, chiffres issus de `key_numbers.json` (testé).

### 13.3 Documentation

* **[C]** — `QUESTIONS_AND_ANSWERS.md` exact, sauf Q14 (reprend P1-04) ; Q5 vérifiée (l'ε-contrainte trouve des
  points non supportés).
* **[C] P3-03** — chiffres saisis à la main dans la documentation (exacts aujourd'hui, non testés).
* **[C] P2-14** — les « 10 questions » demandées pour chaque notebook ne sont pas traitées systématiquement.

### 13.4 Cohérence globale

* **[C]** — cohérence **chiffrée** rapport–poster–résultats : excellente (test automatique sur toutes les clés).
* **[C]** — cohérence **argumentative** : rompue entre le titre / la problématique et la conclusion (P0-01) ;
  incohérences de documentation (normalisation, renvoi du notebook 08).
* **[C]** — cohérence **notebooks–rapport** : le notebook 07 (`tools/build_nb07.py` l. 86–90) formule
  correctement la propriété de l'ε-contrainte (« *peut* atteindre n'importe quel point », grille 10 × 10 propre à
  sa démonstration, distincte de la grille 8 × 8 du benchmark), alors que le rapport et le poster disent « atteint
  tout le front » (P1-05). En revanche, il attribue la faible couverture de la somme pondérée à la seule théorie
  (points non supportés), comme le rapport : P2-04 s'applique aussi au notebook 07.

---

## 14. Journal des vérifications

Toutes les vérifications ci-dessous ont été exécutées pendant l'audit. « Copie » désigne la copie du projet dans le
répertoire temporaire de session. Résultats bruts conservés dans ce répertoire (`repro_log.json`,
`repro_full_bench.json`).

| # | Vérification | Méthode | Résultat réel | Statut |
|---|---|---|---|---|
| V01 | Inventaire | parcours des dossiers, tailles, dates | voir §2 ; aucun `CLAUDE.md` ; `.gitignore` couvre `.env`, `.venv/`, `neo4j/data/`, `notebooks/Data/` | fait |
| V02 | Tests (original) | `pytest` sans cache ni bytecode | **33 réussis** | réussi |
| V03 | Exécution des notebooks | lecture des sorties des 10 notebooks | 0 erreur ; 98 sorties stderr du notebook 01 = barres de progression | réussi |
| V04 | Dépendances | imports de `src/`, `tools/`, `tests/`, `experiments/`, notebooks contre `requirements.txt` ; `pip show` (champ *Required-by*) | 8 paquets manquants ; aucun installé par dépendance d'un paquet listé | **échec** (P1-01) |
| V05 | PLNE / MTZ | relecture de `exact.py` l. 54–95, raisonnement §6.1 | formulation correcte ; tout chemin élémentaire admissible ; aucun sous-tour possible | réussi |
| V06 | PLNE = énumération | sorties du notebook 06 | 20/20 ; scores optimaux de la somme égale tous négatifs (−0,10 ; −0,21…) | réussi (et indice de P1-02) |
| V07 | Plus court chemin | sorties du notebook 06 | concordance NetworkX 20/20 | réussi |
| V08 | Intégrité du benchmark | recalcul sur `benchmark_raw.csv` | 960 lignes ; PLNE « Optimal » 240/240 ; 0 heuristique inadmissible ; 0 score heuristique > PLNE | réussi |
| V09 | Taux publiés | recalcul | 36,7 / 40,4 / 48,8 % : identiques au rapport | réussi |
| V10 | Taux par problème | recalcul | Orienteering 18,3 / 23,3 / 38,3 % ; somme égale 55,0 / 57,5 / 59,2 % | constat (P1-02) |
| V11 | Dégénérescence | optimum PLNE comparé au plus court chemin | 49,2 % (somme égale) dont 73,3 % à corr. 0,7 et 25 % à corr. 0 ; 10 % (Orienteering) ; part médiane de ΣP collectée 0,142 contre 0,228 ; arc direct s → t dans 15 % des instances | constat (P1-02) |
| V12 | Effet de la corrélation | taux par problème × corrélation | Orienteering 26,7 / 26,7 % ; somme égale 33,9 / 80,6 % | **contredit** le rapport (P1-03) |
| V13 | Taille maximale | taux à n = 60, Orienteering | 0 % pour les trois heuristiques | constat (P2-01) |
| V14 | Temps | médianes | PLNE par taille 0,03 → 1,61 s, max 9,80 s ; par méthode : 0,0004 / 0,0005 / 0,0785 / 0,399 s | constat (P2-01) |
| V15 | Fronts exacts | énumération écrite pour l'audit, indépendante de `exact.py` | identiques sur 15/15 instances | réussi |
| V16 | Hypervolume | Monte-Carlo contre calcul exact | 394 785 contre 394 917 (0,03 %) | réussi |
| V17 | Qualité des fronts | recalcul sur `front_quality_raw.csv` | ε 0,402 / 0,959 / 17,9 pts / 4,18 s ; ws 0,172 / 0,815 / 8,27 / 2,03 s ; ws-RL 0,090 / 0,669 / 6,2 ; énumération 0,82 s | réussi |
| V18 | Taille des fronts | recalcul | n = 9 : 13/20/35 (50 chemins) ; n = 11 : 32/53/97 (395) ; n = 13 : 69/96/159 (5 840) | constat (P2-05) |
| V19 | Points supportés | PL : existe-t-il des poids w > 0 rendant le point optimal parmi le front ? | 21,8 % supportés ; ws trouve 61,8 % d'entre eux et 0 non supporté ; ε : 145 sur 268 non supportés | constat (P2-04, P1-05) |
| V20 | Sensibilité | relecture de `build_nb09.py` l. 85–140 ; `sensitivity_summary.csv` | ε = 0,05 / 0,1 / 0,2 / 0,3 / 0,5 → même solution 93,7 / 86,3 / 75,3 / 64,7 / 48,0 % ; survie Pareto 90,3 / 81,9 / 67,0 / 57,2 / 43,1 % ; l. 138 « plausible, voire optimiste » sans source | réussi (P1-04) |
| V21 | Filtres Pleiades | recalcul depuis le fichier brut | 42 545 / 17 683 / 8 132 / 908 / 9 040 : identiques ; 880 compatibles sans période classique ni hellénistique | réussi (P2-07) |
| V22 | Épisodes | contrôle des 25 lignes | années conformes ; 24 localisés ; E18 non localisé ; 6 points non ponctuels ; E13 et E25 → `pleiades:893951` | constat (P1-06, P2-08) |
| V23 | Citations | recherche dans les textes bruts | toutes retrouvées : Hécatombéon ×4, Pyanepsion ×1, Maimaktérion ×1, « thirty-two years » ×1, « seven months » (Plutarque ×3, Diodore ×1), « two months » ×1, « twelve years and these eight months » (l. 11 685) | réussi |
| V24 | Tables traitées | lecture | `economic_indicators` sans donnée économique ; altitudes toutes `NaN` ; distance côtière « MODERNE » ; connexions : 4 468 Pleiades + 23 narratives | constat (P2-09) |
| V25 | Neo4j | requêtes en lecture seule | effectifs du §8 ; `source_id IS NULL` 0, `'inconnue'` 23 ; 6 contraintes, 10 index ; 673 lieux isolés ; 3 174 connexions dans le périmètre (19 doublons) | constat (P1-07, P2-15) |
| V26 | Rapport | lecture intégrale | formulations excessives l. 47, 78, 98, 150–151, 164, 169, 189 ; rendu bibliographique fautif | constat |
| V27 | DOI | Crossref ×18, DataCite | 15/18 concordent ; Bosworth (1993 contre 1988), Huangfu (2017 en ligne contre 2018), de Graauw (DataCite : 2013, 3 créateurs, « Custom terms ») | constat (P3-01) |
| V28 | Licences | `licenses.md`, page LacusCurtius de Diodore XVII | tout « à vérifier » ; Diodore XVII = Loeb vol. VIII (1963), domaine public, pas Oldfather | constat (P2-10) |
| V29 | Poster | lecture du source et du PDF ; tailles de police calculées (taille de figure × facteur de réduction) | pas de références ni de noms ; figures ≈ 5–6 pt | constat (P1-08, P2-13) |
| V30 | Documentation | contrôle des réponses de `QUESTIONS_AND_ANSWERS.md` | exact sauf Q14 ; Q5 confirmée par V19 | constat |
| V31 | Cohérence des notebooks | recherche dans `tools/build_nb*.py` et `src/` | `build_nb09.py` : 0 appel au recuit (renvoi faux du notebook 08 §5) ; `src/optimization` : 0 lecture de `Data/processed` ; `scalar.py` l. 5 contre notebook 03 §6 | constat (P2-02, P2-06, P0-01) |
| V32 | Reproduction | copie propre : pipeline, `--quick`, notebooks 05–09, tests | pipeline 8/8 identiques ; `benchmark_raw_quick` identique ; fronts `quick` différents (17 points exacts contre 18 stockés) ; notebooks 05–09 rc = 0 ; ablation MTZ et sensibilité identiques ; tests 32/33 (échec dû au périmètre de la copie) | réussi, avec réserve V33 |
| V33 | Fichiers `*_quick` | dates de modification | écrits à 16:25:59, avant les dernières modifications de `instance.py` (16:33:52) et `exact.py` (16:56:51) ; benchmark complet écrit à 17:05–17:07, après toute modification du code d'optimisation | constat (P3-02) |
| V34 | Benchmark complet | relance de `run_benchmark.py` dans la copie (443 s), comparaison cellule par cellule hors colonnes de temps et de mémoire | `benchmark_raw` 960 × 17, `front_quality_raw` 60 × 11, `front_points_raw` 1 397 × 6 : **identiques** ; rapport médian des temps copie/original 0,97 et 0,98 | réussi |
| V35 | Plan d'expérience | `benchmark_config.json` ; effectifs par cellule | 120 instances ; 20 par couple (taille, problème) ; grille ε 8 × 8 ; 55 poids | fait |
| V36 | Données inutilisées | recherche d'usage, tailles | `awmc/` 175 Mio et `pleiades_gis_data.zip` 35 Mio : aucun usage hors notebook 01 / `suivi/PROJECT_STATUS.md` | constat (P2-19) |
| V37 | Littérature manquante | Crossref | Schilde et al. (2009), doi:10.1007/s11721-009-0029-5 : existe | fait (P2-11) |
| V38 | Versionnement | `git rev-parse --show-toplevel`, `git status --porcelain -- .`, `git log -- .` | racine `C:/Users/MSI` ; `RO/` entièrement non suivi (`?? Desktop/RO/`) ; aucun commit ; le dépôt englobant contient des modifications indexées d'un autre projet | constat (P2-18) |
| V39 | Chiffres clés | `key_numbers.json` contre rapport et poster (test existant + relecture) | toutes les clés concordent dans l'original | réussi |
| V40 | Secrets | expression régulière `password|pwd|secret|api_key|token = "…"` sur `.py`, `.ipynb`, `.md`, `.tex`, `.json`, `.yml`, `.txt` (valeurs masquées à l'affichage) ; lecture de `neo4j_kg.py` | **0 secret écrit en dur** ; identifiants lus dans `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` ; `.env` non affiché ; `neo4j/data/dbms/auth.ini` présent sur disque | réussi, avec réserve (P3-02) |

**Bilan de reproduction.** Toutes les sorties qui fondent le rapport (8 tables traitées, benchmark complet, fronts,
ablation MTZ, sensibilité) ont été régénérées dans une copie propre et sont **identiques** à l'original, hors temps
de calcul. Seuls les fichiers `*_quick`, non utilisés par les livrables, sont périmés. Réserve : la copie utilisait
l'environnement Python existant (P1-01 non levé).

**Contrôle d'intégrité de l'audit.** Recherche des fichiers du projet modifiés après le début de l'audit (hors
`suivi/Audit/` et `.venv/`) : le dernier fichier modifié est `suivi/PROJECT_STATUS.md` à 18:32:18, fin de la phase de
réalisation ; **aucun** fichier du projet n'a été modifié depuis. Les relances ont toutes été faites dans la copie.

## 15. Limites de l'audit

* **[NV] Installation dans un environnement neuf** : non exécutée (téléchargements). L'échec de P1-01 est déduit
  de l'inventaire des dépendances, pas observé.
* **[NV] Notebooks 01–04** : non relancés (téléchargements réseau, écriture dans Neo4j). Leurs sorties ont été lues
  et leurs résultats clés recalculés depuis les fichiers (V21–V25).
* **[NV] Import Neo4j** : non rejoué dans une base séparée ; la base en service a été interrogée en lecture seule.
* **[NV] Compilation LaTeX** : non rejouée dans la copie ; les PDF existants ont été lus.
* **[NV] Lisibilité imprimée du poster** : estimée par calcul, pas par impression.
* **[NV] Littérature secondaire** : la chronologie a été contrôlée contre la chronologie standard, pas page par
  page contre Bosworth ; les licences n'ont pas toutes été vérifiées sur leur page officielle (seuls Diodore
  XVII et la géodatabase des ports l'ont été).
* **[R] Biais d'auteur** : l'auditeur a produit le travail audité. Les recalculs indépendants (V09–V21, V23, V32)
  limitent ce biais pour les chiffres, pas pour le jugement global ; la note de `05_Professor_Evaluation.md` doit
  être lue comme indicative.
