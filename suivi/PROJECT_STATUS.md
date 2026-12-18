# État du projet

Dernière mise à jour : 2026-12-16. Plan : `suivi/PROJECT_PLAN.md`. Chiffres : `results/key_numbers.json` (v1/v2) et
`results/v3/v3_summary.json` (v3).

> **État actuel : §11 (version 3 et finalisation du 2026-12-16).** État précédent : §10 (validation finale du 2026-12-12). Refonte scientifique depuis le 2026-12-11 : §9. Les
> sections 1 à 8 décrivent l'état du projet avant l'audit du 2026-12-10 ; elles sont conservées telles quelles pour
> la traçabilité.

## 1. État initial (constaté le 2026-12-10)

* `notebooks/01_Data_Collection_and_Exploration.ipynb` : 85 cellules, **sans sorties enregistrées** ; les parties
  12 et 14 contenaient des emplacements « à rédiger ».
* Les données avaient été téléchargées par une exécution du 2026-12-09, mais **dans `notebooks/Data/`** et non
  dans `RO/Data/` : la détection de la racine du projet échouait quand le notebook était lancé depuis `notebooks/`.
* `RO/Data/raw/pleiades_gis_data.zip` (35 Mo) déjà présent ; dossiers `neo4j/`, `poster/`, `src/`, `visualisations/` vides.
* `.venv` (Python 3.14.2) avec pandas, scipy, matplotlib, ipykernel seulement.
* Pas de dépôt Git propre à `RO/` : le dépôt Git englobant est la racine `C:/Users/MSI` et contient des
  modifications indexées d'un autre projet. **Aucun commit n'a été fait** pour ne pas les mélanger (voir §6).
* Docker Desktop installé (arrêté), TinyTeX installé (sans tikzposter ni biblatex), pas de pandoc.
  Paquets LaTeX ajoutés pendant le projet : tikzposter, ae, extsizes, a0poster, biblatex, biber, csquotes, logreq, xstring.
  PyMuPDF installé dans `.venv` uniquement pour relire les PDF en image ; aucun code du projet ne l'utilise.

## 2. Tâches réalisées

| Phase | Livrable | Statut | Vérification |
|---|---|---|---|
| 00 | `suivi/PROJECT_PLAN.md`, `suivi/PROJECT_STATUS.md`, `README.md`, `requirements.txt`, `.gitignore`, `.env.example` | terminé | — |
| 01 | Notebook 01 exécuté (0 erreur), données dans `Data/raw/`, inventaire, journal SHA-256, licences, dictionnaire, rapport de qualité, conclusions rédigées | terminé | test SHA-256 des fichiers bruts ; 10/34 sources obtenues |
| 02 | Notebook 02, `src/preprocessing/pipeline.py`, 8 tables CSV + Parquet, journal des transformations | terminé | tests d'intégrité ; 25/25 citations, 8/8 observations vérifiées dans les textes |
| 03 | Notebook 03 (statut des indicateurs, biais, normalisation) | terminé | aucun classement de villes réelles |
| 04 | Notebook 04, Neo4j 5.26 (Docker), schéma, import, requêtes | terminé | 0 relation sans provenance, 0 orphelin |
| 05 | Notebook 05 (formulation, propriétés, exemple jouet, test MTZ) | terminé | exemple manuel = énumération = PLNE |
| 06 | Notebook 06, `src/optimization` (plus courts chemins, PLNE, heuristiques) | terminé | tests vs NetworkX et énumération |
| 07 | Notebook 07 (front exact, ε-contrainte, somme pondérée, sensibilité aux poids, HV) | terminé | front mutuellement non dominé (test) |
| 08 | `experiments/run_benchmark.py`, résultats bruts, notebook 08 | terminé | PLNE optimale 240/240 |
| 09 | Notebook 09 (histoire observée vs expérimental, sensibilité, reformulation) | terminé | résultats bruts dans `results/sensitivity_raw.csv` |
| 10 | Notebook 10, catalogue des figures, `key_numbers.json` | terminé | 27 figures cataloguées (une ligne chacune, test) : 27 PNG, 19 PDF — les 8 figures EDA du notebook 01 sont en PNG seulement |
| — | Rapport `reports/rapport.md`, `reports/latex/rapport.tex`, `reports/rapport.pdf` | terminé | 11 pages ; 0 erreur, 0 citation indéfinie, 0 glyphe manquant, 0 boîte trop pleine ; pages relues en rendu |
| — | Poster `poster/poster.tex`, `poster/poster.pdf`, `poster/assets/`, `poster/CANVA_LAYOUT.md` | terminé | 1 page de 841 × 594 mm ; 0 erreur ; 1 boîte trop pleine de 2,7 pt (encadré vert, invisible) ; rendu relu colonne par colonne |
| — | Documentation de soutenance (6 fichiers) | terminé | — |
| — | `references/references.bib` | terminé | DOI vérifiés via Crossref, ouvrages via Open Library |

