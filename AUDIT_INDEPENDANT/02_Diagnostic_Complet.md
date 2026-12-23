# Diagnostic indépendant du projet RO

**Évaluation des 19 et 20 décembre 2026, état de travail local.** La question retenue est la suivante. À partir de lieux et de conditions explicitement documentés ou hypothétiques, quelle décision de déplacement civil change quand on impose une date, une contrainte de circulation ou un budget d’exposition au climat sec ?

Le [verdict](01_Executive_Summary.md), la [matrice pédagogique](03_Conformite_Consignes.csv), le [registre](04_Registre_Problemes.csv), les [lacunes](05_Elements_Manquants.md), le [plan](06_Plan_Correction_Amelioration.md) et le [barème](07_Evaluation_Academique.md) répondent à des usages distincts. Les numéros M, G, D, E, N, I, T et R renvoient au registre. Les chemins de code sont relatifs à RO. Les preuves sont regroupées dans [evidence](evidence/README.md).

## 1. Portée des conclusions

J’ai pris comme unité d’audit la copie locale, dont le HEAD est `f0080b850948488c28e3d32b55c0ff531e95ae74`. Les artefacts non suivis font partie du fonctionnement observé. L’inventaire récursif couvre 2 377 empreintes de contenu dans le périmètre actif et mesure séparément les répertoires techniques. Les exclusions, les scripts, les tentatives infructueuses et les conditions de reprise figurent dans la notice des preuves. Les deux productions exclues par la consigne ne sont ni analysées ni notées. La suite automatisée demandée a été exécutée intégralement.

La méthode de vérification et la qualification du constat sont deux informations distinctes.

- **Recalcul** signifie que l’audit a produit le nombre depuis les entrées disponibles, par exemple une récurrence sans élagage sur tous les jours ou un comptage Cypher.
- **Recoupement** signifie que des résultats enregistrés ont été rapprochés d’une autre table ou du protocole. Les temps historiques et la certification des grands problèmes par leurs solveurs restent ceux des journaux.
- **Observation directe** désigne un comportement vu à l’exécution, une inspection de source localisée ou un relevé du navigateur.

Le registre distingue les erreurs démontrées, les limites établies de la méthode ou des moyens techniques, les risques non confirmés et les améliorations facultatives. Un contre-exemple construit établit un défaut dans le domaine testé. Sa présence dans les résultats conservés doit être prouvée séparément. La priorité traduit le coût du défaut ou du risque pour la décision. Elle ne mesure pas la certitude de sa cause.

Aucun recalcul massif des expériences anciennes. Les contrôles de données sont systématiques au niveau des fichiers, approfondis sur les variables déterminantes. Il ne s’agit ni d’une vérification paléographique de chaque document, ni d’un audit juridique exhaustif, ni d’une couverture exhaustive de tous les paramètres continus du logiciel. Les résultats historiques antérieurs ont servi à repérer des artefacts à vérifier. Une évaluation antérieure ne constitue aucune des preuves ci-dessous.

## 2. Ce que le système démontre

### 2.1 Architecture et changements de question

| Étape | Entrée et transformation | Décision ou résultat | Dépendance réelle |
|---|---|---|---|
| Corpus | Textes, référentiels de lieux, dates, divergences et indicateurs. `src/preprocessing` produit des tables, `src/graphs` les relie aux sources | Peut-on connaître les alternatives, les coûts et les préférences ? | Contexte, provenance et limites de l’inférence |
| V1 | Instances synthétiques, chemins élémentaires, score à trois critères | Comparaison d’algorithmes et illustration de la dominance | Exercices et carnets initiaux |
| V2 | E1 compare des heuristiques à un optimum, E2 étudie la compatibilité des choix avec des comportements simulés | Quelle information apporte l’observation d’un choix ? | Résultats précalculés et laboratoire |
| V3 | Besoins, disponibilité, incertitude et réseaux abstraits. M1 choisit une marche, M2 et M3 dimensionnent des apports sur un chemin fixé | Faisabilité conditionnelle, déficit, coût et nombre de dépôts | Import Neo4j des réseaux, rappel des contraintes par Cypher, essais ABC |
| Extension civile | Harmonisation spatiale, relief, routes, corridors, graphe d’étapes, climat moderne et calendrier | Arriver le plus tôt sous une limite d’exposition au sec | Fichiers gelés, import civil, résolution interactive et carte |
| Interface | Streamlit, contrôles et figures Plotly | Lire les preuves, comparer deux configurations et recalculer | Les pages de synthèse lisent les sorties. Les pages de décision emploient aussi des solveurs actifs |

Le fil commun est l’identification d’une décision sous information imparfaite. Le passage de la rationalité historique à la navigation civile est justifié par les lacunes observées. Il faut éviter trois glissements. Une succession narrative n’est pas l’ensemble des options, une route numérisée peut être d’une autre époque, et une exposition sèche ne mesure aucune réserve d’eau. La géographie réutilise des structures de M1 mais n’applique pas ses bilans de stocks. E1, E2 et les simulations de résistance apportent un cadre méthodologique. Leurs nombres ne paramètrent pas automatiquement un trajet civil.

**Cohérence avec la commande.** La variante terrestre satisfait la nature du problème demandé par l’enseignant. Les lieux motivés par des textes, la fenêtre 334–323 av. J.-C. et l’analyse d’incertitude conservent le cadre historique. La démonstration la plus probante part d’un trajet civil, affiche le degré de documentation, change un plafond et justifie le chemin retenu. L’attribution d’un optimum à Alexandre ou l’utilisation opérationnelle actuelle dépasseraient largement ces preuves.

### 2.2 Chaîne technique reproductible

1. Les fichiers bruts, le catalogue et le journal d’acquisition alimentent les tables intermédiaires et les tables CSV, Parquet et géographiques. Les étapes d’harmonisation documentent les unités, les régions et les statuts.
2. Le réseau fin distingue les lieux des points de géométrie. Son agrégation produit des étapes, des fractions sèches mensuelles et des témoins horaires. Les protocoles, entrées et sorties vivent dans des emplacements séparés.
3. Les imports créent le graphe documentaire et les graphes expérimentaux puis les étapes civiles. Le navigateur affiche d’abord certains résultats enregistrés. Le formulaire civil redemande ensuite paramètres, arcs et géométries à la base et calcule de nouvelles solutions.
4. Les dépendances inverses sont à surveiller. Le choix des sous-graphes de validation dépend des témoins calculés. Les figures et plusieurs contrôles de cohérence dépendent des mêmes sorties préexistantes. Un tel contrôle détecte une divergence de restitution, rarement une erreur partagée du modèle.

## 3. Données, références et analyse exploratoire

### 3.1 Traçabilité et intégrité

Le [contrôle de fichiers](evidence/fichiers_donnees.csv) couvre 713 objets bruts, traités et de métadonnées. [Le complément](evidence/autres_donnees.csv) inventorie les 220 autres objets de Data, dont les tables intermédiaires et les instances. Sur les 713 premiers, 482 objets JSON ou GeoJSON ont été parsés, 111 tables ouvertes, 27 images contrôlées par Pillow, 14 ZIP et 3 gzip lus avec contrôle d’intégrité et 5 GeoPackage contrôlés en lecture seule. Pour les 71 autres, la vérification systématique de cette passe se limite à l’empreinte. Les tests de métrologie et de citations sont complémentaires. Une empreinte locale sert de référence de comparaison et ne certifie pas à elle seule le fournisseur.

Les [793 lignes du journal et les 561 fichiers bruts](evidence/donnees.json) donnent 558 correspondances avec le dernier SHA disponible, aucun désaccord parmi ces 558 et trois absences. Les listes locales `points.csv` et `search_results_documentary.csv` appellent une filiation par script et entrées. L’origine versionnée de `Data/raw/pleiades_gis_data.zip` reste à établir. Cette archive passe le CRC mais intervient dans `src/graphs/availability_v2.py` L255. Les 68 lignes du catalogue incluent 31 entrées du premier carnet, 16 inventoriées rétrospectivement et 21 de l’extension géographique dont 12 marquées intégrées. Compter des lignes ou des téléchargements ne mesure donc pas la diversité de preuves indépendantes.

Les [profils de champs](evidence/champs.csv) et le [rapprochement CSV/Parquet](evidence/tables.json) confirment huit paires de dimensions et colonnes identiques. Ce contrôle structurel ne garantit pas toutes les valeurs cellule par cellule. Les 9 040 lieux de la table historique, les 15 722 points de la zone étendue et les objets Neo4j répondent à des filtres différents. Il faut nommer le dénominateur. Les 13 404 cellules vides des connexions correspondent à trois champs non applicables aux 4 468 liens Pleiades. Les remplacer par zéro fabriquerait des distances et des événements. Les 19 doublons intégraux concernent le passage de 4 468 occurrences à 4 449 couples orientés distincts. Vérifier la clé et la provenance avant toute fusion.

### 3.2 Ce qui est établi et ce qui est supposé

| Nature | Exemple | Conclusion permise |
|---|---|---|
| Texte antique | Hérodote donne des relais, des distances et une durée calculée | Point de comparaison conventionnel, avec contexte et unité |
| Attestation de lieu | Objet Pleiades et période pouvant recouper 334–323 | Compatibilité possible, sans date garantie de fréquentation |
| Donnée moderne | Altitude, hydrographie, normales de précipitation et température | Contrainte de substitution reproductible, validité temporelle limitée |
| Approximation | Échantillonnage de la neige, pas de 30 jours, température moyenne de deux extrêmes | Valeur de modèle assortie d’une erreur |
| Hypothèse | Facteur de caravane, heure de marche nominale, pénalité de franchissement, attente sans exposition | Paramètre à faire varier |
| Simulation | Corridors, étapes et fronts optimaux, rangs SMAA | Résultat conditionnel au réseau et aux préférences |
| Inconnu | État réel des pistes, eau potable, coût des options non empruntées | Indétermination à maintenir explicitement |

Les 12 traductions locales ont une empreinte concordante. Huit originaux ont également été rapprochés, les quatre autres fiches ne fournissent pas le même contrôle bilingue. Dix vérifications de citations métrologiques sont disponibles. Elles établissent une présence textuelle, sans imposer une longueur universelle au stade. La [source d’Hérodote V, 52–54](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Herodotus/5b%2A.html) justifie la comparaison de Sardes à Suse, avec 450 parasanges, soit 13 500 stades, et 90 jours obtenus à 150 stades par jour. La prolongation vers Éphèse sert à S3. [Strabon XV, 3, 1](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/15C%2A.html) rapporte une largeur du territoire de 4 200 stades. Assimiler cette largeur à une trace routière observée fausserait S2. Les textes proviennent d’époques différentes. L’intervalle de conversion ne représente pas une distribution de confiance.

