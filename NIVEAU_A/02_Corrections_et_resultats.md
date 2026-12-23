# Corrections et portée des résultats du niveau A

Ce document distingue les contre-exemples, les corrections du code actif et les mesures recalculées. Les [46 fiches](04_Registre_Problemes.csv) renvoient aux fichiers et preuves. Les numéros de ligne des onze colonnes historiques désignent la version auditée. Le [journal de provenance](03_Provenance_et_reproduction.md) précise les limites de réutilisation.

## 1. Quatre défauts critiques reproduits

Les [15 cas en échec avant correction](avant_p0.log) couvrent un front, neuf plans, deux formulations de stocks et trois départages. Un [premier passage](apres_p0.log) a encore mis en évidence une dégradation à 10⁻⁶. Après resserrement des tolérances, la [série ciblée](apres_p0_strict.log) passe. Les témoins sont dans [test_niveau_a.py](../tests/test_niveau_a.py). Les contrôles de plus grande taille utilisent les oracles décrits ci-dessous.

### M01 · Un point efficace pouvait manquer

Le plafond implicite de 50 appels interrompait la recherche sans exposer l’arrêt. Dans le réseau témoin, les 51 branches donnent exactement (temps, déficit) = (112+i, 50−i), pour i entier de 0 à 50. Chaque gain de déficit coûte un jour. Aucune branche ne domine une autre. Le budget zéro exige le dernier point (162, 0).

Dans [model.py](../src/logistics/model.py), la méthode résout sous la borne courante, exige un optimum puis impose ε suivant = déficit − 1. L’intégralité garantit le progrès. Une arrivée strictement croissante est contrôlée. Un déficit nul ou une preuve d’infaisabilité du budget suivant termine le front du domaine demandé. Une interruption, un statut incertain ou un plafond choisi donnent un front marqué incomplet, un motif et la prochaine borne. Le test retrouve 51 points, puis 50 avec `complet=False` et ε suivant nul. La garantie concerne les vecteurs et le domaine initial de ε. Elle ne dénombre pas les chemins équivalents.

### M02 · Un préfixe pouvait être accepté comme un voyage entier

L’itération simultanée des arcs et des attentes s’arrêtait à la liste la plus courte. La simulation pouvait réduire trois jours à un et accepter des tronçons disjoints. Le validateur contrôle désormais cardinalité, attentes entières positives ou nulles autorisées, identité et contenu de chaque arc, continuité, origine et destination. Neuf plans mal formés sont rejetés. Le témoin valide dure trois jours. Une route vide est possible si le départ est l’arrivée, avec durée et déficit nuls.

La validité structurelle précède la simulation. Pour une étape i, le départ vaut l’arrivée précédente plus l’attente autorisée. L’arrivée ajoute la durée calculée à cette date. Les ressources consommées, recharges, fermetures, horizon et budget déterminent ensuite l’admissibilité. Le diagnostic d’un manque sur un parcours imposé ne constitue pas une solution réalisable du problème contraint. Les cas limites couvrent les vitesses, capacités, unités, valeurs non finies, mois, douze valeurs climatiques et changements de période.

### M03 · Les livraisons répétées étaient écrasées

Les variables du programme linéaire étaient indexées par passage. Le dictionnaire de restitution utilisait le lieu comme clé unique. Au second passage en A, une livraison en remplaçait une autre. La somme affichée tombait à neuf pour douze jours servis. Sur S → A → B → A → T, le témoin donne le bilan suivant pour le PL et le PLNE.

| Jour du départ | Lieu | Livraison en jours | Besoin de l’étape | Contribution au coût |
|---:|---|---:|---:|---:|
| 0 | S | 3 | 3 | 0 |
| 3 | A | 3 | 3 | 9 |
| 6 | B | 3 | 3 | 18 |
| 9 | A | 3 | 3 | 27 |
| **Total** | **4 départs** | **12** | **12** | **54** |

Le stock après chargement est borné par la capacité et doit couvrir l’étape. Le reliquat est transmis à la visite suivante. Le total par lieu devient S = 3, A = 6, B = 3. L’objectif existant pondère les charges facturées par le cumul de parcours, ici 3 × (0 + 3 + 6 + 9). Les visites, dates et contributions sont consultables et les sensibilités de contraintes partageant une clé sont cumulées. Le quota K limite les visites facturées, hors origine et ressources gratuites. K = 2 est insuffisant dans ce témoin. Compter des sites distincts constituerait une autre formulation.

