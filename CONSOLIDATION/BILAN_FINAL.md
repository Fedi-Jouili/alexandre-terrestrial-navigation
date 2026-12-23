# Bilan final du projet de recherche opérationnelle

**État local du 21 décembre 2026 · 17,70 / 20 à titre indicatif**

La démonstration et l’analyse des simulations civiles sont utilisables avec la copie complète et les services locaux. Les 87 solutions de référence ont été retrouvées depuis Neo4j. Les quatre défauts critiques disposent de contrôles de régression réussis. La reconstruction intégrale sur un poste tiers et la publication du dépôt complet restent à établir.

**Portée scientifique.** Les trajectoires calculées sont des simulations sous hypothèses, sur des graphes construits avec des données de périodes différentes. Le contexte historique est descriptif. Les résultats ne permettent ni d’attester ces trajets ni de conclure à l’optimalité des choix historiques.

[Registre des 46 constats](REGISTRE.csv) · [Contrôle de la remise](preuves/verification.json) · [Guide de reproduction](../documentation/REPRODUCTIBILITE.md) · [Démonstration locale](http://127.0.0.1:8501/cartographie?vue=civil)

## 1. Clôture des 46 constats

Le [registre initial](../AUDIT_INDEPENDANT/04_Registre_Problemes.csv) donne l’identifiant, la gravité et la priorité d’origine. Le [registre courant](REGISTRE.csv) conserve ces champs, qualifie le résultat effectif et relie chaque constat à des pièces existantes. Les chemins partent de la racine du projet. Un cas pytest indiqué sert de témoin. Les résultats méthodologiques reposent aussi sur des tables et des contre-calculs.

| Priorité initiale | Correction vérifiée | Correction partielle | Limitation assumée | Total |
|---|---:|---:|---:|---:|
| P0 critique | 4 | 0 | 0 | 4 |
| P1 importante | 9 | 7 | 8 | 24 |
| P2 recommandée | 9 | 3 | 5 | 17 |
| P3 facultative | 1 | 0 | 0 | 1 |
| **Ensemble** | **23** | **10** | **13** | **46** |

Les 23 corrections vérifiées répondent au défaut dans le domaine indiqué. Les dix corrections partielles concernent D01, E01, N01, I02, T01, T03 et R01 à R04. Les treize limites sont G01 à G04, G06 à G09, D02, D03, D05, E03 et N03. Les validations humaines sont indiquées dans une colonne séparée pour éviter le double comptage. **Quinze constats P1** restent partiels ou limités. Les constats de risque conservent leur qualification initiale, même lorsqu’une mesure préventive est en place.

### Ce qui est utilisé aujourd’hui

| Niveau | Intégration vérifiée et portée |
|---|---|
| [A](../NIVEAU_A/01_Bilan_Niveau_A.md) | M01 à M04 couvrent la fin de l’énumération, le contrôle du plan, les visites répétées et la priorité du critère principal. Les cas ciblés figurent dans la [suite active](preuves/tests.csv). Le code courant est corrigé. Les sorties V1 et ORBIS demandent le choix explicite de la bonne version. |
| [B](../NIVEAU_B/02_Bilan_Niveau_B.md) | Les requêtes indexées pour S2, S3 et X1 en configuration de base, l’accès au comparateur et les chemins des 17 carnets sont présents. S1 conserve son plan antérieur. Les sensibilités et analyses statistiques restent des comparaisons séparées des protocoles. |
| [C](../NIVEAU_C/01_Bilan_Niveau_C.md) | Le diagnostic de coupure, les perturbations et le cas minimal sont vérifiables localement. La liaison expérimentale de S2 et les scénarios de stress ne modifient pas la carte de référence. Deux retours indépendants manquent. |
| [D](../NIVEAU_D/01_Bilan_Niveau_D.md) | La fiche de coût se consulte depuis [le comparateur](../dashboard/components/civil.py). Les sources, étapes et heures ont été vérifiées sur les données du conteneur. Le catalogue conserve les versions. La contrainte commune de ravitaillement civil reste écartée. |

**V1.** Le [contrôle des versions](preuves/donnees.json) retrouve deux écarts parmi 1 397 lignes de points et deux lignes sur 60 pour la qualité. À profit et durée identiques, le coût passe de 325 à 322,3 pour la somme pondérée à neuf nœuds, graine 2, et de 393,8 à 390,5 pour ε-contrainte à onze nœuds, graine 4. Les 1 785 comparaisons à l’énumération sont concordantes dans la [preuve A](../NIVEAU_A/cellules_v1.csv). Citer les [points révisés](../NIVEAU_A/front_points_v1_A.csv) et les [indicateurs révisés](../NIVEAU_A/front_quality_v1_A.csv). Les lecteurs de `front_*_raw.csv` conservent les résultats antérieurs.

**ORBIS.** L’ancien GeoPackage contient 298 lieux et 906 arêtes. Les 23 sentinelles en (0,0) affectent 102 arêtes. La préparation active rejouée retrouve les mêmes identifiants et géométries que la [copie locale corrigée](../NIVEAU_A/orbis_controle.gpkg), avec 275 lieux et 804 arêtes. L’ancienne couche reste conservée à des fins de traçabilité. Les [statistiques de contrôle](../NIVEAU_A/orbis.json) signalent encore des rapports de distance atypiques. Cette couche comparative ne valide aucune liaison civile.

## 2. Neo4j et Docker

**Anomalie de traçabilité corrigée.** Le [constat D](../NIVEAU_D/proprietes_base.json) est confirmé. Le paramètre de sept heures par jour était présent et les 149 258 relations `GEO_STEP` étaient toutes dépourvues de `r.hours`. L’ancien importeur écrivait les jours seuls. Le [comparatif des deux versions](preuves/lecture_graphe.json) explique comment un ancien volume peut présenter cet état. La date et la commande précises de l’import d’origine ne sont pas établies.

Le solveur utilise les jours nominaux, les conditions de fermeture et les fractions sèches. La fiche de provenance pouvait reconstituer le temps de marche sur les profils disponibles. L’absence de la propriété rendait le contrôle direct incomplet, notamment pour les variantes. La convention reste `max(1, round(H / 7))` pour les jours et `round(H, 2)` pour les heures, où H est la somme des temps de segments avant arrondi. Un dépassement de sept heures est donc possible.

| Scénario | Étapes avec heures avant | Après / total | Points de référence conservés |
|---|---:|---:|---:|
| S1 | 0 | 117 050 / 117 050 | 55 |
| S2 | 0 | 626 / 626 | 0 |
| S3 | 0 | 31 306 / 31 306 | 4 |
| X1 | 0 | 276 / 276 | 28 |

1. La [sauvegarde à froid](preuves/sauvegarde.json) a nécessité un arrêt et une reprise de 35,82 secondes. Le dump privé de 80 286 946 octets a été restauré sur volumes neufs pour l’essai et la suite d’intégration.
2. Les [profils](preuves/profils.json) ont été contrôlés depuis les entrées et réseaux archivés. Les extrémités, jours, altitudes, mailles, neige, fractions sèches et 31 891 164 positions de segments ont été rapprochés. Les 76 257 segments comptés par scénario ont été vérifiés avec leur géométrie et leur provenance.
3. Après [essai sur restauration](preuves/clone_apres.json) et comparaison des états initiaux, une [transaction unique](verification/coherence.py) a renseigné uniquement les heures manquantes. Les contrôles [avant](preuves/usage_avant.json), [après](preuves/usage_apres.json) et en [nouvelle session](preuves/lecture_graphe.json) concordent. Les 16 fronts, y compris les fronts vides, ont été recalculés avec leurs durées, expositions, départs, arcs et attentes. Les premières arrivées concordent avec le second calcul.
4. La [validation Neo4j](preuves/neo4j.json) donne 88 663 nœuds, 270 628 relations, 41 contraintes, 46 index en ligne et 35 requêtes scientifiques exécutées. Sur les 16 contrôles de l’outil, deux relisent des preuves historiques d’import civil et de comparaison. Aucun réimport de la base d’usage. La vérification courante couvre en plus les 87 témoins, 1 712 passages d’étape et 44 459 occurrences de segments, ainsi que trois variantes de calcul direct.

[Docker](preuves/docker.json) indique deux services sains, Neo4j Community 5.26.35 et le dashboard 1.1. Les 11 montages du dashboard sont en lecture seule. Les six fichiers chargés contrôlés dans le conteneur concordent avec leurs copies locales. La santé HTTP, la configuration Compose et les dépendances Python de l’hôte et du conteneur sont validées. Les images locales sont identifiées par empreinte. Les étiquettes Compose restent susceptibles de changer. Le [guide technique](../documentation/NEO4J_DOCKER_GUIDE.md) distingue restauration, reconstruction et fonctionnement quotidien.

## 3. Suite complète et interface

**458 réussites, aucun échec, aucune erreur ni saut à l’exécution.** Une seule collecte pytest 9.2.0 sous Python 3.14.2 a identifié 480 cas. Les 22 désélections correspondent à deux modules documentaires et deux cas mixtes exclus conformément au périmètre. Le [journal](preuves/pytest.log) indique 166,38 secondes et trois avertissements de dépréciation SWIG. Le [relevé](preuves/suite.json) et la [liste nominative](preuves/tests.csv) permettent de vérifier le décompte. Les quatre tests du module d’intégration V2 en font partie.

Les assertions numériques du cas civil mixte ont été contrôlées à part, dont les 256 lignes uniques, la répartition des échecs et les 87 points de référence. Le [contrôle d’intégration](preuves/integration.json) retrouve les mêmes inventaires et la même signature des contraintes des 19 réseaux après les tests sur restauration. Les [20 contrôles autonomes de C](preuves/controles_C.log), les sessions navigateur et les sélections antérieures n’entrent pas dans les 458 réussites.

| Code mesuré | Lignes atteintes / exécutables | Couverture |
|---|---:|---:|
| src | 4 917 / 8 063 | 60,98 % |
| dashboard | 4 521 / 4 948 | 91,37 % |
| experiments | 457 / 1 294 | 35,32 % |
| tools | 692 / 7 161 | 9,66 % |
| **Total** | **10 587 / 21 466** | **49,32 %** |

La [mesure](verification/suite.py) compte les lignes atteintes dans le processus pytest via `sys.monitoring`, hors tests et outils documentaires exclus. Elle ne couvre ni les branches ni les sous-processus ni les vérifications complémentaires. Les [lacunes par fichier](preuves/couverture.csv) sont importantes dans les outils, l’import géographique (23,21 % pour `neo4j_geo.py`) et l’harmonisation (40,17 %). Le pourcentage de B, 50,77 %, concernait un autre état du code.

**Navigateur.** Les [18 pages](preuves/pages.json) ont répondu en accès direct, dont `/decision`. La [fiche civile](preuves/navigation.json) a été testée sur les archives puis en calcul direct, avec changement de sélection au clavier. Les heures venaient de la base sans alerte de reconstitution. Aucun débordement global sur cette fiche à 1 440, 420 et 320 pixels. [Testabilité, Logistique et Décision](preuves/navigation_etroite.json) passent aussi aux deux largeurs étroites. Les anciennes exceptions et le signal natif Windows du [premier essai D](../NIVEAU_D/01_Bilan_Niveau_D.md) ne se sont pas reproduits. Une cause intermittente reste possible.

**Contrôle textuel à interpréter.** L’[ancien vérificateur](preuves/chiffres_interface.json) a retourné un échec de correspondance littérale, avec 31 attentes sur 44 retrouvées aux emplacements prévus. Certaines vérifient un libellé de catégorie. Les 13 absences demandent une vérification du contexte. La [relecture des pages actuelles](preuves/lecture_interface.json) confirme neuf correspondances par déplacement, présentation ou ventilation. Quatre réserves subsistent.

- Le statut des conditions de testabilité est désormais celui de la matrice V2. L’ancien énoncé V1 n’a pas d’équivalent direct.
- Le taux du glouton est présent. Celui du recuit à 41,7 % n’a pas été retrouvé dans le résumé visé.
- Le total de 20 160 exécutions d’heuristiques et le couple de totaux E2 de 1 440 et 825 ne sont pas retrouvés sous la forme attendue.

Les cinq rapprochements documentaires de l’outil échouaient également à cause du chemin historique `Audit/`. Les cinq valeurs ont été retrouvées sous [suivi/Audit](../suivi/Audit/11_DM2_Experimental_Results.md). Cet écart de chemin est résolu dans la vérification de consolidation.

Pour toute citation, utiliser les sources numériques et les pages détaillées. Les preuves de l’outil historique restent inchangées. Le contrôle n’attribue aucune réussite supplémentaire à pytest.

## 4. Données, gels et reproductibilité

Les [contrôles locaux](preuves/donnees.json) ont relu 561 bruts, vérifié les archives ZIP et GZ, les 19 réseaux, les dix contrôles métrologiques et les 17 carnets. Le journal couvre 558 fichiers, sans fichier journalisé manquant ni divergence. Les [trois autres empreintes](../NIVEAU_A/sources_hors_journal.json) restent locales. La génération des points climatiques et le fichier de recherche documentaire sont décrits. La version amont de l’archive SIG Pleiades reste incertaine.

Sur 22 entrées de contrôle des protocoles, les **cinq divergences V2** et l’évolution identifiée de `src/optimization/exact.py` sont de nouveau constatées. Un exemplaire du protocole portant le contenu attendu existe ailleurs. Les versions attendues de `experiments/run_e2.py`, `src/optimization/testability.py`, `tests/test_testability.py` et `requirements.txt` restent introuvables dans les éléments examinés. La [filiation](../NIVEAU_A/filiation_v2.json) distingue l’évolution M04 de ces écarts. Aucun nouvel écart. Le [gel civil](../NIVEAU_A/transition_geo.json) est vérifié à partir des sources conservées, sans changement de manifeste.

Les [17 localisateurs](preuves/carnets.csv) fonctionnent dans une copie renommée. Les [carnets 14 et 17](preuves/copie_renommee.json) y ont été réexécutés intégralement. Les quinze autres ont été contrôlés par leur structure, leur localisation et leurs sorties conservées. Le [cas C4](preuves/reproduction.json) a été rejoué sous Windows et en conteneur Linux sans réseau, avec Python 3.14.2. L’optimum sous budget est au jour 32 pour l’horizon 35 et aucun choix ne satisfait le budget à l’horizon 31. Le contrôle négatif détecte l’altération de l’exemple. Ces vérifications sont internes.

Les grandes campagnes n’ont pas été relancées. Leurs fichiers ont été contrôlés, les fronts de base recalculés et les tirages déjà enregistrés dépouillés indépendamment. Une reproduction intégrale des versions historiques à partir du seul code diffusé n’est pas établie.

## 5. Conclusions scientifiques et validations manquantes

- **Durée.** Pour S1 en juillet, le trajet rapide représente 714,37 heures pour 98 jours nominaux, soit 28,37 heures au-delà du produit 98 × 7. Un plafond par étape conduit à 114 jours sur le tracé initial, puis à 107 après réoptimisation. Le [calendrier journalier](../NIVEAU_B/03_Sensibilite_Civile.md) change 33 couples sur 77 comparables et fait perdre une faisabilité. La conservation des heures en base ne modifie pas cette sensibilité.
- **Connectivité.** Sur 256 cas, 188 sont réalisables et 68 infaisables. S2 en représente 64, X1 quatre au facteur hors route de 0,6. [C2](../NIVEAU_C/03_Connectivite.md) atteint le jour 29 sur S2 grâce à une liaison hypothétique de 228,46 km. Le réseau de référence demeure déconnecté. Un résultat d’infaisabilité vaut pour le réseau et les paramètres considérés.
- **Choix et climat.** Les [87 vecteurs](../NIVEAU_B/doubles_temoins.csv) ont des parcours ex æquo. Pour 76 paires, les segments fins changent. Les 59 confrontations à SCIP restent limitées aux instances réduites. Sur [448 000 comparaisons recomptées](preuves/reproduction.json), parmi les demandes avec une option dans au moins une situation, la décision change dans 14,00 % des cas indépendants et 13,31 % par blocs. Au budget de 25 %, ces taux passent à 30,10 % et 39,77 %. Le modèle porte sur des menus fixes et un climat moderne. Les [désaccords hors zone](../NIVEAU_C/04_Stabilite.md) passent de 204 à 186 sur 2 640, avec dégradation de l’erreur absolue moyenne à l’ouest.
- **Ressources et documents.** Les [172 haltes intermédiaires](../NIVEAU_D/04_Decision_ressources.md) n’ont pas de disponibilité connue en eau et vivres. Aucune faisabilité logistique historique n’en est déduite. Les [analyses par réseau et par graine](../NIVEAU_B/07_Stabilite_Statistique.md) limitent la généralisation du taux de 11 échecs sur 72 annonces dans A/B/C. Les répétitions documentaires et les mois d’un même réseau ne valent pas observations indépendantes.

| Validation encore attendue | Condition de clôture |
|---|---|
| [C1, témoin documentaire](../NIVEAU_C/02_Temoin_externe.md) | Obtenir une grille motivée d’un lecteur indépendant à l’aveugle. Les lectures locales donnent 11,97 % et 16,16 % autour du seuil de 15 %. Le témoin demeure non concluant. Ne communiquer au lecteur que le lot aveugle. |
| [C4, réplication](../NIVEAU_C/05_Replication.md) | Recevoir d’un tiers les empreintes, commandes, résultats et justification de la contrainte. Aucun compte rendu tiers disponible. |
| D05 et I02 | Retrouver et confronter les originaux des quatre traductions si possible. Tester la lecture vocale avec un utilisateur avant toute affirmation d’accessibilité générale. |

Aucun document tiers n’a été supposé reçu. Aucun envoi n’a été effectué.

## 6. Organisation et publication

Point d’entrée unique dans le [README](../README.md). Ce bilan et le registre portent l’état actuel. Les [archives D](../NIVEAU_D/index_archives.html) classent 1 032 pièces en 29 collections au moment de D. Leurs empreintes restent datées. Aucun déplacement de source, aucune suppression ni nouvelle copie générale. Les preuves finales sont dans `preuves/`, les scripts dans `verification/` et les sauvegardes et caches de reconstruction dans `prive/`, exclu de Git et du contexte de construction Docker.

Le [contrôle final](preuves/verification.json) compare les 2 785 références d’entrée. **2 779 fichiers sont inchangés**. Les six autres sont le README, les trois guides techniques et les deux listes d’exclusion. Leurs anciennes versions sont sauvegardées. Aucun des 933 fichiers de données, 687 fichiers de résultats ou 21 fichiers d’expériences inventoriés n’a changé.

**Publication GitHub à différer.** Le [contrôle de diffusion](preuves/diffusion.json) porte sur les fichiers suivis, les ajouts ordinaires possibles et les objets accessibles par les références Git dans le périmètre. Aucune correspondance avec le mot de passe actif ni avec les formats de clés et jetons recherchés. Ce contrôle de motifs et de noms ne garantit pas l’absence de secrets dans un contenu encodé ou compressé.

- 252 fichiers bruts sont déjà suivis. Les exclusions ne les retirent pas de Git. Le contrôle détecte des chemins de poste dans 37 fichiers suivis. La copie privée du dump et l’extrait climatique du dashboard sont ignorés. Ne pas publier l’historique en bloc.
- Aucun fichier examiné susceptible d’être transmis par Git ni objet historique vérifié ne dépasse 50 Mio. Sept fichiers locaux ignorés dépassent 50 Mio, dont deux au-delà de 100 Mio. Les [règles GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) prévoient un avertissement au-delà de 50 Mio et un blocage au-delà de 100 Mio en Git ordinaire.
- Il n’y a pas de licence générale à la racine. Une décision du titulaire sur le code est nécessaire pour autoriser sa réutilisation sous licence ouverte. Voir les [indications de GitHub sur les licences](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). Dans le catalogue initial, 57 entrées sur 68 restent marquées « à vérifier ». Les [notices par source](../Data/metadata/licenses.md) complètent ce relevé.
- [WorldClim](https://worldclim.org/about.html) demande une permission préalable pour redistribuer ses données. Par prudence, conserver localement rasters, extraits, profils et dumps associés. Respecter l’attribution [Pleiades](https://pleiades.stoa.org/downloads), la licence ODbL des [données AWMC](https://github.com/AWMC/geodata) et les [conditions HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers). L’autorisation de redistribuer ORBIS, les traductions et les autres contenus tiers ne découle pas de l’accès local.

Toute diffusion future requiert une sélection contrôlée sans historique privé, un examen des droits par source et une nouvelle vérification de cette sélection. Aucun commit ni push n’a été effectué.

## 7. Appréciation académique

Le [barème initial](../AUDIT_INDEPENDANT/07_Evaluation_Academique.md) est appliqué aux preuves du projet actuel. Les points sont déjà pondérés. La note ne dépend ni du nombre de scripts de contrôle ni d’une validation humaine présumée.

| Critère | Poids | Points | Motif |
|---|---:|---:|---|
| Conformité aux consignes | 10 % | 1,85 / 2 | Démonstration terrestre et séparation des études effectives. Portée réaliste encore conditionnelle |
| Qualité scientifique | 10 % | 1,70 / 2 | Hypothèses et contre-exemples exposés, incertitudes prescrites |
| Données et EDA | 10 % | 1,60 / 2 | Préparation ORBIS contrôlée, disparités spatiales et filiation SIG incomplète |
| Théorie des graphes | 10 % | 1,75 / 2 | État temporel, coupures et ex æquo étudiés. Dépendance à la construction du voisinage |
| Modèles mathématiques | 15 % | 2,60 / 3 | Ressources, dualité et calendrier explicités. Pas de contrainte physique stricte de sept heures |
| Solveurs et optimisation multicritère | 15 % | 2,75 / 3 | Quatre cas critiques corrigés, fronts rétablis et témoins contrôlés. Oracle externe limité en taille |
| Neo4j et Cypher | 10 % | 1,95 / 2 | Concordance exhaustive, restauration et écriture contrôlée. Coût de lecture élevé sur S1 |
| Validation expérimentale | 10 % | 1,75 / 2 | Contre-calculs solides. Témoin ambigu, absence de réplication tierce et versions V2 manquantes |
| Dashboard et cartographie | 5 % | 0,90 / 1 | Parcours direct et provenance vérifiés. Correspondances textuelles et accessibilité incomplètes |
| Code, Docker et reproductibilité | 5 % | 0,85 / 1 | Déploiement local fonctionnel. Couverture hétérogène, archive seule insuffisante |
| **Total** | **100 %** | **17,70 / 20** | **Estimation indicative sur le périmètre scientifique et technique** |

La cohérence des heures renforce la traçabilité. Elle ne lève ni les limites de la durée nominale ni celles du témoin externe. Le projet peut être stabilisé dans cet état pour la démonstration locale. Les réserves restantes conditionnent les revendications scientifiques et une éventuelle diffusion.
