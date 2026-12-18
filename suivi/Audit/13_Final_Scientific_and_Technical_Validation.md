# 13 — Validation scientifique et technique finale

> Date : 2026-12-12. Mission « Validation finale du projet, finalisation de Neo4j/Docker et dashboard
> scientifique ». Ce fichier complète `13_DM2_Bilan_et_Reevaluation.md`, conservé (même numéro, sujet différent).
> Règle suivie : rien n'est déclaré réussi sans contrôle (test, recalcul, requête ou capture). Le rapport et le
> poster n'ont **pas** été réécrits : les modifications qu'ils exigent sont listées au §6.

## 1. Ce qui a été vérifié, et comment

| Domaine | Vérification | Preuve |
|---|---|---|
| Tests | 126 tests (88 du projet, 38 du dashboard) réussis, dans l'environnement du projet **et** dans un environnement neuf | `results/v2/validation/pytest_final_dashboard.log`, `environnement_neuf_final.txt` |
| Dépendances | `requirements.txt` complété (Streamlit 1.68.0, Plotly 7.2.0) ; installation neuve de 106 paquets ; `pip check` sans conflit | `environnement_neuf_final.txt` |
| Notebooks | 02 à 14 exécutés en noyaux neufs : **0 cellule en erreur**. Le 01 n'est pas réexécuté (téléchargements externes, réécriture de l'inventaire) ; ses sorties enregistrées ne contiennent aucune erreur. | `results/v2/validation/notebooks_execution.json` |
| Intégrité des données | empreintes SHA-256 des 755 fichiers de `Data/`, `results/` et `visualisations/` avant et après les exécutions : `Data/raw` et `Data/processed` **inchangés** ; seules des figures sont regénérées (anciennes versions archivées) | idem, et `results/archive_runs/` |
| A7 | toutes les analyses, figures, le notebook 12 et `suivi/Audit/11`–`13` sont postérieurs aux dernières données corrigées ; le dashboard ne lit aucune valeur d'avant A7 | dates des fichiers ; `dashboard/services/data.py` |
| Chiffres | 44 chiffres du dashboard recalculés indépendamment (`e1_raw.jsonl`, `instances_flat.csv`, CSV historiques, Neo4j), retrouvés tels quels ; 5 valeurs clés identiques à `suivi/Audit/11` | `results/v2/validation/dashboard_numbers.json` |
| Neo4j | 12 contrôles sur 12 ; ré-import idempotent ; persistance après redémarrage ; sauvegarde restaurée à l'identique | `neo4j/validation/*.json` |
| Docker | pile complète `docker compose up -d` saine ; ports sur 127.0.0.1 ; authentification ; utilisateur non-root ; montage en lecture seule | `suivi/Audit/14_Dashboard_Validation.md` §5 |
| Dashboard | 11 pages × 2 modes sans exception ; comportement explicite sans Neo4j ; inspection visuelle de toutes les pages et corrections | `suivi/Audit/14_Dashboard_Validation.md` |

## 2. Audit scientifique de la chaîne complète

### 2.1 De la problématique aux résultats

La problématique validée (DM1) se décompose en quatre questions. Chaque question est traitée par un élément
précis, et chaque élément a une preuve.

| Question | Traitement | Résultat vérifié |
|---|---|---|
| Q1 — Que documentent les sources ? | 25 événements (24 localisés), 160 mentions chiffrées lues une à une, graphe de provenance Neo4j | 1 mention d'Arrien sur 137 mesure un segment complet ; le coût complet n'est connu que pour 1 segment sur 24 ; aucune alternative n'est chiffrée |
| Q2 — Que signifie « optimal » à trois critères ? | modèle PLNE (flot et MTZ), Pareto, chemins supportés et non supportés, E1, notebook 14 (simplexe, dualité) | 75,0 % des chemins efficaces ne sont optimaux pour aucune pondération ; le glouton n'atteint l'optimum que dans 21,8 % des cas non triviaux d'OP-C (recuit : 41,7 %) |
| Q3 — Quand un test est-il concluant ? | E2 : 1 440 instances, décideurs simulés, α, β et LR | LR médian 5,6 contre le hasard, 2,3 contre une marche au hasard, 1,29 contre une règle myope ; conditions C-A (≈ 1 101 alternatives), C-B (±5 %), C-C (dégénérée), C-D (4 décisions indépendantes) |
| Q4 — Ces conditions sont-elles réunies ? | matrice de disponibilité (12 conditions) et chaînes de provenance | **0 condition disponible sur 12** |

