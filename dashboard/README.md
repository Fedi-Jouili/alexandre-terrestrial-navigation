# Tableau de bord RO

Les 18 pages relient sources, Neo4j, modèles, résultats et limites. L’entrée de démonstration est [Cartographie, puis Transport civil](http://127.0.0.1:8501/cartographie). Le contrôle automatique dans Edge est assuré par `tools/dashboard_screenshots.py` et les rapports sont enregistrés dans `dashboard/screenshots/captures*.json`.

Les calculs civils emploient `src/graphs/civil.py`. Le composant `dashboard/components/civil.py` gère la comparaison, les couches et les résultats sauvegardés. Les gabarits d’affichage ne construisent aucun chemin. Les coordonnées s’obtiennent depuis les segments ordonnés de la base ou depuis le GeoJSON exporté par le solveur.

[Guide d’utilisation](../documentation/DASHBOARD_GUIDE.md) · [Démonstration](../documentation/DASHBOARD_PRESENTATION_GUIDE.md) · [Installation et tests](../documentation/REPRODUCTIBILITE.md)