## 3. Tâches restantes / non réalisées

| Élément | Statut | Raison |
|---|---|---|
| Application interactive Streamlit | non réalisé | optionnelle ; priorité donnée aux livrables scientifiques vérifiés |
| Données monétaires (PELLA, Nomisma, Coin Hoards) | bloqué | pas d'export direct automatisable testé ; exploitation nécessiterait une datation par émission |
| Relief (Copernicus DEM, GEBCO, OpenTopography) | bloqué | compte / clé API / formulaire requis |
| Quinte-Curce | non obtenu | aucune source structurée identifiée |
| Seshat, CDLI, Open Context, WHG, Poleis | non obtenus | portails sans téléchargement automatisable |
| Commits Git | non réalisé | dépôt englobant partagé avec un autre projet (§6) |

## 4. Blocages rencontrés et résolutions

| Blocage | Résolution |
|---|---|
| Données écrites dans `notebooks/Data/` | détection de la racine corrigée (remontée jusqu'à `RO/`) ; données copiées dans `RO/Data/` (l'ancienne copie `notebooks/Data/` est conservée, à supprimer par vous si souhaité) |
| URL LacusCurtius erronées (404) | Diodore XVII : 6 pages réelles (17A–17F) ; Plutarque : alternative Perseus (CC BY-SA) |
| PuLP 4 : API modifiée | `LpProblem.add_variable`, objet `LpSolveStats` |
| Écart d'optimalité HiGHS par défaut (1e-4) → solutions faiblement dominées | `gapRel = 1e-9` + test de régression |
| Arrondis flottants → doublons dans le front exact | valeurs d'objectifs arrondies à 1e-6 + test |
| Neo4j bloqué au démarrage (volume Windows) | volume Docker nommé `ro_neo4j_data` |
| Contrainte d'unicité `Place` non créée (commentaire dans le fichier de schéma) → import > 10 min | lecture du schéma corrigée ; import en ~11 s |
| tlmgr obsolète, miroir en échec | mise à jour de tlmgr, miroir MIT |
| tikzposter : paquets `ae`, `extsizes`, `a0poster` absents de TinyTeX | installés via tlmgr (miroir MIT) ; listés dans le README |
| Poster : macro `\tag` en conflit avec amsmath ; palette écrasée par `\usetheme` | macro renommée `\nature` ; palette appliquée après le thème |
| Rapport : clé accentuée `opt_rate_Recuit simulé` non remplacée (motif ASCII) | motif Unicode ; test de cohérence étendu à **toutes** les clés (vérifié par mutation) |
| Chiffres saisis à la main (MTZ 18/30, exemple jouet 4/6) | calculés et versés dans `key_numbers.json` (`results/mtz_ablation.csv`, `toy_instance`) |
| Carte : étiquettes superposées | placement automatique sans chevauchement, toponymes français du registre |
| Catalogue des figures : lignes dupliquées à chaque réexécution | déduplication par nom de figure + test |

## 5. Décisions méthodologiques

1. **Modèle retenu** : chemin élémentaire s–t tri-objectif (généralisation multicritère de l'Orienteering
   Problem), PLNE avec contraintes MTZ. Justification : plus petit modèle contenant les trois dimensions,
   résoluble exactement, relié à la littérature.
2. **Séparation stricte** historique / expérimental : aucun P, D, C attribué aux villes réelles.
3. **Registre des événements** saisi à la main mais vérifié automatiquement dans le texte ; homonymes résolus
   uniquement par table documentée.
4. **Reformulation de la problématique** (notebook 09) : conditions de données nécessaires à une conclusion
   d'optimalité. *Proposition remplacée le 2026-12-11 par la décision DM1 (§9).*
5. Méthodes écartées : A*, algorithmes génétiques, NSGA-II (justifications dans les notebooks 06–07).

## 6. Git

Le dossier `RO/` est inclus dans un dépôt Git dont la racine est `C:/Users/MSI` et qui contient des renommages
indexés d'un autre projet (`innova`). Committer depuis `RO/` mélangerait les deux. Option proposée : créer un dépôt
dédié dans `RO/` (`git init` dans `RO/`) — **non fait sans votre accord**. Aucun envoi vers un dépôt distant.

## 7. Critères de validation par phase

| Phase | Critère | Résultat |
|---|---|---|
| 01 | données réelles + SHA-256 + notebook exécuté avec sorties | ✔ |
| 02 | tables traçables, pertes mesurées, citations vérifiées | ✔ |
| 03 | statut épistémique de chaque indicateur, pas de classement de cibles | ✔ |
| 04 | import vérifié par requêtes | ✔ |
| 05 | exemple manuel = solveur | ✔ (test) |
| 06 | PLNE = énumération ; plus courts chemins = NetworkX | ✔ (tests) |
| 07 | front exact mutuellement non dominé | ✔ (test) |
| 08 | configuration + résultats bruts + reproductible | ✔ |
| 09 | distinction observé / interprété / expérimental / hypothèse | ✔ |
| 10 | figures PNG + PDF cataloguées | ✔ |
| Rapport / poster | compilés, chiffres = `key_numbers.json` | ✔ (compilation vérifiée, rendu relu, test de cohérence) |

