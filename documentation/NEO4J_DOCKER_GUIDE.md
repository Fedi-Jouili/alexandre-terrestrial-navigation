# Neo4j et Docker en local

Le fichier `compose.yaml` définit les deux services de RO. Neo4j Community 5.26.35 utilise le volume nommé `ro_alexandre_neo4j_data`. Les ports 7474, 7687 et 8501 sont liés à 127.0.0.1. Le dashboard monte la copie locale en lecture seule. Les secrets résident dans `.env` et ne figurent dans aucun exemple de requête.

```powershell
docker compose up -d
docker compose ps
docker compose logs --tail 15 dashboard
```

Les [contrôles de reproduction](REPRODUCTIBILITE.md) partent de la copie locale. La base d’usage vérifiée comprend **88 663 nœuds, 270 628 relations, 41 contraintes et 46 index en ligne**. Les 19 réseaux expérimentaux emploient les étiquettes Network et Net*. Les simulations civiles partagent les identifiants Place avec les documents. Elles utilisent des relations et des paramètres séparés.

## Examiner la base dans Neo4j Browser

```cypher
MATCH (s:GeoScenario)-[:USES_PARAMETERS]->(p:GeoParameters)
OPTIONAL MATCH (s)-[:HAS_SOLUTION]->(x:GeoSolution)
RETURN s.label AS trajet, p.horizon AS horizon, p.ready AS complet,
       p.expected AS effectifs, count(x) AS solutions
ORDER BY trajet
```

Les deux effectifs distinguent le réseau mobilisable lors d’un changement de paramètres et les étapes actives du cas de base.

```cypher
MATCH (s:GeoScenario {scenario_id:'GEO-S1'})-[:HAS_SOLUTION]->(x:GeoSolution)
WHERE x.month=7 AND x.dry_exposure_days <= 50
RETURN x.days, x.dry_exposure_days, x.waiting_days, x.legs, x.departures
ORDER BY x.days, x.dry_exposure_days LIMIT 1
```

Cette requête examine les solutions stockées. La résolution directe du dashboard lit les données d’entrée à travers Q_PARAM et Q_ARCS, calcule les fronts puis demande les segments de chaque étape à Q_GEOMETRIE. Elle ne reprend pas les durées de GeoSolution.

```cypher
MATCH (a:Place)-[r:GEO_STEP {scenario:'GEO-S1'}]->(b:Place)
MATCH (c:ClimateCell {cell_id:r.cell})
WHERE r.active AND r.alt >= 2200 AND c.snow[0] >= 1
RETURN a.place_id, b.place_id, r.leg, r.alt, c.snow[0] AS neige_janvier
LIMIT 10
```

## Contrôler les heures sans modifier la base

```cypher
MATCH ()-[r:GEO_STEP]->()
RETURN r.scenario AS reseau, count(*) AS etapes, count(r.hours) AS heures,
       count(r.days) AS jours, count(r.cell) AS cellules, count(r.segments) AS listes
ORDER BY reseau
```

Chaque colonne numérique doit donner 117 050 pour GEO-S1, 626 pour GEO-S2, 31 306 pour GEO-S3 et 276 pour GEO-X1. Ces effectifs incluent les étapes hors du réglage de base. Le comptage détecte une absence. Pour une comparaison complète du contenu, lancer la [relecture intégrale](../CONSOLIDATION/verification/lecture_graphe.py) après l’extraction des profils décrite dans le [guide](REPRODUCTIBILITE.md).

### Origine des valeurs

