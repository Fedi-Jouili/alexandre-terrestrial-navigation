# Plan de réalisation — Alexandre le Grand : le conquérant optimal ?

Plan établi le 2026-12-10 après inspection de `RO/`. L'état d'avancement réel est suivi dans `suivi/PROJECT_STATUS.md`.

## Principe directeur

Deux volets strictement séparés, chacun avec ses propres fichiers :

| Volet | Données | Dossiers | Ce qu'on peut conclure |
|---|---|---|---|
| **Historique** (descriptif, rétrospectif) | Pleiades, Natural Earth, textes antiques (Arrien, Diodore), ports antiques | `Data/raw`, `Data/interim`, `Data/processed` | Ce que les sources documentent, avec leur incertitude |
| **Expérimental** (abstrait) | Graphes **synthétiques** générés avec graine | `Data/benchmarks`, `results/` | Propriétés des modèles et des algorithmes |

Aucun paramètre P/D/C n'est attribué à une ville réelle (pas de classement de cibles réelles).

## Modèle mathématique retenu (justifié dans le notebook 05)

Chemin élémentaire s–t tri-objectif sur un graphe orienté : max P = Σ Pᵢyᵢ, min D = Σ Dᵢyᵢ, min C = Σ Cᵢⱼxᵢⱼ.
Contraintes : conservation du flot, liaison yᵢ ↔ arcs entrants, élimination des sous-tours (MTZ).
Cas particuliers : w=(0,0,1) → plus court chemin ; max P s.c. C ≤ B → Orienteering Problem ;
pénalisation de P non collecté → Prize-Collecting (variante chemin). NP-difficile (contient l'OP).

## Phases, dépendances et critères de validation

| # | Notebook | Dépend de | Critère de validation |
|---|---|---|---|
| 01 | Data Collection & Exploration | — | Données réelles dans `Data/raw` avec SHA-256, notebook exécuté avec sorties, EDA sur données réelles |
| 02 | Preprocessing & Integration | 01 | Tables `Data/processed/*.csv` traçables (source + id d'origine), pertes mesurées |
| 03 | Historical Indicators | 02 | Indicateurs classés fait / indirect / estimation / hypothèse / inconnu ; aucun classement de cibles |
| 04 | Graph Modeling & Neo4j | 02 | Import vérifié (comptes, orphelins = 0), requêtes documentées ; repli NetworkX si Neo4j indisponible |
| 05 | Mathematical Modeling | — | Formulation complète ; exemple jouet résolu à la main = résultat du solveur (test) |
| 06 | Optimization Algorithms | 05 | Tests : PLNE = énumération ; Dijkstra/BF/FW = NetworkX |
| 07 | Multiobjective Optimization | 05, 06 | Front exact vérifié mutuellement non dominé ; HV testé sur cas analytiques |
| 08 | Experiments & Benchmarking | 06, 07 | Config + résultats bruts sauvegardés ; reproductible par `python experiments/run_benchmark.py` |
| 09 | Historical Analysis & Sensitivity | 03, 04, 08 | Distinction observé / interprété / expérimental ; reformulation de la problématique si nécessaire |
| 10 | Final Results | tous | Figures PNG + PDF, catalogue des figures |
| — | Rapport (MD, LaTeX, PDF) | 10 | Compilation LaTeX réussie, chiffres identiques aux `results/` |
| — | Poster A1 | 10 | PDF compilé, figures réelles uniquement |
| — | Documentation de soutenance | tous | 6 fichiers dans `documentation/` |

## Ordre d'exécution

1. Remise en état (chemins, environnement), exécution du notebook 01 avec sorties.
2. Cœur RO (05 → 06 → 07 → 08) : indépendant des données historiques, donc avancé en parallèle.
3. Volet historique (02 → 03 → 04 → 09).
4. Synthèse (10), rapport, poster, documentation.

## Commande de reproduction

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt
python -m pytest tests -q
python experiments/run_benchmark.py          # ~ durée indiquée dans results/benchmark_run.log
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb
```

> Les phases et la commande ci-dessus décrivent la **v1** (2026-12-10). Ses résultats et son code sont archivés
> dans `results/archive_v1/` ; le statut de ses conclusions après DM2 est donné dans `suivi/Audit/11` §7.

## Refonte v2 (DM1–DM2, depuis le 2026-12-11)

Problématique validée (DM1) : *à quelles conditions la théorie des graphes et l'optimisation multicritère
permettent-elles de tester si un itinéraire historique résulte d'un compromis optimal entre valeur, difficulté et
coût — et les sources sur la campagne d'Alexandre satisfont-elles ces conditions ?*

| # | Phase | Livrable | Critère de validation | État |
|---|---|---|---|---|
| v2-0 | Protocole | `suivi/Audit/10_DM2_Experimental_Protocol.md`, gelé v1.0 (copie figée `experiments/PROTOCOL_v2.md`) | validation définitive DM2.1–DM2.9 ; empreintes SHA-256 | fait ; amendements A1–A7 au §19 |
| v2-1 | Archivage v1 | `results/archive_v1/` | manifeste SHA-256 | fait |
| v2-2 | Implémentation | `src/optimization/testability.py`, `experiments/run_e1.py`, `run_e2.py`, `analyze_e1.py`, `analyze_e2.py` | tests (`tests/`) | fait |
| v2-3 | E1 (secondaire) : algorithmes | `results/v2/e1/` ; notebook 11 | 1 680 PLNE optimales ; recalcul indépendant de 48 instances | fait |
| v2-4 | E2 (principale) : testabilité | `results/v2/e2/` ; notebook 12 | recalcul indépendant d'un échantillon ; cohérence des verdicts | fait |
| v2-5 | Volet historique : disponibilité de l'information | `Data/processed/availability_matrix.csv` ; notebook 13 | lecture individuelle des mentions ; aucune valeur attribuée à un lieu | fait ; import Neo4j fait le 2026-12-12 (v2-9) |
| v2-6 | Résultats, revue pédagogique, bilan | `suivi/Audit/11_DM2_Experimental_Results.md`, `suivi/Audit/12_DM2_Pedagogical_Review.md`, `suivi/Audit/13_DM2_Bilan_et_Reevaluation.md` | chaque valeur avec son fichier source | fait |
| v2-7 | Recentrage RO (DM-RO, validé le 2026-12-12) : simplexe et grand M, dualité, analyse de sensibilité, séparation et évaluation, unimodularité, sur l'exemple jouet et le modèle existant | `notebooks/14_RO_Methods_Toy_Example.ipynb`, `src/optimization/simplex.py`, `suivi/Audit/14_RO_Recentrage.md` | chaque ajout découle du modèle existant ; vérifié contre HiGHS, Dijkstra, l'énumération (`tests/test_simplex.py`) | **partie 1 faite** ; suite à décider |
| v2-8 | DM3–DM7, puis rapport, poster, soutenance | — | — | DM5 réalisé, DM7 en partie (v2-9) ; **rapport et poster en attente de validation** (modifications listées : `suivi/Audit/13_Final_…` §6) |
| v2-9 | Validation finale : Neo4j et Docker, dashboard scientifique, documentation | `compose.yaml`, `neo4j/`, `dashboard/`, `documentation/NEO4J_DOCKER_GUIDE.md`, `DASHBOARD_GUIDE.md`, `DASHBOARD_PRESENTATION_GUIDE.md`, `suivi/Audit/13_Final_…`, `suivi/Audit/14_Dashboard_Validation.md` | validation Neo4j 12/12, idempotence, persistance, restauration ; 126 tests (aussi en environnement neuf) ; notebooks 02–14 sans erreur ; 44 chiffres du dashboard recalculés ; captures de toutes les pages | **fait** (2026-12-12) |

### Reproduction v2

L'ordre, les durées et la reprise après interruption sont détaillés dans `experiments/README_v2.md`.

```bash
python -m pytest tests -q
python experiments/run_e2.py --workers 11       # plusieurs heures ; cellules lourdes : README_v2 (A4)
python experiments/run_e1.py                    # ≈ 1 à 2 h, séquentiel
python experiments/run_sensitivity_v2.py
python experiments/analyze_e1.py
python experiments/analyze_e2.py
python tools/validate_e1_sample.py --tag repos  # recalcul indépendant E1
python tools/validate_e2_sample.py              # recalcul indépendant E2
python tools/extract_segment_candidates.py && python tools/verified_segment_observations.py && python tools/build_availability.py
python tools/build_nb14.py                      # méthodes de RO sur l'exemple jouet (recentrage RO)
python tools/run_notebooks.py                  # notebooks 02–14 en noyaux neufs, avec contrôle des fichiers modifiés
docker compose up -d                            # Neo4j + dashboard (http://localhost:8501)
python tools/neo4j_import.py && python tools/neo4j_validate.py --reimport
python tools/neo4j_backup.py --verifier         # sauvegarde et restauration vérifiée
python -m pytest tests dashboard/tests -q
python tools/verify_dashboard_numbers.py
```


## Version 3 (2026-12-13 → 2026-12-16) : adaptation au sujet « tableau de bord de navigation »

Le sujet de l'enseignant laisse le choix du domaine (maritime, spatial ou terrestre). Le projet garde Alexandre le
Grand, avec une navigation **terrestre** :

| Sujet | Projet | Nature |
|---|---|---|
| Ship | Army (effectifs, besoins, autonomie) | historique, descriptif |
| Port | Place (étape attestée) | historique |
| Leg / Route | Leg (variante documentée ou corridor modélisé) ; Route (itinéraire décrit par les sources) | historique, descriptif |
| WeatherZone | normales mensuelles modernes (NASA POWER 2001–2025) | approximation déclarée |
| Regulation | Constraint (neige, chaleur, pluie, altitude, eau, vivres, colonne légère) | hypothèses déclarées |
| Optimisation | RCSPP, PL et dual, grand M, Pareto, sensibilité | **réseaux abstraits seulement** |

Les deux volets restent séparés, selon le principe directeur ci-dessus. Le protocole est figé dans
`experiments/PROTOCOL_v3_logistique_resistance.md` (empreintes SHA-256) ; les écarts sont consignés dans
`experiments/PROTOCOL_v3_ecarts.md`. Le résultat est décrit dans `suivi/Audit/16`.

## Finalisation (2026-12-16)

La problématique de travail porte sur le couplage d'un graphe de connaissances Neo4j et de modèles de RO pour
intégrer les contraintes de navigation terrestre et comparer des scénarios abstraits. Elle est sous réserve de
validation par l'enseignant.

| Étape | Livrable | Critère de validation |
|---|---|---|
| Dépendances | `requirements.txt` complet (OR-Tools, pypdf) | installation dans un environnement neuf et tests du cœur verts |
| Réseaux expérimentaux | `src/logistics/networks.py`, `Data/experimental/networks/` | 19 réseaux ; import idempotent ; séparation de l'historique contrôlée |
| Couplage | `networks.lire_neo4j`, `vers_modele`, `coupling.py` | modèle Neo4j = modèle fichier ; tests de bout en bout |
| Expérience A/B/C | `experiments/PROTOCOL_couplage_ABC.md` (figé), `results/final/` | protocole figé avant le calcul ; B = C ; mesure de A |
| Banc complémentaire | `results/final/banc_*.csv` | concordance des méthodes exactes ; instances non résolues rapportées |
| Tableau de bord | pages `/decision` et `/couplage` | AppTest, captures réelles |
| Notebook 15 | `notebooks/15_…ipynb` | exécuté en noyau neuf, sans erreur |
| Rapport final | `reports/final/rapport_final.pdf` | compilation ; tests de contenu |
| Dossier du poster | `Poster_Package_Definitive/` et `.zip` | chiffres = recalcul ; ressources présentes ; archive intègre |
