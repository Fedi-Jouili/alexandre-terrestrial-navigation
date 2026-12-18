# 08 — Suivi des décisions et des corrections

> Registre tenu à jour pendant la refonte. Statuts de clôture (2026-12-12) : **Corrigé et vérifié** ·
> **Partiellement corrigé** (anciennement « Partiellement résolu ») · **Non corrigé** (anciennement « À traiter ») ·
> **Bloqué** · **Non applicable** · **Non retenu avec justification**. Version précédente archivée :
> `suivi/Audit/archive/08_Correction_Tracking_avant_cloture_20261212.md`.
> Règle : un problème n'est « Corrigé et vérifié » que si son critère de vérification (`03_Issues_Register.md`) est
> satisfait par un test, un recalcul ou une requête — jamais par la seule modification d'un texte.

## 1. Journal des décisions méthodologiques

| # | Date | Décision | Statut | Trace |
|---|---|---|---|---|
| DM1 | 2026-12-11 | **Option D** : le volet RO étudie la testabilité de l'hypothèse d'optimalité. Titre conservé : *Alexandre le Grand — Le conquérant optimal ?* Problématique : *À quelles conditions la théorie des graphes et l'optimisation multicritère permettent-elles de tester si un itinéraire historique résulte d'un compromis optimal entre valeur, difficulté et coût de déplacement — et les sources sur la campagne d'Alexandre (334–323 av. J.-C.) satisfont-elles ces conditions ?* Sous-questions Q1–Q4 = fil conducteur de tout le projet. | **Validée** | message de validation du 2026-12-11 ; `suivi/PROJECT_STATUS.md` §9 |
| DM1-a | 2026-12-11 | Exigences ajoutées à la validation : distinguer explicitement Pareto-optimalité, optimalité pondérée, compatibilité avec des préférences, identification des préférences, discrimination optimisateur / aléatoire, rationalité limitée, optimalité historique / mathématique ; étudier la littérature correspondante ; approfondir et vérifier le pilote avant toute généralisation ; exploiter sérieusement les sources (dont Quinte-Curce si disponible) ; séparer expériences d'algorithmes et expériences de testabilité, la seconde famille étant la contribution principale. | **Validée** (fait partie de DM1) | idem |
| DM2 | 2026-12-11 | Refonte du benchmark et protocole de l'expérience de testabilité (`10_DM2_Experimental_Protocol.md`) | **Validée définitivement (DM2.1–DM2.9) ; protocole gelé v1.0 ; exécutée** (E1, E2, volet historique) ; amendements A1–A7 consignés au §19 du protocole (A7 postérieur à la lecture des résultats E2, valeurs d'avant correction publiées) | message de validation du 2026-12-11 ; `suivi/Audit/11_DM2_Experimental_Results.md` |
| DM-RO | 2026-12-12 | **Recentrage du projet sur la recherche opérationnelle** après DM2 : le projet relève d'un cours de RO, pas d'histoire ni de science des données. Méthodes RO au premier plan (modèle PLNE et MTZ, plus courts chemins, séparation et évaluation, simplexe, grand M, dualité, analyse de sensibilité, multicritère) ; histoire et statistiques en contexte ou en annexe ; ajouts RO seulement s'ils découlent du modèle existant. | **Validée ; partie 1 réalisée** (notebook 14, `src/optimization/simplex.py`, 10 tests) | message de l'utilisateur du 2026-12-12 ; `suivi/Audit/14_RO_Recentrage.md` |
| DM3 | — | Expérience de testabilité : périmètre définitif (intégré à la proposition DM2) | À présenter | — |
| DM4 | — | Extraction des observations quantitatives multi-sources | À présenter | — |
| DM5 | 2026-12-12 | Rôle de Neo4j : **registre de provenance interrogeable** (aucun calcul d'itinéraire), conformément au plan S7 et à la mission du 2026-12-12 | **Réalisé** (mission de validation finale) | `documentation/NEO4J_DOCKER_GUIDE.md` |
| DM6 | — | Validité du modèle (graphe d'événements) | À présenter | — |
| DM7 | — | Questions pratiques (Git, résidus, noms, ports Neo4j, benchmark public) | **En partie réalisé** : ports Neo4j sur 127.0.0.1 et Docker Compose ; Git, résidus et noms restent à décider par le propriétaire | `compose.yaml` ; §3 (P2-18, P3-02, P1-08, N-11) |
| DM-FINAL | 2026-12-12 | Mission de validation finale : audit scientifique et technique, Neo4j et Docker professionnalisés, dashboard scientifique (11 pages), documentation ; rapport et poster **non** réécrits | **Réalisée** | `13_Final_Scientific_and_Technical_Validation.md`, `14_Dashboard_Validation.md` |

## 2. Constats établis pendant la refonte

| Date | Constat | Conséquence |
|---|---|---|
| 2026-12-11 | La dégénérescence de la pondération égale est **structurelle**, pas un effet de normalisation : sur 30 instances par cellule (n = 10 et 12, densité 0,35), la part d'optima égaux au plus court chemin vaut 30–80 % avec les échelles ΣP/ΣD/n·C̄ et 40–80 % avec la normalisation idéal–nadir. La recommandation « remplacer la normalisation » de l'audit (P1-02) et du plan (S3, point 2) **ne corrige donc pas** le problème. | DM2 traite la trivialité par la conception des problèmes testés et par la stratification, pas par la normalisation seule |
| 2026-12-11 | Fondements DM2 [pilote] : Proposition 1 et Cor. 2–5 vérifiés (0 violation) ; contre-exemples (a)–(c) confirmés ; calibrage E1 (48 instances, aucune heuristique exécutée) : PLNE 96/96 optimale, OP-CD trivial à 31 % avec la règle v0.1 et 21 % avec la règle du milieu ; queues de \|𝒫\| ≤ 167 206 ; 4 figures dans `suivi/Audit/figures/`. | protocole v0.2 (fichier 10) |
| 2026-12-11 | Correction : la définition de Pareto-optimalité donnée dans un message (« meilleure sur les trois critères à la fois ») était celle de l'efficacité faible. | corrigée dans le protocole v0.2, §0 |
| 2026-12-11 | Calibrage de l'énumération : nombre de chemins s–t de 1 à ≈ 33 000 pour n ≤ 14 et densité ≤ 0,5 (sauf n = 14, densité 0,5 : > 260 000) ; à n fixé, le nombre de chemins varie de deux ordres de grandeur selon la densité. | les niveaux de facteurs de DM2 sont choisis dans le domaine énumérable ; la taille et le nombre d'alternatives peuvent être séparés |
| 2026-12-11 | Exécution confirmatoire : OP-CD trivial dans 35,3 % des instances (pilote : 20,8 %) ; le pilote sous-estimait la trivialité. | stratification maintenue, aucune instance retirée (`suivi/Audit/11` §3.2) |
| 2026-12-11 | Queue lourde de \|𝒫\| : jusqu'à 568 811 chemins (pilote : 167 206) dans les cellules n = 14, densité 0,35. | calcul parallèle par répétition (A4) |
| 2026-12-11 | Couverture v1 de la somme pondérée décomposée : 25,7 % des points sont supportés (borne théorique) ; la grille en trouve 61,8 %. | P2-04 expliqué (`results/v2/fronts_v1_decomposition.csv`) |
| 2026-12-11 | Chemins « jumeaux » (mêmes critères, données arrondies) et bruit flottant dans les départages d'O-WS et d'O-EPS : détectés après lecture des résultats E2. | A7 : 54 instances recalculées, conclusions comparées avant / après (`suivi/Audit/11` §4.10) |
| 2026-12-12 | Sans P ni D (Cor. 4), le test « nécessairement efficace » se réduit à « chemin le moins cher » : C-C est remplie mais dégénérée. | limite publiée ; décision D-a proposée (`suivi/Audit/11` §12) |
| 2026-12-12 | Cause de l'échec Docker du 2026-12-11 : délai dépassé à l'import de la distribution WSL (journal Docker Desktop). Après redémarrage de Windows, Docker a réenregistré sa distribution sans réinitialisation ; le disque de données (7,12 Go) était intact. | Neo4j rétabli sans perte ; P2-16 débloqué |
| 2026-12-12 | Propagation d'A7 vérifiée : analyses, figures, notebook 12 et suivi/Audit/11–13 sont postérieurs aux dernières données corrigées. | aucune valeur d'avant A7 n'est lue par le dashboard |
| 2026-12-12 | Chiffre de l'audit initial sur P2-15 (19 doublons) inexact : 14 doublons orientés (3 174 − 14 = 3 160 relations en base). | erratum N-13 |
| 2026-12-12 | Sauvegarde Neo4j restaurée dans une instance isolée : comptes identiques (9 627 nœuds, 34 016 relations). | procédure `tools/neo4j_backup.py --verifier` |
| 2026-12-12 | Vérification indépendante des chiffres du dashboard : 44 sur 44 retrouvés ; cinq valeurs clés identiques à `suivi/Audit/11`. | `suivi/Audit/14_Dashboard_Validation.md` §4 |

## 3. Suivi des problèmes — clôture du 2026-12-12

Statut final de chacun des 35 problèmes du registre initial (`03_Issues_Register.md`) et des 13 problèmes
nouveaux. « Partiellement corrigé » signifie le plus souvent que la correction scientifique ou technique est faite
et vérifiée, mais que le **rapport** ou le **poster** restent à réécrire : ils ne doivent pas être finalisés avant
validation. Les modifications qu'ils nécessitent sont listées dans
`13_Final_Scientific_and_Technical_Validation.md` §6.

| ID | Gravité | Statut | Preuve, dernière action | Reste à faire |
|---|---|---|---|---|
| P0-01 | P0 | **Partiellement corrigé** | DM1 : la problématique validée est traitée de bout en bout. E2 mesure les conditions d'un test (C-A à C-D), Q4 les confronte aux sources (0 condition disponible sur 12), et le dashboard est organisé par Q1–Q4 avec une réponse explicite (pages Testabilité et Conclusions). | titre, §3 et conclusion du rapport, poster |
| P1-01 | P1 | **Corrigé et vérifié** | Environnement **neuf** (2026-12-12) : `pip install -r requirements.txt` installe 106 paquets, `pip check` ne signale aucun conflit, et les **126 tests** réussissent (`results/v2/validation/environnement_neuf_final.txt`). Streamlit et Plotly ont été ajoutés et épinglés. | — |
| P1-02 | P1 | **Partiellement corrigé** | E1 v2 stratifié (global, trivial, non trivial), part d'optima triviaux publiée (OP-C 17,9 %, OP-CD 35,3 %), recalculée indépendamment depuis `e1_raw.jsonl` et affichée par le dashboard | rapport |
| P1-03 | P1 | **Partiellement corrigé** | ρ non significatif (p de Holm 0,058), placebo OP-C (OR 1,32 [0,81 ; 2,15]) ; conclusion v1 abandonnée (`suivi/Audit/11` §7, dashboard E1 §4) | rapport |
| P1-04 | P1 | **Partiellement corrigé** | Notebook 09 corrigé et réexécuté : formulation conditionnelle (« si les paramètres n'étaient connus qu'à… »), étude de robustesse du **modèle**, aucune occurrence de « réaliste » ni de « voire optimiste ». L'analyse v2 (E2, scénarios ε, m, κ) est présentée comme scénarios déclarés. | `report_source.md` l. 189 ; poster l. 133 |
| P1-05 | P1 | **Non corrigé** | énoncé inchangé dans le rapport et le poster (hors périmètre tant qu'ils ne sont pas réécrits) | rapport l. 47 ; poster l. 107 (formulation proposée dans 03) |
| P1-06 | P1 | **Partiellement corrigé** | hypothèses H1, U, K, W classées « non vérifiables » dans la matrice ; le dashboard calcule et affiche que la séquence documentée repasse par Babylone (événements 13 et 25) : ce n'est pas un chemin élémentaire, alors que les contraintes MTZ l'imposent (page Testabilité, « Validité du modèle ») | §9 du rapport |
| P1-07 | P1 | **Corrigé et vérifié** | Q03 compte les sources nulles, vides ou « inconnue » : **0** sur 11 types documentaires ; plus de repli `'inconnue'` à l'import ; aucune observation à valeur inconnue (P3-04) ; nature des indicateurs explicite ; validation Neo4j 12/12 ; dump restauré identique | phrase du rapport §8 (l. 98) : écrire « aucune relation documentaire sans source », car les relations d'analyse n'en ont pas par construction |
| P1-08 | P1 | **Non corrigé** | poster non retouché ; noms des auteurs, de l'encadrant et de l'établissement non fournis (ils ne seront pas inventés) | noms à fournir ; références et formulations à corriger dans le poster |
| P2-01 | P2 | **Partiellement corrigé** | E1 v2 : le PLNE prouve l'optimum en 56,7 s au plus (n = 60) ; les heuristiques sont présentées comme points de comparaison (dashboard E1 §5) ; voisinage non enrichi (pas de 2-opt) | rapport |
| P2-02 | P2 | **Corrigé et vérifié** | recuit à 10 graines par instance (E1 v2) ; renvoi faux du notebook 08 corrigé (renvoi vers E1 v2, notebook 11), notebook réexécuté sans erreur | — |
| P2-03 | P2 | **Non retenu avec justification** | depuis DM1 et DM2, les méthodes de génération de front ne sont plus évaluées (E1 compare des problèmes mono-objectif sous budgets ; E2 énumère exactement les chemins) ; les résultats v1 concernés ne sont pas repris | ne pas réutiliser les chiffres v1 de l'ε-contrainte sans cette réserve |
| P2-04 | P2 | **Partiellement corrigé** | décomposition recalculée : 25,7 % des points supportés en moyenne par instance, dont 61,8 % trouvés par la grille ; notebook 07 nuancé (les deux causes) et réexécuté | rapport §13 |
| P2-05 | P2 | **Partiellement corrigé** | quantifié et testé (H2a, H2a′, H2b confirmées) ; c'est le cœur d'E2 et du dashboard (page E2 §2) | rapport |
| P2-06 | P2 | **Partiellement corrigé** | normalisations v2 définies dans le protocole (E2 : r = étendue de l'ensemble efficace, fixe) et affichées (dashboard Modélisation) | docstring de `scalar.py` ; rapport |
| P2-07 | P2 | **Non corrigé** | filtre temporel inchangé ; il ne touche que l'ensemble de contexte, pas les 24 lieux d'épisodes ; libellé du dashboard précisé (« filtre large ») | critère `timePeriodsKeys` dans le pipeline (régénère les données traitées) |
| P2-08 | P2 | **Partiellement corrigé** | dashboard : losange « point représentatif » pour les 6 entités étendues (E02, E15, E20, E21, E22, E23), aucun segment tracé entre les lieux | somme de 12 828 km (notebook 09 v1) et rapport |
| P2-09 | P2 | **Partiellement corrigé** | Neo4j : nature explicite des indicateurs (« proximité d'un port antique (indicateur indirect) », « classification Pleiades », « géographie moderne (indicateur indirect) ») | nom du fichier `economic_indicators.csv` ; rapport l. 78 |
| P2-10 | P2 | **Partiellement corrigé** | attribution de Diodore XVII corrigée (Welles, Loeb vol. VIII, 1963, au lieu d'Oldfather) ; conditions du jeu de données des ports (« Custom terms ») vérifiées sur DataCite ; ancienne version archivée (`Data/metadata/archive/`) | 41 mentions « à vérifier » restantes |
| P2-11 | P2 | **Partiellement corrigé** | 24 références vérifiées (protocole §19) ; `references.bib` corrigé (P3-01) | revue dans le rapport |
| P2-12 | P2 | **Corrigé et vérifié** | intervalles de Wilson et IC bootstrap dans `results/v2`, affichés par le dashboard (E1, E2) | rapport |
| P2-13 | P2 | **Non corrigé** | poster non retouché | figures du poster |
| P2-14 | P2 | **Non corrigé** | pas d'encadré de 10 questions dans les notebooks 01–10 ; le guide de soutenance du dashboard couvre les questions probables | encadrés pédagogiques |
| P2-15 | P2 | **Corrigé et vérifié** | journal d'import : 4 468 connexions, 1 294 écartées (extrémité hors des lieux retenus), 14 paires orientées en double, **3 160 importées**, égal à la base. Erratum : l'audit annonçait 19 doublons, chiffre incompatible avec 3 160 (14 doublons orientés, 22 non orientés). | — |
| P2-16 | P2 | **Corrigé et vérifié** | rôle assumé (registre de provenance interrogeable) ; 16 requêtes documentées, dont chaînes de provenance (Q12) et plus court chemin auteur → condition (Q13), exécutées en direct par le dashboard ; Docker réparé (cause : WSL bloqué) | — |
| P2-17 | P2 | **Partiellement corrigé** | notebook 09 : médiane et étendue des variations affichées, l'exemple invraisemblable (Gaza de Sogdiane) n'est plus utilisé ; notebook réexécuté | rapport, s'il reprend l'exemple |
| P2-18 | P2 | **Bloqué** | décision du propriétaire du projet : dépôt Git dédié à `RO/` ; aucune opération Git faite, car le dépôt englobant est partagé avec un autre projet. `.gitignore` et `.dockerignore` sont prêts. | décision DM7 |
| P2-19 | P2 | **Non corrigé** | `Data/raw/awmc/` et l'archive Pleiades restent inutilisés ; dépendance du pipeline au notebook 01 inchangée | documenter ou retirer (accord requis) |
| P3-01 | P3 | **Partiellement corrigé** | `references.bib` : Bosworth (année 1993, note « 1re éd. 1988 ») et de Graauw et al. (2013, « Harbours », trois auteurs) corrigés d'après Crossref et DataCite ; nœud Neo4j de la source mis à jour ; affichage du dashboard correct (« Michał », « ; ») ; original archivé | `rapport.md` à regénérer (« A. B.. », « and ») ; mentions « 1988 » et « 2014 » du texte |
| P3-02 | P3 | **Partiellement corrigé** | résidus identifiés (`neo4j/data/`, `notebooks/Data/`, `results/nbrun_*.err`, `*_quick`), exclus par `.gitignore` et `.dockerignore`, non supprimés | suppression éventuelle (accord requis) |
| P3-03 | P3 | **Partiellement corrigé** | le dashboard ne contient aucun chiffre saisi à la main et 44 chiffres sont vérifiés par outil (`tools/verify_dashboard_numbers.py`) ; les nouveaux guides citent des chiffres datés et vérifiés | `documentation/*.md` v1 |
| P3-04 | P3 | **Corrigé et vérifié** | requête : 0 observation sans valeur ; 23 altitudes inconnues non importées (journal) | — |
| P3-05 | P3 | **Partiellement corrigé** | import Neo4j testé (12 contrôles, idempotence, persistance, restauration) ; Q6 remplacée par Q05 ; tests du client Neo4j | tests de `epsilon_constraint_front` et de la sensibilité |
| P3-06 | P3 | **Partiellement corrigé** | PLNE v2 sans terme de départage, documenté dans le protocole | une phrase dans le rapport |
| P3-07 | P3 | **Non corrigé** | rapport non réécrit | rapport |
| N-01 | nouveau (P1) | **Corrigé et vérifié** | `generate_v2` calibre le mélange à partir de ρ ; corrélation réalisée conforme dans toutes les cellules E1 ; tests | — |
| N-02 | nouveau (P1) | **Corrigé et vérifié** | sensibilité recalculée sans la pondération dégénérée (`results/v2/sensitivity/summary.json`) | — |
| N-03 | nouveau (P2) | **Partiellement corrigé** | 160 mentions chiffrées lues une à une (137 d'Arrien, 23 de Diodore et Plutarque), classées par portée et reliées dans Neo4j | relecture humaine des verdicts de lecture ; informations qualitatives non chiffrées |
| N-04 | nouveau (P3) | **Corrigé et vérifié** | nouveaux ports publiés sur 127.0.0.1 seulement (`docker port`) ; volume nommé ; `compose.yaml` | — |
| N-05 | nouveau (P3) | **Corrigé et vérifié** | erratum ajouté au registre (03, P2-05) : parts moyennes recalculées, 61 %, 17 % et 3,1 % | — |
| N-06 | nouveau (P2) | **Corrigé et vérifié** | le notebook 13 affichait « Neo4j indisponible » (rapport du 2026-12-11, Docker bloqué) : import relancé (fichiers dérivés identiques au bit près, comptes inchangés), notebook réexécuté | — |
| N-07 | nouveau (P2) | **Corrigé et vérifié** | notebook 04 obsolète (`docker run`, modèle v1, contrôle de provenance trompeur, Q6) : reconstruit et exécuté (idempotence démontrée, Q03, Q15, catalogue) | — |
| N-08 | nouveau (P3) | **Partiellement corrigé** | la figure `04_graph/place_degree_distribution` a été régénérée sans archive de l'ancienne version (dossier non versionné) ; elle reflète maintenant le graphe corrigé (P2-15). Procédure corrigée : `tools/run_notebooks.py` archive toute version antérieure (`results/archive_runs/`). | ancienne figure non récupérable |
| N-09 | nouveau (P3) | **Corrigé et vérifié** | Streamlit interrogeait un service externe au démarrage (« External URL ») : `browser.serverAddress` fixé, plus d'appel sortant (journal du conteneur) | — |
| N-10 | nouveau (P3) | **Corrigé et vérifié** | `NarrativeSegment` sans contrainte d'unicité : ajoutée (10 contraintes), validation repassée | — |
| N-11 | nouveau (P3) | **Bloqué** | ancien conteneur `ro-neo4j` et volume `ro_neo4j_data` conservés intacts ; volume sauvegardé (`neo4j/backups/ro_neo4j_data_20261212T124503.tgz`, SHA-256) | décision du propriétaire : conserver ou supprimer |
| N-12 | nouveau (P2) | **Corrigé et vérifié** | des nombres et verdicts étaient écrits à la main dans des pages du dashboard (exacts, mais figés) : tous sont dérivés des fichiers ; 44/44 chiffres vérifiés | — |
| N-13 | nouveau (P3) | **Corrigé et vérifié** | chiffre de l'audit sur les doublons de connexions (19) : erratum, la valeur exacte est 14 (voir P2-15) | — |

## 4. Bilan de la clôture

| Statut | Registre initial (35) | Nouveaux (13) |
|---|---|---|
| Corrigé et vérifié | 7 : P1-01, P1-07, P2-02, P2-12, P2-15, P2-16, P3-04 | 10 |
| Partiellement corrigé | 19 | 2 (N-03, N-08) |
| Non corrigé | 7 : P1-05, P1-08, P2-07, P2-13, P2-14, P2-19, P3-07 | 0 |
| Bloqué (décision du propriétaire) | 1 : P2-18 | 1 (N-11) |
| Non retenu avec justification | 1 : P2-03 | 0 |
| Non applicable | 0 | 0 |

Sur les 27 problèmes non entièrement corrigés (hors P2-03, non retenu) :

- **17 dépendent principalement de la réécriture du rapport ou du poster**, suspendue jusqu'à validation : P0-01,
  P1-02, P1-03, P1-04, P1-05, P1-06, P1-08 (qui exige aussi les noms), P2-01, P2-04, P2-05, P2-06, P2-09, P2-11,
  P2-13, P2-17, P3-06 et P3-07 ;
- **3 attendent une décision ou un accord du propriétaire** : P2-18 (Git), P2-19 et P3-02 (fichiers à retirer) ;
- **7 sont des compléments** de données ou de documentation : P2-07, P2-08 (somme du notebook 09 v1), P2-10,
  P2-14, P3-01, P3-03 et P3-05.

## 5. Révision de la matrice de testabilité (2026-12-13)

Voir `suivi/Audit/15_Revision_Matrice_Testabilite.md`.
- Nouveaux errata : N-14 (note de Perrin), N-15 (suppléments modernes de Quinte-Curce retirés ; A093 supprimé), N-16 (mot *milia* restitué en Curt. 5.6), N-17 (doublons entre jeux DM2 et révision ; rattachement de Diod. XVII.110), N-18 (U06 : Strabon 15.2.4).
- N-03 (Quinte-Curce non obtenu) : **levé** ; texte latin lu sans les suppléments modernes.
- P2-19 (géographie historique) : **traité en partie** (couche des routes AWMC et relations Pleiades datées ; Hérodote, Xénophon).
- Rapport et poster : à régénérer ; le test des chiffres clés signale volontairement l'écart.

## 6. Version 3 et finalisation (2026-12-13 → 2026-12-16)

Détail et preuves : `suivi/Audit/16_V3_Logistique_Resistance_et_Finalisation.md`.

| N° | Correction | Statut |
|---|---|---|
| N-19 | Température maximale : `T2M_MAX` (maximum absolu) et `T2M_MAX_AVG` (moyenne des maxima mensuels) remplacés par la moyenne des maxima journaliers, calculée sur les séries journalières POWER ; écart consigné dans `experiments/PROTOCOL_v3_ecarts.md` | **corrigé** (alertes 303 → 152) |
| N-20 | « Cinq jours » de Diodore 17.68 / Quinte-Curce 5.3.17 comptés depuis l'Uxiane, pas depuis Suse | **corrigé** (non utilisé comme validation) |
| N-21 | PL des dépôts : contrainte de couverture de chaque arc ajoutée (stock négatif en route interdit) ; test de non-régression | **corrigé** (grand M = énumération 60/60) |
| N-22 | Dépôt « ouvert » sans livraison compté | **corrigé** |
| N-23 | Pages p13–p16 absentes de la navigation | **corrigé** (16 pages, test) |
| N-24 | `key_numbers.json`, rapport et poster v1 obsolètes (fichiers bruts et sources) | **corrigé** (archives `reports/archive_avant_v3_20261216/`, `poster/archive_avant_v3_20261216/`) |
| D-v3 | Décision de mission (2026-12-16) : optimisation sur réseaux abstraits seulement ; volet historique descriptif ; script d'optimisation des cas réels archivé sans résultat | **appliqué** |
