# Introduction générale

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

# Contexte historique

Notre chronologie de référence suit la datation conventionnelle de Bosworth [@bosworth1988] ; Arrien, notre source
narrative principale [@arrian_chinnock1884], date les événements par archontes athéniens et mois attiques. Le
registre constitué pour ce projet compte {events} épisodes, du passage de l'Hellespont (334) à la mort à Babylone
(323), chacun référencé au livre et au chapitre de l'*Anabase*. Les questions logistiques ont été étudiées par
Engels [@engels1978] ; la reconstruction de l'itinéraire mésopotamien de 331 reste débattue [@marciak2022].

Les sources présentent des limites bien connues : Arrien écrit au IIe siècle de notre ère, près de cinq siècles
après les faits, à partir d'auteurs perdus (Ptolémée, Aristobule) ; Plutarque [@plutarch_perrin1919] compose une
biographie morale ; Diodore [@diodorus_welles1963] compile au Ier siècle av. J.-C.

# Problématique et objectifs

Problématique initiale : *dans quelle mesure les choix historiques d'Alexandre peuvent-ils être expliqués par un
compromis entre la valeur économique et politique des villes, la difficulté des conquêtes et le coût des
déplacements ?*

Objectifs : (1) collecter et documenter des données réelles ; (2) évaluer si les trois critères sont mesurables ;
(3) formuler rigoureusement le problème d'optimisation ; (4) implémenter, valider et comparer des méthodes exactes
et heuristiques ; (5) étudier les compromis multicritères ; (6) confronter ces outils aux observations historiques
sans dépasser ce que les données permettent.

# Revue de littérature

Le problème le plus proche du nôtre est l'*Orienteering Problem* (OP) : trouver un chemin entre deux sommets qui
maximise le profit collecté sous une contrainte de budget [@golden1987; @tsiligirides1984], problème NP-difficile
dont Vansteenwegen et al. proposent une revue [@vansteenwegen2011]. Il appartient à la famille des problèmes de
tournées avec profits [@feillet2005], qui inclut le *Prize-Collecting TSP* [@balas1989]. L'élimination des
sous-tours par les contraintes de Miller, Tucker et Zemlin [@mtz1960] permet une formulation compacte en PLNE.
Les plus courts chemins relèvent d'algorithmes polynomiaux classiques [@dijkstra1959; @bellman1958; @floyd1962].
En optimisation multicritère, la somme pondérée ne produit que les solutions supportées, alors que la méthode
ε-contrainte [@haimes1971] atteint tout le front de Pareto [@ehrgott2005] ; l'hypervolume [@zitzler1999] et
l'espacement [@schott1995] mesurent la qualité d'un front approché. Le recuit simulé [@kirkpatrick1983] est une
métaheuristique de référence. La résolution exacte utilise HiGHS [@huangfu2018] via PuLP [@pulp] ; les graphes sont
manipulés avec NetworkX [@networkx2008] et Neo4j [@neo4jdocs].

# Collecte et qualité des données

L'inventaire couvre 34 sources (notebook 01). {sources_downloaded} ont été téléchargées et validées par empreinte
SHA-256 ({raw_files} fichiers, {raw_size_mb} Mo) : Pleiades [@pleiades], la géodatabase des ports antiques
[@degraauw2014], Natural Earth [@naturalearth], les textes d'Arrien (Gutenberg et Perseus), de Plutarque (Perseus),
de Diodore (Perseus en grec, LacusCurtius en anglais), les données de l'Ancient World Mapping Center et le
*Sourcebook* de Fordham. Les autres sont inaccessibles automatiquement (portails sans export, authentification
requise pour les modèles numériques de terrain) ou purement méthodologiques (ORBIS, DARMC, Itiner-e), ces
derniers décrivant d'ailleurs des réseaux d'époque romaine, postérieurs à Alexandre.

Deux défauts de la collecte initiale ont été corrigés : un chemin relatif écrivait les données hors de
`Data/raw/`, et deux URL de LacusCurtius étaient erronées. Pour Plutarque, une alternative légitime (Perseus,
licence CC BY-SA) a été retenue.

# Analyse exploratoire

Pleiades compte {pleiades_places_total} lieux ; {places_in_scope} se trouvent dans l'emprise d'étude (15–80°E,
20–48°N) avec une datation compatible avec 334–323 ({places_compatible}) ou incertaine ({places_uncertain_date}).
L'exploration révèle un **biais de couverture** marqué : la densité de lieux connus s'effondre vers l'est (Iran,
Asie centrale, vallée de l'Indus), précisément là où se déroule la seconde moitié de la campagne. Le rapprochement
exploratoire des toponymes des textes avec Pleiades montre qu'environ un quart des formes sont ambiguës
(homonymes), ce qui interdit toute jointure automatique non contrôlée.

