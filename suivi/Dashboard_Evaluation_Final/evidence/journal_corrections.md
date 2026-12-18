# Journal des corrections (mission « Correction finale du dashboard »)

Début : 17 décembre 2026. Sources archivées avant toute modification :
`evidence/sources_avant_corrections/` (92 fichiers, SHA256SUMS.txt).
RO n'est pas suivi par git (dépôt englobant `C:/Users/MSI`) : l'archive sert de référence pour les différences.

## Plan (ordre de travail)

- A. Statuts de résolution : `src/logistics/statuts.py` (nouveau), `lm.plne(..., detail=True)` opt-in (comportement par
  défaut inchangé, donc protocoles gelés intacts).
- B. Cartographie (p18) : clé des contraintes par réseau + bandeau (D-02), statuts (D-03), clic sur la carte (D-08),
  onglets et carte pleine largeur (D-11), PLNE sur bouton (D-13), légende (D-14), attente (D-15), surcharge (D-27).
- C. Aide à la décision (p16) : statuts, PLNE sur bouton, compromis admissibles (D-07), dépôts applicables (D-06),
  rejeu dans le tableau (D-16), palette commune (D-21), lecture du front (D-22), explication (D-25), contraintes
  actives contre informatives (D-26), bouton NetRoute en Exploration (D-35).
- D. Navigation (D-04) ; identification de l'instance (D-12).
- E. Accueil et Conclusions (D-01, D-10, D-31).
- F. Modèles M1, M2, M3 (D-05).
- G. Graphe Neo4j (D-09, D-26).
- H. Fiche (D-24), Logistique (D-19), Couplage (D-17, D-29), thème (D-36).
- I. compose.yaml, README, pytest.ini (D-12, D-33).
- J. Tests ; suite complète.
- K. Navigateur : les deux modes Neo4j, captures nouvelles.
- L. Livrables `suivi/Dashboard_Evaluation_Final/`.

## Invariants des tests existants à respecter

- p16 : `at.selectbox[0]` = réseau ; tableau avec colonne « indicateur », lignes dont « itinéraire » ; tableau « étape »
  dont la 1ʳᵉ ligne a l'état « réussie ».
