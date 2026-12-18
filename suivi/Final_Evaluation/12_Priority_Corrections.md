# 12 — Plan de correction

Aucune correction n'a été faite pendant l'audit. Les identifiants renvoient à `11_Issues_Register.csv`.

## Niveau A — indispensable avant la remise
| # | Problème | Bénéfice | Fichiers | Difficulté | Dépendances | Vérification |
|---|---|---|---|---|---|---|
| A1 | V-01 rapport v1 | Le livrable représente enfin le projet : non-testabilité, couplage, méthodes RO, tableau de bord | `reports/report_source.md`, `tools/build_report.py` (archiver l'actuel) | élevée (2–3 jours) | A3 (problématique), A4 si fait | Compilation sans erreur ; nouveau test : présence de « Neo4j », « dualité », « tableau de bord », « non testable » ; chiffres = `key_numbers` |
| A2 | V-01, V-10 poster v1 sans auteurs | Poster fidèle, identité académique | `poster/` (nouveau gabarit), `Poster_Package_Final/` | moyenne (1–2 jours) | A1, A3 | Rendu A1 relu à 100 % et 25 % ; chiffres tirés des fichiers ; auteurs confirmés |
| A3 | V-08 problématique | Cohérence du titre, du rapport, du poster et du tableau de bord | `Poster_Package_Final/01`, `p01`, rapport, poster | faible | validation de l'enseignant | Une seule formulation partout (recherche textuelle) |
| A4 | V-02 couplage non démontré | Satisfait l'exigence centrale du sujet | `src/graphs/logistics_kg.py` (import de M1/M3 avec nature « abstrait »), `dashboard/services/logistics.py`, `p16` | moyenne (1 jour) | — | Test : p16 lit le réseau par Cypher ; si Neo4j est arrêté, p16 l'annonce ; validation Neo4j étendue (comptes) |
| A5 | V-06 dépendances | Reproductibilité | `requirements.txt` | très faible | — | `pip install -r` dans un venv neuf, puis `pytest` |
| A6 | V-07 README | Démarrage par un tiers | `README.md` | faible | A5 | Relecture ; commandes exécutées |

## Niveau B — recommandé
| # | Problème | Bénéfice | Fichiers | Difficulté | Vérification |
|---|---|---|---|---|---|
| B1 | V-03 valider l'intérêt du couplage | Répond à « vérifier l'intérêt du couplage » | nouveau script, `results/v3/abstract/couplage.json` | moyenne | Expérience « contraintes lues dans le graphe » contre « ignorées » sur les bancs abstraits : violations, écarts de coût |
| B2 | V-04 aide à la décision | Comparaison de deux scénarios côte à côte, instance choisie | `p16` | moyenne | AppTest, captures |
| B3 | V-09, V-11 présentation honnête | Évite des questions pièges | rapport, poster | faible | Relecture |
| B4 | V-12 banc de taille moyenne | Crédibilité de l'algorithme | `src/logistics/demos.py` | faible | Temps et concordance publiés |
| B5 | V-13 notebook v3 | Cohérence du flux | `tools/build_nb15.py` | faible | Exécution sans erreur |
| B6 | V-23 test de contenu | Empêche la régression du rapport | `tests/test_data.py` | faible | Test rouge sur le rapport v1 |
| B7 | P1-04, P1-05 formulations excessives | Corrige deux affirmations fausses | rapport | faible (inclus dans A1) | Recherche textuelle |

## Niveau C — facultatif
- V-14 : contrôle de sensibilité bilatéral.
- V-15 : eau en volume.
- V-16 : critères réduits.
- V-17 : réduire la place de la SMAA dans le poster.
- V-19 à V-22 : documentation, artefacts, factorisation, parcours du tableau de bord.
- V-24 : Git.

**Ordre conseillé** : A5 → A6 → A3 → A4 → B1 → A1 → A2 → B2.

Ne pas lancer de refonte : les corrections A4 et B1 sont locales (un import Neo4j de réseaux abstraits et une
page) ; A1 et A2 sont des réécritures de livrables.
