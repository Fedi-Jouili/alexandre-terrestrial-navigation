# Aide à la navigation terrestre par la recherche opérationnelle

*Alexandre le Grand (334–323 av. J.-C.) : graphe de connaissances Neo4j, climat et optimisation sous contraintes.*

**Auteur** : Fedi Jouili — 2ᵉ année, groupe A — École Supérieure de la Statistique et de l'Analyse de l'Information
(ESSAI), Université de Carthage. Projet du cours de recherche opérationnelle.

## 1. Problématique

> **Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il
> d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin
> d'éclairer la prise de décision ?**

## 2. Objectifs

- Représenter dans Neo4j le système qui se déplace, les étapes, les itinéraires, les segments, les zones climatiques
  et les contraintes (fermetures saisonnières, neige, autonomie en eau et en vivres).
- Extraire ces données par Cypher et les transmettre à des solveurs : itinéraire de durée minimale, compromis durée /
  jours sans eau, dépôts de ravitaillement.
- Mesurer ce qu'apporte l'information du graphe à la décision (plans calculés avec ou sans les contraintes).
- Présenter le tout dans un tableau de bord interactif et reproductible.

Deux volets sont strictement séparés : un volet **historique**, descriptif (sources antiques, lieux, climat moderne),
et un volet **expérimental** sur 19 réseaux **abstraits**. Toutes les optimisations portent sur les réseaux abstraits :
aucun lieu réel n'est optimisé et aucune recommandation opérationnelle n'est formulée.

## 3. Données et sources

29 sources, 278 fichiers bruts journalisés avec leur URL et leur empreinte SHA-256
(`Data/metadata/download_log.csv`) ; licences dans `Data/metadata/licenses.md`.

| Données | Sources principales | Licence |
|---|---|---|
| Lieux antiques | Pleiades | CC BY |
| Textes anciens | Arrien, Diodore, Plutarque, Quinte-Curce (Gutenberg, Perseus, LacusCurtius) | domaine public / CC BY-SA |
| Géographie | Natural Earth (relief, côtes, fleuves) ; AWMC (régions antiques, eaux, empires) | domaine public ; ODbL |
| Climat moderne | NASA POWER 2001–2025, ERA5 (Open-Meteo) | ouvertes, avec attribution |
| Besoins de l'armée | FAO, OMS, métrologie antique | références citées ; PDF non redistribués |

Le climat utilisé est **moderne** : ce n'est pas une reconstitution du climat antique.

## 4. Architecture technique

```text
Neo4j 5.26 (Docker)  →  Cypher (src/graphs, networks.Q)  →  Python (src/logistics)  →  solveurs (OR-Tools, SciPy)
                                                                                        →  tableau de bord Streamlit
```

- **Graphe** : 10 974 nœuds et 38 299 relations, dont 701 nœuds pour les réseaux expérimentaux ; 15 contrôles de
  validation sur 15 réussis après réimport.
- **Tableau de bord** : 18 pages, conteneur Docker, mode dégradé lisible si Neo4j est arrêté.

## 5. Modèles de recherche opérationnelle

| Modèle | Problème | Méthodes |
|---|---|---|
| M1 | plus court chemin sous contraintes de ressources (eau, vivres, saisons, attente) | étiquetage exact (programmation dynamique), PLNE espace-temps (SCIP) ; front de Pareto par ε-contrainte |
| M2 | livraisons optimales aux dépôts | programmation linéaire (GLOP), dualité |
| M3 | ouverture des dépôts | PLNE à grand M |

Formulations complètes : `reports/final/formulations/formulations.pdf` et chapitre 5 du rapport.

## 6. Principaux résultats vérifiés

Valeurs lues dans `results/final/key_numbers_final.json` (recalculées à chaque construction du rapport).

- **Couplage** : sur 76 cas (19 réseaux × 4 mois), les solutions calculées depuis Neo4j sont identiques à celles
  calculées depuis les fichiers (76/76).
- **Valeur de l'information** : sur 72 plans annoncés faisables sans les contraintes du graphe, 11 sont irréalisables
  une fois rejoués sous les vraies contraintes.
- **Exactitude** : l'étiquetage et la PLNE concordent sur tous les cas conclus (58/58 dans l'expérience A/B/C, 83/83
  sur le banc d'essai ; 0 désaccord) ; les 19 cas non conclus en 120 s sont confirmés hors protocole.
- **Dépôts** : grand M = énumération (32/32) ; dualité forte vérifiée (32/32).
- **Mise à jour dynamique** : une modification écrite dans Neo4j change la solution suivante (7/7 contrôles).
- **Tests** : 336 réussis, 0 échec, 0 ignoré (`results/final/evidence/pytest_final.log`).

## 7. Structure du dépôt

```text
RO/
├── README.md, requirements.txt, compose.yaml, .env.example, pytest.ini
├── Data/                    raw/ (sources), processed/, experimental/ (19 réseaux), metadata/ (journal, licences)
├── src/                     graphs/ (Neo4j, Cypher), logistics/ (modèles, réseaux, couplage), optimization/,
│                            maps/ (cartographie), evaluation/ (chiffres clés), preprocessing/, decision/
├── neo4j/                   queries/ (Cypher), schema/, validation/
├── dashboard/               Streamlit : pages/, components/, services/, tests/, screenshots/, Dockerfile
├── notebooks/               01 à 15, exécutés
├── experiments/             protocoles gelés et leurs empreintes SHA-256, scripts E1 et E2
├── results/                 v2/ (gelés), v3/, final/ (expériences, figures, preuves)
├── reports/final/           rapport final (PDF et sources LaTeX)
├── Poster_Package_Definitive/   dossier documentaire du poster (textes, figures, tableaux)
├── poster/                  poster initial (LaTeX et PDF)
├── documentation/           guides : tableau de bord, Neo4j et Docker, soutenance, explications
├── references/              bibliographie (BibTeX)
├── suivi/                   plan, état du projet, audits, évaluations et révisions, avec leurs preuves
├── tests/                   tests scientifiques, couplage, documents
└── tools/                   construction des données, du graphe, des figures, du rapport et du poster
```