# Préparation et intégration des données

La chaîne de traitement (notebook 02) produit huit tables traçables : lieux, noms, événements, observations,
indicateurs économiques, caractéristiques géographiques, connexions et sources. Chaque ligne conserve sa source et
son identifiant d'origine ; les pertes sont journalisées.

Le registre des événements est saisi à la main mais **vérifié par le code** : la traduction d'Arrien est découpée
en ses 205 chapitres, et le toponyme de chaque épisode est recherché dans les chapitres cités
({events_toponym_verified}/{events} vérifiés). De même, chaque observation chiffrée est accompagnée d'une phrase-preuve
recherchée dans le texte de son auteur ({observations_verified}/{observations} retrouvées). Cette vérification a corrigé une
erreur : la durée de sept mois du siège de Tyr n'est pas chez Arrien mais chez Plutarque (*Alex.* 24) et Diodore
(XVII.46) ; Diodore donne aussi deux mois pour Gaza (XVII.48).

Le rapprochement événements–lieux Pleiades se fait par égalité de noms normalisés. Les homonymes (deux Gaza, deux
Babylone, plusieurs Arbèles) ne sont jamais tranchés automatiquement : une table de résolution documente chaque
choix et le code vérifie que le lieu retenu figure parmi les candidats. Au total {events_located} épisodes sur {events} sont
localisés ({events_located_unique} par nom unique, {events_located_resolved} par résolution documentée) ; le Rocher sogdien reste non localisé.

# Théorie des graphes et Neo4j

Le graphe de connaissances (notebook 04) est implanté dans Neo4j 5.26 Community. Ses nœuds représentent lieux,
événements, observations, sources, auteurs et périodes ; ses relations portent systématiquement leur provenance
(`source_id`) et, si pertinent, un niveau d'incertitude. Les contraintes d'unicité rendent l'import idempotent.
Les contrôles par requêtes Cypher donnent zéro relation sans provenance, zéro événement sans source et zéro
observation orpheline. Les indicateurs descriptifs (degrés, densité, composantes connexes) caractérisent surtout
l'état de la documentation : un lieu de fort degré est d'abord un lieu bien renseigné dans Pleiades.

# Modélisation mathématique

Soit un graphe orienté $G=(V,A)$, un départ $s$ et une arrivée $t$. Chaque sommet porte un profit $P_i\ge 0$ et une
difficulté $D_i\ge 0$ ; chaque arc un coût $C_{ij}>0$. Avec $x_{ij}\in\{0,1\}$ (arc emprunté), $y_i\in\{0,1\}$
(sommet visité) et $u_i$ (rang de visite), le problème s'écrit :

$$\max \sum_{i\in V} P_i y_i,\qquad \min \sum_{i\in V} D_i y_i,\qquad \min \sum_{(i,j)\in A} C_{ij}x_{ij}$$

sous les contraintes : un arc sort de $s$ et aucun n'y entre ; un arc entre en $t$ et aucun n'en sort ;
$\sum_{\delta^-(i)}x=\sum_{\delta^+(i)}x=y_i$ pour $i\ne s,t$ ; $y_s=y_t=1$ ; et
$u_i-u_j+1\le(n-1)(1-x_{ij})$ pour tout arc $(i,j)$ avec $j\ne s$ (MTZ).

Ce modèle généralise l'OP (qu'on retrouve en maximisant $P$ sous $C\le B$) et contient le plus court chemin
(minimiser $C$ seul). Il est donc NP-difficile. Les contraintes MTZ sont indispensables : sans elles, la solution
contient des cycles déconnectés du chemin dans {mtz_instances_with_subtour} instances synthétiques sur {mtz_instances}. Sur un graphe fictif de cinq
sommets, le front de Pareto calculé à la main (quatre chemins non dominés sur six) est retrouvé exactement par
l'énumération et par la PLNE.

# Algorithmes d'optimisation

Les plus courts chemins (Dijkstra, Bellman-Ford, Floyd-Warshall) fournissent le point extrême de coût minimal et la
solution initiale des heuristiques ; ils sont vérifiés contre NetworkX. La méthode exacte est la PLNE résolue par
HiGHS (séparation et évaluation), avec un écart d'optimalité de $10^{-9}$ : l'écart par défaut produisait des
solutions faiblement dominées. Trois heuristiques partagent un voisinage d'insertion, de suppression et
d'échange : glouton par insertion, recherche locale et recuit simulé. La PLNE est validée par énumération
exhaustive ; chaque chemin heuristique est contrôlé (départ, arrivée, élémentarité, existence des arcs).

# Optimisation multicritère

