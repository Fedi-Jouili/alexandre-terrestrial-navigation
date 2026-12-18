# Interactions réelles sur la page 18 « Cartographie et comparaison des trajectoires » — 2026-12-17

Instance évaluée : `http://127.0.0.1:8502` (code actuel du projet, lancée pour l'évaluation), Neo4j 5.26.35 en service.
Pilote : `scripts_evaluation/t_carto.py` et `t_carto2.py`. Le premier script s'est arrêté sur le délai d'attente de la
PLNE (étape 8) avant d'écrire son JSON ; les valeurs ci-dessous sont celles qu'il a imprimées. Le second script a
complété l'étape 8 et écrit `interactions_p18_complement.json`.

| # | Action réelle | Résultat lu dans la page | Verdict |
|---|---|---|---|
| 1 | Clic souris sur le marqueur « Bataille de Gaugamèles » (E12) | La fiche reste sur E01 (Hellespont) ; voir `clic_carte_diagnostic.md` | **échec** (D-08) |
| 2 | Curseur chronologique → 334 puis → 330 | 5 épisodes affichés à 334 ; 17 épisodes à 330 | conforme |
| 3 | Ajout des couches climat moderne, alertes chaleur, hydrographie, altitude | Les 4 couches s'ajoutent (10 couches actives) ; capture `t18_03` | conforme, carte surchargée (D-27) |
| 4 | Fond « Carto Positron (Internet) » | Fond chargé (connexion Internet disponible) ; capture `t18_04` | conforme |
| 5 | NET-PARETO, point du front → 3 | « 3 : jour 8, 0 j sans eau » ; tableau : durée min 6/2, déficit min 8/0, point 3 8/0 | conforme (vérifié indépendamment) |
| 6 | NET-SAISON, retrait de K-FERM | Durée min = déficit min = jour 8, 0 j sans eau, c1 → c2 ; « front d'un point » | conforme (vérifié indépendamment) |
| 7 | NET-INCOMPATIBLE choisi dans la liste après NET-SAISON | « faisabilité : oui », jour 6 par x1 → x2 ; contraintes actives : [] | **résultat faux** (D-02) |
| 7 bis | NET-INCOMPATIBLE ouvert par l'URL (`?reseau=NET-INCOMPATIBLE`) | « Aucun itinéraire faisable » + causes (x1 fermé, y1 > 30 j de vivres) ; contraintes actives : [K-FERM-X] | conforme |
| 8 | NET-G20-1, méthode PLNE | Page bloquée 167,7 s ; « La PLNE n'a pas conclu dans la limite de 60 s » **et** « faisabilité : non » dans les deux tableaux | message correct, tableau trompeur (D-03, D-13) |
| 9 | NET-DYN après la fermeture ajoutée par le bouton de la page Couplage | « référence jour 6 par d1 → d2 ; état actuel jour 10 par d3 → d4 » | conforme (vérifié indépendamment) |
