# Preuves des corrections (17 décembre 2026)

| Fichier | Contenu |
|---|---|
| `sources_avant_corrections/` | Copie des sources avant toute modification (tableau de bord, src, tests, compose.yaml, README, configuration), avec leurs empreintes SHA-256 : sert de référence aux différences, RO n'étant pas suivi par git |
| `fichiers_modifies.txt` | Liste exacte des fichiers créés et modifiés (comparaison avec l'archive) |
| `journal_corrections.md` | Journal de travail (plan, invariants des tests, avancement) |
| `pytest_complet_1.log` | Suite intermédiaire : 297 réussis, 3 échecs (page Atlas), corrigés |
| `pytest_final_corrections.log` | Suite finale : 300 réussis, 0 échec, 0 ignoré |
| `validation_cartographie.json` | Navigateur, Cartographie : largeurs, clics, contraintes, désactivation, PLNE |
| `validation_clics_carte.md`, `.json` | D-08 : cause, correctif, clics successifs, fiabilité du premier clic |
| `validation_pages.json` | Navigateur : menu, barre latérale, Aide à la décision (incompatible, ressources, A contre B, PLNE), Fiche |
| `validation_neo4j_indisponible.json` | Navigateur, Neo4j injoignable : 7 pages, messages et instantané |
| `docker_inspect_dashboard_avant.json`, `_apres.json` | Configuration du conteneur avant recréation (archive) et après (port 8502, RO_INSTANCE). Le mot de passe de Neo4j y est masqué (18/12) |
| `pytest_avant_regeneration.log` | 18/12 : suite complète avant la régénération du rapport et du poster (300 réussis) ; devenue `results/final/evidence/pytest_final.log` |
| `pytest_controle_regeneration.log` | 18/12 : passage de contrôle après les deux constructions (300 réussis) ; copié en `results/final/evidence/pytest_controle.log` |
| `neo4j_etat_final.jsonl` | État de la base après la suite finale (10 974 / 38 299, aucune fermeture ni NetRoute résiduelle) |
| `scripts_validation/` | Scripts de validation (pilote Edge par DevTools, scénarios, génération du registre) : hors du tableau de bord |

**Captures** (`../screenshots/`), toutes prises sur l'application corrigée :

| Préfixe | Contenu |
|---|---|
| `c18_*` | Cartographie |
| `p00`–`p17` | Menu et pages |
| `h_*` | Neo4j indisponible |
| `d12_*` | Instance Docker |
