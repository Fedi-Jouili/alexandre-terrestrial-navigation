# 11 — DM2 : résultats expérimentaux (protocole v1.0)

> **Nature des résultats.** E1 et E2 portent sur des instances **synthétiques abstraites**. Aucun lieu réel,
> aucune donnée historique n'y entre. Le volet historique (§5) ne fait que documenter ce que les sources
> contiennent : aucune optimisation n'est faite sur la campagne, aucune ville n'est classée, aucun itinéraire
> alternatif n'est construit.
>
> **Règle de lecture.** Chaque résultat donne sa valeur réelle, son interprétation, ses limites et le fichier
> d'où il vient. Les analyses **confirmatoires** suivent le protocole gelé (`suivi/Audit/10_DM2_Experimental_Protocol.md`,
> v1.0, amendements A1–A7, dont A7 postérieur à la lecture des résultats E2). Les analyses **exploratoires** sont marquées comme telles. Les résultats négatifs et
> non significatifs sont rapportés au même titre que les autres.

## Sommaire

1. Protocole exécuté
2. Modifications techniques
3. E1 — comparaison d'algorithmes (secondaire)
4. E2 — testabilité (principale)
5. Volet historique : disponibilité de l'information
6. Hypothèses : confirmées, réfutées, non concluantes
7. Différences avec la v1
8. Apports
9. Limites
10. Tests de validation
11. Problèmes du registre résolus
12. Prochaines décisions

---

## 1. Protocole exécuté

**Protocole.** `suivi/Audit/10_DM2_Experimental_Protocol.md`, version 1.0, gelée le 2026-12-11 après la validation
définitive de DM2.1–DM2.9. Copie figée : `experiments/PROTOCOL_v2.md` ; empreintes au gel :
`experiments/PROTOCOL_v2_SHA256.txt`. Le document vivant consigne les amendements au §19.

**Exécuté.**
- E1, comparaison d'algorithmes (secondaire) : 840 instances, 1 680 résolutions PLNE (§3).
- E2, testabilité (principale) : 1 440 instances, 48 cellules, groupes de k = 2, 4 et 8 décisions (§4).
- Sensibilité v2 pour la comparaison avec la v1 (§7).
- Volet historique : repérage et lecture des mentions chiffrées, matrice de disponibilité (§5).

**Non exécuté.** L'import dans Neo4j : Docker ne démarre pas (§5.5).

**Amendements après le gel.**

| | Heure (2026-12-11) | Moment | Nature | Effet |
|---|---|---|---|---|
| A1 | 18:40 | pendant le calcul, avant lecture | correction de code : δ_W sans rival | 2 cellules recalculées |
| A2 | 21:10 | avant lecture des résultats E2 | sorties d'analyse prévues au §8.7 ajoutées | sorties supplémentaires |
| A3 | 21:00 | après l'analyse confirmatoire E1 | analyse exploratoire E1 par problème | étiquetée exploratoire |
| A4 | 21:24 | avant lecture des résultats E2 | calcul parallèle par répétition des cellules lourdes | aucun (déterminisme vérifié) |
| A5 | 21:41 | avant lecture des résultats E2 | correction de H2c (β̂_MY = 0) | aucune instance concernée |
| A6 | 21:43 | avant lecture des résultats E2 | variante de sensibilité pour C-C | sortie supplémentaire |
| **A7** | **23:53** | **après lecture des résultats E2** | départage des chemins jumeaux et bruit flottant (O-WS, O-EPS) | 54 instances recalculées ; conclusions inchangées (§4.10) |

**Écart consigné au gel (§20.5).** Au-delà de 5 000 chemins, α sous incertitude est estimé sur 1 000 chemins par
modèle nul, et non 2 000 ; la borne de Clopper–Pearson devient 1 − 0,05^(1/1000) ≈ 0,0030.

**Matériel.** Intel Core i7-12650H (16 processeurs logiques), 15,7 Go, Windows 11, Python 3.14.2 ; versions des
bibliothèques dans `requirements.txt`.

---

## 2. Modifications techniques

Aucun fichier existant n'a été supprimé. Les données brutes (`Data/raw/`) n'ont pas été modifiées. Le code v1 est
archivé dans `results/archive_v1/code/` (manifeste SHA-256 de 54 fichiers).

| Fichier | Nature | Changement |
|---|---|---|
| `src/optimization/instance.py` | modifié | `mixing_for_rho`, `population_rho`, `empirical_rho` (hors s et t), `generate_v2` (même tirage que `generate`, ρ calibré), `generate_layered` (graphes en couches) ; `generate` inchangé |
| `src/optimization/exact.py` | modifié | `tie_break` et `threads` paramétrables ; les valeurs par défaut reproduisent la v1 |
| `src/optimization/testability.py` | nouveau | énumération des chemins avec probabilités R2 exactes ; dominance et ensemble efficace ; boîtes et verdicts N/P/D par la Proposition 1 ; régions compatibles (aire, diamètre, dimension) ; test « supporté » et δ_W par programme linéaire ; décideurs O-WS, O-EPS, M-MYOPE |
| `experiments/e2_design.py`, `run_e2.py`, `run_e1.py` | nouveaux | plans gelés, graines, reprise après interruption, journal `run_log` |
| `experiments/calibrate_normalisation.py` → `normalisation_rcell.json` | nouveau | constantes r_cell (graines pilote 900–929) |
| `experiments/stats_utils.py`, `analyze_e1.py`, `analyze_e2.py` | nouveaux | analyses pré-spécifiées ; A2 pour `analyze_e2.py` |
| `experiments/run_sensitivity_v2.py` | nouveau | sensibilité recalculée (N-02) |
| `tools/validate_e1_sample.py`, `validate_e2_sample.py` | nouveaux | validation indépendante (§10) |
| `tools/compare_e1_v1.py`, `exploratory_e1_by_problem.py`, `decompose_v1_ws_coverage.py` | nouveaux | comparaisons v1 et analyse exploratoire A3 |
| `tools/build_nb11.py`, `build_nb12.py`, `build_nb13.py` | nouveaux | notebooks 11, 12, 13 |
| volet historique | nouveaux | voir §5 |
| `tests/test_testability.py` (34), `test_stats_utils.py` (6), `test_integration_v2.py` (4) | nouveaux | voir §10 |
| `requirements.txt` | réécrit | toutes les dépendances importées, versions figées (P1-01) |

**Défauts trouvés et corrigés pendant DM2.**

| Défaut | Détection | Correction | Effet sur les résultats |
|---|---|---|---|
| `efficient_mask` pouvait garder un point dominé à 10⁻¹⁵ près | test de la Proposition 1 sur réalisations aléatoires | tri sur valeurs arrondies et retrait des points battus (§20.5) | corrigé avant toute exécution confirmatoire |
| `delta_w` sans rival (un seul chemin efficace) | échec de la cellule `lay_q0.5_r0.0` | δ_W = 0 sans rival (A1) | une instance recalculée ; aucune autre touchée |
| Sous Windows, le mode pilote se perdait dans les processus fils | essais pilote | drapeau transmis dans les arguments | aucun : constaté avant le gel |
| Sorties du §8.7 manquantes dans `analyze_e2.py` | relecture du protocole | ajoutées (A2) | aucun : sorties supplémentaires |
| H2c : instances où β̂_MY = 0 exclues de la médiane | relecture du code avant lecture des résultats | borne de Clopper–Pearson (A5) | aucune instance concernée dans l'exécution (β̂_MY > 0 partout) |
| C-C : instances non informatives exclues sans variante publiée | relecture du code avant lecture des résultats | variante « non informatif = LR 1 » ajoutée (A6) | sortie supplémentaire |
| Cellules n = 14, densité 0,35 bloquées par des instances de 351 399 à 568 811 chemins | durée anormale | calcul parallèle par répétition, déterminisme vérifié (A4) | aucun : même fonction, mêmes graines |
| **Chemins « jumeaux » et bruit flottant dans les départages d'O-WS et d'O-EPS** | **après lecture des résultats** : indicateur `somme_probas_OWS_ecart_max` = 0,18 | probabilités d'O-WS données au seul jumeau de plus petite suite de sommets ; critères arrondis dans le départage d'O-EPS ; 54 instances recalculées (A7) | publié au §4.10, avec les valeurs d'avant correction |
| Glyphe 𝒫 absent de la police de la figure `e2_alpha_vs_chemins.png` | relecture de la figure | écrit en mathtext | aucun |
| Docker Desktop, lancé pour Neo4j et bloqué, occupait 12 Go de mémoire | erreur mémoire pendant le recalcul A7 | processus arrêtés (ils avaient été lancés pendant cette session ; aucune donnée touchée) | un recalcul interrompu, relancé |

---

## 3. E1 — comparaison d'algorithmes (secondaire)

**Question (Q2).** Si l'on connaissait exactement les gains P, les difficultés D et les coûts C, des méthodes
simples atteindraient-elles le meilleur chemin ? Et qu'est-ce qui rend l'optimum difficile à atteindre ?

**Exécution.**
- 840 instances : 720 dans le plan principal et 120 dans le bloc de robustesse (gains exponentiels, n = 20).
- Deux problèmes par instance, soit 1 680 résolutions PLNE et 20 160 exécutions d'heuristiques.
- Calcul du 2026-12-11, de 18:29 à 20:49, dans un seul processus.
- Fichiers : `results/v2/e1/e1_raw.jsonl` (données brutes) ; analyse dans `results/v2/e1/analysis/`
  (`summary.json`, tables CSV, figure `e1_taux_par_n.png`) ; notebook `notebooks/11_E1_Algorithm_Comparison_v2.ipynb`.

### 3.1 Contrôles préalables

| Contrôle | Valeur | Fichier |
|---|---|---|
| Statut PLNE | **Optimal pour 1 680/1 680** résolutions | `e1_raw.jsonl` |
| Exclusions (§11.1) | **0** | `analysis/summary.json` (`exclusions`) |
| Temps PLNE maximal | 56,7 s pour OP-CD et n = 60 (limite : 60 s) ; 13 résolutions au-delà de 30 s, qui auraient atteint la limite de la v1 ; médiane 0,11 s | `e1_raw.jsonl` |
| Contrainte de difficulté active dans OP-CD | 80,8 % des instances (D* > D(pcc)) | `summary.json` (`D_active_OPCD`) |
| Corrélation réalisée r_emp | moyenne proche de ρ dans toutes les cellules (par exemple 0,898 pour ρ = 0,9 et n = 10) ; forte dispersion à petite taille (écart-type 0,375 pour ρ = 0 et n = 10) | `analysis/correlation_empirique.csv` |

