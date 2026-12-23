# Filiation, reproduction et périmètre de diffusion

## 1. État de départ

L’[inventaire initial](initial.json) enregistre 2 501 empreintes, dont les fichiers de l’[inventaire audité](../AUDIT_INDEPENDANT/evidence/empreintes.csv) et les preuves de l’audit lui-même. Aucun écart initial sur cet inventaire. La copie privée `sources_avant.zip` est contrôlée à la création et son empreinte est relue par [etat.py](etat.py). Elle préserve les sources de travail sélectionnées, y compris les fichiers locaux utiles. Elle ne contient pas tout l’environnement ni toutes les données.

La [comparaison finale](comparaison.json) porte sur les chemins initiaux. Les entrées de `results/`, `Data/`, `experiments/`, `suivi/` et `AUDIT_INDEPENDANT/` de cet inventaire doivent rester identiques. Les fichiers créés pour le niveau A sont hors de ce décompte. Les résultats corrigés, les nouveaux tests et les preuves sont identifiés séparément dans le [bilan de contrôle](bilan_verifie.json).

## 2. Les cinq écarts V2 préexistants

[Recherche](filiation.py) sur les chemins actifs et archivés, les membres pertinents des ZIP et les objets Git disponibles. Le [relevé](filiation_v2.json) contient les SHA-256 entiers et les correspondances exactes parmi 506 candidats. Le contrôle teste les octets bruts et les variantes LF et CRLF. L’[historique initial](../AUDIT_INDEPENDANT/evidence/historique_gel.csv) ne restitue le contenu gelé à aucun des cinq chemins d’origine. Le journal disponible pour chacun ne montre que la révision 84c5348 du 18 décembre 2026. Les préfixes ci-dessous identifient les versions gelée et constatée avant A.

| Fichier et SHA-256 abrégés | Origine établie ou probable | Impact, possibilité de récupération |
|---|---|---|
| `suivi/Audit/10_DM2_Experimental_Protocol.md` · adcd0570d8ac → 82e4b267620a | Le document de suivi incorpore le journal des amendements A1 à A7. L’original est conservé séparément | **Récupéré** à l’octet près dans [PROTOCOL_v2.md](../experiments/PROTOCOL_v2.md), dans la [copie datée](../suivi/Audit/archive/10_DM2_Experimental_Protocol_v1.0_2026-12-11.md), dans l’archive de diffusion et dans un objet Git. Quatre copies d’un même contenu. Le texte amendé doit être cité avec sa version |
| `experiments/run_e2.py` · 652c3c868f80 → dfa152329e35 | Le [journal V2](../experiments/README_v2.md) documente A4 sur l’organisation des répétitions lourdes et A7 sur le classement des chemins équivalents | L’ordre de départage peut modifier E2. La version exacte du lanceur initial reste introuvable localement. Les sorties révisées sont identifiables, leur attribution intégrale ligne par ligne reste ouverte |
| `src/optimization/testability.py` · f3ae45bb56ab → 94c8f4700ceb | Les cas Δw nul et ensemble rival vide sont associés à A1. Les égalités après arrondi et les jumeaux sont associés à A7 | Effet possible sur la testabilité et les rangs. Aucune copie exacte initiale retrouvée. Une reconstruction par lecture du journal serait hypothétique |
| `tests/test_testability.py` · 82f52acfd11e → 379800d169d4 | Les tests actuels couvrent les cas dégénérés et les chemins jumeaux, en cohérence avec le journal | La couverture de validation change. Aucun effet direct démontré sur les valeurs des expériences. Version initiale non retrouvée |
| `requirements.txt` · 59f6cfa89e07 → bdbeed147a7f | L’[historique des dépendances](../suivi/requirements_evolution.md) documente l’évolution des bibliothèques et les ajouts de pyogrio et Pillow du 19 décembre | Environnement différent possible, sans preuve d’une variation numérique imputable à ces seuls paquets. Aucune copie exacte du fichier gelé retrouvée |

Pour les quatre fichiers sans correspondance, ces rapprochements s’appuient sur les journaux et le contenu actuel. Une différence exhaustive de lignes, un auteur ou une date d’exécution ne peuvent pas être déduits des empreintes. Récupérer un export daté, une sauvegarde du poste ou les sources de l’environnement d’exécution puis vérifier le SHA-256 serait nécessaire pour aller plus loin. Aucun manifeste historique n’a été régénéré.

A7 mentionne 54 réexécutions ciblées. L’[analyse conservée](../AUDIT_INDEPENDANT/evidence/analyses.json) trouve 34 lignes différentes dans les colonnes numériques communes à 10⁻¹⁰ près, à index de graines identique. Une réexécution peut produire une valeur identique. Ces chiffres concernent le passé de V2. Aucune campagne E2 supplémentaire n’a été lancée ici.