La [page des scénarios](../dashboard/pages/p16_scenarios.py) et son [service](../dashboard/services/logistics.py) transmettent le scénario et restituent le calendrier retenu. M2 et M3 évaluent un chemin imposé sans attente, en contrôlant les fermetures au départ. Les attentes optimisées de M1 ne sont pas implicitement transférées. Une solution commune aux deux problèmes exige des hypothèses identiques.

### M04 · Le départage pouvait diminuer la valeur principale

Une perturbation fixe de 10⁻⁴ dans le score pouvait favoriser le candidat à P = 1 devant celui à P = 1,0001. Un facteur arbitrairement petit ne garantit pas l’ordre lexicographique pour tous les écarts de score.

[exact.py](../src/optimization/exact.py) optimise d’abord le score demandé. Après preuve d’optimalité, la deuxième résolution impose l’égalité au score brut du premier témoin et maximise P/sP − D/sD − C/sC avec le temps restant. Les écarts absolu et relatif demandés au solveur sont nuls, les tolérances de faisabilité valent 10⁻⁹. Le code réévalue le score sans l’arrondir et conserve le premier témoin si le verrou est violé. Le statut secondaire reste distinct. Les contre-exemples à écarts 10⁻⁴ et 10⁻⁶, l’égalité réelle et la cellule infaisable sont confrontés à l’énumération. L’égalité protège la valeur obtenue en phase 1 dans l’arithmétique utilisée. Les solveurs flottants gardent leurs limites numériques.

## 2. Étendue des garanties mathématiques

- **M05 et M11.** Une réponse réalisable sous limite de temps ne prouve pas l’optimalité. La résolution expose code natif, borne et statut. ABNORMAL reste une erreur. La grille stocke les preuves de chaque cellule et ne certifie que les budgets effectivement échantillonnés. Dans le [branchement pédagogique](../src/optimization/simplex.py), la borne de 1,5 à un nœud laisse une recherche ouverte. Trois nœuds établissent l’optimum entier 1.
- **M06 à M10.** Les contrôles incluent l’origine égale à la destination, les entrées invalides, la prise en compte des retours jusqu’à l’horizon, les dates des dépôts et l’interdiction d’attendre. Le cycle de ravitaillement restitue (6, 4). La recherche exhaustive reste réservée aux petits graphes. Les transitions sans attente concordent entre étiquetage, arrivée minimale, énumération et PLNE.
- **Contrôle indépendant.** [verifications.py](verifications.py) reprend les fonctions d’énumération séparées de l’audit pour éviter de comparer le solveur à lui-même. Sur [100 réseaux](m1.csv), dont 60 sans solution, zéro désaccord pour la programmation dynamique et SCIP. Sur [324 cas de stocks](depots.csv), zéro désaccord avec l’oracle. Les tests manuels vérifient en plus le détail des visites, qu’une égalité des coûts ne suffirait pas à contrôler. Voir les [totaux](oracles.json).

## 3. Recalcul limité aux sorties exposées

Le protocole A réemploie les paramètres de [V1](../results/benchmark_config.json). Les générateurs, métriques et instances sont communs aux deux versions. L’énumération des chemins donne un contrôle indépendant de la PLNE, conditionnel aux mêmes données et définitions. Les résultats A ne remplacent aucune ligne des fichiers historiques.

1. [240 références PLNE](references_v1.csv) sont réévaluées avec leurs scalarisations, 30 s de budget par cas. Les vecteurs sont inchangés, les scores concordent à moins de 10⁻⁸ et les résolutions primaires sont optimales.
2. [verification_v1.py](verification_v1.py) reconstruit les 15 petites instances, avec densité 0,35 et corrélation 0,5. Les [1 785 contrôles](cellules_v1.csv) incluent 960 cellules ε et 825 pondérations. L’objectif optimal ou l’infaisabilité concorde avec l’énumération dans tous les cas.
3. Les [30 ensembles de vecteurs](fronts_v1.csv) sont comparés par méthode et par instance. Vingt-huit coïncident. [impact_v1.py](impact_v1.py) vérifie que les deux points entrants appartiennent au front exact, que les deux sortants en sont absents, puis reconstitue les indicateurs initiaux avant le recalcul. Les deux corrections concernent le chemin de résolution modifié. On ne peut attribuer rétrospectivement chaque choix historique au seul coefficient de perturbation.