**Lecture.** La référence est bien l'optimum prouvé partout. La limite de 60 s n'a jamais été atteinte, mais de
peu : à n = 60, le PLNE n'est plus « instantané ».

### 3.2 Instances triviales (§20.2)

Une instance est triviale quand l'optimum a le même gain que le plus court chemin (pcc). Toutes les méthodes
partent du pcc : sur ces instances, elles réussissent mécaniquement.

| n | 10 | 15 | 20 | 30 | 40 | 60 | toutes |
|---|---|---|---|---|---|---|---|
| OP-C triviales | 33,3 % | 19,2 % | 24,2 % | 12,5 % | 10,8 % | 7,5 % | **17,9 %** |
| OP-CD triviales | 61,7 % | 39,2 % | 40,8 % | 22,5 % | 28,3 % | 19,2 % | **35,3 %** |

Source : `analysis/trivialite_par_n.csv`.

**Écart avec le pilote.** Le calibrage pilote donnait 20,8 % d'instances OP-CD triviales avec la règle du milieu
(48 instances, graines < 1000). La valeur confirmatoire est de 35,3 %. Le protocole (§17) prévoyait 50 à 75 % à
n = 10 ; la valeur observée est de 61,7 %. Le pilote sous-estimait donc la trivialité globale. Conformément au
§20.2, aucune instance n'a été retirée et aucune règle n'a été modifiée : les résultats sont présentés en trois
strates.

### 3.3 Taux d'optimum

Le taux est la part des instances où la méthode atteint l'optimum prouvé. Pour le recuit, c'est la moyenne sur
10 graines. Les intervalles sont ceux de Wilson à 95 %.

| Strate | Problème | N | Glouton | Recherche locale | Recuit |
|---|---|---|---|---|---|
| globale | OP-C | 720 | 35,8 % [32,4 ; 39,4] | 39,7 % [36,2 ; 43,3] | 52,1 % [48,7 ; 55,7] |
| globale | OP-CD | 720 | 50,3 % [46,6 ; 53,9] | 57,5 % [53,9 ; 61,1] | 69,3 % [66,0 ; 72,5] |
| non triviale | OP-C | 591 | 21,8 % [18,7 ; 25,3] | 26,6 % [23,2 ; 30,3] | 41,7 % [38,0 ; 45,6] |
| non triviale | OP-CD | 466 | 23,2 % [19,6 ; 27,2] | 34,3 % [30,2 ; 38,8] | 52,5 % [48,2 ; 57,0] |
| triviale | les deux | 129 et 254 | 100 % | 100 % | 100 % |

Source : `analysis/summary.json` (`taux`), `analysis/taux_par_methode.csv`.

**Lecture.**
- OP-CD paraît plus facile qu'OP-C en taux global. Une partie de l'écart vient de la trivialité. En global,
  OP-CD dépasse OP-C de 14,5 points pour le glouton, 17,8 pour la recherche locale et 17,1 pour le recuit. Sur
  les instances non triviales, l'écart tombe à 1,4, 7,7 et 10,8 points.
- Le taux baisse avec n pour toutes les méthodes. À n = 60, le recuit n'atteint l'optimum que dans 30,5 % des
  instances OP-C (figure `analysis/e1_taux_par_n.png`).

### 3.4 Comparaisons appariées (famille E1-A, confirmatoire)

Le test est une permutation des signes sur les différences par instance. Pour le glouton et la recherche locale,
qui donnent des issues binaires, il coïncide avec le McNemar exact. La correction de Holm porte sur les 6 tests.
L'effet est la différence moyenne appariée, avec un IC bootstrap à 95 % sur 10 000 rééchantillonnages.

| Problème | A contre B | Différence A − B | IC 95 % | Discordances (A seul ; B seul) | p Holm |
|---|---|---|---|---|---|
| OP-C | glouton – rech. locale | −3,9 pts | [−5,4 ; −2,5] | 0 ; 28 | 3,7·10⁻⁸ |
| OP-C | glouton – recuit | −16,3 pts | [−18,9 ; −13,8] | 1 ; 148 | 2,0·10⁻⁵ |
| OP-C | rech. locale – recuit | −12,4 pts | [−14,7 ; −10,2] | 4 ; 120 | 2,0·10⁻⁵ |
| OP-CD | glouton – rech. locale | −7,2 pts | [−9,2 ; −5,4] | 0 ; 52 | 2,7·10⁻¹⁵ |
| OP-CD | glouton – recuit | −19,0 pts | [−21,8 ; −16,3] | 4 ; 171 | 2,0·10⁻⁵ |
| OP-CD | rech. locale – recuit | −11,8 pts | [−14,1 ; −9,6] | 6 ; 119 | 2,0·10⁻⁵ |

Source : `analysis/E1A_comparaisons_appariees.csv`. Pour les permutations, p plancher = 1/200 001 avant Holm.

**Lecture.**
- Les six différences sont significatives après Holm. Elles dépassent toutes l'effet minimal d'intérêt de
  5 points, sauf glouton contre recherche locale sur OP-C : son IC [−5,4 ; −2,5] chevauche le seuil, et la
  différence est réelle mais petite.
- Aucune comparaison ne conclut à l'équivalence.
- Les discordances 0 contre 28 et 0 contre 52 sont attendues **par construction** : la recherche locale part de
  la solution gloutonne et n'accepte que des améliorations.
- Sur les instances non triviales (secondaire), les écarts sont plus grands : le recuit gagne 19,9 points sur le
  glouton pour OP-C et 29,4 points pour OP-CD (`analysis/E1A_non_triviales_secondaire.csv`).

### 3.5 Facteurs de difficulté (famille E1-B, confirmatoire)

Le modèle est une GEE logistique : une ligne par exécution, une grappe par instance, corrélation de travail
échangeable. Il porte sur le bloc principal, soit 17 280 exécutions.

| Facteur | OR | IC 95 % | p Holm | OR (indépendance) |
|---|---|---|---|---|
| log₂ n (doublement de n) | **0,51** | [0,39 ; 0,66] | 9,2·10⁻⁷ | 0,49 |
| densité (par unité ; voir lecture) | 89 | [5,9 ; 1 349] | 0,0024 | 36 |
| ρ (de 0 à 1) | 1,73 | [0,98 ; 3,04] | **0,058** (non significatif) | 1,54 |
| β (budget, de 0 à 1) | **0,18** | [0,08 ; 0,42] | 2,0·10⁻⁴ | 0,20 |
| OP-CD contre OP-C | **2,26** | [1,94 ; 2,64] | 1,8·10⁻²⁴ | 2,26 |

Source : `analysis/E1B_gee_echangeable.csv`, `analysis/E1B_gee_independance.csv`, `summary.json` (`E1B`).

**Lecture.**
- **Doubler n** divise environ par deux la cote de réussite.
- **Un budget plus large** rend la recherche plus difficile, car l'espace des chemins admissibles est plus grand.
  Passer de β = 0,5 à β = 1 multiplie la cote par 0,18^0,5 ≈ 0,43.
- **La densité** est codée sur son échelle naturelle (0,15 ou 0,30), donc l'OR « par unité » est une
  extrapolation. Passer de 0,15 à 0,30 multiplie la cote par 89^0,15 ≈ 1,96.
- **ρ n'a pas d'effet significatif** après correction. L'estimation est peu précise : l'IC va de 0,98 à 3,04.
- **OP-CD** reste plus « réussi » qu'OP-C à facteurs égaux. Cela reflète en partie sa trivialité plus fréquente.

**Analyse exploratoire par problème (A3).** Le générateur tire D après P, C et le graphe, avec le même flux
aléatoire. Vérification : sur 20 graines, (graphe, C, P) est identique pour ρ = 0 et ρ = 0,9. OP-C est donc
**invariant en ρ par construction**, et l'effet de ρ sur OP-C sert de contrôle placebo.

| Problème | OR de ρ | IC 95 % | p | OR de la densité (par 0,15) |
|---|---|---|---|---|
| OP-C | 1,32 | [0,81 ; 2,15] | 0,26 | 353^0,15 ≈ 2,4 (p < 10⁻⁴) |
| OP-CD | 1,46 | [0,89 ; 2,40] | 0,13 | 0,21^0,15 ≈ 0,79 (p = 0,21) |

Source : `analysis/exploratoire_gee_par_probleme.csv`.

- Le contrôle placebo est satisfait : pour OP-C, l'effet de ρ est compatible avec zéro.
- Pour OP-CD, où ρ change réellement D, l'effet n'est pas non plus significatif. Le plan n'a pas la précision
  voulue pour trancher : l'IC est large.
- L'effet global de la densité vient d'OP-C. Pour OP-CD, il n'est pas significatif et va dans l'autre sens.
  C'est un constat exploratoire, sans explication établie.
- Le modèle secondaire pré-codé, avec l'interaction r_emp × problème, donne un OR d'interaction de 0,99
  (p = 0,96) (`analysis/E1_secondaire_r_emp.csv`). L'effet principal de r_emp (OR 1,97 ; p = 0,017) ne peut pas
  être causal pour OP-C. Il reflète probablement une propriété des P réalisés, car r_emp en dépend.

### 3.6 Écarts, temps, variabilité du recuit

| Mesure | Valeur | Fichier |
|---|---|---|
| Écart relatif médian à l'optimum, OP-C (glouton / rech. locale / recuit) | 26,1 % / 20,3 % / 1,5 % | `analysis/ecarts_relatifs.csv` |
| Écart relatif moyen, OP-C | 29,9 % / 26,4 % / 18,0 % | idem |
| Écart relatif médian, OP-CD | 0 / 0 / 0 (plus de la moitié des instances sont résolues) ; moyennes 17,0 % / 13,2 % / 8,1 % | idem |
| Temps PLNE médian à n = 60 | 2,5 s (OP-C) ; 3,0 s (OP-CD) | `analysis/temps_medians.csv` |
| Temps médian du recuit (une graine) à n = 60 | 0,82 s (OP-C) ; 0,67 s (OP-CD) | idem |
| Recuit : instances où les 10 graines ne sont pas d'accord | 9,4 % des couples (instance, problème) | `summary.json` (`recuit_variabilite`) |
| Recuit : taux moyen, graine 0, meilleure des 10 | 60,7 % ; 59,7 % ; 65,2 % | idem |

**Lecture.**
- Le recuit est meilleur et plus lent ; le PLNE reste rapide jusqu'à n = 60. **Sur cette plage, aucune
  heuristique n'a d'avantage pratique sur la méthode exacte.**
- La variabilité entre graines est réelle : relancer le recuit 10 fois et garder le meilleur résultat ajoute
  4,5 points.
