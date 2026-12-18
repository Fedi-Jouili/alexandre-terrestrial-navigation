# Expériences v2 (protocole DM2 v1.0) — exécution, reprise, reproduction

Protocole gelé : `experiments/PROTOCOL_v2.md` (copie figée) ; document vivant avec amendements :
`suivi/Audit/10_DM2_Experimental_Protocol.md` (§19). Empreintes au gel : `experiments/PROTOCOL_v2_SHA256.txt`.
Toutes les instances sont **abstraites et synthétiques** ; aucune donnée historique n'entre dans E1 ou E2.

## Ordre d'exécution

| Étape | Commande (depuis la racine `RO/`, environnement `.venv`) | Sortie | Durée observée |
|---|---|---|---|
| 0. Tests | `python -m pytest tests -q` | — | ≈ 1 min |
| 1. Constantes r_cell (déjà faites, graines pilote 900–929) | `python experiments/calibrate_normalisation.py` | `experiments/normalisation_rcell.json` | ≈ 5 min |
| 2. E2 (principale) | `python experiments/run_e2.py --workers 11` | `results/v2/e2/` | plusieurs heures (cellules n = 14, densité 0,35 et n = 12, densité 0,5) |
| 3. E1 (secondaire) | `python experiments/run_e1.py` | `results/v2/e1/e1_raw.jsonl` | ≈ 1 à 2 h, séquentiel |
| 4. Sensibilité v2 (comparaison v1) | `python experiments/run_sensitivity_v2.py` | `results/v2/sensitivity/` | < 5 min |
| 5. Analyses | `python experiments/analyze_e1.py` ; `python experiments/analyze_e2.py` | `results/v2/e*/analysis/` | quelques minutes |
| 6. Volet historique | `python tools/extract_segment_candidates.py` ; `python tools/verified_segment_observations.py` ; `python tools/build_availability.py` | `Data/interim/segment_candidates.csv`, `Data/metadata/verified_segment_observations.csv`, `Data/processed/availability_matrix.csv` | < 1 min (+ import Neo4j si le serveur tourne) |

## Reprise après interruption

- **E2** : relancer la même commande. Une cellule marquée dans `results/v2/e2/done/` est sautée. Dans une cellule
  partielle, les instances déjà écrites ne sont pas recalculées : seules leurs données légères, nécessaires aux
  groupes de décisions, sont reconstruites. Les erreurs sont journalisées dans `results/v2/e2/run_log.jsonl`
  (`cell_error`) ; la cellule reste reprenable.
- **E1** : relancer la même commande. Les graines déjà présentes dans `e1_raw.jsonl` sont sautées.
- Chaque lancement écrit une configuration horodatée (`config_*.json`) avec les empreintes SHA-256 du code. Pour
  reprendre, l'empreinte doit être identique ; sinon, consigner un amendement (§19 du protocole).

## Cellules lourdes : calcul parallèle par répétition (amendement A4)

Les trois cellules `geo_n14_d0.35_r*` contiennent des instances de 350 000 à 570 000 chemins. Le lot principal
traite une cellule par processus ; elles ont donc été terminées par un calcul parallèle **par répétition**, avec la
même fonction `run_e2.process_instance`, les mêmes graines et le même code. Le déterminisme a été vérifié : la
répétition 2 de `geo_n14_d0.35_r0.0`, recalculée, est identique hors champ `seconds`.

```bash
python tools/run_e2_reps_parallel.py --cells geo_n14_d0.35_r0.0,geo_n14_d0.35_r0.5,geo_n14_d0.35_r0.9 --workers 8
python tools/merge_e2_reps.py geo_n14_d0.35_r0.0,geo_n14_d0.35_r0.5,geo_n14_d0.35_r0.9
python experiments/run_e2.py --cells geo_n14_d0.35_r0.0,geo_n14_d0.35_r0.5,geo_n14_d0.35_r0.9 --workers 3
```

`merge_e2_reps.py` sauvegarde d'abord le fichier de cellule (`rep_parallel/avant_fusion_<cellule>.jsonl`), puis
signale toute répétition en conflit ou manquante. Le dernier appel à `run_e2.py` calcule les groupes de décisions
et pose les marqueurs `done/`. Journaux : `results/v2/e2/rep_parallel/log.jsonl` et `watch.log`.

## Chemins jumeaux : recalcul ciblé (amendement A7)

Deux chemins distincts peuvent avoir exactement les mêmes critères, car les données sont arrondies. Le code qui
départage ces « jumeaux » (O-WS : plus petite suite de sommets ; O-EPS : critères arrondis, puis plus petit indice)
a été corrigé après l'exécution. Seules les 54 instances concernées ont été recalculées : 38 avec des jumeaux, et 16 autres où le départage d'O-EPS
changeait (même P en décimal, mais pas mêmes D et C) :

```bash
python tools/correct_e2_twins.py scan --workers 14      # jumeaux : 38 instances sur 1 440
python tools/correct_e2_twins.py scan-eps --workers 12  # choix d'O-EPS modifiés : 22 instances (16 sans jumeau)
python tools/correct_e2_twins.py compute --workers 6    # recalcul des 54 instances (même fonction, mêmes graines)
python tools/correct_e2_twins.py merge                  # archive les fichiers d'origine, puis remplace les lignes
python experiments/run_e2.py --cells <cellules listées par merge> --workers 11
python tools/correct_e2_twins.py compare                # seuls les champs O-WS / O-EPS doivent changer
python experiments/analyze_e2.py
python tools/compare_e2_before_after_A7.py              # effet de A7 sur chaque valeur du résumé
```

Les fichiers d'origine et l'analyse d'avant correction sont dans `results/v2/e2/correction_A7/`. Une reproduction
complète depuis zéro, avec le code actuel, donne directement les valeurs corrigées.

## Essais d'implémentation

`--pilot` utilise les graines 900+, **jamais** confirmatoires. Écrire leur sortie hors de `results/v2/`, par
exemple `--out <dossier temporaire>`.

## Graines

- E1 : 1 000 000 + rang dans `run_e1.design()` ; recuit : 100·graine + r.
- E2 : 2 000 000 + 1000·indice de cellule + répétition.
- Pilote : < 1000.

## Matériel et logiciel de l'exécution confirmatoire

Intel Core i7-12650H (16 processeurs logiques), 15,7 Go de mémoire, Windows 11 Pro 10.0.26300, Python 3.14.2. Les
versions des bibliothèques sont fixées dans `requirements.txt`. E1 et E2 ont tourné **en même temps** : les temps
d'E1 sont mesurés sous charge (protocole §20.9).
