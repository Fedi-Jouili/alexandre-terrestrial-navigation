# Preuves de l'audit final (2026-12-16)

Toutes les commandes ont été exécutées depuis `RO/`, avec le Python du projet (`.venv`, 3.14.2), Docker Desktop
démarré. Aucune commande n'a écrit dans les fichiers scientifiques du projet. Le réimport Neo4j de E03 passe
par MERGE et ne change rien : c'est le test d'idempotence lui-même.

| Fichier | Contenu | Commande |
|---|---|---|
| E01_pytest_full.log | suite complète, 183 réussis, durées | `python -m pytest tests dashboard/tests -q -rA --durations=15` |
| E02_neo4j_readonly_checks.txt | comptes, types, contraintes, relations du sujet, Route, orphelins, Q24 | requêtes Cypher en lecture |
| E03_neo4j_idempotence_persistence.txt | réimport complet (comptes identiques), redémarrage, comptes identiques | fonctions d'import et `docker compose restart neo4j` |
| E04_independent_verification.py / .json | RCSPP exhaustif indépendant (150), PL et grand M indépendants (120), test de mutation, contrôles des solutions supportées. Le contrôle de la Proposition 1 de ce fichier est **erroné** (sommets tronqués) : voir E05 | `python suivi/Final_Evaluation/evidence/E04_independent_verification.py` |
| E05_prop1_full_corners.txt | Proposition 1 contre les 4 096 sommets : 0 incohérence | script en ligne |
| E06_dashboard_http.txt | santé HTTP du tableau de bord | `curl /_stcore/health` |
| E07_report_poster_inspection.txt | format et contenu réels du rapport et du poster (comptes de mots-clés) | PyMuPDF |
| E08_poster_render.png, E09_rapport_p1.png | rendus des PDF | PyMuPDF |
| E10_reproducibility_checks.txt | dépendances, chemins absolus, `.env`, ports, README, notebooks | grep |
| E11_previous_issues_extract.txt | les 35 problèmes du premier audit et leur statut déclaré | analyse d'suivi/Audit/03 et 08 |
| E12_previous_issue_spotchecks.txt | poster (sources, auteurs), rapport, artefacts, Git | PyMuPDF, ls, git |
| E13_dashboard_live_checks.txt | conteneur (OR-Tools), santé, temps de calcul de M1 | docker exec, Python |
| E14_report_claims.txt | formulations excessives encore présentes dans le rapport | PyMuPDF |
