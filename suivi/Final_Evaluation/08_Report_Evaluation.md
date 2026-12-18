# 08 — Évaluation du rapport

Le document évalué est le PDF réel `reports/rapport.pdf` : 11 pages A4, régénéré le 2026-12-16 à 11 h 37 depuis
`reports/report_source.md`. L'inspection repose sur son texte complet (E07, E14).

## Constat principal : le rapport décrit le projet de la v1 (DM1)
- **Sommaire** : contexte, problématique, revue de littérature, données, analyse exploratoire, Neo4j, modélisation
  tri-objectif, algorithmes, multicritère, protocole, résultats, discussion, limites, conclusion.
- **Comptes d'occurrences dans le texte du PDF** (E07) :

  | Terme cherché | Occurrences |
  |---|---|
  | testabilité (résultat v2) | 0 |
  | tableau de bord, Streamlit, Docker | 0 |
  | dualité, simplexe, grand M, programmation dynamique, étiquetage | 0 |
  | climat, NASA, WeatherZone, Route / Leg, DEPARTS_FROM, SUBJECT_TO, OR-Tools | 0 |
  | navigation | 0 |

- **Conséquence** : le rapport ne présente ni la réponse scientifique principale (v2 : hypothèse **non testable**,
  E2), ni l'adaptation au sujet de l'enseignant (v3), ni les méthodes du cours mises en avant depuis le recentrage
  (simplexe, dualité, grand M). Il ne représente **pas** le travail actuel.
- **Régénération du 2026-12-16** : seuls les chiffres ont changé (216 fichiers bruts, 28 sources). Le test
  `test_report_and_poster_quote_current_key_numbers` passe, ce qui **donne une fausse impression d'actualité** : il
  contrôle les chiffres v1, pas le contenu.

## Affirmations excessives encore présentes (E14)
| Affirmation | Statut |
|---|---|
| « l'ε-contrainte atteint tout le front de Pareto » | P1-05 du premier audit, **toujours présent** |
| « conclusions d'optimalité instables sous une incertitude réaliste » | P1-04, **toujours présent** |
| Engels (1978) cité dans la revue de littérature | ouvrage déclaré non consulté dans la v3 |

## Qualités
Le rapport compile proprement (LaTeX), ses chiffres sont tirés automatiquement de `key_numbers.json`, ses figures
sont réelles, ses limites sont exposées et sa bibliographie est vérifiée.

## Verdict
En l'état, le rapport **ne peut pas être remis** comme rapport du projet actuel. Il faut le réécrire, sur la base de
`Poster_Package_Final/` et d'suivi/Audit/11, 15 et 16. Note proposée pour le rapport seul : **8/20** (structure et rigueur
correctes, contenu obsolète).