- Les temps ont été mesurés pendant qu'E2 tournait en parallèle. Le rechronométrage à machine plus calme est
  rapporté au §10.

### 3.7 Cas OP-CD à n = 10 et bloc de robustesse

- **OP-CD, n = 10** (N = 120) : 61,7 % d'instances triviales. Le gain médian de l'optimum sur le pcc est nul.
  Sur les 46 instances non triviales, les taux sont de 43,5 % pour le glouton, 60,9 % pour la recherche locale et
  69,6 % pour le recuit. À cette taille, OP-CD apprend donc surtout que le problème est souvent sans enjeu
  (`summary.json`, `cas_OPCD_n10`).
- **Gains exponentiels**, n = 20, 120 instances :
  - OP-C : 35,0 % / 44,2 % / 51,5 %, contre 37,5 % / 40,0 % / 56,2 % avec les gains uniformes à n = 20 ;
  - OP-CD : 60,0 % / 73,3 % / 81,7 %, contre 51,7 % / 60,0 % / 72,7 %.
  
  L'ordre des méthodes est le même. Les niveaux diffèrent de quelques points, sans test confirmatoire
  (`summary.json`, `robustesse`).

### 3.8 Ce qu'E1 apporte à la problématique

E1 répond à la partie algorithmique de Q2. Même avec une information **parfaite**, des règles de décision simples
manquent souvent l'optimum : sur les instances non triviales, le glouton échoue dans 77 % des cas pour OP-C.

Pour la question historique, deux conséquences, à formuler avec prudence :
1. Un itinéraire « raisonnable » n'est pas un indice d'optimalité. Des règles simples produisent des chemins
   proches de l'optimum (écart médian du recuit : 1,5 %) sans l'atteindre.
2. L'écart entre optimum et règle simple dépend fortement de la taille et du budget. Pour une instance
   historique, il n'est donc pas transposable sans connaître ces grandeurs, que les sources ne fournissent pas
   (§5).

---

## 4. E2 — testabilité (principale)

**Question (Q3 : quand un test est-il concluant ? ; sous-questions E2-Q1 à E2-Q6).** Sur des instances où **la vérité est connue**, un test d'optimalité appliqué à un chemin
observé distingue-t-il un décideur qui optimise d'un décideur qui ne le fait pas ? Avec quelle information ? Et
que dit-il des poids du décideur ?

**Vocabulaire.**
- **α** (taux de faux positifs) : probabilité qu'un chemin tiré par un modèle **nul** passe le test. R1 tire un
  chemin uniformément parmi tous les chemins ; R2 avance au hasard, sommet par sommet.
- **β** (puissance) : probabilité qu'un chemin choisi par un **décideur** passe le test. O-WS maximise une somme
  pondérée de poids w aléatoires ; O-EPS maximise P sous des budgets de D et de C ; M-MYOPE choisit à chaque
  sommet le meilleur gain immédiat.
- **LR = β/α** : facteur par lequel l'observation « le chemin passe le test » multiplie la cote en faveur du
  décideur contre le modèle nul. Seuils de Kass et Raftery : 3 (preuve à peine mentionnable en dessous), 20
  (forte), 150 (très forte).
- **T-PE** : le chemin est-il Pareto-efficace ? **T-WS** : est-il optimal pour au moins une somme pondérée à poids
  strictement positifs (« supporté ») ?

**Exécution.**
- 1 440 instances : 990 dans le bloc principal, 360 dans le bloc en couches et 90 dans le bloc de robustesse.
- Calcul du 2026-12-11, de 18:29 à 23:43. Les trois cellules les plus lourdes (n = 14, densité 0,35) ont été
  terminées par un calcul parallèle par répétition (amendement A4). 54 instances ont été recalculées le 2026-12-12
  après la correction A7 (§4.10).
- Incidents du recalcul A7 (2026-12-12), sans effet sur les résultats : une erreur mémoire à 00:16, due à
  Docker Desktop resté bloqué (12 Go), a interrompu deux calculs, relancés ensuite ; un service système occupait
  environ 10 cœurs vers 01:29, et la priorité des trois calculs restants a été relevée ; la machine, sur batterie,
  est passée en veille de 01:47 à 02:14, puis de 02:22 à 07:39, ce qui a suspendu le calcul sans le perdre ;
  après une nouvelle veille à 07:40, elle a redémarré sans arrêt propre à 10:34 (batterie probablement épuisée).
  Seule la reconstruction des groupes de 17 cellules, en cours, a été perdue ; elle a été relancée au point de
  reprise (les lignes d'instances étaient déjà fusionnées sur disque). Journaux :
  `results/v2/e2/correction_A7/log.jsonl`, `surveillance.log`, `veille.log`.
- Fichiers : `results/v2/e2/instances/*.jsonl` (une ligne par instance), `results/v2/e2/groups/*.jsonl`
  (décisions multiples), `results/v2/e2/run_log.jsonl` ; analyse dans `results/v2/e2/analysis/` ; notebook
  `notebooks/12_E2_Testability_Experiment.ipynb`.

### 4.1 Contrôles préalables

| Contrôle | Valeur | Source |
|---|---|---|
| Justesse des verdicts N et D sur toutes les instances : avec les vraies valeurs, qui sont dans la boîte, un chemin jugé N doit être efficace et un chemin jugé D dominé | **0 violation** | `summary.json` (`violations_coherence`) |
| Somme des probabilités de choix d'O-WS égale à 1 | écart maximal 6,7e-16 après A7 (0,18 avant, §4.10) | `summary.json` |
| Énumération | maximum 568 811 chemins (`geo_n14_d0.35_r0.5`, rép. 3), contre 167 206 au pilote ; la limite de 2·10⁶ n'est jamais atteinte | `instances_flat.csv` |
| Instances où α sous incertitude est estimé par échantillon (\|𝒫\| > 5 000) | 206 sur 1 440 | `summary.json` |
| Taux d'acceptation des budgets d'O-EPS | moyenne 0,96, minimum 0,07 | `instances_flat.csv` |
| Les vrais poids sont dans la région compatible de chaque groupe (décisions multiples) | minimum sur les groupes : 1,00 (doit valoir 1) | `summary.json` |
| I2-∞ avec m = 1 et I3 avec κ = 1 décrivent la même information (Cor. 4) et passent par deux codes différents | sorties identiques : **oui** | `incertitude_verdicts.csv` |
| Graphe en couches complet (q = 1) : la marche au hasard y est uniforme, donc R1 = R2 | α_R1 = 0,1526, α_R2 = 0,1526 | `summary.json` (`couches`) |
| Recalcul indépendant d'un échantillon | §10 | `results/v2/validation/` |

### 4.2 Taux de base sous le hasard (E2-Q1)

α pour le test d'efficacité (T-PE) et le test « supporté » (T-WS), information exacte (I0), bloc principal. Chaque
case est la moyenne sur 90 instances (3 valeurs de ρ × 30).

| n | densité | \|𝒫\| médian | longueur moyenne (sommets) | α_R1 T-PE | α_R2 T-PE | α_R1 T-WS | α_R2 T-WS |
|---|---|---|---|---|---|---|---|
| 8 | 0,2 | 8 | 3,9 | 0,830 | 0,857 | 0,580 | 0,625 |
| 8 | 0,35 | 30 | 3,9 | 0,523 | 0,655 | 0,265 | 0,405 |
| 8 | 0,5 | 80 | 4,2 | 0,290 | 0,495 | 0,126 | 0,301 |
| 10 | 0,2 | 22 | 5,1 | 0,677 | 0,730 | 0,339 | 0,430 |
| 10 | 0,35 | 150 | 5,5 | 0,284 | 0,505 | 0,093 | 0,271 |
| 10 | 0,5 | 1 167 | 6,1 | 0,060 | 0,346 | 0,017 | 0,204 |
| 12 | 0,2 | 105 | 6,5 | 0,388 | 0,535 | 0,144 | 0,283 |
| 12 | 0,35 | 2 098 | 7,5 | 0,050 | 0,291 | 0,010 | 0,155 |
| 12 | 0,5 | 23 409 | 8,1 | 0,006 | 0,245 | 0,001 | 0,145 |
| 14 | 0,2 | 523 | 8,2 | 0,161 | 0,399 | 0,036 | 0,197 |
| 14 | 0,35 | 32 105 | 9,4 | 0,007 | 0,230 | 0,001 | 0,136 |
| **toutes** | | **206** | | **0,298** | **0,481** | **0,147** | **0,287** |

Source : `analysis/taux_de_base_par_cellule.csv` (une ligne par cellule et par ρ), figure
`analysis/e2_alpha_vs_chemins.png`.

**Lecture.**
- **Sous le hasard uniforme (R1), un chemin pris au hasard est souvent efficace dans les petits graphes.** À n = 8
  et densité 0,2, 83 % des chemins sont efficaces : le test ne peut rien distinguer. Dans 48 instances du bloc
  principal, **tous** les chemins sont efficaces (α = 1), et une instance n'a qu'un seul chemin.
- α_R1 baisse vite quand le nombre de chemins augmente : il est inférieur à 0,05 dans 30,7 % des instances, et de
  l'ordre de 0,001 au-delà de 100 000 chemins.
- **Sous la marche au hasard (R2), α reste élevé partout.** Il ne descend sous 0,05 que dans **une** instance sur
  990 ; au-delà de 100 000 chemins, sa médiane vaut encore 0,23. Un voyageur qui avance au hasard choisit souvent
  des chemins courts, et les chemins courts sont souvent efficaces, car deux critères sur trois (D et C)
  augmentent avec la longueur.
- T-WS est plus exigeant que T-PE : α est environ divisé par deux, parce qu'une partie des chemins efficaces n'est
  pas supportée (§4.5).

### 4.3 Famille E2-A (confirmatoire)

Trois tests bilatéraux, correction de Holm. Le logit fractionnaire a une ligne par instance et des erreurs-types
robustes (HC0). log|𝒫| est le logarithme népérien du nombre de chemins.

| Hypothèse | Estimation | IC 95 % | p Holm | Verdict |
|---|---|---|---|---|
| **H2a** : α_R1 (T-PE, I0) dépend de log\|𝒫\| (bloc principal, N = 990) | coefficient −0,908 ; doubler \|𝒫\| multiplie la cote de α par **0,53** | [−0,937 ; −0,879] | < 10⁻¹⁵ | **confirmée** |
| **H2a′** : même effet à taille et longueur fixes (bloc en couches, N = 360, de 6 à 256 chemins, tous de 4 sommets intermédiaires) | coefficient −0,677 | [−0,737 ; −0,617] | < 10⁻¹⁵ | **confirmée** |
| **H2b** : α_R1 et α_R2 diffèrent (moyenne appariée de α_R1 − α_R2) | **−0,183** ; α_R1 > α_R2 dans 6,0 % des instances seulement | [−0,191 ; −0,175] | 5,0·10⁻⁶ (plancher de la permutation) | **confirmée** |

Source : `analysis/summary.json` (`E2A`).

**Contrôles de la confusion entre taille et nombre de chemins (§8.7).**
- Corrélation entre log|𝒫| et n : 0,70. Facteurs d'inflation de la variance : 6,6 pour log|𝒫| et 5,3 pour n. La
  colinéarité est réelle mais modérée.
- Modèle ajusté sur n, densité et ρ : le coefficient de log|𝒫| vaut −0,984 [−1,029 ; −0,939]. Il ne diminue pas
  quand on contrôle la taille. À log|𝒫| fixé, n a un petit effet positif (+0,120) et ρ un effet positif (+0,479).
- Le bloc en couches sépare les deux effets par construction. Le nombre de chemins y garde un effet net, plus
  faible (−0,677 au lieu de −0,908).

**Lecture.**
- Le taux de faux positifs de T-PE n'est **pas** une propriété du test : il dépend surtout du nombre d'alternatives.
  Un test d'efficacité appliqué à un réseau dont on ne connaît pas toutes les alternatives n'a donc pas de taux
  d'erreur connu.
- Le choix du modèle nul compte autant que le test. Le même chemin efficace est un indice bien plus faible contre
  une marche au hasard (R2) que contre un tirage uniforme (R1). La règle du §8.3 s'applique : un résultat qui ne
  tient que contre R1 est signalé comme tel.
- ρ élevé (valeur et difficulté corrélées) augmente α : quand les lieux précieux sont aussi les plus difficiles,
  les critères s'opposent davantage, et plus de chemins sont efficaces.

### 4.4 Les tests séparent-ils les modèles de décision ? (E2-Q2)

LR = β/α en information exacte (I0), bloc principal (990 instances, aucune non informative). Le « LR d'un échec »
est la médiane de (1 − β)/(1 − α) : la valeur probante de l'observation « le chemin **ne passe pas** le test ».

| Test | Décideur | contre | LR médian | LR ≥ 3 | LR ≥ 20 | LR ≥ 150 | LR d'un échec (médiane) |
|---|---|---|---|---|---|---|---|
| T-PE | O-WS | R1 | **5,63** | 63,6 % | 30,7 % | 12,8 % | 0,00 |
| T-PE | O-WS | R2 | **2,31** | 34,2 % | 0,1 % | 0,0 % | 0,00 |
| T-PE | O-EPS | R1 | **5,63** | 63,7 % | 30,7 % | 12,8 % | 0,00 |
| T-PE | O-EPS | R2 | **2,31** | 34,2 % | 0,1 % | 0,0 % | 0,00 |
| T-PE | M-MYOPE | R1 | **4,10** | 57,1 % | 24,7 % | 7,3 % | 0,31 |
| T-PE | M-MYOPE | R2 | **1,65** | 12,4 % | 0,0 % | 0,0 % | 0,42 |
| T-WS | O-WS | R1 | **18,52** | 84,4 % | 49,4 % | 24,7 % | 0,00 |
| T-WS | O-WS | R2 | **4,30** | 69,2 % | 2,9 % | 0,0 % | 0,00 |
| T-WS | O-EPS | R1 | **11,35** | 76,4 % | 40,2 % | 19,9 % | 0,45 |
| T-WS | O-EPS | R2 | **2,51** | 37,8 % | 0,2 % | 0,0 % | 0,54 |
| T-WS | M-MYOPE | R1 | **9,48** | 74,1 % | 38,2 % | 17,8 % | 0,46 |
| T-WS | M-MYOPE | R2 | **2,19** | 31,3 % | 0,3 % | 0,0 % | 0,56 |

Source : `analysis/summary.json` (`LR_I0_principal`), `analysis/LR_TPE_OWS_R1_par_cellule.csv` (par cellule).

| Hypothèse d'estimation | Estimation | IC simultané 97,5 % | Règle | Verdict |
|---|---|---|---|---|
| **H2c** : T-PE sépare mal l'optimisation globale (O-WS) de l'optimisation myope | LR(O-WS contre M-MYOPE) médian = **1,29** | [1,26 ; 1,34] | retenue si borne haute < 3 | **retenue** |
| **H2d** : T-WS rejette une part non négligeable des choix d'O-EPS | 1 − β_EPS(T-WS) = **0,383** | [0,372 ; 0,395] | retenue si borne basse > 0,05 | **retenue** |

**Lecture.**
- **Contre le hasard uniforme (R1)**, observer un chemin efficace est un indice positif mais modeste : LR médian
  5,63, et une preuve « forte » (LR ≥ 20) dans 30,7 % des instances
  seulement.
- **Contre la marche au hasard (R2)**, le même indice est négligeable : LR médian
  2,31, sous le seuil de 3 ; LR ≥ 20 dans 0,1 % des instances.
- **Le décideur myope passe presque aussi bien que l'optimisateur.** Il choisit un chemin efficace dans
  75,3 % des cas en moyenne, et son LR contre R1 vaut 4,10 en médiane. H2c est retenue :
  LR(O-WS contre M-MYOPE) vaut 1,29. **Un chemin efficace n'est donc pas un indice d'optimisation
  globale** : une règle locale, sans anticipation, produit le même signal.
- **T-WS est plus discriminant contre le hasard** (LR médian 18,52 contre R1,
  4,30 contre R2), **mais il rejette à tort un vrai optimisateur** : H2d est retenue,
  38,3 % des choix d'O-EPS, qui optimise sous budgets, ne sont pas supportés. T-PE est trop indulgent, T-WS
  trop strict : aucun des deux ne caractérise « l'optimisation » sans préciser le modèle de décision.
- **Le seul verdict net est la réfutation.** O-WS choisit toujours un chemin supporté, donc efficace : un échec de
  T-PE ou de T-WS a un LR nul contre lui. Un chemin dominé **exclut** l'optimisateur à somme pondérée, alors qu'un
  chemin efficace ne le confirme pas. Pour M-MYOPE, un échec n'a pas cette force (LR d'un échec
  0,31 contre R1).

