# 10. Validation

| Contrôle | Résultat | Preuve |
|---|---|---|
| Tests (`pytest tests dashboard/tests`) | 571 réussis, 0 échecs, 0 ignorés | `tables/pytest_final.log` |
| Neo4j (validation avec réimport) | 18/18 | `tables/validation_report.json` |
| Couplage B = C | 76/76 | `tables/abc.csv` |
| Étiquetage = PLNE (banc, cas conclus en 120 s) | 83/83 | `tables/banc_rcspp.csv` |
| Étiquetage confirmé par PLNE ou exhaustif (banc) | 99/100 | idem |
| Étiquetage = PLNE (A/B/C, cas conclus en 120 s) | 58/58 | `tables/abc.csv` |
| Cas non conclus repris (hors protocole) | 19/19 confirmés, 0 désaccord | `tables/complement_non_conclus.csv` |
| Étiquetage = exhaustif | 56/56 | idem |
| Grand M = énumération | 32/32 | `tables/banc_depots.csv` |
| Dualité forte | 32/32 | idem |
| Mise à jour dynamique | 7/7 | `tables/dynamique.json` |
| Exemple des dépôts, M2 (coût du PL) | 11250 jour·km = calcul manuel | `tables/exemples_manuels.json` (clé « M3 ») |
| Installation dans un environnement neuf | requirements.txt installé ; tests du cœur réussis | `results/final/evidence/` |

Des tests verts n'excluent pas toute erreur : un banc d'essai a révélé, puis fait corriger, un défaut de stock
négatif en route.