### Distinguer les écarts créés par A

- **V2.** [exact.py](../src/optimization/exact.py) passe de 41a9a2f92205 à 0cb8d64c7ace pour M04. La source antérieure est disponible dans la copie privée et correspond au manifeste. Ce sixième écart est daté par la transition A. [verifier_ro.py](../tools/verifier_ro.py) conserve les valeurs de non-conformité et distingue les six divergences documentées des divergences imprévues. La nouvelle vérification écrit dans le dossier du niveau A. Les tests vérifient la liste exacte et la conservation des états négatifs.
- **Géographie.** Le [reçu](transition_geo.json) consigne le gel cb727030…ff97 et les empreintes actives de `src/logistics/model.py`, `src/geonet/bicritere.py`, `src/geonet/reseau.py` et `src/geodata/harmonise.py`. Le [lecteur](../tools/reference_geo.py) vérifie le périmètre, l’identifiant du manifeste, les quatre différences et les quatre sources antérieures dans l’archive privée. Il autorise la lecture d’une référence identifiable. Le [vérificateur historique](../tools/gel_geo.py) reste inchangé et doit refuser de présenter un calcul du code actif comme celui du gel initial. Un nouveau protocole serait requis pour une nouvelle campagne.
- **Portabilité.** La lecture vérifiée dans cet état de travail dépend de `sources_avant.zip`, volontairement exclu du suivi. Un simple clonage de Git ne suffit donc pas à refaire ce contrôle. Conserver cette archive privée avec le reçu et l’inventaire. La preuve de contenu ne certifie pas une date de dépôt externe.

## 3. Données sans journal initial complet

Le [relevé de provenance](sources_hors_journal.json) contient la taille, le SHA-256 et les éléments de filiation des trois fichiers.

| Objet | Vérification | Limite |
|---|---|---|
| `Data/raw/logistics/climate/points.csv` | 43 lignes sur 43 reproduites par [points()](../tools/fetch_climate_terrain.py) avec événements, lieux et points intermédiaires | Vérification des entrées locales. La date initiale d’extraction météorologique n’en découle pas |
| `Data/raw/other_sources/search_results_documentary.csv` | Le premier carnet écrit le fichier à la cellule d’indice 16. Les 70 pistes proviennent de Zenodo (28), Dataverse (25), OpenAlex (15) et Gutendex (2) | Filiation du générateur identifiée. Les réponses distantes d’origine ne sont pas reconstituées |
| `Data/raw/pleiades_gis_data.zip` | Archive lisible, CRC correct, empreinte locale 8ca2b69b8e41… et dates de membres relevées | La notice et les dates internes ne prouvent pas la révision amont utilisée. D01 reste partiel |

## 4. Chaîne de vérification

Les commandes suivantes décrivent le contrôle effectué depuis la racine sous PowerShell, avec Python 3.14.2 et l’[environnement observé](environnement.json). La suite complète utilise l’environnement local et une base restaurée isolée. Seul le petit lot de démonstration a été testé dans un environnement de dépendances neuf. Les programmes de vérification réécrivent leurs sorties locales. Pour conserver ce dossier en l’état, utiliser une copie séparée lors d’une prochaine exécution.

```powershell
$pythonRO = '.\.venv\Scripts\python.exe'
& $pythonRO -B NIVEAU_A/verifications.py petits
& $pythonRO -B NIVEAU_A/verification_v1.py
& $pythonRO -B NIVEAU_A/verification_v1.py references
& $pythonRO -B NIVEAU_A/impact_v1.py
& $pythonRO -B NIVEAU_A/verifications.py geo orbis
& $pythonRO -B NIVEAU_A/chaine.py restaurer tests-seuls
& $pythonRO -B NIVEAU_A/etat.py final
& $pythonRO -B NIVEAU_A/controle_final.py
```

La vérification géographique écrit aussi le petit index des horaires dans le dashboard. Les scripts reposent sur les sources locales et les entrées civiles conservées. Les commandes historiques de production sont exclues de cette reprise.

### Neo4j et Docker

Le [programme d’intégration](chaine.py) utilise uniquement des volumes de contrôle préfixés et étiquetés, des ports locaux temporaires et un mot de passe éphémère. Les images locales sont `neo4j:5.26.35-community` et `ro-alexandre-dashboard:1.1`. L’option `restaurer` requiert la sauvegarde locale vérifiée. Sans cet argument, le programme reconstruit un clone vide, effectue deux imports, écrit une sauvegarde et la restaure sur un second volume. Le mode `restaurer interface-seule` reproduit uniquement le parcours de navigation sur restauration. Les opérations d’écriture de contrôle n’utilisent pas la base principale.

