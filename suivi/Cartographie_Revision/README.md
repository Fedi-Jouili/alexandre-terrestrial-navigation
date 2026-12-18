# Révision de la page Cartographie (18 décembre 2026)

Projet « Aide à la navigation terrestre par la recherche opérationnelle », Fedi Jouili, 2ᵉ année, groupe A, ESSAI.
Demande : « Correction et amélioration professionnelle de la cartographie du dashboard ».

## 1. L'erreur `AttributeError: … 'cible_du_clic'`

**Cause exacte.** La fonction existait bien dans `dashboard/components/cartes.py`, et le conteneur voyait le bon fichier
(empreintes identiques). L'erreur venait d'un serveur Streamlit démarré **avant** l'ajout de la fonction :
- Streamlit relit le fichier de la *page* à chaque exécution, mais garde les *modules* importés dans `sys.modules` ;
- la page récente (ligne 236 : `C.cible_du_clic(pts)`) s'exécutait donc avec l'ancien `cartes.py` ;
- la surveillance des fichiers de Streamlit ne protège pas :
  - elle est désactivée dans le conteneur (`STREAMLIT_SERVER_FILE_WATCHER_TYPE=none`) ;
  - active, elle retire le module de `sys.modules`, mais l'ancien objet reste attribut du paquet, et
    `from dashboard.components import cartes` le renvoie.

Le serveur en cause était vraisemblablement le processus local qui occupait le port 8501 depuis le 17/12 à 10 h 42 ;
`cartes.py` a été modifié à 17 h 24.

**Preuve.** Reproduction exacte sur une copie minimale hors projet, avec la même structure et le même import, et les
deux réglages de surveillance (`scripts/repro_stale_run.py`). Le message et la trace sont identiques, et le texte
rendu montre la cause : « PAGE VERSION 2 : version 1 de cartes.py ». Voir
`evidence/reproduction_attributeerror_origine.json`.

**Correctif** (`dashboard/rechargement.py`, appelé par `dashboard/app.py` avant tout import du projet) :
- au chargement des modules du projet, leur signature (date, taille) est relevée ;
- au début de chaque exécution, si un fichier a changé, ou si un module a disparu de `sys.modules`, tous les modules
  du projet sont retirés, avec leur attribut sur le paquet parent ;
- au premier appel d'un processus, les modules modifiés depuis le démarrage du serveur sont rechargés ;
- le rechargement est signalé dans la barre latérale.

Rien n'est masqué : aucun `try/except` n'entoure l'appel.

**Vérification.**
- La reproduction avec correctif s'exécute sans erreur : « version 2 de cartes.py », « cible : cible »
  (`evidence/reproduction_attributeerror_corrige.json`).
- Le conteneur, démarré avant les modifications avec l'ancien module en mémoire, a servi la nouvelle page sans
  redémarrage ni exception (`evidence/verif_conteneur_sans_redemarrage.json`).
- 6 tests verrouillent le mécanisme (`dashboard/tests/test_cartographie_revision.py`).
- 8 clics réels sur la carte ouvrent leur fiche (§ 5).

## 2. Carte historique : avant / après

Mesures dans le navigateur, sur le conteneur de soutenance (carte de 700 px de haut). La « part du cadre » est la
surface du rectangle englobant les objets cliquables, rapportée au cadre. La « largeur occupée » est la part de la
largeur de la carte couverte par les épisodes, de Siwa à l'Hyphase.

