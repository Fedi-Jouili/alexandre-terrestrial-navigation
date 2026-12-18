# Dashboard — « Alexandre le Grand — Le conquérant optimal ? »

Application Streamlit en 12 pages, organisée autour des quatre sous-questions de la problématique (Q1–Q4). Elle
lit uniquement les résultats définitifs du projet ; seules de petites démonstrations sur des graphes abstraits
sont calculées à la demande.

```powershell
docker compose up -d                                          # depuis la racine du projet → http://localhost:8501
.venv\Scripts\python -m streamlit run dashboard\app.py        # ou en local
.venv\Scripts\python -m pytest dashboard\tests -q             # 43 tests
```

| Dossier | Rôle |
|---|---|
| `app.py` | navigation (4 sections), mode Présentation / Exploration, état de Neo4j |
| `pages/` | une page par sujet (`p01_accueil.py` … `p11_conclusions.py`, et `p12_atlas.py`, placée après le contexte historique) |
| `components/` | thème et palette, mise en page, graphiques réutilisables |
| `services/` | chargement des fichiers définitifs (`data.py`), accès Neo4j (`graph.py`), laboratoire (`lab.py`) |
| `tests/` | AppTest : 12 pages × 2 modes, cartes sans trait entre les lieux, Neo4j indisponible, résultats connus du laboratoire, cohérence des données et des couches cartographiques |
| `screenshots/` | captures des pages, dans les deux modes et servies par Docker (`tools/dashboard_screenshots.py`) |
| `Dockerfile`, `requirements.txt` | image `ro-alexandre-dashboard:1.0` (Python 3.14.2, dépendances épinglées, utilisateur non-root) |

Documentation complète : `documentation/DASHBOARD_GUIDE.md`. Guide de soutenance :
`documentation/DASHBOARD_PRESENTATION_GUIDE.md`. Validation : `suivi/Audit/14_Dashboard_Validation.md`.