- p18 : carte scattermap sans mode « lines » ; couches en tirets ; figures non cartographiques = traces `scatter`
  seulement ; clé `annee_max` ; trace « épisodes datés… » ; trace rouge « durée minimale… » (#C62828).
- p02, p12, p15 : au moins une trace scattergeo, aucune en « lines ».
- Accueil : titre commençant par « Aide à la navigation terrestre » ; barre latérale : radio des modes, légendes
  « en service », « Aucun lieu réel n'est classé », « aucun itinéraire n'est optimisé sur une géographie réelle ».
- Aucune page : avertissement contenant « indisponible » quand Neo4j est en service ; exactement un titre par page.

## Avancement

- A fait : `src/logistics/statuts.py` (7 statuts), `src/logistics/resolution.py` (étiquetage principal, PLNE de contrôle,
  limite interactive 30 s, accord), `model.plne(detail=False)` par défaut inchangé (test dédié).
- B fait : p18 réécrite (5 onglets, carte 720 px pleine largeur, clé `cons_x_{réseau}`, bandeaux référence / modifié /
  information incomplète, fiche pour épisode, lieu, tronçon ou point climatique avec absences signalées, PLNE sur
  bouton avec `st.status`, lecture du compromis) ; `cartes.py` : `cible_du_clic`, légende « dotted », attente annotée,
  arcs fermés redessinés par-dessus, anneaux climatiques, cadrage.
- C fait : p16 réécrite (moteur commun `K.trajectoires`, statut, rejeu dans le tableau, synthèse pour la décision,
  palette commune, compromis admissibles, ravitaillement applicable ou non, NetRoute en Exploration).
- D fait : `app.py` (6 groupes, expanded=True, instance et version dans la barre latérale), `dashboard/VERSION`.
- E fait : p01 et p11 réécrites (chiffres lus dans les résultats gelés ou recalculés à l'affichage).
- F fait : p05 (M1 étiquetage et PLNE, front, M2 et dual, M3 grand M, modèle complémentaire en onglet).
- G fait : p04 (correspondance avec comptes réels, 5 relations, deux schémas fixes, sous-graphe interactif,
  requête → paramètres, provenance historique conservée).
- H fait : p13 (renvoi), p15 (cadre de carte), p17 (exemple 2, formats, légendes), p10 (libellés), thème (TEXTE2).
- I fait : compose.yaml (port `${RO_DASHBOARD_PORT:-8501}`, `RO_INSTANCE`), README (démarrage et identification),
  pytest.ini (testpaths).
- J fait : `tests/test_statuts_resolution.py` (19), `dashboard/tests/test_corrections_evaluation.py` (26) ; suite
  intermédiaire 297 + 3 échecs (Atlas, corrigés) ; suite finale **300 réussis, 0 échec, 0 ignoré** (`pytest -q`).
- K fait : navigateur, instance locale 8503 (code corrigé) : Cartographie, clics, pages ; Neo4j injoignable (8504) ;
  conteneur Docker recréé sur 8502 et vérifié. D-08 : deux causes trouvées sur une copie instrumentée hors projet
  (figure modifiée à chaque sélection ; calques sans identifiant) ; corrigé ; premier clic 6/8, clics suivants OK.
- L fait : livrables 00 à 08, registre final, preuves, 36 captures. Instances 8503 et 8504 arrêtées ; le conteneur
  Docker (8502) reste en service pour la soutenance ; le processus 9632 (port 8501) n'a pas été touché.
- Section 26 de la demande tronquée : rapport, poster, chiffres clés et journal officiel des tests non régénérés.

## Après la mission : régénération du rapport et du poster avec 300 tests (17-18/12)

Demande : « oui, régénère le rapport et le poster avec 300 tests ».
- 17/12 :
  - gabarit du rapport (chapitre « Tableau de bord », section cartographique), titres et `09_Dashboard.md` du
    constructeur du poster, option `--onglet` de l'outil de capture ;
  - captures : 43 anciennes archivées, 23 refaites sur le conteneur Docker (18 pages + 5 vues de la Cartographie ;
    avant / après dans Neo4j restauré) ;
  - rapport reconstruit une première fois avec l'ancien journal (255) pour vérifier le gabarit ;
  - suite complète : 300 réussis (`pytest_avant_regeneration.log`).
- Archivage : les deux outils ont été modifiés avant d'être archivés. Leurs originaux
  (`sources_avant_corrections/tools/`) ont donc été **reconstitués** en inversant exactement les remplacements
  effectués (syntaxe vérifiée), et non copiés. Le gabarit du rapport a été copié avant modification. Empreintes
  ajoutées à `SHA256SUMS.txt`.
- 18/12 :
  - journaux à 255 archivés sous `results/final/evidence/*_cartographie_255.log` ; nouveau `pytest_final.log` (300) ;
  - rapport : 27 pages, 0 erreur, 0 citation indéfinie, 1 boîte trop pleine ;
  - dossier du poster : premier essai interrompu avant toute écriture (Neo4j injoignable, Docker Desktop arrêté) ;
    Docker Desktop relancé avec l'accord de l'auteur ; il s'est mis à jour de lui-même (moteur 29.10.2) puis a
    redémarré les conteneurs à redémarrage automatique, dont deux d'un autre projet, non touchés ;
  - processus 9632 disparu (non arrêté par nous) : conteneur du tableau de bord recréé sur 127.0.0.1:8501, avec
    l'accord de l'auteur ;
  - dossier du poster : 83 fichiers, 9,6 Mo, intégrité OK, chiffres clés à 300 tests, captures identiques aux
    nouvelles ;
  - passage de contrôle : 300 réussis, 0 échec, 0 ignoré (`pytest_controle_regeneration.log`, copié en
    `results/final/evidence/pytest_controle.log`) ; Neo4j 10 974 / 38 299, aucune NetRoute, NET-DYN version 111 ;
    tableau de bord sain sur 8501.
- Sécurité :
  - `docker_inspect_dashboard_avant.json` et `_apres.json`, sorties brutes de `docker inspect` du 17/12, contenaient le
    mot de passe de Neo4j en clair (variable d'environnement du conteneur) ;
  - la valeur a été masquée sur place, sans copie non masquée ; plus aucune occurrence dans les fichiers texte de `RO/`
    (hors `.env`) ;
  - ces fichiers n'ont jamais été suivis par git.
- Registre : limite de D-12 mise à jour (script `scripts_validation/make_registre_final.py`, CSV régénéré ; seule cette
  ligne change).
