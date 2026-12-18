# Alexandre le Grand — Le conquérant optimal ?

*Analyse historique des conquêtes par la théorie des graphes et l'optimisation multicritère (334–323 av. J.-C.)*

Projet universitaire de recherche opérationnelle — élèves ingénieurs en statistique et analyse de l'information

---

## 1. Introduction générale

Entre 334 et 323 av. J.-C., Alexandre III de Macédoine conduit une campagne qui mène son armée de l'Hellespont à
l'Indus. Les historiens anciens et modernes discutent depuis longtemps la logique de ses choix : pourquoi assiéger
Tyr pendant des mois, pourquoi descendre en Égypte avant de marcher vers la Mésopotamie, pourquoi traverser la
Gédrosie ? La recherche opérationnelle fournit un vocabulaire précis — graphes, fonctions objectifs, dominance de
Pareto — pour formuler ce genre de question. Ce projet examine ce que ce vocabulaire permet, et ne permet pas,
d'affirmer.

Le travail comporte deux volets strictement séparés. Le volet **historique** rassemble, vérifie et intègre des
données réelles (lieux antiques, textes d'Arrien, de Plutarque et de Diodore, ports antiques, géographie). Le volet
**expérimental** formule un problème d'optimisation tri-objectif et l'étudie sur des graphes **synthétiques**.
Aucun paramètre numérique n'est attribué à une ville réelle.

## 2. Contexte historique

Notre chronologie de référence suit la datation conventionnelle de Bosworth (Bosworth, 1993) ; Arrien, notre source
narrative principale (Arrien, 1884), date les événements par archontes athéniens et mois attiques. Le
registre constitué pour ce projet compte 25 épisodes, du passage de l'Hellespont (334) à la mort à Babylone
(323), chacun référencé au livre et au chapitre de l'*Anabase*. Les questions logistiques ont été étudiées par
Engels (Engels, 1978) ; la reconstruction de l'itinéraire mésopotamien de 331 reste débattue (Marciak et al., 2022).

Les sources présentent des limites bien connues : Arrien écrit au IIe siècle de notre ère, près de cinq siècles
après les faits, à partir d'auteurs perdus (Ptolémée, Aristobule) ; Plutarque (Plutarque, 1919) compose une
biographie morale ; Diodore (Diodore de Sicile, 1963) compile au Ier siècle av. J.-C.

## 3. Problématique et objectifs

Problématique initiale : *dans quelle mesure les choix historiques d'Alexandre peuvent-ils être expliqués par un
compromis entre la valeur économique et politique des villes, la difficulté des conquêtes et le coût des
déplacements ?*

Objectifs : (1) collecter et documenter des données réelles ; (2) évaluer si les trois critères sont mesurables ;
(3) formuler rigoureusement le problème d'optimisation ; (4) implémenter, valider et comparer des méthodes exactes
et heuristiques ; (5) étudier les compromis multicritères ; (6) confronter ces outils aux observations historiques
sans dépasser ce que les données permettent.

## 4. Revue de littérature

Le problème le plus proche du nôtre est l'*Orienteering Problem* (OP) : trouver un chemin entre deux sommets qui
maximise le profit collecté sous une contrainte de budget (Golden et al., 1987 ; Tsiligirides, 1984), problème NP-difficile
dont Vansteenwegen et al. proposent une revue (Vansteenwegen et al., 2011). Il appartient à la famille des problèmes de
tournées avec profits (Feillet et al., 2005), qui inclut le *Prize-Collecting TSP* (Balas, 1989). L'élimination des
sous-tours par les contraintes de Miller, Tucker et Zemlin (Miller et al., 1960) permet une formulation compacte en PLNE.
Les plus courts chemins relèvent d'algorithmes polynomiaux classiques (Dijkstra, 1959 ; Bellman, 1958 ; Floyd, 1962).
En optimisation multicritère, la somme pondérée ne produit que les solutions supportées, alors que la méthode
ε-contrainte (Haimes et al., 1971) atteint tout le front de Pareto (Ehrgott, 2005) ; l'hypervolume (Zitzler et Thiele, 1999) et
l'espacement (Schott, 1995) mesurent la qualité d'un front approché. Le recuit simulé (Kirkpatrick et al., 1983) est une
métaheuristique de référence. La résolution exacte utilise HiGHS (Huangfu et Hall, 2018) via PuLP (Mitchell et al., 2011) ; les graphes sont
manipulés avec NetworkX (Hagberg et al., 2008) et Neo4j (Neo4j, s.d.).

## 5. Collecte et qualité des données

L'inventaire couvre 34 sources (notebook 01). 28 ont été téléchargées et validées par empreinte
SHA-256 (216 fichiers, 369,3 Mo) : Pleiades (Pleiades, s.d.), la géodatabase des ports antiques
(de Graauw et al., 2013), Natural Earth (Natural Earth, s.d.), les textes d'Arrien (Gutenberg et Perseus), de Plutarque (Perseus),
de Diodore (Perseus en grec, LacusCurtius en anglais), les données de l'Ancient World Mapping Center et le
*Sourcebook* de Fordham. Les autres sont inaccessibles automatiquement (portails sans export, authentification
requise pour les modèles numériques de terrain) ou purement méthodologiques (ORBIS, DARMC, Itiner-e), ces
derniers décrivant d'ailleurs des réseaux d'époque romaine, postérieurs à Alexandre.

Deux défauts de la collecte initiale ont été corrigés : un chemin relatif écrivait les données hors de
`Data/raw/`, et deux URL de LacusCurtius étaient erronées. Pour Plutarque, une alternative légitime (Perseus,
licence CC BY-SA) a été retenue.

## 6. Analyse exploratoire

Pleiades compte 42 545 lieux ; 9 040 se trouvent dans l'emprise d'étude (15–80°E,
20–48°N) avec une datation compatible avec 334–323 (8 132) ou incertaine (908).
L'exploration révèle un **biais de couverture** marqué : la densité de lieux connus s'effondre vers l'est (Iran,
Asie centrale, vallée de l'Indus), précisément là où se déroule la seconde moitié de la campagne. Le rapprochement
exploratoire des toponymes des textes avec Pleiades montre qu'environ un quart des formes sont ambiguës
(homonymes), ce qui interdit toute jointure automatique non contrôlée.

![Biais de couverture : lieux Pleiades par bande de longitude (historique).](../Data/figures/03_indicators/coverage_bias.png)

*Figure — Biais de couverture : lieux Pleiades par bande de longitude (historique).*

## 7. Préparation et intégration des données

La chaîne de traitement (notebook 02) produit huit tables traçables : lieux, noms, événements, observations,
indicateurs économiques, caractéristiques géographiques, connexions et sources. Chaque ligne conserve sa source et
son identifiant d'origine ; les pertes sont journalisées.

Le registre des événements est saisi à la main mais **vérifié par le code** : la traduction d'Arrien est découpée
en ses 205 chapitres, et le toponyme de chaque épisode est recherché dans les chapitres cités
(25/25 vérifiés). De même, chaque observation chiffrée est accompagnée d'une phrase-preuve
recherchée dans le texte de son auteur (8/8 retrouvées). Cette vérification a corrigé une
erreur : la durée de sept mois du siège de Tyr n'est pas chez Arrien mais chez Plutarque (*Alex.* 24) et Diodore
(XVII.46) ; Diodore donne aussi deux mois pour Gaza (XVII.48).

Le rapprochement événements–lieux Pleiades se fait par égalité de noms normalisés. Les homonymes (deux Gaza, deux
Babylone, plusieurs Arbèles) ne sont jamais tranchés automatiquement : une table de résolution documente chaque
choix et le code vérifie que le lieu retenu figure parmi les candidats. Au total 24 épisodes sur 25 sont
localisés (15 par nom unique, 9 par résolution documentée) ; le Rocher sogdien reste non localisé.

![Lieux Pleiades des épisodes documentés ; le tracé suit l'ordre narratif d'Arrien, ce n'est pas un itinéraire (historique).](../Data/figures/03_indicators/map_documented_episodes.png)

*Figure — Lieux Pleiades des épisodes documentés ; le tracé suit l'ordre narratif d'Arrien, ce n'est pas un itinéraire (historique).*

## 8. Théorie des graphes et Neo4j

Le graphe de connaissances (notebook 04) est implanté dans Neo4j 5.26 Community. Ses nœuds représentent lieux,
événements, observations, sources, auteurs et périodes ; ses relations portent systématiquement leur provenance
(`source_id`) et, si pertinent, un niveau d'incertitude. Les contraintes d'unicité rendent l'import idempotent.
Les contrôles par requêtes Cypher donnent zéro relation sans provenance, zéro événement sans source et zéro
observation orpheline. Les indicateurs descriptifs (degrés, densité, composantes connexes) caractérisent surtout
l'état de la documentation : un lieu de fort degré est d'abord un lieu bien renseigné dans Pleiades.

![Sous-graphe Neo4j : événements, lieux et source (historique).](../Data/figures/04_graph/event_subgraph.png)

*Figure — Sous-graphe Neo4j : événements, lieux et source (historique).*

## 9. Modélisation mathématique

Soit un graphe orienté $G=(V,A)$, un départ $s$ et une arrivée $t$. Chaque sommet porte un profit $P_i\ge 0$ et une
difficulté $D_i\ge 0$ ; chaque arc un coût $C_{ij}>0$. Avec $x_{ij}\in\{0,1\}$ (arc emprunté), $y_i\in\{0,1\}$
(sommet visité) et $u_i$ (rang de visite), le problème s'écrit :

$$\max \sum_{i\in V} P_i y_i,\qquad \min \sum_{i\in V} D_i y_i,\qquad \min \sum_{(i,j)\in A} C_{ij}x_{ij}$$

sous les contraintes : un arc sort de $s$ et aucun n'y entre ; un arc entre en $t$ et aucun n'en sort ;
$\sum_{\delta^-(i)}x=\sum_{\delta^+(i)}x=y_i$ pour $i\ne s,t$ ; $y_s=y_t=1$ ; et
$u_i-u_j+1\le(n-1)(1-x_{ij})$ pour tout arc $(i,j)$ avec $j\ne s$ (MTZ).

Ce modèle généralise l'OP (qu'on retrouve en maximisant $P$ sous $C\le B$) et contient le plus court chemin
(minimiser $C$ seul). Il est donc NP-difficile. Les contraintes MTZ sont indispensables : sans elles, la solution
contient des cycles déconnectés du chemin dans 18 instances synthétiques sur 30. Sur un graphe fictif de cinq
sommets, le front de Pareto calculé à la main (quatre chemins non dominés sur six) est retrouvé exactement par
l'énumération et par la PLNE.

![Graphe fictif toy\_A utilisé pour l'exemple résolu à la main (illustratif).](../Data/figures/05_modeling/toy_graph.png)

*Figure — Graphe fictif toy\_A utilisé pour l'exemple résolu à la main (illustratif).*

## 10. Algorithmes d'optimisation

Les plus courts chemins (Dijkstra, Bellman-Ford, Floyd-Warshall) fournissent le point extrême de coût minimal et la
solution initiale des heuristiques ; ils sont vérifiés contre NetworkX. La méthode exacte est la PLNE résolue par
HiGHS (séparation et évaluation), avec un écart d'optimalité de $10^{-9}$ : l'écart par défaut produisait des
solutions faiblement dominées. Trois heuristiques partagent un voisinage d'insertion, de suppression et
d'échange : glouton par insertion, recherche locale et recuit simulé. La PLNE est validée par énumération
exhaustive ; chaque chemin heuristique est contrôlé (départ, arrivée, élémentarité, existence des arcs).

## 11. Optimisation multicritère

Sur une instance de douze sommets, l'énumération des chemins donne le front exact ; on en déduit la table des
gains, les points idéal et nadir, et les normalisations. La somme pondérée n'atteint qu'une petite partie du front
(les points supportés), alors que l'ε-contrainte en atteint davantage pour un nombre de résolutions comparable.
L'analyse des pondérations montre des paliers : une même solution reste optimale sur des plages entières de poids.
Il n'existe pas d'optimum unique sans préférences explicites.

![Projections du front de Pareto exact et solutions des deux scalarisations (expérimental, synthétique).](../Data/figures/07_multiobjective/pareto_projections.png)

*Figure — Projections du front de Pareto exact et solutions des deux scalarisations (expérimental, synthétique).*

## 12. Protocole expérimental

Le plan factoriel croise la taille ($n\in\{10,15,20,30,40,60\}$), la densité ($0{,}15$ ; $0{,}3$), la corrélation
profit–difficulté (0 ; 0,7) et cinq graines, soit 120 instances et 960 exécutions, pour deux
problèmes scalarisés (somme pondérée normalisée, Orienteering avec budget égal à deux fois le coût minimal). La
qualité des fronts est mesurée sur 15 instances dont le front exact est connu. Configuration et résultats bruts
sont conservés dans `results/` ; la commande `python experiments/run_benchmark.py` reproduit l'ensemble.

## 13. Résultats et benchmarking

La PLNE prouve l'optimalité dans 240 cas sur 240, jusqu'à 60 sommets (temps médian de
1,61 s à $n=60$). Toutes les solutions heuristiques sont admissibles, mais elles n'atteignent
l'optimum que dans 36,7 % (glouton), 40,4 % (recherche locale) et
48,8 % (recuit simulé) des cas ; cette fréquence diminue globalement avec la taille et augmente
quand profit et difficulté sont corrélés.

En multicritère, l'ε-contrainte retrouve en moyenne 40,2 % des points du front exact (ratio
d'hypervolume 0,959), contre 17,2 % pour la somme pondérée exacte (ratio 0,815) et
9 % pour la somme pondérée résolue par recherche locale (ratio 0,669). Ces résultats confirment
la théorie : la somme pondérée manque les points non supportés.

![Temps de calcul selon la taille (expérimental, synthétique).](../Data/figures/08_benchmark/runtime_scaling.png)

*Figure — Temps de calcul selon la taille (expérimental, synthétique).*

![Hypervolume et couverture des fronts approchés (expérimental, synthétique).](../Data/figures/08_benchmark/front_quality.png)

*Figure — Hypervolume et couverture des fronts approchés (expérimental, synthétique).*

## 14. Analyse historique et discussion

Côté historique, le registre permet d'affirmer la séquence des épisodes et quelques valeurs chiffrées vérifiées,
mais pas de mesurer la valeur économique ou la difficulté des villes de manière homogène : sur les trois
dimensions, seule la distance est partiellement mesurable, et encore comme borne inférieure à vol d'oiseau
(12 828 km entre épisodes consécutifs localisés, ce qui n'est pas la longueur de la marche). Le choix
d'un homonyme suffit à modifier fortement cet indicateur (près de 50 % pour la confusion entre les deux Gaza).

Côté expérimental, l'analyse de sensibilité montre qu'avec une incertitude de ±20 % sur les paramètres, la solution
optimale reste la même dans 75,3 % des cas seulement et 67 % des points
du front restent Pareto-optimaux ; à ±50 %, ces proportions tombent à 48 % et
43,1 %. Or l'incertitude sur des paramètres antiques est vraisemblablement au moins de cet ordre.

Nous proposons donc une problématique plus défendable : *quelles conditions de données une analyse multicritère
d'une campagne antique doit-elle satisfaire pour qu'une conclusion d'optimalité soit justifiée, et les sources sur
Alexandre les satisfont-elles ?* La réponse du projet est négative mais quantifiée.

![Robustesse des conclusions d'optimalité à l'incertitude des paramètres (expérimental, synthétique).](../Data/figures/09_sensitivity/robustness_vs_uncertainty.png)

*Figure — Robustesse des conclusions d'optimalité à l'incertitude des paramètres (expérimental, synthétique).*

## 15. Limites scientifiques

Registre limité à 25 épisodes et dominé par une source (Arrien) ; années conventionnelles ; géographie moderne
(côtes et fleuves ont changé) ; absence de relief (aucun modèle numérique de terrain obtenu) ; données monétaires non
intégrées ; instances synthétiques géométriques uniquement ; temps mesurés sur une seule machine ; heuristiques
volontairement simples ; pas de benchmark public multicritère directement comparable.

## 16. Conclusion et perspectives

Le projet livre une chaîne reproductible et testée : des données réelles tracées jusqu'au passage cité, un graphe
de connaissances avec provenance, un modèle d'optimisation tri-objectif rigoureusement formulé et validé, et une
étude expérimentale des méthodes exactes, heuristiques et multicritères. Sa conclusion principale est que **les
données disponibles ne permettent ni d'affirmer ni d'infirmer l'optimalité des choix d'Alexandre** : la valeur et
la difficulté ne sont pas mesurables de façon homogène, et les conclusions d'optimalité deviennent instables sous
une incertitude réaliste. Perspectives : intégrer les données numismatiques datées, un modèle numérique de
terrain, et des paramètres sous forme d'intervalles traités par optimisation robuste.

## 17. Bibliographie

- Arrien. (1884). *The Anabasis of Alexander; or, The History of the Wars and Conquests of Alexander the Great*. Hodder and Stoughton. Project Gutenberg, eBook no 46976, https://www.gutenberg.org/ebooks/46976.
- Balas, Egon. (1989). *The Prize Collecting Traveling Salesman Problem*. Networks. vol. 19. p. 621–636. https://doi.org/10.1002/net.3230190602.
- Bellman, Richard. (1958). *On a Routing Problem*. Quarterly of Applied Mathematics. vol. 16. p. 87–90. https://doi.org/10.1090/qam/102435.
- Bosworth, A. B.. (1993). *Conquest and Empire: The Reign of Alexander the Great*. Cambridge University Press. https://doi.org/10.1017/CBO9780511518539. 1re édition 1988 ; la DOI désigne l'édition de 1993 (Crossref, vérifié le 2026-12-12).
- Dijkstra, E. W.. (1959). *A Note on Two Problems in Connexion with Graphs*. Numerische Mathematik. vol. 1. p. 269–271. https://doi.org/10.1007/BF01386390.
- Diodore de Sicile. (1963). *Library of History, Volume VIII: Books 16.66–17*. Harvard University Press. Texte en ligne : LacusCurtius, https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Diodorus_Siculus/.
- Ehrgott, Matthias. (2005). *Multicriteria Optimization*. Springer. https://doi.org/10.1007/3-540-27659-9.
- Engels, Donald W.. (1978). *Alexander the Great and the Logistics of the Macedonian Army*. University of California Press.
- Feillet, Dominique and Dejax, Pierre and Gendreau, Michel. (2005). *Traveling Salesman Problems with Profits*. Transportation Science. vol. 39. p. 188–205. https://doi.org/10.1287/trsc.1030.0079.
- Floyd, Robert W.. (1962). *Algorithm 97: Shortest Path*. Communications of the ACM. vol. 5. p. 345. https://doi.org/10.1145/367766.368168.
- Golden, Bruce L. and Levy, Larry and Vohra, Rakesh. (1987). *The Orienteering Problem*. Naval Research Logistics. vol. 34. p. 307–318. https://doi.org/10.1002/1520-6750(198706)34:3<307::AID-NAV3220340302>3.0.CO;2-D.
- Hagberg, Aric A. and Schult, Daniel A. and Swart, Pieter J.. (2008). *Exploring Network Structure, Dynamics, and Function using NetworkX*. Proceedings of the 7th Python in Science Conference (SciPy 2008). p. 11–15.
- Haimes, Yacov Y. and Lasdon, Leon S. and Wismer, David A.. (1971). *On a Bicriterion Formulation of the Problems of Integrated System Identification and System Optimization*. IEEE Transactions on Systems, Man, and Cybernetics. vol. SMC-1. p. 296–297. https://doi.org/10.1109/TSMC.1971.4308298.
- Huangfu, Q. and Hall, J. A. J.. (2018). *Parallelizing the Dual Revised Simplex Method*. Mathematical Programming Computation. vol. 10. p. 119–142. https://doi.org/10.1007/s12532-017-0130-5.
- Kirkpatrick, S. and Gelatt, C. D. and Vecchi, M. P.. (1983). *Optimization by Simulated Annealing*. Science. vol. 220. p. 671–680. https://doi.org/10.1126/science.220.4598.671.
- Marciak, Micha\l and Sobiech, Marcin and Pirowski, Tomasz. (2022). *Alexander the Great in Mesopotamia in 331 BCE*. Antichthon. vol. 56. p. 77–104. https://doi.org/10.1017/ann.2022.11.
- Miller, C. E. and Tucker, A. W. and Zemlin, R. A.. (1960). *Integer Programming Formulation of Traveling Salesman Problems*. Journal of the ACM. vol. 7. p. 326–329. https://doi.org/10.1145/321043.321046.
- Mitchell, Stuart and O'Sullivan, Michael and Dunning, Iain. (2011). *PuLP: A Linear Programming Toolkit for Python*. The University of Auckland. Version 4.3.1 utilisée.
- Natural Earth. (s.d.). *Natural Earth: Free vector and raster map data at 1:10m*. https://www.naturalearthdata.com. Domaine public.
- Neo4j, Inc.. (s.d.). *Neo4j Operations Manual and Cypher Manual, version 5*. https://neo4j.com/docs/. Neo4j 5.26 Community Edition utilisé.
- Pleiades. (s.d.). *Pleiades: A Gazetteer of Past Places*. https://pleiades.stoa.org. Export CSV « latest» téléchargé le 2026-12-09 (https://atlantides.org/downloads/pleiades/dumps/).
- Plutarque. (1919). *Lives, Volume VII: Demosthenes and Cicero. Alexander and Caesar*. Harvard University Press. Texte TEI : Perseus canonical-greekLit, tlg0007.tlg047.perseus-eng2, https://github.com/PerseusDL/canonical-greekLit.
- Schott, Jason R.. (1995). *Fault Tolerant Design Using Single and Multicriteria Genetic Algorithm Optimization*. Massachusetts Institute of Technology.
- Tsiligirides, T.. (1984). *Heuristic Methods Applied to Orienteering*. Journal of the Operational Research Society. vol. 35. p. 797–809. https://doi.org/10.1057/jors.1984.162.
- Vansteenwegen, Pieter and Souffriau, Wouter and Van Oudheusden, Dirk. (2011). *The Orienteering Problem: A Survey*. European Journal of Operational Research. vol. 209. p. 1–10. https://doi.org/10.1016/j.ejor.2010.03.045.
- Zitzler, Eckart and Thiele, Lothar. (1999). *Multiobjective Evolutionary Algorithms: A Comparative Case Study and the Strength Pareto Approach*. IEEE Transactions on Evolutionary Computation. vol. 3. p. 257–271. https://doi.org/10.1109/4235.797969.
- de Graauw, Arthur and Maione-Downing, Brendan and McCormick, Michael. (2013). *Geodatabase of Ancient Ports and Harbours*. Harvard Dataverse, DARMC Scholarly Data Series. https://doi.org/10.7910/DVN/3KQFUT. conditions d'utilisation propres au jeu de données (« Custom terms ») ; métadonnées DataCite vérifiées le 2026-12-12.

## 18. Annexes

### A. Chiffres clés (results/key_numbers.json)

| Indicateur | Valeur |
|---|---|
| `raw_files` | 216 |
| `raw_size_mb` | 369,3 |
| `sources_downloaded` | 28 |
| `pleiades_places_total` | 42 545 |
| `places_in_scope` | 9 040 |
| `places_compatible` | 8 132 |
| `places_uncertain_date` | 908 |
| `events` | 25 |
| `events_toponym_verified` | 25 |
| `events_located` | 24 |
| `events_located_unique` | 15 |
| `events_located_resolved` | 9 |
| `observations` | 8 |
| `observations_verified` | 8 |
| `succession_km_total` | 12 828 |
| `bench_instances` | 120 |
| `bench_runs` | 960 |
| `bench_milp_optimal` | 240 |
| `bench_milp_total` | 240 |
| `bench_milp_median_s_n60` | 1,61 |
| `bench_n_max` | 60 |
| `opt_rate_Glouton` | 36,7 |
| `opt_rate_Recherche locale` | 40,4 |
| `opt_rate_Recuit simulé` | 48,8 |
| `front_eps_coverage_pct` | 40,2 |
| `front_eps_hv` | 0,959 |
| `front_ws_coverage_pct` | 17,2 |
| `front_ws_hv` | 0,815 |
| `front_ws_ls_coverage_pct` | 9 |
| `front_ws_ls_hv` | 0,669 |
| `front_instances` | 15 |
| `toy_paths` | 6 |
| `toy_front_size` | 4 |
| `mtz_instances` | 30 |
| `mtz_instances_with_subtour` | 18 |
| `sens_same_solution_pct_eps5` | 93,7 |
| `sens_pareto_survival_pct_eps5` | 90,3 |
| `sens_same_solution_pct_eps10` | 86,3 |
| `sens_pareto_survival_pct_eps10` | 81,9 |
| `sens_same_solution_pct_eps20` | 75,3 |
| `sens_pareto_survival_pct_eps20` | 67 |
| `sens_same_solution_pct_eps30` | 64,7 |
| `sens_pareto_survival_pct_eps30` | 57,2 |
| `sens_same_solution_pct_eps50` | 48 |
| `sens_pareto_survival_pct_eps50` | 43,1 |

### B. Reproduction

Voir `README.md` : tests (`pytest`), pipeline, benchmark, exécution des notebooks.
