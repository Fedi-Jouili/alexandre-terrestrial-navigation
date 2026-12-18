# Guide Neo4j et Docker

> Projet de recherche opérationnelle « Alexandre le Grand — Le conquérant optimal ? ».
> Ce guide explique comment démarrer, remplir, vérifier, interroger et sauvegarder la base de graphe du projet.
> Tous les chiffres cités ont été obtenus sur la base en service le 2026-12-12 ; ils sont regénérés par
> `tools/neo4j_validate.py` dans `neo4j/validation/`.

## 1. À quoi sert Neo4j dans ce projet

Neo4j est le **registre de provenance** du volet historique. Il relie chaque affirmation du projet à sa source :
auteur antique → œuvre → passage → mention chiffrée → événement ou segment du récit → condition de testabilité.
Il répond à des questions relationnelles (« sur quels passages repose la condition C-seg ? », « quels auteurs
divergent sur une même distance ? ») qu'un tableur exprime mal.

Ce que Neo4j ne fait **pas** :

- il ne calcule aucun itinéraire et ne sert pas à l'optimisation : les modèles PLNE, E1 et E2 portent sur des
  graphes abstraits générés, stockés séparément dans `Data/benchmarks/` ;
- il ne classe aucun lieu réel et n'attribue aucune valeur ou difficulté à une ville ;
- il ne présente aucune relation comme une route antique attestée. Les liens `GEOGRAPHIC_CONNECTION`
  reprennent la relation non datée `connectsWith` du gazetteer Pleiades. Les liens `FOLLOWED_BY` et les segments
  narratifs décrivent l'ordre du récit d'Arrien.

## 2. Architecture Docker

Fichier `compose.yaml` à la racine du projet (projet Compose `ro-alexandre`) :

| Élément | Service `neo4j` | Service `dashboard` |
|---|---|---|
| Image | `neo4j:5.26.35-community`, version fixée (branche 5.26 à support long, Java 21) | `ro-alexandre-dashboard:1.0`, construite par `dashboard/Dockerfile` (Python 3.14.2) |
| Conteneur | `ro-alexandre-neo4j` | `ro-alexandre-dashboard` |
| Ports | `127.0.0.1:7474` (Neo4j Browser), `127.0.0.1:7687` (Bolt) | `127.0.0.1:8501` |
| Données | volumes nommés `ro_alexandre_neo4j_data` (`/data`) et `ro_alexandre_neo4j_logs` (`/logs`) | projet monté **en lecture seule** sur `/app` |
| Authentification | activée ; `NEO4J_AUTH=neo4j/${NEO4J_PASSWORD}` lu dans `.env` | se connecte par `bolt://neo4j:7687` (réseau interne Compose) |
| Santé | `wget --spider http://localhost:7474` toutes les 10 s | `http://localhost:8501/_stcore/health` toutes les 15 s |
| Redémarrage | `unless-stopped` | `unless-stopped`, démarre après que Neo4j est sain |
| Ressources | 2 Gio de mémoire, 2 processeurs ; tas Java 512 Mio–1 Gio, cache de pages 512 Mio | 1 Gio de mémoire ; utilisateur non-root (uid 10001) |

Les ports ne sont ouverts que sur l'interface locale de la machine, donc la base n'est pas accessible depuis le
réseau. L'envoi de statistiques d'usage de Neo4j est désactivé (`NEO4J_dbms_usage__report_enabled=false`).

## 3. Installation et démarrage

Prérequis : Docker Desktop avec WSL 2 (validé sur Docker 29.1.3, Compose v5.0.1, WSL 2.6.3), et l'environnement
Python du projet (`requirements.txt`).

```powershell
copy .env.example .env          # puis remplacer « changez-moi » par un mot de passe long, sans le partager
docker compose up -d            # Neo4j puis le dashboard ; ou « docker compose up -d neo4j » pour la base seule
docker compose ps               # les deux services doivent être « healthy »
.venv\Scripts\python tools\neo4j_import.py     # remplit la base (idempotent, voir §4)
.venv\Scripts\python tools\neo4j_validate.py   # vérifie la base (voir §5)
```

