# 1. Rapport des corrections

**Référence** : registre de 36 problèmes de `suivi/Dashboard_Evaluation/09_Issues_Register.csv`.

**Principe** :
- ni les modèles de recherche opérationnelle, ni les expériences, ni les données, ni les protocoles gelés ne sont modifiés ;
- les sources ont été archivées avant toute modification (`evidence/sources_avant_corrections/`, 92 fichiers, empreintes
  SHA-256), car le dossier RO n'est pas suivi par git ;
- aucun commit ni aucune publication.

**Bilan** : 6 fichiers créés, 27 modifiés, dont `suivi/PROJECT_STATUS.md` (liste exacte : `evidence/fichiers_modifies.txt`). Sur 36 problèmes :
- 29 corrigés ;
- 1 corrigé avec une limite ;
- 5 partiellement corrigés, avec justification ;
- 1 documenté (pas une anomalie).

Les 3 problèmes critiques et les 10 importants sont tous corrigés.

## 1.1 Phase 1 — Corrections critiques

### D-02 — Les contraintes sont conservées au changement de réseau
- **Cause** : le sélecteur « contraintes actives » avait une clé unique (`cons_x`) pour tous les réseaux. Au changement de
  réseau, ses valeurs (K-FERM, K-NEIGE) n'existaient pas dans le nouveau réseau ; Streamlit les retirait, et toutes les
  contraintes se retrouvaient désactivées sans avertissement.
- **Correction** ([p18_cartographie.py](../dashboard/pages/p18_cartographie.py)) :
  - une clé par réseau (`cons_x_{réseau}`) ;
  - par défaut, toutes les contraintes du scénario de référence sont actives ;
  - trois bandeaux distinguent le « scénario de référence », le « scénario modifié » (contraintes désactivées, nommées)
    et l'« information incomplète (configuration A) » ; dans ce dernier cas, le sélecteur est grisé ;
  - le point du front de Pareto a aussi sa clé propre au réseau.
- **Vérification** :
  - **depuis le menu** : NET-INCOMPATIBLE est déclaré « Infaisabilité démontrée », avec ses causes, exactement comme à
    l'ouverture directe ;
  - **allers-retours entre réseaux** : les contraintes de chaque réseau sont conservées ;
  - **3 tests** d'interface.

### D-03 — Infaisabilité et interruption du solveur sont distinguées
- **Taxonomie unique** ([statuts.py](../src/logistics/statuts.py)) : solution optimale ; solution faisable sans preuve
  d'optimalité ; infaisabilité démontrée ; limite de temps atteinte ; calcul interrompu ; erreur de résolution ; résultat
  indéterminé. Seule « infaisabilité démontrée » autorise une explication d'infaisabilité.
- **PLNE** ([model.py](../src/logistics/model.py)) :
  - nouvelle option `detail=True`, qui rend la solution trouvée avant la limite (« faisable ») et distingue limite de
    temps, erreur et infaisabilité ;
  - **le comportement par défaut est inchangé** : les protocoles A/B/C et le banc d'essai l'utilisent, et un test le
    vérifie.
- **Résolution** ([resolution.py](../src/logistics/resolution.py)) :
  - l'étiquetage (exact) est la méthode principale ;
  - la PLNE sert de contrôle indépendant, comparé à l'étiquetage (accord, désaccord, ou « non comparable » si elle n'a
    pas conclu).
- **Pages** : Aide à la décision et Cartographie affichent le statut, et la solution exacte de l'étiquetage quand la PLNE
  ne conclut pas.
- **Vérification** :
  - **NET-G20-1, janvier** : « PLNE : limite de temps atteinte, aucune solution trouvée. Ce n'est pas une preuve
    d'infaisabilité. Référence (étiquetage) : jour 76, 19 jours sans eau — comparaison impossible » ;
  - **tests** : 19 tests de statuts et 3 tests d'interface (dont une PLNE simulée à la limite de temps).

