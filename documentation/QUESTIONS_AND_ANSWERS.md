# Questions probables du jury

## Question scientifique

**Pourquoi choisir Alexandre pour un problème de navigation ?**

Son espace historique couvre des milieux très différents et offre des sources à confronter. Les trajectoires militaires restent descriptives. L’application terrestre porte sur des déplacements civils dans ce même espace.

**Quels trajets sont justifiés indépendamment ?**

Hérodote V, 52–54 décrit des relais entre Sardes et Suse et le prolongement vers Éphèse. Les rations administratives de voyageurs motivent Suse–Persépolis. Strabon XV, 3, 1 fournit une largeur de région. X1 reste exploratoire. Les références exactes sont dans [l’addendum](../experiments/PROTOCOL_geo_deviations.md).

**S1 est-il un véritable test à l’aveugle ?**

Non. Le pilote portait déjà sur S1. Ses ordres de grandeur étaient connus. Aucune longueur antique n’a calibré le modèle. Les comparaisons S2 et S3 sont hors pilote. S2 n’offre aucun trajet à comparer et la validation externe reste donc limitée.

**Quelle valeur accorder au stade et à la parasange ?**

Hérodote donne 450 parasanges et 13 500 stades. Le modèle compare plusieurs conventions métrologiques tirées des notices de Smith. L’intervalle principal de S1 va de 2 395,2 à 2 697,3 km. Les 90 jours sont un calcul de l’auteur. Les intervalles représentent des conventions concurrentes.

**Le modèle confirme-t-il les routes anciennes ?**

Non. Pour S3, l’enveloppe 104,8–112,2 km recoupe 95,8–107,9 km, mais les 112,2 km de base dépassent cette borne. Les trois jours rapportés sont inférieurs aux quatre à cinq jours calculés. Les liaisons hypothétiques couvrent 21,68 % du trajet de juillet.

## Recherche opérationnelle

**Comment distinguer distance, coût et durée ?**

Sur le graphe fin, le chemin le plus court de S1 mesure 2 252,9 km et coûte 712,9 h. Le minimum d’heures est 694,7 h. La durée finale agrège des étapes en jours entiers avec saisons et attente. Aucun prix antique n’est supposé.

**Pourquoi la programmation dynamique est-elle exacte ?**

Chaque transition avance le temps. À lieu et jour identiques, l’avenir est identique dans ce modèle. Conserver l’exposition cumulée minimale suffit. À destination on élimine les couples dominés. L’exactitude concerne le graphe construit et l’horizon retenu.

**Pourquoi un plafond plutôt qu’une simple somme pondérée ?**

Le décideur peut fixer directement un maximum de jours secs. En optimisation discrète, certaines solutions efficaces ne sont optimales pour aucune pondération positive. La méthode par contrainte permet de les rechercher.

**Quelle différence entre une alerte et une fermeture ?**

Une alerte de neige peut ralentir le déplacement. Avec une altitude suffisante elle ferme l’étape. Les mois sont transmis par Cypher, la durée est évaluée selon le mois de départ. Le seuil de base est de 2 200 m et la vitesse est divisée par deux sous neige.

**Le nombre de points du front prouve-t-il la non-redondance ?**

En juillet S1 possède 42 points, mais les 50 chemins du test donnent un rapport constant. L’attente gratuite et les décalages de mois permettent d’autres compromis. Le critère H2 préétabli est rejeté, même si certaines décisions restent intéressantes.

**Quelle décision sous un plafond de 50 jours d’exposition ?**

Sur S1 en juillet, le minimum de durée est de 153 jours, dont 22 jours sans marche, avec 46,93 jours exposés. Sans plafond, l’arrivée a lieu le jour 98. Les 55 jours supplémentaires ne sont pas tous des jours d’attente.

**Pourquoi S2 reste-t-il infaisable ?**

Le graphe fin possède quatre composantes de tailles 93, 55, 1 et 1. Douze paires candidates entre composantes font intervenir des sites insulaires. Le filtrage terrestre ne garantit pas la connexité du réseau final. Cette coupure suffit à prouver l’absence de chemin dans le graphe et suspend les tests H2 à H5.

**Quelle portée donner à SCIP ?**

Les contrôles civils vérifient pour chaque budget les points des fronts réduits de janvier et juillet. On compte 47 accords sur S1, 2 sur S3 et 10 sur X1. Sur S2 aucun point ne permet cette confrontation. Le plafond temporel original de A/B/C a laissé 18 cas sans conclusion. Une solution réalisable sans borne d’optimalité reste une solution réalisable.

**Pourquoi le grand M et à quoi sert le dual ?**

Dans M3, une capacité valide lie le volume livré à la variable binaire d’ouverture. Un M excessif détériore la relaxation. Le dual de M2 donne une valeur marginale locale pour une contrainte du programme continu. On ne transpose pas cette interprétation telle quelle au modèle binaire.

## Graphe, carte et limites

**Neo4j améliore-t-il la valeur de l’optimum ?**

Sur les 76 cas A/B/C, B et C concordent lorsque les données sont identiques. A omet des contraintes et 11 des 72 plans annoncés échouent au rejeu. L’intérêt du graphe est la traçabilité, la modification et le partage des contraintes.

**Comment prouver que la carte vient du calcul ?**

Le solveur renvoie des identifiants d’étapes et des jours. Cypher retrouve leurs segments dans l’ordre. Les tests comparent chaque coordonnée aux géométries exportées. La superposition des lignes A et B sur S3 est attendue.

**La proximité d’un fleuve assure-t-elle un ravitaillement ?**

Non. Le modèle applique une pénalité de franchissement par entrée en maille fluviale. Il n’infère aucun point d’eau potable. Les besoins du modèle abstrait ne sont pas convertis en ressources historiques locales.

**Quelles sont les principales incertitudes ?**

La résolution du relief lisse les cols. L’écart atteint localement 461 m au 90e centile. Les normales climatiques sont modernes et de périodes différentes. Les étapes et les cellules de neige peuvent masquer des variations locales. Les liaisons hypothétiques, surtout à l’est, limitent toute généralisation.

**Quels résultats sont reproductibles sans téléchargement ?**

La copie complète permet de relire les entrées, les calculs et les preuves. Le code de diffusion exclut les données tierces. Trois fichiers ne disposent pas de journal d’acquisition. Le contrôle SHA-256 garantit la stabilité locale et ne certifie pas l’origine externe.