Sur une instance de douze sommets, l'énumération des chemins donne le front exact ; on en déduit la table des
gains, les points idéal et nadir, et les normalisations. La somme pondérée n'atteint qu'une petite partie du front
(les points supportés), alors que l'ε-contrainte en atteint davantage pour un nombre de résolutions comparable.
L'analyse des pondérations montre des paliers : une même solution reste optimale sur des plages entières de poids.
Il n'existe pas d'optimum unique sans préférences explicites.

# Protocole expérimental

Le plan factoriel croise la taille ($n\in\{10,15,20,30,40,60\}$), la densité ($0{,}15$ ; $0{,}3$), la corrélation
profit–difficulté (0 ; 0,7) et cinq graines, soit {bench_instances} instances et {bench_runs} exécutions, pour deux
problèmes scalarisés (somme pondérée normalisée, Orienteering avec budget égal à deux fois le coût minimal). La
qualité des fronts est mesurée sur {front_instances} instances dont le front exact est connu. Configuration et résultats bruts
sont conservés dans `results/` ; la commande `python experiments/run_benchmark.py` reproduit l'ensemble.

# Résultats et benchmarking

La PLNE prouve l'optimalité dans {bench_milp_optimal} cas sur {bench_milp_total}, jusqu'à {bench_n_max} sommets (temps médian de
{bench_milp_median_s_n60} s à $n={bench_n_max}$). Toutes les solutions heuristiques sont admissibles, mais elles n'atteignent
l'optimum que dans {opt_rate_Glouton} % (glouton), {opt_rate_Recherche locale} % (recherche locale) et
{opt_rate_Recuit simulé} % (recuit simulé) des cas ; cette fréquence diminue globalement avec la taille et augmente
quand profit et difficulté sont corrélés.

En multicritère, l'ε-contrainte retrouve en moyenne {front_eps_coverage_pct} % des points du front exact (ratio
d'hypervolume {front_eps_hv}), contre {front_ws_coverage_pct} % pour la somme pondérée exacte (ratio {front_ws_hv}) et
{front_ws_ls_coverage_pct} % pour la somme pondérée résolue par recherche locale (ratio {front_ws_ls_hv}). Ces résultats confirment
la théorie : la somme pondérée manque les points non supportés.

# Analyse historique et discussion

Côté historique, le registre permet d'affirmer la séquence des épisodes et quelques valeurs chiffrées vérifiées,
mais pas de mesurer la valeur économique ou la difficulté des villes de manière homogène : sur les trois
dimensions, seule la distance est partiellement mesurable, et encore comme borne inférieure à vol d'oiseau
({succession_km_total} km entre épisodes consécutifs localisés, ce qui n'est pas la longueur de la marche). Le choix
d'un homonyme suffit à modifier fortement cet indicateur (près de 50 % pour la confusion entre les deux Gaza).

Côté expérimental, l'analyse de sensibilité montre qu'avec une incertitude de ±20 % sur les paramètres, la solution
optimale reste la même dans {sens_same_solution_pct_eps20} % des cas seulement et {sens_pareto_survival_pct_eps20} % des points
du front restent Pareto-optimaux ; à ±50 %, ces proportions tombent à {sens_same_solution_pct_eps50} % et
{sens_pareto_survival_pct_eps50} %. Or l'incertitude sur des paramètres antiques est vraisemblablement au moins de cet ordre.

Nous proposons donc une problématique plus défendable : *quelles conditions de données une analyse multicritère
d'une campagne antique doit-elle satisfaire pour qu'une conclusion d'optimalité soit justifiée, et les sources sur
Alexandre les satisfont-elles ?* La réponse du projet est négative mais quantifiée.

# Limites scientifiques

Registre limité à {events} épisodes et dominé par une source (Arrien) ; années conventionnelles ; géographie moderne
(côtes et fleuves ont changé) ; absence de relief (aucun modèle numérique de terrain obtenu) ; données monétaires non
intégrées ; instances synthétiques géométriques uniquement ; temps mesurés sur une seule machine ; heuristiques
volontairement simples ; pas de benchmark public multicritère directement comparable.

# Conclusion et perspectives

Le projet livre une chaîne reproductible et testée : des données réelles tracées jusqu'au passage cité, un graphe
de connaissances avec provenance, un modèle d'optimisation tri-objectif rigoureusement formulé et validé, et une
étude expérimentale des méthodes exactes, heuristiques et multicritères. Sa conclusion principale est que **les
données disponibles ne permettent ni d'affirmer ni d'infirmer l'optimalité des choix d'Alexandre** : la valeur et
la difficulté ne sont pas mesurables de façon homogène, et les conclusions d'optimalité deviennent instables sous
une incertitude réaliste. Perspectives : intégrer les données numismatiques datées, un modèle numérique de
terrain, et des paramètres sous forme d'intervalles traités par optimisation robuste.