La [matrice documentaire](evidence/analyses.json) donne, sur 12 conditions, une documentée, quatre partielles, trois hypothèses non vérifiables, deux non identifiables, une incertaine et une contradictoire. Sur 24 segments, deux seulement possèdent un coût complet, 16 des portions documentées, deux un indicateur indirect et quatre aucune documentation. Sur 17 observations du détour, 12 sont calculables. Ce sous-échantillon est sélectionné par la disponibilité des deux extrémités. On ne peut en tirer une distribution représentative des détours historiques.

### 3.3 Hétérogénéité géographique

Les [couches](evidence/spatial.csv) dérivées utilisent EPSG:4326 pour la zone de 19 à 76° E et de 22 à 46° N. La couche brute Itiner-e est en EPSG:3395. Les distances géographiques du calcul sont en km et la pente est un rapport de longueurs, avec conversion des mètres. Une géométrie syntaxiquement valide peut être placée au mauvais endroit. L’inversion explicite des noms x et y d’ORBIS est intentionnelle. Le filtrage des coordonnées nulles au sens SQL laisse toutefois 23 points (0,0) et 102 arêtes incidentes. Même après leur exclusion analytique, 134 longueurs sont sous 99 % de l’orthodromie. Revoir identifiants, unités et conventions de distance avant de tirer une conclusion sur la sinuosité. ORBIS est une comparaison romaine, distincte du réseau civil confirmé.

| Région | Lieux | Compatibles par époque | Période inconnue | Routes AWMC | Routes compatibles |
|---|---:|---:|---:|---:|---:|
| Ouest | 12 495 | 5 498 | 610 | 1 050 | 27 |
| Centre | 2 509 | 764 | 90 | 14 | 0 |
| Est | 718 | 289 | 125 | 0 | 0 |

Les [comptages croisés](evidence/coherence.json) mesurent la couverture documentaire. Ils ne mesurent pas la densité de circulation antique. À l’ouest, parmi les 1 050 routes, 651 sont de période inconnue et 371 seulement postérieures. Les 14 du centre sont sans période connue. Les 74 511 entités HydroRIVERS harmonisées ne représentent aucune preuve de potabilité ou de franchissabilité. Le rendement d’une recherche ciblée sur un passage ou une halte est supérieur à celui d’une nouvelle carte mondiale redondante.

### 3.4 Concordance environnementale

La comparaison indépendante associe 2 640 couples cellule-mois, soit 220 positions sur douze mois. POWER 2001–2025 est confronté à WorldClim 1970–2000. La différence est signée POWER moins WorldClim. La référence de température est (tmin + tmax)/2. La pluie journalière est multipliée ici par le nombre de jours d’un mois de 2001, pour tester les unités. Le scénario POWER du projet emploie 30,4 jours. Les métriques suivantes documentent la comparaison d’audit.

| Variable | Pearson | Biais moyen | Erreur absolue moyenne | RMSE | Quantiles 5 % à 95 % des différences |
|---|---:|---:|---:|---:|---:|
| Température, °C | 0,990 | +0,69 | 1,28 | 1,68 | −1,65 à +3,41 |
| Pluie, mm par mois | 0,885 | −3,63 | 8,44 | 15,06 | −27,51 à +12,95 |

La corrélation élevée reflète en partie un cycle saisonnier partagé. Elle coexiste avec des écarts suffisants pour inverser le test P < 2T près du seuil. Les quantiles des biais moyens par cellule vont de −20,49 à +7,85 mm pour la pluie. L’unité indépendante ne saurait être chaque mois sur chaque cellule voisine. Une analyse ultérieure devrait comparer la décision sec/humide, la carte des résidus et un rééchantillonnage par blocs spatiaux et saisons. Aucun coefficient n’est interprété causalement.

POWER est interrogé sur une grille espacée de 2°, à distinguer du support natif. Les 20 cellules sans série nivale sur 241 représentent 8,3 %. Le recours à une cellule complète résout une lacune informatique et peut déplacer la mesure effective. La neige de l’étape est choisie d’après la somme annuelle parmi des positions échantillonnées, puis lue pour le mois de départ. Une cellule très enneigée l’hiver peut ne pas être la plus contraignante au mois évalué.

Le relief GMTED ramené à 1′ vaut environ 1,85 km nord-sud par pixel. Sur 16 dalles comparatives, réparties en 3 à l’ouest, 4 au centre et 9 à l’est, la RMSE des valeurs agrégées s’étend de 1,01 à 13,97 m. Le 90e centile de la différence entre maximum local fin et moyenne grossière atteint pourtant 460,82 m sur une dalle. Une variation uniforme de ±400 m n’enveloppe donc pas tous les extrêmes locaux. L’EDA mérite une carte des segments proches du seuil de fermeture, avec pente, résolution et distance à la cellule climatique retenue.

## 4. Topologie et construction des graphes

Les [connexions historiques](evidence/analyses.json) forment plusieurs objets. Les 4 449 couples orientés distincts issus de Pleiades portent sur 3 854 lieux incidents, avec 336 composantes faibles, des cycles et quatre boucles. Les 23 successions narratives sur lieux forment un seul groupe faible et présentent un cycle. Revenir au même lieu à deux dates ne signifie pas que la chronologie des événements boucle. Une succession dans le récit ne doit pas créer une alternative offerte au solveur. Le générateur civil écarte les liens réflexifs, symétrise les connexions Pleiades retenues et estime les temps directionnels. Cette symétrisation est une hypothèse de déplacement.

Les [120 instances V1](evidence/graphes_v1.csv) sont cycliques et joignent leurs extrémités. Les [19 réseaux du couplage](evidence/graphes_abstraits.csv) sont des DAG sur les sommets incidents, sans boucle ni paire orientée répétée et avec une composante faible chacun. Une connexité faible à elle seule ne garantit ni l’orientation utile ni les stocks suffisants. Le banc structuré ne sollicite donc pas les retours de ravitaillement testés en M08.

### 4.1 Construction du réseau civil

La sélection de lieux combine qualité de localisation, type et compatibilité temporelle. Les candidats de connexion viennent des relations Pleiades, de la triangulation de Delaunay bornée, de plus proches voisins et d’un arbre couvrant de distances orthodromiques. Le coût sur raster à huit voisins inclut le relief et une pénalité par entrée dans une maille de fleuve. Les corridors sont recherchés avec un temps de pente symétrisé. Le profil est ensuite recalculé dans chaque sens. Les liaisons courtes de raccordement et les jonctions entre tronçons numérisés ne prouvent aucune continuité antique. Le test de corridor est limité à 600 h dans cet appel. Le calcul par lots évite une matrice globale de chemins, mais la construction de l’arbre emploie une matrice dense en nombre de lieux.

| Cas | Sommets fins | Paires dirigées distinctes | Isolés | Composantes fortes | Atteignables depuis le départ | Minimum continu en heures hors saisons |
|---|---:|---:|---:|---:|---:|---:|
| S1 | 37 128 | 83 014 | 313 | 364 | 35 465 | 694,73 |
| S2 | 150 | 636 | 2 | 4 | 55 | Aucun |
| S3 | 9 397 | 22 448 | 39 | 71 | 8 990 | 31,97 |
| X1 | 39 | 244 | 0 | 1 | 39 | 341,98 |

[Recalcul NetworkX](evidence/terrain.json) avec le plus petit temps pour chaque paire. Les quatre graphes fins ont des cycles et aucune boucle. Le passage au temps discret rend les arcs temporels acycliques puisque toute marche prend au moins un jour.

**S2, Suse–Persépolis.** Les composantes faibles sont de tailles 93, 55, 1 et 1. Le départ appartient à celle de 55 et l’arrivée à celle de 93. Les isolés sont Failaka/Tell Khazne et Kharg. Sur le réseau d’étapes incident, il reste deux groupes de 55 et 20 sommets. L’échec intervient avant les décisions de neige, d’horizon ou d’exposition.

Le [contre-test de sélection](evidence/coupure.json) apporte une explication plus précise. Sur les 78 lieux, 255 paires candidates ont été reconstituées. Les 12 paires entre composantes touchent toutes un isolé. Aucune ne relie les deux grands groupes. Le raster terrestre aligné contient pourtant les deux extrémités dans une même composante. Exclure les deux îles du seul calcul de voisinage donne 248 paires dont deux entre les grands groupes. Cette expérience ne valide aucune route supplémentaire. Elle montre pourquoi l’arbre de la phase initiale ne suffit plus après filtrage. Le premier essai du contrôleur sur les limites non alignées a provoqué une erreur de dimension. La construction du protocole applique correctement l’alignement à la minute (`reseau.py` L147–153).

**X1.** Les quatre échecs de sensibilité concernent φ hors route égal à 0,6. L’audit retrouve une rupture du graphe d’étapes avec la limite d’adjacence de 20 jours. Le seul passage expérimental à 40 redonne un chemin de 65 jours nominaux hors saisons, dans un graphe de 39 sommets. Cela précise le rôle du seuil. L’hypothèse d’un déplacement civil de cette durée sans halte documentée exige sa propre justification. Les valeurs de l’expérience initiale restent inchangées.

## 5. Formulations et fidélité de l’implémentation

### 5.1 Chemin élémentaire et optimisation inverse

Pour le graphe orienté G=(V,A), une origine s et une destination t, xᵢⱼ est binaire pour les arcs, yᵢ binaire pour les visites et uᵢ un rang dans [1,n]. Un départ sans entrée en s, une arrivée sans sortie en t et, pour chaque autre i, un degré entrant et sortant égal à yᵢ imposent un flot unitaire. Les deux extrémités sont visitées. Avec uₛ=1, les contraintes MTZ uᵢ−uⱼ+1 ≤ (n−1)(1−xᵢⱼ) pour j différent de s interdisent les cycles sélectionnés. Les rangs non utilisés peuvent être choisis compatibles. La suppression de MTZ du carnet 05 illustre les sous-tours.