- Neo4j Browser : http://localhost:7474 (utilisateur `neo4j`, mot de passe de `.env`).
- Dashboard : http://localhost:8501.
- Arrêt propre : `docker compose stop`. Les volumes sont conservés ; `docker compose down` supprime les
  conteneurs mais pas les volumes nommés.

Le fichier `.env` n'est jamais versionné (`.gitignore`) ni copié dans une image (`.dockerignore`). Le code lit
les paramètres dans les variables d'environnement, puis dans `.env` (`src/graphs/neo4j_client.py`). Aucun mot de
passe n'est écrit dans le code ni affiché dans les journaux.

## 4. Import des données

`tools/neo4j_import.py` crée les contraintes et index, puis importe dans l'ordre :

1. le graphe historique (`src/graphs/neo4j_kg.py`) : lieux Pleiades, événements, sources, auteurs, périodes,
   observations, connexions ;
2. la provenance de DM2 (`src/graphs/availability.py`) : passages, mentions vérifiées, segments narratifs et
   conditions de testabilité.

Toutes les écritures utilisent `MERGE` et aucune n'efface quoi que ce soit : relancer l'import ne crée aucun
doublon. Ce point est vérifié par `--reimport` (§5) et par le notebook 04, où les comptes avant et après sont
identiques : 9 627 nœuds et 34 016 relations.

Journal de l'import des connexions Pleiades (correction P2-15, `neo4j/validation/import_report.json`) :

| Étape | Nombre |
|---|---|
| Connexions `connectsWith` dans `Data/processed/historical_connections.csv` | 4 468 |
| écartées : une extrémité hors des 9 040 lieux retenus | 1 294 |
| écartées : paire orientée en double | 14 |
| importées (`GEOGRAPHIC_CONNECTION`) | **3 160** |
| observations de lieu à valeur inconnue (altitudes), non importées (P3-04) | 23 |

## 5. Validation

```powershell
.venv\Scripts\python tools\neo4j_validate.py               # contrôles
.venv\Scripts\python tools\neo4j_validate.py --reimport    # + ré-import complet : les comptes doivent être identiques
docker compose restart neo4j
.venv\Scripts\python tools\neo4j_validate.py --persistence # après redémarrage : comptes identiques au dernier rapport
```

Dernier rapport : `neo4j/validation/validation_report.json`, statut **VALIDÉ**, 12 contrôles réussis sur 12.

| Contrôle | Ce qui est vérifié |
|---|---|
| connexion et authentification | une vraie connexion authentifiée (`verify_connectivity`), jamais simulée |
| contraintes d'unicité | 10 contraintes, une par type de nœud identifié (liste au §6.3) |
| index | 12 index selon le dernier rapport, dont ceux des contraintes |
| comparaison avec les fichiers sources | chaque compte de nœuds et de relations est égal au compte recalculé depuis les fichiers de `Data/` |
| provenance des relations documentaires | 0 relation documentaire sans `source_id` (vide ou « inconnue » comptés comme absents) |
| types de relation connus | chaque type est classé « documentaire » ou « d'analyse » (`src/graphs/queries.py`) |
| unicité des identifiants | 0 doublon pour les 10 types |
| orphelins | seuls des lieux de contexte (673) et des conditions dont le statut est une absence (5) sont isolés |
| connexions non présentées comme routes | toutes les `GEOGRAPHIC_CONNECTION` portent « non datée » |
| segments non présentés comme routes | chaque segment narratif porte une note explicite |
| idempotence du ré-import | comptes identiques après ré-import complet (4,1 s au dernier contrôle) |
| requêtes scientifiques | les 16 requêtes s'exécutent ; résultats dans `query_results.json` |

`persistence_report.json` consigne en plus la persistance : après `docker compose restart neo4j`, les comptes
sont identiques.

## 6. Modèle de graphe

### 6.1 Nœuds (9 627)