| Instance et méthode | Vecteur (P, D, C) avant → après | Points du front exact | Couverture | Rapport d’hypervolume |
|---|---|---:|---:|---:|
| n = 9, graine 2, pondération | (21,72 / 17,63 / 325) → (21,72 / 17,63 / 322,3) | 4 → 5 | 30,77 → 38,46 % | 0,784751 → 0,786563 |
| n = 11, graine 4, ε | (36,96 / 36,79 / 393,8) → (36,96 / 36,79 / 390,5) | 24 → 25 | 24,74 → 25,77 % | 0,946948 → 0,946955 |

Les [écarts détaillés](indicateurs_revises.csv) incluent l’espacement. Les copies [points A](front_points_v1_A.csv) et [qualité A](front_quality_v1_A.csv) gardent les autres observations. Les temps des deux lignes révisées sont laissés vides. Aucun gain temporel n’est inféré. Les couvertures moyennes révisées sont 40,28 % pour ε et 17,75 % pour la pondération. Les rapports moyens d’hypervolume sont 0,959368 et 0,815016.

E1 utilise le critère principal sans ce départage. E2 suit un protocole distinct. Les heuristiques, E1 et E2 n’ont pas été relancées. Les premiers témoins M01–M03 sont des contre-exemples construits. Ils n’autorisent aucune correction conjecturale de séries anciennes en l’absence d’une trace défectueuse.

## 4. Temps, connectivité et sensibilité

### Calendrier et charge de marche

Le protocole civil transforme les heures de l’étape a en jours nominaux dₐ = max(1, arrondi(hₐ / 7)). L’arrondi au plus proche autorise un dépassement local. Un mois du modèle dure 30 jours. Le mois du départ détermine la fermeture, le doublement éventuel pour neige et la fraction d’exposition. L’attente précède la marche. Une deuxième accumulation vérifie date d’arrivée, attente totale et exposition par étape sur les [16 couples scénario-mois](civils.json). Les **87 témoins** conservent T, E, les arcs, les départs et les attentes. Il s’agit du calcul de base aux quatre mois étudiés, sans nouvelle exploration paramétrique.

Le [contrôle horaire](../src/graphs/temps_civil.py) compare séparément Σhₐ et 7Σdₐ, hors neige et attentes. Il réconcilie les [87 lignes de l’audit](../AUDIT_INDEPENDANT/evidence/heures_87.csv) avec les étapes chargées. Chaque trajet comporte au moins une étape en dépassement. Le cumul est positif dans 75 cas, dont 55 sur S1, 20 sur X1 et aucun sur S3. L’audit tient compte de la précision au centième d’heure.

Pour S1 en juillet, le parcours rapide représente 98 jours nominaux et 714,37 h pour 686 h nominales. L’écart est de +28,37 h, avec 16 étapes sur 22 en dépassement. Le plafond par étape Σ max(1, ⌈hₐ/7⌉) donne 114 jours sur ce même tracé hors neige et attente. Ce diagnostic ne réoptimise ni le chemin ni le calendrier. Le [minimum continu antérieur](../AUDIT_INDEPENDANT/evidence/terrain.json) de 694,73 h sur le réseau fin dépasse lui-même 686 h. L’interprétation en plafond strict est invalidée. La convention nominale est respectée et désormais explicite.

[Neo4j](../tools/neo4j_civil.py) enregistre les heures sur les nouvelles étapes. Pour une base antérieure, le [lecteur](../src/graphs/civil.py) et l’[affichage civil](../dashboard/components/civil.py) exploitent, si possible, les [horaires des témoins](../dashboard/horaires_reference.json) pour le gel identifié. Un horaire absent reste indisponible. La base d’usage n’a pas nécessité de réimport.

### Diagnostic des échecs