Les critères sont P=Σpᵢyᵢ, D=Σdᵢyᵢ, C=Σcᵢⱼxᵢⱼ. OP-C maximise P sous C≤Bᶜ. OP-CD ajoute D≤Bᴰ. Les budgets portent sur les unités de l’instance synthétique. Avec des échelles positives, la version générale maximise wₚP/sₚ−wᴅD/sᴅ−wᴄC/sᴄ. Le programme ajoute par défaut 10⁻⁴(P/sₚ−D/sᴅ−C/sᴄ). Un tel terme ne garantit pas la priorité lexicographique. Sur les deux routes de [M04](evidence/autres_solveurs.json), les vecteurs (1,0001,10,2) et (1,0,2) respectent les deux budgets. Le premier maximise P. Le second est retenu par la grille. Les deux sont efficaces et une grille finie ne garantit pas l’exhaustivité. E1 fixe explicitement le départage à zéro (`experiments/run_e1.py` L57).

En continu, la matrice d’incidence B a −1 au départ et +1 à l’arrivée de chaque arc. Le problème min cᵀx, Bx=eₜ−eₛ, x≥0 donne le chemin le moins coûteux. Son dual maximise πₜ−πₛ sous πⱼ−πᵢ≤cᵢⱼ. Fixer un potentiel enlève une redondance. L’intégralité aux sommets provient de l’incidence unimodulaire avec second membre entier. La ligne supplémentaire de difficulté du PL ε peut produire un mélange fractionnaire. La correspondance entre profit sur arcs entrants et profit de visite suppose l’origine traitée séparément ou de valeur nulle. Les exemples de `lp_models.py` L31–64 sont pédagogiques.

Le simplexe opère en fractions avec écarts, excédents, artificielles et grand M symbolique, puis pivots primaux ou duaux. Les valeurs flottantes initiales sont rationalisées. Le grand M symbolique ne souffre pas du même conditionnement qu’une pénalité numérique gigantesque. Sur 50 PL bornés à deux variables, le simplexe et le branchement donnent les mêmes valeurs que HiGHS continu et l’énumération entière respectivement. Deux problèmes distincts ressortent incompatibles et non bornés comme attendu. La limite de nœuds du branchement est une limite d’effort, son dictionnaire seul ne certifie pas qu’il ne reste aucune branche ouverte.

En optimisation inverse, les tests portent sur l’ensemble des chemins admissibles. En minimisation, a domine b si a≤b composante par composante avec au moins une inégalité stricte. Le support positif de i se teste après normalisation par max δ, Σw=1, w≥δ et w·(Gᵢ−Gⱼ)≤0 pour tout j. Le module logistique supprime les colonnes constantes et retient δ>10⁻⁹. La version en gains inverse le sens de comparaison. L’aire d’une région de poids est conditionnelle à l’échelle et à la loi des poids. Une région frontière peut être non vide et d’aire nulle. Le calibrage fixe par cellule d’E2 rend possible l’intersection de régions pour des décisions sous mêmes préférences supposées.

Sur 50 nuages discrets de test, 13 masques divergent entre les fonctions de filtrage. Le [contrôle complémentaire](evidence/terrain.json) montre **zéro écart sur les ensembles de vecteurs**. Une fonction conserve les alternatives équivalentes, l’autre un représentant par vecteur. Ce comportement est légitime si l’objet compté est annoncé. Dans (0,4), (2,3), (4,0), le point médian est efficace, non supporté et accessible par ε. Le dédoublement d’un itinéraire ne doit pas augmenter mécaniquement sa masse de probabilité.

### 5.2 M1, chemin à ressources et calendrier

Soient H l’horizon, W et F les autonomies entières d’eau et de vivres en jours et ε le plafond de déficit hydrique. L’état est (lieu i, jour t, eau w, vivres f, déficit cumulé D). Le mois d’un départ est 1+((m₀−1+⌊t/30⌋) mod 12). Pour un arc ouvert de longueur orthodromique L, la durée vaut max(1,⌈L·facteur_détour/(v·facteur_montagne·facteur_neige)−10⁻⁹⌉). Les facteurs sont conditionnels à l’altitude et à la neige. En civil, la durée entière de l’étape remplace la distance dans cette interface, avec vitesse et détour unitaires. Les kilomètres réels restent séparés.

Au départ les stocks sont pleins. Une fourniture admise remplit la ressource correspondante. L’inconnu est traité selon le scénario. Pour une transition consommant cᶠ et cʷ, il faut f≥cᶠ, puis f′=f−cᶠ, w′=max(0,w−cʷ), D′=D+max(0,cʷ−w), avant recharge au nouveau lieu. Une attente d’un jour consomme une unité des ressources non fournies. Les transitions dépassant H ou ε sont écartées. Le critère minimise dans l’ordre (jour d’arrivée,D). L’eau est une pénalité éventuellement bornée, les vivres une contrainte dure. Un jour de déficit ne fournit aucune mesure en litres, ni autorisation pratique de circuler.

L’étiquetage élimine à lieu et jour identiques un état dont les stocks sont inférieurs ou égaux et le déficit supérieur ou égal. Ces transitions préservent la dominance car la disponibilité future dépend du lieu et du calendrier. Comparer arbitrairement deux jours différents serait dangereux avec une fermeture ou une attente consommante. L’énumération de marches est finie pour un horizon fini. Le nombre d’étiquettes reste potentiellement élevé.

**PLNE espace-temps, `src/logistics/model.py` L314–390.** Sur chaque transition a=(u,v), xₐ∈{0,1}, 0≤gₐ≤cʷₐxₐ et, par sommet temporel, 0≤Wᵥ≤W, 0≤Fᵥ≤F, 0≤Dᵥ≤E avec E=min(ε,H). Départ unitaire, conservation aux sommets intermédiaires, une entrée dans l’ensemble des destinations et Dₛ₀=0. Le modèle impose

- Fᵤ≥cᶠₐxₐ et, sans ravitaillement en v, Fᵥ≤Fᵤ−cᶠₐ+Mᶠ(1−xₐ).
- gₐ≥cʷₐ−Wᵤ−Mʷ(1−xₐ) et, sans eau en v, Wᵥ≤Wᵤ−cʷₐ+gₐ+Mʷ(1−xₐ).
- Dᵥ≥Dᵤ+gₐ−Mᴰ(1−xₐ). Les trois M valent respectivement F, W et E augmentés de la plus grande durée d’arc.

L’objectif est la somme des dates des arcs entrants choisis à destination plus ΣDᵥ/(H+2) sur les destinations. Les D des arrivées inutilisées peuvent être nuls. Le second terme optimal reste inférieur à un jour, préservant la priorité temporelle. Les stocks sont bornés par des inégalités et le départ plein n’est pas imposé par égalité. Pour cet objectif monotone, choisir plus de stock ne nuit jamais et l’optimum de trajet reste réalisable. Ces variables auxiliaires ne reconstituent pas nécessairement un bilan physique unique. Rejouer le témoin est particulièrement important pour un incumbent interrompu. Les M liés aux capacités sont défendables et peuvent être resserrés par arc.

**Contre-épreuves.** Sur [100 réseaux synthétiques](evidence/m1.csv) avec cycles possibles, horizon 7, attentes alternées, fermetures et budgets variés, 60 n’ont aucune solution admissible. Aucun écart entre l’énumération bornée indépendante et les fronts M1 ni entre le premier point et SCIP. Sur un autre graphe, passer par B pour refaire le stock puis revenir en A est nécessaire. L’oracle de marches et les deux solveurs donnent (6,4), l’énumérateur de chemins simples déclare l’échec. Dans le cas des 51 branches, le point (162,0) est perdu au plafond de 50. Cette défaillance n’affecte pas le moteur de programmation dynamique civile.

### 5.3 M2 et M3, réapprovisionnement conditionnel

Le chemin et la ressource sont fixés. À chaque position k=0,…,K−1, τₖ est le besoin en jours avec éventuelle perturbation, Cₖ la capacité, Lₖ la distance cumulée avant le départ en km, yₖ le stock de départ, qₖ la livraison et rₖ l’apport disponible gratuitement. Toutes les variables sont positives ou nulles. rₖ est nul hors site fournisseur. Le PL M2 minimise ΣLₖqₖ en jour·km avec

- q₀+r₀=y₀, puis yₖ₋₁+qₖ+rₖ−yₖ=τₖ₋₁,
- τₖ≤yₖ≤Cₖ, avec qₖ=0 hors des sites autorisés si une liste est imposée.

La borne inférieure évite de rembourser à l’arrivée un déficit en cours de trajet. Une livraison en origine coûte zéro, ce qui peut produire plusieurs stocks optimaux. Le prix marginal du besoin est la somme du dual de couverture et du dual du bilan suivant, sauf à la dernière étape. Le test de perturbation +0,001 retrouve 2 pour une valeur duale de 2. Le signe et la plage de validité restent locaux à une base.

M3 ajoute des ouvertures binaires zₖ aux positions intermédiaires non fournisseuses, qₖ≤Czₖ, Σzₖ≤Kmax, et interdit les livraisons intermédiaires payantes ailleurs. L’origine est libre. C est serré au régime nominal. En partageant un site physique entre plusieurs visites, cette formulation compte des **positions**, pas des sites distincts. La fonction de restitution indexe pourtant les quantités par nom de lieu. Sur S–A–B–A–T avec quatre besoins de 3 et capacité 3, le coût est 54, mais l’affichage ne rend que 9 des 12 jours livrés, origine comprise. Les deux livraisons en A sont nécessaires.

Les [324 vérifications](evidence/depots.csv) sur trois arcs et quatre budgets ou variantes de modèle concordent avec le calcul indépendant sur stocks entiers, incluant les cas impossibles. Les demandes de ce contrôle sont entières. Cette expérience ne démontre pas tous les cas fractionnaires. M2 et M3 ne choisissent ni trajet ni calendrier. Leur faisabilité de stock subsiste même si on donne un arc fermé. Le bilan d’un trajet daté devrait hériter de ses attentes.

### 5.4 Statuts et portée des preuves

| Retour | Ce que le décideur peut affirmer | Observation |
|---|---|---|
| OPTIMAL | Optimum du modèle et des tolérances résolus | Vérifié sur les petites instances |
| FEASIBLE | Témoin disponible sans preuve de minimalité | Préservé en mode détaillé de M1, perdu en mode historique. Rejouer avant affichage |
| INFEASIBLE | Absence de solution sous les contraintes posées | Séparer coupure, horizon, stocks et preuve du solveur |
| UNKNOWN ou NOT_SOLVED | Impossible de conclure sur le statut mathématique | Le code historique peut le traduire en limite de temps sans connaître la cause exacte |
| TIMEOUT | Budget de temps atteint, avec ou sans solution | Conserver temps, borne, écart et présence du témoin |
| ABNORMAL ou MODEL_INVALID | Échec technique | L’injection ABNORMAL conduit à une erreur en mode détaillé et à une limite de temps en mode standard |

