# Addendum au protocole civil, avant le premier calcul confirmatoire

Le 19 décembre 2026, le document annoncé gelé ne possédait aucune liste
d'empreintes. Seuls le pilote et ESSAI étaient présents. Le premier gel effectif
inclut cet addendum. Les expériences E1, E2 et A/B/C restent distinctes.

## Décisions prises avant calcul

- Les 4 extrémités confirmatoires sont précises et de période compatible.
  Les relais et auberges de la route royale et son prolongement égéen motivent
  S1 et S3 ([Hérodote V, 52–54](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Herodotus/5b%2A.html)).
  Les rations de voyageurs de l'administration achéménide motivent S2
  ([archives de Persépolis, chap. 2](https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/saoc72.pdf#page=91)).
  [Strabon XV, 3, 1](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/15C%2A.html)
  donne une largeur géographique, sans préciser la route. Ces textes attestent
  des liaisons ou des distances, jamais la marche de notre voyageur.
  S1 a déjà servi au pilote. Son ordre de grandeur était connu. Aucune distance
  ne calibre le modèle. S2 et S3 servent aux comparaisons hors pilote.
  X1 reste exploratoire.
- Les classes du protocole sont des catégories d'inventaire. C/H désigne une
  période qui recoupe les années 334–323, sans preuve pour une année donnée.
  Conserver le code original, dont les marques de doute. Distinguer les routes
  postérieures des rares tronçons archaïques dans la couche « autre époque ».
  Les liaisons Pleiades ne prouvent pas la géométrie du tracé.
- Types de lieux par jeton exact. Le MNT est aligné sur sa grille. Le profil
  comprend les accès aux centres de pixels. Raccordement par distance sphérique.
  Le franchissement coûte trois heures par entrée dans une cellule fluviale,
  hors multiplicateurs, aussi dans les profils des routes. La branche qui
  continuait de découper les corridors aux fleuves est neutralisée.
- Les cellules POWER sans série nivale complète sont écartées au profit du
  voisin complet le plus proche. Un arc sans aucun segment valide WorldClim
  est exclu du calcul concerné, jamais chiffré à zéro. Les fractions sont
  renormalisées sur la partie valide. La sensibilité POWER repose sur les
  cellules complètes. À 1′ le 90e centile du lissage local atteint 461 m
  sur l'une des 16 dalles. Les ±400 m fixés ne couvrent donc pas tout.
- Le coût généralisé est le temps de caravane avec franchissements, en
  heures. Comparer sur le graphe fin minimum de km et minimum d'heures,
  hors saisons. Pas de prix antiques utilisables. L'optimalité discrète
  concerne le graphe d'étapes construit, pas tous les chemins du terrain.
- L'attente est gratuite, les départs d'une même étiquette dans un mois
  sont dominés par le premier. Contrôle indépendant de chaque point par
  rejeu. Pour SCIP, un témoin rejoué borne l'horizon par le haut. Deux
  passes de plus court chemin sur le DAG retirent les variables dont
  l'exposition minimale avant, pendant et après excède ε. Aucun temps
  minimal n'est imposé. Ces bornes sont testées contre l'énumération.
- H1 exige un statut optimal pour chaque confrontation et les deux mois.
  Sans preuve, suspendre H2–H5. H2 est rejetée si un rapport constant est
  observé sur les 50 chemins d'un mois ou si les quatre fronts sont simples.
  En l'absence de réfutation, moins de 50 chemins évaluables dans un mois
  rend le test non conclu. Un rapport toujours nul est constant.
  La mise à l'épreuve de la non-redondance sur chaînes synthétiques précède
  le gel. H3 porte sur l'enveloppe, pas sur une probabilité. La durée de
  90 jours est un calcul d'Hérodote. Les conversions alternatives de Smith
  restent distinctes. H4 peut dépendre du départage des ex æquo.
- Le gel couvre les entrées du solveur et son code. Les temps machine sont
  indicatifs. Les données d'arc et les dérivés climatiques restent locaux.
  Le couplage Neo4j rejoue le cas de base après import. Changer la neige
  dans le dashboard relève d'une exploration et exige de repartir du graphe
  avant élagage. Aucune modification du protocole historique.
