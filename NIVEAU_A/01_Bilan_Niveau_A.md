# Niveau A · Bilan de validation du 20 décembre 2026

**Les quatre erreurs critiques sont corrigées et vérifiées.** Le socle A1 à A6 est réalisé. L’utilisation locale des modèles corrigés est défendable dans les domaines testés. Une diffusion intégrale et une interprétation physique stricte des journées civiles restent insuffisamment justifiées. La [note réévaluée](05_Evaluation_Academique.md) est de **17,10/20**, contre 15,80 dans l’audit.

Les deux changements de résultats scientifiques identifiés sur les fronts V1 sont fournis dans des copies séparées. La [comparaison des empreintes](comparaison.json) ne montre aucun écart sur les fichiers inventoriés des résultats, données, protocoles, documents de suivi et preuves d’audit. Aucun commit ni envoi distant. Les niveaux B et C restent en attente de validation.

## Comparaison avant et après

| Domaine | État audité | État après intervention A |
|---|---|---|
| Critiques P0 | 4 défauts reproduits | **0 restant**. Les 15 cas initialement en échec passent |
| Importants P1 | 24 constats | 9 corrigés, 6 partiels, 8 limites assumées, 1 non résolu. **15 restent à prendre en compte** |
| Modèles | 50 points sur 51, plans incomplets acceptés, 9 jours restitués sur 12, perte possible du meilleur profit | 51 points ou arrêt explicite, plans contrôlés, 12 jours et coût de 54 justifiés par 4 visites, optimum de 1,0001 préservé |
| Résultats | Références et fronts historiques | 240 références et 87 témoins civils inchangés. Deux ensembles V1 sur 30 révisés. Aucun désaccord dans 1 785 comparaisons à l’énumération |
| Temps et réseaux | Risque d’interpréter les jours comme un plafond de 7 h, causes de coupure ambiguës | 75 dépassements cumulés sur 87 quantifiés. S2 reste déconnecté et X1 sensible au seuil. Aucune liaison créée |
| Données | Sentinelles (0, 0) conservées dans ORBIS, trois origines à préciser | Copie contrôlée avec 23 nœuds et 102 arêtes isolés. Deux filiations locales établies. Version amont GIS incertaine |
| Tests | 404 réussites, 46,50 % de lignes atteintes | **439 réussites**, zéro échec, zéro omission, trois avertissements SWIG. **50,51 %** de lignes atteintes |
| Neo4j | Import et mise à jour déjà testés. Restauration complète à établir | Deux imports concordants, 149 258 étapes avec heures, sauvegarde et restauration à neuf, perturbations réversibles vérifiées |
| Dashboard | 18 pages explorées, faux dialogue en accès direct et débordements mobiles | 30 relevés sur 18 pages, aucune exception ni page absente observée. Deux PLNE et deux écritures sur clone. Quatre vues mobiles sans débordement global |
| Reproductibilité | Cinq écarts V2 et dépendance au poste | Un contenu original retrouvé sur cinq. Nouveau changement de solveur tracé séparément. Deux lots minimaux vérifiés hors dépôt. Reconstruction intégrale encore limitée |
| Note indicative | 15,80/20 | **17,10/20**, soit +1,30 point avec le même barème |

## Décisions par chantier

| Étape | Travail livré et contrôle de réception |
|---|---|
| A1 | [Ordre initial](00_Ordre.md), [inventaire](initial.json), sauvegarde privée des sources, [15 échecs reproductibles](avant_p0.log) et [filiation V2](filiation_v2.json) |
| A2 | Contrat de plan, domaines et ressources vérifiés. Concordance des [100 réseaux](m1.csv) avec les deux solveurs |
| A3 | Arrêts explicites, bornes, objectifs successifs et égalité primaire. [1 785 cellules et pondérations](cellules_v1.csv), [240 références](references_v1.csv) et [deux révisions](indicateurs_revises.csv) |
| A4 | Calendrier et livraisons par visite, limitations du couplage explicites. Concordance des [324 cas de stocks](depots.csv) |
| A5 | [16 calculs scénario-mois](civils.json), rapprochement horaire, distinction graphe, calendrier et budget, rejet de H2 maintenu, [copie ORBIS](orbis.json) et [sources auxiliaires](sources_hors_journal.json) |
| A6 | [Double import](creation.json), [restauration et suite complète](validation_tests.json), [navigateur](navigation.json), [lots minimaux](lots.json), [contrôle des livrables](bilan_verifie.json) |

## Ce que le recalcul change

À profit et difficulté constants, le coût passe de 325 à 322,3 pour la pondération sur n = 9, graine 2, et de 393,8 à 390,5 pour ε sur n = 11, graine 4. Le classement moyen des méthodes est maintenu. Les copies corrigées se trouvent dans [les points](front_points_v1_A.csv) et [les indicateurs](front_quality_v1_A.csv). Le [dossier scientifique](02_Corrections_et_resultats.md) détaille le protocole et classe les conclusions maintenues, renforcées, révisées ou invalidées.