| Mesure | Avant (1 280 / 1 920 px) | Après (1 280 / 1 920 px) |
|---|---|---|
| Largeur de la carte | 820 / 1 190 px | 820 / 1 190 px (option 900 px de haut, plein écran) |
| Zoom | 3,25 / 3,25 (fixe) | 3,34 / 3,88 (adapté à la largeur réelle) |
| Largeur occupée par les épisodes | 82 % / 57 % | 88 % / 88 % |
| Part du cadre occupée | 0,31 / 0,21 | 0,33 / 0,48 (la campagne forme une bande trois fois plus large que haute) |
| Relief | aucun | relief ombré ou teintes hypsométriques, hors ligne |
| Noms | 14 étiquettes, qui chevauchaient les marqueurs | 70 / 81 étiquettes sur 107, aucune superposition |
| Sens des déplacements | non visible | flèches sur les itinéraires et l'ordre chronologique |
| Numérotation | aucune | n° chronologique dans chaque cercle |
| Clic → fiche | erreur sur l'instance en cause | 8 / 8 clics réels (6 épisodes, une étape, un tronçon) |

Captures : `captures/avant/` (instance du 17/12) et `captures/apres/` (finales, conteneur redémarré).
`captures/essai/` contient les étapes intermédiaires.

**Ce qui a été fait, point par point.**