1. L’[importeur](../tools/neo4j_civil.py) lit pour chaque code les archives locales `results/geo/confirmatoire/<code>/entrees.json.gz`, `reseau.json.gz` et `resultats.json`. Conserver ensemble ces fichiers, le manifeste du gel et les sources de référence. La sélection retient les arcs compatibles avec les bornes de trajet dans l’horizon. Si cette sélection est vide, l’import conserve les arcs de diagnostic.
2. Pour une étape, suivre les indices ordonnés de ses liens dans le réseau fin. Additionner les coûts de [duree_lien](../src/geonet/modele.py) avec les facteurs et temps de gué du protocole. Pour la somme non arrondie H, vérifier `r.hours = round(H, 2)` et `r.days = max(1, round(H / 7))`. La propriété `GeoParameters.hours` indique les sept heures conventionnelles par jour. Elle ne donne aucune durée individuelle.
3. La clé est `GEO-<code>/<leg_id>`. Vérifier séparément les extrémités, l’altitude, les fractions sèches, la maille, la neige, la liste ordonnée de segments et leurs géométries. [Q_ARCS](../src/graphs/civil.py) alimente la résolution avec les jours, les fermetures et les coûts d’exposition. Les heures servent au diagnostic de marche. [Q_ETAPES](../dashboard/services/provenance_civile.py) permet de contrôler le choix et ses segments. Les mois et les effets de neige sont appliqués au départ de chaque étape.

### Maintenance effectuée le 21 décembre 2026

L’importeur antérieur à A omettait la propriété de relation. Ce mécanisme est compatible avec le volume observé. L’historique disponible ne date pas son dernier import. La différence de code apparaît dans la [relecture finale](../CONSOLIDATION/preuves/lecture_graphe.json). La restauration utilisée précédemment par B était distincte de ce volume.

La [sauvegarde privée](../CONSOLIDATION/preuves/sauvegarde.json) avant correction est conservée sous `CONSOLIDATION/prive/avant_heures/neo4j.dump`. Neo4j a été arrêté pendant la copie à froid du volume en lecture seule, puis redémarré. Le dump de la copie a été restauré sur un volume neuf avec un port local distinct. La [transaction](../CONSOLIDATION/verification/coherence.py) a été éprouvée sur la restauration avant d’être appliquée au volume d’usage. Elle exige des clés et des jours concordants et des heures absentes. Toute différence d’effectif ou de valeur avant validation annule le lot.

[Avant](../CONSOLIDATION/preuves/usage_avant.json) · [Après](../CONSOLIDATION/preuves/usage_apres.json) · [Vérification des autres propriétés](../CONSOLIDATION/preuves/lecture_graphe.json) · [Validation Cypher](../CONSOLIDATION/preuves/neo4j.json)

### Restaurer ou reconstruire

- Pour vérifier le dump de départ, utiliser `integration.py` en copie de travail. [La procédure de restauration](../CONSOLIDATION/verification/base_locale.py) contrôle le SHA-256, monte le dossier en lecture seule, charge la base `neo4j` avec `neo4j-admin database load` dans un volume créé pour cet essai et compare l’inventaire. La synchronisation et les tests s’y déroulent sur un port distinct. Le volume d’essai est temporaire. Le dump représente l’état **sans** heures.
- Pour une reconstruction durable sur un autre poste, utiliser une copie complète et une instance Docker vierge. Les noms de volumes Compose sont fixes. Choisir un autre nom de projet Compose ne suffit pas à isoler une base existante. Démarrer Neo4j avec le secret privé, attendre son état sain et exécuter depuis la copie les deux imports ci-dessous. Ils écrivent dans la base et dans les exports de validation de cette copie. Le second importe déjà les heures.
- La maintenance d’un volume ancien était ponctuelle. Les commandes de sauvegarde initiale et de synchronisation de l’original ont des garde-fous contre le rejeu. Le fonctionnement quotidien ne nécessite aucune nouvelle migration. Pour retrouver l’état antérieur, restaurer le dump sur un volume vide séparé, vérifier les inventaires d’avant et conserver la base actuelle jusqu’à validation.

```powershell
$py = '.\.venv\Scripts\python.exe'
docker compose up -d neo4j
docker compose ps
# Attendre l’état healthy sur l’instance vierge
& $py tools/neo4j_import.py
& $py -u tools/neo4j_civil.py --double
docker compose up -d dashboard
```

Les anciennes preuves d’import restent sous `neo4j/validation/`. Les contrôles courants et les identifiants des images figurent dans le [bilan](../CONSOLIDATION/BILAN_FINAL.md) et le [relevé Docker](../CONSOLIDATION/preuves/docker.json).