### D-01 — Accueil et Conclusions répondent à la problématique du couplage
- **Accueil** ([p01_accueil.py](../dashboard/pages/p01_accueil.py)), dans l'ordre :
  - problématique en tête ;
  - trois blocs : problème étudié, objectif d'aide à la décision, adaptation terrestre (correspondance des concepts) ;
  - chaîne visuelle Neo4j → Cypher → Python → solveurs → tableau de bord → aide à la décision ;
  - deux volets (expérimental, historique) ;
  - tableau des modèles M1, front, M2 et M3 ;
  - résultats vérifiés lus dans les fichiers gelés ;
  - un seul parcours recommandé ;
  - la question de testabilité, dans une section repliable « complémentaire ».
- **Conclusions** ([p11_conclusions.py](../dashboard/pages/p11_conclusions.py)) :
  - réponse explicite à la problématique ;
  - tableau question → résultat → lecture : concordance Neo4j/fichiers, contraintes manquantes, mise à jour dynamique,
    multicritère, scénarios, fiabilité ;
  - valeur ajoutée de Neo4j et limites scientifiques ;
  - la non-testabilité devient une contribution complémentaire.
- **Aucun chiffre écrit à la main** : fronts et sensibilité sont recalculés à l'affichage, les autres valeurs sont lues
  dans les résultats gelés.

## 1.2 Phase 2 — Fiabilité des résultats affichés

- **D-06** ([logistics.py](../dashboard/services/logistics.py), `ravitaillement`) : le modèle des dépôts (M2, M3) n'est
  résolu que sur un itinéraire où seule l'autonomie en vivres manque. Ailleurs, « non applicable » est affiché, avec la
  raison : fermeture, arc plus long que la capacité, horizon ou ε. NET-INCOMPATIBLE donne désormais « non applicable »
  pour ses deux itinéraires.
- **D-07** (`admissibilite`, `compromis`) : Pareto et support sont calculés sur les seuls itinéraires admissibles. Les
  inadmissibles sont tracés en croix, avec leur motif.
- **D-16** : le tableau de comparaison ajoute « réalisable sous les vraies contraintes (rejeu) » et « arrivée réelle ».
- **Vérification transversale (§8)** :
  - **valeurs absentes** : un seul motif « absent → 0 » trouvé, dans l'Atlas (distance à la limite de l'empire) ; il
    est corrigé en « non calculée ». Les autres `fillna(0)` sont des comptages, donc légitimes.
  - **résultats périmés** : les contrôles PLNE sont rangés par empreinte des données et des paramètres, donc jamais
    réaffichés pour un autre scénario.
  - **statuts** : l'étiquetage est exact, la PLNE a des statuts détaillés.
  - **indicateurs** : aucun n'est calculé sur un résultat inexistant ; « — » partout où il n'y a pas de solution.

## 1.3 Phase 3 — Navigation (D-04)

- [app.py](../dashboard/app.py) : 6 groupes, toutes les pages visibles (`expanded=True`), aucun « View more ».
- Les 18 pages existantes sont réutilisées ; aucune n'est supprimée.

| Groupe | Pages |
|---|---|
| Présentation | Accueil et problématique ; Fiche du système de déplacement |
| Navigation et environnement | Cartographie et trajectoires ; Climat, étapes et ressources |
| Recherche opérationnelle | Modèles mathématiques (M1, M2, M3) ; Aide à la décision et scénarios ; Optimisation multicritère (laboratoire) ; Sensibilité et incertitude |
| Graphe de connaissances | Neo4j et Cypher ; Couplage et mise à jour dynamique |
| Validation et conclusions | Résultats expérimentaux (E1) ; Données et qualité ; Conclusions |
| Études complémentaires | Optimisation inverse (E2) ; Testabilité historique ; Contexte historique ; Atlas ; Analyse documentaire des épisodes |

## 1.4 Phase 4 — Visibilité de la recherche opérationnelle

