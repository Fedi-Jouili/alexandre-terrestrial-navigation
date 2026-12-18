# 16 — Version 3 : armée, climat, résistance, démonstrations de RO et finalisation (2026-12-13 → 2026-12-16)

Ce document est le journal de la v3, avec un bilan avant/après. Il couvre deux missions successives.

1. **Mission v3 du 2026-12-13** : « aide à la décision pour la marche d'une armée antique ». Elle comporte les
   phases A à H : résistance des épisodes, ressources, climat, Neo4j, modèles de RO, dashboard, validation et
   documentation.
2. **Mission finale du 2026-12-16** : reprise après interruption, validation, puis dossier du poster.

   Cette mission impose une règle que la v3 n'avait pas : les modèles d'optimisation sont exécutés et validés
   **uniquement sur des réseaux abstraits**. Le volet historique reste **descriptif et rétrospectif**. Aucun
   itinéraire n'est optimisé sur une géographie réelle, même antique.

Règles constantes :
- aucune donnée inventée ;
- une absence de mention est « non documentée », jamais zéro ;
- le climat moderne n'est qu'une approximation déclarée ;
- aucune recommandation militaire ;
- E1, E2 et `PROTOCOL_v2.md` restent inchangés.

## 1. Bilan par phase (état vérifié le 2026-12-16)

| Phase | Contenu | État | Preuve (fichier) |
|---|---|---|---|
| A — Résistance des épisodes | 12 épisodes datés, 5 critères. Intervalles, dominance nécessaire, Hasse, SMAA-2, τ de Kendall, D en intervalle | **terminé, vérifié** (protocole A figé avant calcul) | `Data/processed/resistance_*.csv`, `resistance_summary.json` ; `tests/test_resistance.py` (8 tests) |
| B — Ressources de l'armée | 16 effectifs, 19 observations de ravitaillement, 15 épisodes météo, 22 paramètres. Extraits vérifiés mécaniquement | **terminé, vérifié** | `Data/metadata/army_strength.csv`, `supply_observations.csv`, `weather_observations.csv`, `logistics_parameters.csv` |
| C — Climat et terrain | 43 points NASA POWER (MERRA-2, 2001–2025) et altitudes Copernicus. **Correctif** : moyenne des maxima journaliers (écart 2) | **terminé, corrigé, vérifié** | `Data/processed/climate_monthly.csv`, `experiments/PROTOCOL_v3_ecarts.md` |
| D — Neo4j | Army, Resource, Leg, Route, WeatherZone, Constraint, Parameter, ResistanceCriterion. Les 5 relations du sujet. Q24–Q30 | **terminé, vérifié** (14/14, idempotence, persistance) | `neo4j/validation/*.json`, `results/v3/historical/neo4j_*.csv` |
| E — Modèles de RO | RCSPP (étiquetage et PLNE), PL des dépôts et dual, grand M, Pareto, ε-contrainte, somme pondérée, Proposition 1, sensibilité | **terminé sur réseaux abstraits** ; non appliqué aux lieux réels (décision du 2026-12-16) | `src/logistics/model.py`, `src/logistics/demos.py`, `results/v3/abstract/` |
| F — Dashboard | 4 pages intégrées à la navigation : Fiche historique de l'armée, Analyse documentaire des épisodes, Logistique et climat, Démonstrations sur réseaux abstraits. Image 1.1 avec OR-Tools | **terminé, vérifié** (AppTest et captures réelles) | `dashboard/pages/p13–p16`, `dashboard/screenshots/13_…16_*.png` |
| G — Validation sur cas réels | Volet **rétrospectif** : durées rapportées comparées à un calcul distance / vitesse. Aucune optimisation | **terminé** ; 1 validation dans la plage, 1 calage, 1 désaccord, 1 accord partiel | `results/v3/historical/retrospective_validation.json` |
| H — Documentation | suivi/Audit/16, suivi/Audit/08, PROJECT_STATUS, PROJECT_PLAN, guides, bibliographie, chiffres clés, rapport régénéré, dossier poster | **terminé** | ce document ; `Poster_Package_Final/` |

Une phase a été écrite mais **non exécutée**. Il s'agit de l'application du RCSPP, des dépôts et du Pareto aux trois cas
historiques : un calcul de quelques minutes a été arrêté le 2026-12-13, puis abandonné le 2026-12-16 par décision de
mission. Le script est archivé (`tools/archive/run_logistics_cas_historiques_NON_EXECUTE.py`). **Aucun résultat**
n'en est présenté.

## 2. Correctifs et défauts trouvés pendant la v3