| Type | Clé unique | Nombre | Contenu | Provenance |
|---|---|---|---|---|
| `Place` | `place_id` | 9 040 | lieu Pleiades de contexte : coordonnées, types, précision, statut temporel | Pleiades |
| `HistoricalPeriod` | `name` | 182 | période Pleiades, ou « Campagnes d'Alexandre (334–323 av. J.-C.) » | Pleiades |
| `VerifiedObservation` | `cand_id` | 150 | mention chiffrée lue une à une : valeur, unité, portée (segment complet, portion de trajet, séjour…) | passage d'Arrien, de Diodore ou de Plutarque |
| `Observation` | `obs_id` | 100 | 8 observations textuelles (dates, durées) ; 92 indicateurs de lieu, dont la nature est explicite (`kind`) : proximité d'un port antique (indicateur indirect, 23), classification Pleiades (23), géographie moderne (indicateur indirect, 46) | texte antique ou base de données |
| `Passage` | `citation` | 80 | passage lu, livre et chapitre (ex. « Arr. Anab. 3.15 ») | œuvre |
| `HistoricalEvent` | `event_id` | 25 | épisode de la campagne, année conventionnelle | registre vérifié dans Arrien |
| `NarrativeSegment` | `segment` | 24 | intervalle entre deux événements consécutifs du récit, avec ce qu'on sait de son coût | ordre d'Arrien |
| `TestabilityCondition` | `code` | 12 | condition d'un test d'optimalité (G, C-seg, C-alt, C-unit, D, P, B, X, K, U, H1, W) et son statut | matrice de disponibilité |
| `Source` | `source_id` | 7 | œuvre ou base de données | — |
| `Author` | `name` | 7 | auteur antique, traducteur ou producteur de données | — |

Les 7 sources : Anabase d'Alexandre (trad. Chinnock, 1884) et ses notes ; Bibliothèque historique XVII (trad.
Welles, 1963) ; Vie d'Alexandre (trad. Perrin, 1919) ; Pleiades ; la géodatabase des ports antiques (de Graauw et
al., 2013) ; Natural Earth 1:10m.

### 6.2 Relations (34 016)

**Documentaires** : elles affirment un fait de source et portent toutes un `source_id`, ce que la requête Q03
contrôle.

