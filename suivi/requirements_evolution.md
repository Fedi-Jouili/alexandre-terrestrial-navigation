# Évolution de `requirements.txt` (document séparé des protocoles gelés)

Les empreintes des protocoles gelés ne sont **pas** modifiées. Ce document explique pourquoi `requirements.txt` ne
correspond plus à l'empreinte enregistrée au gel du protocole DM2 v1.0 (`experiments/PROTOCOL_v2_SHA256.txt`).

| Date | Version (SHA-256) | Changement | Trace |
|---|---|---|---|
| 2026-12-11 | `59f6cfa89e074138d1363dd70bb181d1231ec1b432985d3228d35378304cd22e` | gel du protocole DM2 v1.0 : fichier incomplet (13 lignes) | `experiments/PROTOCOL_v2_SHA256.txt` |
| 2026-12-12 | non conservée | correction P1-01 : ajout des bibliothèques importées mais absentes (PuLP, highspy, networkx, neo4j, lxml, openpyxl, nbformat, nbclient, nbconvert, ipykernel, statsmodels, pytest), puis Streamlit et Plotly ; installation neuve vérifiée | `suivi/Audit/03_Issues_Register.md` (P1-01), `suivi/Audit/08_Correction_Tracking.md` |
| 2026-12-12 → 2026-12-18 | `605e9377dd44e40aa17df8ca3a05c76001fc3d7e103601c4bb4bcecd3f4bf412` (version enregistrée dans Git le 2026-12-18) | ajouts ultérieurs visibles dans cette version (notamment ortools, pypdf, psutil) ; dates exactes non reconstituées (aucune version intermédiaire conservée) | historique Git (premier enregistrement) |
| 2026-12-19 | `bdbeed147a7f154bbffc82a8f599ce8ef4b937e361a6e2b7fdc75c3411dac5dd` | ajout de `pyogrio==0.13.0` (GeoPackage) et `pillow==13.0.0` (GeoTIFF) pour l'extension géographique ; deux bibliothèques déjà installées comme dépendances de geopandas et matplotlib, désormais déclarées | `git diff` du fichier |

Les scripts des expériences E1 et E2 (`experiments/`, `src/optimization/`) n'importent ni pyogrio ni pillow
(recherche du 2026-12-19). Les résultats d'E1 et d'E2 ne sont pas recalculés.