Le S1 rapide de juillet demande 714,37 h pour 686 h nominales. Les 98 jours représentent une convention discrète. Le calcul de 114 jours par plafonds successifs évalue le seul tracé retenu. Le temps optimal sous plafond strict reste inconnu. La comparaison civile ne démontre ni la route historique ni l’impossibilité d’un passage en dehors du graphe.

## Couverture et qualité des vérifications

La [mesure initiale](../AUDIT_INDEPENDANT/evidence/couverture.csv) compte 9 707 lignes atteintes sur 20 874. La [mesure finale](couverture.csv) en compte 10 700 sur 21 184, soit environ **+4,01 points**. [suite.py](suite.py) conserve le principe de mesure sous Python 3.14 par événements LINE, pour le processus pytest et hors fichiers de tests. Les définitions exécutées comptent. Les branches, sous-processus, oracles hors pytest et interactions navigateur ne sont pas intégralement représentés.

| Module | Avant | Après | Contrôle déterminant |
|---|---:|---:|---|
| src/optimization/exact.py | 82,47 % | 94,16 % | Égalité primaire, budgets infaisables et grille |
| src/logistics/model.py | 95,40 % | 94,48 % | Extension de 609 à 725 lignes mesurables. Les lignes atteintes passent de 581 à 685, le taux recule légèrement |
| src/geonet/bicritere.py | 89,06 % | 90,00 % | Horizon, fermetures et attente interdite |
| src/geonet/reseau.py | 29,66 % | 78,39 % | Deux rives, filtres et absence de faux pont |
| src/geonet/relief.py | 25,90 % | 67,63 % | Petit terrain déterministe et voisinage |
| src/geodata/harmonise.py | 32,01 % | 40,17 % | Sentinelles et contrôle des extrémités |
| tools/neo4j_civil.py | 0,00 % | 63,02 % | Refus d’un import incomplet. Le double import réel est contrôlé séparément |
| src/graphs/temps_civil.py | Nouveau | 90,00 % | Heures, résidus et raisons d’échec |

Le [journal final](pytest_complet.log) fait foi pour les tests après correction. L’absence d’échec observé ne garantit pas les cas non couverts. Les 35 cas supplémentaires ciblent les défauts et invariants. Les 100 réseaux, 324 cas de stocks et 1 785 comparaisons ne sont pas additionnés au nombre de tests pytest.

## État des 46 problèmes

Le [registre enrichi](04_Registre_Problemes.csv) reprend les onze colonnes d’origine et huit champs de suivi. Les preuves avant correction sont relatives à l’audit et ses preuves. Les preuves après correction sont relatives au présent dossier, sauf mention d’un autre chemin. La priorité historique est conservée.

| Priorité | Corrigé et vérifié | Partiellement corrigé | Limitation assumée | Non résolu | Non applicable | Total |
|---|---:|---:|---:|---:|---:|---:|
| P0 | 4 | 0 | 0 | 0 | 0 | 4 |
| P1 | 9 | 6 | 8 | 1 | 0 | 24 |
| P2 | 4 | 1 | 4 | 8 | 0 | 17 |
| P3 | 0 | 0 | 0 | 1 | 0 | 1 |
| **Total** | **17** | **7** | **12** | **10** | **0** | **46** |

Les 30 fiches du niveau A se répartissent entre 17 corrections vérifiées, 7 corrections partielles et 6 limites assumées. Les 16 autres conservent les constats de l’audit. Une limitation assumée reste comptée dans les points résiduels.

- **Sept corrections partielles.** D01 et E01 nécessitent des pièces d’origine actuellement absentes. T01 conserve des zones peu testées. R01 à R04 restent ouverts pour la reconstruction complète, les droits de diffusion, le verrouillage global des dépendances et l’examen de toutes les sorties historiques.
- **Douze limitations assumées.** G01–G04, G06–G09, D02, D03, D05 et N03 concernent la discrétisation, les coupures, la portée des hypothèses, la couverture spatiale, les sources et les lieux isolés.
- **Dix sujets hors A non résolus.** N01 demeure le seul P1 de cette catégorie, lié au coût d’extraction des arcs. D04, E02, E03, N02, I02, I03, T02 et T03 relèvent des données, des comparaisons statistiques, des références, de l’interface et de la maintenance. R05 est facultatif.

## Décision de passage

Le niveau A peut être soumis à validation pour une démonstration locale avec ses réserves. Conserver ensemble le [journal de traçabilité](03_Provenance_et_reproduction.md), la sauvegarde privée et les références historiques. Le dépôt complet n’est pas qualifié pour une diffusion générale. Le [plan initial](../AUDIT_INDEPENDANT/06_Plan_Correction_Amelioration.md) demeure le point de départ de la suite éventuelle. Aucun travail des niveaux B ou C n’a été lancé.
