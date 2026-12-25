# Note : comparaison des tronçons d'Alexandre, analyse exploratoire

Date : 23/12/2026. Statut : **exploratoire**. Cette analyse n'est ni confirmatoire, ni gelée, ni rattachée à un
protocole empreinté. Elle ne modifie aucun protocole gelé : `PROTOCOL_v2`, `couplage_ABC`, `v3` et `PROTOCOL_geo`
(avec ses écarts) restent inchangés. Son code est placé dans `src/retro/`, hors du périmètre gelé de `src/geonet/`.
Le contrôle `tools/reference_geo.py` le vérifie.

## Origine

Décisions de l'utilisateur des 22 et 23/12/2026 :

1. Levée de deux restrictions : le cadrage « caravane civile seulement » et l'interdiction d'analyser
   rétrospectivement l'itinéraire d'Alexandre.
2. Une condition : chaque verdict reste **conditionnel au modèle**.

## Question

Sur des tronçons dont une source antique donne la durée, le trajet documenté est-il proche du trajet le plus rapide
que calcule le modèle ? Et quelle part de l'écart tient à la route, quelle part au rythme de marche ?

## Plan

**Quatre tronçons :**

- A1 : Pella → Sestos, 334, avec trois étapes nommées par Arrien.
- A2 : Babylone → Suse, 331.
- A3 : traversée de l'Hindou Kouch, en 329 (Kapisa → Drapsaka) et en 327 (sens inverse, Bactres en variante déclarée).
- A4 : Gédrosie, 325, avec pour arrivée un point de région.

**Trois solutions par tronçon :**

- (a) optimum physique ;
- (b) optimum par les étapes documentées, exact grâce au réseau par couches ;
- (c) durée rapportée par la source. Le tracé de (c) n'est pas connu.

**Critères :** jours, kilomètres, jours de marche en mois sec (convention $P<2T$) et neige. Aucun score de profit.

**Chaîne :**

1. Neo4j : `GeoScenario`, `VIA`, `GEO_STEP`, `ClimateCell`, `GeoParameters`.
2. Cypher, puis le solveur exact.
3. Neo4j : `GeoSolution` et `HAS_SOLUTION`.
4. Tableau de bord : page « Les choix d'Alexandre », avec un simulateur qui relance le solveur.

## Paramètres déclarés

- **Rythme de base de référence :** 30 km/j (ORBIS, Scheidel 2015) ; préréglages 20 et 12 km/j. Le rythme de base
  est la distance couverte en 7 h **sur route plate**. La pente (Tobler), les gués (3 h) et la neige ralentissent la
  marche réelle.
- **Neige :** par défaut, elle ralentit (vitesse × 0,5) sans fermer les cols. La fermeture stricte (col enneigé
  au-dessus de 2 200 m) est un réglage.
- **Climat :** moderne (NASA POWER, WorldClim).

## Lecture obligatoire des résultats

- **Verdict.** On écrit toujours : « sous ces hypothèses, le trajet documenté est X % plus lent que l'optimum du
  modèle ». On n'écrit jamais qu'Alexandre « s'est trompé ». Le modèle ignore l'ennemi, la politique, les séjours et
  le ravitaillement.
- **Deux grandeurs séparées.** Le *tracé* est l'écart de longueur entre (b) et (a) ; il ne dépend pas du rythme. La
  *durée* est l'écart entre (c) et (a) ; elle dépend du rythme.
- **Deux vitesses à ne pas confondre.**
  - La *vitesse au sol* est la longueur du tracé optimal divisée par la durée documentée.
  - Le *rythme de base équivalent* est le plus grand rythme sur route plate pour lequel l'optimum dure au moins la
    durée documentée.

  En montagne, un rythme de base élevé correspond à une vitesse au sol faible.

## Réserves par tronçon

- **A1.** Le départ est supposé à Pella (Arrien dit « from home »). Les fleuves cités ne sont pas des lieux.
- **A2.** Le tracé n'est pas documenté et le mois est estimé. Seul l'écart de durée est mesurable.
- **A3, 329.** Ces durées ont servi à caler un facteur de neige dans l'ancien protocole logistique. La comparaison
  avec la fermeture stricte est donc une réfutation de cette règle sur ce cas, pas une validation indépendante du
  modèle.
