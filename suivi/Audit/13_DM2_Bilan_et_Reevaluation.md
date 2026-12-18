# 13 — Bilan de DM2 et réévaluation selon le barème de l'audit

> Bilan établi le 2026-12-12, après la clôture de DM2 (correction A7 comprise). Toutes les valeurs viennent des
> fichiers cités ; le détail est dans `suivi/Audit/11_DM2_Experimental_Results.md`, l'explication pas à pas dans
> `suivi/Audit/12_DM2_Pedagogical_Review.md`. **Contexte :** projet du cours de **recherche opérationnelle** ; le
> recentrage RO (DM-RO) est validé et sera exécuté après ce bilan.

---

## 0. En une phrase

Sur des graphes inventés où l'on connaît la vérité, **un chemin efficace est un indice faible d'optimisation** :
il ne distingue pas un optimisateur d'une règle myope, et un test ne devient concluant qu'avec toutes les
alternatives connues, des mesures à environ 5 % près et plusieurs décisions indépendantes. **Les sources sur la
campagne ne remplissent aucune de ces conditions** : l'optimalité d'Alexandre n'est ni confirmée ni réfutée, elle
n'est pas testable avec ces données.

---

## 1. Résultats définitifs d'E1 (algorithmes, secondaire)

**Question.** Avec une information parfaite, des méthodes simples trouvent-elles le chemin optimal ?

