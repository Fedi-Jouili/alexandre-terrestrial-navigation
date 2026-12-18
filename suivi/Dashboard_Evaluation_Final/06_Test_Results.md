# 6. Résultats des tests et des validations

## 6.1 Suite automatisée

| Exécution | Commande | Résultat | Journal |
|---|---|---|---|
| Référence avant la mission | `pytest tests dashboard\tests` | 255 réussis, 0 échec | `results/final/evidence/pytest_final.log` pendant la mission ; archivé le 18/12 sous `pytest_final_cartographie_255.log` (§6.5) |
| Intermédiaire | `pytest -q` (nouveau pytest.ini) | 297 réussis, **3 échecs** (page Atlas : concaténation cassée par la correction de la distance absente), corrigés aussitôt | `evidence/pytest_complet_1.log` |
| **Finale** | `pytest -q` | **300 réussis, 0 échec, 0 ignoré** (14 min 32 s ; 3 avertissements d'obsolescence venant d'OR-Tools/SWIG, déjà présents) | `evidence/pytest_final_corrections.log` |

- **Tests ajoutés : 45.**
- **Aucun test supprimé.** Les tests existants de la Cartographie passent sans modification malgré le nouvel agencement en
  onglets.
- La commande `pytest` sans argument fonctionne désormais (D-33) : le `pytest.ini` exclut les tests archivés de `results/`.

### Nouveaux tests : `tests/test_statuts_resolution.py` (19)

| Test | Ce qu'il verrouille |
|---|---|
| `test_statut_de_chaque_cas` (9 cas) | correspondance solution → statut (optimal, faisable, infaisable, limite, interrompu, erreur, indéterminé) |
| `test_seule_l_infaisabilite_est_une_preuve_d_infaisabilite` | seule l'infaisabilité démontrée autorise une explication ; seuls « optimal » et « faisable » ont une solution |
| `test_plne_par_defaut_inchangee_pour_les_protocoles_geles` | comportement d'origine de `model.plne` (NET-SAISON 10/2 ; limite → « limite de temps ») |
| `test_plne_detaillee_a_la_limite_de_temps_n_est_jamais_infaisable` | NET-G20-1 : jamais « infaisable » ; une éventuelle solution est au moins aussi tardive que l'optimum 76 |
| `test_plne_detaillee_conclut_sur_les_petits_reseaux` | infaisabilité démontrée (NET-INCOMPATIBLE) et accord (NET-SAISON) |
| `test_erreur_et_interruption_du_solveur` | une exception donne « erreur », une interruption « interrompu », sans conclusion |
| `test_accord_seulement_quand_les_deux_methodes_concluent` | pas de comparaison si l'une des méthodes n'a pas conclu |
| `test_trajectoires_limite_de_temps_sans_diagnostic_et_avec_solution_validee` | limite de temps : solution de l'étiquetage, aucune « cause » |
| `test_trajectoires_infaisabilite_demontree_avec_causes` | causes affichées seulement si démontrée |
| `test_trajectoires_erreur_sans_diagnostic` | erreur : aucun diagnostic |
| `test_attente_rendue_visible_dans_les_indicateurs` | attente de 60 j en S (NET-SAISON) |

### Nouveaux tests : `dashboard/tests/test_corrections_evaluation.py` (26)