| N° | Défaut | Découvert par | Correction | Effet |
|---|---|---|---|---|
| N-19 | `T2M_MAX` de la climatologie POWER est le **maximum absolu** de la période. `T2M_MAX_AVG` est la moyenne des **maxima mensuels**. Aucun des deux n'est la moyenne des maxima journaliers | Températures invraisemblables (Drapsaka 25,6 °C en janvier) ; contrôle sur les séries journalières : écart ≤ 0,66 °C à la moyenne des maxima mensuels | `tmax_c` recalculée sur 43 séries journalières de 9 131 jours (aucune valeur manquante). Écart consigné hors du protocole figé | Alertes chaleur de 274 à 116 mois-points ; total des alertes de 303 à 152. Tables antérieures archivées dans `Data/processed/archive/` |
| N-20 | Les « cinq jours » de Diodore 17.68 et de Quinte-Curce 5.3.17 se comptent **depuis l'Uxiane**, pas depuis Suse | Relecture des passages | Justification de l'arc PG-1 corrigée : durée non comparable | Aucune validation fondée sur ce chiffre |
| N-21 | PL des dépôts : le stock n'était imposé suffisant que sur le dernier arc. Une livraison à l'arrivée pouvait compenser un stock négatif en route | Banc d'essai : grand M ≠ énumération sur 6 instances abstraites sur 60. Le grand M était juste, grâce à q ≤ capacité | Contrainte y_k ≥ τ_k sur chaque arc. Coût marginal d'un jour de besoin = somme de deux duaux. Test de non-régression ajouté | 60/60 après correction ; exemple manuel M3 inchangé (11 250) |
| N-22 | Le grand M déclarait « ouvert » un dépôt sans livraison | Exemple M3 avec 3 dépôts autorisés | Seuls les dépôts qui livrent sont comptés | Affichage seulement |
| N-23 | p13 à p16 écrites mais absentes de `app.py` | Inspection du 2026-12-16 (également relevé par `Poster_Package_V3`) | Section « Armée, climat et logistique (v3) » ajoutée à la navigation, avec test | 16 pages |
| N-24 | `results/key_numbers.json` obsolète : 44 → 216 fichiers bruts, 290,3 → 369,3 Mo, 10 → 28 sources | Test des chiffres clés (échec attendu) | Rapport et ancien poster archivés, puis régénérés | Test vert |

## 3. Démonstrations sur réseaux abstraits (exécutées)

Tous les nœuds s'appellent S, A, B, C, T. Les distances et ressources sont synthétiques, et le profil de
température est une sinusoïde déclarée. Fichiers : `results/v3/abstract/` ; script : `tools/run_v3_results.py`.

| Démonstration | Méthode | Vérification | Résultat |
|---|---|---|---|
| M1 : choix d'itinéraire | RCSPP, étiquetage (programmation dynamique) contre PLNE espace-temps (SCIP) | Calcul manuel | Front (6 j ; 2 j sans eau) par A et (7 ; 1) par B ; direct (8 ; 4) dominé. Les trois méthodes sont identiques |
| M2 : fenêtre saisonnière | Attente explicite dans le réseau espace-temps | Calcul manuel | Sans attente : 40 jours, au-delà des 30 jours de vivres. Avec 30 jours d'attente : arrivée au jour 34 |
| M3 : dépôts | PL (GLOP, simplexe) ; dual écrit explicitement (HiGHS, simplexe dual) ; écarts complémentaires ; différences finies ; grand M (SCIP) | Calcul manuel | Coût 11 250 jour·km (A : 10 j, B : 11 j). Duaux 300 / 750 / 750 / 750. Dualité forte (écart 0). Grand M = énumération : 0 dépôt infaisable, 1 → 15 750, 2 → 11 250 |
| Banc RCSPP | 300 réseaux aléatoires (graine 20261216) | Force brute | **300/300** identiques ; 86 faisables, 214 infaisables. Étiquetage 0,04 ms, PLNE 4,4 ms (médianes) |
| Banc dépôts | 60 chaînes aléatoires (graine 20261217) | Énumération des sous-ensembles | **60/60** grand M = énumération ; dualité forte 60/60 |
| Multicritère | 36 alternatives (3 itinéraires × 12 périodes), 5 critères, grille de 216 scénarios | 400 tirages dans les boîtes | Proposition 1 : 36 « possiblement efficaces », aucune nécessairement efficace ni toujours dominée. Cohérent avec l'échantillonnage. Dans les 216 scénarios communs, 5 alternatives sont efficaces partout et 26 jamais : la boîte est prudente |
| Sensibilité | Vitesse 20–40 km/j × eau 2–6 jours (M1) ; capacité de portage 26–40 jours (M3) | Pente du coût | Bascule d'itinéraire selon la vitesse ; pente du coût = somme des duaux de capacité (vérifié) |

