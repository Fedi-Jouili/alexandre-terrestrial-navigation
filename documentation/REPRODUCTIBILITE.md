# Reproduire et vérifier l’étude

[Verdict et barème](../CONSOLIDATION/BILAN_FINAL.md) · [Registre courant](../CONSOLIDATION/REGISTRE.csv) · [Graphe et restauration](NEO4J_DOCKER_GUIDE.md)

La copie complète comprend les sources, entrées locales, résultats, archives compressées, preuves A à D et sauvegardes privées. La sélection de code ne permet pas à elle seule un rejeu intégral. Un téléchargement portant le nom « latest » peut avoir changé. La version en amont du SIG Pleiades hors journal n’est pas établie.

## Environnement local

Partir de la racine du projet, quel que soit son nom. Pour une installation neuve, utiliser Python 3.14.2, Docker Compose et Edge ou Chrome. Les [profils par usage](../NIVEAU_B/06_Reproduction.md) distinguent notamment calcul, tests et carnets. Les versions transitives dépendent du cache disponible. Dans une installation de recherche fonctionnelle, conserver l’environnement existant.

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
& $py -m pip install -r requirements.txt
& $py -m pip check
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Sur une installation vierge, définir une valeur privée pour NEO4J_PASSWORD dans le fichier local avant le premier démarrage. Avec un volume existant, conserver le secret associé. Le profil Compose écoute sur l’interface locale. Le montage du projet dans le dashboard est en lecture seule.

## Examiner la version courante

```powershell
$py = '.\.venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
docker compose config --quiet
docker compose up -d
docker compose ps
& $py -B -c "from tools.reference_geo import verifier_reference; print(verifier_reference())"
& $py -B CONSOLIDATION/verification/controle_final.py
```

La dernière commande relit les pièces et compare leurs empreintes au relevé final. Le gel civil attendu est `cb7270303cb1734c7def37a48c10b028fdb50a1fe818917bce9c5f784a78ff97`. Le [vérificateur de référence](../tools/reference_geo.py) s’appuie sur les sources archivées de A. Les fichiers du solveur courant peuvent différer du code antérieur. Le contrôle n’actualise aucun protocole.

## Rejouer les vérifications

Les scripts suivants renouvellent leurs propres sorties dans `CONSOLIDATION/preuves/`. Les exécuter dans une **copie de travail complète** pour conserver le constat daté. Conserver aussi `CONSOLIDATION/prive/` en local pour les essais sur restauration. Le dump est celui de la base avant synchronisation. Une copie du dossier ne duplique pas le serveur Neo4j. Les contrôles de lecture utilisent la base d’usage locale. Pour les tests d’écriture, seul `integration.py` prépare la base temporaire appropriée. Les services doivent être sains et leurs ports par défaut libres de toute autre application.

```powershell
$verif = 'CONSOLIDATION/verification'
& $py -B "$verif/donnees.py"
& $py -B "$verif/profils.py"
& $py -B "$verif/lecture_graphe.py"
& $py -B "$verif/services.py"
& $py -B "$verif/integration.py"
& $py -B "$verif/chiffres.py"
& $py -B "$verif/navigateur.py"
& $py -B "$verif/carnets_finaux.py"
& $py -B "$verif/reproduire.py"
& $py -B "$verif/diffusion.py"
```

Vérifier le code de retour de chaque commande avant de poursuivre. Les durées, identifiants locaux et journaux peuvent changer entre exécutions. Pour comparer deux exécutions, privilégier les ensembles de tests, signatures des fronts, effectifs et valeurs numériques. Le manifeste daté sert au contrôle de la remise d’origine.

| Contrôle | Portée et preuve |
|---|---|
| Entrées et gel | [Données](../CONSOLIDATION/preuves/donnees.json), archives ZIP/GZ, empreintes et 19 réseaux. Les trois bruts hors journal ont une empreinte locale. Les cinq écarts V2 et M04 sont traités séparément. |
| Profils et base | [Extraction](../CONSOLIDATION/verification/profils.py) des heures, jours et signatures en cache privé, puis relecture exhaustive de la base. Les identifiants de segments, le climat, les solutions et les géométries sont comparés aux fichiers. |
| Intégration | La [suite](../CONSOLIDATION/verification/integration.py) restaure le dump dans un volume neuf, synchronise cette copie, compare les contraintes des 19 réseaux avant et après pytest. [Liste nominative](../CONSOLIDATION/preuves/tests.csv) et [désélections](../CONSOLIDATION/preuves/suite.json). La couverture mesure les lignes du processus pytest. |
| Interface | Le contrôle des chiffres conserve le verdict de l’ancien outil et le [rapprochement actuel](../CONSOLIDATION/preuves/lecture_interface.json). Le [navigateur](../CONSOLIDATION/verification/navigateur.py) vérifie la provenance, les formats étroits et les 18 routes. Le test D d’origine attendait un graphe sans heures. |
| Reproductibilité | Les 17 chemins sont testés en copie renommée. Les carnets 14 et 17 y sont exécutés en entier. Le contre-calcul relit les tirages C. Le cas synthétique C4 est extrait hors du dépôt puis rejoué sur l’hôte et en conteneur sans réseau. |
| Diffusion | L’analyse locale couvre les chemins suivis et ajoutables et les objets accessibles depuis les références Git. Les copies privées et les sorties exclues ne constituent pas un lot public. |

## Choisir les résultats à citer

- La référence civile est dans `results/geo/confirmatoire/`. Ses 87 points, ses mois et son calendrier nominal restent distincts des sensibilités de [B](../NIVEAU_B/03_Sensibilite_Civile.md) et de [C](../NIVEAU_C/04_Stabilite.md). S2 reste coupé dans le gel.
- Pour une comparaison V1 **corrigée**, utiliser les [points](../NIVEAU_A/front_points_v1_A.csv), la [qualité](../NIVEAU_A/front_quality_v1_A.csv) et les [écarts](../NIVEAU_A/indicateurs_revises.csv). Les lecteurs des fichiers `front_*_raw.csv` et les anciennes sorties conservent les valeurs historiques.
- La préparation ORBIS courante exclut les coordonnées sentinelles. La [copie contrôlée](../NIVEAU_A/orbis_controle.gpkg) est réservée au travail local. L’ancien GeoPackage reste une pièce de référence.
- Pour une reconstruction de la base depuis les archives, suivre le [guide Neo4j](NEO4J_DOCKER_GUIDE.md). Le rejeu des grandes campagnes E1, E2, A/B/C ou civiles n’est pas nécessaire à la vérification. Une réexécution historique exige les versions sources correspondantes dans un espace séparé. Certaines versions V2 n’ont pas été retrouvées.

Le [catalogue local D](../NIVEAU_D/index_archives.html) permet de retrouver les versions antérieures. Les conditions de redistribution sont détaillées dans les [notices par source](../Data/metadata/licenses.md).