## 8. Prochaines étapes suggérées
* Valider la reformulation de la problématique.
* Renseigner noms des étudiants, encadrant et établissement (laissés génériques : non fournis).
* Décider de la création d'un dépôt Git dédié.
* Optionnel : application Streamlit ; intégration de données monétaires datées ; MNT pour le relief.

## 9. Refonte scientifique après audit (depuis le 2026-12-11)

Audit indépendant : `suivi/Audit/01`–`07` (note indicative 12,4/20, 35 problèmes). Plan de refonte :
`suivi/Audit/09_Scientific_Improvement_Plan.md`. Suivi des décisions et des corrections :
`suivi/Audit/08_Correction_Tracking.md`.

| Décision | Contenu | Statut |
|---|---|---|
| DM1 | Option D : le volet RO étudie la **testabilité de l'hypothèse d'optimalité**. Titre conservé : *Alexandre le Grand — Le conquérant optimal ?* Problématique : *À quelles conditions la théorie des graphes et l'optimisation multicritère permettent-elles de tester si un itinéraire historique résulte d'un compromis optimal entre valeur, difficulté et coût de déplacement — et les sources sur la campagne d'Alexandre (334–323 av. J.-C.) satisfont-elles ces conditions ?* Sous-questions Q1–Q4 = fil conducteur du projet. | **validée le 2026-12-11** |
| DM2 | Refonte du benchmark et protocole de l'expérience de testabilité | **validée définitivement (DM2.1–DM2.9) ; protocole gelé v1.0 ; exécutée** (E1, E2, volet historique) ; amendements A1–A7 (§19 du protocole) |
| DM3–DM7 | voir `suivi/Audit/09_Scientific_Improvement_Plan.md` §10 | à présenter |

### 9.1 Exécution de DM2 (2026-12-11 et 2026-12-12)