Le [test de limite réelle à 1 ms](evidence/contre_tests.json) s’est terminé avec un optimum sur l’instance construite. Il ne constitue pas une démonstration de dépassement. Les codes injectés vérifient le traitement logiciel, sans simuler une preuve mathématique. Le mode détaillé du tableau de bord est meilleur que le chemin historique. Les 18 limites ABC sont rapportées telles qu’enregistrées, sans prétendre retrouver leur statut natif perdu.

## 6. Le modèle civil et l’utilité du second critère

### 6.1 De la pente à l’optimum

Vitesse de Tobler v(p)=6 exp(−3,5|p+0,05|) en km/h pour une pente p sans unité. Le temps fin d’un lien est le temps à pied divisé par κφ, augmenté du temps de franchissement. Au réglage de base, κ=0,75, φ=1 sur une route admise et 0,8 ailleurs. Le franchissement ajoute trois heures par entrée dans une cellule fluviale considérée. Les facteurs de vitesse n’affectent pas ce forfait. Une pénalité de temps ne remplace ni un pont ni la preuve d’un gué antique.

Le générateur retient des chemins rapides entre lieux à 0,75–3 jours, ou entre haltes adjacentes à au plus 20 jours. Les journées nominales sont dₐ=max(1,arrondi(hₐ/7)). Cette double sélection peut perdre un passage plus lent mais moins sec avant même le calcul du front. Un certificat porte sur le graphe d’étapes construit. Le contre-test continu est décisif pour l’usage des mots « heures par jour ».

| Trajet rapide de juillet | Temps nominal | Somme des heures hors neige | Étapes dépassant la capacité nominale | Maximum par jour nominal | Somme des plafonds d’étape |
|---|---:|---:|---:|---:|---:|
| S1 | 98 j, 686 h | 714,37 h | 16 sur 22 | 10,27 h | 114 j |
| S3 | 5 j, 35 h | 31,97 h | 1 sur 2 | 7,07 h | 6 j |
| X1 | 49 j, 343 h | 345,18 h | 5 sur 7 | 8,12 h | 54 j |

Les sommes proviennent des heures d’étape stockées au centième. Le minimum continu indépendant de S1 est de 694,73 h sur le réseau fin est déjà supérieur à 686 h. Les 114 jours sont un diagnostic sur le même témoin si l’on arrondit chaque étape par excès, sans réoptimiser le trajet. Le projet suit sa règle d’arrondi. La limite tient au sens physique qu’on lui donne.

Le [contrôle des 87 témoins](evidence/heures_87.csv) retrouve pour chacun le total T égal à la marche avec ralentissement nival plus l’attente. Pour isoler l’arrondi, le [bilan](evidence/horaires.json) compare séparément Σhₐ à 7Σdₐ, sans neige ni attente. Les 87 témoins ont au moins une étape dont l’écart dépasse 0,01 h. Le cumul dépasse la capacité nominale dans **75 cas sur 87**, en exigeant une marge de 0,005 h par étape pour l’arrondi des heures au centième.

| Réseau | Témoins | Écart net positif | Extrêmes de Σ(hₐ − 7dₐ) en heures |
|---|---:|---:|---:|
| S1 | 55 | 55 | +2,02 à +54,09 |
| S3 | 4 | 0 | −3,03 dans les quatre cas |
| X1 | 28 | 20 | −6,99 à +7,99 |

En juillet sur S1, sans neige ni attente, le déficit de capacité est de 28,37 h. Même en reportant librement les heures d’une étape à l’autre, 98 jours à sept heures ne suffisent pas sur ce réseau. G01 est une **limite de modélisation importante**. Exposer le résidu avec chaque décision et comparer ensuite deux conventions préspécifiées, cumul continu avec report ou plafond par étape sans report. Une journée nominale n’est pas une garantie horaire. Les 87 témoins partagent de nombreux arcs, ce qui exclut de traiter ces proportions comme des fréquences de terrain.

Pour chaque mois m, la sécheresse est définie par P<2T, P en mm mensuels, T en °C. fₐₘ est la part de longueur sèche déterminée par les milieux des segments et renormalisée sur la partie valide. En cas de couverture entièrement manquante l’arc est écarté. À la date t, neige à partir de 1 mm/j et fermeture si l’altitude atteint aussi 2 200 m. Sinon τₐ(t) vaut dₐ ou ⌈dₐ/0,5⌉ sous neige. L’exposition entière est eₐ(t)=arrondi(100 τₐ(t) fₐₘ). Un centième de jour est une unité de calcul, sans prétention de précision climatologique. Attendre ajoute un jour et zéro exposition de marche. Le modèle n’impose ni capacité de halte ni consommation pendant cette attente. Il ne vérifie pas l’approvisionnement d’une caravane réelle.

Pour t de 0 à H, initialiser D(s,0)=0, le reste à l’infini. Relaxer D(i,t+1) par D(i,t) et D(j,t+τ) par D(i,t)+e pour chaque arc ouvert dans l’horizon. Chaque baisse stricte de D(destination,t) fournit un vecteur efficace (t,D/100). L’égalité conserve un seul témoin. La suppression des départs plus tardifs de même coût dans le même mois est justifiée uniquement avec l’attente gratuite et les coûts constants au départ. L’ordre de grandeur sans élagage est O(H(|V|+|A|)) et la mémoire avec prédécesseurs O(H|V|). Les fermetures rendent insuffisant un Dijkstra statique. Le Dijkstra temporel du projet compare les départs ultérieurs possibles, ce qui rend l’arrivée minimale non décroissante en date de disponibilité.

La PLNE ε utilise xₐ temporel binaire et yₜ pour la date terminale. Un flux sort de (s,0), la conservation s’applique aux autres états et le flux net reçu à (destination,t) égale yₜ. On impose Σyₜ=1, Σeₐxₐ≤ε en centièmes et on minimise Σt yₜ. À ε quelconque, deux arrivées au même jour peuvent avoir des expositions différentes. La minimalité en temps seule ne les départage pas. Les budgets contrôlés dans le projet correspondent aux cassures calculées et rejouées de la PD.

### 6.2 Vérification indépendante des fronts

L’[oracle de l’audit](evidence/direct.py) lit toutes les étapes importées avec leurs cellules, sans sélectionner seulement les arcs actifs. Il calcule les transitions pour chaque jour, sans la suppression des départs de même mois de la PD du projet. Les témoins sont rejoués en contrôlant les extrémités, les dates, les fermetures, les critères, la continuité des segments, les listes Neo4j et les coordonnées GeoJSON. Le test de support compare des bornes rationnelles du rapport de poids strictement positif. Cette indépendance est algorithmique. Les données géographiques, la définition des coûts et le filtrage préalable au chargement sont communs.

**Les 16 ensembles de vecteurs coïncident, y compris les quatre ensembles vides. Les 87 témoins et leurs géométries concordent.** Chaque case donne le nombre de vecteurs distincts, puis le nombre supporté par une somme pondérée positive.

| Cas | Janvier | Avril | Juillet | Octobre | Décision scientifique |
|---|---:|---:|---:|---:|---|
| S1 Sardes–Suse | 5 / 3 | 5 / 4 | 42 / 6 | 3 / 3 | H1, H3, H4 et H5 satisfaites, H2 rejetée |
| S2 Suse–Persépolis | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | H1 non conclue, H2–H5 suspendues |
| S3 Éphèse–Sardes | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | H1 et H3 satisfaites, H2, H4 et H5 rejetées |
| X1 Hécatompylos présumée–Alexandrie d’Arie | 1 / 1 | 1 / 1 | 9 / 2 | 17 / 5 | Exploratoire, H1 satisfaite seulement |

Les [256 lignes de sensibilité](evidence/statistiques.json) donnent 188 statuts optimaux et 68 infaisables, dont 64 S2 et quatre X1. Il n’y a aucun désaccord enregistré entre première date et Dijkstra, absence contre absence comprise. Les [59 confrontations enregistrées](evidence/proportions.json) sont concordantes, 47 pour S1, deux pour S3 et dix pour X1. L’audit n’a pas relancé ces 59 résolutions SCIP. Elles utilisent janvier et juillet et un sous-graphe à 80 km des témoins de la PD, avec un horizon borné par un témoin rejoué. Elles vérifient les points proposés. Un point que la PD aurait oublié n’aurait pas produit de contrôle. L’oracle indépendant répond à cette lacune pour les 16 ensembles de base. Le booléen faux d’H1 dans le JSON de S2 signifie ici que la condition de preuve n’a pas été remplie, avec zéro confrontation. Il ne démontre pas une contradiction entre deux solveurs.

### 6.3 Pourquoi H2 échoue

Le [test reproduit](evidence/proportions.py) reprend le graphe élagué du protocole et la sélection de Yen. Il recalcule les durées et les ratios avec fractions rationnelles. H2 impose un front multiple au moins une fois et l’absence de rapport constant sur les 50 chemins évalués de chaque mois. La sélection porte sur les plus courts chemins nominaux simples, sans attente, sur un graphe qui conserve une alternative rapide par paire. Les chemins sont évalués avec les saisons. La limite de 50 s’applique avant élimination des fermetures. Le code ne vérifie pas l’horizon dans ce test. Aucun dépassement n’est relevé sur les échantillons réels. Deux chemins dépassant H=1 sont pourtant acceptés dans un contrôle synthétique.

- **S1 en juillet.** Les 50 chemins se réduisent à un seul couple (98,98) et à un seul rapport, égal à 1. La corrélation de Pearson est indéfinie car les deux variances sont nulles. En janvier, avril et octobre, on compte respectivement 6, 7 et 8 rapports distincts. Le rejet de H2 est correct selon la règle fixée. Les 50 tracés ne sont pas 50 observations indépendantes de compromis.
- **S3.** Chaque mois présente un rapport unique, nul en janvier, avril et octobre et égal à 1 en juillet. Le front est chaque fois un singleton à 5 jours. Un budget inférieur à cinq jours secs exclut le départ de juillet dans ce modèle. La mesure est utile pour comparer les dates ou refuser un scénario. Elle n’améliore pas le classement des trajets à départ fixé.
- **S2.** Aucune décision multicritère n’est observable. Attribuer une redondance à deux critères sur un ensemble vide serait une erreur.
- **X1.** Les rapports sont constants en janvier et juillet. L’intérêt exploratoire des fronts de juillet et octobre subsiste. Les trajets rapides sont entièrement hypothétiques.

