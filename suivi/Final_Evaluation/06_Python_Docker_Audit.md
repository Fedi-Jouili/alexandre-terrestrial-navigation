# 06 — Audit Python et Docker

## Code Python
| Point | Constat | Gravité |
|---|---|---|
| Architecture | Modules séparés : `src/preprocessing`, `optimization`, `graphs`, `decision`, `logistics`, `evaluation`. Scripts dans `tools/` ; tableau de bord dans `dashboard/` (pages, services, composants). Lisible et cohérent | — |
| Documentation | Docstrings en français, détaillées ; chaque module renvoie au protocole | — |
| Dépendances | `ortools` (importé dans `src/logistics/model.py`) et `pypdf` (`tools/verified_army_resources.py`) **absents de `requirements.txt`**. Une installation neuve ferait échouer `tests/test_logistics.py` et la démonstration. Régression de P1-01 | **P1** |
| Chemins | Aucun chemin absolu dans `src/`, `tools/`, `dashboard/` et `tests/` (E10) ; racine détectée par `Path(__file__)` | — |
| Secrets | Mot de passe uniquement dans `.env` (ignoré par Git) ; `.env.example` sans secret ; ports sur 127.0.0.1 | — |
| Exceptions | `except Exception` dans le dashboard pour signaler Neo4j indisponible : volontaire et testé. `force_brute` exponentielle : réservée aux tests | P3 |
| Valeurs codées en dur | Préréglages prudent, milieu et favorable ; grille de 216 scénarios ; mois « historiques » (`HISTORIQUE`). Tous documentés, mais certains sont des choix d'auteur (milieu = 1,35 ; 0,75 ; 0,7) | P3 |
| Code dupliqué | Les fabriques d'arcs et de réseaux abstraits sont dupliquées entre `tests/test_logistics.py` et `src/logistics/demos.py` ; `_jours` de `validation.py` réimplémente `duree_arc` | P3 |
| Fonctions orphelines | `tools/archive/run_logistics_cas_historiques_NON_EXECUTE.py` est conservé et étiqueté. `lm.option_de` et l'analyse sont utilisées. `force_brute` ne sert qu'aux tests | P3 |
| Performances | Étiquetage < 1 ms ; PLNE de quelques ms à 2 s sur petites instances. `_espace_temps` balaie les nœuds à chaque date en O(H·\|V\|) ; acceptable ici | P3 |
| Notebooks et modules | 14 notebooks (v1/v2), générés par scripts, sans erreur pour le 14. **Aucun notebook ne couvre la v3** (logistique, démonstrations) : le flux « un notebook par étape » est rompu | P2 |
| Git | Aucun commit (dépôt englobant partagé) : pas d'historique vérifiable | P2 (déjà connu) |

## Docker
| Point | Constat |
|---|---|
| Compose | 2 services ; images épinglées `neo4j:5.26.35-community` et `ro-alexandre-dashboard:1.1` (Python 3.14.2-slim, dépendances épinglées) |
| Santé | Contrôles de santé définis et **sains** au moment de l'audit (E13) |
| Volumes | Volume nommé `ro_alexandre_neo4j_data` ; projet monté **en lecture seule** dans le dashboard |
| Communication | Le dashboard joint `bolt://neo4j:7687` sur le réseau Compose (vérifié par l'état affiché dans la barre latérale) |
| Identifiants | Variables `NEO4J_*` lues dans `.env` ; Compose refuse de démarrer sans `NEO4J_PASSWORD` |
| Sauvegardes | `tools/neo4j_backup.py` (`neo4j-admin dump`, SHA-256) ; 4 vidages les 13 et 16 décembre ; test de restauration documenté (`restore_test.json`, 2026-12-12) |
| Reproductibilité | `README.md` décrit `docker compose up -d` puis `tools/neo4j_import.py`. Il est **obsolète** : il annonce « 131 tests », ne mentionne ni `tools/run_v3_results.py` ni l'ordre de reconstruction de la v3, et pas de note OR-Tools |

**Une autre personne peut-elle démarrer le projet ?** Oui pour Neo4j et le tableau de bord, si Docker est présent
(l'image contient ortools). Seulement **partiellement** pour l'environnement Python local : il manque `ortools` et
`pypdf`, et le README est à mettre à jour. Aucune installation dans un environnement neuf n'a été tentée pendant
cet audit.