| Élément | État | Où |
|---|---|---|
| Protocole gelé v1.0, v1 archivée | fait | `suivi/Audit/10` (§19 : amendements A1–A7), `experiments/PROTOCOL_v2.md`, `results/archive_v1/` |
| Implémentation et tests | fait | `src/optimization/testability.py`, `experiments/*_e1.py`, `*_e2.py`, `tests/` |
| E1 (algorithmes, secondaire) | exécutée, analysée, validée | `results/v2/e1/`, notebook 11, `suivi/Audit/11` §3 |
| E2 (testabilité, principale) | exécutée, corrigée (A7 : 54 instances recalculées), analysée, validée | `results/v2/e2/`, notebook 12, `suivi/Audit/11` §4 |
| Volet historique | mentions chiffrées lues ; matrice de disponibilité | `Data/processed/availability_matrix.csv`, notebook 13, `suivi/Audit/11` §5 |
| Neo4j | bloqué le 2026-12-11 (Docker Desktop, WSL) ; **débloqué le 2026-12-12** : voir §10 | `suivi/Audit/11` §5.5 ; §10 |
| Résultats, revue pédagogique, bilan et réévaluation | rédigés | `suivi/Audit/11_DM2_Experimental_Results.md`, `suivi/Audit/12_DM2_Pedagogical_Review.md`, `suivi/Audit/13_DM2_Bilan_et_Reevaluation.md` (note indicative : ≈ 14,2 pour le travail actualisé, ≈ 13,2 pour l'état global) |
| Rapport, poster, soutenance | **non modifiés** (à la demande) | — |

**Conclusion scientifique de DM2** (détail : `suivi/Audit/11` §4.9, §4.11, §5.6). Sur des instances synthétiques, un
chemin efficace est un indice faible d'optimisation, qui ne distingue pas un optimisateur d'une règle myope ; un
test n'a de valeur qu'avec toutes les alternatives connues, des mesures à environ 5 % près et plusieurs décisions
indépendantes. Aucune de ces conditions n'est remplie par les sources lues : l'hypothèse d'optimalité est **non
testable** avec elles, ni confirmée ni réfutée.

**Points d'attention.**
- L'amendement A7 (chemins « jumeaux » et bruit flottant dans les départages) a été fait **après** la lecture des
  résultats E2 ; les valeurs d'avant correction sont publiées (`suivi/Audit/11` §4.10).
- Les verdicts de lecture des sources ont été établis par l'assistant d'IA et doivent être relus par un humain.
- Docker Desktop, lancé pendant l'examen de Neo4j et resté bloqué, a été arrêté le 2026-12-12 vers 00:15 : il
  occupait 12 Go de mémoire. Aucune donnée n'a été touchée.
- **Recentrage RO validé** (DM-RO, 2026-12-12) : le projet relève d'un cours de recherche opérationnelle ; les
  méthodes de RO passent au premier plan. **Partie 1 réalisée** : notebook 14 (unimodularité, simplexe et grand M,
  dualité, sensibilité, Farkas, séparation et évaluation et simplexe dual sur l'exemple jouet), module
  `src/optimization/simplex.py`, 10 tests (88 au total, tous réussis) ; détail dans `suivi/Audit/14_RO_Recentrage.md`.
- Incidents d'exécution du recalcul A7 (mémoire, veille sur batterie, redémarrage non propre à 10:34) : sans effet
  sur les résultats, détaillés dans `suivi/Audit/11` §4.
- Prochaines décisions proposées : `suivi/Audit/11` §12 (D-a à D-g), avant DM3–DM7.

## 10. Validation finale, Neo4j/Docker et dashboard (2026-12-12)

Mission de validation finale (décision DM-FINAL dans `suivi/Audit/08`). Détails : `suivi/Audit/13_Final_Scientific_and_Technical_Validation.md`
et `suivi/Audit/14_Dashboard_Validation.md`.

| Élément | État | Où |
|---|---|---|
| Docker et Neo4j | **en service** : `compose.yaml` (Neo4j 5.26.35, volumes persistants, santé, limites, authentification, ports 127.0.0.1) ; cause de l'échec du 2026-12-11 (WSL bloqué) levée par un redémarrage, sans réinitialisation | `compose.yaml`, `documentation/NEO4J_DOCKER_GUIDE.md` |
| Base Neo4j | 9 627 nœuds, 34 016 relations ; import idempotent ; 10 contraintes ; validation 12/12 ; persistance ; sauvegarde restaurée à l'identique | `neo4j/validation/` ; `tools/neo4j_*.py` |
| Ancienne base v1 | conteneur `ro-neo4j` et volume `ro_neo4j_data` conservés, volume sauvegardé (archive et SHA-256) | `neo4j/backups/` |
| Dashboard | 12 pages (Q1–Q4), dont l'atlas des territoires (AWMC), modes Présentation et Exploration, local et Docker, **http://localhost:8501** | `dashboard/`, `documentation/DASHBOARD_GUIDE.md` |
| Tests | 131 réussis (88 du projet et 43 du dashboard) ; 126 vérifiés dans un environnement neuf avant l'ajout de l'atlas | `results/v2/validation/` |
| Notebooks | 02–14 réexécutés en noyaux neufs sans erreur ; `Data/raw` inchangé ; 01 non réexécuté (téléchargements) | `results/v2/validation/notebooks_execution.json` |
| Chiffres du dashboard | 44 sur 44 recalculés indépendamment et retrouvés | `results/v2/validation/dashboard_numbers.json` |
| Registre des problèmes | clos : 7 corrigés et vérifiés, 19 partiellement corrigés, 7 non corrigés, 1 bloqué, 1 non retenu ; 13 nouveaux problèmes (10 corrigés) | `suivi/Audit/08` §3–4 |
| Rapport, poster | **non réécrits** (à la demande) ; 18 modifications nécessaires listées | `suivi/Audit/13_Final_…` §6 |
| Réévaluation indicative | travail actualisé ≈ 14,9 ; état global ≈ 13,6 (initial 12,4) | `suivi/Audit/13_Final_…` §7 |

Démarrer : `docker compose up -d`, puis ouvrir http://localhost:8501. Décisions restantes : `suivi/Audit/13_Final_…` §8.



## 11. Version 3 et finalisation (2026-12-13 → 2026-12-16)

Journal complet : `suivi/Audit/16_V3_Logistique_Resistance_et_Finalisation.md`. Dossier du poster : `Poster_Package_Final/`
et `Poster_Package_Final.zip` (le poster lui-même n'est pas encore construit).

**Décision de la mission finale (2026-12-16).** Les modèles de RO sont exécutés **sur des réseaux abstraits**
seulement. Le volet historique est **descriptif et rétrospectif**. Aucun itinéraire n'est optimisé sur une géographie
réelle. Les nœuds Route de Neo4j sont les 5 itinéraires **décrits par les sources**.

| Élément | État vérifié | Preuve |
|---|---|---|
| Résistance des 12 épisodes (A) | terminé : 9 classables, 1 dominance certaine, SMAA-2 (20 000 tirages), τ = 0,8 | `Data/processed/resistance_summary.json` |
| Ressources (B) | 16 effectifs, 19 ravitaillements, 15 épisodes météo, 22 paramètres, tous à extraits vérifiés | `Data/metadata/*.csv` |
| Climat (C) | 43 points, moyenne des maxima journaliers (correctif N-19), 152 alertes | `Data/processed/climate_monthly.csv` |
| Neo4j (D) | 10 273 nœuds, 35 571 relations ; 14/14 contrôles, idempotence, persistance après redémarrage ; Q01–Q30 | `neo4j/validation/` |
| Modèles de RO (E) | sur réseaux abstraits : RCSPP 300/300 (étiquetage = PLNE = force brute) ; dépôts 60/60 (grand M = énumération ; dualité forte) ; 3 exemples manuels = solveurs ; Pareto, Proposition 1, sensibilité | `results/v3/abstract/` |
| Dashboard (F) | 16 pages ; image `ro-alexandre-dashboard:1.1` (OR-Tools) ; captures réelles des 4 nouvelles pages | `dashboard/screenshots/13_…16_*.png` |
| Validation rétrospective (G) | Hindou Kouch 327 dans la plage ; 329 = calage ; Gédrosie = désaccord ; Portes persiques = accord partiel | `results/v3/historical/retrospective_validation.json` |
| Documentation (H) | suivi/Audit/16, suivi/Audit/08 §6, guides, bibliographie (13 références ajoutées, DOI vérifiés par Crossref), chiffres clés, rapport régénéré | — |
| Tests | **183 réussis, 0 échec, 0 ignoré** (`python -m pytest tests dashboard/tests`) | `results/v3/pytest_final_20261216.log` |

**Non réalisé ou non concluant.**
- L'optimisation des trois cas historiques a été écrite, non exécutée, puis archivée sans résultat par décision de
  mission.
- La Proposition 1 déclare les 36 alternatives abstraites « possiblement efficaces » : la boîte est prudente.
- La Gédrosie reste en désaccord d'un facteur 4 à 5.
- L'armement et les bêtes de somme ne sont pas chiffrés.
- La problématique v3 et les identités du poster restent à valider par l'équipe.

## 12. Finalisation : couplage, expériences, rapport et dossier du poster (2026-12-16)

Auteur : Fedi Jouili, 2e année, groupe A, ESSAI, Université de Carthage. Problématique retenue : « Comment le couplage
d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de
navigation terrestre et de comparer des scénarios abstraits de déplacement afin d'éclairer la prise de décision ? »

| Élément | État vérifié | Preuve |
|---|---|---|
| Dépendances | `ortools` et `pypdf` déclarés ; installation dans un environnement neuf réussie | `results/final/evidence/installation_environnement_propre.log` |
| Réseaux expérimentaux | 19 réseaux abstraits (7 pédagogiques, 12 générés), JSON avec SHA-256, importés par MERGE | `Data/experimental/networks/manifest.json` |
| Neo4j | 10 974 nœuds (dont 701 expérimentaux), 38 299 relations ; 15/15 contrôles avec réimport ; persistance après redémarrage ; sauvegarde `dump_20261216T163648` | `neo4j/validation/` |
| Couplage | Neo4j → 5 requêtes Cypher → adaptateur (refuse les données invalides) → solveurs → tableau de bord ; route calculée réécrite (NetRoute) | `src/logistics/networks.py`, `coupling.py`, `tests/test_coupling.py` |
| Expérience A/B/C (protocole figé) | B = C dans 76/76 cas ; 11 plans A sur 72 irréalisables une fois rejoués (hors fermeture permanente : 7/17 en janvier, 0/51 sinon) ; PLNE de contrôle : 58/58 accords sur les cas conclus, 18 non conclus en 120 s | `results/final/summary.json` |
| Mise à jour dynamique | 7/7 contrôles (modification, Cypher, modèle, solveur, résultat, provenance, restauration) | `results/final/dynamique.json` |
| Banc d'essai | 100 cas RCSPP : 83/83 accords PLNE (17 non conclus), 56/56 accords exhaustifs, 99/100 confirmés ; 50 chaînes de dépôts : 32/32 grand M = énumération et dualité forte | `results/final/banc_*.csv` |
| Complément hors protocole | 19 cas non conclus repris : 19/19 confirmés, 0 désaccord ; PLNE conclue sur 19 (15 en moins de 120 s) | `results/final/complement_non_conclus*.{csv,json}` |
| Tableau de bord | 17 pages ; page d'aide à la décision lisant Neo4j (deux scénarios côte à côte) ; page de validation du couplage ; captures réelles | `dashboard/screenshots/16_decision.png`, `17_couplage.png` |
| Notebook 15 | 12 parties, exécuté sans erreur | `notebooks/15_Navigation_Optimization_and_Neo4j_Integration.ipynb` |
| Rapport final | LaTeX, 24 pages, 0 erreur, 0 citation indéfinie ; chiffres générés depuis les fichiers | `reports/final/rapport_final.pdf` |
| Dossier du poster | `Poster_Package_Definitive/` et `.zip` (59 fichiers, intégrité vérifiée) ; le poster graphique, réalisé à part, n'a pas été examiné | `tools/build_poster_package_definitive.py` |
| Tests | **225 réussis, 0 échec, 0 ignoré** (`python -m pytest tests dashboard/tests`), passage de contrôle identique | `results/final/evidence/pytest_final.log`, `pytest_controle.log` |

**Corrections apportées pendant la finalisation** (registre : `suivi/Final_Evaluation/17_Issues_Register_Final.csv`,
N-27 à N-35) :
- définition de l'accord étiquetage–PLNE ;
- phrase sur la croissance du temps de la PLNE, contredite par les données ;
- titre de la figure du banc ;
- formulation PLNE du rapport complétée ;
- affirmations de minimalité des grands M corrigées ;
- numérotation des modèles harmonisée ;
- contrôle des duaux par encadrement des sous-gradients (V-14).

**Conditions d'exécution.** Les expériences ont tourné pendant qu'un service tiers occupait une grande part du
processeur et que la mémoire était chargée à 88–95 %. Les temps mesurés sont indicatifs.

**Non réalisé ou limité.**
- Aucune optimisation sur le domaine historique : décision assumée.
- Le poster graphique n'a pas été examiné.
- La problématique n'est pas validée par l'enseignant.
- Le champ `role` des fichiers JSON des réseaux garde l'ancienne numérotation des exemples, car ces fichiers sont
  figés par empreinte.
- Le test de restauration de la sauvegarde n'a pas été relancé.

## 13. Améliorations des données après la finalisation (2026-12-17)

Toutes ces améliorations sont descriptives et hors protocole. Elles ne modifient ni les tables validées, ni les
résultats figés (E1, E2, A/B/C, classement à 12 épisodes : empreintes vérifiées avant et après), ni la base Neo4j.

| Amélioration | Résultat | Fichiers |
|---|---|---|
| Correction d'altitude du climat (−6,5 °C/km, sensibilité −5 à −8) | 5 points sur 43 à plus de 500 m de la maille (jusqu'à 1 631 m) ; 126 alertes chaleur corrigées contre 116 | `tools/enrich_climate_geography.py`, `Data/processed/climate_enrichment.csv` |
| Vent et humidité (POWER WS2M, RH2M) | 43 points | idem |
| Contrôle croisé ERA5 (Open-Meteo, 1991–2020) | 15 étapes ; écart absolu moyen de 1,65 °C, plus de 3 °C en montagne | `climate_era5_crosscheck.csv` |
| Hydrographie (Natural Earth 10 m ; eaux intérieures AWMC) | 3 étapes sur 15 à moins de 10 km d'une eau AWMC ; 3 arcs sur 14 coupent un grand cours d'eau | `case_hydrography_*.csv` |
| Facteur de détour des bématistes (Pleiades, orthodromie) | 12 distances calculables sur 17 ; f de 0,75 à 2,42 ; 4 segments dans [1,2 ; 1,5] ; un f < 1 (identification ou nombre douteux) | `tools/bematistes_detour.py`, `bematist_detour.csv` |
| Double codage aveugle de R5 (2 agents d'IA) | 12/12 cotes identiques, κ pondéré = 1 ; 24 extraits vérifiés mot pour mot ; second codeur humain recommandé | `tools/r5_double_codage.py`, `r5_double_coding.csv` |
| Équipement, bêtes de somme, chariots, vivres (5 auteurs) | 122 mentions, extraits vérifiés, 101 valeurs lisibles dans l'extrait ; aucun effectif d'ensemble, rien d'extrapolé | `tools/equipement_observations.py`, `Data/metadata/army_equipment_observations.csv`, p13 |
| 4 épisodes supplémentaires (Thèbes, Cyropolis, Massaga, Sangala) | 35 extraits vérifiés, 18 observations retenues ; 13 épisodes classables sur 16 ; ordre des 12 d'origine stable (τ = 0,89) | `tools/resistance_extension.py`, `Data/processed/resistance_extension/` |

**Méthode.** Les relevés historiques ont été faits par des agents d'IA en lecture seule. Chaque extrait a été
vérifié mot pour mot dans le chapitre cité (`tools/verifier_extraits.py`) ; un chapitre voisin n'est pas accepté.
Les téléchargements sont journalisés, avec leur SHA-256 : 274 fichiers bruts de 29 sources. Les refus HTTP 429
d'Open-Meteo ont été journalisés, puis repris lentement.

**Tests.** `tests/test_ameliorations.py` vérifie :
- les extraits ;
- les cotes d'origine inchangées ;
- l'absence de calcul sans localisation ;
- les prisonniers jamais comptés comme tués ;
- le rejet d'un chapitre voisin.

**État après intégration.**
- Rapport : 25 pages, nouvelle section 2.6.
- Pages 13, 14 et 15 : sections repliables ajoutées, captures refaites.
- Notebook 15 : réexécuté sans erreur.
- Tests : **233 réussis, 0 échec, 0 ignoré**, avec un passage de contrôle identique.
- Le journal de la finalisation (225 tests) est conservé : `results/final/evidence/pytest_final_finalisation_225.log`.
- L'ancien poster du dépôt a été régénéré (29 sources) après archivage ; il reste marqué « à exclure ».
- La base Neo4j n'est pas modifiée par ces améliorations.


## 14. Cartographie et comparaison des trajectoires (2026-12-17)

**Page 18 du tableau de bord.** Elle répond à l'exigence « carte des routes et des étapes, comparaison des scénarios ».
- **Données lues dans Neo4j** : 5 requêtes de l'espace historique (`src/maps/carto.py`), plus les requêtes des
  réseaux expérimentaux.
- **Carte historique** : 24 épisodes localisés sur 25 (Rocher sogdien non placé), 5 itinéraires décrits et leurs
  14 tronçons, 22 segments narratifs sur 24. Tous les segments sont **schématiques** (tirets).
  - Couches : empire, hydrographie, climat moderne, alertes, altitude, relief, incertitudes, sources.
  - Filtres et curseur chronologique ; fiche au clic.
- **Réseau abstrait** : durée minimale (rouge), déficit minimal (vert), point du front (orange), arcs fermés
  (rouge foncé), recalculés à chaque réglage.
  - Comparaison de deux scénarios.
  - Avant / après une modification réelle dans Neo4j (NET-DYN, restaurée).
- **Bibliothèques** : Plotly (MapLibre), déjà dans l'image Docker. GeoPandas et shapely servent seulement à la
  préparation (`tools/build_cartographie.py`). Le fond par défaut fonctionne hors ligne ; Carto et OpenTopoMap demandent
  Internet.
- **Tests** : `tests/test_cartographie.py` (16), plus 4 tests AppTest de la page (segments schématiques, chemin
  affiché égal au solveur, filtre chronologique, mode sans Neo4j). Suite complète : **255 réussis, 0 échec,
  0 ignoré** (`results/final/evidence/pytest_final.log`).
- **Figures du poster** : `results/final/figures/cartographie/` (PNG 300 dpi, SVG, PDF) et captures
  `dashboard/screenshots/18_cartographie*.png`. Elles sont copiées dans `Poster_Package_Definitive/figures/` ;
  l'archive est régénérée (83 fichiers).
- **Rapport** : section 7.1 et figures 7.2–7.3 (26 pages). **Notebook 15** : cellule cartographique ajoutée, exécutée
  sans erreur.

**Constat d'exploitation.** Le port 8501 est occupé par un serveur Streamlit local lancé le 2026-12-17 à 10 h 42 hors de
cette session : il masque le conteneur. Ce serveur charge ses modules au démarrage ; il faut le redémarrer pour voir la
page 18 à jour. Les captures ont été faites sur une instance dédiée (port 8502).

## 15. Corrections après l'évaluation académique du tableau de bord (2026-12-17)

- Évaluation : `suivi/Dashboard_Evaluation/` (36 problèmes, note 12,25/20). Corrections et réévaluation :
  `suivi/Dashboard_Evaluation_Final/` (rapport, conformité, notes avant et après, registre final, tests, démonstration, verdict).
- Corrigés : les 3 problèmes critiques (contraintes perdues au changement de réseau ; limite de temps PLNE présentée comme
  une infaisabilité ; accueil et conclusions sans rapport avec la problématique) et les 10 importants (navigation,
  modèles M1–M3 formulés, PL des dépôts non applicable, Pareto sur les seuls admissibles, clic sur la carte, page Neo4j,
  matrice v2, carte pleine largeur, instance Docker identifiable, PLNE sur demande).
- Nouveaux modules : `src/logistics/statuts.py` (7 statuts de résolution), `src/logistics/resolution.py` (étiquetage
  principal, PLNE de contrôle, limite interactive de 30 s). `model.plne` reçoit une option `detail` ; son comportement
  par défaut, utilisé par les protocoles gelés, est inchangé.
- Aucun modèle, aucune expérience, aucune donnée, aucun résultat ni protocole modifié (vérifié).
- Suite de tests : **300 réussis, 0 échec, 0 ignoré** (`pytest -q`, nouveau `pytest.ini` ; journal :
  `suivi/Dashboard_Evaluation_Final/evidence/pytest_final_corrections.log`).
- Tableau de bord Docker recréé le 17/12 sur 127.0.0.1:8502 (`RO_DASHBOARD_PORT`), le port 8501 étant alors occupé par
  une instance locale lancée le 17/12 à 10 h 42, qui n'a pas été arrêtée. Voir §16 pour le retour sur 8501.

## 16. Rapport et dossier du poster régénérés avec 300 tests (2026-12-17 et 2026-12-18)

À la demande de l'auteur (« régénère le rapport et le poster avec 300 tests ») :
- **Textes mis à jour** : chapitre « Tableau de bord » et section cartographique du gabarit
  (`reports/final/rapport_final_template.tex`) ; titres des captures et texte `09_Dashboard.md` dans
  `tools/build_poster_package_definitive.py` ; option `--onglet` dans `tools/dashboard_screenshots.py`. Les versions
  d'origine sont archivées dans `suivi/Dashboard_Evaluation_Final/evidence/sources_avant_corrections/`.
- **Captures** : les 43 anciennes captures sont archivées dans
  `dashboard/screenshots/archive_avant_corrections_2026-12-17/` ; 23 captures refaites sur l'application corrigée
  (conteneur Docker : les 18 pages et 5 vues de la Cartographie). Les 13 captures non refaites (12 en mode Exploration,
  `16_demonstrations.png`) restent en place ; seuls d'anciens livrables (`suivi/Audit/`, `Poster_Package_Final/`) y renvoient.
- **Journal des tests** : suite complète avant régénération, **300 réussis, 0 échec, 0 ignoré**. L'ancien journal
  officiel (255) est archivé sous `results/final/evidence/pytest_final_cartographie_255.log` ; les anciens journaux de
  contrôle et de construction le sont sous `*_cartographie_255.log`.
- **Rapport** : `python tools/build_final_report.py` : 27 pages, 0 erreur, 0 citation indéfinie, 1 boîte trop pleine
  (`results/final/evidence/build_rapport.log`).
- **Dossier du poster** : `python tools/build_poster_package_definitive.py` : 83 fichiers, archive de 9,6 Mo, intégrité
  OK (`results/final/evidence/build_dossier_poster.log`) ; chiffres clés à 300 tests ; les 12 captures copiées sont
  identiques aux nouvelles.
- **Fichiers modifiés hors code** : seulement les produits de ces deux constructions (`reports/final/rapport_final.*`,
  `reports/final/figures/capture_decision.png` et `couplage.png`, `results/final/key_numbers_final.json`, journaux de
  `results/final/evidence/`). Aucun résultat d'expérience, aucune donnée, aucun protocole modifié.
- **Environnement (2026-12-18)** : Docker Desktop était arrêté ; il a été relancé (avec l'accord de l'auteur), puis s'est
  mis à jour de lui-même (moteur 29.10.2). Le processus local qui occupait 8501 n'existait plus : le conteneur du tableau
  de bord est revenu sur **127.0.0.1:8501** (configuration par défaut). Neo4j : même conteneur, 10 974 nœuds,
  38 299 relations, aucune NetRoute.
- **Sécurité** : deux fichiers de preuves (`docker_inspect_dashboard_*.json`) contenaient le mot de passe de Neo4j en
  clair (sortie brute de `docker inspect`) ; la valeur y a été masquée et plus aucun fichier de `RO/` ne la contient.


## 17. Révision de la page Cartographie (2026-12-18)

Détail, preuves et captures avant / après : `suivi/Cartographie_Revision/README.md`.
- **AttributeError `cible_du_clic`** : la cause est un serveur Streamlit démarré avant la modification de `cartes.py`
  (page relue, module ancien gardé en mémoire), reproduite à l'identique. Corrigé par `dashboard/rechargement.py`
  (rechargement des modules modifiés, signalé dans la barre latérale), vérifié sur le conteneur sans redémarrage.
- **Carte historique** : relief hors ligne (Natural Earth, reprojeté en Web Mercator), cadrage automatique sur les objets
  affichés, épisodes numérotés et colorés par période, flèches de sens, 5 itinéraires de Neo4j sélectionnables, régions
  antiques, mers et fleuves, légende explicite, incertitudes, chronologie cliquable. Aucune continuité n'est supposée.
- **Espace expérimental** : vue d'ensemble des 19 réseaux (solutions des solveurs), référence superposée quand une
  contrainte est désactivée.
- **Données** : 4 archives Natural Earth ajoutées et journalisées ; inventaire brut 278 fichiers (489,7 Mo).
- **Tests** : 336 réussis, 0 échec (36 ajoutés). Rapport (27 pages) et dossier du poster (93 fichiers) reconstruits ;
  3 figures ajoutées (carte en relief, relief et hydrographie, 19 réseaux).

## 18. Rangement du dossier (2026-12-18)

Anciens dossiers poster, copie parasite `notebooks/Data` et anciennes captures du tableau de bord déplacés dans
`archive/rangement_20261218/` (index : `INDEX.md`) ; caches supprimés. Les chemins cités plus haut vers
`Poster_Package_Final/` et `dashboard/screenshots/archive_avant_corrections_2026-12-17/` se trouvent désormais dans
cette archive.
- Second passage (préparation à GitHub) : suivi interne regroupé dans `suivi/` (plan, état, audits, évaluations,
  révision de la carte), références mises à jour dans le code et la documentation (protocole gelé et preuves
  historiques laissés intacts, empreintes revérifiées) ; scripts de surveillance temporaires archivés ; doublons
  `results/nbrun_*.err`, journaux vides et dossiers vides supprimés ; `.gitignore` complété (archive, zip du poster,
  fichiers bruts de plus de 25 Mo). Tests : 336 réussis.
- Suppressions validées par l'auteur (2026-12-18) : dossier local `archive/` (anciens dossiers poster, copie parasite
  `notebooks/Data`, anciennes captures, scripts de surveillance), 8 sauvegardes Neo4j anciennes et l'archive .tgz du
  12/12 (les 2 sauvegardes du 16/12 sont conservées), 13 anciennes captures du tableau de bord,
  `tools/build_poster_package_final.py`.
