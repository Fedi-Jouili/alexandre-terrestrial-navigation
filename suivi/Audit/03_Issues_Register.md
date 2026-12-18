# 03 — Registre des problèmes

> Audit indépendant du 2026-12-10. Chaque problème est **confirmé** (vérification exécutée, preuve citée),
> **risque potentiel** (plausible, non démontré) ou **non vérifiable** (information absente). Les commandes et
> résultats des vérifications sont détaillés dans `02_Complete_Scientific_Audit.md`, section 14.
> Aucun fichier du projet n'a été modifié pendant l'audit.

Niveaux : **P0** critique · **P1** à corriger avant la présentation · **P2** amélioration significative ·
**P3** facultatif.

## Synthèse

| ID | Gravité | Statut | Titre court |
|---|---|---|---|
| P0-01 | P0 | confirmé | La problématique posée n'est pas traitée par le volet RO ; le titre promet un test qui n'existe pas |
| P1-01 | P1 | confirmé | `requirements.txt` incomplet : une installation propre ne fournit pas PuLP, HiGHS, NetworkX, Neo4j… |
| P1-02 | P1 | confirmé | Scénario « somme pondérée égale » dégénéré : l'optimum est le plus court chemin dans 49 % des cas |
| P1-03 | P1 | confirmé | Interprétation erronée de l'effet de la corrélation P–D sur les heuristiques |
| P1-04 | P1 | confirmé | « Incertitude réaliste » : affirmation centrale de la conclusion, sans source ni mesure |
| P1-05 | P1 | confirmé | « L'ε-contrainte atteint tout le front » sans nuance, alors que la couverture mesurée est de 40,2 % |
| P1-06 | P1 | confirmé | Hypothèses du modèle incompatibles avec la campagne réelle, non discutées (chemin élémentaire, t fixé, statique) |
| P1-07 | P1 | confirmé | Contrôle de provenance Neo4j trompeur (23 relations « inconnue ») ; affirmation inexacte du rapport |
| P1-08 | P1 | confirmé | Poster sans références ni auteurs ; deux formulations excessives |
| P2-01 | P2 | confirmé | Heuristiques sans justification pratique sur la plage testée ; voisinage sans réordonnancement |
| P2-02 | P2 | confirmé | Recuit simulé exécuté une seule fois par instance ; renvoi faux vers le notebook 09 |
| P2-03 | P2 | confirmé | Grille ε construite à partir du front exact (oracle) ; comparaison limitée à n ≤ 13 |
| P2-04 | P2 | confirmé | La somme pondérée manque aussi 38 % des points **supportés** (grille de poids grossière) |
| P2-05 | P2 | confirmé | Fronts de Pareto très larges : la Pareto-optimalité discrimine peu (non discuté) |
| P2-06 | P2 | confirmé | Normalisation : documentation incohérente (idéal–nadir annoncé, ΣP / ΣD / n·C̄ utilisé) |
| P2-07 | P2 | confirmé | Filtre temporel Pleiades trop large : 880 lieux « compatibles » sans attestation classique/hellénistique |
| P2-08 | P2 | confirmé | 6 épisodes sur 24 localisés par le point représentatif d'un fleuve, peuple, région ou col |
| P2-09 | P2 | confirmé | « indicateurs économiques » : aucune donnée économique dans la table ainsi nommée |
| P2-10 | P2 | confirmé | Licences non vérifiées ; traducteur de Diodore XVII mal attribué ; conditions de Graauw non libres |
| P2-11 | P2 | confirmé | Revue de littérature trop mince ; littérature directement pertinente absente |
| P2-12 | P2 | confirmé | Absence d'intervalles de confiance ; 20 instances par couple (taille, problème) |
| P2-13 | P2 | confirmé | Texte des figures du poster illisible à l'impression (≈ 5–6 pt) |
| P2-14 | P2 | confirmé | Les 10 questions pédagogiques ne sont pas traitées systématiquement par notebook |
| P2-15 | P2 | confirmé | Import Neo4j : 1 294 connexions Pleiades écartées sans journalisation |
| P2-16 | P2 | confirmé | Neo4j sous-exploité : aucune requête que pandas ne ferait pas aussi simplement |
| P2-17 | P2 | confirmé | Exemple d'homonymie extrême (Gaza de Sogdiane) présenté comme ordre de grandeur |
| P2-18 | P2 | confirmé | Aucun versionnement (Git) ; dépôt englobant partagé avec un autre projet |
| P2-19 | P2 | confirmé | Données téléchargées inutilisées (AWMC 175 Mio, archive SIG Pleiades 35 Mio, textes grecs) ; dépendance au notebook 01 |
| P3-01 | P3 | confirmé | Détails bibliographiques (Bosworth, de Graauw, échappement LaTeX, ponctuation) |
| P3-02 | P3 | confirmé | Artefacts résiduels (`neo4j/data/` avec `auth.ini`, doublons, journaux) |
| P3-03 | P3 | confirmé | Documentation de soutenance : chiffres saisis à la main, non testés |
| P3-04 | P3 | confirmé | Altitudes inconnues stockées comme 23 nœuds Observation vides |
| P3-05 | P3 | confirmé | Couverture de tests incomplète ; requête Q6 tautologique |
| P3-06 | P3 | confirmé | Terme de départage 1e-4 non documenté dans le rapport |
| P3-07 | P3 | confirmé | Mise en forme du rapport (11 pages, figures non numérotées en Markdown, annexe B minimale) |

