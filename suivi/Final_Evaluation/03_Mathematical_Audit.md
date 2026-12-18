# 03 — Audit mathématique

Les références de code renvoient à l'état du 2026-12-16. Les preuves sont dans `evidence/`. **V** = vérifié
indépendamment pendant l'audit.

## 1. Graphes
- **v1/v2** : graphe orienté G = (V, A), chemin élémentaire s–t, trois critères (P, D, C) et contraintes MTZ
  (`src/optimization/`). La correction de la PLNE et de MTZ a été vérifiée par le premier audit (20/20 contre
  l'énumération) ; les tests restent verts (23 tests dans `test_optimization.py`).
- **v3** :
  - réseau logistique (étapes, arcs, eau et vivres aux étapes) et réseau espace-temps G_T, de sommets (i, t) ;
  - arcs de marche (i, t) → (j, t + τ_ij(t)) et arcs d'attente (i, t) → (i, t + 1) ;
  - τ_ij(t) = ⌈d·f / (v·m·s(t))⌉, en jours entiers, avec une neige déterminée par le mois du départ ;
  - le réseau espace-temps est sans circuit, puisque τ ≥ 1.
  - Les graphes de démonstration sont sans circuit, ce qui rend la force brute par chemins élémentaires exacte.

## 2. Programmation dynamique (étiquetage)
- **États** : (i, t, w, f, δ) avec w l'eau emportée (en jours, au plus 4), f les vivres (au plus 30) et δ les jours
  sans eau. Les transitions sont conformes aux formulations (`03_Formulations_mathematiques.pdf`, §2) et au code
  (`etiquetage`, l. 230–290).
- **Dominance** à (i, t) égal : (w, f, δ) ≽ (w′, f′, δ′) si w ≥ w′, f ≥ f′ et δ ≤ δ′.
  - **Validité** : toute suite de décisions réalisable depuis l'étiquette dominée l'est depuis la dominante, avec un
    déficit au plus égal. Les transitions sont monotones : plus d'eau ou de vivres n'interdit rien, et la
    recharge fait remonter au maximum.
  - La dominance n'est **pas** appliquée entre dates : l'attente est un arc explicite, ce qui est exact (le temps
    n'est pas FIFO à cause de la neige).
- **Ordre de traitement** : par date croissante (τ ≥ 1). La première date atteignant la destination est optimale ;
  le départage se fait par δ minimal.
- **V** : 150 instances nouvelles (jusqu'à 12 arcs, horizon 45, attente, budgets ε finis) contre une exploration
  **exhaustive sans dominance** écrite indépendamment : **150/150 identiques** (E04).

## 3. PLNE espace-temps (OR-Tools, SCIP)
- Flot unitaire de (s, 0) vers la destination. Ressources W_v, F_v, Δ_v ; manque g_a ; grand M :
  - M_W = W̄ + c_max ;
  - M_F = F̄ + c_max ;
  - M_Δ = min(ε, H) + c_max.

  Ces valeurs sont suffisantes : on vérifie, contrainte par contrainte, qu'avec x_a = 0 la contrainte est relâchée
  sur tout le domaine.
- **Objectif lexicographique** : arrivée + Σ Δ / (H + 2). Il est valide car Δ ≤ H, donc la partie fractionnaire
  reste inférieure à 1.
- **Point délicat**. La formulation en « ≤ » permet au solveur de gonfler g_a pour « transporter » plus d'eau.
  - Le gain d'eau coûte exactement autant de jours de déficit : le déficit total minimal n'est pas modifié, et
    l'arrivée ne dépend pas de l'eau. L'argument est correct mais **non écrit dans le rapport**.
  - Il est confirmé empiriquement : 300/300 (projet) et 150/150 (audit).
- **Risque numérique** : faible (petites valeurs entières, M de l'ordre de 30 à 50).
- **Temps** : médiane 4,4 ms, maximum 2,2 s sur les instances de l'audit. Le modèle n'est pas mis à l'épreuve
  d'échelle.

## 4. Programmation linéaire des dépôts
- Le primal est écrit dans `03_Formulations_mathematiques.pdf` §3 et `model._depot_model` :
  - variables y (stock au départ), q (livraison), r (plein local) ;
  - bilans ;
  - capacité y_k ≤ F ;
  - couverture y_k ≥ τ_k.
- **Défaut N-21** : avant la correction, seule la couverture du dernier arc existait. Une livraison en k pouvait
  donc compenser un stock négatif sur l'arc k − 1. La correction est mathématiquement juste : elle impose le stock
  d'arrivée a_k = y_{k−1} − τ_{k−1} ≥ 0 pour tout k.
  - **V**, formulation indépendante : variables s_k bornées par [τ_k, F]. **120/120 concordants**, dont 57
    instances **infaisables** (arcs de plus de 30 jours), et une marge minimale de stock d'arrivée de 0, sans valeur
    négative.
  - **V**, test de mutation : l'ancienne contrainte réintroduite dans une copie en mémoire rend « faisable » un dépôt
    unique en C. Le test de non-régression échouerait donc : il **détecte** bien la réapparition (E04, « mutation »).
- **Interprétation** : le coût est en jours-armée × km depuis la base, un proxy déclaré. Il n'y a pas de coût fixe
  d'ouverture, d'où des « ouvertures » dégénérées sans livraison, corrigées à l'affichage (N-22).

## 5. Dualité
- Le dual est écrit explicitement et résolu séparément (HiGHS, simplexe dual) : dualité forte et écarts
  complémentaires sont vérifiés sur 60 instances du projet et sur M3. Il est conforme à la règle
  « min, = → u libre ; ≤ → v ≤ 0 ; ≥ → w ≥ 0 ».
- Les **valeurs marginales** ∂z*/∂τ_k = u_{k+1} + w_k sont contrôlées par différences finies (h = 10⁻³) sur M3.
  Elles valent 300 / 750 / 750 / 750 jour·km et sont **recalculées à la main**.
- **Limite** : ces différences finies sont **unilatérales**. En un point de rupture, le dual n'est qu'un
  sous-gradient. Le test de pente « coût(F + 1) − coût(F) = somme des duaux » accepte la dérivée à gauche **ou** à
  droite : c'est un contrôle faible (P2).
- **Simplexe pédagogique (v2)** : tableau, grand M symbolique, Bland, dual, séparation et évaluation, unimodularité
  (`src/optimization/simplex.py`). Il est testé contre HiGHS sur 300 PL (10 tests verts) et sur le notebook 14,
  exécuté sans erreur.

## 6. PLNE et grand M (ouverture des dépôts)
- z_k ∈ {0, 1}, q_k ≤ F·z_k. Le M = F est **serré et justifié**, car q_k ≤ F − a_k ≤ F.
- On applique une ε-contrainte sur Σ z_k ≤ K′.
- **V** : 120/120 égal à l'énumération indépendante des sous-ensembles (E04) ; 60/60 dans le projet.

## 7. Multicritère
- Les définitions de la dominance, du front et de l'ε-contrainte sont correctes. Le front exact s'obtient par
  ε ← δ* − 1 sur des objectifs entiers, ce qui est exact.
- **Solutions supportées** : le PL sur les poids est correct. **V** : sur 200 ensembles aléatoires, 0 solution
  supportée sur une grille de poids n'a été manquée (E04).
- **Critères v3** : durée, jours sans eau, ressources pour 1 000 hommes et pour 1 000 chevaux, D. Les deux
  ressources sont presque proportionnelles à la durée (corrélation forte) : le front est artificiellement peu
  contrasté.
- **Incohérence de modèle (P2)** : l'eau emportée est fixée en **jours** (4), quelle que soit la chaleur. La chaleur
  n'influe donc que sur les tonnes consommées, jamais sur le déficit. C'est déclaré dans le protocole, mais
  discutable.

## 8. Incertitude et optimisation inverse
- **Proposition 1** : démontrée dans suivi/Audit/10 ; implémentation conforme.
  - **V** : sur 150 × 4 alternatives × 3 critères, avec **les 4 096 sommets** énumérés, il y a **0 incohérence**
    (E05).
  - Un premier contrôle de l'audit, qui n'énumérait que 4 096 sommets sur 32 768, signalait à tort 37 écarts :
    l'erreur venait du script d'audit, pas du projet (consigné dans E04).
- **Application v3** : les boîtes sont indépendantes par alternative, alors que les paramètres (f, m, s) sont
  **communs**. Le résultat — 36 alternatives sur 36 « possiblement efficaces » — est correct mais **sans pouvoir
  discriminant**. Les scénarios communs (5 alternatives efficaces partout, 26 jamais) sont plus informatifs. À
  présenter comme une illustration de la prudence de la boîte, pas comme un résultat.
- **E2 (v2)** :
  - régions de poids compatibles W(p), efficacité possible ou nécessaire, conditions d'identifiabilité C-A à C-D ;
  - protocole gelé, 1 440 instances, tests verts (35 tests `test_testability`).

  Les conclusions historiques dépendent des hypothèses H1–H5, jugées **non vérifiables** dans le projet lui-même :
  c'est cohérent avec la réponse « non testable ».
- **SMAA-2** : conforme à Lahdelma et Salminen (2001), avec 20 000 tirages et une erreur Monte-Carlo de 0,0035.
  Il est correct, mais c'est un outil d'aide multicritère appliqué à un classement **historique** : il est peu lié à
  la navigation.

## 9. Recalculs manuels (audit)
| Cas | Calcul | Résultat projet |
|---|---|---|
| M1, 30 km/j | par A : 3 + 3 = 6 j ; eau 4 − 3 = 1, A–T demande 3 → 2 j sans eau. Par B : 5 + 2 = 7 j ; S–B 5 > 4 → 1 ; plein en B. Direct : 8 j, 4 | (6 ; 2), (7 ; 1), direct dominé ✔ |
| M1, 20 km/j | A : ⌈4,5⌉ + ⌈4,5⌉ = 10 j ; déficit 1 + 5 = 6. B : 8 + 3 = 11 j ; déficit 4 | front (10 ; 6), (11 ; 4) ✔ (E13) |
| M1, 40 km/j | A : 3 + 3 = 6 j, déficit 2 ; B : ⌈3,75⌉ + ⌈1,5⌉ = 6 j, déficit 0 → B domine | (6 ; 0) ✔ |
| M2 | 120 km, s = 0,1 → 3 km/j → 40 j > 30 j de vivres ; attendre jusqu'au jour 30, puis 4 j → 34 | 34, attente 30 ✔ |
| M3 | besoin 10 + 15 + 12 + 14 = 51 j ; 30 emportés ; plein en A (10 j × 300) ; en B, 26 − 15 = 11 j × 750 → 11 250 | 11 250 ✔ |

## 10. Appréciation
Les modèles exécutés sont **corrects** dans la limite de ce qui a été testé. La vérification est exceptionnellement
solide pour une 2e année : force brute, formulation indépendante, dual explicite, test de mutation. Les réserves sont
de **pertinence** plutôt que de correction :
- des instances très petites ;
- une Proposition 1 non informative en v3 ;
- des critères redondants ;
- une modélisation de l'eau en jours.

## 11. Correspondance avec le cours de RO (§16)
**Aucun support de cours n'est présent dans le dépôt.** La correspondance s'appuie sur un programme standard de RO
de 2e année (hypothèse de l'audit), ce qui la rend **non vérifiable** contre le cours réel.

| Concept | Application dans le projet | Preuve | Niveau |
|---|---|---|---|
| Modélisation PL | dépôts (v3), plus court chemin en PL (v2) | `model._depot_model`, `lp_models.py` | implémenté, justifié, validé |
| Simplexe (tableau, Bland) | simplexe exact pédagogique | `simplex.py`, notebook 14, 10 tests | implémenté, justifié, validé |
| Grand M | phase I symbolique (v2) ; ouverture des dépôts ; PLNE espace-temps | idem, `model.py` | implémenté, justifié, validé |
| Dualité, valeurs marginales | potentiels = étiquettes de Dijkstra (v2) ; dual explicite des dépôts (v3) | E04, notebook 14 | implémenté, justifié, validé |
| Analyse de sensibilité | intervalles de stabilité (v2) ; capacité et vitesse (v3) | notebook 14, `sensibilite.json` | implémenté, validé (contrôle v3 faible) |
| PLNE, séparation et évaluation | PLNE MTZ (v1), séparation et évaluation (v2), espace-temps (v3) | tests | implémenté, validé |
| Graphes, plus courts chemins | Dijkstra, Bellman-Ford, Floyd ; RCSPP | `test_optimization` | implémenté, validé |
| Programmation dynamique | étiquetage du RCSPP | E04 | implémenté, justifié, validé |
| Multicritère, Pareto | fronts exacts, ε-contrainte, supportées | E1, E2, v3 | implémenté, justifié, validé |
| Optimisation inverse, incertitude | W(p), Proposition 1 (E2) | suivi/Audit/10, tests | implémenté, justifié, validé (dépasse la 2e année) |

**Notions trop complexes pour l'objectif** :
- SMAA-2 et τ de Kendall (classement historique) ;
- la matrice de testabilité à 12 conditions ;
- la Proposition 1 au niveau des alternatives en v3 ;
- les heuristiques v1 (glouton, recherche locale, recuit).

Elles sont rigoureuses, mais elles détournent l'attention de la navigation.