Le [front complet de S1](evidence/oracles_geo.json) en juillet va de 98 jours et 98 jours secs à 180 jours et 11,41 jours secs. **Avec un plafond de 50 jours secs, l’arrivée la plus rapide est le jour 153, avec 46,93 jours exposés et 22 jours d’attente.** Une somme pondérée positive manque 36 vecteurs sur 42. L’ε-contrainte change donc réellement la décision. Sur les 42 témoins, 37 comportent de l’attente, aucun ne revisite de lieu et 86 traversées de mois sont comptées avec répétition. Le contrôle sans attente produit encore 34 vecteurs et descend à 18,17 jours secs au jour 179. Il permet les marches cycliques. Il ne reproduit donc pas l’univers des 50 chemins simples. L’extrême du front principal atteint exactement H=180, ce qui rend sa valeur sensible à l’horizon.

**Gravité et suite.** L’assertion d’une non-redondance générale doit être abandonnée. L’existence d’une valeur décisionnelle locale est démontrée. Pour une nouvelle étude, fixer avant calcul un plan comparant à ressources et durée bornées le gain de changer de tracé, le gain de patienter et le gain de changer de mois. Mesurer le surcoût minimal en jours à budgets secs prédéfinis, le nombre de vecteurs distincts et la stabilité du choix aux perturbations. Conserver le test H2 et son échec dans la version actuelle. Un critère supplémentaire n’aurait de sens que si une donnée externe lui donne une interprétation autonome.

### 6.4 Validation externe et sensibilité

S1 donne une plage de longueurs rapides de 2 288 à 2 526,8 km et une plage textuelle principale de 2 395,2 à 2 697,3 km. En juillet, les 2 339,5 km de base sont 55,7 km sous la borne basse et 47,57 % sont hypothétiques. S3 donne 104,8–112,2 km pour 95,8–107,9 km. Les 112,2 km de juillet dépassent la borne haute de 4,3 km et comprennent 21,68 % de liaisons hypothétiques. Les 4 à 5 jours de S3 restent au-dessus des 3 de la source. Le critère H3 par recouvrement d’enveloppes passe dans les deux cas. Il valide une compatibilité de plages sans valider le réglage nominal, le tracé ou l’intensité journalière. S1 a servi au pilote et S3 partage une partie du même contexte textuel.

H4 accepte un changement de durée ou de séquence d’arcs entre janvier et juillet. Deux choix ex æquo peuvent changer d’ordre. H5 mesure le changement de durée quand les routes mal datées perdent leur avantage de vitesse en N3. Les liaisons restent franchissables à φ hors route. Le test ne démontre pas l’existence d’un chemin constitué exclusivement de routes de l’époque. Le plan à un facteur à la fois est interprétable mais ne capture pas les interactions entre vitesse, relief, admissibilité et saison.

L’[analyse appariée](evidence/sensibilite.csv) rattache chacune des 240 variantes à la référence du même scénario et du même mois, soit 16 références. Elle lit les résultats conservés. Une paire est comparable si les deux lignes sont optimales. Un changement d’exposition désigne ici la valeur au trajet le plus rapide, puis celle au point le moins exposé dans la colonne suivante. La dernière colonne compte les cas à temps optimal inchangé où la taille du front ou l’exposition minimale varie.

| Scénario | Paires comparables sur 60 | Changements de statut | T modifié | Exposition du plus rapide modifiée | Minimum d’exposition modifié | Taille du front modifiée | Même T, front différent au moins sur un des deux indicateurs |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | 60 | 0 | 34 | 37 | 28 | 31 | 5 |
| S2 | 0 | 0 | — | — | — | — | — |
| S3 | 60 | 0 | 12 | 3 | 3 | 0 | 0 |
| X1 | 56 | 4 | 21 | 17 | 12 | 15 | 3 |

**Portée du [bilan](evidence/sensibilite.json).** Sur S1 en juillet, κ de 0,6 à 0,9 fait passer le minimum de 123 à 82 jours et le nombre de points de 27 à 58. Six puis huit heures nominales donnent 114 puis 84 jours. φ hors route de 0,6 à 1 donne 116 puis 82 jours. Les réseaux N2 et N3 donnent 102 et 104 jours. Passer de WorldClim à POWER conserve 98 jours mais change le minimum d’exposition de 11,41 à 14,58 jours et la taille de 42 à 44. Le temps seul masque donc certains changements de choix. Les 64 lignes S2 restent infaisables, ce qui empêche d’y estimer la sensibilité des durées. Les quatre ruptures X1 sont attribuables au régime de construction décrit en section 4.1. Ces décomptes dépendent des niveaux explorés et ne donnent aucune probabilité d’échec en population.

## 7. Expériences et statistiques

### 7.1 Gels, amendements et sélection

Le [contrôle des gels](evidence/gels.json) retrouve le protocole V2 canonique et sa copie d’archive, le protocole ABC, les deux sections V3 contrôlées et le gel civil `cb727030…ff97`. Cinq divergences V2 subsistent après normalisation LF/CRLF. Le [relevé Git](evidence/historique_gel.csv) identifie le protocole vivant, run_e2.py, testability.py, test_testability.py et requirements.txt. Aucun de ces cinq chemins ne fournit la version gelée par son propre historique Git disponible. Le protocole vivant devait évoluer. Les changements sont en partie documentés par les amendements A4 et A7 dans `experiments/README_v2.md`, ainsi que par l’évolution des dépendances.

A7 décrit 54 recalculs ciblés liés aux chemins jumeaux et au départage. Les deux tables E2 avant et après ont le même index de graines. [La comparaison](evidence/analyses.json) trouve 34 lignes modifiées parmi les colonnes numériques communes à tolérance 10⁻¹⁰. Une réexécution peut rendre le même résultat. Ce décompte ne contredit donc pas les 54 recalculs. On ne dispose pas d’un lien immuable complet par ligne entre source initiale, amendement, environnement et sortie. Une empreinte atteste la correspondance d’un fichier, sans prouver à quelle date il a été scellé. Le premier gel géographique effectif inclut l’addendum, qui déclare l’antériorité du pilote et les substitutions. Conserver ces distinctions entre reproduction initiale et résultats révisés.

Les douze premiers chiffres hexadécimaux suffisent à lire les différences ci-dessous. Le CSV conserve les 64 chiffres et le nombre de révisions consultables par chemin.

| Chemin du manifeste V2 | Attendu | Copie auditée |
|---|---|---|
| `suivi/Audit/10_DM2_Experimental_Protocol.md` | `adcd0570d8ac` | `82e4b267620a` |
| `experiments/run_e2.py` | `652c3c868f80` | `dfa152329e35` |
| `src/optimization/testability.py` | `f3ae45bb56ab` | `94c8f4700ceb` |
| `tests/test_testability.py` | `82f52acfd11e` | `379800d169d4` |
| `requirements.txt` | `59f6cfa89e07` | `bdbeed147a7f` |

E01 est une limite importante de reproduction exacte. La divergence est prouvée. Son existence ne permet de conclure ni à une altération intentionnelle ni à l’invalidité de toutes les estimations. Pour chaque ligne révisée, produire un manifeste additionnel reliant la version initiale, l’amendement, les sources, l’environnement et la sortie. Conserver le manifeste original.

### 7.2 E1, comparaison de méthodes

Le [recalcul](evidence/statistiques.json) lit 840 graines disjointes, de 1 000 000 à 1 000 839. Le bloc principal comprend 720 graphes et 1 440 couples graphe-problème, le bloc de robustesse 120 graphes et 240 couples. Les 1 440 références principales sont enregistrées optimales. Aucune incohérence de nombre de répétitions ou de succès par rapport au profit enregistré n’a été trouvée. L’audit n’a pas redémontré toutes les optimalités historiques. La contrainte de difficulté est active dans 582 cas OP-CD. Les cas triviaux sont 129 et 254 respectivement.

| Problème | Glouton | Recherche locale | Recuit moyen sur dix essais | Recuit sur cas non triviaux |
|---|---:|---:|---:|---:|
| OP-C | 35,83 % | 39,72 % | 52,14 % | 41,69 % |
| OP-CD | 50,28 % | 57,50 % | 69,28 % | 52,53 % |

Le recuit devance la recherche locale de 12,42 points sur OP-C et 11,78 sur OP-CD. Les IC à 95 % rééchantillonnés par paire, 5 000 tirages de contrôle, sont respectivement [10,24,14,79] et [9,54,14,14] points. Les [six comparaisons appariées](evidence/gee.json) restent sous 0,001 après Holm dans un contre-calcul à 50 000 permutations. Le minimum de résolution de la simulation ne permet pas de départager les très petites valeurs p. L’avantage de la recherche locale sur le glouton en OP-C n’est que de 3,89 points. L’intervalle traverse le seuil d’effet de 5 points. La significativité ne garantit pas une amélioration d’ampleur utile.

La GEE logistique à grappe par graine tient compte des répétitions. Les modèles de corrélation échangeable et indépendante convergent. Sous la structure principale, l’odds ratio du doublement de taille est 0,510 et celui du passage à OP-CD 2,26. L’effet de ρ n’atteint pas 5 % après Holm sous la structure principale (0,0575), mais atteint ce seuil en sensibilité (0,0160). Il faut le présenter comme instable. Les dix essais du recuit influent sur la pondération des lignes du modèle commun. Vérifier une analyse par méthode à poids égal serait plus utile que multiplier les graines sans objectif. Les coefficients de densité sont par unité entière de densité. Les extrapoler hors des niveaux expérimentés serait trompeur.

### 7.3 E2, testabilité des choix

Les 1 440 lignes brutes ont 1 440 graines distinctes et aucune en commun avec E1. Répartition de 990 principales, 360 en couches et 90 de robustesse. Les 1 200 groupes pour k=2,4,8 sont des regroupements de décisions, avec 720, 336 et 144 lignes. Éviter de les additionner aux instances comme réplications indépendantes. Sur les champs structurels et taux I0 contrôlés, aucune différence entre JSONL bruts et table aplatie. Les scénarios d’incertitude font appel à un échantillonnage sur 206 instances. Le maximum atteint 568 811 chemins. L’écart maximal à 1 des sommes de probabilités O-WS est de 6,7×10⁻¹⁶. Les [résidus de corrélation E1](evidence/correlation_e1.csv) et [E2](evidence/correlation_e2.csv) agrégés par taille et ρ restent chacun sous trois erreurs-types. Cela valide un contrôle du générateur à ce niveau de regroupement.

