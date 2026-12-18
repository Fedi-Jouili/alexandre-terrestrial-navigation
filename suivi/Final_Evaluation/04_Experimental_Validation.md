# 04 — Validation expérimentale (vérification indépendante)

## 1. Affirmations du projet et vérification de l'audit
| Affirmation | Vérification de l'audit | Verdict |
|---|---|---|
| Étiquetage = PLNE = force brute, 300/300 | Relu (`banc_rcspp.csv`) ; nouvelle campagne indépendante : 150 instances, graine 992026, jusqu'à 12 arcs, horizon 45, contre un explorateur exhaustif **sans dominance** écrit à part | **confirmé** (150/150) |
| Grand M = énumération, 60/60 | Nouvelle campagne : 120 chaînes de 3 à 7 arcs, dont 57 infaisables ; énumération et PL écrits à part | **confirmé** (120/120) |
| Dualité forte, 60/60 | Dual explicite relu ; M3 recalculé à la main | **confirmé** |
| Trois exemples manuels | Recalculés (voir 03 §9), plus deux vitesses supplémentaires pour M1 | **confirmé** |
| Sensibilité (pente = somme des duaux) | Relu | confirmé, mais le contrôle est **faible** (gauche ou droite acceptée) |
| Fronts de Pareto | Front M1 recalculé ; PL « supportée » contrôlé sur une grille de poids (200 ensembles) | **confirmé** |
| 36 alternatives seulement possiblement efficaces | Proposition 1 contrôlée sur tous les sommets (0 incohérence) | **confirmé** ; résultat peu informatif |
| 183 tests réussis, 0 échec, 0 ignoré | Relancé : `evidence/E01_pytest_full.log`, 183 réussis en 112 s | **confirmé** |
| Non-régression du stock négatif | Mutation réintroduite dans une copie : le test échouerait | **confirmé** |
| 10 273 nœuds, 35 571 relations, idempotence, persistance | Comptes lus ; réimport complet sans variation ; redémarrage réel sans variation | **confirmé** (E02, E03) |

Répartition des 183 tests :

| Fichier | Tests |
|---|---|
| `dashboard/tests` | 59 |
| `test_testability` | 35 |
| `test_logistics` | 24 |
| `test_optimization` | 23 |
| `test_simplex` | 10 |
| `test_data` | 10 |
| `test_resistance` | 8 |
| `test_stats_utils` | 6 |
| `test_v3_demos` | 4 |
| `test_integration_v2` | 4 |

## 2. Diversité et difficulté des instances : réserve importante
- **Banc RCSPP du projet** :
  - 1 ou 2 nœuds intermédiaires, horizon de 8 à 14 jours ;
  - **71 % d'instances infaisables** (214/300) : l'accord sur une infaisabilité est peu exigeant ;
  - médiane PLNE de 4,4 ms.
- **Campagne de l'audit** : plus dure (jusqu'à 6 nœuds, horizon 45), mais toujours petite. Le maximum PLNE est de
  2,2 s, et 107/150 instances sont infaisables.
- **Ce qui n'est pas démontré** : le comportement à l'échelle (centaines de nœuds, horizon de plusieurs mois), la
  sensibilité du grand M, la qualité de l'étiquetage quand les ressources ont de grands domaines.

« 300/300 » prouve l'exactitude **sur ces familles d'instances**, pas une correction générale. La correction générale
repose sur les arguments du document 03 : dominance monotone et M suffisants.

## 3. Validation historique (rétrospective)
Les calculs ont été recontrôlés à la main :
- HK-a et HK-b font 98 km d'orthodromie chacun ;
- 196 × 1,2 / 30 = 7,84, soit 4 + 4 = 8 j ; 196 × 1,5 / 15 = 19,6, soit 10 + 10 = 20 j ;
- 4 200 × 0,17742 = 745,2 km ; 745,2 / 507,8 = 1,467 ;
- GD-c3 : 260,9 × 1,2 / 30 = 10,4, soit 11 j.

| Cas | Référence | Nature | Ce que cela vaut |
|---|---|---|---|
| Hindou Kouch 327 (10 j, Arrien 4.22) | vérifiée dans le texte | **concordance descriptive** (pas une validation indépendante forte) | La plage de 8 à 20 j couvre un facteur 2,5 : 24 % des couples (f, m) donnent exactement 10. Le test est peu discriminant ; sa direction est inverse et la saison incertaine |
| Hindou Kouch 329 (16 j, Diodore ; 17 j, Quinte-Curce) | vérifiées | **calibrage** | s ∈ [0,51 ; 0,71] sous l'hypothèse non documentée « même tracé, même m que 327 ». Ce n'est pas une validation |
| Gédrosie (60 j d'Ora à Pura, Arrien 6.24) | vérifiée | **désaccord** | Facteur 4 à 5 ; la distance dépend d'un point de région. Le désaccord est honnêtement rapporté, mais il montre que le modèle de marche ne représente pas ce cas |
| Portes persiques (Strabon 15.3.1) | vérifiée | **accord partiel** | f implicite de 1,47 à 1,65, au-dessus de la plage du protocole : l'hypothèse f ≤ 1,5 est probablement trop basse |
| Neige des Portes et du printemps 329 | Diodore 17.68 ; Arrien 3.28 | **désaccord** entre normales et sources | Rapporté ; il confirme les limites du climat moderne |

**Appréciation.** Ces études **ne renforcent pas** la validité prédictive du modèle : une validation lâche, un
calage, un désaccord, un accord partiel. Elles renforcent en revanche la **crédibilité méthodologique** : séparation
entre calage et validation, désaccords non corrigés, aucune optimalité inférée. Aucune concordance n'est présentée
comme une preuve d'optimalité, ce qui est correct.

## 4. Ce qui n'a pas été reproduit
- Les expériences E1 et E2 (v2) n'ont pas été relancées, car elles sont coûteuses. Leur intégrité repose sur les
  tests (`test_integration_v2`, `test_testability`) et sur les recalculs consignés en v2
  (`results/v2/validation/`).
- Les téléchargements n'ont pas été refaits ; seules les empreintes ont été vérifiées par test.
- Une installation dans un environnement **neuf** n'a pas été tentée. L'inspection de `requirements.txt` montre
  qu'elle échouerait pour les tests logistiques (ortools manquant) et pour un outil de vérification (pypdf).
