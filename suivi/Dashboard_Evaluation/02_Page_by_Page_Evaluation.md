# 2. Évaluation page par page

Les 18 pages ont été ouvertes dans l'application, en mode Présentation puis Exploration, à 1 600 px de large. Les
hauteurs et le nombre de widgets viennent de `evidence/tour_presentation.json`, les captures de
`screenshots/tour_NN_<page>_P.png` et `_X.png`. Aucune page n'a levé d'exception.

Les notes sont sur 10 :
- **Pertinence** : rapport au sujet du professeur ;
- **Rigueur** : exactitude et honnêteté scientifique ;
- **Interactivité** : widgets réellement utiles ;
- **Design** : lisibilité et mise en page ;
- **Utilité décisionnelle** : capacité à éclairer un choix.

## 2.1 Tableau de synthèse

| Page (groupe actuel) | Pertinence /10 | Rigueur /10 | Interactivité /10 | Design /10 | Utilité décisionnelle /10 | Recommandation |
|---|---:|---:|---:|---:|---:|---|
| 1. Accueil (Le sujet) | 5 | 6 | 1 | 6 | 2 | **Améliorer** : réécrire autour du couplage |
| 2. Contexte historique (Le sujet) | 4 | 8 | 5 | 6 | 2 | **Fusionner** dans la Cartographie |
| 3. Atlas de la campagne (Le sujet) | 4 | 8 | 3 | 7 | 1 | **Déplacer** en annexe |
| 4. Données et qualité (Le sujet) | 5 | 8 | 1 | 5 | 2 | **Simplifier et déplacer** en annexe |
| 5. Graphe Neo4j (Modèle et graphe) | 7 | 7 | 7 | 4 | 4 | **Améliorer** : schéma du sujet et correspondance |
| 6. Modélisation mathématique | 5 | 8 | 1 | 7 | 2 | **Améliorer** : formuler les modèles de navigation |
| 7. Laboratoire d'optimisation | 5 | 8 | 8 | 7 | 4 | **Déplacer** en annexe (page secondaire de qualité) |
| 8. E1 — Algorithmes | 3 | 8 | 3 | 6 | 1 | **Déplacer** en annexe |
| 9. E2 — Testabilité | 3 | 8 | 4 | 6 | 1 | **Déplacer et simplifier** |
| 10. Incertitude et sensibilité | 4 | 8 | 5 | 6 | 2 | **Déplacer** (fusion avec E2 en annexe) |
| 11. Fiche historique de l'armée | 7 | 8 | 3 | 6 | 3 | **Conserver et simplifier** |
| 12. Logistique et climat | 7 | 8 | 5 | 5 | 4 | **Améliorer** (carte des étapes) |
| 13. Cartographie et comparaison des trajectoires | 9 | 6 | 8 | 6 | 6 | **Améliorer** : corriger D-02, D-08, D-11, D-14 |
| 14. Aide à la décision (réseaux expérimentaux) | 9 | 6 | 8 | 6 | 6 | **Améliorer** : corriger D-03, D-06, D-07, D-16 |
| 15. Valeur ajoutée du couplage | 9 | 9 | 3 | 7 | 5 | **Conserver** (indispensable) |
| 16. Analyse documentaire des épisodes | 2 | 7 | 3 | 6 | 1 | **Déplacer** hors de la navigation principale |
| 17. Testabilité historique | 3 | 8 | 4 | 5 | 1 | **Simplifier et déplacer** |
| 18. Conclusions | 3 | 7 | 1 | 6 | 2 | **Améliorer** : répondre à la problématique annoncée |

**Pages indispensables en soutenance :**
- Accueil, après réécriture ;
- Graphe Neo4j, après réécriture ;
- Modélisation, avec les modèles de navigation ;
- Aide à la décision ;
- Cartographie ;
- Valeur ajoutée du couplage ;
- Conclusions.

**Pages secondaires**, à garder en annexe sans les montrer : Laboratoire, E1, E2, Incertitude, Testabilité, Données et
qualité, Atlas, Épisodes. Fiche de l'armée et Logistique servent de support au volet « données et contraintes ».

Aucune page n'est à supprimer : le travail est sérieux. Mais **la moitié des pages ne répond pas au sujet du
professeur** ; les laisser au premier niveau dilue le message.

## 2.2 Détail par page

### 1. Accueil
- **Objectif** : présenter le sujet.
- **Ce qui est affiché** :
  - une problématique de couplage, « sous réserve de validation » ;
  - un parcours conseillé ;
  - 4 questions Q1–Q4 sur la testabilité ;
  - les critères P/D/C, et une démarche où E2 est la « contribution principale » ;
  - 8 indicateurs (sources, mentions, instances E1/E2, Neo4j) ;
  - les résultats E2 ;
  - un second parcours conseillé, contradictoire avec le premier.
- **Défauts** :
  - aucun indicateur ni visuel de décision ;
  - aucun chiffre A/B/C ;
  - « 0 condition disponible sur 12 » contredit la page Testabilité (D-10).