Sous information complète, α est la probabilité d’accepter une référence non optimisatrice et β celle d’accepter le comportement simulé étudié. Le test T-PE demande l’efficacité de Pareto. T-WS requiert la compatibilité avec une somme pondérée. Sur le bloc principal, α moyen de T-PE est 0,298 sous R1 et 0,481 sous R2. Pour T-WS sous R1 il est de 0,147. Les chemins efficaces supportés représentent 25,02 % de la somme des chemins efficaces du corpus, proportion pondérée par effectifs et distincte d’une moyenne de proportions par instance.

| Hypothèse | Contre-calcul | Conclusion |
|---|---|---|
| H2a et H2a′ | Pentes de logit fractionnaire sur log du nombre de chemins −0,908 et −0,677, erreurs-types robustes 0,015 et 0,031 | Effet négatif retrouvé, y compris en couches avec contrôle de ρ |
| H2b | Différence appariée R1−R2 de −0,183, IC à 95 % de −0,191 à −0,174 | Le modèle nul choisi compte |
| H2c | Médiane du rapport de vraisemblance 1,294, IC à 97,5 % de 1,256 à 1,339 | Borne supérieure sous 3, discrimination faible du comportement myope |
| H2d | Rejet de 38,33 % des choix ε, IC à 97,5 % de 37,17 à 39,41 % | Borne inférieure supérieure à 5 %, incompatibilité fréquente avec une somme pondérée |

Le log du nombre de chemins corrèle à 0,703 avec la taille dans le bloc principal. L’expérience en couches apporte un contrôle utile. On ne peut toutefois attribuer un effet causal général au nombre de chemins indépendamment de leur structure. Les seuils, le tirage Dirichlet des poids, les cellules de normalisation pilote et les hypothèses de données manquantes déterminent les résultats. Les boîtes d’incertitude fournissent des verdicts possibles et nécessaires par coins favorables ou défavorables uniquement sous additivité, séparabilité, indépendance des paramètres et ensemble admissible fixe. Les conditions peuvent échouer pour des routes qui ferment ou des données manquantes corrélées. Les taux E2 ne mesurent pas une probabilité de rationalité historique.

### 7.4 V3, robustesse et couplage

Les 36 alternatives de la table multicritère abstraite V3 sont classées possibles seulement. En scénario prudent cinq sont efficaces et les cinq sont supportées. Il serait excessif d’y annoncer un gain universel de la méthode ε. Pour la résistance documentaire, `src/decision/resistance.py` admet au moins trois critères renseignés, transforme les intervalles sur une échelle commune et utilise [0,1] pour une information manquante. La dominance nécessaire exige que la borne basse dépasse ou égale les bornes hautes adverses sur les critères communs, avec au moins un avantage strict. Le sous-ensemble peut différer selon la paire. L’acyclicité du graphe ne suffit pas à établir la transitivité de cette relation. La réduction transitive doit rester une représentation prudente.

Le calcul SMAA simule 20 000 tirages, graine 20261213, poids Dirichlet uniformes et valeurs uniformes par intervalle. Il estime des fréquences de rang selon ces choix, sans identifier les préférences réelles. Les 41 lignes initiales et 63 étendues ont des sommes de probabilités par rang à moins de 0,0005 de l’unité après arrondi. La règle de départage stable peut favoriser l’ordre initial en présence de scores égaux. Le double codage de 24 lignes et le rapprochement climatique de 180 lignes apportent des contrôles internes. Ils ne rendent pas deux traditions indépendantes. L’addendum V3 documente la substitution du climat moderne et de la mesure de chaleur. Ne pas confondre la moyenne de maxima et un maximum absolu.

Dans ABC, A ignore des contraintes que le rejeu rétablit, B les lit des fichiers et C les extrait de Neo4j. Le [recomptage](evidence/statistiques.json) couvre 19 réseaux par quatre mois, aucune paire répétée. Sur 72 plans annoncés par A, 11 échouent au rejeu, quatre pour NET-INCOMPATIBLE seul. Les quatre autres lignes n’annoncent aucun plan. B et C ont les mêmes entrées et solutions sur 76 cas, 68 faisables. Cette identité démontre la fidélité de transfert. Elle n’établit pas une supériorité algorithmique de la base. Les médianes d’extraction enregistrées sont de 0,8 ms pour les fichiers et 230,7 ms pour Cypher, très supérieures dans ce second cas à la résolution médiane de 1,2 ms côté C. Comparaison dépendante du cache, de la connexion et de la machine.

- ABC donne initialement 50 optima SCIP, 8 impossibilités et 18 limites. Les 58 statuts conclus concordent. Le complément reprend les 18 et obtient autant d’optima concordants.
- Le banc RCSPP compte 100 cas, 79 optima, 4 impossibilités prouvées et 17 limites. L’exploration complète conclut sur 56. Une seule ligne de ce banc apparaît dans le complément de 19 lignes. Il reste 16 statuts PLNE initiaux non levés par ce complément. Une autre méthode peut avoir vérifié des lignes correspondantes.
- Les 50 chaînes de dépôts donnent 32 cas faisables avec accord de dualité et d’énumération et 18 cas impossibles. Une valeur vide dans une colonne d’accord ne devient jamais un succès par défaut.

L’unité de généralisation est le réseau ou la graine, les mois sont des mesures répétées et les cas pédagogiques ont été choisis pour exposer des comportements. L’effet de la prise en compte des contraintes est réel dans cet échantillon. Sa fréquence n’est pas estimée pour la population des trajets antiques.

## 8. Neo4j et Cypher

### 8.1 Base réelle et isolation

Les [requêtes conservées](evidence/requetes.json) ont été exécutées sur la base réelle en lecture. Le [relevé brut](evidence/base_reelle.json) confirme **88 663 nœuds, 270 628 relations et 41 contraintes d’unicité**, dont 40 sur nœuds et une sur relation. On compte 39 labels, 48 types de relations et 46 index en ligne dont 44 RANGE et 2 LOOKUP. Les identifiants simples contraints testés ne sont jamais absents. Unicité et existence sont des exigences distinctes. L’absence de null sur cet état ne garantit pas l’état suivant.

- 673 Place n’ont aucune relation et quatre GEOGRAPHIC_CONNECTION sont réflexives. Une place de catalogue peut être utile sans arc. Les entités de type Net ne présentent aucun lien avec une entité hors de cette famille dans la requête de séparation.
- Les 149 258 GEO_STEP comprennent 117 050 S1, 626 S2, 31 306 S3 et 276 X1. Les identifiants d’étape sont uniques dans chaque scénario. Les champs essentiels testés sont renseignés, les durées sont entières positives, les fractions de longueur 12 dans [0,1] et les extrémités correspondent. Aucun identifiant de segment manquant dans le contrôle et aucune étape sans série de neige de douze valeurs malgré les 20 cellules incomplètes.
- On observe 31 718 paires d’extrémités répétées pour GEO_STEP, trois pour HAS_RESOURCE et cinq pour EVIDENCED_BY. Ce décompte ignore volontairement les propriétés. Des scénarios peuvent partager une même paire orientée. Il ne permet pas à lui seul de supprimer des faits.
- Les 76 257 segments ont des formes et des indications de source dans les classes contrôlées. Les 87 solutions civiles ont des listes d’étapes et de départs complètes. La base utilise les relations aux paramètres, lieux et sources. La maille climatique reste une référence par clé et l’ordre des segments une liste de clés. Contrôler leur intégrité explicitement après chaque import évite des omissions silencieuses lors d’un MATCH.

Les opérations d’écriture ont toutes visé des bases éphémères sans montage des volumes Neo4j du projet. Le premier double chargement puis un deuxième essai ont rendu les mêmes effectifs et les mêmes contenus de réseaux contrôlés. Un premier redémarrage a changé le port dynamique et interrompu la reconnexion. Inclure l’URI dans la comparaison suivante a encore donné un indicateur négatif malgré les mêmes effectifs. L’[essai corrigé de l’auditeur](evidence/isolation.json) compare le contenu indépendamment du port, avec persistance et restauration vérifiées. Il s’agit d’un contrôle d’idempotence par inventaires et empreintes des 19 réseaux, sans prétendre à une comparaison binaire de toutes les propriétés.

La [seconde session interactive](evidence/isolation_commandes.json) a volontairement sauvegardé une NetRoute. Le clone a fini à 88 664 nœuds et 270 631 relations, soit un nœud et trois relations de plus. Le contrôle d’égalité globale après interface vaut donc faux, celui des empreintes des réseaux restaurés vaut vrai. Les deux instances temporaires ont été arrêtées. Les [comptages après vérification](evidence/base_apres.json) de la base du projet sont inchangés. Ces comptages seuls ne constituent pas une comparaison de toutes les propriétés.

### 8.2 La base influe-t-elle sur une décision ?

| Perturbation sur copie | Avant | Pendant | Retour |
|---|---|---|---|
| Fermeture annuelle de d1 sur NET-DYN | d1–d2, 6 jours, déficit 0 | d3–d4, 10 jours, déficit 2 | d1–d2, 6 jours, déficit 0 |
| Horizon de S3 en juillet | 30, optimum 5 jours | 4, aucune arrivée admissible | 30, optimum 5 jours |

La fermeture est enregistrée puis lue par Cypher, présente dans le modèle et suivie d’un changement d’arcs. Le numéro de version progresse lors des écritures, y compris à la restauration. Le navigateur reproduit la transition 6 → 10 → 6. Le cycle d’horizon teste une deuxième famille de contraintes avec le solveur civil. La [vérification sur la base permanente](evidence/base_apres.json) retrouve les valeurs initiales. Les opérations utilisateur modifiant les données ont été cantonnées au clone.

### 8.3 Performance

Les profils du fichier `base_reelle.json` montrent un accès par index unique aux paramètres et une recherche indexée des relations puis des segments pour la géométrie. La requête S3 des arcs fait un Expand(All) sur 149 258 étapes, puis filtre et associe les cellules pour renvoyer 30 672 lignes. Un index composé (scenario,leg) sert à la recherche d’une géométrie ciblée. Sa seule présence ne garantit pas sa sélection pour une extraction par scénario. Mesurer coût de recherche, volume transporté et temps de décodage avant de changer l’indexation. Les lectures de contrôle de tous les arcs ont pris 97,16 s pour S1 et 41,62 s pour S3 dans ce passage lourd avec géométrie et propriétés. Ce ne sont pas des temps usuels de clic. Un cache de données dépendrait de la version, du scénario et des paramètres agissant sur l’élagage.

## 9. Parcours du tableau de bord