| Observation | Conclusion permise | Ce qui reste inconnu |
|---|---|---|
| S2, 64 échecs dans la série existante | Les composantes comptent 93, 55, 1 et 1 sommets. Les 12 paires traversantes parmi 255 touchent un isolé. Aucune ne relie directement les deux grands groupes | L’existence d’une route historiquement attestée. Le raster terrestre relie les deux extrémités |
| X1, quatre échecs à φ = 0,6 | À 20 jours d’adjacence, le graphe d’étapes est rompu. À 40 jours, le contrôle antérieur retrouve 65 jours nominaux hors saisons | La faisabilité réelle de longues étapes sans halte documentée |
| Chemin topologique présent, horizon réduit | Sur S3 en juillet, H = 30 donne 5 jours, H = 4 est infaisable et H = 30 redonne 5 | Les conditions réelles hors modèle |
| Front non vide, aucun point dans le budget | Le budget exclut les options calculées | Une impossibilité physique du trajet |

La [contre-épreuve de coupure](../AUDIT_INDEPENDANT/evidence/coupure.json) distingue arbre de candidats et réseau final. L’exclusion expérimentale de deux isolés lors du seul voisinage change les candidats. Aucune liaison n’a été ajoutée. Les [statistiques](../AUDIT_INDEPENDANT/evidence/statistiques.json) et le [test de seuil](../AUDIT_INDEPENDANT/evidence/terrain.json) restent les mesures de sensibilité disponibles. Les routes AWMC de l’emprise se répartissent en 1 050 à l’ouest, 14 au centre et zéro à l’est pour 718 lieux orientaux. Une lacune documentaire ne prouve aucune impossibilité physique. Les surfaces modernes et corridors hypothétiques demeurent des approximations pour des scénarios civils.

### Hypothèses et données auxiliaires

Le [test H2](../src/geonet/bicritere.py) écarte désormais les chemins fermés et hors horizon avant de compter les k admis. Les rapports sont comparés par produits croisés. S1 en juillet donne le même couple (98, 98) pour les 50 chemins simples rapides et 42 vecteurs sur le front dynamique. Les deux familles explorées diffèrent. La corrélation sur le couple constant est indéfinie. S3 n’a qu’un vecteur par mois. Le rejet de H2 reste justifié dans les deux cas. S2 reste hors conclusion.

Le [contrôle de H3](../AUDIT_INDEPENDANT/evidence/proportions.json) porte sur des enveloppes. Le réglage de juillet se situe 55,7 km sous la borne textuelle de S1 et 4,3 km au-dessus de celle de S3. Les cinq jours de S3 dépassent les trois jours de la source. Le recouvrement des plages est conservé, avec sa portée de pilote. Aucune validation indépendante du tracé antique n’en découle.

Dans [harmonise.py](../src/geodata/harmonise.py), les coordonnées hors domaine et la sentinelle (0, 0) sont écartées. Cette dernière est invalide dans cette couche régionale. Parmi les objets précédemment retenus, **23 nœuds et 102 arêtes incidentes** sont isolés. Les compteurs bruts de lecture et les différences entre couches ont des périmètres distincts. La [copie contrôlée](orbis_controle.gpkg) passe de 298 à 275 nœuds et de 906 à 804 arêtes. Le contrôle vérifie chaque extrémité et l’ensemble exact des arêtes restantes. La [médiane de sinuosité](orbis.json) passe de 1,113285 à 1,137507, la vitesse médiane de 120,23 à 120,04 km/j et le nombre de sinuosités sous 0,99 de 236 à 134. Ces 134 valeurs méritent une revue séparée. [La liste des exclusions](orbis_aretes_isolees.csv) est conservée. La couche comparative ORBIS ne détermine pas les 87 solutions civiles.

## 5. Décision sur les conclusions

| Classe | Résultat et portée |
|---|---|
| **Maintenue** | Les 240 références PLNE et les 87 témoins civils, le classement moyen ε devant pondération sur les 15 instances, le rejet de H2, le recouvrement H3 et les échecs de connectivité constatés |
| **Renforcée** | La validité des solutions dans le domaine testé par les contrôles indépendants, l’explication par visite, le diagnostic de connectivité et les preuves de restauration Neo4j |
| **Révisée** | Deux vecteurs V1 et leurs indicateurs, les statistiques de la couche ORBIS contrôlée et la portée de la conversion horaire |
| **Invalidée** | Les anciennes garanties générales de complétude implicite et de départage sans perte, l’acceptabilité des plans tronqués, la somme de neuf jours du témoin répété et toute lecture des 98 jours comme un plafond strict de sept heures |
