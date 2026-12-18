# Corrections du tableau de bord après l'évaluation académique — synthèse

**Projet** : « Aide à la navigation terrestre par la recherche opérationnelle », Fedi Jouili, 2ᵉ année, groupe A, ESSAI.
**Date** : 17 décembre 2026.
**Référence** : `suivi/Dashboard_Evaluation/` (36 problèmes, note 12,25/20).

## Résultat en une phrase

Les 3 problèmes critiques et les 10 importants sont corrigés et vérifiés, dans le navigateur et par 45 nouveaux tests,
sans toucher aux modèles, aux expériences, aux données ni aux protocoles gelés. La note au même barème passe de
**12,25 à 16,5/20** ; c'est une auto-évaluation, avec une fourchette prudente de **15 à 17**.

## Avant et après

| Indicateur | Avant | Après | Preuve |
|---|---|---|---|
| Problèmes P0 / P1 ouverts | 3 / 10 | **0 / 0** | `05_Issues_Register_Final.csv` |
| Problèmes P2 / P3 | 14 / 9 | 11 corrigés, 3 partiels / 6 corrigés, 2 partiels, 1 documenté | idem |
| Conclusion répondant à la problématique du sujet | non | **oui** | `screenshots/p11_conclusions.png` |
| NET-INCOMPATIBLE choisi dans le menu de la Cartographie | « faisable » (faux) | **« Infaisabilité démontrée », avec ses causes** | `screenshots/c18_07_incompatible_depuis_le_menu.png` |
| NET-G20-1 en PLNE (janvier) | « infaisable », avec de fausses causes | **« Limite de temps atteinte, ce n'est pas une preuve d'infaisabilité » + étiquetage jour 76** | `screenshots/c18_09_g20_1_plne_limite_de_temps.png`, `p16_decision_g20_plne.png` |
| PL des dépôts sur NET-INCOMPATIBLE | « coût 0 » | **« non applicable », avec la raison** | `screenshots/p16_decision_incompatible.png` |
| Itinéraire infaisable « efficace » | oui | **jamais** (Pareto sur les seuls admissibles) | test D-07 |
| Clic sur la carte → fiche | 0 sur 4 | **clics suivants : tous pris en compte ; premier clic après chargement : 6 sur 8** | `evidence/validation_clics_carte.md` |
| Largeur de la carte à 1 280 px | 423 px | **820 px** (1 140 px à 1 600 ; 1 190 px à 1 920) | `evidence/validation_cartographie.json` |
| Pages du sujet visibles dans le menu | 10 sur 18 (« View 8 more ») | **18 sur 18, en 6 groupes** | `screenshots/p00_menu_complet.png` |
| Modèles M1, M2, M3 formulés dans le tableau de bord | non | **oui** (LaTeX, résultats recalculés) | `screenshots/p05_modeles_*.png` |
| Correspondance Ship, Port, Regulation… | absente | **affichée, avec les comptes réels** | `screenshots/p04_neo4j.png` |
| PLNE relancée à chaque interaction | oui (70 à 168 s) | **sur demande, avec indicateur d'état, en cache** | tests D-03 |
| Instance de démonstration identifiable | non (8501 masqué) | **Docker, instance et version affichées** (8502 le 17/12 ; de retour sur 127.0.0.1:8501 le 18/12) | `screenshots/d12_instance_docker_barre_laterale.png` |
| Tests | 255 réussis | **300 réussis, 0 échec, 0 ignoré** | `evidence/pytest_final_corrections.log` |
| Résultats, données, protocoles | — | **inchangés** (0 fichier modifié ; empreinte A/B/C identique) | `06_Test_Results.md` §6.3 |
| Note au barème | 12,25/20 | **16,5/20** (fourchette 15 – 17) | `04_Grading_Comparison.md` |

## Ce qui reste (et pourquoi)

- **Modélisation** : décision sur la vitesse, ordonnancement des étapes, réglementation juridique. Les traiter
  demanderait de nouveaux modèles, ce que la mission excluait ; ce sont les perspectives des Conclusions.
- **Objectif lexicographique fixe** : le budget ε permet de parcourir le front, mais pas de pondérer librement.
- **Ergonomie** : menu de 18 entrées et pages complémentaires très longues (Testabilité, E2), hors du parcours
  principal.
- **Environnement** : le 17/12, le port 8501 était occupé par une instance locale lancée à 10 h 42, qui n'a pas été
  arrêtée (processus tiers) ; le conteneur tournait sur 8502. Le 18/12, ce processus n'existait plus : le conteneur est
  revenu sur 127.0.0.1:8501, sa configuration par défaut.

## Fichiers

| Fichier | Contenu |
|---|---|
| `01_Corrections_Report.md` | Ce qui a été corrigé, comment, dans quels fichiers |
| `02_Professor_Compliance.md` | Conformité avant et après (24 exigences) |
| `03_Page_by_Page_Evaluation.md` | Notes par page, avant et après |
| `04_Grading_Comparison.md` | Barème avant et après, limites de l'auto-évaluation |
| `05_Issues_Register_Final.csv` | Les 36 problèmes : correction, fichiers, tests, preuve, statut final, limites |
| `06_Test_Results.md` | Tests, validations navigateur, intégrité des résultats |
| `07_Defense_Demonstration.md` | Parcours de 10 minutes sur la version corrigée |
| `08_Final_Verdict.md` | Réponses aux 13 questions du verdict |
| `evidence/` | Journaux, validations, archive des sources, scripts |
| `screenshots/` | 36 captures de l'application corrigée |

**Section 26 de la demande** : le texte s'arrête à « Actualisation des ressources du ». Rien n'avait donc été régénéré.
Sur demande explicite (« régénère le rapport et le poster avec 300 tests »), c'est fait (17 et 18/12) :
- journal officiel des tests : 300 réussis, 0 échec, 0 ignoré ; l'ancien (255) est archivé ;
- rapport : 27 pages, 0 erreur ; chapitre « Tableau de bord » réécrit pour la version corrigée ;
- dossier du poster : 83 fichiers, archive de 9,6 Mo vérifiée ; chiffres clés à 300 tests ; 23 captures refaites
  (anciennes archivées) ;
- passage de contrôle après les constructions : 300 réussis, 0 échec, 0 ignoré.

Le détail est dans `06_Test_Results.md` §6.5 et `evidence/journal_corrections.md`.