1. [Double import](creation.json) avec 88 663 nœuds, 270 628 relations, 41 contraintes et 149 258 relations GEO_STEP renseignées en heures. Les inventaires et l’empreinte calculée sur les 19 réseaux concordent. L’égalité d’inventaires ne prouve pas l’identité binaire de toutes les propriétés.
2. [Sauvegarde](temoin_dump.json) contrôlée par SHA-256, restauration à neuf et lecture des réseaux. La fermeture de d1 fait passer l’arrivée de 6 à 10 puis à 6 après restauration. L’horizon de S3 donne 5 jours, une infaisabilité puis 5 jours. Le [dernier passage](validation_tests.json) vérifie aussi l’état des réseaux après pytest et l’arrêt des clones.
3. La première [trace intégrée](chaine.json) garde un code pytest égal à 1. Le [journal](pytest.log) identifie une erreur de syntaxe dans le composant civil en cours de modification. Elle a été corrigée avant le parcours navigateur. La preuve finale est la [nouvelle exécution complète](pytest_complet.log) sur une nouvelle restauration. Le [passage intermédiaire de 436 tests](validation_436/pytest_complet.log) reste accessible.
4. Le service d’usage a été vérifié avec Docker Compose. Le conteneur du dashboard RO a été recréé avec le lanceur racine [app_ro.py](../app_ro.py), sans réimport de la base d’usage. Les montages [Compose](../compose.yaml) sont limités aux dossiers utiles.

### Navigation

Accès local par [la page de décision](http://127.0.0.1:8501/decision) ou en lançant `streamlit run app_ro.py` depuis la racine avec la configuration locale. L’ancien point de départ dans le répertoire du dashboard permettait une découverte initiale de pages concurrente du routage. Le nouveau lanceur écarte cette configuration. Les captures distinguent maintenant exception Streamlit et dialogue de page absente.

Les [30 relevés](navigation.json) produits par [interface.py](interface.py) couvrent 18 pages. Deux calculs PLNE aboutissent, en accès direct et par le menu. Zéro exception Streamlit et zéro dialogue de page absente observés. Les deux anciens signaux mixtes ne permettent toujours pas d’identifier rétrospectivement une exception. La couverture de navigation ne garantit pas l’absence de tout incident intermittent.

Les quatre mesures mobiles sur les pages logistique et testabilité à 320 et 420 pixels donnent un débordement global nul. Deux sauvegardes dans le clone produisent deux identifiants différents, deux étapes chacun. Le test transactionnel vérifie aussi le refus d’un identifiant répété et l’annulation en cas d’étape manquante. Les deux enregistrements expliquent le passage à 88 665 nœuds et 270 634 relations dans ce clone avant son arrêt. Les [captures](captures/) montrent notamment le [calcul PLNE](captures/via_menu_plne.png), le [détail horaire](captures/calcul_civil.png) et la [vue mobile](captures/logistique_420.png).

## 5. Inventaire de diffusion

Les [listes de fichiers et empreintes](lots.json) sont produites par [distribution.py](distribution.py) selon une sélection explicite. Aucun lot n’a été publié ni transmis.

| Lot | Contenu et droits à considérer | Résultat ou restriction |
|---|---|---|
| [Exemple autonome](exemple_autonome.zip) | Deux fichiers créés pour A, un script Python d’oracles arithmétiques sur données synthétiques et sa notice. Aucune donnée tierce, dépendance externe ou pièce du dépôt reprise | [Exécution isolée](exemple_autonome.log) hors du dépôt avec la bibliothèque standard. Seul candidat à la diffusion de démonstration, sans licence générale attribuée au projet |
| [Démonstration interne](demonstration_interne.zip) | Dix fichiers, dont les modèles et utilitaires nécessaires, une sélection des tests M01–M04, la notice et les [23 versions de paquets](dependances_demo.txt). Les bibliothèques sont référencées et non embarquées | [15 tests réussis](demonstration_interne.log) après extraction neuve hors dépôt, installation isolée via le cache local de uv. Usage interne, droits du code et disponibilité du cache à vérifier avant une diffusion plus large |
| Dossier complet, bruts et sauvegardes | 252 fichiers bruts suivis au moment de l’[audit](../AUDIT_INDEPENDANT/evidence/diffusion.json), données transformées, sources anciennes, graphiques, journaux, captures, sauvegarde Neo4j et configuration locale | Exclus des deux lots minimaux. Droits de redistribution du dépôt complet non établis. Traiter les sauvegardes et journaux comme privés. Aucune conclusion juridique à partir de l’absence d’une licence racine |

La démonstration minimale établit une réplication locale sous Windows. Elle ne démontre ni une construction complète sur machine vierge sans cache ni la réutilisation libre des données. Les images sont nommées par version et les dépendances ne sont verrouillées pour l’instant que pour le lot interne.