- **D-05** ([p05_modelisation.py](../dashboard/pages/p05_modelisation.py)) :
  - tableau des données communes et de leur origine dans Neo4j ;
  - onglets M1, front, M2, M3, chacun avec problème, ensembles, paramètres, variables, objectif, contraintes, méthode,
    résultat recalculé, interprétation et limites ;
  - équations LaTeX conformes au rapport définitif ;
  - démonstration d'exactitude de l'étiquetage en section repliable ;
  - modèle P/D/C en onglet complémentaire.
- **D-09** ([p04_graphe_neo4j.py](../dashboard/pages/p04_graphe_neo4j.py)) :
  - correspondance avec les comptes réels (Ship → Army (1) / NetVehicle (19), Port → Place / NetNode, Route, Leg,
    WeatherZone, Regulation → Constraint / NetConstraint, « contraintes physiques et saisonnières, pas des règles
    juridiques ») ; Ship, Port et Regulation sont signalés comme concepts, non comme étiquettes ;
  - 5 relations dénombrées par paire ; deux schémas fixes et lisibles ;
  - sous-graphe interactif d'un réseau (propriétés au survol ; onglets propriétés, relations et contraintes,
    provenance, requêtes) ;
  - tableau « de la requête Cypher aux paramètres du modèle » (τ par arc et par mois) ;
  - l'exploration de provenance historique et les 35 requêtes sont conservées.

## 1.5 Phase 5 — Cartographie et visualisations

- **D-08** : diagnostic, correctif et validation (clics suivants tous pris en compte ; premier clic après chargement : 6 sur 8, limite signalée) dans
  `evidence/validation_clics_carte.md`. Les fiches couvrent épisode, étape d'itinéraire, tronçon et point climatique, et
  signalent les absences (« non documenté », « non disponible », « non calculée »).
- **D-11** : 5 onglets, carte pleine largeur de 720 px de haut. Largeur mesurée : 820 px à 1 280 px, 1 140 px à 1 600 px,
  1 190 px à 1 920 px (contre 423 px à 1 280 px avant).
- **Solutions sur réseaux abstraits (§14)** :
  - attente annoncée et annotée, arcs fermés visibles par-dessus les chemins (D-15) ;
  - légende corrigée (D-14) ; palette commune aux deux pages (D-21) ;
  - lecture du compromis (D-22) ; contrôles automatiques de cohérence conservés.
  - Aucune solution n'est projetée sur la carte historique.

## 1.6 Phase 6 — Performance et stabilité

- **D-13** : la PLNE ne s'exécute que sur un bouton.
  - indicateur `st.status` pendant le calcul ;
  - limite interactive de 30 s, déclarée (le protocole expérimental gelé reste à 120 s) ;
  - cache par contenu et paramètres ;
  - solution exacte de l'étiquetage affichée immédiatement.
- **D-12** :
  - **diagnostic** : PID 9632, `streamlit run dashboard\app.py --server.port 8501`, lancé le 17/12 à 10 h 42, hors
    Docker. Il occupe 127.0.0.1:8501, et le conteneur n'avait aucun port publié.
  - **correctif** :
    - port de l'hôte paramétrable (`RO_DASHBOARD_PORT`, 8501 par défaut) ;
    - conteneur recréé sur 127.0.0.1:8502, après archivage de sa configuration (`docker_inspect_dashboard_avant.json`) ;
    - instance et version affichées dans la barre latérale (« Instance : Docker (conteneur ro-alexandre-dashboard) ·
      version 2026-12-17 ») ;
    - README et guide mis à jour.
  - **Neo4j** n'a pas été recréé (même identifiant, même heure de démarrage).
  - **Le processus tiers n'a pas été arrêté.**
  - **Suite, 18/12** : ce processus n'existait plus (terminé sans intervention) ; avec l'accord de l'auteur, le
    conteneur a été recréé sur 127.0.0.1:8501, sa configuration par défaut (voir §1.10).

## 1.7 Phase 7 — Design et pédagogie

- **Contrastes (D-36)** : gris des textes secondaires #4F5D6B (6,37:1 sur le fond) ; texte bleu nuit sur les badges or
  (5,0:1).