Le navigateur Edge a utilisé le serveur Streamlit du clone. Les [mesures par page](evidence/navigation.json) et [captures](evidence/captures/) couvrent les 18 adresses du routeur et deux vues civiles complémentaires. Chaque adresse principale a rendu son écran de présentation sans exception initiale, avec 60 graphiques détectés au total. Les durées de 12,25 à 14,10 s incluent les attentes du pilote, la stabilisation et la capture pleine hauteur. Elles ne mesurent pas un temps de réponse serveur isolé. Largeurs 1 440 et 420 pixels CSS, cette dernière par émulation, sans reproduire tous les comportements tactiles.

| Page et capture | Lecture de première visite et action qui importe |
|---|---|
| 01 Accueil | La problématique apparaît dans le titre. Donner un accès immédiat au cas civil et à son hypothèse principale |
| 02 Contexte | Les filtres historiques situent la période. Garder visible la différence entre événement et choix |
| 12 Atlas | La chronologie et la carte expliquent les lieux. La proximité avec la cartographie de décision justifie des renvois réciproques |
| 03 Données | Vue de qualité utile. Rendre les dénominateurs régionaux aussi visibles que les totaux |
| 04 Neo4j | Exploration d’entités, requêtes et export. La connexion active et les résultats vivants apportent une preuve. Débordement de 69 px à largeur réduite |
| 05 Modèle | Les onglets structurent les formulations. Lier à chaque variable son unité et son domaine. Débordement de 17 px |
| 06 Laboratoire | Poids, budgets et choix observé rendent le multicritère manipulable. Fournir une indication quand plusieurs chemins rendent le même vecteur |
| 07 E1 | Le choix de strate est éclairant. Toujours annoncer le nombre d’instances et la moyenne des dix essais |
| 08 E2 | Les contrôles de poids rendent l’inversion concrète. Mettre les deux modèles nuls près du résultat. Débordement de 44 px |
| 09 Incertitude | Utile pour comparer possible et nécessaire. Préciser les corrélations interdites dans la boîte |
| 10 Testabilité | Justifications détaillées. Hauteur mesurée de 9 708 px, débordement maximal de 271 px. Proposer d’abord les conditions bloquantes |
| 11 Conclusions | Bonne synthèse de lecture. Les hypothèses non conclues doivent rester visibles séparément des rejets |
| 13 Système de déplacement | Repères historiques utiles pour les paramètres. Débordement de 69 px. Éviter le transfert automatique au modèle civil |
| 14 Épisodes | L’analyse documentaire se lit indépendamment du choix d’itinéraire. Débordement de 76 px |
| 15 Logistique | Les hypothèses de climat et de ration méritent une légende commune. Débordement de 140 px |
| 16 Décision | Comparaison de deux scénarios abstraits, contrôle PLNE et sauvegarde en exploration. La signification de « faisable » doit inclure le statut de preuve |
| 17 Couplage | Les essais ABC expliquent le rôle des contraintes. La démonstration dynamique est ailleurs. Débordement de 16 px |
| 18 Cartographie | Sept onglets, plusieurs dizaines de contrôles, comparaison civile, scénarios et diagnostic de modification du graphe. La richesse rend le cas central difficile à trouver |

Les [deux comparaisons civiles](evidence/captures/18_civil.png) distinguent simulation enregistrée et calcul direct. S3 donne 5 jours en janvier et juillet avec expositions 0 et 5. Le test d’intégration `tests/test_civil.py` L118–130 compare les deux séries de coordonnées Plotly à la référence. Le contrôle indépendant des 87 tracés va jusqu’au GeoJSON. Il ne porte pas sur 87 inspections pixel par pixel. À largeur réduite, la [barre latérale ouverte](evidence/captures/18_mobile.png) occupe 300 pixels sur 420. Une [seconde capture](evidence/captures/18_mobile_replie.png) montre le contenu après repli. Un décalage horizontal détecté sur une page est un signal à examiner, en particulier pour les formules et tableaux. Les indicateurs de noms accessibles par le DOM ne remplacent pas un essai au lecteur d’écran.

Les [103 déclarations statiques](evidence/controles_declares.json) comprennent les onglets et des appels réutilisés pour plusieurs scénarios. Le nombre d’éléments visibles dépend du mode, de l’onglet et de la solution. Le pilote a sélectionné les 19 onglets relevés en présentation et basculé entre les deux modes. Les premiers sélecteurs techniques manquaient certains menus et curseurs. Le [second protocole de commandes](evidence/commandes.json) s’appuie sur les entrées HTML réellement rendues et consigne l’état avant et après. Le [bilan d’interaction](evidence/interactions.json) sépare les variations observées des simples événements. Les clics d’export n’ont pas produit de téléchargement persistant. Les combinaisons de toutes les valeurs, les commandes internes de chaque graphique et les aides techniques externes ne sont pas certifiées.

Les [102 lignes d’interaction](evidence/actions.csv) couvrent 99 événements envoyés sur le clone et trois éléments hors vue. Les [14 reprises en mode fichiers](evidence/filtres_verifies.json) complètent ce relevé après interruption. Le premier pilote de reprise ne renvoyait pas correctement l’état final du contrôle. Sa trace est conservée. Au total, **91 variations d’état sont observées**, dont 12 reprises, neuf lignes correspondent à des boutons et deux effets restent indéterminés. Il s’agit du choix du réseau expérimental depuis Neo4j et du filtre des types de nœuds. Ce classement identifie le type de contrôle et ne garantit ni la transmission de chaque clic ni la justesse métier de chaque réponse. Docker était indisponible après la reprise. Les nouvelles mesures hors ligne ne remplacent pas celles du clone connecté.

Sur la copie jetable, le mode Exploration a permis d’enregistrer une route, de fermer d1 puis de restaurer NET-DYN. Les légendes du graphe indiquent les changements de jour et de trajet. Deux lignes de Décision ont donné un indicateur positif, après contrôle PLNE et sauvegarde. Le pilote initial (`tools/dashboard_screenshots.py`, L65–66) additionne les éléments `stException` et les dialogues « Page not found ». Ce compteur ne permet donc pas d’attribuer les deux signaux à des erreurs du solveur. La [première reprise](evidence/exception_ui.json) et les [journaux](evidence/incidents.json) n’établissent aucune exception serveur. L’enregistrement sur le clone est vérifié en base.

**I05, défaut de navigation démontré, gravité importante.** Le [test différentiel](evidence/detail_decision.json) en mode fichiers observe un dialogue visible « Page not found » lors de l’ouverture directe de `/decision`, avant toute action. Le titre et les tableaux de la page sont simultanément présents. Les quatre observations de ce parcours gardent le même signal. En partant de l’accueil et en suivant le lien latéral, aucune des cinq observations ne le présente. La PLNE termine dans les deux parcours et les neuf relevés contiennent zéro élément `stException`. Un seul parcours par voie ne mesure pas la fréquence de l’incident. La cause des deux signaux historiques, en particulier pendant l’écriture, reste **non confirmée**. Vérifier l’initialisation des routes lors de l’accès direct, séparer les compteurs dans le pilote et capturer le texte au moment d’un clic sur clone. Les alertes d’infaisabilité attendues après contrainte sont à traiter séparément.

Le tableau de bord fournit une véritable décision sur le périmètre couvert. Les contrôles des contraintes modifient la solution et les témoins. Il sert aussi de support pédagogique à résultats préchargés. Une priorité d’usage serait d’afficher simultanément le choix, l’autre extrême, le temps d’attente, les kilomètres hypothétiques, la limite d’horizon et la cause d’une absence de solution. Cette information explique pourquoi un choix change.

## 10. Code, tests et maintenance

### 10.1 Analyse statique

L’[analyse par arbre syntaxique](evidence/code.csv) couvre 193 fichiers Python des cinq répertoires actifs, dont 55 modules src, 74 outils, 37 fichiers dashboard y compris ses tests, neuf scripts d’expérience et 18 fichiers tests. Dans src, 353 des 459 fonctions ont une annotation de retour et 232 une docstring. Dans tools, ces nombres sont 169 et 43 sur 275. Les annotations ne vérifient pas la validité des unités ni des données externes. La séparation des domaines existe, avec de l’I/O et des règles de décision encore réunies dans des fonctions longues.

Le [relevé statique](evidence/statique.json) identifie des maxima de 289 lignes dans final_numbers, 276 dans availability_v2, 179 dans cartes et 174 dans analyze_e2. Deux noms de fonctions de niveau module apparaissent une seule fois lexicalement, `write_cypher_file` et `ecrire_fichiers`. Un appel externe ou depuis un carnet reste possible. Aucun corps identique de fonction d’au moins neuf lignes n’a été repéré par la comparaison AST, qui ne détecte pas les variantes proches. Quatre fichiers contiennent un gestionnaire large réduit à pass. Dans rechargement.py L37, il sert à essayer une autre méthode si psutil manque. Les autres se situent dans la collecte ou des utilitaires. La remontée structurée des causes compte davantage qu’une interdiction globale des exceptions.

La complexité devient déterminante pour l’énumération de chemins, les tableaux temporels, les matrices de distances et la sérialisation géographique. Les plafonds d’exploration et lectures par blocs protègent en partie la mémoire. L’extraction des coordonnées par expression régulière dans `tools/neo4j_civil.py` L73–86 dépend du format de sérialisation. Un essai de réécriture compacte du JSON et une mesure de mémoire maximale par étape seraient utiles. Les limites de conteneur ne constituent pas des mesures de consommation. Les chemins absolus de poste ont surtout été repérés dans des sorties locales. Le défaut de portabilité le plus reproductible reste la détection de racine des carnets.

### 10.2 Portée de la suite automatisée

La [suite non filtrée](evidence/pytest.log) sous Python 3.14.2, réinstallée hors ligne dans un environnement isolé, donne **404 réussites, aucun échec, aucune omission et trois avertissements de dépréciation SWIG** en 113,49 s au dernier passage. L’instrumentation sys.monitoring compte les lignes attribuées au bytecode du processus pytest ayant reçu un événement LINE, hors tests. Cette approximation inclut des définitions et manque certains processus enfants. Elle ne mesure pas les branches et ne couvre pas les essais complémentaires du navigateur.

| Ensemble | Lignes touchées / repérées | Part indicative |
|---|---:|---:|
| src | 4 480 / 7 806 | 57,4 % |
| dashboard | 4 301 / 4 658 | 92,3 % |
| experiments | 457 / 1 294 | 35,3 % |
| tools | 469 / 7 116 | 6,6 % |
| Total | 9 707 / 20 874 | 46,5 % |

