# 07 — État de préparation du projet

> État au 2026-12-10, avant toute correction. ✅ prêt · ⚠ utilisable avec réserve · ❌ à corriger avant
> présentation. Les identifiants renvoient à `03_Issues_Register.md`.

## Vue d'ensemble

| Livrable | État | Bloquant pour la soutenance | Problèmes |
|---|---|---|---|
| Problématique (titre, §3, poster, oral) | ❌ | oui | P0-01 |
| Rapport (PDF) | ⚠ | oui (formulations) | P1-03, P1-04, P1-05, P1-06, P1-07, P2-11, P3-01 |
| Poster (PDF A1) | ❌ | oui | P1-08, P2-13 |
| Notebooks 01–10 | ⚠ | non | P2-02 (renvoi faux), P2-14, P1-03 (nb 08), P1-04 (nb 09), P2-04 (nb 07) |
| Code et tests | ✅ | non | P3-05 |
| Installation par un tiers | ❌ | oui si le professeur relance | P1-01 |
| Reproductibilité des résultats | ✅ | non | — (vérifiée à l'identique) |
| Données et provenance | ⚠ | non | P2-07, P2-08, P2-09, P2-10 |
| Base Neo4j | ⚠ | non | P1-07, P2-15, P2-16 |
| Documentation de soutenance | ⚠ | non | Q14 (P1-04), P3-03 |
| Versionnement | ❌ | non (mais recommandé avant les corrections) | P2-18 |
| Livrable « propre » (sans résidus) | ⚠ | non | P3-02 |

## Liste de contrôle détaillée

### A. Fond scientifique

- [ ] Le titre, le §3 du rapport, le poster et l'oral posent la même question (P0-01)
- [ ] La conclusion répond explicitement à cette question (P0-01)
- [ ] Les hypothèses du modèle et leurs écarts avec la campagne sont discutés (P1-06)
- [ ] Les taux d'optimum sont présentés par problème, avec la part d'optima triviaux (P1-02)
- [ ] L'effet de la corrélation est correctement attribué (P1-03)
- [ ] La conclusion sur l'incertitude est formulée de façon conditionnelle (P1-04)
- [ ] La propriété de l'ε-contrainte est énoncée avec la couverture mesurée (P1-05)
- [ ] La normalisation est définie dans le rapport (P2-06)
- [ ] Les taux ont des intervalles de confiance (P2-12) — recommandé
- [x] Le modèle mathématique est correct et validé
- [x] Les chiffres publiés sont exacts et reproductibles

### B. Rapport

- [x] Compile sans erreur ni référence indéfinie
- [x] Tous les chiffres viennent de `key_numbers.json` (testé)
- [ ] Sept formulations corrigées (l. 47, 78, 98, 150–151, 164, 169, 189)
- [ ] Revue de littérature complétée (P2-11) — recommandé
- [ ] Bibliographie sans défaut de rendu (P3-01)

### C. Poster

- [x] Une page A1, structure lisible
- [x] Chiffres issus de `key_numbers.json` (testé)
- [ ] Bloc de références (P1-08)
- [ ] Noms des auteurs, de l'encadrant, de l'établissement — **à fournir par vous** (P1-08)
- [ ] Formulations l. 107 et l. 133 corrigées (P1-05, P1-04)
- [ ] Texte des figures ≥ 14 pt à l'impression (P2-13) — recommandé
- [ ] Maquette Canva alignée sur le PDF corrigé

### D. Reproductibilité et code

- [x] 33 tests réussis
- [x] Pipeline, benchmark, fronts, sensibilité : identiques dans une copie propre
- [x] Aucun secret écrit en dur ; identifiants Neo4j dans `.env`
- [ ] `requirements.txt` complet et vérifié dans un environnement neuf (P1-01)
- [ ] Dépendance au notebook 01 documentée (P2-19)
- [ ] Dépôt Git dédié — **décision à prendre par vous** (P2-18)
- [ ] Résidus archivés, dont `neo4j/data/dbms/auth.ini` et `results/*_quick.*` — **avec votre accord** (P3-02)

### E. Neo4j

- [x] Schéma, contraintes et index en place ; import idempotent
- [ ] Contrôle de provenance qui compte aussi `'inconnue'` (P1-07)
- [ ] Aucune observation sans valeur (P3-04)
- [ ] Connexions écartées journalisées (P2-15)
- [ ] Rôle de « registre de provenance » assumé ; 1–2 requêtes réellement graphe (P2-16) — recommandé

### F. Soutenance

- [x] Questions probables et réponses préparées (`06_Defense_Questions.md`)
- [ ] Réponse préparée sur Babylone et le chemin élémentaire (P1-06)
- [ ] Réponse préparée sur le scénario dégénéré (P1-02)
- [ ] Réponse préparée sur le rôle de Neo4j (P2-16)
- [ ] `ORAL_PRESENTATION.md` aligné sur la problématique reformulée (P0-01)
- [ ] Q14 de `QUESTIONS_AND_ANSWERS.md` corrigée (P1-04)

## Chemin minimal vers « prêt »

1. Décisions D1–D5 (`04_Correction_Plan.md`, étape 0).
2. Corrections 1.1 à 1.8 (≈ 6 h 30).
3. Régénération dans l'ordre de l'étape 5, puis `pytest` et contrôle visuel du rapport et du poster.
4. Mise à jour de `suivi/PROJECT_STATUS.md` avec le critère de vérification de chaque correction.

Après ces quatre points, les livrables marqués ❌ passent à ✅ ou ⚠, et le projet est présentable.
