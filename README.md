# Aide à la navigation terrestre par la recherche opérationnelle

*Alexandre le Grand (334–323 av. J.-C.) : graphes de connaissances, climat et optimisation multicritère.*
Fedi Jouili — 2e année, groupe A — École Supérieure de la Statistique et de l'Analyse de l'Information (ESSAI),
Université de Carthage. Projet de recherche opérationnelle.

## Problématique

> **Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il
> d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin
> d'éclairer la prise de décision ?** (formulation de travail, sous réserve de validation par l'enseignant)

Deux volets strictement séparés.

| Volet | Contenu | Nature |
|---|---|---|
| Historique et documentaire | sources antiques vérifiées, ressources de l'armée, climat moderne déclaré, confrontation rétrospective, testabilité | descriptif et rétrospectif |
| Mathématique et informatique | 19 réseaux **abstraits** dans Neo4j, plus court chemin sous contraintes de ressources (programmation dynamique et PLNE), PL et dualité, grand M, multicritère, tableau de bord | expérimental |

Toutes les optimisations portent sur des réseaux abstraits. Aucun lieu réel n'est optimisé, aucun classement de
cible n'est produit et aucune recommandation opérationnelle n'est formulée.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt     # inclut OR-Tools 9.15 et pypdf (vérifié dans un environnement neuf)
copy .env.example .env                                     # définir NEO4J_PASSWORD (jamais versionné)
docker compose up -d                                       # Neo4j 5.26.35 puis le tableau de bord (image 1.1)
```

Ports publiés sur 127.0.0.1 seulement :
- tableau de bord : http://localhost:8501 ;
- Neo4j Browser : http://localhost:7474 ;
- Bolt : 7687.

### Démarrer et identifier le tableau de bord (soutenance)

```powershell
docker compose up -d                                        # Neo4j puis le tableau de bord, http://localhost:8501
docker port ro-alexandre-dashboard                          # doit afficher 8501/tcp -> 127.0.0.1:8501
```

Si le port 8501 est déjà occupé par un autre programme (par exemple un `streamlit run` lancé à la main et oublié),
Docker démarre le conteneur **sans publier son port** : `docker port` n'affiche alors rien et le navigateur montre
l'autre programme. Deux solutions, sans arrêter un processus tiers :

```powershell
$env:RO_DASHBOARD_PORT = 8502; docker compose up -d dashboard        # conteneur sur http://localhost:8502
# ou, sans Docker, une instance locale sur un port libre :
.venv\Scripts\python -m streamlit run dashboard\app.py --server.address 127.0.0.1 --server.port 8502
```

La barre latérale indique l'instance servie (« Instance : Docker… » ou « Instance : locale ») et la version
(`dashboard/VERSION`) : une ancienne instance se reconnaît à l'absence de ces lignes. Après une modification du code,
le serveur recharge les modules modifiés à l'affichage suivant (`dashboard/rechargement.py`, signalé dans la barre
latérale) ; redémarrer le conteneur (`docker restart ro-alexandre-dashboard`) reste possible.

## Reconstruire les données, le graphe et les résultats

```powershell
.venv\Scripts\python -m src.logistics.cases                  # climat (moyenne des maxima journaliers) et cas historiques
.venv\Scripts\python -c "from src.logistics import networks as n; n.ecrire_fichiers()"   # 19 réseaux expérimentaux (JSON + SHA-256)
.venv\Scripts\python tools\neo4j_backup.py                   # sauvegarde avant import
.venv\Scripts\python tools\neo4j_import.py                   # graphe historique + réseaux expérimentaux (MERGE, idempotent)
.venv\Scripts\python tools\neo4j_validate.py --reimport      # contrôles (comptes = fichiers, idempotence, séparation)
.venv\Scripts\python tools\run_v3_results.py                 # exemples manuels, bancs abstraits, confrontation rétrospective, figures
.venv\Scripts\python tools\run_final_experiments.py          # expérience A/B/C (protocole figé), mise à jour dynamique, banc complémentaire
.venv\Scripts\python tools\verif_complementaire.py           # reprise hors protocole des cas non conclus par la PLNE
.venv\Scripts\python tools\enrich_climate_geography.py --pause 65   # altitude, vent/humidité, ERA5, hydrographie (téléchargements journalisés)
.venv\Scripts\python tools\bematistes_detour.py              # facteur de détour implicite des distances des bématistes
.venv\Scripts\python tools\r5_double_codage.py               # accord du double codage aveugle de R5
.venv\Scripts\python tools\resistance_extension.py           # classement étendu à 16 épisodes (hors protocole, sorties séparées)
.venv\Scripts\python tools\run_notebooks.py 15               # notebook 15 en noyau neuf
.venv\Scripts\python tools\build_cartographie.py             # couches de la carte (GeoPandas) et instantané historique Neo4j
.venv\Scripts\python tools\export_carto_figures.py           # figures de cartographie (PNG 300 dpi, SVG, PDF)
.venv\Scripts\python tools\fetch_natural_earth_relief.py     # relief et toponymie Natural Earth (téléchargements journalisés)
.venv\Scripts\python tools\build_fond_carte.py               # fond de la carte : relief en Web Mercator, toponymes
.venv\Scripts\python tools\export_carte_poster.py            # carte en relief, relief et hydrographie, 19 réseaux (poster)
.venv\Scripts\python tools\build_final_report.py             # rapport final (LaTeX + PDF ; xelatex et biber requis)
.venv\Scripts\python tools\build_poster_package_definitive.py   # dossier documentaire du poster + archive
```

Les requêtes Cypher sont dans `src/graphs/queries.py` (Q01–Q35), exportées dans `neo4j/queries/queries.cypher`
pour Neo4j Browser.

## Vérifier

```powershell
.venv\Scripts\python -m pytest -q                           # suite complète (pytest.ini : tests et dashboard\tests ; les tests Neo4j sont ignorés si la base est arrêtée)
.venv\Scripts\python tools\neo4j_validate.py --persistence  # après un redémarrage de Neo4j
```

Après les corrections du 2026-12-17, la suite compte 300 tests. Le journal utilisé par le rapport et le poster,
`results/final/evidence/pytest_final.log`, contient depuis le 2026-12-18 cette suite de 300 tests (l'ancien, à 255 tests,
est archivé sous `pytest_final_cartographie_255.log`) ; les chiffres clés sont recalculés par
`src/evaluation/final_numbers.py` (`results/final/key_numbers_final.json`).

## Livrables

| Livrable | Fichier |
|---|---|
| Rapport final | `reports/final/rapport_final.pdf` (source : `rapport_final_template.tex`, chiffres injectés automatiquement) |
| Notebook de synthèse | `notebooks/15_Navigation_Optimization_and_Neo4j_Integration.ipynb` |
| Dossier documentaire du poster | `Poster_Package_Definitive/` et `Poster_Package_Definitive.zip` |
| Tableau de bord | `dashboard/` (18 pages, dont la cartographie, page 18 ; guide : `documentation/DASHBOARD_GUIDE.md`) |
| Cartographie | `src/maps/carto.py`, `dashboard/pages/p18_cartographie.py`, couches `Data/processed/cartographie/` (`tools/build_cartographie.py`), figures `results/final/figures/cartographie/` (`tools/export_carto_figures.py`) |
| Protocoles | `experiments/PROTOCOL_v2.md` (gelé), `PROTOCOL_v3_logistique_resistance.md`, `PROTOCOL_couplage_ABC.md` (empreintes SHA-256) |
| Journal et audits | `suivi/Audit/16_…`, `suivi/Final_Evaluation/` (audit indépendant et réévaluation) |

L'ancien rapport et l'ancien poster sont archivés et ne sont plus maintenus :
- rapport : `reports/archive_rapport_initial/` ;
- poster : `poster/`, qui contient le poster initial ; le poster définitif est composé à partir du dossier
  documentaire.

## Arborescence

```text
RO/
├── Data/raw/               données brutes (jamais modifiées ; SHA-256 dans Data/metadata/download_log.csv)
├── Data/processed/         tables intégrées, climat, cas historiques
├── Data/experimental/      réseaux expérimentaux abstraits (JSON, manifeste SHA-256)
├── src/graphs/             client Neo4j, import, requêtes Cypher
├── src/logistics/          modèle (RCSPP, PL, grand M, multicritère), réseaux, couplage, démonstrations
├── src/optimization/       modèles initiaux, testabilité, simplexe pédagogique
├── src/maps/               cartographie (données de la carte, géométrie, cadrage)
├── dashboard/              Streamlit (pages, services, tests, captures, Dockerfile)
├── notebooks/              01 à 15, exécutés
├── experiments/            protocoles et leurs empreintes
├── results/                résultats (v2/ gelés, v3/, final/)
├── reports/final/          rapport final
├── Poster_Package_Definitive/   dossier documentaire du poster
├── poster/                 poster initial (LaTeX, archivé)
├── documentation/          guides (tableau de bord, Neo4j et Docker, explications)
├── references/             bibliographie (BibTeX)
├── neo4j/                  requêtes Cypher, schéma, validation (données et sauvegardes non versionnées)
├── suivi/                  suivi du projet : plan, état, audits, évaluations et révisions, avec leurs preuves
├── tests/                  tests scientifiques, couplage, documents
└── tools/                  scripts de construction et de validation

Non versionnés (voir `.gitignore`) : `.env`, `.venv/`, `archive/` (anciens livrables), données Neo4j, sauvegardes,
et quatre fichiers bruts de plus de 25 Mo, retéléchargeables (empreintes dans `Data/metadata/download_log.csv`).
```

## Environnement testé

- Windows 11, Python 3.14.2 (versions figées dans `requirements.txt`).
- OR-Tools 9.15, Streamlit 1.68.0, Neo4j 5.26.35 Community.
- Docker Desktop, TinyTeX (XeLaTeX, Biber).