| Problème | Tests |
|---|---|
| D-02 | changements successifs de réseau ; menu = ouverture directe ; désactivation signalée et recalculée (8 j au lieu de 10), configuration A signalée |
| D-03, D-13 | la PLNE ne tourne que sur demande (Cartographie et Aide à la décision) ; limite de temps simulée : statut honnête, référence de l'étiquetage, aucune infaisabilité |
| D-06 | NET-INCOMPATIBLE « non applicable », aucun « coût 0 » ; NET-RESSOURCES 11 250 ; service `ravitaillement` |
| D-07 | jamais « efficace » pour un itinéraire inadmissible (5 réseaux) |
| D-16 | rejeu « NON », arrivée réelle jour 8 dans le tableau |
| D-08 | `cible_du_clic` (7 cas) ; chaque marqueur cliquable a un identifiant ; fiche d'une étape |
| D-14, D-15 | légende « dotted » ; attente annoncée et annotée |
| Valeurs absentes | « — », jamais 0 |
| D-01, D-10 | problématique et chaîne sur l'accueil ; conclusions 11/72, 76/76, j6 → j10 ; matrice v2 |
| D-04 | 6 groupes ordonnés, expanded=True, 18 pages |
| D-05 | 8 équations ou plus, M1/M2/M3, 11 250 jour·km, jour 10 |
| D-09 | correspondance du sujet, tableau requête → paramètres ; sous-graphe hors connexion |
| Hors connexion | Accueil, Conclusions, Modèles, Cartographie sans exception |

## 6.2 Validation dans le navigateur (instances réellement exécutées)

