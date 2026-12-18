# Guide du dashboard

> Tableau de bord Streamlit du projet de recherche opérationnelle « Aide à la navigation terrestre par la recherche
> opérationnelle » (adaptation terrestre autorisée du sujet de navigation maritime). Il répond à la problématique du
> couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle : réseaux lus dans Neo4j par
> Cypher, résolus en direct (étiquetage, PLNE, PL, grand M), scénarios comparés. Il lit aussi les résultats définitifs
> des expériences (protocoles gelés), qu'il ne relance pas.

## 1. Lancer le dashboard

### Avec Docker (recommandé pour une démonstration)

```powershell
copy .env.example .env      # une seule fois ; définir NEO4J_PASSWORD
docker compose up -d        # Neo4j, puis le dashboard une fois Neo4j sain
```

Le dashboard est alors servi sur **http://localhost:8501**. L'image `ro-alexandre-dashboard:1.0` ne contient que
Python 3.14.2 et les bibliothèques épinglées (`dashboard/requirements.txt`). Le projet est monté en lecture seule
sur `/app` : le dashboard lit exactement les fichiers vérifiés du dépôt et ne peut pas les modifier. Le conteneur
tourne sous un utilisateur non-root, avec 1 Gio de mémoire au plus ; son port n'est publié que sur 127.0.0.1.

Après une modification du code du dashboard : `docker compose restart dashboard`. Après une modification de
`dashboard/requirements.txt` : `docker compose build dashboard`, puis `docker compose up -d dashboard`.

### En local

```powershell
.venv\Scripts\python -m pip install -r requirements.txt     # une seule fois
docker compose up -d neo4j                                   # facultatif : sans base, le dashboard reste utilisable
.venv\Scripts\python -m streamlit run dashboard\app.py       # depuis la racine du projet
```

Le port 8501 ne peut servir qu'une instance à la fois. S'il est occupé (par exemple par un `streamlit run` oublié),
le conteneur démarre sans publier son port : lancer `$env:RO_DASHBOARD_PORT=8502; docker compose up -d dashboard`,
ou une instance locale sur un autre port. La barre latérale affiche l'instance servie et la version (`dashboard/VERSION`).

## 2. Ce que montre chaque page