### 4.5 Identifiabilité des poids (E2-Q3)

| Mesure | Valeur | Source |
|---|---|---|
| Chemins efficaces dont la région W est vide (efficaces mais non supportés) | 49 389 sur 65 873 (75,0 %) | `summary.json` |
| Régions de dimension pleine (surface) / segment / point | 16 483 / 1 / 0 | idem |
| Choix d'O-EPS tombant sur un chemin non supporté (tous blocs) | 34,9 % | idem |
| Aire médiane de la région du choix d'O-WS (k = 1) | **0,576** du triangle des poids | idem (`aire_mediane_k1`) |
| Aire attendue Σ p² (médiane par instance), par n = 8 / 10 / 12 / 14 | 0,381 ; 0,436 / 0,395 / 0,349 / 0,328 | idem |
| Diamètre attendu de la région (médiane) | 1,073 (diamètre du triangle : 1,414) | idem |
| AUC de δ_W (secondaire) : O-WS / O-EPS / M-MYOPE contre R1 | 0,873 / 0,790 / 0,777 | idem |
| idem contre R2 | 0,836 / 0,737 / 0,728 | idem |

**Lecture.**
- **Une seule décision apprend peu sur les préférences.** En médiane, le chemin choisi par O-WS reste optimal pour
  58 % des jeux de poids possibles. Savoir quel chemin a été pris ne dit presque pas ce que le décideur
  privilégiait.
- **Les trois quarts des chemins efficaces ne sont explicables par aucune somme pondérée.** Un décideur à budgets
  les choisit pourtant souvent (H2d). Lire un choix historique comme « le résultat d'une pondération » est donc une
  hypothèse forte, pas une conséquence de l'efficacité.
- Le score continu δ_W, qui mesure de combien un chemin manque l'optimalité pondérée, sépare mieux que le test
  binaire (AUC de 0,87 contre R1). Il exige pourtant la même information complète.

### 4.6 Effet de l'information disponible (E2-Q4)

Bloc principal. « nec » : jugé nécessairement efficace (N) ; « pos » : jugé possiblement efficace (N ou P). LR
nec : médiane sur les instances informatives ; « non inf. » : instances où aucun chemin n'est jugé N (α = β = 0) ;
« LR nec (A6) » : médiane en comptant une instance non informative comme LR = 1.

| Scénario | α_R1 pos | α_R1 nec | β_O-WS nec | β_M-MYOPE nec | β_O-EPS nec | LR nec médian | non inf. | LR nec (A6) | LR pos médian |
|---|---|---|---|---|---|---|---|---|---|
| I1, ε = 0,05 | 0,401 | 0,218 | **0,891** | 0,644 | 0,778 | 11,1 | 0 | 11,1 | 2,94 |
| I1, ε = 0,1 | 0,502 | 0,165 | **0,795** | 0,537 | 0,578 | 21,1 | 1 | 21,1 | 2,01 |
| I1, ε = 0,2 | 0,685 | 0,106 | **0,624** | 0,390 | 0,363 | 39,1 | 34 | 32,0 | 1,32 |
| I1, ε = 0,3 | 0,827 | 0,077 | **0,494** | 0,292 | 0,255 | 42,0 | 139 | 18,1 | 1,10 |
| I1, ε = 0,5 | 0,965 | 0,052 | **0,349** | 0,202 | 0,159 | 46,9 | 290 | 3,6 | 1,00 |
| I2-b, m = 0,25 | 0,386 | 0,146 | **0,831** | 0,483 | 0,509 | 23,1 | 0 | 23,1 | 3,04 |
| I2-b, m = 0,5 | 0,441 | 0,115 | **0,765** | 0,403 | 0,405 | 32,5 | 0 | 32,5 | 2,42 |
| I2-b, m = 0,75 | 0,475 | 0,096 | **0,718** | 0,355 | 0,348 | 40,8 | 0 | 40,8 | 2,15 |
| I2-b, m = 1,0 | 0,479 | 0,091 | **0,703** | 0,341 | 0,332 | 42,4 | 0 | 42,4 | 2,11 |
| I2-∞, m = 0,25 | 0,388 | 0,095 | **0,650** | 0,368 | 0,366 | 43,5 | 2 | 43,4 | 3,02 |
| I2-∞, m = 0,5 | 0,441 | 0,064 | **0,583** | 0,302 | 0,284 | 65,4 | 6 | 61,8 | 2,42 |
| I2-∞, m = 0,75 | 0,475 | 0,038 | **0,541** | 0,252 | 0,225 | 74,3 | 8 | 73,1 | 2,15 |
| I2-∞, m = 1,0 | 0,479 | 0,029 | **0,525** | 0,228 | 0,199 | 85,1 | 11 | 80,6 | 2,11 |
| I3, κ = 1,0 | 0,479 | 0,029 | **0,525** | 0,228 | 0,199 | 85,1 | 11 | 80,6 | 2,11 |
| I3, κ = 1,25 | 0,614 | 0,022 | **0,358** | 0,174 | 0,155 | 74,8 | 303 | 8,7 | 1,47 |
| I3, κ = 1,5 | 0,729 | 0,018 | **0,265** | 0,144 | 0,124 | 78,7 | 448 | 1,0 | 1,23 |
| I3, κ = 2,0 | 0,872 | 0,012 | **0,157** | 0,098 | 0,083 | 48,2 | 602 | 1,0 | 1,05 |