- **Formats français homogènes (D-29)** sur les pages de décision ; plus aucune structure Python brute.
- **Libellés** : placeholders en français (D-28) ; libellés raccourcis (D-30) ; problématique définitive (D-31).
- **Corrections ponctuelles** : renvoi corrigé (D-24) ; exemple 2 correctement nommé (D-17) ; carte de la page Logistique
  lisible (D-19) ; libellés de la carte de chaleur sur deux lignes (D-32).
- **Les six questions pédagogiques** (problème, données, modèle, résultat, interprétation, décision) structurent
  désormais les pages Aide à la décision (« 1. Le problème posé au solveur », synthèse pour la décision) et Modèles.

## 1.8 Phase 8 — Problèmes recommandés et facultatifs non entièrement corrigés

| ID | Décision | Justification |
|---|---|---|
| D-18 | partiel : Contexte et Atlas déplacés en « Études complémentaires », non fusionnés | Contenus validés et distincts (chronologie, atlas savant) ; une fusion réécrirait des pages sans gain pour le sujet ; le parcours principal n'a plus qu'une carte |
| D-23 | partiel : pages principales en onglets ; Testabilité (9 000 px) et E2 inchangées | Pages complémentaires, hors parcours de soutenance ; leur restructuration serait une refonte sans valeur pour la problématique |
| D-27 | partiel : carte élargie, anneaux climatiques visibles | Deux barres de couleur subsistent si climat et altitude sont actifs ensemble : choix laissé à l'utilisateur |
| D-28 | partiel | Les infobulles internes de Streamlit (« Remove ») ne sont pas modifiables sans composant personnalisé |
| D-30 | partiel | Puces tronquées par Streamlit quand de nombreux éléments sont choisis |
| D-34 | documenté | La version compte les écritures dans le graphe : ce n'est pas une anomalie, c'est expliqué à l'écran |

## 1.9 Ce qui n'a pas été modifié (vérifié)

- **Aucun fichier modifié** dans `results/`, `Data/`, `experiments/`, `neo4j/`, `reports/` ou `notebooks/` depuis le
  début de la mission (vérification par date de modification).
- **Protocole A/B/C** : empreinte inchangée (`5f969af6…`).
- **Modèles** : seule `model.plne` a reçu une option facultative (`detail`), dont la valeur par défaut reproduit
  exactement le comportement d'origine.
- **Neo4j** : 10 974 nœuds, 38 299 relations, aucune fermeture résiduelle sur NET-DYN (voir `06_Test_Results.md`).

Ces constats valent pour la mission de correction. La régénération demandée ensuite a modifié des fichiers de
`reports/` et `results/final/`, décrits au §1.10.

## 1.10 Après la mission : rapport et poster régénérés avec 300 tests (17 et 18/12)

Demande : « régénère le rapport et le poster avec 300 tests ». Tout ce qui est remplacé est archivé avant.

- **Textes** :
  - gabarit du rapport : chapitre « Tableau de bord » et section cartographique décrivent la version corrigée ;
  - constructeur du poster : titres des captures et texte `09_Dashboard.md` ;
  - outil de capture : option `--onglet`.

  Originaux dans `evidence/sources_avant_corrections/`.
- **Captures** : 43 anciennes archivées dans `dashboard/screenshots/archive_avant_corrections_2026-12-17/` ; 23 refaites
  sur le conteneur Docker.
- **Journal officiel des tests** : 300 réussis, 0 échec, 0 ignoré ; l'ancien (255) est archivé sous
  `results/final/evidence/pytest_final_cartographie_255.log`.
- **Constructions** :
  - rapport de 27 pages, 0 erreur ;
  - dossier du poster de 83 fichiers, archive de 9,6 Mo vérifiée ;
  - chiffres clés à 300 tests (`results/final/key_numbers_final.json`).
- **Sécurité** : deux fichiers d'inspection Docker de `evidence/` contenaient le mot de passe de Neo4j en clair. Il y est
  désormais masqué.

Détails et passage de contrôle : `06_Test_Results.md` §6.5.
