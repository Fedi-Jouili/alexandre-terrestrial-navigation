# Bilan de soutenance et évaluation critique

Fedi Jouili · 2e année, groupe A · ESSAI, Université de Carthage

## 1. Résumé

L’étude relie les contraintes d’un graphe de connaissances à une décision de transport civil dans l’espace historique d’Alexandre. Le chemin de la donnée au choix est vérifiable par les [requêtes](../src/graphs/civil.py), le [notebook 17](../notebooks/17_Optimisation_geographique_civile.ipynb), les [comparaisons](../results/geo/confirmatoire/comparaison.csv) et le [contrôle après redémarrage](../neo4j/validation/civil_persistance.json).

## 2. Reprise et priorités

| Domaine | État constaté au départ | État vérifié après reprise |
|---|---|---|
| Socle | 19 réseaux, M1–M3, E1, E2, A/B/C et couplage abstrait en place | Résultats conservés, signatures et fichiers de référence comparés |
| Géographie | Collecte plus avancée que le compte rendu. Pilote et essai présents. Chaîne de préparation désynchronisée | Données harmonisées, gel explicite, quatre scénarios exécutés |
| Base | Démarrage requis, 10 974 nœuds et 38 299 relations une fois le service rétabli | Import civil idempotent, 88 663 nœuds, 270 628 relations |
| Carte | Contexte et parcours abstraits, aucune résolution civile en direct | Calcul comparatif, géométries du solveur et statut des liaisons |
| Livrables | Chiffres périmés et guides de phases différentes | Rapport final, affiche, graphiques et carnet d’optimisation synchronisés |

Priorités suivies dans l’ordre, préserver les résultats et la base, qualifier les données et les hypothèses, geler le modèle, calculer et contrôler, intégrer la base et l’affichage, reconstruire les livrables, vérifier une installation propre puis préparer une sélection pour diffusion. Aucun nouveau jeu de données n’a été téléchargé pendant la finalisation.

## 3. Corrections et réserves scientifiques

L’[inventaire](../results/final/evidence/controle_ro.json) compte **561 fichiers et 965 341 305 octets**. Les 558 fichiers disposant d’une empreinte au journal sont conformes. Aucun doublon binaire ni fichier du journal manquant. Les quatre dalles supplémentaires expliquent l’écart avec la collecte annoncée. Le catalogue du lot recense 21 candidats, dont 12 intégrations, directes, indirectes ou comparatives. Ce nombre ne correspond pas à douze entrées du solveur.

| Fichier hors journal | Usage identifié | Limite |
|---|---|---|
| `Data/raw/logistics/climate/points.csv` | Liste de points préparée pour la collecte climatique | Empreinte locale, fichier produit dans le projet |
| `Data/raw/other_sources/search_results_documentary.csv` | Liste de recherche documentaire | Aucune entrée directe du solveur civil |
| `Data/raw/pleiades_gis_data.zip` | Tables SIG lues pour la disponibilité historique | Conteneur lisible, origine d’acquisition indépendante non établie |

Les empreintes locales ne remplacent pas une vérification auprès de l’éditeur. Les types de lieux sont comparés par jeton entier. Sur 15 722 lieux de l’emprise, 6 551 recoupent la période et 3 252 sont sélectionnés pour la table d’import. Douze observations antiques sont contrôlées, ainsi que dix énoncés des notices métrologiques locales. Les distances d’Hérodote et les conversions alternatives restent distinctes. La largeur de la Perse rapportée par Strabon est un indice géographique faible.

Les contrôles de relief portent sur seize dalles. Les racines des erreurs quadratiques moyennes s’étendent de 2,48 à 8,23 m à l’ouest, de 1,66 à 13,97 m au centre et de 1,01 à 12,11 m à l’est. Sur une dalle centrale, le 90e centile du lissage des maxima atteint 461 m. La sensibilité à ±400 m laisse subsister un risque. Les normales POWER et WorldClim couvrent des périodes différentes. Pour la neige, 8,3 % des valeurs manquent. Une maille complète proche est utilisée. Les fractions sèches sont normalisées sur les portions valides. Les traversées fluviales pénalisent la durée sans fournir d’eau.

Le pilote a révélé l’ordre de grandeur de S1 avant le gel. Aucune longueur de validation ne règle les paramètres. Le texte initial du protocole civil est conservé avec un addendum explicite et le [manifeste](../experiments/PROTOCOL_geo_SHA256.txt). Dans le gel historique, la copie de travail de l’audit 10, le lanceur E2, le module de testabilité, son test et les dépendances diffèrent des premières empreintes. Les quatre fichiers hors dépendances sont inchangés par rapport au dépôt repris. Les changements de dépendances sont [documentés](requirements_evolution.md). Les protocoles principaux, l’archive de référence, les sections contrôlées et les tableaux E1, E2, A/B/C ont été préservés.