| Demande | Réalisation |
|---|---|
| Cadrage automatique | maxBounds MapLibre calculé sur les objets affichés (`carte_historique.cadrage`) : la carte zoome jusqu'à tenir dans ce cadre, quelle que soit la largeur ; désactivable |
| Largeur disponible | pleine largeur, option « grande carte » (900 px), bouton plein écran |
| Relief | Natural Earth SR_50M (relief ombré) et HYP_50M_SR_W (teintes hypsométriques), reprojetés **exactement** en Web Mercator (`tools/build_fond_carte.py`), hors ligne |
| Mers, fleuves, régions | mers, fleuves, reliefs et déserts (Natural Earth, `name_fr`) ; 18 grandes régions antiques (AWMC, Barrington Atlas) ; seulement près des lieux de la campagne |
| Périodes | 5 périodes purement chronologiques (334–333 … 325–323), une couleur chacune, filtre par boutons |
| Numérotation | rang chronologique (année, ordre du récit) ; conforme aux relations FOLLOWED_BY (test) ; « 13·25 » à Babylone |
| Sens des déplacements | flèches calculées en Mercator sur chaque segment, du départ vers l'arrivée |
| Légende | tableau explicite sous la carte : chaque symbole, ce qu'il représente, ce qu'il ne prouve pas |
| Infobulles, fiches | survol détaillé ; clic sur épisode, étape, tronçon ou point climatique → fiche ; chronologie numérotée cliquable |
| 5 itinéraires de Neo4j | sélection par boutons ; tronçons dans l'ordre HAS_LEG.ordre ; armée d'Alexandre / corps détachés |
| Filtres chronologiques | périodes, curseur « jusqu'à », types, régions |
| Climat, hydrographie | climat moderne, alertes de chaleur, altitude ; fleuves et lacs ; eaux intérieures AWMC (couche séparée) |
| Incertitudes | halo doré, de taille symbolique (entité étendue, localisation approximative) ; points d'échantillonnage en gris clair |
| Noms sans superposition | numéros toujours ; noms des épisodes sur option ; MapLibre masque les étiquettes qui se chevaucheraient |
| Aucune continuité inventée | un tronçon n'est relié au suivant que si l'arrivée de l'un est le départ de l'autre (test d'une lacune) ; l'ordre chronologique s'interrompt à un épisode non localisé ou masqué (E17 et E19 ne sont jamais reliés) |
| Tracés schématiques | tirets et pointillés, nommés « droites schématiques » dans la légende, les fiches et les limites |

## 3. Résultats de recherche opérationnelle

L'espace expérimental reste distinct, en onglets ; aucune solution n'est projetée sur un lieu réel.
- **Nouvel onglet « Vue d'ensemble des 19 réseaux »**, calculé à l'instant par les solveurs (0,6 s), avec un clic qui
  ouvre le réseau :
  - durée minimale et déficit minimal du scénario de référence ;
  - front de Pareto complet ;
  - même réseau sans contraintes saisonnières ;
  - configuration A (contraintes ignorées par le solveur) rejouée, réalisable ou non.

  Le test `test_vue_d_ensemble_egale_aux_solveurs` compare chaque valeur à `model.etiquetage`.
- **Avant / après une contrainte** : quand le scénario est modifié, la référence (toutes contraintes) est superposée
  en pointillés ardoise, et une phrase compare les deux.
- **Sens de parcours** sur les solutions du réseau détaillé. La géométrie des traces est inchangée, et le test
  « chemin affiché = solveur » passe toujours.

## 4. Bibliothèque cartographique

Plotly (MapLibre) est conservé ; la comparaison avec Folium + streamlit-folium et PyDeck est dans
`documentation/DASHBOARD_GUIDE.md` § 10. Ce choix se justifie ainsi :
- le clic natif est déjà validé ;
- le relief passe par une couche image ;
- les étiquettes ne se chevauchent pas ;
- aucune nouvelle dépendance n'est ajoutée, et l'image Docker est inchangée.

Une limite demeure : les polices des étiquettes sont chargées depuis Internet. Les symboles, le relief et les fiches
fonctionnent hors ligne.

## 5. Vérifications

| Vérification | Résultat | Preuve |
|---|---|---|
| Suite complète | **336 réussis, 0 échec, 0 ignoré** (300 avant ; 36 tests ajoutés, aucun supprimé) | `evidence/pytest_final.log` ; passage de contrôle `evidence/pytest_controle.log` |
| Absence d'AttributeError | aucune exception, à 1 280 et 1 920 px, ni hors connexion | `evidence/validation_navigateur.json` |
| Clics | 8/8 : n° 1, 7, 12, 13 (Babylone), 20, 23, étape Bactra, tronçon PG-1 | idem |
| Zoom (molette) | 3,88 → 5,39 | idem |
| Filtres | période 334–333 : 7 épisodes ; chronologie jusqu'à 331 : 14 ; itinéraire seul : DOC-HK | idem, captures `carto_1920_filtre_334_333`, `_itineraire_hk` |
| Couches et fonds | climat, empire, fond en couleurs : sans exception ; 5 fonds testés | idem, `test_tous_les_fonds_sans_exception` |
| Lisibilité des noms | 70 étiquettes rendues à 1 280 px, 81 à 1 920 px, sur 107 demandées, aucune superposition | idem |
| Solutions abstraites | vue d'ensemble = étiquetage pour les 19 réseaux ; clic → NET-G16-2 ouvert | idem, capture `reseau_1920_ouvert_depuis_vue` |
| Neo4j | « Neo4j 5.26.35 en service : 10 974 nœuds, 38 299 relations » ; base intacte, aucune NetRoute | idem |
| Hors connexion (Neo4j injoignable) | instance locale dédiée (8504, arrêtée ensuite) : avertissements explicites, relief, 2 clics, vue d'ensemble depuis les fichiers | `evidence/validation_hors_connexion.json` |

## 6. Ressources du poster

Dans `results/final/figures/cartographie/`, copiées dans `Poster_Package_Definitive/figures/cartographie/` (PNG
300 dpi, SVG, PDF) :
- `carte_historique_relief` : relief ombré, épisodes numérotés par période, flèches, itinéraires, incertitudes,
  régions antiques et chronologie numérotée ;
- `carte_relief_hydrographie` : teintes hypsométriques, fleuves, lacs et eaux intérieures ;
- `solutions_abstraites_19_reseaux` : comparaison des solutions des solveurs ;
- `figures_carte_poster.json` : provenance, valeurs et empreintes.

Captures de la page réelle, dans `dashboard/screenshots/18_cartographie*.png` puis copiées dans le dossier : page
complète, climat, relief et hydrographie, vue d'ensemble (nouvelle), comparaison, avant Neo4j. La capture « après une
modification dans Neo4j » du 17/12 est conservée : l'onglet n'a pas changé, et la refaire aurait exigé une écriture
dans la base.

Le catalogue des figures et l'archive sont régénérés : 93 fichiers, 34,1 Mo (les cartes à 300 dpi font environ 7,5 Mo
chacune), intégrité OK.