- **Valeur ajoutée** : faible pour le sujet.
- **Hauteur** : 2 099 px ; aucun widget.
- **Problèmes** : D-01, D-10, D-31.

### 2. Contexte historique
- **Contenu** : carte des 25 événements, chronologie, fiche d'un événement.
- **Rigueur** : bonne (losanges pour les entités étendues, limites explicites).
- **Redondance** : forte avec la Cartographie, dont la carte est plus complète.
- **Interactivité** : filtres et liste d'événements.
- **Décision** : fusionner dans la Cartographie, en onglet « chronologie ».

### 3. Atlas de la campagne
- **Contenu** : 4 cartes (territoires, campagne dans le temps, mentions chiffrées par lieu, matrice v2 par segment) ;
  bon soin cartographique, sources savantes citées.
- **Pertinence** : hors décision.
- **Hauteur** : 3 979 px, alors qu'un seul curseur existe.
- **Décision** : annexe.

### 4. Données et qualité
- **Contenu** : inventaire des 34 sources (10 obtenues) et tables de traitement.
- **Rigueur** : utile pour la rigueur, mais présentée comme un notebook : tableaux bruts, aucun widget.
- **Décision** : annexe, avec 3 indicateurs résumés sur l'accueil.

### 5. Graphe Neo4j
- **Points forts** :
  - connexion en direct (bandeau vert, 10 974 / 38 299) ;
  - comptes par type ;
  - validation de la base, 15 contrôles sur 15 ;
  - explorateur de voisinage fonctionnel (profondeur 2 → 51 nœuds, 50 relations) ;
  - 35 requêtes documentées, avec paramètres et export CSV ;
  - Q35 affiche bien la NetRoute enregistrée pendant le test.
- **Défauts** :
  - le schéma est illisible : étiquettes superposées, disposition automatique ;
  - la page est présentée comme « graphe de provenance » ;
  - la correspondance avec Ship / Port / Regulation / WeatherZone / Route / Leg n'apparaît pas ;
  - rien ne montre, ici, que le graphe alimente les solveurs.
- **Problème** : D-09.
- **Décision** : page indispensable, à réorienter.

### 6. Modélisation mathématique
- **Contenu** : formulation propre du PLNE tri-objectif P/D/C, avec conservation du flot, MTZ et grand M, dominance,
  solutions supportées et non supportées, régions de poids.
- **Rigueur** : bonne, mais **ce n'est pas le modèle de l'aide à la décision**. Rien sur le plus court chemin sous
  ressources dépendant du temps, le réseau espace-temps, l'étiquetage, le PL des dépôts et son dual, le grand M des
  dépôts, l'ε-contrainte sur (arrivée, déficit).
- **Problème** : D-05.

### 7. Laboratoire d'optimisation
- **Interactivité** : très bonne et réelle (vérifiée) : poids, règle « somme pondérée » ou « budgets » ; des budgets
  minimaux donnent bien « problème inadmissible ».
- **Visuels** : front projeté en 2D avec D au survol, région des poids, chemin observé contre optimal.
- **Pédagogie** : excellente sur Pareto et sur les solutions supportées.
- **Pertinence** : rattachée à la testabilité, pas à la navigation.
- **Décision** : à garder comme démonstration de Pareto en annexe, ou à citer en une phrase.

### 8. E1 — Algorithmes
- **Contenu** : statistique solide (IC de Wilson, Holm, modèle GEE).
- **Pertinence** : comparaison d'heuristiques pour l'orienteering, sans lien avec la décision de navigation.
- **Design** : 7 graphiques en 3 783 px.
- **Décision** : annexe.

### 9. E2 — Testabilité
- **Contenu** : la contribution de recherche la plus originale (LR, Kass-Raftery, conditions C-A à C-D), dense
  et de niveau master.
- **Pertinence** : hors du sujet du professeur.
- **Hauteur** : 4 299 px.
- **Décision** : annexe, avec une synthèse en 5 lignes.

### 10. Incertitude et sensibilité
- **Contenu** : la Proposition 1 (efficacité possible et nécessaire), bien présentée, interactive (ε, paramètres
  incertains).
- **Pertinence** : la notion d'incertitude n'est jamais appliquée aux réseaux de navigation (le facteur s est le seul
  paramètre incertain manipulable).
- **Décision** : annexe ; transposer une démonstration sur NET-MULTICRITERE si le temps le permet.

### 11. Fiche historique de l'armée
- **Contenu** : la « fiche du véhicule » au sens du sujet (Ship → Army), avec fourchettes d'effectifs, besoins sourcés,
  autonomie et recoupement des rations.
- **Rigueur** : élevée (fourchettes, jamais de moyenne).
- **Défauts** : renvoi à une page « Démonstrations » inexistante (D-24) ; tableaux longs.
- **Décision** : conserver.