**Réponse à la problématique** (inchangée et vérifiée) : l'hypothèse « l'itinéraire résulte d'un compromis optimal
entre valeur, difficulté et coût » n'est **ni confirmée ni réfutée**, car elle n'est pas testable avec les sources
lues. Aucune affirmation sur l'optimalité d'Alexandre n'est faite, dans un sens comme dans l'autre.

### 2.2 Hypothèses

Les verdicts sont relus dans les résultats (p de Holm et sens de l'effet), pas recopiés :

| Famille | Hypothèse | Résultat | Verdict |
|---|---|---|---|
| E1-A | les heuristiques diffèrent (6 comparaisons) | 6 sur 6 significatives après Holm | confirmée |
| E1-B | effet de la taille n | rapport de cotes 0,51 par doublement | confirmée |
| E1-B | effet de la corrélation ρ | p de Holm 0,058 | non concluante (conclusion v1 abandonnée) |
| E2-A | H2a, H2a′ : α dépend du nombre d'alternatives, aussi à taille fixe | coefficients −0,908 et −0,677 | confirmées |
| E2-A | H2b : le modèle de hasard compte | α_R1 − α_R2 = −0,183 | confirmée |
| Estimation | H2c : T-PE ne distingue pas optimisateur et myope | LR médian 1,29 | retenue |
| Estimation | H2d : T-WS rejette des choix d'un optimisateur à budgets | 38,3 % | retenue |

### 2.3 Garde-fous respectés

- Aucune valeur, difficulté ni rang n'est attribué à une ville réelle ; aucun itinéraire alternatif n'est construit.
  Les démonstrations utilisent des graphes abstraits (laboratoire, graphe jouet).
- Aucune relation n'est présentée comme une route attestée. Les connexions Pleiades portent « non datée » et les
  segments narratifs une note explicite (contrôles Neo4j). La carte ne relie pas les événements.
- Une absence n'est jamais convertie en zéro : aucune observation n'est créée pour une valeur inconnue, et une
  condition sans mention reste visible comme absence (Q14).
- Un rapport de vraisemblance n'est jamais présenté comme une probabilité a posteriori.
- Les données historiques et les instances synthétiques sont signalées comme telles sur chaque page du dashboard
  (badges de nature).

### 2.4 Limites scientifiques (inchangées, publiées)

- Les expériences portent sur des instances synthétiques et des décideurs simulés ; les seuils (5 %, 80 %, LR 3,
  10 %) sont des conventions du protocole, publiées avec les courbes complètes.
- L'énumération est exacte mais limitée à de petits graphes (n ≤ 14).
- Les sources sont lues en traduction ; les verdicts de lecture ont été établis par l'assistant d'IA et doivent être
  relus par l'équipe ; Quinte-Curce n'a pas été obtenu.
- La correction A7 est postérieure à la lecture des résultats : elle est documentée, les valeurs d'avant correction
  sont publiées, et les conclusions sont inchangées.
- Validité du modèle : la séquence documentée repasse par Babylone, ce qui n'est pas un chemin élémentaire (MTZ) ;
  l'armée était divisée ; les décisions sont successives et dépendantes.

## 3. Audit technique

### 3.1 Neo4j et Docker

- `compose.yaml` :
  - Neo4j 5.26.35 Community, version fixée ;
  - volumes nommés persistants ;
  - contrôle de santé, redémarrage `unless-stopped`, limites mémoire et processeur ;
  - authentification activée, mot de passe lu dans `.env` (non versionné) ;
  - ports publiés sur 127.0.0.1 seulement ;
  - statistiques d'usage désactivées.
- Import idempotent (`MERGE`, aucune suppression) et 10 contraintes d'unicité. Le journal des connexions
  écartées est consigné (P2-15).
- La base finale compte 9 627 nœuds et 34 016 relations.
- `tools/neo4j_validate.py` : 12 contrôles sur 12, dont la comparaison avec les fichiers sources, la provenance,
  l'unicité, les orphelins justifiés, l'idempotence et l'exécution des 16 requêtes. La persistance a été vérifiée
  après `docker compose restart`.
- `tools/neo4j_backup.py --verifier` : dump officiel (`neo4j-admin`), restauré dans une instance isolée avec des
  comptes identiques. Les ressources temporaires sont supprimées ensuite.
- L'ancien conteneur `ro-neo4j` et le volume `ro_neo4j_data` sont conservés intacts. Le volume a été sauvegardé
  avant toute opération (archive et SHA-256).
- `src/graphs/neo4j_client.py` passe par le pilote officiel et des requêtes paramétrées. Le sous-graphe est borné
  et limité à une liste fermée de types ; aucun secret n'apparaît dans les messages.
- Les 16 requêtes scientifiques sont documentées (question, fonctionnement, résultat réel, interprétation, limite)
  dans `documentation/NEO4J_DOCKER_GUIDE.md` §7.

### 3.2 Dashboard

11 pages, 2 modes, 38 tests, inspection visuelle de toutes les pages avec 24 défauts corrigés (22 dans les pages, 2 dans le déploiement), 44 chiffres vérifiés
et image Docker non-root en lecture seule. Le détail est dans `suivi/Audit/14_Dashboard_Validation.md`.

### 3.3 Outils ajoutés

| Outil | Rôle |
|---|---|
| `tools/neo4j_import.py`, `neo4j_validate.py`, `neo4j_backup.py` | import idempotent, contrôles, sauvegarde et restauration vérifiée |
| `tools/run_notebooks.py` | exécution en noyaux neufs, contrôle des empreintes, archivage des versions modifiées |
| `tools/verify_dashboard_numbers.py` | recalcul indépendant des chiffres affichés |
| `tools/dashboard_screenshots.py` | captures après rendu complet, détection des erreurs affichées |

### 3.4 Sécurité et confidentialité

- Aucun mot de passe dans le code, les images, les journaux ou les captures. Le mot de passe de l'instance de
  restauration est aléatoire et n'est jamais écrit.
- Aucune base n'est accessible depuis le réseau.
- Aucun appel réseau sortant au démarrage du dashboard : l'appel de Streamlit vers un service d'adresse IP
  publique est désactivé.
- Les seuls appels externes de la mission sont deux requêtes publiques de métadonnées bibliographiques (Crossref et
  DataCite, sur deux DOI) et le téléchargement de l'image de base Python et des paquets épinglés.

## 4. Registre des problèmes

Le détail figure dans `08_Correction_Tracking.md` §3–4. Sur les 35 problèmes du registre initial :

| Statut | Nombre |
|---|---|
| Corrigé et vérifié | **7** (P1-01, P1-07, P2-02, P2-12, P2-15, P2-16, P3-04) |
| Partiellement corrigé | 19 |
| Non corrigé | 7 |
| Bloqué | 1 (P2-18, Git) |
| Non retenu avec justification | 1 (P2-03) |

Sur les 27 problèmes restants, 17 dépendent principalement de la réécriture du rapport ou du poster.

## 5. Nouveaux problèmes trouvés pendant la mission

Ils sont enregistrés comme N-06 à N-13 dans `08_Correction_Tracking.md`.

| ID | Problème | Statut |
|---|---|---|
| N-06 | notebook 13 : statut Neo4j « indisponible » périmé | corrigé et vérifié |
| N-07 | notebook 04 obsolète (installation, modèle v1, contrôle trompeur) | corrigé et vérifié |
| N-08 | une figure régénérée sans archive de sa version antérieure | procédure corrigée ; ancienne version perdue |
| N-09 | appel externe de Streamlit au démarrage | corrigé et vérifié |
| N-10 | contrainte d'unicité manquante (segments narratifs) | corrigé et vérifié |
| N-11 | ancien conteneur et volume Neo4j v1 | conservés ; décision du propriétaire |
| N-12 | nombres et verdicts écrits à la main dans le dashboard | corrigé et vérifié |
| N-13 | chiffre erroné de l'audit initial (19 doublons au lieu de 14) | erratum |

Défauts propres au dashboard, trouvés et corrigés pendant l'inspection visuelle : 24 (22 dans les pages, 2 dans le déploiement Docker), listés dans `suivi/Audit/14` §3.

## 6. Modifications nécessaires du rapport et du poster

Elles sont **signalées, non faites**, puisque le rapport et le poster ne doivent pas être finalisés avant
validation. Les numéros de ligne renvoient à `reports/report_source.md` et `poster/poster_template.tex`, sources
dont dérivent `rapport.md`, `latex/rapport.tex` et `poster.tex`.

| # | Où | Modification | Problème |
|---|---|---|---|
| 1 | titre ou sous-titre, §3, conclusion, poster | adopter la problématique validée et Q1–Q4 ; répondre explicitement « ni confirmée ni réfutée : non testable avec ces sources » | P0-01 |
| 2 | rapport | ajouter E2 (contribution principale) et la matrice de disponibilité (Q4) ; présenter E1 comme secondaire | P0-01, P2-05 |
| 3 | rapport l. 47 ; poster l. 107 | « l'ε-contrainte peut atteindre tout point du front, y compris non supporté, si la grille est assez fine » (et non « atteint tout le front ») | P1-05 |
| 4 | rapport l. 189 ; poster l. 133 | retirer « incertitude réaliste » : formulation conditionnelle, robustesse du modèle | P1-04 |
| 5 | rapport §8, l. 98 | « aucune relation documentaire sans source (Q03 : 0 sur 11 types) » ; les relations d'analyse n'ont pas de source par construction | P1-07 |
| 6 | rapport l. 78 | « indicateurs indirects » au lieu d'« indicateurs économiques » | P2-09 |
| 7 | rapport §9 (ou nouveau §) | validité du modèle : chemin élémentaire (Babylone visitée deux fois), destination fixée, armée divisée, décisions séquentielles | P1-06 |
| 8 | rapport | effet de ρ non significatif (conclusion v1 abandonnée) ; trivialité stratifiée (17,9 % et 35,3 %) | P1-02, P1-03 |
| 9 | rapport §13 | la somme pondérée manque des points pour deux raisons : la théorie (25,7 % de supportés) et la grille (61,8 % trouvés) | P2-04 |
| 10 | rapport | définir les normalisations ; dire que le PLNE v2 n'a pas de terme de départage | P2-06, P3-06 |
| 11 | rapport | heuristiques présentées comme points de comparaison (PLNE optimal en 56,7 s au plus à n = 60) | P2-01 |
| 12 | rapport | intervalles de Wilson et bootstrap déjà calculés : les reporter | P2-12 |
| 13 | rapport et poster | reprendre les méthodes RO du notebook 14 (simplexe, grand M, dualité, sensibilité, séparation et évaluation) | DM-RO |
| 14 | rapport et poster | Neo4j comme registre de provenance (Q12, Q13) | P2-16 |
| 15 | bibliographie, texte et poster | Bosworth 1993 (1re éd. 1988) ; de Graauw et al. 2013, « Harbours » (le poster écrit « de Graauw 2014 », l. 70 de `poster.tex`) ; regénérer `rapport.md` (« A. B.. », « and ») | P3-01 |
| 16 | poster | références essentielles, noms (à fournir), figures lisibles (texte ≥ 14 pt) | P1-08, P2-13 |
| 17 | rapport | compléter méthodologie et annexes ; numéroter les figures | P3-07 |
| 18 | rapport | limites : verdicts de lecture à relire par l'équipe ; Quinte-Curce absent | N-03 |

## 7. Réévaluation selon le barème de l'audit

Même barème que `suivi/Audit/05` et `13_DM2_Bilan_et_Reevaluation.md` : 18 dimensions notées sur 20, 8 blocs pondérés.
**Aucun point n'est accordé pour une amélioration seulement prévue.**

- **A, travail actualisé** : code, données, expériences, Neo4j, dashboard, notebooks et documentation ; le
  rapport et le poster n'y entrent pas.
- **B, état global** : ce qu'un correcteur verrait aujourd'hui, rapport et poster v1 compris.

**Le dashboard ne compense pas le rapport ni le poster** : il n'améliore aucune note de B8 et ne corrige aucune
affirmation du rapport.

Points de départ : A ≈ 14,3 et B ≈ 13,3 après le recentrage RO (partie 1) ; initial ≈ 12,4.

| Bloc | Dimension | Initiale | A avant | **A** | B avant | **B** | Changement et preuve |
|---|---|---|---|---|---|---|---|
| B1 | Pertinence de la problématique | 11 | 14 | **14** | 12 | **12** | aucun : le rapport et le poster annoncent encore la question initiale |
| B1 | Originalité | 13 | 14 | **14** | 14 | **14** | aucun |
| B1 | Cohérence globale | 12 | 14 | **15** | 11 | **11** | A : chaîne vérifiée de bout en bout (44 chiffres recalculés, notebooks réexécutés sans erreur, données brutes inchangées, A7 propagé) ; B : le rapport v1 contredit toujours les résultats |
| B2 | Sources et données | 13 | 13 | **13** | 13 | **13** | corrections ponctuelles (P3-04, P2-15, deux licences, bibliographie) ; verdicts toujours à relire, P2-07 et P2-19 ouverts |
| B2 | Analyse exploratoire | 12 | 13 | **14** | 13 | **13** | A : exploration interactive (carte des entités étendues, chronologie, qualité, couverture) ; B : le rapport garde l'analyse v1 |
| B3 | Rigueur mathématique | 14 | 16 | **16** | 15 | **15** | aucun |
| B3 | Optimisation multicritère | 14 | 16 | **16** | 15 | **15** | le laboratoire illustre l'existant, sans théorie nouvelle ; P1-05 reste dans le rapport |
| B4 | Algorithmes | 12 | 13 | **13** | 13 | **13** | aucun |
| B4 | Protocole expérimental | 11 | 16 | **16** | 14 | **14** | aucun |
| B4 | Validité des conclusions | 12 | 15 | **15** | 12 | **12** | verdicts dérivés et chiffres recalculés, mais conclusions inchangées ; le rapport porte encore P1-03, P1-04, P1-05 |
| B5 | Théorie des graphes | 11 | 13 | **13** | 13 | **13** | aucun |
| B5 | Neo4j | 10 | 10 | **15** | 10 | **14** | Docker réparé et professionnalisé ; P1-07, P2-15, P2-16, P3-04 corrigés et vérifiés ; 16 requêtes documentées avec résultats réels ; validation 12/12 ; sauvegarde restaurée ; intégration au dashboard. Restent : aucun algorithme de graphe dans Neo4j, et en B la phrase fausse du rapport §8 |
| B6 | Validité historique | 14 | 15 | **15** | 15 | **15** | aucun (la note « validité du modèle » précise une limite déjà connue) |
| B7 | Qualité du code | 14 | 15 | **16** | 15 | **16** | dashboard modulaire, 38 tests dont les cas d'échec, client Neo4j sûr, outils de validation |
| B7 | Reproductibilité | 13 | 15 | **16** | 15 | **16** | pile Docker complète, environnement neuf (126 tests), notebooks 02–14 en noyaux neufs avec contrôle des empreintes, sauvegarde restaurable ; toujours sans Git |
| B8 | Rapport | 12 | — | — | 12 | **12** | non révisé (à la demande) |
| B8 | Poster | 11 | — | — | 11 | **11** | non révisé |
| B8 | Documentation | 13 | 15 | **16** | 14 | **15** | guides Neo4j/Docker, dashboard et soutenance, README, audits finaux ; documentation v1 (`QUESTIONS_AND_ANSWERS.md`…) non mise à jour |

**Calcul** (moyenne simple dans chaque bloc, puis poids du barème) :

| Bloc | Poids | Initial | A avant | **A** | B avant | **B** |
|---|---|---|---|---|---|---|
| B1 Problématique | 0,15 | 12,00 | 14,00 | **14,33** | 12,33 | **12,33** |
| B2 Données | 0,15 | 12,50 | 13,00 | **13,50** | 13,00 | **13,00** |
| B3 Modélisation | 0,20 | 14,00 | 16,00 | **16,00** | 15,00 | **15,00** |
| B4 Méthodes et résultats | 0,20 | 11,67 | 14,67 | **14,67** | 13,00 | **13,00** |
| B5 Graphes | 0,10 | 10,50 | 11,50 | **14,00** | 11,50 | **13,50** |
| B6 Histoire | 0,05 | 14,00 | 15,00 | **15,00** | 15,00 | **15,00** |
| B7 Ingénierie | 0,05 | 13,50 | 15,00 | **16,00** | 15,00 | **16,00** |
| B8 Communication | 0,10 | 12,00 | 15,00 (documentation seule) | **16,00** (documentation seule) | 12,33 | **12,67** |
| **Total** | 1,00 | **≈ 12,4** | ≈ 14,3 | **≈ 14,9** | ≈ 13,3 | **≈ 13,6** |

Calcul de A : 0,15 × 14,33 + 0,15 × 13,50 + 0,20 × 16,00 + 0,20 × 14,67 + 0,10 × 14,00 + 0,05 × 15,00 + 0,05 × 16,00
+ 0,10 × 16,00 = 14,86. Calcul de B : 1,850 + 1,950 + 3,000 + 2,600 + 1,350 + 0,750 + 0,800 + 1,267 = 13,57.

### Lecture par nature de qualité

| Qualité | Dimensions | A | B |
|---|---|---|---|
| Scientifique | B1, B2, B3, B4, B6 et théorie des graphes (12 dimensions) | ≈ 14,5 | ≈ 13,3 |
| Technique | Neo4j, code, reproductibilité | ≈ 15,7 | ≈ 15,3 |
| Présentation | rapport, poster, documentation | documentation 16 (rapport et poster non évalués) | ≈ 12,7 |
| Dashboard (hors barème) | — | support de soutenance solide : chiffres vérifiés, tests, comportements d'échec explicites | **ne remplace pas** le rapport ni le poster |

**Lecture.**

- La mission fait gagner environ **0,6 point** au travail actualisé (A : 14,3 → 14,9). L'essentiel vient de Neo4j
  (bloc B5), puis de l'ingénierie, de la documentation et de la cohérence démontrée.
- L'état global (B) ne gagne qu'environ **0,3 point** (13,3 → 13,6). Un correcteur lit encore le rapport et le
  poster v1, qui contredisent les résultats v2 : la cohérence globale (11) et la communication (12,67) restent les
  points faibles.
- La réécriture du rapport et du poster (§6) est désormais le principal levier, de loin. Elle porterait B au
  niveau de A, environ 14,5 à 15, sans nouvelle expérience.
- Ces notes sont **indicatives** : elles ne remplacent pas le barème du professeur.

## 8. Décisions qui restent au propriétaire du projet

| # | Décision | Recommandation |
|---|---|---|
| 1 | Valider les résultats et lancer la réécriture du rapport et du poster (§6) | à faire en priorité |
| 2 | Relire les verdicts de lecture des sources (160 mentions) | indispensable avant diffusion |
| 3 | Fournir les noms des étudiants, de l'encadrant et de l'établissement | requis pour le poster |
| 4 | Créer un dépôt Git dédié à `RO/` (le dépôt englobant est partagé avec un autre projet) | recommandé |
| 5 | Supprimer ou conserver l'ancien conteneur `ro-neo4j` et le volume `ro_neo4j_data` (sauvegardés) | conserver jusqu'à la soutenance |
| 6 | Retirer les résidus v1 (`neo4j/data/`, `notebooks/Data/`, fichiers `*_quick`, `nbrun_*.err`) et les données inutilisées | après la soutenance |
| 7 | Reprendre la revue pas à pas du notebook 14 (étape 5 : test « chemin supporté » et lemme de Farkas) | en suspens |