Non versionnés (voir `.gitignore`) : `.env`, environnement virtuel, base et sauvegardes Neo4j, quelques données
brutes lourdes ou à redistribution non établie (retéléchargeables, URL et empreintes dans le journal), anciennes
versions archivées localement.

## 8. Installation

Prérequis : Python 3.14, Docker Desktop ; pour le rapport, une distribution TeX avec XeLaTeX et Biber.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env          # puis choisir un mot de passe Neo4j (le fichier .env n'est jamais versionné)
```

## 9. Démarrage avec Docker

```powershell
docker compose up -d            # Neo4j, puis le tableau de bord
.venv\Scripts\python tools\neo4j_import.py              # premier démarrage : graphe historique et réseaux (idempotent)
.venv\Scripts\python tools\neo4j_validate.py --reimport # contrôles (comptes, idempotence, séparation)
```

Ports publiés sur 127.0.0.1 seulement : tableau de bord http://localhost:8501, Neo4j Browser http://localhost:7474,
Bolt 7687. Si le port 8501 est occupé : `$env:RO_DASHBOARD_PORT = 8502; docker compose up -d dashboard`.

## 10. Tableau de bord

Avec Docker : http://localhost:8501. Sans Docker :

```powershell
.venv\Scripts\python -m streamlit run dashboard\app.py --server.address 127.0.0.1 --server.port 8501
```

La barre latérale indique l'état de Neo4j, l'instance servie et la version. Guide : `documentation/DASHBOARD_GUIDE.md`.

## 11. Tests

```powershell
.venv\Scripts\python -m pytest -q       # tests/ et dashboard/tests/ ; les tests Neo4j sont ignorés si la base est arrêtée
```

## 12. Reproduire les résultats

```powershell
.venv\Scripts\python -c "from src.logistics import networks as n; n.ecrire_fichiers()"   # 19 réseaux (JSON + SHA-256)
.venv\Scripts\python tools\neo4j_import.py                   # graphe
.venv\Scripts\python tools\run_v3_results.py                 # exemples, bancs abstraits, confrontation rétrospective
.venv\Scripts\python tools\run_final_experiments.py          # expérience A/B/C (protocole gelé), mise à jour dynamique, banc
.venv\Scripts\python tools\verif_complementaire.py           # reprise hors protocole des cas non conclus par la PLNE
.venv\Scripts\python tools\build_cartographie.py             # couches de la carte
.venv\Scripts\python tools\build_fond_carte.py               # fond en relief et toponymes (après fetch_natural_earth_relief.py)
.venv\Scripts\python tools\export_carte_poster.py            # figures cartographiques du poster
.venv\Scripts\python tools\run_notebooks.py 15               # notebook 15 en noyau neuf
.venv\Scripts\python tools\build_final_report.py             # rapport final (XeLaTeX, Biber)
.venv\Scripts\python tools\build_poster_package_definitive.py   # dossier documentaire du poster et son archive zip
```

Les protocoles gelés (`experiments/PROTOCOL_v2.md`, `PROTOCOL_v3_logistique_resistance.md`,
`PROTOCOL_couplage_ABC.md`) sont accompagnés de leurs empreintes SHA-256. Les données brutes absentes d'un clone se
retéléchargent avec les scripts `tools/fetch_*.py` ; leurs empreintes permettent de vérifier qu'elles sont identiques.

## 13. Limites scientifiques

- Les réseaux optimisés sont **abstraits** ; les sources ne décrivent ni les itinéraires possibles ni leurs coûts,
  et aucune solution n'est transposée sur la carte réelle.
- La carte historique est **descriptive** : segments en droites schématiques entre lieux attestés, fond de géographie
  physique actuelle, climat moderne.
- La PLNE ne conclut pas toujours dans la limite de temps ; une limite atteinte n'est jamais présentée comme une
  infaisabilité.
- Les « contraintes » sont physiques et saisonnières, pas des règles juridiques.

## 14. Livrables

| Livrable | Emplacement |
|---|---|
| Rapport final (27 pages) | `reports/final/rapport_final.pdf` ; sources `reports/final/rapport_final_template.tex` |
| Poster | `poster/poster.pdf` (poster initial) ; le poster définitif se compose à partir du dossier documentaire `Poster_Package_Definitive/` (textes, figures, tableaux), qui ne contient pas de poster graphique |
| Notebooks | `notebooks/01_…` à `15_Navigation_Optimization_and_Neo4j_Integration.ipynb` |
| Tableau de bord | `dashboard/` (18 pages) |
| Graphe Neo4j | `tools/neo4j_import.py`, requêtes `neo4j/queries/queries.cypher` |
| Résultats | `results/final/` (chiffres clés, figures, preuves) |
| Bibliographie | `references/references.bib` |
| Guides | `documentation/` : tableau de bord, Neo4j et Docker, soutenance (`ORAL_PRESENTATION.md`, `DASHBOARD_PRESENTATION_GUIDE.md`) |
| Suivi du projet | `suivi/PROJECT_STATUS.md`, audits et évaluations |

## 15. Environnement testé

Windows 11, Python 3.14.2 (versions figées dans `requirements.txt`), OR-Tools 9.15, Streamlit 1.68.0,
Neo4j 5.26.35 Community, Docker Desktop, TinyTeX (XeLaTeX, Biber).

Licence du code : non encore choisie par l'auteur.
