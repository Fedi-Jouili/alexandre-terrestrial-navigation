# 14 — Validation du dashboard

> Date : 2026-12-12. Objet : le dashboard Streamlit (`dashboard/`) et son déploiement Docker.
> Ce fichier complète `14_RO_Recentrage.md`, qui est conservé : même numéro, sujet différent.
> Règle suivie : un point n'est « vérifié » que s'il a été contrôlé par un test, une capture ou un recalcul.

## 1. Périmètre et environnement

- 11 pages, réparties en 4 sections (Le sujet ; Modèle et graphe ; Résultats ; La réponse), et 2 modes
  (Présentation, Exploration).
- Streamlit 1.68.0, Plotly 7.2.0, Python 3.14.2. Navigateur de contrôle : Microsoft Edge sans fenêtre, piloté par
  le protocole DevTools.
- Deux modes de service vérifiés :
  - local, avec `streamlit run dashboard/app.py` ;
  - Docker, avec `docker compose up -d` : image `ro-alexandre-dashboard:1.0`, Neo4j joint par
    `bolt://neo4j:7687`.

## 2. Tests fonctionnels

`dashboard/tests/test_dashboard.py` : **38 tests, 38 réussis** (39 s).

| Groupe | Tests | Ce qui est vérifié |
|---|---|---|
| Pages | 23 | les 11 pages s'exécutent sans exception dans les deux modes, chacune avec un seul titre et sans donnée manquante ; la page par défaut est l'Accueil ; le sélecteur de mode et la mention « aucun lieu réel n'est classé » sont dans la barre latérale |
| Modes | 1 | le mode Exploration ajoute des contrôles (filtres E1) et le signale comme descriptif |
| Neo4j en service | 2 | message « en service » et résultats calculés sur la base ; client : requêtes et sous-graphe borné |
| **Neo4j indisponible** | 1 | avec une adresse injoignable : erreur explicite, aucun message de succès, explorateur désactivé, résultats issus de l'export daté et présentés comme tels, barre latérale « Neo4j indisponible » |
| Sécurité du client | 1 | `subgraph` refuse un libellé hors liste (tentative d'injection) et une profondeur non autorisée |
| Laboratoire | 5 | résultats connus du graphe jouet : w = (0 ; 0 ; 1) → 0-1-2-3-4 ; budgets b_D = 6 → 0-2-3-4, non supporté ; aires 21,3 / 5,5 / 0 / 73,2 %, de somme 1 ; la somme pondérée tombe toujours dans sa région ; verdicts sous incertitude ; intersection de régions décroissante ; instances bornées à 600 chemins |
| Données | 4 | 30 fichiers définitifs présents, aucun lu dans `archive_v1` ; cohérence des chargeurs (25 événements dont 24 localisés, 1 440 instances E2, 720 + 120 instances E1, 1 680 résolutions PLNE, 12 conditions dont 0 disponible) ; un fichier absent produit un avertissement, pas un plantage ni un zéro ; bibliographie sans syntaxe BibTeX |

Suite complète du projet : **126 tests réussis** (88 du projet et 38 du dashboard), dans l'environnement du
projet (`results/v2/validation/pytest_final_dashboard.log`). Ils réussissent aussi dans un **environnement neuf**
(`results/v2/validation/environnement_neuf_final.txt`).

## 3. Vérification visuelle

Outil : `tools/dashboard_screenshots.py`. Il attend la fin réelle du rendu (script Streamlit terminé, plus de
squelette de chargement, chaque graphique Plotly dessiné, hauteur stable), agrandit la fenêtre à la hauteur du
contenu, puis capture la page. Il signale « ERREUR AFFICHÉE » si la page montre une exception.

Ce que l'outil a lui-même révélé :

- une première capture prise trop tôt ne montrait que le squelette de chargement, d'où l'attente du rendu ;
- la page d'accueil est servie à la racine `/` : Streamlit ignore l'`url_path` de la page par défaut ;
- l'outil a détecté une erreur (module non rechargé par le serveur) et l'a signalée au lieu d'écrire une image
  trompeuse.

Captures dans `dashboard/screenshots/` :

| Série | Contenu |
|---|---|
| racine | 11 pages en mode Présentation, à 1 600 px, servies par Docker |
| `*_exploration.png` | 11 pages en mode Exploration |
| `docker/` | Accueil, Neo4j et E2 servies par le conteneur |
| `largeur_1280/` | 3 pages à 1 280 px de large |
| fichiers `captures*.json` | état de chaque page : titre, nombre de graphiques dessinés, hauteur, erreurs |

### Défauts trouvés à l'inspection et corrigés

Chaque correction a été vérifiée sur une nouvelle capture.

| Page | Défaut constaté | Correction |
|---|---|---|
| toutes | `**gras**` et `` `code` `` affichés en clair dans les encadrés (HTML) | conversion Markdown → HTML dans le composant commun (`layout.inline_md`) |
| toutes | points décimaux (« 0.34 », « 25.0% ») au lieu de virgules | séparateurs français dans le gabarit Plotly (`separators=", "`) ; `L.fr` et `L.pct` dans les textes et tableaux |
| Accueil | cartes de chiffres de hauteurs inégales, ligne « Source » collée | hauteur minimale et marge |
| Contexte | chronologie colorée par type sans légende ; dernier libellé (« Retour à Babylone ») coupé | une série par type, avec légende ; libellés hors zone autorisés, axe élargi |
| Contexte | numéros superposés (Babylone 13 et 25, Opis 24 ; 15 et 16 ; 19 et 20) | numéros regroupés par lieu (« 13, 25 ») et libellés voisins écartés à gauche et à droite |
| Contexte | entités non ponctuelles (fleuves, peuple, région, col) dessinées comme des villes (P2-08) | symbole losange et légende « point représentatif » pour les 6 épisodes concernés |
| Neo4j | schéma illisible (disposition automatique, étiquettes superposées) | disposition fixe (chaîne de provenance en haut, récit et lieux en bas), relations parallèles fusionnées, relations internes listées sous le schéma |
| Neo4j | tableau de provenance avec lignes vides et « None » ; noms tronqués sans signe | hauteur automatique, « — » pour une citation absente, troncature à 40 caractères avec « … » |
| Neo4j | liste des contrôles de validation écrite à la main ; elle citait l'idempotence, absente du dernier rapport | liste dérivée du rapport ; validation relancée avec `--reimport` (idempotence vérifiée) |
| Modélisation | « $r$ » brut dans un encadré | texte simple |
| E1 | graduations logarithmiques illisibles (« 5, 2, 0.1, 2, 5… ») | graduations 1-2-5 ou décennales, libellées en français (« 0,1 ms », « 1 s », « 1 000 ») |
| E1 | valeurs p affichées « 0.0000000000000000000000001 » | « < 0,001 » ; rapports de cotes et IC à deux décimales |
| E1 | légendes portant les noms de colonnes (« methode, problem ») | libellés français |
| E1 | barres OP-CD invisibles | ce sont de vrais zéros (écart médian nul) : valeurs affichées sur les barres et explication calculée dans l'encadré |
| E2 | axe du graphique des rapports de vraisemblance étiré jusqu'à 10^144 | cause : sur un axe log, Plotly place les annotations en log10 (« 150 » interprété comme 10^150) ; annotations placées en log10(seuil), axe borné, étiquettes des seuils dans la marge |
| E2 | légende superposée au titre ; « Après 1 décision(s) » | légende dans la marge ; accord singulier/pluriel calculé |
| E2, Testabilité | tableaux tronqués : remarques coupées, colonne « conclusion » invisible | tableaux Markdown complets, renvoyés à la ligne |
| Testabilité | axe des effectifs gradué par 0,5 ; « C-seg » coupé sur deux lignes ; « segment(s) » | graduation entière ; trait d'union insécable ; accord calculé |
| Conclusions | bibliographie avec « Micha\l », « 16.66--17 », auteurs tronqués | décodage BibTeX ; liste lisible avec liens DOI |
| Conclusions | deux références fausses (P3-01) | `references.bib` corrigé d'après Crossref et DataCite (original archivé) |
| E2, Incertitude, E1, Conclusions | nombres et verdicts écrits à la main (« H2a confirmée », « 6 tests », « 990 instances », « 8 à 14 sommets », « 4 chemins N, 2 D », « n ≤ 14 ») | tous dérivés des fichiers : p de Holm et sens de l'effet pour les verdicts, effectifs comptés |
| E2 (1 280 px) | titre et axe d'un graphique coupés en colonne étroite | titres raccourcis |
| Docker | Streamlit interrogeait un service externe au démarrage pour afficher l'« External URL » (adresse IP publique) | `browser.serverAddress = "localhost"` : plus aucun appel sortant, seule l'adresse locale est affichée |
| Docker | surveillance des fichiers par scrutation du projet monté (WSL) | surveillance désactivée dans le conteneur (`STREAMLIT_SERVER_FILE_WATCHER_TYPE=none`) |

### Lisibilité et contraste

- Palette du projet : bleu nuit #142C3D (texte, barre latérale), or #B39457, parchemin #F5F0E6, vert #346B5B,
  brique #973E35. Texte bleu nuit sur fond parchemin clair ; barre latérale en texte clair sur bleu nuit.
- Aucun graphique coupé, aucun débordement horizontal à 1 600 et 1 280 px.
- Non testé : écrans de moins de 1 280 px et mobiles.

## 4. Vérification scientifique des chiffres affichés

Outil : `tools/verify_dashboard_numbers.py`. Il recalcule chaque chiffre clé **indépendamment du code du
dashboard**, à partir de :

- `e1_raw.jsonl`, résultats bruts d'E1 ;
- `instances_flat.csv`, une ligne par instance d'E2 ;
- les CSV historiques ;
- la base Neo4j.

Il cherche ensuite la valeur, au format français, dans le texte réellement affiché par chaque page (exécution
AppTest).

**Résultat : 44 chiffres sur 44 retrouvés tels quels** (`results/v2/validation/dashboard_numbers.json`). Exemples :

| Chiffre affiché | Recalcul indépendant |
|---|---|
| 21,8 % (glouton, OP-C non trivial) ; 41,7 % (recuit) | succès par instance dans `e1_raw.jsonl`, bloc principal, PLNE optimal |
| 17,9 % et 35,3 % d'instances triviales | `e1_raw.jsonl` |
| LR médian 5,6 (contre R1) et 2,3 (contre R2) | médiane de β_OWS/α par instance dans `instances_flat.csv` |
| 1,29 (H2c) ; 75,3 % (myope efficace) ; 38,3 % (H2d) | médiane de β_OWS/β_MY ; moyenne de β_MY ; moyenne de 1 − β_EPS(T-WS) |
| −0,183 (H2b) | moyenne de α_R1 − α_R2 sur le bloc principal |
| 75,0 % de chemins efficaces non supportés | dimensions des régions, et contrôle par Σ(n_eff − n_supporté) / Σ n_eff |
| 0 condition disponible sur 12 ; 1 segment sur 24 | `availability_matrix.csv`, `segment_information_coverage.csv` |
| 9 627 nœuds, 34 016 relations | base Neo4j en service |

Concordance avec les résultats audités (`suivi/Audit/11_DM2_Experimental_Results.md`) : les valeurs 5,63, 1,29,
38,3 %, 1 101 et 21,8 % y figurent à l'identique.

## 5. Déploiement Docker

| Contrôle | Résultat |
|---|---|
| Construction | `docker compose build dashboard` : image de 250 Mo (Python 3.14.2-slim et 8 dépendances épinglées) |
| Santé | conteneur `healthy` (point `/_stcore/health`), démarré après Neo4j sain |
| Connexion à Neo4j | `bolt://neo4j:7687` par le réseau Compose ; la page Neo4j affiche la base en service (capture `docker/04_neo4j.png`) |
| Utilisateur | uid 10001, non-root |
| Montage | `/app` en lecture seule : une écriture est refusée (« Read-only file system ») |
| Secret | mot de passe transmis par variable d'environnement ; jamais dans l'image, ni dans les journaux ou les captures |
| Port | publié sur 127.0.0.1:8501 seulement |
| Mémoire | 227 Mio utilisés, sur 1 Gio autorisé |
| Captures | les 11 pages servies par le conteneur, sans erreur |

## 6. Comportement sans Neo4j

Vérifié par le test « Neo4j indisponible » et par l'usage réel : pendant la sauvegarde de la base, le service a
été arrêté deux fois. Le dashboard affiche alors :

- une erreur explicite, avec la commande de démarrage ;
- les résultats de la dernière validation, datés ;
- l'explorateur désactivé ;
- « Neo4j indisponible » dans la barre latérale.

Il se reconnecte seul : nouvel essai toutes les 20 s.

## 7. Limites connues

- Les curseurs Streamlit affichent leur valeur avec un point décimal (« 0.15 ») : c'est une limite du composant.
- Les titres Pleiades sont en anglais ou en latin (« Babylon ») : ce sont des données de source, conservées
  telles quelles.
- En mode Exploration, certains tableaux gardent les noms de colonnes des fichiers (`portee`, `cout_partiel_n`).
- Le dashboard n'a pas d'authentification propre : il n'est accessible que depuis la machine.
- La lisibilité n'a été contrôlée qu'à 1 600 et 1 280 px, avec Edge.

## 8. Ajout : page « Atlas de la campagne » (2026-12-12, après la validation)

Demande de l'utilisateur : « il manque des cartes des territoires d'Alexandre ». Douzième page, placée après
« Contexte historique ».

| Élément | Contenu et vérification |
|---|---|
| Données | trois couches de l'AWMC (licence ODbL 1.0, d'après le Barrington Atlas), téléchargées par `tools/fetch_awmc_territories.py` dans `Data/raw/awmc/` et consignées avec leur SHA-256 dans `download_log.csv` ; aucun fichier brut existant modifié |
| Traitement | `src/preprocessing/territories.py` : emprises (coordonnées arrondies à 0,001°) ; noms de régions et de peuples datés par Pleiades (attestés à une période classique, achéménide ou hellénistique ; les noms non datés, codés 0.0 dans la couche, sont écartés) ; contrôle de cohérence des lieux d'épisodes |
| Carte 1 | emprises des empires perse et d'Alexandre, noms de régions attestés avant 330 (les noms attestés seulement après 330, comme la Galatie, n'apparaissent qu'en mode Exploration et en italique), épisodes numérotés |
| Carte 2 | épisodes année par année (curseur), sans trait entre les lieux |
| Carte 3 | nombre de valeurs chiffrées rattachées à chaque épisode dans les passages lus |
| Contrôle | 20 des 24 lieux d'épisodes localisés (Pleiades) tombent dans l'emprise AWMC de l'empire d'Alexandre ; Tyr est à 0,5 km du trait de côte simplifié (c'était une île, Arrien, Anab. 2.18) ; l'Hydaspe, les Malles et l'Hyphase sont à l'est de la limite tracée |
| Tests | 5 tests ajoutés (page dans les deux modes, aucune carte ne trace de ligne entre des lieux, couches valides, aucun nom non daté, anachronisme exclu par défaut) ; 43 tests du dashboard réussis |
| Inspection | captures `02b_atlas.png` et `02b_atlas_exploration.png`. Défauts corrigés : noms superposés aux marqueurs (décalage automatique), noms des épisodes illisibles sur la carte annuelle (numéros seuls), phrase écrite à la main contredite par les données (supprimée), fenêtre « Page not found » au premier chargement après un redémarrage (préchauffage ajouté à l'outil de capture) |

Limites : les emprises sont des reconstructions modernes, sans date de référence dans les fichiers. Certains noms de
l'atlas sont homonymes : « Assyria » au bord de la mer Noire est la Leukosyria, et la fiche Pleiades s'affiche au
survol. Le fond de carte est moderne.