Source : `analysis/incertitude_verdicts.csv` (tous blocs), figure `analysis/e2_verdicts_incertitude.png`.

**Lecture.**
- **Précision (I1).** La part des choix d'O-WS reconnus comme nécessairement efficaces passe de
  0,891 à ε = 0,05 à 0,795 à ε = 0,1, puis
  0,349 à ε = 0,5. Condition C-B : **ε ≤ 0,05** pour reconnaître au moins 80 % des choix
  optimaux. Le seuil se situe entre 5 et 10 % d'erreur relative, sur **tous** les paramètres.
- **Le verdict « possible » perd toute valeur.** La part des chemins aléatoires jugés possiblement efficaces monte
  de 0,401 (ε = 0,05) à 0,965 (ε = 0,5), et le LR
  correspondant tombe à 1,00 en médiane : avec des données imprécises, « on ne peut pas exclure qu'il
  soit optimal » est vrai de presque tout chemin.
- **Données manquantes non bornées (I2-∞).** β_O-WS nec baisse de 0,650 (m = 0,25) à
  0,525 (m = 1), mais α baisse plus vite : le LR médian reste au-dessus de 3 pour tout m, donc
  **C-C = 1,00** (sensibilité A6 : 1,00).
- **Mais à m = 1, ce LR ne mesure plus un compromis.** Quand P et D sont totalement inconnus, le Corollaire 4 dit
  qu'un chemin est nécessairement efficace si et seulement s'il est le moins coûteux (à des réordonnancements de
  ses sommets près). β_O-WS nec = 0,525 est donc la part des choix d'O-WS qui tombent sur le
  chemin le moins cher, et α_R1 nec = 0,029 la probabilité que le hasard y tombe. Un
  « plus-court-cheministe », qui ignore valeur et difficulté, aurait β = 1 et un LR encore plus élevé. C-C est
  **remplie mais dégénérée** : elle ne dit pas qu'un compromis entre valeur, difficulté et coût est testable sans
  P et D. Ce point n'était pas anticipé par le protocole ; la définition gelée de C-C est gardée et sa limite est
  publiée (décision D-a, §12).
- **Données bornées (I2-b, [1, 10]).** Connaître le domaine des valeurs manquantes fait reconnaître plus de choix
  optimaux (β_O-WS nec de 0,831 à 0,703, contre 0,650 à
  0,525 sans borne), mais aussi plus de chemins aléatoires (α_R1 nec de 0,146 à
  0,091, contre 0,095 à 0,029) : le LR médian est plus faible
  (23,1 à 42,4, contre 43,5 à 85,1).
- **Coût connu par une borne basse (I3).** Avec κ = 2, seuls 15,7 % des choix d'O-WS restent jugés N, et
  602 instances sur 990 deviennent non informatives ; la sensibilité A6 donne alors un LR médian de
  1,0, c'est-à-dire aucune preuve.
- **T-WS sous incertitude** (secondaire, instances de |𝒫| ≤ 5 000, tous blocs) : la part des choix d'O-WS
  nécessairement supportés tombe à 0,574 dès ε = 0,1 et
  0,311 à ε = 0,3 (`summary.json`, `TWS_incertitude`).

### 4.7 Effet de la structure (E2-Q5)

| Facteur | Constat | Source |
|---|---|---|
| Taille n et densité | α_R1 (T-PE) passe de 0,548 à n = 8 à 0,084 à n = 14, et de 0,514 à densité 0,2 à 0,119 à densité 0,5. Ces deux facteurs agissent surtout à travers le nombre de chemins (§4.3). | `taux_de_base_par_cellule.csv` |
| Nombre de chemins à longueur fixe (couches) | q = 0,3 / 0,5 / 0,75 / 1 donne 15 / 38 / 100 / 256 chemins médians et α_R1 = 0,558 / 0,375 / 0,258 / 0,153. À q = 1, le graphe en couches est complet : R1 et R2 coïncident exactement (α_R1 = α_R2 = 0,153), ce qui contrôle le calcul des probabilités de R2. | `summary.json` (`couches`) |
| Corrélation ρ entre valeur et difficulté | α_R1 (T-PE) = 0,278 / 0,279 / 0,336 pour ρ = 0 / 0,5 / 0,9 ; α_R1 (T-WS) ne bouge pas (0,150 / 0,139 / 0,151). Corrélation réalisée r_emp proche de ρ en moyenne, mais très dispersée à n = 8 (écart-type 0,47 pour ρ = 0). | `summary.json` (`effet_rho`, `r_emp_vs_rho`) |
| Loi des gains (robustesse, n = 12, densité 0,35) | α_R1 (T-PE) = 0,045 / 0,036 / 0,050 avec des gains exponentiels, contre 0,038 / 0,049 / 0,063 avec des gains uniformes. Même ordre de grandeur ; aucun test confirmatoire. | `summary.json` (`robustesse_exp_vs_unif`) |

**Lecture.** La structure qui compte est le **nombre d'alternatives**, et, contre R2, la propension des chemins
courts à être efficaces. La loi des gains et la corrélation ρ modifient peu les taux de base.

### 4.8 Plusieurs décisions (E2-Q6)

k instances indépendantes du même bloc, décidées avec les **mêmes** poids (O-WS, M-MYOPE) ou les mêmes quantiles de
budget (O-EPS) ; 200 tirages par groupe.

| k | groupes | aire médiane de ∩W | diamètre médian | β conjoint (N à ε = 0,2) | produit des β | groupes cohérents avec une somme pondérée commune : M-MYOPE / O-EPS / R1 |
|---|---|---|---|---|---|---|
| 1 | 990 instances | 0,576 | — | — | — | — |
| 2 | 495 | **0,231** | 1,062 | 0,469 | 0,399 | 31,6 % / 34,8 % / 2,8 % |
| 4 | 231 | **0,096** | 0,656 | 0,291 | 0,176 | 10,9 % / 17,6 % / 0,2 % |
| 8 | 99 | **0,039** | 0,435 | 0,106 | 0,046 | 1,7 % / 10,1 % / 0,0 % |

Source : `analysis/decisions_multiples.csv`, figure `analysis/e2_aire_vs_k.png`.

**Lecture.**
- **C-D = 4** : il faut 4 décisions indépendantes de mêmes préférences pour que l'aire médiane
  de la région compatible tombe sous 10 % du triangle des poids.
- Plusieurs décisions servent aussi à **détecter un décideur qui n'optimise pas une somme pondérée** : avec k = 8,
  seuls 1,7 % des groupes de choix myopes et 10,1 % des groupes de choix à budgets restent explicables par une
  même pondération ; aucun groupe de choix au hasard (0,0 %). C'est le levier le plus puissant d'E2.
- Les verdicts N de décisions successives ne sont pas indépendants : β conjoint − produit des β =
  0,081 [0,073 ; 0,089]. Multiplier les LR de décisions séparées surestimerait la preuve.
- Ce levier exige des décisions **indépendantes** prises avec des préférences **stables**. Historiquement, ce sont
  les lignes K, U et W de la matrice : non vérifiables (§5.6).

### 4.9 Conditions minimales (sortie d'E2, entrée de Q4)

| Condition | Définition (protocole §8.8) | Valeur | Remarque |
|---|---|---|---|
| **C-A** contre R1 | plus petit \|𝒫\| tel que α_R1 prédit ≤ 0,05 | **1 101 chemins** | dans le domaine observé (31,8 % des instances principales au-delà) |
| C-A contre R2 | idem pour α_R2 | 1 453 146 chemins | **extrapolation** : au-delà du maximum observé (568 811) ; une seule instance sur 990 a α_R2 ≤ 0,05 |
| **C-B** | plus grand ε avec ≥ 80 % des choix d'O-WS jugés N | **ε = 0,05** | à ε = 0,1 : 79,5 % |
| **C-C** | plus grand m avec LR(T-PE-nec ; O-WS contre R1) médian ≥ 3 | **m = 1,00** (A6 : 1,00) | remplie mais **dégénérée** à m = 1 (test du seul coût, §4.6) |
| **C-D** | plus petit k avec aire médiane de ∩W ≤ 10 % | **k = 4** | décisions indépendantes, mêmes poids : borne optimiste |

### 4.10 Effet de l'amendement A7

- **Détection.** Dans le résumé de l'analyse confirmatoire, l'indicateur de cohérence `somme_probas_OWS_ecart_max`
  valait 0,18 : dans 16 instances, la somme des probabilités de choix d'O-WS dépassait 1. Le défaut a été vu
  **après** la lecture des résultats.
- **Cause.** Les données d'entrée sont arrondies, donc deux chemins distincts peuvent avoir exactement les mêmes
  critères (« jumeaux »). Leur région W, identique, était comptée deux fois. Le même bruit flottant (10⁻¹⁴) tranchait
  aussi le départage lexicographique d'O-EPS quand deux chemins efficaces avaient le même P en décimal.
- **Correction.** Elle applique les règles écrites au protocole (§8.3) : pour O-WS, la plus petite suite de sommets ;
  pour O-EPS, « max P, puis min D, puis min C, puis plus petit indice » sur des critères arrondis à 10⁻⁷.
- **Portée.** 38 instances ont des jumeaux efficaces ; 22 instances ont des choix d'O-EPS modifiés
  (242 tirages sur 1 440 000). Les 54 instances concernées ont été recalculées avec la même fonction et les mêmes
  graines (`tools/correct_e2_twins.py`), et les groupes de leurs cellules refaits.
- **Contrôle.** Comparaison champ par champ des 54 lignes : **0 écart** hors des
  grandeurs qui dépendent d'O-WS ou d'O-EPS (`correction_A7/comparaison.json`).
- **Effet sur le résumé.** 80 valeurs changent (`correction_A7/effet_A7_resume.csv`). Les plus grands écarts :

