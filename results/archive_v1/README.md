# Archive v1 — résultats et code du benchmark initial

Archivé le 2026-12-11, avant toute modification liée au protocole DM2 v1.0
(`Audit/10_DM2_Experimental_Protocol.md`). C'est une **copie** : les fichiers originaux de `results/` n'ont été ni
supprimés ni réécrits. Les nouveaux résultats sont écrits dans `results/v2/`.

## Contenu

| Dossier | Contenu |
|---|---|
| `results/` | `benchmark_raw.csv`, `front_*`, `sensitivity_*`, `mtz_ablation.csv`, `key_numbers.json`, configurations, journaux |
| `code/` | `src/`, `experiments/run_benchmark.py`, `tools/`, `tests/`, `requirements.txt` dans l'état v1 |
| `MANIFEST_SHA256.txt` | empreintes de tous les fichiers archivés |

## Avertissements de provenance

- Les fichiers `*_quick*` sont **périmés** (P3-02) : ils ont été écrits avant les dernières versions de
  `instance.py` et `exact.py`. Ils ne reproduisent pas le code archivé.
- Le benchmark complet v1 a été reproduit à l'identique pendant l'audit (V34, `Audit/02_Complete_Scientific_Audit.md`).
- Le paramètre « corrélation » de la v1 est un **coefficient de mélange** c. La corrélation de population
  correspondante est ρ = c/√(c² + (1 − c)²) ; pour c = 0,7, ρ ≈ 0,92 (N-01).

## Reproduire la v1

Depuis la racine du projet, avec le code archivé placé dans un dossier propre :
`python experiments/run_benchmark.py` (configuration dans `results/benchmark_config.json`).

## Éléments v1 préservés et toujours valides

Le modèle PLNE (MTZ) validé 20/20 contre l'énumération, les vérifications exhaustives et les fronts de Pareto exacts
restent valides et sont réutilisés en v2.

## Statut des conclusions v1

Le détail, avec les valeurs v2 et les fichiers sources, est dans `Audit/11_DM2_Experimental_Results.md`, §7.
Résumé :

| Conclusion v1 | Statut après DM2 |
|---|---|
| Recuit > recherche locale > glouton | maintenue, précisée (6 comparaisons significatives après Holm) |
| Le taux de réussite baisse avec la taille | maintenue |
| Les heuristiques réussissent mieux avec corrélation | **abandonnée** (ρ non significatif ; contrôle placebo) |
| PLNE optimale 240/240 | maintenue (v2 : 1 680/1 680), nuancée (temps jusqu'à 56,7 s à n = 60) |
| Taux sur l'Orienteering 18,3 / 23,3 / 38,3 % | révisés (même ordre de grandeur) |
| Taux globaux 36,7 / 40,4 / 48,8 % | **abandonnés comme indicateur** (mélange de problèmes triviaux et non triviaux) |
| Couverture de la somme pondérée 17,2 % | maintenue, expliquée (borne théorique : part des points supportés) |
| Couverture ε-contrainte 40,2 % | inchangée, non retestée |
| Sensibilité 93,7 % → 48,0 % | révisée (la stabilité venait en partie des optima triviaux) |
| « Ni affirmer ni infirmer » l'optimalité d'Alexandre | maintenue sur le fond, **désormais étayée** : E2 mesure les conditions d'un test sur des instances synthétiques, et l'inventaire des sources lues montre qu'aucune n'est satisfaite |