---

## P0 — Critique

### P0-01 — La problématique posée n'est pas traitée par le volet RO

* **Fichiers** : `reports/report_source.md` §3 (l. 27–36), §14 (l. 158–173), §16 (l. 182–191) ;
  `poster/poster_template.tex` titre et bloc « Problématique et objectifs » ; `notebooks/09_…ipynb` §6 ;
  `suivi/PROJECT_STATUS.md` §5.4.
* **Description** : le titre (« Le conquérant optimal ? ») et la problématique demandent *dans quelle mesure les
  choix d'Alexandre s'expliquent par un compromis P/D/C*. Aucune partie du projet ne confronte un élément du modèle
  à un choix historique, même pour la seule dimension partiellement mesurable (C). Le volet RO (notebooks 05–08)
  étudie un problème générique sur des graphes aléatoires ; le volet historique (01–04) décrit une séquence. La
  conclusion « ni affirmer ni infirmer » repose sur (a) la non-mesurabilité de P et D (notebook 03) et (b) une
  analyse de sensibilité **synthétique** (notebook 09). La question est donc reformulée, mais la reformulation reste
  une « proposition » : titre, problématique du poster et §3 du rapport annoncent toujours la question initiale.
* **Preuves** : `src/optimization/*` ne lit aucune table de `Data/processed/` (vérifié par recherche d'imports) ;
  le seul indicateur calculé sur les lieux réels est la somme orthodromique de 12 828 km (notebook 09 §3) ;
  rapport §14 : « La réponse du projet est négative mais quantifiée » — la quantification porte sur des
  instances synthétiques.
* **Origine** : en partie héritée du cahier des charges, qui imposait (i) deux volets séparés, (ii) l'interdiction
  d'attribuer P, D, C à des villes réelles et (iii) l'interdiction de produire des itinéraires alternatifs. Sous ces
  contraintes, la question initiale n'est pas testable ; le projet l'a constaté mais ne l'a pas assumé dans son
  titre.
* **Conséquences** : un jury peut juger que le volet RO est décoratif vis-à-vis du sujet et que le titre promet ce
  que le travail ne fait pas. C'est la première question probable en soutenance.
* **Correction recommandée** :
  * **Option A (recommandée, effort faible)** : adopter officiellement la question reformulée — par exemple
    « Peut-on juger l'optimalité d'une campagne antique ? Conditions de données d'une analyse multicritère, le cas
    d'Alexandre » — dans le titre ou le sous-titre, le §3 du rapport, le poster et l'oral ; présenter la question
    initiale comme point de départ et expliquer pourquoi elle n'est pas testable.
  * **Option B (effort moyen, décision à prendre par vous)** : ajouter un pont empirique limité sur la seule
    dimension mesurable (C), par exemple une statistique agrégée sur la séquence documentée. **Attention** : toute
    comparaison avec des ordres alternatifs de villes réelles entre en tension avec votre contrainte « pas
    d'itinéraires alternatifs ». Option à valider explicitement, sinon à écarter.
* **Dépendances** : P1-04, P1-06 (arguments de la reformulation).
* **Critère de vérification** : titre, §3, conclusion du rapport et poster formulent la même question, et chaque
  conclusion y répond explicitement.

---

## P1 — Important

### P1-01 — `requirements.txt` incomplet

* **Fichier** : `requirements.txt` (13 lignes) ; `README.md` §Reproduire.
* **Description** : manquent `pulp`, `highspy` (solveur HiGHS de PuLP), `networkx`, `neo4j`, `lxml`, `openpyxl`
  (lecture du fichier des ports `.xlsx`), `pytest`, `nbformat`/`nbconvert`/`ipykernel`. Le README affirme que les
  versions sont « figées dans `requirements.txt` ».
* **Preuve** : inventaire des imports de `src/`, `tools/`, `tests/`, `experiments/` et des notebooks comparé à
  `requirements.txt` ; versions présentes dans `.venv` : PuLP 4.3.1, highspy 1.16.1, networkx 3.7, neo4j 6.4.1,
  lxml 6.2.1, openpyxl 3.1.5, pytest 9.2.0, nbconvert 7.18.0. `pip show` : aucun de ces paquets n'est requis par
  un paquet listé dans `requirements.txt` (`networkx` n'est requis que par `pymupdf`, lui-même absent du fichier) —
  ils ne seraient donc pas installés par `pip install -r requirements.txt`. Le notebook 01 importe aussi `xarray`,
  `rasterio`, `folium` (imports optionnels à vérifier). L'installation dans un environnement neuf n'a pas été
  exécutée (téléchargements) : l'échec est déduit, pas observé.
* **Conséquence** : un professeur qui suit le README obtient `ModuleNotFoundError` dès les tests.
* **Correction** : compléter et figer les dépendances réellement utilisées ; séparer éventuellement les dépendances
  optionnelles.
* **Vérification** : environnement virtuel neuf, `pip install -r requirements.txt`, puis `pytest` et exécution
  d'un notebook sans erreur.

### P1-02 — Scénario « somme pondérée égale » dégénéré

* **Fichiers** : `experiments/run_benchmark.py` l. 31–42 (échelles ΣP, ΣD, n·C̄) ; résultats
  `results/benchmark_raw.csv` ; rapport §12–13.
* **Description** : avec ces échelles, visiter un sommet rapporte en moyenne P_i/ΣP − D_i/ΣD ≈ 0, moins un coût de
  déplacement : l'optimum est souvent de ne rien visiter, donc le plus court chemin — qui est précisément le point
  de départ du glouton. Les taux d'optimalité publiés (36,7 / 40,4 / 48,8 %) agrègent ce problème quasi trivial et
  l'Orienteering avec budget, qui est réellement difficile.
* **Preuves (recalcul indépendant)** :
  * l'optimum PLNE coïncide avec le plus court chemin dans **49,2 %** des instances « somme pondérée égale »
    (**73,3 %** quand la corrélation P–D vaut 0,7), contre 10 % pour l'Orienteering ;
  * taux d'optimum par problème — budget : glouton **18,3 %**, recherche locale 23,3 %, recuit 38,3 % ;
    somme égale : 55,0 / 57,5 / 59,2 % ;
  * notebook 06, cellule 5 : toutes les valeurs optimales de la somme pondérée sont **négatives** (−0,10 ; −0,21…).
* **Conséquence** : les performances des heuristiques sont surestimées et mal interprétées (voir P1-03).
* **Correction** : présenter les résultats par problème ; rapporter la part d'optima triviaux ; justifier ou
  remplacer la normalisation (idéal–nadir issu de la table des gains) ou retirer le scénario dégénéré.
* **Dépendances** : P1-03, P2-06.
* **Vérification** : tableau des taux par problème dans le rapport ; part d'optima égaux au plus court chemin
  publiée.

### P1-03 — Interprétation erronée de l'effet de la corrélation

* **Fichiers** : rapport §13 (`report_source.md` l. 150–151) ; `tools/build_nb08.py` l. 134–136 (notebook 08 §7).
* **Description** : le texte affirme que les heuristiques réussissent mieux quand P et D sont corrélés, parce que
  « le conflit entre objectifs est alors plus faible et le paysage de recherche plus simple ».
* **Preuve** : budget : 26,7 % (corrélation 0) contre 26,7 % (0,7) — aucun effet, ce qui est logique puisque ce
  problème n'utilise pas D (w_D = 0). Somme égale : 33,9 % contre 80,6 % — effet entièrement expliqué par la
  dégénérescence de P1-02.
* **Conséquence** : conclusion causale non démontrée, facile à démonter en soutenance.
* **Correction** : réécrire en attribuant l'effet à la dégénérescence de la normalisation ; supprimer
  l'explication par le « paysage de recherche ».
* **Dépendances** : P1-02.

### P1-04 — « Incertitude réaliste » non étayée

* **Fichiers** : rapport §14 (`report_source.md` l. 169) et §16 (l. 189) ; poster (`poster_template.tex` l. 133) ;
  notebook 09 §4 (`tools/build_nb09.py` l. 138) ; `documentation/QUESTIONS_AND_ANSWERS.md` Q14.
* **Description** : la conclusion principale (« les conclusions d'optimalité deviennent instables sous une
  incertitude réaliste ») suppose que l'incertitude sur des paramètres antiques serait « au moins » de ±20–50 %. Le
  notebook 09 dit « ordre de grandeur plausible, voire optimiste ». Aucune source ni mesure n'étaye cet ordre de
  grandeur ; de plus, P et D n'ont aucune valeur mesurée, donc leur incertitude n'est pas définie.
* **Conséquence** : la phrase la plus importante de la conclusion repose sur une hypothèse présentée comme un
  fait.
* **Correction** : formulation conditionnelle (« si les paramètres n'étaient connus qu'à ±20 % près, alors… ») ;
  présenter l'analyse comme une étude de robustesse du **modèle**, pas comme une mesure de l'incertitude historique.
* **Vérification** : aucune occurrence de « réaliste », « au moins de cet ordre » ou « voire optimiste » sans
  justification dans le rapport, le poster, les notebooks et la documentation.

### P1-05 — « L'ε-contrainte atteint tout le front »

* **Fichiers** : poster (`poster_template.tex` l. 107) ; rapport §4 (`report_source.md` l. 47).
* **Description** : énoncé théorique (vrai avec un choix adéquat des ε) placé à côté d'une couverture mesurée de
  40,2 % (grille 8 × 8 = 64 résolutions, fronts exacts de 13 à 159 points).
* **Preuve** : `results/front_quality_raw.csv` ; recalcul : 268 points exacts trouvés par l'ε-contrainte, dont 145
  (54 %) non supportés — la propriété qualitative est donc confirmée, pas la complétude.
* **Correction** : « peut atteindre tout point du front, y compris non supporté, si la grille est assez fine ; ici,
  40,2 % avec 64 résolutions ».

### P1-06 — Hypothèses du modèle incompatibles avec la campagne réelle, non discutées

* **Fichiers** : rapport §9 ; notebook 05 §6 ; `documentation/MATHEMATICAL_MODEL_EXPLAINED.md`.
* **Description** : le modèle est un chemin **élémentaire** s–t, avec destination t fixée, sans temps, saisons,
  logistique ni état de l'armée, et sur un graphe donné. Or la séquence documentée repasse par Babylone (E13 en 331,
  E25 en 323) : elle n'est pas un chemin élémentaire. Alexandre n'avait pas de destination fixée a priori, et ses
  décisions étaient séquentielles, sous incertitude (Engels 1978 insiste sur l'approvisionnement). Le graphe
  historique des alternatives (quels arcs existaient ?) n'est défini nulle part.
* **Preuve** : `Data/processed/historical_events.csv` : E13 et E25 → `pleiades:893951` ; formulation
  (`src/optimization/exact.py` l. 76–90).
* **Conséquence** : même avec des données parfaites, le modèle ne pourrait pas représenter la campagne observée ;
  c'est un argument fort, actuellement absent du rapport.
* **Correction** : ajouter au §9 (ou à un nouveau §) une discussion de la **validité du modèle** : liste des
  hypothèses, écarts avec la campagne, conséquences. Cette discussion renforce la reformulation (P0-01).

### P1-07 — Contrôle de provenance Neo4j trompeur

* **Fichiers** : `src/graphs/neo4j_kg.py` l. 116 (`coalesce(r.source_id, 'inconnue')`) ;
  `neo4j/queries/queries.cypher` Q3 (l. 9) et Q6 (l. 18) ; rapport §8 (`report_source.md` l. 98).
* **Description** : Q3 compte les relations dont `source_id IS NULL` ; or l'import remplace une source absente par
  la chaîne `'inconnue'`. Q6 ne peut pas échouer, puisque seuls des lieux « compatibles / incertains » sont
  importés. Le rapport affirme « zéro relation sans provenance ». Les 46 observations typées « économique » sont en
  réalité une distance à un port et un type Pleiades.
* **Preuve (requête en lecture seule sur la base en service)** : `source_id = 'inconnue'` → **23** relations
  `HAS_OBSERVATION` ; `source_id IS NULL` → 0 ; types d'observation : textuelle 8, économique 46, géographique 69.
* **Correction** : Q3 doit aussi compter `'inconnue'` ; ne pas créer d'observation pour une valeur inconnue
  (P3-04) ; renommer le type ; corriger la phrase du rapport.
* **Vérification** : Q3 renvoie 0 avec le nouveau critère, ou le rapport annonce le nombre exact.

### P1-08 — Poster : références et auteurs absents, deux formulations excessives

* **Fichier** : `poster/poster_template.tex`.
* **Description** : aucun bloc de références (aucune citation de Golden et al. 1987, Haimes et al. 1971, Arrien,
  Pleiades…) ; aucun nom d'auteur, d'encadrant ou d'établissement (non fournis) ; formulations visées par P1-04
  (l. 133) et P1-05 (l. 107).
* **Correction** : ajouter 5–6 références essentielles et les noms ; corriger les deux formulations.

---

## P2 — Amélioration

### P2-01 — Heuristiques sans justification pratique sur la plage testée
* **Fichiers** : `src/optimization/heuristics.py` ; `results/benchmark_raw.csv`.
* **Preuves** : PLNE ≤ 9,8 s à n = 60 (médiane 1,61 s) ; temps médian toutes tailles confondues : recuit 0,40 s
  contre 0,08 s pour la PLNE ; sur l'Orienteering, toutes les heuristiques tombent à 0 % d'optimum à n = 60. Le
  voisinage (insertion, suppression, échange à position fixe) ne permet aucun réordonnancement (pas de 2-opt ni de
  relocalisation), ce qui limite structurellement la recherche locale et le recuit.
* **Correction** : soit tester des tailles où la PLNE peine (n ≥ 100–200, limite de temps), soit présenter les
  heuristiques comme des points de comparaison pédagogiques ; ajouter un mouvement de réordonnancement si on les
  garde comme méthode.

### P2-02 — Recuit simulé exécuté une seule fois par instance ; renvoi faux
* **Fichiers** : `experiments/run_benchmark.py` l. 61 (`seed=seed` = graine de l'instance) ;
  `tools/build_nb08.py` l. 90–93.
* **Preuve** : le notebook 08 §5 renvoie la variabilité intra-instance au notebook 09 ; `tools/build_nb09.py` ne
  contient aucun appel au recuit (0 occurrence).
* **Correction** : 10 graines ou plus par instance, moyenne ± écart-type ; corriger le renvoi.

### P2-03 — Grille ε « oracle » ; comparaison limitée à n ≤ 13
* **Fichier** : `experiments/run_benchmark.py` l. 118–119 (grille = étendue du front exact).
* **Preuves** : l'énumération exacte est plus rapide que l'ε-contrainte à ces tailles (0,82 s contre 4,18 s en
  moyenne) ; aucun passage à l'échelle n'est mesuré pour les méthodes de front.
* **Correction** : grille issue de la table des gains (indépendante du front exact) ; une taille où l'énumération
  devient impraticable.

### P2-04 — La somme pondérée manque aussi des points supportés
* **Preuve (recalcul, test de supportabilité par programmation linéaire)** : 21,8 % des points des fronts exacts
  sont supportés ; la somme pondérée (55 vecteurs de poids) n'en trouve que **61,8 %**, et aucun point non
  supporté (théorie confirmée). Le rapport §13 et le notebook 07 (`tools/build_nb07.py` l. 86–89) attribuent tout
  l'écart à la théorie.
* **Correction** : nuancer — l'écart combine la limite théorique et la grossièreté de la grille de poids.

### P2-05 — Fronts très larges
* **Preuves** : taille médiane du front exact / nombre de chemins : n = 9 → 20/50 (40 %) ; n = 11 → 53/395
  (13 %) ; n = 13 → 96/5 840 (1,6 %).
* **Portée** : avec trois objectifs en conflit, une part importante des chemins est non dominée ; « être
  Pareto-optimal » serait un critère faible pour juger une décision historique. Argument utile à la reformulation,
  absent du rapport.
* **Erratum (2026-12-12, N-05)** : les pourcentages ci-dessus sont des rapports de médianes. La part **moyenne** de
  chemins Pareto-optimaux par instance vaut 61 % à n = 9, 17 % à n = 11 et 3,1 % à n = 13 (recalcul sur
  `results/front_quality_raw.csv`).

### P2-06 — Normalisation : documentation incohérente
* **Fichiers** : `src/optimization/scalar.py` l. 5 (« ex. : étendue idéal–nadir ») ; `run_benchmark.py` l. 31–33
  (ΣP, ΣD, n·C̄) ; documenté seulement au notebook 03 §6 ; rapport §12 : « somme pondérée normalisée » sans
  définition.
* **Correction** : définir la normalisation dans le rapport et la justifier (lien avec P1-02).

### P2-07 — Filtre temporel Pleiades trop large
* **Fichier** : notebook 01, cellule 36 (`overlap = minDate ≤ −323 et maxDate ≥ −334`) ;
  `src/preprocessing/pipeline.py` l. 149.
* **Preuve (recalcul sur le fichier brut)** : 880 des 8 132 lieux « compatibles » (10,8 %) n'ont aucune clé de
  période `classical` ni `hellenistic-republican` (ex. : `neo-assyrian…, twentieth-ce`). L'étendue globale des
  dates chevauche 334–323 sans attestation dans la période.
* **Portée** : concerne l'ensemble de contexte (biais de couverture), pas les 24 lieux d'épisodes.
* **Correction** : critère fondé sur `timePeriodsKeys` ou statut « compatible faible » distinct.

### P2-08 — Épisodes localisés par un point représentatif non ponctuel
* **Preuve** : E02, E20, E21 → fleuves ; E22 → peuple (Malloi) ; E23 → région (Gédrosie) ; E15 → col
  (« Persides?/Susidae? Pylae », identification marquée incertaine par Pleiades). Ces points entrent dans les
  12 828 km. Sur la carte, le segment rectiligne Ecbatane → Aornos franchit la lacune du Rocher sogdien
  (non localisé) et la Bactriane.
* **Correction** : symbole distinct pour les entités non ponctuelles ; somme des distances calculée aussi sur les
  seuls sites ; lacune signalée sur la carte.

### P2-09 — Table « indicateurs économiques » sans donnée économique
* **Fichier** : `Data/processed/economic_indicators.csv` (46 lignes : `port_antique_a_moins_de_10km`,
  `type_pleiades`) ; rapport §7 l. 78.
* **Correction** : renommer (« indicateurs indirects ») ou expliquer explicitement l'absence de données économiques.

### P2-10 — Licences non vérifiées, attributions inexactes
* **Fichier** : `Data/metadata/licenses.md` (toutes les lignes « à vérifier ») ; l. 34 : « Traduction Oldfather »
  pour Diodore XVII, alors que la page LacusCurtius indique « Vol. VIII of the Loeb Classical Library edition,
  1963 » (volume de C. B. Welles) et « public domain ».
* **Preuve** : la notice DataCite de `10.7910/DVN/3KQFUT` indique des conditions d'utilisation propres au jeu de
  données (« Custom terms »), trois créateurs et l'année 2013.
* **Correction** : vérifier chaque licence sur la page officielle ; corriger les attributions.

### P2-11 — Revue de littérature trop mince
* **Fichier** : rapport §4 (un paragraphe).
* **Manques** : OP multi-objectif — par exemple Schilde, Doerner, Hartl et Kiechle (2009), *Metaheuristics for the
  bi-objective orienteering problem*, Swarm Intelligence, doi:10.1007/s11721-009-0029-5 (DOI vérifié pendant
  l'audit) ; approches quantitatives et réseaux en histoire ancienne (ORBIS figure dans l'inventaire des données
  mais pas dans la revue) ; positionnement explicite de l'originalité.

### P2-12 — Pas d'intervalles de confiance
* **Preuve** : `results/benchmark_config.json` : 20 instances par couple (taille, problème) = 2 densités ×
  2 corrélations × 5 graines, donc 10 par triplet (taille, problème, corrélation) et 5 par cellule complète ;
  taux par cellule en pas de 5 % (resp. 10 %) ; aucun intervalle ni test. Un taux de 50 % sur 20 instances a un
  intervalle de Wilson à 95 % d'environ [30 % ; 70 %].
* **Correction** : intervalles de Wilson pour les taux, ou bootstrap pour les écarts ; prudence sur les tendances
  non monotones.

### P2-13 — Texte des figures du poster illisible
* **Preuve** : `methodology_diagram` (figsize 13 pouces, texte 8–8,5 pt) réduit d'un facteur ≈ 0,75 → ≈ 6 pt ;
  `pareto_projections` (13 pouces, légendes ≈ 7 pt) réduit d'un facteur ≈ 0,7 → ≈ 5 pt. Seuil usuel de lecture
  d'un poster A1 à 1 m : environ 14–16 pt.
* **Correction** : regénérer ces figures avec des tailles de police propres au poster.

### P2-14 — Les 10 questions pédagogiques ne sont pas traitées par notebook
* **Exigence** : cahier des charges §22 (« Pour chaque notebook et chaque partie importante… »).
* **Preuve** : aucune section dédiée dans les notebooks 01–10 ; le notebook 07 a un tableau de 4 questions, le
  notebook 05 une section « à l'oral ».
* **Correction** : un encadré de 10 réponses courtes en fin de chaque notebook (ou un document par notebook).

### P2-15 — Connexions écartées sans journalisation à l'import Neo4j
* **Preuve** : 4 468 connexions dans le CSV ; 3 174 ont leurs deux extrémités dans les 9 040 lieux ; 19 paires en
  double ; 3 160 relations dans la base. L'écart vient du `MATCH` silencieux (`neo4j_kg.py` l. 119–120).
* **Erratum (2026-12-12, N-13)** : il y a 14 paires orientées en double, et non 19 (22 si l'on ignore le sens) ;
  3 174 − 14 = 3 160, égal au nombre de relations en base. Journal d'import : `neo4j/validation/import_report.json`.
* **Correction** : journaliser l'écart ou filtrer en amont dans le pipeline.

### P2-16 — Neo4j sous-exploité
* **Constat** : les requêtes Q1–Q9 sont des inventaires, des contrôles et des jointures simples ; aucun algorithme
  de graphe n'est exécuté dans Neo4j ; l'optimisation n'utilise pas la base. Sa valeur réelle est celle d'un
  **registre de provenance interrogeable**.
* **Correction** : soit assumer explicitement ce rôle (et le dire au jury), soit ajouter une ou deux requêtes
  réellement graphe (par exemple, tous les épisodes dont les observations proviennent d'un auteur différent
  d'Arrien, ou chemins de provenance auteur → source → observation → événement → lieu).

### P2-17 — Exemple d'homonymie extrême
* **Preuve** : notebook 09, cellule 6 : +48,2 % pour Gaza de Sogdiane (confusion invraisemblable pour un
  historien) ; les autres alternatives se situent entre 5,8 et 22,5 %.
* **Correction** : rapporter la distribution (médiane, étendue) et choisir un exemple plausible.

### P2-18 — Aucun versionnement
* **Constat** : aucun commit ; la racine Git est `C:/Users/MSI` ; `RO/` y est entièrement non suivi
  (`?? Desktop/RO/`) ; ce dépôt englobant contient des modifications indexées d'un autre projet.
* **Correction** : dépôt dédié dans `RO/` (décision à prendre par vous).

### P2-19 — Données inutilisées, dépendance réseau
* **Preuves** : `Data/raw/awmc/` (175 Mio), `Data/raw/pleiades_gis_data.zip` (35 Mio ; cité seulement dans
  `suivi/PROJECT_STATUS.md`) et les textes grecs Perseus ne sont lus par aucune étape après le notebook 01 ; le pipeline
  rejoue à l'identique sans les deux premiers (copie d'audit) ; le pipeline lit `Data/interim/pleiades_candidates_bbox_period.csv`, produit par le notebook 01
  (téléchargements). Le rapport §5 annonce « 44 fichiers, 290,3 Mo » de sources vérifiées : ce volume inclut les
  ≈ 210 Mio inutilisés (constaté dans la copie d'audit sans `awmc/` ni l'archive Pleiades : 23 fichiers,
  71,3 Mo, ce qui fait échouer le test de cohérence des chiffres clés — conséquence du périmètre de la copie, pas
  une erreur du projet).
* **Correction** : documenter la dépendance ; justifier ou retirer les téléchargements inutilisés ; distinguer
  volume téléchargé et volume utilisé.

---

## P3 — Facultatif

| ID | Fichier | Constat (preuve) | Correction |
|---|---|---|---|
| P3-01 | `references/references.bib` ; `reports/rapport.md` l. 237, 249 | Bosworth : la DOI renvoie à l'édition 1993 (Crossref) pour une entrée datée 1988 ; de Graauw : 3 créateurs, 2013, « Harbours » (DataCite) ; « Micha\l » non converti ; « and » dans une bibliographie française ; « A. B.. » | corriger les entrées et le rendu Markdown |
| P3-02 | `neo4j/data/` (dont `dbms/auth.ini`), `notebooks/Data/` (76 Mo), `notebooks/requirements.txt`, `visualisations/` vide, `results/nbrun_*.err`, `results/*_quick.*` | résidus du travail ; les fichiers `*_quick` (16:25:59) sont **périmés** : antérieurs aux dernières modifications de `instance.py` (16:33) et `exact.py` (16:56) ; régénérés dans la copie d'audit, ils diffèrent (front exact 17 points au lieu de 18 pour n = 9, graine 0). Ils ne sont utilisés par aucun livrable | nettoyer ou régénérer (avec votre accord) |
| P3-03 | `documentation/*.md` | chiffres saisis à la main (actuellement exacts) | les générer depuis `key_numbers.json` ou les tester |
| P3-04 | base Neo4j | 23 nœuds Observation « altitude » sans valeur | ne pas créer d'observation pour une valeur inconnue |
| P3-05 | `tests/` ; Q6 | pas de test pour `epsilon_constraint_front`, la sensibilité, l'import Neo4j ; Q6 ne peut pas échouer | tests ciblés ; requête Q6 utile |
| P3-06 | `src/optimization/exact.py` l. 58–74 | terme de départage 1e-4 non documenté dans le rapport (vérifié sans effet ici : aucune heuristique ne dépasse la PLNE) | une phrase dans le rapport |
| P3-07 | `reports/` | rapport court (11 p.) ; figures non numérotées en Markdown ; annexe B réduite à un renvoi | compléter la méthodologie et l'annexe |