- **A3, 327.** Les dix jours couvrent la traversée de la chaîne. La variante depuis Bactres est déclarée.
- **A4.** Pura est un point de région. Le verdict porte sur la durée et l'exposition sèche, pas sur la distance.

## Contrôles

- **Étapes imposées :** exactes, comparées à la force brute (`tests/test_alexandre.py`).
- **Solveur vectorisé :** identique à la programmation dynamique de référence sur 144 cas réels
  (`tools/verifier_alexandre.py`, journal dans `results/alexandre/evidence/`).
- **Arrivée la plus rapide :** contrôlée par Dijkstra dépendant du temps à chaque résolution.
- **Points supportés :** l'enveloppe convexe exacte et le programme linéaire du projet concordent.
- **Inventaire Neo4j :** contrôlé par `tools/neo4j_validate.py` (contrôle `alexandre_inventaire`).

## Étude complémentaire : ordre des conquêtes et détour côtier

Cette étude ne répond pas à la question « les bonnes villes ? », faute de valeur documentée des villes (condition non
identifiable). Elle chiffre le coût en jours de marche :

- de l'ordre des villes prises, comparé à tous les ordres possibles des mêmes villes à extrémités fixées (énumération
  exacte ; Held et Karp pour l'ensemble 334–330) ;
- du détour côtier d'Issos à Gaugamèles.

**Données :** réseaux GEO-S1 et GEO-S2 lus dans Neo4j (heures de marche converties en jours d'armée) ; siège de Tyr lu
dans Neo4j ; siège de Gaza tiré d'une observation vérifiée ; huit extraits vérifiés mot pour mot.

**Lecture :** aucune écriture dans la base, calcul à l'affichage (page d'annexe `p21`, tests `tests/test_conquetes.py`).
Le verdict reste conditionnel : le modèle chiffre un prix, pas la valeur d'un choix stratégique.

**Résultats :** `results/alexandre/synthese.json`. Les chiffres du poster et de son dossier en sont tirés par
`src/evaluation/final_numbers.py`.

## Toute la campagne : ordre des villes et chemin optimal (ajout du 23/12/2026)

Demande de l'utilisateur (23/12/2026) : un chemin optimal pour toute la trajectoire, avec l'ordre optimal des villes,
et non plus seulement des optimums par tronçon.

**Pourquoi les tronçons ne suffisaient pas.** Un tronçon valide le modèle là où une source donne la durée. À ordre
des villes fixé, le meilleur chemin de toute la campagne est la suite des meilleurs chemins entre villes consécutives
(principe d'optimalité de Bellman, saison fixée) : découper ne perd rien. La question d'ensemble est l'ordre des villes,
un problème de voyageur de commerce. Les réseaux de lieux attestés ne couvrent pas l'est (rien entre Ecbatane et
l'Hindou Kouch, rien au Pendjab).

**Mise à jour du 25/12/2026.** À la demande de l'utilisateur, Alexandrie (fondation, Arr. III.1) et Siwa (oracle
d'Ammon, épisode E11, Arr. III.3) sont ajoutées après Memphis, dans la phase « Levant et Égypte ». Elles manquaient :
pour 334–330, la liste ne reprenait que les épisodes de la base, qui ne contient pas la fondation d'Alexandrie ; Siwa
(E11) avait été laissée de côté. Toute la chaîne a été recalculée. Les valeurs précédentes sont archivées dans
`results/alexandre/archive/campagne_20261225_avant_alexandrie_siwa/` (synthèse, corridors, export des solutions Neo4j).

**Modèle de déplacement.** Relief continu de toute la zone (22–79° E, 21–44° N), mailles de 2′, avec les règles des
corridors hypothétiques des réseaux (`src/geonet/relief`, importé sans modification) : Tobler sur GMTED2010, mers et
lacs infranchissables, 3 h par entrée dans une maille de grand fleuve, hors route partout (φ_h = 0,8), 7 h par jour.
Une seule différence, déclarée et testée : le tracé des fleuves est fermé (4-connexe). Sans cette fermeture, un pas en
diagonale traversait le fleuve sans payer le gué (aucun gué compté entre Babylone et Suse, Tigre compris).

**Lieux.** 34 étapes (33 lieux, Babylone deux fois) dans l'ordre documenté des premières visites : épisodes datés de
Neo4j, et dix-huit lieux nommés par Arrien (III.1 à VII.8), chaque extrait vérifié mot pour mot dans la traduction
téléchargée (`TravelObservation` CX…). Les retours ne sont pas des lieux nouveaux : après Siwa, le retour à Memphis
puis à Tyr n'est pas compté (ordre des premières visites). Emplacements approximatifs déclarés : Hyphase (point du fleuve), Malles (point
du peuple), Pura (point de région), Patala, Artacoana et Ora (identifications). Hydaspe : Nicée, fondée « où la bataille
eut lieu » (Arr. V.19).