## 4. Corrections techniques

La préparation des tables et des requêtes a été rétablie. Les coûts de franchissement et les transitions de mois ont été revus. L’élagage utilise des bornes admissibles et conserve un réseau utilisable lors d’un changement des paramètres de neige. La comparaison vérifie le premier point du front par Dijkstra. Les contrôles SCIP utilisent des témoins rejoués, un programme binaire de flux et des bornes d’exposition. Un statut optimal exige une preuve. Un témoin sans preuve indique la faisabilité seule. Un arrêt sur limite reste non conclu en l’absence de preuve.

L’interface contrôle l’existence et la version des tables avant lecture du cache. Elle identifie le calcul sauvegardé et le calcul direct. Le scénario et les paramètres du dernier calcul restent visibles. Les messages de perte de base ne sont pas assimilés à une résolution réussie.

## 5. Résultats

| Trajet en juillet | Durée minimale | Exposition | Distance | Points | H1 à H5 |
|---|---:|---:|---:|---:|---|
| S1 Sardes → Suse | 98 j | 98 j | 2 339,5 km | 42 | Oui, non, oui, oui, oui |
| S2 Suse → Persépolis | Infaisable | — | — | 0 | H1 non conclue, suite suspendue |
| S3 Éphèse → Sardes | 5 j | 5 j | 112,2 km | 1 | Oui, non, oui, non, non |
| X1 Hécatompylos ? → Alexandrie d’Arie | 49 j | 49 j | 1 034,3 km | 9 | Exploratoire, 100 % hypothétique |

Sur 256 cas, 188 sont faisables et 68 infaisables. S2 est déconnecté dans 64 cas. X1 échoue dans quatre cas lorsque le facteur hors route vaut 0,6. Le graphe fin S2 possède quatre composantes de 93, 55, 1 et 1 lieux. Un plafond de 50 jours secs sur S1 en juillet donne 153 jours dont 22 d’attente, pour 46,93 jours exposés. La sensibilité de S1 s’étend de 82 à 126 jours pour les arrivées minimales. Les 50 chemins du test de juillet sur S1 ont un rapport constant, même avec un front de 42 points dans le modèle temporel. Le critère H2 échoue. H3 concerne une intersection d’intervalles, avec une première arrivée de base hors intervalle principal en juillet sur S1 comme sur S3.

Les comparaisons antérieures restent lisibles séparément. Sur A/B/C, 11 des 72 plans annoncés par A échouent au rejeu. B et C concordent sur les 76 cas. La PLNE initiale conclut à 50 optima et 8 infaisabilités, avec 18 limites de temps. Les vérifications complémentaires restent hors protocole.

## 6. Tests

La première exécution disponible lors de la reprise donne 373 réussites, 8 échecs et 12 tests ignorés. L’écart avec les chiffres transmis provient notamment de la suite réellement présente. Un échec portait sur les chiffres des livrables. Trois concernaient les contrôles de la page de décision lors de l’absence de base, deux la page cartographique dans les deux modes, un l’ordre des contraintes après un changement de réseau et un l’avertissement sur fichier manquant. Ce dernier a également été observé avec la base en ligne. Les tests ignorés exigeaient Neo4j, répartis entre cartographie (2), couplage (5), corrections du dashboard (1) et autres pages (4).

Les assertions existantes sont conservées. Les nouveaux contrôles portent sur les résultats gelés, les statuts, la coupure de S2, les preuves de persistance, la provenance Cypher, le comportement sous plafond, les données absentes, les cartes et les livrables. Les [tests de la copie de travail](../results/final/evidence/pytest_final.log) comptent 404 réussites. Le [passage en environnement propre](../results/final/evidence/pytest_environnement_propre.log) donne aussi 404 réussites, aucun échec et aucun test ignoré. Les trois avertissements de dépréciation proviennent des types SWIG du solveur. Les 17 carnets présentent des sorties exécutées sans erreur. Les carnets 10, 16 et 17 ont été exécutés à nouveau. Un dépassement de délai sous pression mémoire sur le carnet 16 a été résolu par un passage en série.

## 7. Neo4j et Docker

La restauration isolée du dump antérieur à l’import est vérifiée. Le volume nommé persiste. Les deux services sont limités à l’interface locale. Le nombre de contraintes d’unicité est passé de 30 à 41. Les 17 contrôles de base, le double import puis le rejeu après redémarrage confirment la stabilité des inventaires. Les 16 résolutions retrouvent les mêmes fronts et coordonnées. Les GeoParameters portent les hypothèses, les 76 257 GeoSegment décrivent les géométries disponibles et les 87 GeoSolution conservent les points des fronts de base.

## 8. Tableau de bord