**Formulations théoriques non exécutées.** Aucune : chaque modèle cité est exécuté et testé. Seule la Proposition 1
est un résultat théorique (suivi/Audit/10). Elle est ici appliquée au niveau des alternatives, avec H1–H4 supposées à ce
niveau.

## 4. Volet historique (descriptif et rétrospectif)

| Élément | Résultat | Fichier |
|---|---|---|
| Résistance rapportée | 9 épisodes classables, 3 non classables (Milet, Portes persiques, Aornos). Seule dominance certaine : Issos devant le Granique. Tyr 1er en rang moyen (1,75). τ Arrien / vulgate = 0,8 (n = 5, p = 0,083) | `resistance_summary.json` |
| Hindou Kouch 327 | 10 jours rapportés (Arrien 4.22) ; calcul de 8 à 20 jours : **dans la plage** | `retrospective_validation.json` |
| Hindou Kouch 329 | 16–17 jours rapportés : **calage** du facteur de neige, s ∈ [0,51 ; 0,71] en jours entiers ([0,588 ; 0,625] en continu), sous l'hypothèse non documentée d'un même tracé | idem |
| Gédrosie | 60 jours rapportés (Arrien 6.24) contre 11–14 jours calculés à 30 km/j. **Désaccord**, rapporté et non corrigé. Pura n'est pas localisée ; vitesse implicite 5,2–6,5 km/j | idem |
| Portes persiques | Strabon 15.3.1 : 4 200 stades = 745–839 km, soit f implicite 1,47–1,65 contre [1,2 ; 1,5] au protocole : **accord partiel**. La neige rapportée (Diodore 17.68) n'est pas visible dans les normales (0,46 mm/j < 1) | idem |

## 5. Neo4j, Docker, tests (2026-12-16)

- **Neo4j 5.26.35** : 10 273 nœuds et 35 571 relations, dont 5 Route documentées, 14 HAS_LEG et 5 FOR_ARMY.
  - Contrôles : 14/14 avec réimport. Idempotence vérifiée ; persistance vérifiée après redémarrage réel.
  - 30 requêtes Q01–Q30.
  - Sauvegardes : `neo4j/backups/dump_20261213T155154`, `…T160919`, `dump_20261216T113124`, `…T114436`.
- **Docker** : `ro-alexandre-neo4j` sain ; `ro-alexandre-dashboard` sur l'image 1.1 (OR-Tools 9.15), sain. Ports
  ouverts sur 127.0.0.1 seulement.
- **Tests** : `python -m pytest tests dashboard/tests`. Le nombre exact est dans PROJECT_STATUS §11 et
  `Poster_Package_Final/15_Validation_et_tests.md`.

## 6. Limites restantes

- Le climat est moderne (2001–2025) et la maille ne résout pas les cols.
- Les autonomies (4 jours d'eau, 30 jours de vivres) viennent d'épisodes particuliers. Les besoins modernes sont des
  hypothèses déclarées.
- Le volet historique ne permet aucune conclusion d'optimalité : les durées rapportées sont des cohérences ou des
  désaccords, pas des preuves (E2).
- Le classement de résistance reste partiel : une seule dominance certaine.
- Les extraits vérifiés ne donnent ni l'armement ni le nombre de bêtes de somme. Aucune quantité n'est affichée.
- Les identités (auteur, établissement) inscrites dans `Poster_Package_V3` ne figurent dans aucun document du projet.
  Elles sont à confirmer par l'équipe.
- La problématique v3 reste à valider par l'équipe et l'enseignant.

## 7. Addendum — finalisation (2026-12-16, après-midi)

Ce journal décrit l'état avant la finalisation. L'état final est décrit dans `suivi/PROJECT_STATUS.md` § 12 et évalué dans
`suivi/Final_Evaluation/18_Reevaluation_Finale.md`. Les comptes de la section 5 (10 273 nœuds, 35 571 relations, 14/14,
183 tests) sont antérieurs à l'import des réseaux expérimentaux.

Les comptes finaux sont les suivants :
- 10 974 nœuds et 38 299 relations ;
- 15/15 contrôles ;
- 225 tests réussis.

**Déroulement des expériences confirmatoires.**
1. Gel du protocole A/B/C (empreinte vérifiée avant chaque calcul).
2. Première exécution interrompue : la PLNE confondait la limite de temps et l'infaisabilité (N-25). Un statut a été
   ajouté, puis le calcul a été relancé en deux processus.
3. Inspection des résultats. Le résumé comptait comme désaccords les 8 infaisabilités prouvées par les deux méthodes
   (N-27). Il a été corrigé et entièrement dérivé du CSV ; les fichiers d'origine sont archivés dans
   `results/final/evidence/`.
4. Vérification complémentaire hors protocole des 19 cas non conclus. Tous sont confirmés et aucun désaccord n'apparaît
   (N-31).
