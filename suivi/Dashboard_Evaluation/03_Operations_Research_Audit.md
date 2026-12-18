# 3. Audit de la recherche opérationnelle

## 3.1 Les modèles réellement utilisés par le dashboard

| Modèle | Rôle dans le dashboard | Implémentation | Pages |
|---|---|---|---|
| **M1 : plus court chemin sous contraintes de ressources, dépendant du temps** | Itinéraire le plus tôt, puis le moins de jours sans eau, sous autonomie en vivres (dure), autonomie en eau (déficit borné par ε), fermetures et neige saisonnières, attente possible | Étiquetage = programmation dynamique sur le réseau espace-temps, avec dominance (eau ≥, vivres ≥, déficit ≤) à date et étape égales (`model.etiquetage`) ; PLNE espace-temps avec flot unitaire, variables de ressources et grand M, résolue par SCIP (`model.plne`) | Aide à la décision, Cartographie |
| **Front (arrivée, jours sans eau)** | Compromis durée / pénibilité | ε-contrainte : ε ← déficit − 1, solveur M1 lexicographique (`front_rcspp`). Exact pour deux objectifs entiers. | Aide à la décision, Cartographie |
| **M2 : PL des dépôts et dualité** | Ravitaillement le long d'un itinéraire fixé ; coût marginal d'un jour de besoin | PL résolu par GLOP ; duaux lus | Aide à la décision (NET-RESSOURCES), Couplage |
| **M3 : PLNE à grand M (ouverture de dépôts)** | Nombre maximal de dépôts contre coût | Variables binaires et grand M (SCIP), comparées à l'énumération | Aide à la décision, Couplage |
| **Efficacité sur 5 critères et solutions supportées** | Compromis entre itinéraires sans attente | Énumération des chemins élémentaires, tri de Pareto, PL sur les poids | Aide à la décision |
| **PLNE tri-objectif P/D/C (MTZ)** | Question complémentaire de testabilité | Formulé en Modélisation ; résultats E1 lus dans des fichiers | Modélisation, E1 |
| **Proposition 1 (efficacité possible / nécessaire)** | Incertitude par intervalles | Deux scénarios extrêmes | Incertitude |

## 3.2 Présence des concepts demandés

