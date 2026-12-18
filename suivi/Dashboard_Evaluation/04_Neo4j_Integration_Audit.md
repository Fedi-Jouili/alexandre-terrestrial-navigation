# 4. Neo4j et couplage fonctionnel

## 4.1 Connexion réelle

- Neo4j 5.26.35 Community, dans le conteneur `ro-alexandre-neo4j` (sain), sur `127.0.0.1:7687`.
- Comptes **en direct** : 10 974 nœuds, 38 299 relations. Ils sont identiques dans la barre latérale du dashboard, sur
  la page Graphe Neo4j et dans ma requête indépendante (`evidence/neo4j_etat_initial.json`).
- Les identifiants sont lus dans `.env` (non versionné) ; aucun mot de passe n'apparaît dans l'interface.

## 4.2 La chaîne Neo4j → Cypher → Python → solveurs → dashboard, vérifiée

Le tableau « Étapes réellement exécutées » de la page Aide à la décision a été relu à chaque scénario
(`evidence/interactions_p16_decision.json`). Exemple sur NET-SAISON :

| Étape affichée | Détail affiché | Vérification indépendante |
|---|---|---|
| 1. Connexion Neo4j | 19 réseaux (requête Q31), 5,4 à 9,5 ms | 19 nœuds `Network` dans la base |
| 2. Requête Cypher | 5 requêtes ; version du réseau : 1 ; 19,7 à 28,7 ms | Texte des 5 requêtes dans la section repliable ; mêmes données par mes propres requêtes |
| 3. Données extraites | 4 nœuds, 4 arcs, 2 zones, 4 contraintes `SUBJECT_TO` | Identique dans la base |
| 4. Paramètres transmis | `{'mois': 1, 's': 0.5, 'attente': True, 'epsilon': inf}` | Cohérent avec les widgets (affichage brut, D-29) |
| 5. Résolution | étiquetage, de 0 à 1 ms | Résultats identiques à ceux de mon solveur (03, §3.5) |
| 6–7. Résultats et comparaison | faisable / faisable ; 1 élément d'explication | — |

**Verdict** : la chaîne est **réelle et non simulée**. Les données des modèles de décision sont relues dans Neo4j à
chaque affichage ; seuls les calculs sont mis en cache, indexés par le contenu extrait. Une modification dans la base
est donc vue immédiatement, ce qui a été vérifié au §4.5.

## 4.3 Ce qui vient de Neo4j et ce qui vient de fichiers préchargés

| Page | Données en direct depuis Neo4j | Données préchargées (fichiers de résultats figés) |
|---|---|---|
| Aide à la décision | Réseau, véhicule, zones, arcs, contraintes | — |
| Cartographie | Épisodes, segments, itinéraires, zones climatiques, observations (5 requêtes) ; réseaux expérimentaux | Couches géographiques (GeoJSON) ; instantané en repli |
| Graphe Neo4j | Schéma, comptes, explorateur, 35 requêtes | Rapport de validation |
| Valeur ajoutée du couplage | Boutons de modification (mode Exploration) | Résultats A/B/C, banc d'essai, exemples manuels |
| Accueil | Comptes de nœuds et relations | Tous les autres indicateurs |
| E1, E2, Incertitude, Testabilité, Données, Atlas, Épisodes, Fiche, Logistique | — | Oui |

**Conclusion** : Neo4j **alimente effectivement les modèles de décision**, sur les deux pages qui comptent pour le
sujet. Le reste du dashboard affiche des résultats figés. C'est légitime pour des expériences à protocole gelé, mais
cela explique pourquoi la valeur de Neo4j n'apparaît pas au premier coup d'œil.

## 4.4 Transmission des contraintes

