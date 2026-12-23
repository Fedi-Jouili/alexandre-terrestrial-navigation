# B5 · Versions, données et reproduction locale

L’[index des versions](index_versions.csv) donne le rôle, le chemin, la taille et le SHA-256 des pièces principales. L’[état initial](etat_initial.json) a été enregistré avant les calculs B. La [comparaison](integrite.json) ne concerne que les fichiers alors inventoriés. Les scripts de B écrivent leurs mesures dans ce dossier. Conserver une copie des preuves avant de rejouer les contrôles.

## Choisir la bonne version

| Besoin | Pièce à consulter | Précaution |
|---|---|---|
| V1 | Les points et indicateurs sous NIVEAU_A pour les deux corrections, les originaux dans results | Les chronométrages des deux corrections restent inconnus |
| V2 | experiments/PROTOCOL_v2.md et le journal README_v2.md | Le [relevé A](../NIVEAU_A/filiation_v2.json) conserve les cinq écarts initiaux et l’évolution ultérieure du solveur |
| ABC | [Les 76 mesures archivées](../results/final/abc.csv) et [les 19 réseaux](ABC_par_reseau.csv) | Compter séparément les quatre mois d’un réseau et les annonces effectivement rejouées |
| Temps civil | [Fronts de référence](../results/geo/confirmatoire/comparaison.csv), [protocole B](00_Protocole_B1_B2.md) et [effets](effets_B2.csv) | B est une analyse de sensibilité séparée. Le gel initial reste le seul identifiant des données de référence |
| Graphe et interface | [Profils Cypher](profils.csv), [références](liens_clone.json) et [navigation](navigation.json) | Les durées dépendent du matériel. Les écritures de validation sont isolées de la base principale |
| Sources locales | NIVEAU_A/sources_avant.zip et NIVEAU_B/sources_avant_B.zip | Archives privées antérieures à chaque intervention. La première est nécessaire au contrôle de la référence géographique |

## Unités, clés et dénominateurs

- **etapes_v1.csv** contient une ligne par code, mois, rang du témoin et position de l’étape. Les jours sont comptés depuis le départ de référence. Le rang commence à zéro. Un même arc peut figurer plusieurs fois.
- **mailles_CODE.csv** décrit une étape dirigée. Les trois colonnes de changement de fermeture comptent les mois dont le statut bascule sur douze. Les distances comparent des centres de cellules en kilomètres.
- **B1_CODE.csv et B2_CODE.csv** contiennent une demande par scénario, mois, variante, budget et combinaison de libertés. E et budget sont exprimés en centièmes de jour. Une valeur de T vide indique une absence de solution dans le domaine étudié.
- **occurrences.csv** conserve l’ordre dans le champ connects_with du lieu source. Les paires orientées de lieux donnent la clé de fait dans la couche Pleiades. Les répétitions et les boucles restent visibles.
- **profils.csv** associe une ligne à une requête, un scénario et un passage. La colonne plan donne les opérateurs, lectures et lignes. Les octets sont des réponses Bolt mesurées.
- **bornes_rangs.csv** donne une perturbation par scénario, variante et borne. Le déplacement de rang signé est celui du cas de plus forte amplitude. Un rang moyen plus faible correspond à un meilleur classement.

## Carnets et profils

Les 17 carnets identifient la racine par la présence conjointe de src/geonet et notebooks. Le carnet 14 lit la figure du triangle dans suivi/Audit/figures. Le carnet 17 utilise le lecteur de référence compatible avec la transition A. Les [17 localisateurs](carnets.csv) ont été exécutés dans une copie nommée « projet renomme ». Les [carnets 14 et 17](copie_renommee.json) ont été exécutés intégralement dans cette copie, soit dix puis cinq cellules. Le second utilisait une restauration neuve de Neo4j. Les quinze autres carnets conservent leurs sorties historiques. Leur exécution complète sous B reste non vérifiée.

Le [contrôle des chemins](chemins_carnets.csv) compare les sorties et compteurs à la sauvegarde préalable. Les chemins absolus éventuellement présents dans des sorties historiques sont comptés sans être publiés ici. Les archives de travail, journaux, données brutes et captures demeurent locaux. Les droits de diffusion de l’ensemble ne sont pas établis.

Les [profils relevés](profils_env.json) distinguent les dépendances installées sous Windows avec Python 3.14.2 et celles de l’image du dashboard.

| Usage | Fichier de versions | Portée |
|---|---|---|
| Calculs B | [35 paquets](requirements_calculs_B.txt) | Versions du poste. Le cache local ne contient pas wrapt 2.6.0.dev1 |
| Calcul hors ligne | [35 paquets](requirements_cache_B.txt) | Seul wrapt passe à 2.5.2, version de l’audit. [Installation isolée](cache_independant.json), imports et lecture des 276 étapes de X1 vérifiés |
| Carnets | [107 paquets](requirements_carnets.txt) | Profil large avec noyau et exécution Jupyter |
| Validation | [110 paquets](requirements_validation.txt) | Environnement de la suite, versions directes et transitives observées |
| Dashboard | [43 paquets](requirements_dashboard_image.txt) | Inventaire du conteneur existant, image identifiée dans profils_env.json |

Le profil hors ligne a servi à un essai d’import et de lecture. Les mesures scientifiques proviennent de l’environnement du poste. Les références des deux images sont relevées localement. Compose les appelle toujours par version. Une reconstruction binaire sur une autre machine n’est pas démontrée.

## Exécution des contrôles

Depuis la racine de la copie de recherche, avec les données locales déjà présentes, les commandes ci-dessous reproduisent les traitements B. La migration des carnets et la prise d’état initial sont des opérations uniques déjà réalisées. Les exports A, les gels et les résultats historiques ne doivent pas être régénérés par cette procédure.

```powershell
$pythonRO = '.\.venv\Scripts\python.exe'
& $pythonRO -B NIVEAU_B/entrees.py
& $pythonRO -B NIVEAU_B/temps.py B1 B2
& $pythonRO -B NIVEAU_B/effets.py
& $pythonRO -B NIVEAU_B/contre_epreuves.py
& $pythonRO -B NIVEAU_B/ex_aequo.py
& $pythonRO -B NIVEAU_B/profils.py
& $pythonRO -B NIVEAU_B/integrite_graphe.py
& $pythonRO -B NIVEAU_B/stabilite.py
& $pythonRO -B NIVEAU_B/carnets.py tester
& $pythonRO -B NIVEAU_B/clone.py tests interface
```

Les programmes de restauration vérifient l’empreinte de la sauvegarde A, montent le dossier source en lecture seule et retirent uniquement le volume éphémère créé et étiqueté par leur invocation. Les tests d’interface nécessitent un navigateur local. Les deux mesures finales de [pytest](validation_clone.json) et du [navigateur](validation_interface.json) ont été réalisées sur des restaurations distinctes. [L’indexeur](indexation.py) crée le registre et les tables documentaires. Le [contrôle final](controle_final.py) vérifie la cohérence des pièces.