La navigation (révision du 2026-12-17, après l'évaluation académique) suit le sujet du professeur ; toutes les pages
restent visibles dans le menu. Chaque page affiche un badge de **nature** : données historiques, expérience sur
instances synthétiques, démonstration mathématique (graphe fictif), résultat confirmatoire (protocole gelé).

| Groupe | Page | Contenu |
|---|---|---|
| Présentation | Accueil et problématique | problématique du couplage ; problème, objectif, adaptation terrestre ; chaîne Neo4j → Cypher → Python → solveurs → tableau de bord → décision ; modèles M1, M2, M3 ; résultats essentiels (A/B/C, NET-DYN, banc) ; parcours recommandé |
| | Fiche du système de déplacement | effectifs, besoins et autonomie de l'armée, d'après les sources (ordres de grandeur du véhicule abstrait) |
| Navigation et environnement | Cartographie et trajectoires | onglets : carte historique pleine largeur (clic → fiche d'un épisode, d'une étape, d'un tronçon ou d'un point climatique) ; réseau expérimental (solutions, front, contraintes activables par réseau, contrôle PLNE sur demande) ; deux scénarios ; avant/après Neo4j ; requêtes et provenance |
| | Climat, étapes et ressources | carte des étapes, alertes chaleur et neige par arc et par mois, sources, contrôles des données |
| Recherche opérationnelle | Modèles mathématiques (M1, M2, M3) | formulations (ensembles, paramètres, variables, objectif, contraintes), méthodes, résultats recalculés, interprétation, limites ; modèle complémentaire P/D/C |
| | Aide à la décision et scénarios | réseau lu dans Neo4j, deux scénarios, statut de la solution, rejeu sous les vraies contraintes, synthèse pour la décision, contrôle PLNE sur demande, compromis admissibles, sensibilité au mois, ravitaillement (M2, M3) quand il s'applique |
| | Optimisation multicritère (laboratoire) | Pareto, solutions supportées, règles de décision, région des poids (graphes abstraits) |
| | Sensibilité et incertitude | Proposition 1 (efficacité possible et nécessaire) |
| Graphe de connaissances | Neo4j et Cypher | correspondance Ship/Port/Route/Leg/WeatherZone/Regulation avec les étiquettes réelles ; 5 relations ; schémas ; sous-graphe interactif ; de la requête aux paramètres du modèle ; provenance historique ; requêtes Q01–Q35 |
| | Couplage et mise à jour dynamique | expérience A/B/C, modification en direct de NET-DYN (mode Exploration), exemples manuels, banc d'essai |
| Validation et conclusions | Résultats expérimentaux (E1) | méthodes exactes contre heuristiques |
| | Données et qualité | inventaire des sources et contrôles |
| | Conclusions | réponse à la problématique, résultats, valeur ajoutée de Neo4j, limites ; contribution complémentaire (testabilité) |
| Études complémentaires | Optimisation inverse (E2), Testabilité historique, Contexte historique, Atlas, Analyse documentaire des épisodes | question complémentaire : l'optimalité de l'itinéraire historique est-elle testable ? |

Statuts de résolution (taxonomie unique, `src/logistics/statuts.py`) : solution optimale ; solution faisable sans
preuve d'optimalité ; infaisabilité démontrée ; limite de temps atteinte ; calcul interrompu ; erreur de résolution ;
résultat indéterminé. Une limite de temps n'est jamais présentée comme une infaisabilité. La PLNE n'est lancée que sur
demande (bouton), avec une limite interactive de 30 s (protocole expérimental : 120 s, résultats gelés).

### Modes Présentation et Exploration

Le sélecteur de la barre latérale choisit le mode :

- **Présentation** : l'essentiel, pour la soutenance ;
- **Exploration** : filtres, tableaux détaillés, schémas de contrôle et explorations descriptives (par exemple les
  taux E1 filtrés par ρ et β, signalés comme descriptifs et non testés).

## 3. Le laboratoire d'optimisation

Les graphes du laboratoire sont **abstraits et fictifs** : le graphe jouet du notebook 05 (5 sommets) et trois
graphes générés avec une graine fixe (8 à 10 sommets). Tous les chemins sont énumérés : au-delà de 600, une
instance est refusée. Les calculs sont donc exacts, rapides et reproductibles. Les définitions sont celles de
`src/optimization/testability.py`.

- **Préférences** : trois curseurs (poids de P, D et C), normalisés pour que leur somme vaille 1.
- **Règle de décision** : somme pondérée (O-WS) ou budgets (O-EPS : max P sous D ≤ b_D et C ≤ b_C).
- **Graphe** : le chemin choisi est tracé en couleur ; le survol d'un sommet affiche P et D.
- **Front de Pareto** : chaque point est un chemin, avec trois symboles : dominé, efficace supporté, efficace non
  supporté.
- **Région des pondérations compatibles** : pour un chemin efficace observé, la région W(p) du triangle des
  poids qui le rend optimal, avec son aire.

Résultats de référence sur le graphe jouet, vérifiés par les tests :

| Réglage | Chemin choisi | Remarque |
|---|---|---|
| poids (0 ; 0 ; 1) | 0-1-2-3-4 (C = 7) | coût seul : plus court chemin |
| budgets, b_D = 6 | 0-2-3-4 (P = 10, D = 6, C = 8) | efficace mais **non supporté** : aucune somme pondérée ne le choisit |
| aires des régions | 0-1-2-3-4 : 73,2 % ; 0-2-4 : 21,3 % ; 0-1-2-4 : 5,5 % ; 0-2-3-4 : 0 % | les régions pavent le triangle |

## 4. D'où viennent les chiffres

Aucun chiffre n'est saisi à la main dans les pages. Tous sont lus dans les fichiers définitifs, listés dans
`dashboard/services/data.py` (`FILES`) et visibles en mode Exploration sur la page « Données et qualité ».

| Domaine | Fichiers |
|---|---|
| E1 | `results/v2/e1/e1_raw.jsonl`, `results/v2/e1/analysis/*` |
| E2 | `results/v2/e2/analysis/*`, dont les résultats corrigés A7 (`results/v2/e2/correction_A7/`) |
| Histoire | `Data/processed/*`, `Data/metadata/verified_*` |
| Neo4j | base en service ; à défaut, `neo4j/validation/*.json` (export daté) |
| Bibliographie | `references/references.bib` |
| Cartes | `Data/processed/territories.geojson`, `region_labels.csv`, `territories_summary.json` (construits par `src/preprocessing/territories.py` depuis les couches AWMC de `Data/raw/awmc/`, téléchargées par `tools/fetch_awmc_territories.py`) |

Les archives v1 (`results/archive_v1/`) et les résultats d'avant la correction A7 ne sont jamais lus. Un fichier
absent produit un avertissement explicite « … : indisponible », jamais un zéro silencieux. Les verdicts
(« confirmée », « retenue ») sont calculés à partir des valeurs p de Holm et du sens de l'effet : ils ne sont
pas écrits à la main.

### Neo4j absent

Le dashboard vérifie réellement la connexion (`verify_connectivity`). En cas d'échec :

- il affiche une erreur explicite ;
- il désactive l'explorateur ;
- il montre les résultats de la dernière validation avec leur date et la mention « base indisponible » ;
- il réessaie toutes les 20 secondes.

Il ne simule jamais une connexion réussie.

## 5. Structure du code

```
dashboard/
├── app.py                 navigation (st.navigation, 4 sections), barre latérale, mode, état de Neo4j
├── pages/p01…p11_*.py     une page par sujet
├── components/
│   ├── theme.py           palette (#142C3D, #B39457, #F5F0E6, #346B5B, #973E35), CSS, gabarit Plotly « ro »
│   ├── layout.py          en-tête, badges de nature, encadrés Lecture / Limites, format français des nombres
│   └── charts.py          réseau, triangle des poids, diagramme en forêt, barres avec IC
├── services/
│   ├── data.py            chargement centralisé, vérifié et mis en cache des fichiers définitifs
│   ├── graph.py           accès à Neo4j (connexion réelle, repli explicite sur l'export)
│   └── lab.py             calculs exacts et bornés du laboratoire (graphes abstraits)
├── tests/test_dashboard.py   43 tests AppTest et unitaires
├── screenshots/           captures des 12 pages (deux modes) et du déploiement Docker
├── Dockerfile, requirements.txt, .dockerignore
└── README.md
.streamlit/config.toml     thème, mode headless, aucune statistique d'usage, adresse affichée fixée
```

Les calculs lourds sont mis en cache : `st.cache_data` pour les fichiers et les analyses, `st.cache_resource` pour
le pilote Neo4j. Streamlit relit chaque page à chaque exécution, mais garde en mémoire les modules importés
(`components/`, `services/`). Après une modification de ces modules, il faut donc redémarrer le serveur.

## 6. Vérifier le dashboard

```powershell
.venv\Scripts\python -m pytest dashboard\tests -q            # 43 tests : 12 pages × 2 modes, cartes, Neo4j absent, laboratoire, données
.venv\Scripts\python tools\verify_dashboard_numbers.py       # 44 chiffres recalculés indépendamment et retrouvés dans les pages
.venv\Scripts\python tools\dashboard_screenshots.py          # captures des 12 pages (Edge ou Chrome sans fenêtre)
.venv\Scripts\python tools\dashboard_screenshots.py --mode Exploration
```

`tools/dashboard_screenshots.py` attend la fin réelle du rendu : script Streamlit terminé, graphiques Plotly
dessinés, hauteur stable. Une page qui affiche une exception est signalée « ERREUR AFFICHÉE ». Résultats du
2026-12-12 : `Audit/14_Dashboard_Validation.md`.

## 7. Règles respectées

- Aucun lieu réel n'est classé, aucun itinéraire alternatif n'est construit, aucune valeur ou difficulté n'est
  attribuée à une ville réelle. Les démonstrations utilisent des graphes abstraits.
- La carte ne relie pas les événements : une succession dans le récit n'est pas une route attestée.
- Un rapport de vraisemblance est présenté comme tel, jamais comme une probabilité a posteriori.
- Aucun mot de passe dans le code, l'image ou les journaux ; aucun appel réseau sortant au démarrage
  (`browser.serverAddress` fixé, statistiques d'usage désactivées).

> **Mise à jour du 2026-12-13 (révision de la matrice de testabilité).** La page *Testabilité historique* présente désormais la matrice v2 (`Data/processed/availability_matrix_v2.csv`), avec filtres, couvertures et preuves. La base Neo4j contient en plus les décisions documentées, les divisions de l'armée, les traditions, les composantes des conditions et leurs lacunes. Nouvelles requêtes : Q17 à Q23. Détails : `Audit/15_Revision_Matrice_Testabilite.md`.


## 8. Pages de la version 3 (2026-12-16)

Section « Armée, climat et logistique (v3) » de la navigation :

| Page | Contenu | Nature | Neo4j |
|---|---|---|---|
| Fiche historique de l'armée (`/armee`) | effectifs et renforts par source ; besoins journaliers et provenance ; ration contre besoin énergétique ; autonomies et pénuries | historique, descriptif | non (exports vérifiés) |
| Analyse documentaire des épisodes (`/episodes`) | rangs probables SMAA-2, ordre partiel, D en intervalle, provenance par épisode | historique, descriptif | Q27 (repli explicite sur l'export si la base est indisponible) |
| Logistique et climat (`/logistique`) | étapes (carte **sans trait**), contraintes par arc et par mois, météo rapportée, durées rapportées contre calcul distance / vitesse | historique ; climat moderne déclaré | non |
| Démonstrations sur réseaux abstraits (`/demonstrations`) | RCSPP en direct (étiquetage et PLNE), fenêtre saisonnière, PL / dual / grand M, Pareto et Proposition 1, bancs d'essai, sensibilité | démonstration (aucun lieu réel, **aucune carte**) | non |

- Image Docker `ro-alexandre-dashboard:1.1` : ajout d'`ortools==9.15.6755` pour les calculs en direct de la page des
  démonstrations.
- Tests : `test_les_seize_pages_existent`, `test_v3_quatre_pages_dans_la_navigation`,
  `test_demonstrations_sans_carte_reelle_et_resultats_concordants`, `test_v3_resultats_abstraits_et_retrospectifs`.
  `test_cartes_sans_trait_entre_les_lieux` couvre aussi p15.
- Captures : `python tools/dashboard_screenshots.py --pages armee,episodes,logistique,demonstrations`.

## 9. Aide à la décision et validation du couplage (finalisation du 2026-12-16)

La section de navigation « Navigation terrestre : données et décision » regroupe :
- la **fiche historique de l'armée** ;
- **Logistique et climat** ;
- **l'aide à la décision** ;
- **la valeur ajoutée du couplage** ;
- **l'analyse documentaire des épisodes**.

**Aide à la décision (`/decision`).**
1. Connexion à Neo4j, puis liste des réseaux expérimentaux (requête Q31).
2. Extraction du réseau choisi par 5 requêtes Cypher, affichées dans un volet dépliable, avec les données extraites.
3. Fiche du véhicule (vitesse, autonomies) et contraintes SUBJECT_TO par arc et par mois.
4. **Deux scénarios côte à côte**. Chacun règle :
   - le mois de départ ;
   - la méthode (étiquetage ou PLNE SCIP) ;
   - l'information transmise (complète, ou incomplète sans contraintes saisonnières) ;
   - la neige, le budget de jours sans eau et l'attente.
5. Tableau comparatif (faisabilité, arrivée, jours sans eau, attente, itinéraire, ressources), puis explication des
   différences : fermetures, attente saisonnière, plan incomplet rejoué sous les vraies contraintes, infaisabilité
   diagnostiquée.
6. Graphe abstrait avec les deux itinéraires, sans carte réelle.
7. Compromis multicritères (efficaces et supportés), front exact, sensibilité au mois de départ, dépôts (PL et dual)
   pour une chaîne infaisable.
8. Enregistrement de l'itinéraire comme NetRoute.
9. Tableau des **étapes réellement exécutées**, avec leur durée.

Sans Neo4j, la page affiche une erreur. Le mode fichiers ne s'active que sur demande explicite et porte la mention
« ne démontre pas le couplage ».

**Valeur ajoutée du couplage (`/couplage`).** Cette page présente :
- l'expérience A/B/C (protocole figé) ;
- la mise à jour dynamique : en mode Exploration, deux boutons ajoutent puis retirent la fermeture sur le réseau
  isolé NET-DYN ;
- les exemples calculés à la main ;
- le banc d'essai complémentaire.

**Tests.**
- `test_aide_a_la_decision_lit_neo4j_et_compare_deux_scenarios` ;
- `test_modification_dans_neo4j_visible_dans_le_tableau_de_bord` : une fermeture ajoutée dans Neo4j change
  l'itinéraire affiché, puis la restauration rend l'itinéraire initial ;
- `test_aide_a_la_decision_sans_neo4j_le_dit`.

## 10. Cartographie et comparaison des trajectoires (page 18, 2026-12-17)

**Rôle.** Montrer côte à côte, sans les mélanger :
- les déplacements documentés d'Alexandre (carte historique, descriptive) ;
- les trajectoires calculées par les solveurs (réseaux expérimentaux abstraits).

**Chaîne exécutée.** Neo4j → Cypher → Python → solveurs → visualisation.
- Espace historique : 5 requêtes (`src/maps/carto.py`, `Q_HIST`), qui ne touchent aucune étiquette `Net*`.
- Espace expérimental : les 5 requêtes des réseaux (`networks.Q`).
- Les requêtes, leur durée et la provenance s'affichent dans la section repliable en bas de page.

**Carte historique (à gauche).**
- Contenu : épisodes datés (Pleiades), 5 itinéraires décrits et leurs 14 tronçons, succession chronologique.
- Segments : droites **schématiques** en tirets, jamais un tracé reconstitué. Les segments touchant un lieu non
  localisé (Rocher sogdien) ne sont pas tracés.
- Couches : étendue de l'empire, hydrographie (Natural Earth, AWMC), climat moderne du mois (NASA POWER, écart
  ERA5 au survol), alertes de chaleur, altitude, relief (OpenTopoMap), incertitudes de localisation, sources.
- Filtres : période, type d'épisode, itinéraire, région (étiquette AWMC la plus proche).
- Curseur chronologique.
- Fiche : par clic sur un épisode, ou par la liste.

**Réseau expérimental (à droite).**
- Réglages : réseau, méthode (étiquetage ou PLNE), mois, neige, budget ε, attente, information transmise,
  contraintes actives. Une contrainte désactivée est retirée en mémoire ; rien n'est écrit dans Neo4j.
- Tracés : durée minimale (rouge), déficit minimal (vert), point choisi du front (orange), arcs fermés (rouge foncé).
- Compléments : tableau des critères du modèle, front exact et contrôles de cohérence.
- Comparaison de deux scénarios.
- Avant / après une modification dans Neo4j (NET-DYN). Les boutons d'écriture n'apparaissent qu'en mode Exploration.

**Fonds de carte.** Le fond « hors ligne » utilise les couches locales préparées par `tools/build_cartographie.py`
(Natural Earth, domaine public ; AWMC, ODbL) et ne demande aucune connexion. Les fonds Carto Positron et OpenTopoMap
(relief) sont gratuits, sans clé, mais demandent Internet.

**Paramètres d'URL** (captures reproductibles) : `reseau`, `mois`, `mois2`, `info2`, `couches`, `fond`,
`mois_climat`, `annee`, `pareto`, `selection`, `etiquettes`. Exemple :
`/cartographie?reseau=NET-DYN&mois=1`.

**Bibliothèques.** Plotly (carte MapLibre et graphes), déjà présent dans l'image.
- GeoPandas et shapely servent seulement à la préparation hors du conteneur.
- Folium, streamlit-folium et PyDeck n'ont pas été retenus : ils demanderaient de nouvelles dépendances ou une
  reconstruction de l'image, pour un gain nul.