## 7. Données, chiffres et documents mis à jour

- **Données brutes ajoutées** (Natural Earth, domaine public) dans `Data/raw/natural_earth/` : SR_50M, HYP_50M_SR_W,
  geography_marine_polys, geography_regions_polys. Chaque téléchargement est journalisé avec son SHA-256
  (`tools/fetch_natural_earth_relief.py`).
- **Chiffres clés** : l'inventaire passe de 274 à 278 fichiers bruts (373,1 → 489,7 Mo). `results/key_numbers.json`
  est recalculé par `key_numbers.write()` ; seules ces deux valeurs changent (vérifié).
- **Rapport et dossier du poster reconstruits** : 27 pages, 0 erreur, « 278 fichiers », « 336 tests ». Les anciens
  journaux sont archivés (`*_regeneration_300.log`), et les versions antérieures du rapport, des chiffres et de l'archive
  sont dans `sources_avant/`.

## 8. Fichiers

- **Modifiés** (originaux dans `sources_avant/`, avec `SHA256SUMS.txt`) :
  - code : `dashboard/app.py`, `dashboard/components/cartes.py`, `dashboard/pages/p18_cartographie.py`,
    `dashboard/services/cartographie.py`, `tools/build_poster_package_definitive.py` ;
  - documentation : `README.md`, `documentation/DASHBOARD_GUIDE.md`, `suivi/PROJECT_STATUS.md` (§ 17) ;
  - données et produits : `Data/metadata/download_log.csv` (lignes ajoutées), `results/key_numbers.json`,
    `results/final/key_numbers_final.json`, `reports/final/rapport_final.*` ;
  - preuves : journaux de `results/final/evidence/` ;
  - captures : `dashboard/screenshots/18_cartographie*.png` et leurs `captures*.json`.
- **Créés** :
  - `dashboard/rechargement.py`, `src/maps/carte_historique.py` ;
  - outils : `tools/fetch_natural_earth_relief.py`, `tools/build_fond_carte.py`, `tools/export_carte_poster.py` ;
  - tests : `tests/test_carte_historique.py` (15), `dashboard/tests/test_cartographie_revision.py` (21) ;
  - fond de carte : `Data/processed/cartographie/fond/` ;
  - les 4 archives Natural Earth, les 9 fichiers de figures et la capture `18_cartographie_vue_ensemble.png`.
- **Inchangés (vérifié)** :
  - modèles (`src/logistics/`) et protocoles (`experiments/`, empreinte A/B/C `5f969af6…249e0`) ;
  - résultats d'expériences (`results/v2`, `results/v3`, `results/final/summary.json`) ;
  - données traitées existantes, figures du poster existantes.

## 9. Incidents et limites

**Incidents** (de mon fait, consignés) :
- `dashboard/screenshots/captures*.json` du 17/12, des métadonnées de captures, ont été réécrits sans archive. Le
  récapitulatif de la série complète est reconstitué, et la perte est décrite dans
  `captures/avant/dashboard_screenshots_2026-12-17/captures_json_17-12_PERTE_ET_RECONSTITUTION.md`.
- Une commande d'échauffement a refait `01_accueil.png`. Le résultat est identique octet pour octet à la version du
  17/12, qui est en outre archivée.

**Limites restantes** :
- étiquettes dépendantes d'Internet (polices) ;
- deux épisodes très proches (n° 4 et 5, n° 15 et 16) peuvent masquer l'un des numéros, qui reste visible au survol ou
  en zoomant ;
- le cadre englobe épisodes et itinéraires : pour recentrer sur une période, il faut désélectionner les itinéraires
  (expliqué dans l'aide) ;
- le fond est la géographie physique actuelle ;
- certains noms Natural Earth n'existent qu'en anglais (« Asir Mountains ») ;
- le rapport n'a pas été réécrit pour décrire la nouvelle carte : seuls ses chiffres sont à jour.