[Mesure par fichier](evidence/couverture.csv). M1 et les dépôts partagent un module atteint à 95,40 %, le simplexe à 93,16 %, le bicritère à 89,06 % et le client civil à 91,46 %. Les modules réseau, relief, harmonisation et import civil atteignent respectivement 29,66 %, 25,90 %, 32,01 % et 0 % dans cette mesure. L’import a été exercé séparément par reconstruction. Les contre-exemples M01–M04 montrent pourquoi une forte couverture de lignes ne garantit pas le bon contrat.

En particulier, la colonne des lignes non vues inclut tout le bloc L128–139 de `src/optimization/exact.py`, qui porte la grille ε mise en cause par M04. Le pilote `tools/run_geo_confirmatoire.py` est atteint à 17,30 %. À l’inverse, les cas M01–M03 relèvent du module fortement parcouru. Il manque surtout des assertions sur la dernière solution non dominée, la longueur du plan, la continuité et la restitution de deux livraisons au même lieu. Les 404 succès et les quatre contre-exemples sont donc compatibles.

Cinq fonctions ont été repérées sans instruction assert directe. Plusieurs emploient légitimement pytest.raises, dont `tests/test_civil.py` L109 et `tests/test_optimization.py` L33. Ce signal lexical ne prouve aucune vacuité. Un contrôle d’absence d’exception, une égalité de totaux ou deux calculs réutilisant le même constructeur ne suffisent pas seuls. Les assertions sur dates, budgets, ordre des coordonnées et restauration après perturbation sont plus probantes. La liste des tests à prioriser est en [section 4 des manques](05_Elements_Manquants.md).

## 11. Revue des 17 carnets

Les [inventaires de carnets](evidence/carnets.csv), [cellules exécutables](evidence/cellules.csv) et [repères de lecture](evidence/lectures_carnets.csv) recensent les imports, titres, compteurs, sorties et indices de risque. Pour chacun, les compteurs de code sont consécutifs depuis 1, aucun compteur absent et aucune sortie d’erreur persistée. Certaines cellules ne font que définir des fonctions. Les images comptées sont celles embarquées en MIME image, pas l’ensemble des tableaux ou figures interactives. Seul le 17 échappe à la recherche explicite d’une racine nommée RO relevée dans les seize autres. Le lancement intégral des carnets de collecte aurait écrit des données. Les compteurs et sorties sont donc contrôlés sans prétendre à une réexécution de bout en bout.

| N° | Code / images | Rôle, dépendance principale et validité de lecture | Traitement proposé |
|---|---:|---|---|
| 01 | 40 / 8 | Collecte initiale par requêtes, métadonnées et EDA Pleiades. Les totaux de la conclusion cellule 85 décrivent une photographie initiale | Dater la photographie, isoler téléchargements et lecture |
| 02 | 9 / 0 | Intégration via preprocessing et tables locales. La couverture dépend du dénominateur choisi | Conserver les contrôles de clés et déléguer les transformations au script unique |
| 03 | 7 / 4 | Indicateurs historiques avec GeoPandas. Le biais est-ouest est corroboré | Afficher les effectifs et la catégorie inconnue sur la carte |
| 04 | 9 / 2 | Modélisation des graphes et requêtes historiques. Comptages antérieurs à l’extension | Identifier le schéma et le millésime, relier au 15 |
| 05 | 5 / 1 | PLNE, chemins, démonstration des sous-tours, PuLP | Conserver la comparaison avec et sans MTZ, limiter sa généralisation |
| 06 | 4 / 2 | Comparaison d’algorithmes sur cas didactiques | Rapprocher du 05, laisser les inférences au 11 |
| 07 | 9 / 4 | Pareto, poids et ε sur jeux abstraits | Ajouter le cas M04 et la distinction grille/front complet |
| 08 | 7 / 3 | Premier benchmark depuis sorties V1 | Archiver comme étude pilote clairement datée |
| 09 | 4 / 1 | Sensibilité historique par simulation conditionnelle | Garder la condition visible et renvoyer au 13 pour les données manquantes |
| 10 | 5 / 2 | Synthèse depuis key_numbers.json, référence antérieure | Réduire à un index des résultats V1, éviter une deuxième source de chiffres courants |
| 11 | 11 / 1 | E1 depuis les tables et visualisations V2, effets de taille et de méthode | Conserver les strates et rappeler l’effet de la structure de corrélation |
| 12 | 10 / 3 | E2, comportements, incertitude et lecture de validation | Distinguer échantillonnage, chemins équivalents et amendement A7 |
| 13 | 6 / 0 | Disponibilité documentaire et matrice de testabilité | Conserver comme justification du changement de problématique |
| 14 | 10 / 2 | Petit problème en fractions, simplexe, dualité et séparation | Garder pour la vérification manuelle, préciser plafonds et portée |
| 15 | 16 / 2 | M1–M3 et intégration Neo4j, dépend de réseaux préchargés | Relier stocks et témoin daté, annoncer les opérations de base |
| 16 | 14 / 12 | Comparaison spatiale, couverture, relief et climat, dépend des couches harmonisées | Refaire la partie ORBIS après contrôle des coordonnées, ajouter les résidus |
| 17 | 5 / 2 | Comparaison civile par fichiers, géométrie et client graphe | Conserver comme entrée principale, juxtaposer H2 et gain sous budget |

La progression conseillée pour une soutenance technique est 13 → 16 → 17 → 15, puis 14 pour une preuve manuelle et 11–12 pour la portée statistique. Les autres restent utiles à la traçabilité.

## 12. Docker, diffusion, sécurité et organisation

Le Compose fixe Neo4j Community 5.26.35 et une image Streamlit locale. Les trois ports sont limités au bouclage, les volumes de données et de journaux sont nommés, les deux services ont des sondes et le démarrage du tableau dépend de la santé Neo4j. Le réseau par défaut permet la résolution interne de neo4j. L’image Streamlit exécute un utilisateur non privilégié et monte la racine en lecture seule. Les limites déclarées sont 2 Go pour Neo4j et 1 Go pour le tableau. Les noms imposés de volumes et de conteneurs exigent de la prudence pour deux installations concurrentes. Une sonde HTTP ne prouve ni la connexion Bolt ni la présence des données.

Les essais ont démarré des conteneurs neufs depuis les images locales, importé une base vide, réévalué les contrôles après redémarrage, créé un environnement Python isolé depuis le cache et exercé l’interface avec montage en lecture seule. Les ports et le réseau des clones ont été isolés du Compose de travail. Ils ne prouvent ni un nouveau téléchargement de toutes les images, ni un build sans cache, ni la restauration d’une sauvegarde binaire existante. Le redémarrage réussi et la reconstruction logique sont deux garanties utiles mais différentes d’un essai de restauration de sauvegarde.

**Parcours d’un tiers.** Le README décrit correctement le prérequis de la copie complète et d’un volume initialisé. Les commandes de `documentation/REPRODUCTIBILITE.md` séparent installation, chargement et recalcul. Un tiers partant du seul index Git ou de l’archive n’a pas les mêmes prérequis. Les 232 fichiers du manifeste de diffusion contrôlés dans le périmètre concordent avec les empreintes, sans différence sur les homologues locaux. L’archive ne contient notamment pas le journal d’acquisition, le manifeste des réseaux, les entrées civiles, la comparaison géographique ou le carnet 17. Elle constitue une distribution de sources à vocation distincte. Un clone du seul HEAD manque aussi des éléments actifs comme le chargeur civil et le gel géographique. Livrer un cas minimal reconstructible vérifierait la promesse pédagogique sans distribuer tout le corpus.

**Sécurité.** [État Git](evidence/git.json) et [répartition des bruts](evidence/diffusion.json). Dans le périmètre étudié, 1 711 fichiers suivis, 361 candidats non suivis, 252 fichiers bruts et 76 traités déjà suivis. Aucun candidat de 20 Mo ou plus au seuil du contrôle. Le fichier local d’environnement n’est pas suivi et aucune occurrence de son chemin exact n’est retrouvée par le contrôle historique. Aucun motif de jeton, clé privée, URL avec identifiants ou valeur active n’est relevé dans les fichiers textuels sélectionnés ou les entrées d’archive vérifiées. Trente-sept fichiers présentent des chemins de poste. Le contrôle ne couvre pas tous les encodages binaires, toutes les anciennes révisions de chaque fichier ni des secrets de format inconnu. Les secrets ne sont pas exportés. Un montage en lecture seule laisse les fichiers lisibles au processus dans le conteneur. Restreindre le périmètre et les privilèges du profil de démonstration.

Les [110 versions de l’environnement de test](evidence/dependances.csv) ont obtenu une réponse du [service public de métadonnées PyPI](https://docs.pypi.org/api/json/). Aucun avis actif n’a été retourné lors du relevé. Cela ne couvre pas les paquets système des images, les dépendances propres à une autre installation ou une vulnérabilité encore non signalée. Un contrôle au moment de publier reste nécessaire.

**Droits de diffusion.** La licence doit être déterminée pour chaque objet publié, y compris données dérivées et traductions. [Pleiades](https://pleiades.stoa.org/downloads) indique CC BY 3.0, donc l’attribution accompagne la réutilisation. Le dépôt [AWMC](https://github.com/AWMC/geodata) affiche ODbL 1.0, à rapprocher des couches spécifiques et de leurs éventuelles conditions. [WorldClim](https://worldclim.org/about.html) distingue usage académique ou non commercial et redistribution soumise à accord préalable. La possibilité de publier certaines cartes de recherche ne donne pas une autorisation de diffuser les rasters ou des extractions détaillées. [HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers) renvoie aux conditions HydroSHEDS applicables. Les exclusions Git WorldClim sont utiles et le contrôle n’a pas repéré ces noms parmi les candidats. Ce résultat ne tranche pas les droits sur les autres données, les dérivés et les traductions. Aucune licence de code à la racine n’a été identifiée dans l’index. Une règle d’exclusion ne retire jamais un objet déjà suivi. La publication du dépôt complet est déconseillée en l’état.

**Organisation.** Les 86 groupes de fichiers identiques d’au moins 1 Kio comportent notamment des copies de sources antérieures dans le suivi. Les environnements locaux, caches, sauvegardes Neo4j et versions antérieures ont une utilité de travail ou de preuve. Ils n’ont pas tous vocation à être livrés. Garder une source de vérité par catégorie, avec Data pour les entrées et dérivés, src pour les méthodes, experiments pour les gels, tools pour l’orchestration, results par expérience et version, dashboard pour la restitution, tests pour les garanties et documentation pour les procédures. Conserver séparément un catalogue d’archives immuables. Une restructuration globale ne corrigerait ni un front incomplet, ni un trajet invalide. Ne rien retirer avant d’avoir prouvé l’équivalence de reconstruction.