Le [contrôle Edge](../dashboard/screenshots/captures.json) couvre les 18 pages en mode Présentation, avec 60 graphiques rendus sur 60, aucune exception et aucune alerte d’erreur. Le calcul S3 a été exercé dans le navigateur à 1 600 et 420 pixels de large. La largeur réduite est une émulation dans Edge. Les tests Streamlit couvrent aussi le mode Exploration. Le temps de réponse de S1 dépend du volume d’étapes et de la mémoire libre.

## 9. Livrables de référence

- [Rapport](../reports/final/rapport_final.pdf) et [source](../reports/final/rapport_final.tex), 32 pages avec références et reproduction.
- [Affiche A1 paysage](../poster/poster.pdf), [dossier documentaire](../Poster_Package_Definitive/POSTER_MASTER_BRIEF.md) et son archive contrôlée.
- [Figures](../results/final/figures), [chiffres documentés](../results/final/key_numbers_final.json), [notebook d’optimisation](../notebooks/17_Optimisation_geographique_civile.ipynb).
- [Trame orale](../documentation/ORAL_PRESENTATION.md), [parcours de six minutes](../documentation/DASHBOARD_PRESENTATION_GUIDE.md), [questions et réponses du jury](../documentation/QUESTIONS_AND_ANSWERS.md).

## 10. Organisation

Les entrées locales sont sous `Data`, les sources sous `src`, les exécutions sous `tools` et `experiments`. Le graphe, la présentation et les preuves disposent de répertoires séparés `neo4j`, `dashboard`, `results`, `reports` et `poster`. Les anciennes copies de travail et PDF sont préservés dans `archive/avant_finalisation` et les archives antérieures. Les générateurs restent les sources des documents. Les dossiers de preuve des anciennes expériences sont conservés pour leurs références.

## 11. Évaluation indicative

Évaluation sur pièces, sans note officielle. La présentation orale est appréciée sur les supports et le parcours préparé, sans observation d’une prestation. Le barème ci-dessous est proposé pour cette évaluation.

| Critère | Note | Maximum | Appréciation |
|---|---:|---:|---|
| Conformité | 1,90 | 2 | Chaîne complète et adaptation terrestre |
| Qualité scientifique | 1,60 | 2 | Gel, limites et résultats négatifs conservés, pilote déjà connu |
| Données | 1,10 | 1,5 | Bonne traçabilité globale, desserte orientale faible |
| Théorie des graphes | 1,30 | 1,5 | Composantes, temps, dominance, réseau discret |
| Neo4j et Cypher | 1,45 | 1,5 | Contraintes et segments relus, persistance démontrée |
| Programmation mathématique | 1,80 | 2 | Formulations et vérifications indépendantes sur instances réduites |
| Multicritère | 1,30 | 1,5 | Arbitrages observés et critère de non-redondance discuté |
| Validation | 1,75 | 2 | Contrôles nombreux, référence historique partielle |
| Cartographie | 1,25 | 1,5 | Provenance et couches séparées, terrain lissé |
| Tableau de bord | 1,30 | 1,5 | Démonstration directe, coût du grand réseau |
| Reproductibilité | 0,80 | 1 | Installation contrôlée, entrées de recherche locales |
| Rapport | 0,90 | 1 | Formulation et chaîne de preuve |
| Poster | 0,45 | 0,5 | Cartes et arbitrage lisibles |
| Oral | 0,40 | 0,5 | Déroulé préparé, prestation non évaluée |
| **Total** | **17,30** | **20** | |

## 12. Limites

Aucun blocage identifié pour une démonstration locale avec la copie complète. La portée historique est limitée par le climat moderne, la précision des lieux et du relief, la proportion de raccordements hypothétiques, les ressources inconnues et l’attente gratuite. Le calcul ne permet aucune recommandation militaire. Pour un futur test indépendant, chiffrer le coût du séjour et valider sur de nouvelles liaisons avant de modifier la définition du réseau.

## 13. Lancement

Depuis la racine RO, lancer `docker compose up -d` et vérifier `docker compose ps`. Ouvrir [Cartographie](http://127.0.0.1:8501/cartographie), onglet Transport civil. Les [instructions de reproduction](../documentation/REPRODUCTIBILITE.md) détaillent l’import, les tests, les documents et l’environnement propre.

## 14. Diffusion

Le dépôt existant contient déjà des jeux de données suivis. Les règles d’exclusion ne retirent pas les fichiers de l’historique. La sélection locale `archive/diffusion/RO_sources.zip` privilégie le code, les guides et les générateurs, avec un manifeste contrôlé. Elle n’est pas autonome pour la reproduction sans les données de recherche. Les [conditions de redistribution](../Data/metadata/licenses.md), l’origine de la copie SIG et la licence du code restent à examiner avant une diffusion plus large. Aucun secret actif n’a été détecté dans la sélection. Aucun commit, envoi ou publication.