| Relation | Sens | Nombre | Signification |
|---|---|---|---|
| `BELONGS_TO_PERIOD` | lieu ou événement → période | 30 161 | classement chronologique Pleiades (30 136 lieux, 25 événements) |
| `GEOGRAPHIC_CONNECTION` | lieu → lieu | 3 160 | `connectsWith` Pleiades, **non daté** : ce n'est pas une route antique |
| `EXTRACTED_FROM` | mention → passage | 150 | d'où la mention est tirée |
| `HAS_OBSERVATION` | lieu ou événement → observation | 100 | 92 depuis un lieu, 8 depuis un événement |
| `MENTIONED_IN` | observation → source | 100 | citation de l'observation |
| `IN_SOURCE` | passage → œuvre | 80 | |
| `DOCUMENTS` | mention → événement ou segment | 54 | 31 vers un événement, 23 vers un segment |
| `DOCUMENTED_BY` | événement → œuvre | 25 | citation livre.chapitre, vérifiée |
| `OCCURRED_AT` | événement → lieu | 24 | méthode de rapprochement et incertitude (nom unique, ou résolution manuelle documentée d'homonymes) |
| `FOLLOWED_BY` | événement → événement | 23 | ordre du récit, avec la distance à vol d'oiseau ; ce n'est pas un itinéraire |
| `WRITTEN_BY` | œuvre → auteur | 7 | |

**D'analyse** : elles traduisent notre lecture vérifiée, pas un fait de source.

| Relation | Sens | Nombre | Signification |
|---|---|---|---|
| `INFORMS` | mention → condition de testabilité | 47 | la mention renseigne (partiellement) la condition |
| `DUPLICATE_OF` | mention → mention | 34 | même information répétée dans le texte |
| `FROM_EVENT`, `TO_EVENT` | segment → événement | 24 + 24 | bornes du segment narratif |
| `DIVERGES_FROM` | mention → mention | 1 | Gaugamèles–Arbèles : 600 ou 500 stades |
| `AGREES_WITH` | observation → observation | 1 | siège de Tyr : 7 mois (Plutarque et Diodore ; Arrien muet) |
| `NOT_COMPARABLE_WITH` | mention → mention | 1 | deux traversées différentes du Caucase, à ne pas confondre |

### 6.3 Contraintes et index

10 contraintes d'unicité (`neo4j/schema/constraints.cypher`) : `place_id`, `event_id`, `source_id`,
`author_name`, `period_name`, `obs_id`, `verified_obs` (`cand_id`), `passage_cit` (`citation`), `cond_code`
(`code`), `segment_id` (`segment`). Deux index secondaires s'y ajoutent : `place_title` (titre d'un lieu) et
`event_year` (année d'un événement).

### 6.4 Incertitude et absence

- L'incertitude de localisation est portée par `OCCURRED_AT` (méthode, incertitude) ; un événement non localisé
  n'a pas de relation `OCCURRED_AT` (Q05).
- Une valeur inconnue ne crée aucune observation : elle n'est jamais convertie en zéro (P3-04).
- Une absence documentée reste visible : 5 conditions de testabilité n'ont aucune mention (G, C-alt, B, K, W).
  Leur isolement **est** le résultat (Q11, Q14).

## 7. Requêtes scientifiques (Q01–Q16)

Le catalogue est `src/graphs/queries.py`, exporté dans `neo4j/queries/queries.cypher`. L'ancienne version est
archivée dans `neo4j/queries/archive/queries_v1.cypher`. Chaque requête est paramétrée : les valeurs ne sont
jamais concaténées au texte Cypher. Les résultats ci-dessous viennent de la base en service
(`neo4j/validation/query_results.json`).

| Id | Question | Résultat réel | Lecture | Limite |
|---|---|---|---|---|
| Q01 | Combien de nœuds de chaque type ? | 10 types, de 9 040 lieux à 7 auteurs | inventaire de contrôle | compte, pas qualité |
| Q02 | Combien de relations de chaque type ? | 18 types, 34 016 relations | inventaire de contrôle | idem |
| Q03 | Chaque relation documentaire cite-t-elle sa source ? | 11 types documentaires, **0 relation sans source** (avant correction : 23 relations « inconnue », P1-07) | provenance complète | vérifie la présence d'une source, pas l'exactitude de la citation |
| Q04 | Quels événements, quand, où, selon quel passage ? | 25 événements datés, 24 localisés, citation d'Arrien pour chacun | chronologie documentée | années conventionnelles |
| Q05 | Quels événements sont non localisés ou localisés avec incertitude ? | 10 événements (9 résolutions manuelles d'homonymes, 1 non localisé) | remplace l'ancienne Q6, qui ne pouvait pas échouer | l'incertitude est qualitative |
| Q06 | Quelles observations chiffrées viennent de quel auteur ? | 8 observations textuelles : 5 d'Arrien (dates de batailles, de la prise de Tyr, durée du règne, âge au décès), 2 de Diodore et 1 de Plutarque (durées de sièges), passages vérifiés | traçabilité auteur → valeur | 8 seulement : le reste est dans les mentions vérifiées |
| Q07 | Que contiennent les mentions, par auteur et par portée ? | 20 lignes : chez Arrien, 34 doublons, 33 hors sujet, 20 dimensions locales, 13 portions de trajet… | le repérage automatique surestime l'information utile | lecture en traduction |
| Q08 | Que disent Diodore et Plutarque par rapport à Arrien ? | 13 mentions : 7 mois pour le siège de Tyr (concordance), étapes de Diodore XVII.110 absentes d'Arrien… | apport des autres auteurs | seules les mentions chiffrées sont relevées |
| Q09 | Où les sources se contredisent-elles ou concordent-elles ? | 3 relations : divergence Gaugamèles–Arbèles (600 ou 500 stades), concordance sur Tyr, fausse divergence écartée (Caucase) | les contradictions sont rares **et** localisées | seules les paires vérifiées sont reliées |
| Q10 | Quels segments du récit n'ont aucun coût documenté ? | 24 segments listés : coût complet pour 1, portions pour 8, rien pour 15 | c'est la condition C-seg | une portion n'est pas un coût de segment |
| Q11 | Quel est le statut de chaque condition, et combien de mentions l'informent ? | 12 conditions, 0 disponible ; C-seg 14 mentions, C-unit 8, D 6 ; G, C-alt, B, K, W : 0 | réponse à Q4 | le statut est une lecture argumentée |
| Q12 | Sur quels passages repose une condition ? (`$code`, défaut C-seg) | 14 chaînes auteur → œuvre → passage → mention → condition, toutes chez Arrien (livres 3, 4 et 6) | provenance de bout en bout ; requête typiquement « graphe » (P2-16) | ne couvre que les mentions classées |
| Q13 | Plus court chemin de provenance d'un auteur à une condition (`$auteur`, `$code`) | Arrien → Anabase → Bataille du Granique → K0002 → D (longueur 4) | relie un auteur à une condition sans jointure écrite à la main | un plus court chemin n'est pas « le » fondement de la condition |
| Q14 | Quels nœuds sont isolés ? | 673 lieux de contexte, 5 conditions sans mention | isolement attendu et justifié | — |
| Q15 | Un identifiant apparaît-il deux fois ? | 0 doublon pour les 10 types | les contraintes le garantissent ; la requête le vérifie | — |
| Q16 | Quels lieux Pleiades sont reliés au lieu d'un événement ? (`$event_id`, défaut E04) | 18 lieux reliés à Milet, tous « non datés » | voisinage documentaire, pas un réseau de routes | `connectsWith` peut être d'époque romaine |

## 8. Accès Python

```python
from src.graphs.neo4j_client import connect
from src.graphs import queries as Q

with connect() as g:                       # lève Neo4jUnavailable avec un message clair si la base ne répond pas
    print(g.status())                      # version, édition, nombre de nœuds et de relations
    df = Q.run(g, "Q12", code="C-seg")     # requête du catalogue, paramétrée
    sub = g.subgraph("HistoricalEvent", "event_id", "E01", depth=1, limit=50)  # voisinage borné
```

`subgraph` n'accepte que des couples type/clé d'une liste fermée, une profondeur de 1 ou 2 et un nombre de
chemins borné : la base entière n'est jamais transférée. Le dashboard (page « Graphe Neo4j ») utilise ce module.
Si la base ne répond pas, il l'affiche en erreur et ne montre que les résultats de la dernière validation, datés.

## 9. Sauvegarde et restauration

```powershell
.venv\Scripts\python tools\neo4j_backup.py              # dump officiel : neo4j/backups/dump_<date>/neo4j.dump
.venv\Scripts\python tools\neo4j_backup.py --verifier   # + restauration dans une instance temporaire isolée
```

En édition Community, `neo4j-admin database dump` exige un serveur arrêté. L'outil arrête donc le service, écrit
le dump avec la même image, puis redémarre le service ; l'interruption dure environ une minute.

L'option `--verifier` recharge ensuite le dump dans un volume temporaire et démarre une instance sans port publié,
avec un mot de passe aléatoire jamais écrit. Elle compare les comptes à la base en service, puis supprime le
conteneur et le volume temporaires.

Dernier test (`neo4j/validation/restore_test.json`) : dump de 3,5 Mo ; la restauration donne 9 627 nœuds et
34 016 relations, **identiques** à la base en service.

Pour restaurer la base principale à partir d'un dump, le serveur doit être arrêté :

```powershell
docker compose stop neo4j
docker run --rm -v ro_alexandre_neo4j_data:/data -v "%cd%\neo4j\backups\dump_<date>:/backups:ro" neo4j:5.26.35-community neo4j-admin database load neo4j --from-path=/backups --overwrite-destination=true
docker compose start neo4j
```

Les sauvegardes (`neo4j/backups/`) ne sont pas versionnées.

## 10. Ancienne installation (v1)

L'ancien conteneur `ro-neo4j` (image `neo4j:5-community`, arrêté, ports publiés sur toutes les interfaces quand
il tournait, sans redémarrage automatique) et son volume `ro_neo4j_data` sont **conservés, intacts**.

Le contenu du volume a été sauvegardé avant toute autre opération : `neo4j/backups/ro_neo4j_data_20261212T124503.tgz`
(13 Mo compressés, 528 Mo de données), avec son empreinte SHA-256. Le dossier `neo4j/data/` est un résidu d'un
montage plus ancien, signalé (P3-02) et non supprimé.

Leur suppression éventuelle est une décision du propriétaire du projet. Une fois la sauvegarde jugée suffisante :

```powershell
docker rm ro-neo4j
docker volume rm ro_neo4j_data
```

## 11. Dépannage

| Symptôme | Cause probable | Action |
|---|---|---|
| `docker compose up` échoue : « Définir NEO4J_PASSWORD dans .env » | `.env` absent ou incomplet | copier `.env.example` en `.env` et définir le mot de passe |
| Docker Desktop ne démarre pas ; `wsl -l -v` ne répond pas | WSL bloqué (incident du 2026-12-11 : délai d'import de la distribution) | redémarrer Windows, puis Docker Desktop ; ne pas réinitialiser Docker, ce qui effacerait les volumes |
| Le dashboard affiche « Neo4j indisponible » | service arrêté, en cours de démarrage ou mot de passe différent | `docker compose ps` ; le dashboard réessaie seul toutes les 20 s |
| Port 7474, 7687 ou 8501 déjà utilisé | autre instance (par exemple l'ancien `ro-neo4j` relancé, ou un `streamlit run` local) | arrêter l'autre instance |
| Échec d'authentification après un changement de `.env` | le mot de passe Neo4j est fixé à la création du volume | remettre l'ancien mot de passe, ou le changer dans Neo4j Browser (`ALTER CURRENT USER SET PASSWORD`) |

> **Mise à jour du 2026-12-13 (révision de la matrice de testabilité).** La page *Testabilité historique* présente désormais la matrice v2 (`Data/processed/availability_matrix_v2.csv`), avec filtres, couvertures et preuves. La base Neo4j contient en plus les décisions documentées, les divisions de l'armée, les traditions, les composantes des conditions et leurs lacunes. Nouvelles requêtes : Q17 à Q23. Détails : `suivi/Audit/15_Revision_Matrice_Testabilite.md`.


## 12. Extension v3 (2026-12-13 → 2026-12-16)

- **Import** (`src/graphs/logistics_kg.py`, appelé par `tools/neo4j_import.py`). Tout se fait par MERGE, sans
  effacement. Seules les relations SUBJECT_TO dérivées du climat sont resynchronisées après le correctif N-19.
- **Nœuds ajoutés** : Army 1, Resource 4, Leg 14, Route 5, WeatherZone 43, Constraint 7, Parameter 22,
  ResistanceCriterion 60. S'y ajoutent des Source, Passage, VerifiedObservation et Place.
- **Relations du sujet** :
  - DEPARTS_FROM 14 ;
  - ARRIVES_AT 14 ;
  - CROSSES 34 ;
  - SUBJECT_TO 44 ;
  - APPLIES_TO 7.
- **Autres relations** :
  - HAS_RESOURCE 34 ;
  - HAS_LEG 14 ;
  - FOR_ARMY 5 ;
  - LOCATED_AT 36 ;
  - FROM_SOURCE 22 ;
  - MEASURES 61 (58 depuis VerifiedObservation, 3 depuis Observation) ;
  - ASSESSES 60.
- **Route** = itinéraire DÉCRIT par les sources (étapes attestées, tracé inconnu). Aucun itinéraire optimisé n'est
  enregistré.
- **Requêtes Q24–Q30** :
  - contraintes sur une route ;
  - arcs par mois ;
  - zones sensibles ;
  - provenance d'un critère de résistance ;
  - entrées du solveur ;
  - effectifs ;
  - classement de résistance.
- **Comptes au 2026-12-16, avant l'import des réseaux expérimentaux** : 10 273 nœuds, 35 571 relations (état final :
  § 13).
  - `tools/neo4j_validate.py --reimport` : 14/14 (15 contrôles depuis l'ajout du contrôle de séparation).
  - `--persistence` : OK après redémarrage.
- **Sauvegardes** : `dump_20261213T155154` (avant l'import logistique), `dump_20261213T160919`,
  `dump_20261216T113124` et `dump_20261216T114436` (finale).
- **Schéma réel** (motifs et comptes lus dans la base) : `results/v3/historical/neo4j_schema_patterns.csv` et
  `results/v3/figures/v3_neo4j_schema.png`.

## 13. Réseaux expérimentaux et couplage avec les solveurs (finalisation du 2026-12-16)

**Espace expérimental séparé.** Les réseaux abstraits ont leurs propres étiquettes. Aucune relation ne relie un nœud
expérimental à un nœud historique : le contrôle `separation_historique_experimental` de `tools/neo4j_validate.py` le
vérifie.

| Étiquette | Identifiant unique | Rôle (sujet) |
|---|---|---|
| Network | `net_id` | réseau (version incrémentée à chaque modification expérimentale) |
| NetVehicle | `uid` = `net_id:VEH` | Ship : vitesse, autonomies, besoins |
| NetNode | `uid` = `net_id:node_id` | Port : eau, vivres, zone, coordonnées abstraites |
| NetLeg | `uid` = `net_id:leg_id` | Leg : distance, altitude |
| NetZone | `uid` = `net_id:zone_id` | WeatherZone : profil de température synthétique |
| NetConstraint | `uid` = `net_id:c_id` | Regulation : neige, fermeture, chaleur, autonomies (provenance : `source`) |
| NetRoute | `uid` | Route : itinéraire **calculé** et réécrit par le tableau de bord |

**Relations.**
- Relations du sujet : (NetLeg)-[:DEPARTS_FROM]->(NetNode), (NetLeg)-[:ARRIVES_AT]->(NetNode),
  (NetLeg)-[:CROSSES {ordre}]->(NetZone), (NetLeg)-[:SUBJECT_TO {mois}]->(NetConstraint),
  (NetConstraint)-[:APPLIES_TO]->(NetVehicle).
- Appartenance : (x)-[:IN_NETWORK]->(Network).
- Routes calculées : (NetRoute)-[:HAS_LEG {ordre}]->(NetLeg).

**Import.**
- Source : `src/logistics/networks.py`, à partir des fichiers `Data/experimental/networks/*.json` (manifeste avec
  SHA-256).
- `MERGE` sur les identifiants : une seconde importation ne crée aucun doublon.
- Ce qui ne figure plus dans la définition d'un réseau est retiré, pour les données générées seulement.

**Requêtes.**
- Q31 à Q35 : réseaux, arcs, contraintes, véhicule, routes calculées.
- L'extraction du solveur, `networks.lire_neo4j`, exécute 5 requêtes et passe à `vers_modele`, qui refuse les
  données invalides.

**Contrôles.** La validation compte 15 contrôles. Les comptes attendus sont recalculés depuis les fichiers par
`networks.attendus()`. Les comptes de la base se lisent dans `neo4j/validation/validation_report.json`.

**État final vérifié (2026-12-16, fin de la finalisation).**
- Comptes : **10 974 nœuds et 38 299 relations**, dont 701 nœuds expérimentaux (`Network`, `Net*`).
- `tools/neo4j_validate.py --reimport` : **15/15** (`neo4j/validation/validation_report.json`).
- Redémarrage du conteneur puis `--persistence` : **15/15**, comptes identiques (`neo4j/validation/persistence_report.json`).
- Sauvegarde finale : `neo4j/backups/dump_20261216T163648/neo4j.dump` (4,0 Mo, empreinte SHA-256 à côté du fichier).
- Journaux : `results/final/evidence/neo4j_validate_reimport.log`, `neo4j_validate_persistence.log`, `neo4j_backup_final.log`.