| Valeur | Avant A7 | Après A7 |
|---|---|---|
| `somme_probas_OWS_ecart_max` | 0,1836 | 6,7·10⁻¹⁶ |
| `incertitude.I2b_m0.5.principal.LR_nec_mediane` | 32,6257 | 32,4630 |
| `incertitude.I2b_m0.75.principal.LR_nec_mediane` | 40,9041 | 40,7972 |
| `incertitude.I2b_m0.25.principal.LR_nec_mediane` | 23,1394 | 23,1145 |
| `LR_I0_principal.T-WS_OWS_vs_R2.mediane` | 4,3152 | 4,3044 |
| `H2c.ic975.1` | 1,3459 | 1,3405 |
| `H2c.mediane` | 1,2962 | 1,2945 |
| `H2c.ic975.0` | 1,2579 | 1,2563 |

- **Conclusions.** H2c, H2d, C-A, C-B, C-C et C-D sont **identiques** avant et après A7.
  H2a, H2a′ et H2b ne dépendent pas des décideurs et ne pouvaient pas changer.

### 4.11 Ce qu'E2 apporte à la problématique

E2 répond à Q3 sur des instances où la vérité est connue :
1. **Un chemin efficace est un indice faible d'optimisation.** Sa force dépend du nombre d'alternatives et du
   modèle de hasard. Contre une marche au hasard, elle est négligeable (LR médian
   2,31).
2. **L'efficacité ne distingue pas l'optimisation globale d'une règle myope** (H2c). Le test « supporté » rejette
   38,3 % des choix d'un optimisateur sous budgets (H2d). « Optimal » n'a de sens testable qu'une fois le modèle
   de décision fixé.
3. **La réfutation est plus facile que la confirmation** : un chemin dominé exclut l'optimisateur à somme
   pondérée.
4. **Le test exige une information que la précision seule ne remplace pas** : toutes les alternatives (C-A), des
   valeurs à 5 % près (C-B), au moins 4 décisions indépendantes (C-D). Sans P ni D, il ne teste plus que le coût
   (C-C dégénérée).

Ces conditions sont confrontées aux sources au §5.6.

---

## 5. Volet historique : disponibilité de l'information

**Questions (Q1 et Q4).** Que documentent les sources ? Fournissent-elles l'information qu'un test d'optimalité exige ?
Ces exigences sont les conditions C-A à C-D tirées d'E2 (§4) et les hypothèses H1 à H5 de la Proposition 1.

**Méthode.**
1. Repérage **automatique** des mentions chiffrées (distances, durées, pertes, butin) dans Arrien. Le texte
   utilisé est la traduction de Chinnock (Gutenberg n° 46976), découpée en 205 chapitres.
2. **Lecture individuelle** de chaque mention, avec un verdict de portée.
3. Même démarche pour Diodore XVII et la *Vie d'Alexandre* de Plutarque.
4. Matrice de disponibilité : une ligne par condition, et un seul statut parmi six (disponible, manquant,
   incertain, contradictoire, non identifiable, non vérifiable).

**Règles suivies :**
- une absence de mention n'est jamais traitée comme une valeur nulle ;
- une succession narrative n'est jamais traitée comme une route attestée ;
- aucune valeur n'est attribuée à une ville.

**Fichiers.**
- Programmes : `src/preprocessing/arrian_segments.py`, `tools/extract_segment_candidates.py`,
  `tools/verified_segment_observations.py`, `tools/cross_source_candidates.py`, `tools/verified_cross_source.py`,
  `src/graphs/availability.py`, `tools/build_availability.py`.
- Notebook : `notebooks/13_Historical_Information_Availability.ipynb`.

### 5.1 Ce que mesurent les mentions chiffrées d'Arrien

137 mentions ont été repérées automatiquement (`Data/interim/segment_candidates.csv`). Les 137 verdicts de
lecture sont dans `Data/metadata/verified_segment_observations.csv`.

| Portée | Nombre | Portée | Nombre |
|---|---|---|---|
| doublon d'une autre mention | 34 | pertes adverses | 5 |
| hors sujet (discours, argent, autre époque) | 33 | expédition d'un détachement | 5 |
| dimension locale (largeur d'un fleuve, distance d'un camp) | 20 | pertes propres | 4 |
| portion de trajet | 13 | butin | 2 |
| séjour | 8 | divergence entre auteurs | 2 |
| hors du corpus des 25 événements | 6 | valeur contestée | 2 |
| durée d'un événement (siège, traversée) | 2 | **segment complet entre deux événements** | **1** |

**Lecture.** Seule une mention sur 137 mesure un segment complet entre deux événements consécutifs : Babylone →
Suse, 20 jours (Arrien 3.16). Le repérage automatique surestimait donc fortement l'information utile. C'est ce
qui justifie la lecture individuelle.

### 5.2 Confrontation avec Diodore et Plutarque

23 mentions ont été repérées et lues (`Data/metadata/verified_cross_source_observations.csv`). Elles se
répartissent ainsi :
- 8 hors sujet ;
- 5 portions de trajet ;
- 4 durées d'événement ;
- 3 dimensions locales ;
- 2 doublons ;
- 1 séjour.

| Constat | Détail |
|---|---|
| Concordances | Tyr : 7 mois de siège (Diodore XVII.46 et Plutarque ; Arrien ne chiffre pas) ; Gédrosie : 60 jours (Arrien 6.24 et Plutarque, avec un cadrage géographique différent) |
| Portions nouvelles | Suse → Tigre, 4 jours (Diodore XVII.67) ; 4 jours, 7 jours de séjour, puis 3 jours (Diodore XVII.110) ; 7 jours en Carmanie (Plutarque) |
| Fausse divergence écartée | 16 jours (Diodore XVII.83) et 10 jours (Arrien 4.22) portent sur deux traversées différentes du Caucase. Une comparaison automatique les aurait déclarées contradictoires. |

### 5.3 Couverture des 24 segments narratifs

Source : `Data/processed/segment_information_coverage.csv`.
- **Coût complet** documenté : **1 segment sur 24**.
- **Portions** de trajet seulement : 8 sur 24.
- **Rien** : 15 sur 24.
- **Difficulté** (pertes propres, durées de siège ou de traversée) : au moins une observation chiffrée pour 7
  événements sur 25, de natures hétérogènes.
- **Valeur** (butin chiffré) : 2 événements sur 25.

### 5.4 Matrice de disponibilité

Source : `Data/processed/availability_matrix.csv`.

| Code | Condition | Statut | Constat principal |
|---|---|---|---|
| G | ensemble des itinéraires possibles connu | **non identifiable** | aucune mention ne décrit de façon chiffrée un itinéraire non emprunté |
| C-seg | coût de chaque segment suivi | **manquant** | 1/24 complet, 8/24 partiels, 15/24 rien |
| C-alt | coût des alternatives | **manquant** | 0 observation |
| C-unit | unités commensurables | **incertain** | jours et stades coexistent ; la conversion exige une vitesse de marche non documentée |
| D | difficulté par événement | **manquant** | 7/25 avec au moins une valeur, de natures hétérogènes |
| P | valeur par événement | **non identifiable** | butin chiffré pour 2/25 ; la notion de « valeur » pour Alexandre n'est pas définie par les sources |
| B | bornes d'incertitude | **manquant** | valeurs qualifiées par « about », « said », « some say », sans bornes |
| X | cohérence entre sources | **contradictoire** | Gaugamèles–Arbèles : 600 ou 500 stades ; pertes adverses « said » ; concordances et fausse divergence en §5.2 |
| K | décisions indépendantes | **non vérifiable** | 24 segments séquentiels : l'information du décideur évolue |
| U | un seul décideur et un seul chemin | **non vérifiable** | armée souvent divisée (colonnes, détachements, flotte) |
| H1 | additivité des critères | **non vérifiable** | séjours, franchissements et pertes ne s'additionnent pas de façon établie |
| W | modèle de décision | **non vérifiable** | aucune source ne permet de tester une somme pondérée, des budgets ou une règle myope |

**Aucune condition n'a le statut « disponible ».**

### 5.5 Neo4j

L'import est écrit dans `src/graphs/availability.py`. Il est **non destructif** : uniquement des `MERGE`, et de
nouveaux libellés `Passage`, `VerifiedObservation`, `NarrativeSegment` et `TestabilityCondition`. Les requêtes de
provenance sont prêtes (`PROVENANCE_QUERIES`).

**Il n'a pas pu être exécuté.**
- Docker Desktop ne démarre pas : « Docker Desktop is unable to start ».
- `wsl -l -v` répond qu'aucune distribution WSL n'est installée. La distribution interne de Docker Desktop
  n'existe donc plus.
- Le conteneur `ro-neo4j` est inaccessible, et la connexion au port 7687 est refusée.

Réparer Docker demanderait une réinitialisation, qui pourrait effacer les données du conteneur. Elle n'a pas été
faite, conformément à la consigne de ne rien modifier de façon destructive.

L'échec est consigné dans `Data/processed/availability_neo4j_check.json`. L'import se relance avec
`python tools/build_availability.py` dès que le serveur répond. La matrice ne dépend pas de Neo4j : elle est
calculée à partir des CSV vérifiés.

### 5.6 Confrontation : les conditions d'E2 face aux sources (Q4)

Chaque condition minimale d'E2 (§4.9) demande une information précise. On regarde, dans la matrice du §5.4, si
cette information existe pour la campagne.

| Condition (E2) | Ce qu'elle exige | Lignes de la matrice | Statut dans les sources | Conclusion |
|---|---|---|---|---|
| **C-A** alternatives : au moins ≈ 1 100 chemins possibles pour que α_R1 ≤ 0,05 (contre R2 : aucun nombre atteint dans le domaine étudié) | connaître l'ensemble 𝒫 des itinéraires possibles, pour calculer α | G, C-alt | non identifiable ; manquant (0 observation) | **non évaluable** : sans 𝒫, α est inconnu |
| **C-B** précision : erreur relative ε ≤ 0,05 sur P, D et C (à ε = 0,1, moins de 80 % des choix optimaux sont reconnus) | P, D et C mesurés à 5 % près, pour le chemin suivi **et** ses alternatives | C-seg, C-alt, D, P, B | manquant ; manquant ; manquant ; non identifiable ; manquant (aucune borne) | **non satisfaite** |
| **C-C** données manquantes : la condition est remplie jusqu'à m = 1, mais à m = 1 le test ne porte plus que sur le coût (Cor. 4, §4.6) | au minimum, le coût C de **toutes** les alternatives, pour savoir si le chemin suivi était le moins cher | C-seg, C-alt, C-unit | manquant ; manquant ; incertain | **non satisfaite**, même dans sa version dégénérée |
| **C-D** décisions : au moins k = 4 décisions indépendantes, de mêmes préférences, pour que l'aire médiane de la région compatible soit ≤ 10 % | plusieurs choix indépendants d'un même décideur stable | K, U, W | non vérifiable (×3) | **non vérifiable** |
| Hypothèses du modèle (H1–H5) | additivité, un seul chemin, un seul décideur | H1, U | non vérifiable | **non vérifiables** |