| Instance | Ce qui a été vérifié | Preuve |
|---|---|---|
| Locale, code corrigé, 127.0.0.1:8503, Neo4j en service | Cartographie : largeurs 820, 1 140 et 1 190 px ; clics successifs (épisodes, étapes) ; NET-INCOMPATIBLE depuis le menu ; désactivation signalée ; PLNE NET-SAISON (5,5 s, accord) et NET-G20-1 (limite, référence j76) | `evidence/validation_cartographie.json`, `validation_clics_carte.md`, captures `c18_*` |
| Idem | Menu complet ; Accueil ; Conclusions ; Modèles (4 onglets) ; Neo4j ; Aide à la décision (NET-INCOMPATIBLE, NET-RESSOURCES, A contre B, PLNE NET-G20-1) ; Couplage ; Logistique ; Fiche | `evidence/validation_pages.json`, captures `p00`–`p17` |
| Locale, Neo4j injoignable (bolt://127.0.0.1:7699), port 8504 | 7 pages principales : aucune exception ; messages explicites ; instantané daté ; couplage déclaré non démontrable | `evidence/validation_neo4j_indisponible.json`, captures `h_*` |
| **Docker**, conteneur recréé, 127.0.0.1:8502 | Sain ; « Instance : Docker (conteneur ro-alexandre-dashboard) · version 2026-12-17 » ; Neo4j en service ; Cartographie et Aide à la décision sans exception | `evidence/docker_inspect_dashboard_apres.json`, capture `d12_instance_docker_barre_laterale.png` |

## 6.3 Intégrité des données et résultats

| Contrôle | Résultat |
|---|---|
| Fichiers modifiés dans `results/`, `Data/`, `experiments/`, `neo4j/`, `reports/`, `notebooks/` pendant la mission de correction | **0** (la régénération demandée ensuite est décrite au §6.5) |
| Empreinte de `experiments/PROTOCOL_couplage_ABC.md` | `5f969af6…249e0` (inchangée) |
| Protocoles v2 et v3 | dates de modification antérieures à la mission (11 et 13 décembre) |
| Résultats M1, M2, M3 affichés | identiques à l'audit (NET-SAISON 10/2 et 68/0 ; NET-PARETO 3 points ; NET-G20-1 76/19 ; dépôts 11 250, 300/750/750/750, 15 750) |
| A/B/C, banc d'essai | lus dans `results/final/summary.json` (non modifié) : 76/76, 11/72, 83/83, 56/56, 32/32 |
| Neo4j après la suite finale | 10 974 nœuds, 38 299 relations, aucune fermeture résiduelle, aucune NetRoute ; compteur de version de NET-DYN : 97 |

## 6.4 Chiffres effectivement modifiés

- **Nombre de tests** : 255 → **300** (journal : `evidence/pytest_final_corrections.log`).
- **À la fin de la mission, non modifiés** : le journal officiel `results/final/evidence/pytest_final.log` (255), les
  chiffres clés (`results/final/key_numbers_final.json`), le rapport et le dossier du poster. Les mettre à jour supposait
  de régénérer ces livrables (objet probable de la section 26, tronquée). C'est fait ensuite, sur demande : §6.5.

## 6.5 Régénération du rapport et du poster avec 300 tests (17 et 18 décembre)

Demande : « régénère le rapport et le poster avec 300 tests ».

| Étape | Résultat | Journal ou preuve |
|---|---|---|
| Textes adaptés à la version corrigée | Gabarit du rapport (chapitre « Tableau de bord », section cartographique) ; titres des captures et `09_Dashboard.md` du constructeur du poster ; option `--onglet` de l'outil de capture | originaux dans `evidence/sources_avant_corrections/` |
| Captures | 43 anciennes archivées (`dashboard/screenshots/archive_avant_corrections_2026-12-17/`) ; 23 refaites sur le conteneur Docker (18 pages, 5 vues de la Cartographie dont l'avant / après dans Neo4j, restauré) | `dashboard/screenshots/` |
| Suite complète avant régénération | **300 réussis, 0 échec, 0 ignoré** (2 min 11 s) | `evidence/pytest_avant_regeneration.log` |
| Journal officiel | ancien (255) archivé sous `results/final/evidence/pytest_final_cartographie_255.log` ; nouveau = la suite ci-dessus | `results/final/evidence/pytest_final.log` |
| Rapport | 27 pages, 0 erreur, 0 citation indéfinie, 1 boîte trop pleine ; « La suite de tests compte 300 tests réussis, 0 en échec et 0 ignorés » | `results/final/evidence/build_rapport.log` |
| Dossier du poster | 83 fichiers ; archive de 9,6 Mo, intégrité OK ; `key_numbers.csv` : 300 / 0 / 0 ; les 12 captures copiées sont identiques aux nouvelles | `results/final/evidence/build_dossier_poster.log` |
| Passage de contrôle (après les deux constructions, Neo4j en service) | **300 réussis, 0 échec, 0 ignoré** (2 min 25 s) ; ensuite : 10 974 nœuds, 38 299 relations, aucune NetRoute ; NET-DYN version 111 ; tableau de bord sain sur 8501 | `evidence/pytest_controle_regeneration.log`, copié en `results/final/evidence/pytest_controle.log` (ancien : `pytest_controle_cartographie_255.log`) |

- **Fichiers modifiés dans les dossiers protégés** : uniquement les produits des deux constructions.
  - `reports/final/rapport_final.*` et `reports/final/figures/capture_decision.png`, `couplage.png` ;
  - le gabarit `reports/final/rapport_final_template.tex` (archivé avant) ;
  - `results/final/key_numbers_final.json` (seuls les nombres de tests dépendent du journal remplacé) ;
  - les journaux de `results/final/evidence/` (anciens archivés sous `*_cartographie_255.log`).

  Aucun résultat d'expérience, aucune donnée, aucun protocole modifié ; rien dans `Data/`, `experiments/`, `neo4j/` ou
  `notebooks/`.
- **Environnement, 18/12** :
  - Docker Desktop était arrêté. Il a été relancé avec l'accord de l'auteur, puis s'est mis à jour de lui-même (moteur
    29.10.2).
  - Les conteneurs à redémarrage automatique sont repartis, dont deux d'un autre projet, auxquels on n'a pas touché.
  - Le processus 9632 n'existait plus. Le conteneur du tableau de bord a été recréé sur **127.0.0.1:8501**, avec sa
    configuration par défaut ; il est sain.
  - Neo4j : même conteneur, 10 974 nœuds, 38 299 relations, aucune NetRoute ; compteur de version de NET-DYN à 105 avant
    le passage de contrôle (chaque suite l'incrémente).
- **Sécurité** : `evidence/docker_inspect_dashboard_avant.json` et `_apres.json` étaient des sorties brutes de
  `docker inspect` contenant le mot de passe de Neo4j en clair. La valeur a été masquée sur place, sans copie non
  masquée. Une recherche dans tous les fichiers texte de `RO/` (hors `.env`) n'en trouve plus aucune occurrence. Ces
  fichiers n'ont jamais été suivis par git.