### 12. Logistique et climat
- **Contenu** : carte de chaleur arc × mois (chaleur ≥ 35 °C, neige ≥ 1 mm/j), qui joue le rôle d'« alertes » ;
  confrontation des normales aux sources ; correctif T2M_MAX documenté.
- **Défauts** : la carte des étapes est un carré presque vide (D-19).
- **Décision** : conserver, en remplaçant la carte.

### 13. Cartographie et comparaison des trajectoires
- **Pertinence** : page la plus proche du sujet.
- **Carte historique réelle et filtrable**, vérifiée en direct :
  - chronologie : 5 épisodes à 334, 17 à 330 ;
  - couches climat, hydrographie et altitude ;
  - fond Internet optionnel.
- **Réseau calculé** :
  - durée minimale, déficit minimal, point du front (NET-PARETO point 3 → 8 j, 0 j sans eau) ;
  - retrait de contrainte en mémoire (sans K-FERM → 8 j, 0 j) ;
  - deux scénarios ; avant/après Neo4j.
- **Défauts** :
  - D-02 (contraintes vidées au changement de réseau, résultat faux) ;
  - D-08 (clic non fonctionnel) ;
  - D-11 (illisible à 1 280 px) ;
  - D-14 (légende) ;
  - D-15 (attente invisible) ;
  - D-27 (surcharge).
- **Décision** : indispensable, à corriger en priorité.

### 14. Aide à la décision (réseaux expérimentaux)
- **Atout** : la page la plus « RO ».
- **Fonctionnement vérifié** :
  - chaîne Neo4j → Cypher → modèle → solveur affichée et chronométrée ;
  - deux scénarios réglables (mois, méthode, information, s, ε, attente) ;
  - explication des différences ;
  - front exact ;
  - sensibilité au mois ;
  - dépôts (PL, dual, grand M) ;
  - enregistrement d'une NetRoute.
- **Exactitude** : les valeurs sont justes (vérification indépendante).
- **Défauts** :
  - D-03 (limite de temps présentée comme une infaisabilité) ;
  - D-06 (PL des dépôts hors de propos) ;
  - D-07 (itinéraire infaisable marqué efficace) ;
  - D-16 (plan irréalisable « faisable » dans le tableau) ;
  - D-21 (couleurs) ;
  - D-22 (front sans lecture) ;
  - D-25 (explication générique).
- **Recouvrement** : important avec la partie droite de la Cartographie.

### 15. Valeur ajoutée du couplage
- **Contenu** :
  - A/B/C : 76/76, 11/72, 14 arcs fermés empruntés, 231 ms contre 1 ms ;
  - histogramme par mois ;
  - lecture honnête (« Neo4j ne change pas l'optimum ») ;
  - mise à jour dynamique ;
  - exemples manuels ;
  - banc d'essai (83/83, 56/56, 32/32).
- **Interactivité** : en mode Exploration, les boutons de modification fonctionnent.
- **Défauts** : D-17 (exemple mal attribué) ; formats bruts (D-29).
- **Décision** : à conserver, c'est la meilleure page pour la validation.

### 16. Analyse documentaire des épisodes
- **Contenu** : classement SMAA de 12 batailles ou sièges selon la résistance rapportée ; ordre partiel ; τ = 0,80.
- **Rigueur** : méthode correcte et prudente.
- **Pertinence** : hors sujet ; le classement de batailles réelles prête à une lecture de « classement de cibles »
  (D-20).
- **Décision** : déplacer hors de la navigation principale.

### 17. Testabilité historique
- **Contenu** : matrice v2 révisée, observations par source.
- **Défauts** : 8 902 px, la page la plus longue ; carte de chaleur aux libellés débordants.
- **Pertinence** : hors sujet.
- **Décision** : annexe, simplifiée.

### 18. Conclusions
- **Contenu** : répond à Q1–Q4 et conclut que l'optimalité d'Alexandre n'est « pas testable ».
- **Défaut** : aucune phrase sur le couplage, les scénarios, A/B/C ou la mise à jour dynamique ; la réponse ne
  correspond pas à la problématique de l'accueil (D-01). Hypothèses et bibliographie correctes.
- **Décision** : réécrire.

## 2.3 Répétitions entre pages

| Contenu répété | Pages | Recommandation |
|---|---|---|
| Carte des épisodes historiques | Contexte, Atlas (×4 cartes), Logistique, Cartographie | Une seule carte (Cartographie), avec onglets |
| Comparaison de deux scénarios sur un réseau abstrait | Aide à la décision, Cartographie (droite) | Un seul module de décision ; la Cartographie garde la carte et un lien |
| Avant/après NET-DYN | Couplage, Cartographie, Aide à la décision (choix de NET-DYN) | Garder la démonstration en direct dans Couplage |
| Résultats E2 | Accueil, E2, Conclusions | Annexe uniquement |
| Matrice de disponibilité | Accueil (v1), Conclusions (v1), Testabilité (v2) | Une version (D-10) |