| Résultat | Valeur | Signification | Fichier |
|---|---|---|---|
| Méthode exacte (PLNE, HiGHS) | optimale dans **1 680 cas sur 1 680** ; médiane 0,11 s, maximum 56,7 s à n = 60 | la référence est prouvée partout ; à cette taille, l'exact reste praticable | `results/v2/e1/e1_raw.jsonl` |
| Instances « triviales » (l'optimum est le plus court chemin) | 17,9 % pour OP-C, 35,3 % pour OP-CD | sans stratification, les taux de réussite seraient gonflés ; c'était le défaut P1-02 de la v1 | `analysis/trivialite_par_n.csv` |
| Taux d'optimum sur les instances non triviales (glouton / recherche locale / recuit) | OP-C : 21,8 / 26,6 / 41,7 % ; OP-CD : 23,2 / 34,3 / 52,5 % | même avec une information parfaite, une règle simple rate souvent l'optimum | `analysis/taux_par_methode.csv` |
| Comparaisons appariées (Holm, 6 tests) | 6 différences significatives sur 6 | recuit > recherche locale > glouton, confirmé | `analysis/E1A_comparaisons_appariees.csv` |
| Facteurs (GEE, Holm, 5 tests) | taille : OR 0,51 par doublement de n ; budget β : OR 0,18 ; densité : ×1,96 de 0,15 à 0,30 ; OP-CD : OR 2,26 ; **ρ : non significatif** (OR 1,73 [0,98 ; 3,04], p = 0,058) | l'ancienne conclusion « la corrélation aide les heuristiques » est **abandonnée** ; contrôle placebo pour OP-C, qui n'utilise pas D : OR 1,32 [0,81 ; 2,15] | `analysis/E1B_gee_echangeable.csv`, `exploratoire_gee_par_probleme.csv` |
| Écart médian du recuit à l'optimum (OP-C) | 1,5 % | proche de l'optimum sans l'atteindre : « raisonnable » ne veut pas dire « optimal » | `analysis/ecarts_relatifs.csv` |
| Recalcul indépendant | 48 instances sur 48 identiques ; 18 sur 18 vérifiées par énumération exhaustive | les résultats ne dépendent pas du code testé | `results/v2/validation/e1_recompute_*.json` |

**Limites.** Heuristiques de la v1 sans réglage ; instances synthétiques ; temps mesurés sous charge (environ
2,6 à 2,7 fois trop longs ; le rechronométrage au repos ne change aucune solution).

---

## 2. Résultats définitifs d'E2 (testabilité, principale)

**Question (Q3).** Quand un test d'optimalité appliqué à un chemin observé est-il concluant ?

| Résultat | Valeur | Signification | Fichier |
|---|---|---|---|
| Taux de faux positifs α de T-PE (« le chemin est-il efficace ? ») | moyenne 0,298 contre R1 (tirage uniforme), 0,481 contre R2 (marche au hasard) ; 0,83 dans les petits graphes | un chemin pris au hasard est souvent efficace | `analysis/taux_de_base_par_cellule.csv` |
| H2a, H2a′ (nombre de chemins) | doubler le nombre de chemins multiplie la cote de α par 0,53 ; l'effet persiste à taille et longueur fixes | le test ne vaut que s'il y a beaucoup d'alternatives | `analysis/summary.json` (`E2A`) |
| H2b (choix du modèle nul) | α_R2 − α_R1 = 0,183 en moyenne ; α_R2 < 0,05 dans 1 instance sur 990 | contre un voyageur qui avance au hasard, l'efficacité ne prouve presque rien | idem |
| Rapport de vraisemblance LR de T-PE | médiane 5,6 contre R1, **2,3 contre R2** ; T-WS : 18,5 et 4,3 | preuve modeste contre R1, négligeable contre R2 | `summary.json` (`LR_I0_principal`) |
| **H2c** : optimisateur contre myope | LR médian **1,29** [1,26 ; 1,34] ; le myope choisit un chemin efficace dans 75,3 % des cas | **l'efficacité ne distingue pas l'optimisation globale d'une règle locale** | `summary.json` (`H2c`) |
| **H2d** : T-WS et optimisateur à budgets | 38,3 % [37,2 ; 39,5] de ses choix ne sont pas supportés | le test « somme pondérée » rejette à tort un vrai optimisateur | `summary.json` (`H2d`) |
| Chemins efficaces non supportés | 75,0 % | les trois quarts des chemins efficaces ne s'expliquent par aucune pondération | `summary.json` |
| Identification des poids | une décision laisse 57,6 % du triangle des poids compatible ; il faut **k = 4** décisions indépendantes pour descendre sous 10 % | une seule décision ne révèle presque rien des préférences | `analysis/decisions_multiples.csv` |
| Précision nécessaire (C-B) | 89,1 % des choix optimaux reconnus à 5 % d'erreur, 79,5 % à 10 % | il faut des mesures à environ 5 % près sur tous les paramètres | `analysis/incertitude_verdicts.csv` |
| Valeur et difficulté inconnues (C-C, Cor. 4) | le test ne vérifie plus que « est-ce le chemin le moins cher ? » ; O-WS le choisit dans 52,5 % des cas | la condition est remplie mais **dégénérée** | idem |
| Décisions multiples | avec k = 8, 1,7 % des groupes myopes et 0 % des groupes au hasard restent cohérents avec une même pondération | levier le plus puissant, mais il exige des décisions indépendantes et de mêmes préférences | `analysis/decisions_multiples.csv` |
| Contrôles | 0 violation de la Proposition 1 sur 1 440 instances ; recalcul indépendant de 39 instances sur 39 en accord ; instances à jumeaux : 38 sur 38 | | `results/v2/validation/e2_recompute*.json` |

**Limites.** Graphes de 8 à 14 sommets (18 en couches) ; décideurs simulés ; données manquantes tirées au hasard ;
décisions multiples supposées indépendantes (cas favorable) ; le LR suppose que l'on connaît toute l'instance.

---

## 3. Conséquences de la correction A7

| Point | Constat | Fichier |
|---|---|---|
| Défaut | deux chemins distincts peuvent avoir exactement les mêmes critères (données arrondies) : leur région de poids était comptée deux fois (somme des probabilités jusqu'à 1,18) ; le même bruit flottant faussait le départage d'O-EPS | `suivi/Audit/10` §19 (A7) |
| Moment | détecté **après** la lecture des résultats, par un indicateur de cohérence prévu dans l'analyse | idem |
| Correction | application des règles écrites au protocole ; 54 instances recalculées avec les mêmes graines | `tools/correct_e2_twins.py` |
| Contrôle | 0 écart hors des grandeurs O-WS / O-EPS ; 80 valeurs du résumé sur 1 167 changent, au plus de 0,16 sur un LR de 32 | `results/v2/e2/correction_A7/` |
| Effet scientifique | **aucune conclusion ne change** (H2a à H2d, C-A à C-D) | `effet_A7_resume.csv` |
| Leçon | les contrôles de cohérence prévus ont fonctionné ; le validateur indépendant ne vérifiait pas les choix d'O-WS : il le fait désormais | `tools/validate_e2_sample.py` |

---

## 4. Hypothèses

| Verdict | Hypothèses |
|---|---|
| **Confirmées** | E1-A (6 sur 6) ; E1-B : taille, densité, budget, problème ; E2-A : H2a, H2a′, H2b |
| **Retenues** (hypothèses d'estimation) | H2c (myope indiscernable), H2d (T-WS trop strict) |
| **Non concluante** | E1-B : effet de ρ (IC de 0,98 à 3,04) |
| **Abandonnée** (conclusion v1) | « les heuristiques réussissent mieux avec corrélation » |
| Réfutée au sens strict | aucune |

Détail et règles de décision : `suivi/Audit/11` §6.

---

## 5. Contributions mathématiques et statistiques démontrées

**Mathématiques (RO).**
- **Proposition 1** : un chemin est possiblement (nécessairement) efficace sur une boîte de valeurs si et
  seulement s'il l'est dans un seul scénario extrême. Preuve écrite, corollaires 1 à 6, contre-exemples quand une
  hypothèse tombe, 0 violation sur 1 440 instances. *Adaptation de résultats classiques, sans revendication de
  nouveauté.*
- **Corollaire 4 appliqué** : sans valeur ni difficulté, « nécessairement efficace » équivaut à « le moins
  coûteux ». C'est ce qui rend C-C dégénérée.
- **Optimisation inverse exacte** : région des poids W(p) calculée par découpage de polygones, test « supporté »
  par programme linéaire, probabilités de choix exactes validées par tirage.

**Statistiques.**
- Les tests d'optimalité sont traités comme des tests statistiques : α, β, LR, modèles nuls, à l'image de
  l'analyse de puissance des tests de préférences révélées (Bronars, 1987).
- Protocole gelé avant les calculs, corrections de Holm, intervalles de Wilson et bootstrap, GEE, contrôle
  placebo, résultats négatifs publiés, recalcul indépendant.

**Ce qui n'est pas démontré.** Rien sur Alexandre lui-même ; aucune supériorité de méthode au-delà des instances
testées.

---

## 6. Réponses aux sous-questions

| Question | Réponse | Où |
|---|---|---|
| **Q1** Que documentent les sources ? | Le chemin suivi, très partiellement : coût complet pour 1 segment sur 24, partiel pour 8, rien pour 15 ; difficulté chiffrée pour 7 événements sur 25, valeur pour 2 ; **aucune alternative chiffrée**. Aucune des 12 conditions de la matrice n'est « disponible ». | `suivi/Audit/11` §5 |
| **Q2** Que veut dire « optimal » à trois critères ? | Être efficace (aucun chemin meilleur partout) ; être optimal pour une pondération est plus fort, et 75 % des chemins efficaces ne le sont pour aucune. Même avec une information parfaite, les règles simples ratent souvent l'optimum (E1). | `suivi/Audit/11` §3, §4.5 |
| **Q3** Quand un test est-il concluant ? | Avec beaucoup d'alternatives connues (environ 1 100 contre R1 ; jamais atteint contre R2 dans le domaine étudié), des mesures à environ 5 % près et au moins 4 décisions indépendantes. Même alors, l'efficacité ne distingue pas un optimisateur d'une règle myope ; un chemin dominé, lui, **réfute** l'optimisateur. | `suivi/Audit/11` §4 |
| **Q4** Les conditions sont-elles réunies ? | **Non**, aucune. | `suivi/Audit/11` §5.6 |

---

## 7. Ce que l'on peut conclure sur la problématique historique

**On peut dire :**
- avec les sources lues (Arrien, Diodore XVII, Plutarque), l'hypothèse « l'itinéraire résulte d'un compromis
  optimal entre valeur, difficulté et coût » n'est **pas testable** ;
- la raison principale n'est pas l'imprécision des chiffres, mais **l'absence des itinéraires non suivis** ;
- même avec ces alternatives, observer un itinéraire « efficace » ne prouverait pas qu'Alexandre optimisait.

**On ne peut pas dire :** qu'Alexandre était optimal, ni qu'il ne l'était pas ; qu'un itinéraire « raisonnable » est
un indice d'optimalité.

**Réserves.** Les verdicts de lecture des sources ont été établis par l'assistant d'IA et doivent être relus par
vous ; Quinte-Curce n'a pas été obtenu ; les sources sont lues en traduction.

---

## 8. Problèmes de l'audit initial (35)

| Statut | Nombre | Problèmes |
|---|---|---|
| Corrigé et vérifié | 3 | P1-01, P2-04, P2-12 (et N-01, N-02 parmi les problèmes ajoutés) |
| Partiellement résolu | 8 | P0-01, P1-02, P1-03, P2-02, P2-05, P2-11, P3-02, P3-06 |
| Bloqué | 1 | P2-16 (Neo4j) |
| À traiter | 23 | P1-04 à P1-08, P2-01, P2-03, P2-06 à P2-10, P2-13 à P2-15, P2-17 à P2-19, P3-01, P3-03 à P3-05, P3-07 |

La plupart des 23 restants concernent la **rédaction** (rapport, poster, documentation de soutenance) et le **volet
données** de la v1. Suivi : `suivi/Audit/08_Correction_Tracking.md`.

---

## 9. Problèmes et limites encore présents

- **Rapport, poster et documentation de soutenance** : non révisés ; ils annoncent encore la question initiale et
  contiennent trois affirmations v1 fausses ou non étayées (P1-03, P1-04, P1-05).
- **Recentrage RO à faire** : le simplexe, le grand M et la dualité ne sont pas montrés explicitement ; la théorie
  des graphes reste modeste.
- **Volet données v1** : filtre temporel, licences, table mal nommée, épisodes non ponctuels (P2-07 à P2-10,
  P2-17, P2-19).
- **Neo4j** bloqué (Docker) ; **Git** absent (P2-18).
- **Sources** : verdicts à relire par un humain ; Quinte-Curce absent.
- **Portée** : instances synthétiques ; décideurs simulés ; conventions de seuil (publiées avec les courbes).
- **Exécution** : A7 postérieur aux résultats (transparent) ; machine sur batterie avec veilles et un redémarrage
  non propre pendant le recalcul (sans perte de résultat).

---

## 10. Réévaluation selon le barème du premier audit

Même barème que `suivi/Audit/05` : 18 dimensions notées sur 20, 8 blocs pondérés. **Aucun point n'est accordé pour une
amélioration seulement prévue.** Deux évaluations :
- **A — Travail scientifique et technique actualisé** : protocole, code, expériences, `suivi/Audit/11`–`13`,
  notebooks 11 à 13. Le rapport et le poster, non révisés, n'entrent pas dans A.
- **B — État global du projet** : ce qu'un correcteur verrait aujourd'hui, rapport et poster v1 compris.

| Bloc | Dimension | Initiale | A | B | Améliorations réalisées | Preuves | Insuffisances restantes |
|---|---|---|---|---|---|---|---|
| B1 | Pertinence de la problématique | 11 | 14 | 12 | problématique reformulée (DM1) et réellement traitée : conditions d'un test (E2) confrontées aux sources | `suivi/Audit/11` §4.9, §5.6 | titre, rapport et poster annoncent encore la question initiale ; recentrage RO à faire |
| B1 | Originalité | 13 | 14 | 14 | tests d'optimalité évalués comme des tests statistiques (α, β, LR) sur des choix de chemins | `suivi/Audit/11` §4.4 | littérature lue par métadonnées ; Proposition 1 = adaptation |
| B1 | Cohérence globale | 12 | 14 | 11 | chaîne protocole → expériences → conditions → sources ; chiffres d'`suivi/Audit/11` générés depuis les fichiers | `suivi/Audit/11` | B : le rapport et le poster v1 contredisent désormais les résultats v2 |
| B2 | Sources et données | 13 | 13 | 13 | mentions chiffrées lues une à une, confrontation Arrien / Diodore / Plutarque | `Data/metadata/verified_*.csv` | verdicts non relus par un humain ; P2-07, P2-09, P2-10, P2-19 non traités |
| B2 | Analyse exploratoire | 12 | 13 | 13 | matrice de disponibilité, couverture des 24 segments | `Data/processed/availability_matrix.csv` | P2-08, P2-17 non traités |
| B3 | Rigueur mathématique | 14 | 15 | 15 | Proposition 1 prouvée, corollaires 1 à 6, contre-exemples, vérifications numériques ; normalisation fixée | `suivi/Audit/10` §3–§4 ; 0 violation | simplexe et dualité non montrés ; normalisation non définie dans le rapport (P2-06) |
| B3 | Optimisation multicritère | 14 | 16 | 15 | supporté et non supporté quantifiés, régions W exactes, optimisation inverse, efficacité sous incertitude | `suivi/Audit/11` §4.5–4.6 ; `fronts_v1_decomposition.csv` | B : le rapport dit encore « l'ε-contrainte atteint tout le front » (P1-05) ; P2-03 non retesté |
| B4 | Algorithmes | 12 | 13 | 13 | comparaison rigoureuse exact / heuristiques, recuit à 10 graines, strates | `suivi/Audit/11` §3 | heuristiques v1 sans réglage ; leur intérêt pratique reste faible (P2-01) |
| B4 | Protocole expérimental | 11 | 16 | 14 | protocole gelé avant les calculs, graines, Holm, GEE, strates, recalcul indépendant, amendements journalisés | `suivi/Audit/10`, `results/v2/validation/` | A7 postérieur aux résultats ; B : le rapport décrit le protocole v1 |
| B4 | Validité des conclusions | 12 | 15 | 12 | intervalles partout, placebo, résultats négatifs publiés, trois conclusions v1 abandonnées ou révisées | `suivi/Audit/11` §6–§7 | B : le rapport porte encore P1-03, P1-04 et P1-05 |
| B5 | Théorie des graphes | 11 | 12 | 12 | énumération avec élagage par accessibilité, marche aléatoire exacte, graphes en couches | `testability.py` | peu de théorie au-delà des algorithmes classiques ; unimodularité, flots non mobilisés |
| B5 | Neo4j | 10 | 10 | 10 | import de provenance écrit (non destructif) | `src/graphs/availability.py` | non exécuté (Docker) ; P1-07, P2-15 non traités |
| B6 | Validité historique | 14 | 15 | 15 | confrontation multi-sources, fausse contradiction évitée, aucune valeur attribuée à un lieu | `suivi/Audit/11` §5 | verdicts à relire ; Quinte-Curce absent |
| B7 | Qualité du code | 14 | 15 | 15 | module de testabilité, 78 tests, calculs reprenables, validateurs indépendants | `tests/`, `pytest_final.log` | défaut A7 trouvé après coup ; P3-05 (tests des anciens modules) |
| B7 | Reproductibilité | 13 | 15 | 15 | dépendances complètes vérifiées dans un environnement neuf, empreintes, commandes documentées, v1 archivée | `pytest_venv_neuf.log`, `experiments/README_v2.md` | pas de Git (P2-18) |
| B8 | Rapport | 12 | — | 12 | aucune (non révisé, à la demande) | — | tout reste à faire |
| B8 | Poster | 11 | — | 11 | aucune (non révisé) | — | P1-08, P2-13 |
| B8 | Documentation | 13 | 15 | 14 | `suivi/Audit/11` à `13` complets, revue pédagogique, chiffres sourcés | `suivi/Audit/` | documentation de soutenance v1 non mise à jour (P3-03, P2-14) |

**Calcul** (moyenne simple dans chaque bloc, puis poids du barème) :

| Bloc | Poids | Initial | A | B |
|---|---|---|---|---|
| B1 Problématique | 0,15 | 12,00 | 14,00 | 12,33 |
| B2 Données | 0,15 | 12,50 | 13,00 | 13,00 |
| B3 Modélisation | 0,20 | 14,00 | 15,50 | 15,00 |
| B4 Méthodes et résultats | 0,20 | 11,67 | 14,67 | 13,00 |
| B5 Graphes | 0,10 | 10,50 | 11,00 | 11,00 |
| B6 Histoire | 0,05 | 14,00 | 15,00 | 15,00 |
| B7 Ingénierie | 0,05 | 13,50 | 15,00 | 15,00 |
| B8 Communication | 0,10 | 12,00 | 15,00 (documentation seule) | 12,33 |
| **Total** | 1,00 | **≈ 12,4** | **≈ 14,2** (14,1 sans B8) | **≈ 13,2** |

**Lecture.**
- Le travail actualisé (A) gagne environ **1,8 point**, surtout sur le protocole, la validité des conclusions et le
  multicritère.
- L'état global (B) ne gagne qu'environ **0,8 point** : tant que le rapport et le poster ne sont pas réécrits, un
  correcteur voit la v1, et la cohérence globale baisse même d'un point.
- Le plafond estimé par l'audit (14–15) reste réaliste. Pour un cours de RO, le recentrage (simplexe, dualité,
  analyse de sensibilité, séparation et évaluation) vise les blocs B3 à B5, qui pèsent 50 %.
- Note **indicative** : elle ne remplace pas le barème du professeur.

**Mise à jour après le recentrage RO, partie 1 (même jour, réalisée et vérifiée).** Le notebook 14 rend explicites
l'unimodularité de la matrice d'incidence, le simplexe avec grand M, la dualité des plus courts chemins, l'analyse
de sensibilité, le certificat de Farkas et la séparation et évaluation avec simplexe dual (`suivi/Audit/14`).
- Évaluation A : rigueur mathématique 15 → **16**, théorie des graphes 12 → **13** ; B3 = 16,00, B5 = 11,50 ;
  total ≈ **14,3**.
- Évaluation B : théorie des graphes 12 → **13** (le notebook est dans le dépôt ; le rapport ne le reprend pas
  encore) ; B5 = 11,50 ; total ≈ **13,3**.
- Aucune autre note ne change : le rapport, le poster et Neo4j sont inchangés.

---

## 11. Prochaines décisions méthodologiques

| Ordre | Décision | Statut |
|---|---|---|
| 1 | **Recentrage RO** (DM-RO) : simplexe et grand M sur le programme linéaire « supporté » de l'exemple jouet ; dual et certificat de non-support ; W(p) comme analyse de sensibilité ; séparation et évaluation sur le PLNE jouet ; unimodularité du plus court chemin | **validé**, à exécuter |
| 2 | Revue pas à pas des résultats avec vous (E1, E2, sources), avant toute rédaction | demandé par vous |
| 3 | C-C dégénérée et modèle nul plus réaliste (D-a, D-b) : garder la définition gelée et publier la limite, ou version 2 du protocole | à décider (recommandation : garder) |
| 4 | Relecture humaine des verdicts de sources ; Quinte-Curce (D-c) | à décider |
| 5 | Neo4j : réparation de Docker par vous, ou rôle réduit (D-d) | à décider |
| 6 | Git, noms, résidus v1 (D-f) | à décider |
| 7 | Rapport, poster, soutenance, après les points 1 à 6 (D-g) | en attente |

**Recommandation pratique :** brancher le chargeur pendant les calculs longs. La machine s'est mise en veille sur
batterie et a redémarré sans arrêt propre pendant cette phase.