**Lecture.**
- **Aucune** des conditions n'est satisfaite par les sources lues. Ce n'est pas une affaire de nombre de
  chiffres : la condition la plus contraignante, C-A, exige de connaître les itinéraires **non suivis**, et les
  récits n'en parlent presque jamais (0 observation chiffrée d'une alternative).
- Même si C-A était levée, E2 montre qu'un test passé ne prouverait pas l'optimisation : sous information
  parfaite, T-PE ne distingue pas un optimisateur d'un décideur myope (H2c, §4.4).
- **Conclusion pour la problématique :** dans l'état des sources lues, l'hypothèse « l'itinéraire résulte d'un
  compromis optimal entre valeur, difficulté et coût » n'est **ni confirmée ni réfutée** ; elle est **non
  testable** avec ces données. C'est un constat sur l'information disponible, pas un jugement sur Alexandre.
- Cette conclusion dépend des sources lues (Arrien en traduction, Diodore XVII, Plutarque). Quinte-Curce n'a pas
  été obtenu (§9).

---

## 6. Hypothèses : confirmées, réfutées, non concluantes

Verdicts des hypothèses **confirmatoires** déclarées au protocole (§7.1, §8.1), avec leur règle de décision.
« Confirmée » signifie que l'hypothèse nulle est rejetée après correction de Holm (familles) ou que la règle
d'estimation est satisfaite (H2c, H2d).

| Famille | Hypothèse | Résultat | Verdict | Section |
|---|---|---|---|---|
| E1-A (Holm, 6 tests) | les taux d'optimum diffèrent entre heuristiques, pour chaque paire et chaque problème | 6 différences sur 6 significatives ; aucune équivalence | **confirmée** (6/6) | §3.4 |
| E1-B (Holm, 5 tests) | effet de log₂ n | OR 0,51 par doublement | **confirmée** | §3.5 |
| E1-B | effet de la densité | OR 89 par unité (×1,96 de 0,15 à 0,30) | **confirmée** | §3.5 |
| E1-B | effet de ρ | OR 1,73 [0,98 ; 3,04], p Holm 0,058 | **non confirmée** (non concluante : IC large) | §3.5 |
| E1-B | effet du budget β | OR 0,18 | **confirmée** | §3.5 |
| E1-B | effet du problème (OP-CD contre OP-C) | OR 2,26 | **confirmée** | §3.5 |
| E2-A (Holm, 3 tests) | H2a : α_R1 dépend de log\|𝒫\| | coefficient −0,908 [−0,937 ; −0,879] | **confirmée** | §4.3 |
| E2-A | H2a′ : idem à taille et longueur fixes | coefficient −0,677 [−0,737 ; −0,617] | **confirmée** | §4.3 |
| E2-A | H2b : α_R1 ≠ α_R2 | différence −0,183 [−0,191 ; −0,175] | **confirmée** | §4.3 |
| Estimation | H2c : T-PE sépare mal O-WS de M-MYOPE | LR médian 1,29 [1,26 ; 1,34] < 3 | **retenue** | §4.4 |
| Estimation | H2d : T-WS rejette > 5 % des choix d'O-EPS | 0,383 [0,372 ; 0,395] | **retenue** | §4.4 |
| Grandeur à estimer (ex-H2e) | l'aire de ∩W décroît avec k | k* = 4 pour une aire médiane ≤ 10 % | estimée (conséquence mathématique, non testée) | §4.8 |
| Grandeur à estimer (ex-H2f) | sous I3, presque tout chemin est possible | α_R1 pos = 0,479 (κ = 1) à 0,872 (κ = 2) | estimée : « presque tout » seulement pour κ = 2 | §4.6 |

**Hypothèses secondaires (exploratoires, sans correction de multiplicité).**
- E1 : ρ n'agit pas sur OP-C (placebo) : OR 1,32 [0,81 ; 2,15], compatible avec l'absence d'effet (§3.5, A3).
- E1 : la variabilité du recuit entre graines est réelle : 9,4 % des couples en désaccord (§3.6).
- E1 : gains exponentiels : même ordre des méthodes (§3.7).
- E2 : gains exponentiels : mêmes ordres de grandeur pour α (§4.7).
- E2 : δ_W sépare mieux que le test binaire (AUC 0,87 contre R1) (§4.5).

**Aucune hypothèse n'a été réfutée au sens strict** : les seules non confirmées (effet de ρ en E1-B) sont non
concluantes, avec des IC qui incluent à la fois l'absence d'effet et des effets notables.

---

## 7. Différences avec la v1

### 7.1 Conclusions v1 : statut après DM2