**Problème d'ordre.** Chemin hamiltonien de coût minimal, d'Ilion à Babylone (323), coûts asymétriques :

- ordre libre : 27 villes, batailles et Hyphase retirées ; programme linéaire en nombres entiers exact (PuLP et HiGHS,
  écart d'optimalité nul, coupes de Dantzig, Fulkerson et Johnson) ; contrôle par recherche locale ;
- par phases : bornes imposées (Issos, Gaugamèles, Ecbatane où Darius s'est replié, Hydaspe, Hyphase) ; énumération
  exacte de tous les ordres (au plus 9 villes, 362 880 ordres), d'où le rang de l'ordre suivi.

**Résultats (30 km/j, `results/alexandre/campagne/synthese.json`).**

- Trajectoire documentée : 656,7 jours de marche, 15 539 km.
- Meilleur ordre, bornes imposées : 636,2 jours (+20,4 j pour l'ordre suivi, +3,2 %). L'ordre suivi est le meilleur
  (ou à moins de 0,1 %) dans trois des cinq phases où l'ordre pouvait varier (le Pendjab n'a qu'une ville).
  Haute-Asie (330–326) : rang 28 sur 362 880 ordres, +15,6 j ; le meilleur ordre ne franchit l'Hindou Kouch qu'une
  fois. Levant et Égypte (333–331) : rang 11 sur 120, +4,8 j ; le meilleur ordre (Tyr → Alexandrie → Siwa → Memphis
  → Gaza) ne voit pas d'adversaire : Gaza, qui refuse d'ouvrir ses portes (Arr. II.25) et résiste deux mois
  (Diod. XVII.48), y est une ville comme une autre.
- Ordre libre (borne) : 552,1 jours contre 622,8 pour les mêmes villes dans l'ordre suivi (−70,7 j, −12,8 % de la
  borne). La boucle parcourue dans l'autre sens demande 0,1 jour de plus.

**Contrôles.** Résolution : 1′ contre 2′ sur huit paires (dont Alexandrie → Siwa), écart de 1,8 % au plus. Accord avec l'optimum (a) des réseaux
des tronçons (hors neige) : 16,8 j contre 16 (A2, gué du Tigre compris), 9,0 contre 9 (A3E), 11,8 contre 12 (A4).
Sensibilité des déserts (vitesse × 0,5, déserts de Natural Earth, Pendjab exclu) : durées +7,3 % (Siwa est en plein
désert), même meilleur ordre dans chaque phase ; même rang de l'ordre suivi, sauf au Levant et en Égypte (11 → 8,
écart 4,8 → 1,1 j) ; sans contrainte, écart de 11,5 % au lieu de 12,8 %, avec un autre meilleur ordre libre. Tests : `tests/test_campagne.py`.

**Chaîne.** `tools/build_campagne.py` → Neo4j (`GeoParameters`, `GEO_STEP` et `GeoSegment` du réseau CAMP-RELIEF ;
`GeoScenario` CAMP-334-323 et son ordre documenté `VIA` ; `TravelObservation` CX…) → Cypher → solveur
(`src/graphs/campagne.py`, `src/retro/campagne.py`) → `GeoSolution` CAMP:… → tableau de bord : page « Toute la
campagne » (annexe, ex-« Ordre des conquêtes ») et résumé en tête de « Les choix d'Alexandre ». Inventaire contrôlé par
`tools/neo4j_validate.py` (contrôle `campagne_inventaire`). Verdict conditionnel : le modèle chiffre le prix d'un
ordre, pas la valeur d'un choix stratégique.