| Concept | Présenté ? | Utilisé effectivement dans le dashboard ? | Où | Insuffisance |
|---|---|---|---|---|
| Théorie des graphes | Oui | Oui : réseaux orientés, chemins élémentaires, graphe espace-temps (implicite) | Modélisation, Aide à la décision, Cartographie | Le graphe espace-temps n'est jamais montré ni nommé |
| Plus court chemin sous contraintes | Non formulé | **Oui, c'est le cœur** | Aide à la décision, Cartographie | Aucune formulation, aucun énoncé du problème (D-05) |
| Programmation dynamique | Nommée (« étiquetage (programmation dynamique) ») | Oui | Aide à la décision | Principe, récurrence et dominance non expliqués |
| Étiquetage | Nommé | Oui | Cartographie, Aide à la décision, Couplage | Idem |
| Programmation linéaire | Partiellement | Oui (dépôts) | Aide à la décision (NET-RESSOURCES seulement), Couplage | Formulation absente ; affiché aussi quand il n'a pas de sens (D-06) |
| Dualité | Partiellement (« coût marginal d'un jour de besoin ») | Oui | Aide à la décision, Couplage | Dual non écrit ; interprétation économique en une ligne ; dégénérescence non signalée |
| PLNE | Oui (MTZ, P/D/C) | Oui (PLNE espace-temps, SCIP ; grand M des dépôts) | Modélisation, Aide à la décision, Cartographie | La PLNE de navigation n'est pas formulée ; limite de temps mal interprétée (D-03) |
| Méthode du grand M | Oui (MTZ, dépôts) | Oui | Modélisation, Aide à la décision, Couplage | Choix de M non discuté ; formulation des dépôts absente |
| Dominance de Pareto | Oui, avec un exemple soigné | Oui | Modélisation, Laboratoire, Aide à la décision, Cartographie | Le graphique des compromis mêle infaisables et efficaces (D-07) |
| ε-contrainte | Oui (« ε ← déficit − 1 ») | Oui, et budget ε réglable | Aide à la décision, Cartographie | Le lien entre ε réglé à la main et le front n'est pas expliqué |
| Analyse de sensibilité | Oui : tableau « sensibilité au mois » (Aide à la décision), régions de poids (Modélisation, Laboratoire) | Oui | Aide à la décision, Modélisation, Laboratoire | Pas de sensibilité aux distances, à l'autonomie ou à s présentée comme telle sur les réseaux de navigation |
| Optimisation sous incertitude | Proposition 1 sur un graphe jouet P/D/C | Pas sur la navigation | Incertitude | Aucun scénario robuste ou stochastique sur les réseaux `NET-*` ; le facteur s n'est qu'un paramètre |

## 3.3 Compréhension par l'utilisateur, modèle par modèle

✔ = explicite dans le dashboard ; ◐ = partiel ou implicite ; ✘ = absent.

| Modèle | Problème | Données | Variables | Objectif | Contraintes | Méthode | Solution | Interprétation | Limites |
|---|---|---|---|---|---|---|---|---|---|
| M1 (navigation) | ◐ (« comparer deux scénarios ») | ✔ (Cypher, tableaux des arcs, nœuds, contraintes) | ✘ | ◐ (ordre lexicographique implicite) | ◐ (fermetures et neige listées ; autonomies en indicateurs) | ◐ (nom de la méthode seulement) | ✔ (itinéraire, arrivée, déficit, ressources) | ◐ (boîte « Pourquoi… », parfois générique) | ✔ (« réseaux abstraits ») |
| Front (arrivée, déficit) | ◐ | ✔ | ✘ | ◐ | ◐ | ✔ (« ε ← déficit − 1 ») | ✔ | ✘ (pas de lecture du compromis) | ◐ |
| M2 (PL des dépôts) | ◐ (titre seulement) | ◐ | ✘ | ✘ (« coût jour·km » non défini) | ✘ | ✘ | ✔ | ◐ (« coût marginal d'un jour de besoin ») | ✘ |
| M3 (grand M) | ◐ | ◐ | ✘ | ✘ | ✘ | ◐ | ✔ | ◐ | ✘ |
| PLNE P/D/C (MTZ) | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ (laboratoire) | ✔ | ✔ |
| Proposition 1 | ✔ | ✔ | — | — | ✔ (hypothèses H1–H5) | ✔ | ✔ | ✔ | ✔ (contre-exemples) |

**Constat principal** : le modèle le mieux expliqué (P/D/C) est celui de la question complémentaire. Les modèles qui
font l'aide à la décision ne sont ni formulés ni commentés mathématiquement. Pour un cours de RO, c'est la lacune la
plus coûteuse après la cohérence du récit.

## 3.4 Correspondance formulation / implémentation

| Formulation affichée | Implémentation lue | Correspondance |
|---|---|---|
| Modélisation : PLNE P/D/C, conservation du flot, MTZ `u_i − u_j + 1 ≤ (n−1)(1 − x_ij)` | Utilisée dans E1 (résultats lus dans des fichiers) | Cohérente. Le code d'E1 n'a pas été réexécuté dans cette évaluation. |
| Aide à la décision : « Front exact (arrivée, jours sans eau) par ε-contrainte (ε ← déficit − 1), avec attente » | `front_rcspp` : boucle sur ε, solveur lexicographique, arrêt quand déficit = 0 ou infaisable | Exacte. Pour deux objectifs entiers, l'ε-contrainte avec départage lexicographique énumère tout l'ensemble non dominé ; vérifié (NET-G20-1 : 5 points). |
| Aide à la décision : « vert : efficaces sur 5 critères » | `compromis()` : chemins sans attente ; exclut les arcs fermés **mais pas** les déficits de vivres | Écart (D-07) |
| Aide à la décision : « contraintes saisonnières lues dans le graphe (SUBJECT_TO) » | `vers_modele` n'applique que neige et fermeture ; les autonomies viennent du véhicule ; « chaleur » est ignorée | Écart partiel (D-26) |
| Aide à la décision : « PL des dépôts et dual (le chemin seul est infaisable) » | Appliqué au premier chemin élémentaire dès que le réseau a au plus 6 arcs et que le scénario 1 est infaisable, quelle que soit la cause | Écart (D-06) |
| Aide à la décision / Cartographie : « faisable : non » | `plne()` renvoie faisable = False à la limite de temps, et **jette la solution incumbente de SCIP** | Écart (D-03) ; une « solution faisable sans preuve d'optimalité » n'est jamais montrée |

## 3.5 Vérification indépendante des résultats affichés

**Méthode** :
- lecture des réseaux dans Neo4j par mes propres requêtes Cypher (sans l'adaptateur du projet) ;
- solveur écrit pour l'évaluation : exploration exhaustive des états (nœud, jour, eau, vivres, déficit), sans règle de
  dominance ; l'ensemble non dominé est déduit des déficits minimaux par date d'arrivée.
- Fichiers : `evidence/verification_independante_trajectoires.json` et `scripts_evaluation/verif_independante.py`.

| Réseau, mois, réglage | Valeur affichée par le dashboard | Valeur indépendante | Accord |
|---|---|---|---|
| NET-SIMPLE, janvier | front (6 ; 2) par a1 → a2, (7 ; 1) (Couplage) | (6 ; 2) a1 → a2, (7 ; 1) a3 → a4 | ✔ |
| NET-SAISON, janvier | durée min jour 10 (2 j sans eau) p1 → p2 ; déficit min jour 68 (0) c1 → c2 | (10 ; 2) p1 → p2 ; (68 ; 0) c1 → c2 | ✔ |
| NET-SAISON, mars | jour 8, 0 (sensibilité au mois) | (8 ; 0) | ✔ |
| NET-SAISON, juillet | jour 4, 0, c1 → c2 | (4 ; 0) c1 → c2 | ✔ |
| NET-SAISON, janvier, K-FERM retirée | jour 8, 0, c1 → c2 (Cartographie) | (8 ; 0) c1 → c2 | ✔ |
| NET-PARETO, janvier | (6 ; 2), (7 ; 1), (8 ; 0) ; ε = 0 → c1 → c2 ; ε = 1 → b1 → b2 | (6 ; 2), (7 ; 1), (8 ; 0) | ✔ |
| NET-INCOMPATIBLE, janvier | infaisable (Aide à la décision ; Cartographie ouvert par l'URL) | infaisable | ✔ |
| NET-INCOMPATIBLE après changement de réseau (Cartographie) | **faisable, jour 6, x1 → x2** | sans K-FERM-X : (6 ; 0) x1 → x2 ; avec : infaisable | ✘ **le dashboard calcule le réseau sans contrainte (D-02)** |
| NET-RESSOURCES | infaisable sans dépôt | infaisable | ✔ |
| NET-DYN | jour 6, d1 → d2 | (6 ; 0) d1 → d2 | ✔ |
| NET-DYN + fermeture de d1 | jour 10, 2 j, d3 → d4 | (10 ; 2) d3 → d4 | ✔ |
| NET-G16-2, janvier (étiquetage et PLNE) | (21 ; 9) e003 → … → e032 ; (97 ; 8) | (21 ; 9) même chemin ; (97 ; 8) même chemin | ✔ |
| NET-G16-2, juillet | jour 15, 9 j, e002 → e013 → e024 → e030 | (15 ; 9) même chemin ; front (15 ; 9), (20 ; 8) | ✔ |
| NET-G20-1, janvier, étiquetage | durée min 76 (19) ; déficit min 107 (7) | front (76 ; 19), (93 ; 16), (96 ; 14), (99 ; 12), (107 ; 7) | ✔ |
| NET-G20-1, janvier, **PLNE** | **« faisable : non » + causes d'infaisabilité (Aide à la décision)** | faisable (76 ; 19) | ✘ **limite de temps présentée comme infaisabilité (D-03)** |
| NET-G20-1, juillet | jour 17, 7 j | (17 ; 7) | ✔ |
| PL des dépôts (NET-RESSOURCES) | 11 250 jour·km ; livraisons 10 j en A, 11 j en B ; coûts marginaux 300 / 750 / 750 / 750 | HiGHS (SciPy) : 11 250 ; 10 et 11 ; différences finies +1 jour : 300 / 750 / 750 / 750 | ✔ |
| Grand M (au plus k dépôts) | 0 → infaisable ; 1 → 15 750 ; 2 → 11 250 ; 3 → 11 250 | énumération : identique | ✔ |

**Conclusion** :
- **les solveurs sont justes** : 16 lignes sur 18 en accord ;
- **les deux désaccords viennent de l'interface**, pas des modèles : contraintes perdues au changement de réseau ;
  limite de temps présentée comme une infaisabilité.

**Note sur la dualité** : les duaux bruts d'une autre formulation du même PL (contraintes de besoin et de capacité
séparées) ne sont pas uniques, car le PL est dégénéré. Les « coûts marginaux » affichés correspondent aux différences
finies, c'est-à-dire à la sensibilité du coût à la durée de chaque arc. Le dashboard devrait dire quelle contrainte ils
valorisent.

## 3.6 Statuts de résolution : sont-ils distingués ?

| Situation | Distinguée à l'écran ? | Constat |
|---|---|---|
| Solution optimale | Oui (« faisable : oui » + valeurs) | Le mot « optimal » n'est jamais affiché ; le statut existe dans les données |
| Faisable sans preuve d'optimalité | **Non** | La PLNE jette l'incumbent à la limite de temps ; l'étiquetage est exact, donc jamais concerné |
| Infaisable (prouvé) | Oui, avec diagnostic par itinéraire | Correct pour l'étiquetage (NET-INCOMPATIBLE, NET-RESSOURCES) |
| Calcul interrompu / limite de temps | **Partiellement** | Cartographie affiche le bon message **et** « faisabilité : non » ; Aide à la décision affiche « infaisable » avec de fausses causes |
| Non concluant | Non | Idem |
| Plan annoncé faisable mais irréalisable au rejeu (A) | Partiellement | Le tableau dit « faisable : oui » ; seule la boîte d'explication corrige (D-16) |

## 3.7 Erreurs d'interprétation (et pas seulement de programmation)

1. **Infaisabilité inventée** (D-03) : un calcul non conclu est expliqué par des « causes par itinéraire »
   (fermetures, vivres) qui ne sont pas la raison réelle.
2. **Ravitaillement hors de propos** (D-06) : un PL des dépôts « coût 0 » suggère qu'un ravitaillement corrige une
   fermeture.
3. **Efficacité d'un plan infaisable** (D-07) : un itinéraire violant l'autonomie en vivres est « efficace sur
   5 critères ».
4. **Contraintes « du graphe » surestimées** (D-26) : des contraintes stockées (chaleur, autonomies) sont présentées
   comme imposées au solveur.
5. **Compromis non commentés** (D-22) : attendre 58 jours pour gagner 2 jours sans eau (NET-SAISON) ou 76 jours pour 1
   jour (NET-G16-2) est mathématiquement efficace, mais rarement raisonnable. Le dashboard ne dit pas qu'un point
   efficace n'est pas forcément un bon choix.

## 3.8 Concepts mentionnés mais insuffisamment exploités

- **Dualité** : une ligne de valeurs, sans formulation ni interprétation au-delà du « coût marginal ».
- **Sensibilité** : un tableau par mois ; aucune sensibilité aux paramètres du véhicule (autonomie, vitesse) alors que
  ce sont les leviers de décision naturels.
- **Incertitude** : traitée sur un graphe jouet P/D/C, jamais sur les scénarios de navigation (s, profils climatiques,
  ERA5 contre POWER).
- **PLNE** : présentée comme méthode alternative, mais sans valeur pédagogique visible (même résultat, plus lente,
  parfois non conclue). Il faut l'utiliser pour **montrer** la formulation, pas seulement le temps de calcul.