| Conclusion v1 | Statut | Justification | Source |
|---|---|---|---|
| « Recuit > recherche locale > glouton » | **maintenue, précisée** | vraie pour les deux problèmes ; 6 comparaisons significatives après Holm (§3.4) ; recherche locale ≥ glouton par construction ; l'écart glouton–recherche locale est petit sur OP-C (3,9 points) | `results/v2/e1/analysis/E1A_comparaisons_appariees.csv` |
| « Le taux baisse avec la taille » | **maintenue** | OR 0,51 par doublement de n, p Holm 9·10⁻⁷ | `E1B_gee_echangeable.csv` |
| « Les heuristiques réussissent mieux avec corrélation » | **abandonnée** | ρ non significatif (p Holm 0,058) ; contrôle placebo : OP-C ne dépend pas de ρ par construction, et son OR estimé est de 1,32 [0,81 ; 2,15]. L'explication par le « paysage de recherche » était déjà abandonnée (P1-03). | `exploratoire_gee_par_probleme.csv` |
| « PLNE optimale 240/240 » | **maintenue** (v2 : 1 680/1 680) ; nuancée | à n = 60, 13 résolutions sur 1 680 dépassent 30 s, la limite v1, et le maximum est de 56,7 s | `e1_raw.jsonl` |
| Taux v1 sur l'Orienteering : 18,3 / 23,3 / 38,3 % | **révisés** | sous-ensemble le plus proche (OP-C, β = 1) : 20,0 / 24,2 / 40,6 % (ρ = 0) et 28,3 / 30,8 / 44,6 % (ρ = 0,9). L'ordre de grandeur est le même ; les écarts sont dans les IC v1, qui sont larges (N = 60). Comparaison descriptive seulement. | `comparaison_v1_sous_ensemble.csv` |
| Taux v1 globaux : 36,7 / 40,4 / 48,8 % (moyenne de scénarios dont la somme pondérée dégénérée) | **abandonnés comme indicateur** | mélange de problèmes triviaux (49 % d'optima égaux au pcc) et non triviaux (P1-02). Remplacés par des taux par problème et par strate (§3.3). | `results/archive_v1/results/key_numbers.json` |
| Couverture de la somme pondérée : 17,2 % | **maintenue, expliquée** | sur les 15 fronts v1, 25,7 % des points sont supportés en moyenne par instance (21,8 % en points poolés) : c'est la couverture **maximale** de toute somme pondérée. La grille de 11 poids trouve 61,8 % des points supportés ; elle en manque 38,2 %, ce qui confirme P2-04. L'essentiel de l'écart est **théorique**. | `results/v2/fronts_v1_decomposition.csv` |
| Couverture ε-contrainte 40,2 % | **inchangée, non retestée** | la grille ε était construite à partir du front exact (P2-03) ; DM2 ne la reprend pas | — |
| Sensibilité : même solution 93,7 % (ε = 5 %) → 48,0 % (ε = 50 %) | **révisée** | v2, avec 20 pondérations aléatoires par instance et une normalisation fixe : 90,5 % → 50,2 % en global. Ce global masque deux régimes. Quand l'optimum d'origine **est** le plus court chemin (45 % des cas), il reste stable : 96,1 % → 74,9 %. Quand il **ne l'est pas**, il l'est beaucoup moins : 85,9 % → 30,0 %, et seulement 60,1 % dès ε = 20 %. La stabilité apparente de la v1 venait en partie des optima dégénérés. | `results/v2/sensitivity/summary.json` |

**Ce qu'E2 ajoute aux constats de la v1.**

| Constat v1 ou de l'audit | Apport d'E2 | Source |
|---|---|---|
| Fronts de Pareto très larges (P2-05) : front / chemins = 40 % à n = 9, 13 % à n = 11, 1,6 % à n = 13 | même ordre de grandeur en v2 : part moyenne des chemins efficaces (α_R1) de 54,8 % à n = 8, 34,0 % à n = 10, 14,8 % à n = 12 et 8,4 % à n = 14. Une marche au hasard (R2) tombe encore sur un chemin efficace avec une probabilité de 31,5 % à n = 14 : « être efficace » est un critère encore plus faible qu'annoncé | `taux_de_base_par_cellule.csv` |
| Pondération égale dégénérée : beaucoup d'optima égaux au plus court chemin (P1-02) | le phénomène dépasse la pondération égale : avec des poids **tirés au hasard**, O-WS choisit le chemin le moins cher dans 52,5 % des cas (I2-∞, m = 1, Cor. 4). Deux critères sur trois (D et C) croissent avec la longueur du chemin | `incertitude_verdicts.csv` |
| « La réponse est négative mais quantifiée » (rapport v1, §14), la quantification portant sur des instances synthétiques | la conclusion « ni confirmé ni réfuté » est maintenue ; elle repose désormais sur des conditions mesurées (C-A à C-D, §4.9) confrontées à un inventaire vérifié des sources (§5.6) | §4, §5 |

---

## 8. Apports

Ce que DM2 apporte au projet, et ce qu'il n'apporte pas.

**Problématique.** Le volet RO répond désormais à la question posée (P0-01) : au lieu d'affirmer ou de nier
l'optimalité d'Alexandre, il établit **à quelles conditions** un test serait possible (E2) et **vérifie** si les
sources les remplissent (§5). La chaîne est complète : définitions (§0–2 du protocole), propriétés (Proposition 1
et corollaires), mesures sur des instances où la vérité est connue, confrontation aux sources.

**Résultats nouveaux pour le projet.**
- **Les tests d'optimalité ont été évalués comme des tests statistiques** : taux de faux positifs, puissance et
  rapport de vraisemblance, contre deux modèles de hasard et un décideur myope. C'est l'analogue, pour des choix de
  chemins, de l'analyse de puissance des tests de préférences révélées (Bronars, 1987).
- **Un chemin efficace est un indice faible d'optimisation** (§4.2–4.4). Il ne distingue pas un optimisateur
  d'une règle myope (H2c), et le test « supporté » rejette à tort un optimisateur sous budgets (H2d).
- **L'information nécessaire est chiffrée** (C-A à C-D, §4.9), et C-C se révèle dégénérée sans valeur ni
  difficulté (Cor. 4).
- **Les décisions multiples** sont le levier le plus puissant, mais seulement si elles sont indépendantes et de
  préférences stables (§4.8).
- **Inventaire vérifié des sources** : une seule mesure complète d'un segment chez Arrien ; aucune alternative
  chiffrée ; une fausse contradiction évitée (§5).

**Corrections de la v1.** Taux par problème et par strate de trivialité, tests appariés avec correction de Holm,
GEE groupée par instance, contrôle placebo pour ρ, temps et variabilité du recuit publiés (§3, §7).

**Reproductibilité.** Protocole gelé avant les calculs ; graines déclarées ; calculs reprenables ; recalcul
indépendant d'échantillons ; environnement neuf ; v1 archivée avec empreintes ; tous les amendements journalisés,
y compris A7, postérieur aux résultats, avec les valeurs d'avant correction.

**Ce qui n'est pas un apport.**
- La Proposition 1 adapte des résultats classiques sur les données par intervalles (§3.6 du protocole) : aucune
  nouveauté n'est revendiquée, d'autant que la littérature n'a été lue que par ses métadonnées.
- E1 utilise les heuristiques de la v1, sans réglage : il ne dit rien de l'état de l'art de l'Orienteering.
- Rien n'est établi sur Alexandre lui-même, sinon que les sources lues ne permettent pas le test.

---

## 9. Limites

**Portée des expériences.**
- E1 et E2 portent sur des instances **synthétiques**. Leurs conclusions concernent les modèles et les tests, pas
  la campagne. Le générateur (graphes géométriques, gains uniformes ou exponentiels, difficulté mélangée au gain,
  coûts euclidiens arrondis) est une hypothèse.
- L'énumération exacte limite E2 à n ≤ 14 (16 sommets intermédiaires en couches). Au-delà, les tendances sont
  extrapolées. C-A contre R2 (≈ 1,45 million de chemins) est hors du domaine observé (maximum 568 811).
- Les seuils des conditions (α ≤ 0,05, 80 % de verdicts N, LR ≥ 3, aire ≤ 10 %) sont des **conventions** déclarées
  au protocole. Les courbes complètes sont publiées (`analysis/incertitude_verdicts.csv`,
  `analysis/decisions_multiples.csv`), pour que d'autres seuils puissent être appliqués.

**Modèles de décision et d'information.**
- Les décideurs simulés sont des hypothèses : poids uniformes sur le simplexe pour O-WS et M-MYOPE, budgets
  uniformes pour O-EPS, une seule forme de rationalité limitée. D'autres décideurs donneraient d'autres β.
- Le LR suppose que l'observateur connaît l'instance et son scénario d'information, et que le chemin vient de l'un
  des deux modèles comparés (§8.7 du protocole). Historiquement, aucune de ces conditions n'est remplie.
- Les données manquantes de I2 sont tirées au hasard (MCAR). Dans les sources, les manques ne le sont pas.
- Les décisions multiples (C-D) sont des instances **indépendantes** avec les **mêmes** poids. C'est le cas le plus
  favorable : des décisions successives d'une campagne, prises avec une information qui évolue, en apprendraient
  moins. C-D est donc une borne optimiste.
- Au-delà de 5 000 chemins, α sous incertitude est estimé sur 1 000 chemins par modèle nul (erreur de Monte-Carlo
  au plus 0,016 ; §20.5 du protocole).

**Exécution.**
- L'amendement A7 a été fait **après** la lecture des résultats confirmatoires. Il applique la règle de départage
  écrite au protocole et ne change aucune définition ; les valeurs d'avant correction restent publiées (§4.10).
- Les temps d'E1 ont été mesurés sous charge ; au repos, ils sont environ 2,6 à 2,7 fois plus courts (§10).

**Volet historique.**
- Les sources sont lues en traduction anglaise ; seules les mentions **chiffrées** ont été repérées.
- Les verdicts de lecture (137 mentions d'Arrien, 23 de Diodore et Plutarque) ont été établis par l'assistant
  d'IA qui a conduit ce travail. Ils n'ont **pas encore été relus par un humain** ; cette relecture est nécessaire
  avant toute utilisation dans le rapport.
- Quinte-Curce n'a pas été obtenu. Neo4j n'a pas pu être exécuté (§5.5).
- Une absence dans nos repérages n'est pas une preuve d'absence dans les sources.

**Bibliographie.** Les références sur les intervalles n'ont été lues que par leurs métadonnées (§20.9 du
protocole) : aucune revendication de nouveauté n'est faite.

---

## 10. Tests de validation

| Validation | Résultat | Fichier |
|---|---|---|
| Suite de tests | 78 tests réussis, 0 échec | `results/v2/validation/pytest_final.log` |
| Environnement neuf (P1-01) | installation depuis `requirements.txt` réussie ; 77 tests réussis ; notebook 06 exécuté sans erreur | `results/v2/validation/pytest_venv_neuf.log` |
| E1 : recalcul indépendant de 48 instances, sous charge | 0 instance avec écart ; énumération exhaustive : OP-C 18/18, OP-CD 18/18 | `e1_recompute_concurrent.json` |
| E1 : rechronométrage au repos (mêmes 48 instances) | 0 écart ; rapport de temps médian 0,37 (PLNE) et 0,39 (heuristiques) : les temps confirmatoires sont environ 2,6 à 2,7 fois trop longs | `e1_recompute_repos.json` |
| E2 : recalcul indépendant de 39 instances (échantillon déclaré avant les résultats) : énumération, ensemble efficace, α_R1, α_R2 exact, chemins supportés, contrôle par grille de poids | 39/39 en accord | `e2_recompute.json` |
| E2 : justesse des verdicts N et D sur 100 réalisations par scénario | 0 violation (112 verdicts N et 1 200 verdicts D testés) | idem |
| E2 : choix d'O-WS recalculés par tirage (point 6, ajouté après A7) | 39/39 en accord sur l'échantillon ; 38/38 sur les instances à jumeaux (contrôle ciblé a posteriori) | `e2_recompute.json`, `e2_recompute_jumeaux.json` |
| E2 : déterminisme du calcul parallèle (A4) | répétition recalculée identique hors durée | `suivi/Audit/10` §19 (A4) |
| E2 : correction A7 | 0 écart hors champs O-WS / O-EPS sur 54 instances | `correction_A7/comparaison.json` |
| Notebooks 11, 12 et 13 | exécutés dans un noyau neuf, 0 erreur | `notebooks/` |

---

## 11. Problèmes du registre résolus

Statuts tenus dans `suivi/Audit/08_Correction_Tracking.md` (règle : « corrigé et vérifié » seulement si le critère de
vérification du registre est satisfait par un test, un recalcul ou une requête).

| Statut | Problèmes | Preuve principale |
|---|---|---|
| **Corrigé et vérifié** | P1-01 (dépendances), P2-04 (couverture de la somme pondérée, diagnostic), P2-12 (incertitudes des taux), N-01 (corrélation ρ calibrée), N-02 (sensibilité sans pondération dégénérée) | environnement neuf et tests (§10) ; `fronts_v1_decomposition.csv` ; intervalles de Wilson et bootstrap (§3) ; `correlation_empirique.csv` ; `results/v2/sensitivity/summary.json` |
| **Partiellement résolu** | P0-01 (problématique), P1-02 (trivialité), P1-03 (effet de ρ), P2-02 (graines du recuit), P2-05 (fronts larges), P2-11 (bibliographie), P3-02 (fichiers périmés), P3-06 (départage PLNE) | le fond est traité par DM2 (§3–§5) ; reste la réécriture du rapport, du poster ou de notebooks v1, hors périmètre de DM2 |
| **Bloqué** | P2-16 (provenance dans Neo4j) | Docker ne démarre pas (§5.5) |
| À traiter | 23 des 35 problèmes du registre initial, et N-03 à N-05, surtout de rédaction (rapport, poster, documentation) et d'organisation (DM4–DM7) | — |

Aucun problème n'est déclaré résolu sur la seule base d'une modification de texte.

---

## 12. Prochaines décisions

**Décision prise.** Le 2026-12-12, vous avez validé le **recentrage du projet sur la recherche opérationnelle**
après DM2 (DM-RO, `suivi/Audit/08`). Il passe avant les décisions ci-dessous et en change le poids : l'histoire et les
statistiques deviennent du contexte, les méthodes de RO passent au premier plan.

Les décisions suivantes n'ont pas été prises : elles sont présentées pour validation.

| # | Question | Pourquoi elle se pose maintenant | Options |
|---|---|---|---|
| D-a | Faut-il redéfinir C-C ? | À m = 1, le test N ne porte plus que sur le coût (Cor. 4) : C-C est « remplie » sans rien dire d'un compromis (§4.6). | (1) garder la définition gelée et publier la limite (fait ici) ; (2) ajouter, dans une version 2 du protocole, un modèle nul « plus court chemin » qui choisit toujours le chemin le moins cher, pour que LR mesure ce que le compromis ajoute au seul coût |
| D-b | Faut-il un modèle nul plus réaliste que R1 et R2 ? | Contre R1, presque tout « décideur sensé » paraît optimisateur, y compris M-MYOPE (§4.4) | un décideur myope ou « plus court chemin » comme hypothèse nulle |
| D-c | DM4 : sources | Quinte-Curce manque ; les verdicts de lecture n'ont pas été relus par un humain | relecture humaine des 160 verdicts ; recherche d'une édition de Quinte-Curce |
| D-d | DM5 : Neo4j | Docker Desktop ne démarre plus (aucune distribution WSL) | réparation de Docker par vous (une réinitialisation peut effacer le volume `ro_neo4j_data`) ; ou rôle réduit de Neo4j, la matrice ne dépendant que des CSV vérifiés |
| D-e | DM6 : validité du modèle | décisions séquentielles, armée divisée, manques non aléatoires | scénario de manques structurés ; décisions dépendantes pour C-D |
| D-f | DM7 : questions pratiques | Git, résidus de la v1, noms des étudiants et de l'encadrant | — |
| D-g | Rapport, poster, soutenance | non finalisés, à la demande | à reprendre après D-a à D-f, avec la nouvelle problématique et les résultats v2 |