| Contrainte dans Neo4j | Transmise au modèle ? | Constat |
|---|---|---|
| `fermeture` (SUBJECT_TO, liste de mois) | Oui : l'arc est interdit au départ pendant ces mois | Vérifié : NET-SAISON, NET-INCOMPATIBLE, NET-DYN |
| `neige` (SUBJECT_TO, liste de mois) | Oui : vitesse × s | Vérifié : NET-SAISON en mars, 8 j au lieu de 4 |
| `chaleur` | **Non** (seulement à travers la température de la zone, dans la consommation d'eau) | D-26 |
| `autonomie_eau`, `autonomie_vivres` | **Non comme contraintes** : les valeurs viennent des propriétés du `NetVehicle` | D-26 |
| Activation et désactivation dans la Cartographie | En mémoire, sans écriture | **Défaut D-02** : au changement de réseau, toutes les contraintes du nouveau réseau sont désactivées sans avertissement |

## 4.5 Modification contrôlée sur le réseau isolé NET-DYN

La modification a été faite **par l'interface**, puis vérifiée dans la base et à l'écran
(`evidence/neo4j_modification_controlee.jsonl`, `interactions_modification_netdyn.json`).

| Moment | État dans Neo4j (requête indépendante) | Affiché par le dashboard |
|---|---|---|
| Avant | version 77 ; aucune fermeture ; 10 974 nœuds, 38 299 relations | Aide à la décision, NET-DYN : jour 6, 0 j sans eau, d1 → d2 |
| Clic « Ajouter la fermeture de d1 dans Neo4j » (Couplage, Exploration) | version 78 ; `K-DYN-FERMETURE` sur d1, 12 mois, source « modification : expérience de mise à jour dynamique » ; +1 nœud, +3 relations | Message « version du réseau : 78 » |
| Après, Aide à la décision | — | jour 10, 2 j sans eau, d3 → d4 (scénarios 1 et 2) |
| Après, Cartographie | — | « Une fermeture K-DYN-FERMETURE est enregistrée dans Neo4j : référence jour 6 par d1 → d2 ; état actuel jour 10 par d3 → d4 » |
| Clic « Restaurer NET-DYN » | version 79 ; aucune fermeture | Message « Restauré ; version : 79 » ; Aide à la décision : jour 6 par d1 → d2 |

La valeur attendue a été recalculée de façon indépendante : (6 ; 0) avant, (10 ; 2) avec la fermeture
(`verification_independante_trajectoires.json`).

**Enregistrement d'une route calculée** (concept « Route » du sujet) :
- le bouton « Enregistrer l'itinéraire du scénario 1 comme NetRoute » a créé `NET-DYN:DASH:20261217T153618` ;
- la requête Q35 de la page Neo4j l'affiche ;
- cette NetRoute de test a ensuite été supprimée (relations HAS_LEG ×2 et IN_NETWORK), et la base est revenue à
  10 974 nœuds et 38 299 relations.

**État final** : identique à l'état initial, sauf le compteur de version de NET-DYN. Il vaut 79 après mon test, puis 85
après la suite de tests, qui modifie et restaure elle aussi NET-DYN. La restauration remet les contraintes, pas le
compteur (D-34).

## 4.6 Séparation des entités historiques et expérimentales

| Contrôle | Résultat |
|---|---|
| Relations entre un nœud `Net*` ou `Network` et un nœud historique | **0** (`melange_hist_exp` dans `neo4j_etat_initial.json`) |
| Requêtes historiques de la Cartographie (`Q_HIST`) | aucune étiquette `Net*` (test du projet, relu dans le code) |
| Libellés à l'écran | « Données historiques » (vert) contre « Démonstration mathématique (graphe fictif) » (or) ; « aucun lieu réel n'est classé, aucun itinéraire n'est optimisé sur une géographie réelle » |
| Projection de solutions sur des lieux réels | Aucune constatée |

La séparation est **exemplaire** dans la base comme dans l'interface.

## 4.7 Gestion des erreurs de connexion

Une instance a été lancée avec `NEO4J_URI=bolt://127.0.0.1:7699` (aucun serveur), sans toucher à la base réelle
(`evidence/neo4j_indisponible.json`, captures `t_offline_*.png`) :

| Page | Comportement |
|---|---|
| Barre latérale | « Neo4j indisponible (… ServiceUnavailable). Les pages utilisent l'export vérifié, daté. » |
| Graphe Neo4j | Message d'erreur et commande de démarrage ; export du 2026-12-16 ; explorateur désactivé et expliqué |
| Aide à la décision | « le couplage ne peut pas être démontré » ; mode fichiers proposé par un interrupteur explicite, désactivé par défaut |
| Cartographie | Instantané daté des mêmes requêtes ; réseaux lus dans les fichiers, avec l'avertissement « ne démontre pas le couplage » |
| Valeur ajoutée du couplage | Résultats figés affichés normalement |

Aucune exception. **Gestion exemplaire.**

## 4.8 Le schéma du sujet dans la base

| Concept du sujet | Dans la base (historique) | Dans la base (expérimental) | Montré dans le dashboard ? |
|---|---|---|---|
| Ship | `Army` | `NetVehicle` (19) | Badge « Ship → Army » sur la Fiche ; correspondance non expliquée |
| Port | `Place` | `NetNode` (199) | Non |
| Regulation | `Constraint` (7, APPLIES_TO → Army) | `NetConstraint` (73) | Non |
| WeatherZone | `WeatherZone` (43) | `NetZone` (46) | Partiellement (titre de la page Logistique) |
| Route | `Route` (5) | `NetRoute` (0 ; créée à la demande) | Non |
| Leg | `Leg` (14) | `NetLeg` (345) | Non |
| DEPARTS_FROM / ARRIVES_AT | Leg → Place (14 / 14) | NetLeg → NetNode (345 / 345) | Dans le texte Cypher (section repliable) |
| CROSSES | Leg → WeatherZone (34) | NetLeg → NetZone (345) | Idem |
| SUBJECT_TO | Leg → Constraint (44) | NetLeg → NetConstraint (938) | Tableau des contraintes (Aide à la décision) |
| APPLIES_TO | Constraint → Army (7) | NetConstraint → NetVehicle (73) | Idem |

Le schéma demandé est **présent et respecté**, mais la page Graphe Neo4j montre un schéma illisible centré sur la
provenance documentaire (D-09). Un professeur qui cherche « Ship, Port, Regulation » ne les trouve pas à l'écran.

## 4.9 Expérience comparative A/B/C, telle que le dashboard la présente

| Configuration | Ce que reçoit le solveur | Source |
|---|---|---|
| A | Topologie, distances, véhicule, ressources, **sans** contraintes saisonnières | Fichiers JSON |
| B | Toutes les informations | Fichiers JSON |
| C | Toutes les informations | Neo4j (Cypher) |

Chiffres affichés et revérifiés dans `results/final/summary.json` et `abc.csv` :
- 76/76 solutions identiques entre B et C ;
- 11 plans irréalisables sur 72 plans A annoncés faisables (4 sur NET-INCOMPATIBLE, fermé toute l'année ; 7 en
  janvier) ;
- 14 arcs fermés empruntés ; retard maximal de 14 jours ;
- extraction médiane 231 ms par Cypher contre 1 ms par fichier ;
- contrôle PLNE : 58 accords sur 58 cas conclus, 18 cas non conclus en 120 s.

**La page Couplage distingue correctement** :
- l'**effet de l'information** (A contre B) ;
- l'**effet du support** (B contre C : même optimum, extraction plus lente).

Sa lecture l'écrit en toutes lettres : « Neo4j n'est pas un solveur ». C'est la page la plus honnête et la plus solide
scientifiquement.

**Limite de l'argument** : la valeur ajoutée propre à Neo4j n'est pas mesurée par A/B/C, qui montre l'intérêt de
l'information. Elle repose sur trois arguments qualitatifs :
- des contraintes typées et reliées aux arcs et au véhicule ;
- une provenance interrogeable ;
- une mise à jour sans modifier le code.

Seul le troisième est démontré en direct, sur un seul réseau. L'accueil et les conclusions n'en disent rien (D-01).

## 4.10 Verdict sur la valeur ajoutée de Neo4j

- **Démontré** : couplage réel, données des modèles lues en direct, mise à jour dynamique de bout en bout, séparation
  des espaces, provenance des données historiques interrogeable, repli robuste.
- **Insuffisamment démontré** :
  - l'intérêt **décisionnel** du graphe par rapport à des fichiers bien structurés (B = C) ;
  - la richesse sémantique : seules 2 contraintes typées sur 5 agissent sur le modèle ;
  - la visibilité du schéma du sujet.
- **Recommandations** :
  1. Sur la page Graphe Neo4j, afficher la correspondance des concepts et deux schémas propres.
  2. Ajouter une requête « métier » qui justifie le graphe, par exemple « arcs soumis à une contrainte active le mois m
     pour ce véhicule, avec la source de la contrainte ».
  3. Montrer en soutenance une modification faite **dans Neo4j Browser** (et pas seulement par un bouton du dashboard),
     suivie du recalcul.
