# 3. Évaluation page par page (après corrections)

Même grille que l'audit initial (notes sur 10). Les pages sont listées dans le nouvel ordre de navigation. Les notes
« avant » viennent de `suivi/Dashboard_Evaluation/02_Page_by_Page_Evaluation.md`.

| Groupe | Page | Pertinence | Rigueur | Interactivité | Design | Utilité décisionnelle | Avant (P/R/I/D/U) | Décision |
|---|---|---:|---:|---:|---:|---:|---|---|
| Présentation | Accueil et problématique | 9 | 8 | 2 | 8 | 6 | 5/6/1/6/2 | Conserver |
| | Fiche du système de déplacement | 7 | 8 | 3 | 6 | 4 | 7/8/3/6/3 | Conserver |
| Navigation et environnement | Cartographie et trajectoires | 9 | 8 | 9 | 8 | 7 | 9/6/8/6/6 | Conserver (page clé) |
| | Climat, étapes et ressources | 7 | 8 | 5 | 7 | 5 | 7/8/5/5/4 | Conserver |
| Recherche opérationnelle | Modèles mathématiques (M1, M2, M3) | 9 | 9 | 3 | 8 | 5 | 5/8/1/7/2 | Conserver (page clé) |
| | Aide à la décision et scénarios | 10 | 8 | 8 | 8 | 8 | 9/6/8/6/6 | Conserver (page clé) |
| | Optimisation multicritère (laboratoire) | 6 | 8 | 8 | 7 | 5 | 5/8/8/7/4 | Conserver, secondaire |
| | Sensibilité et incertitude | 5 | 8 | 5 | 6 | 3 | 4/8/5/6/2 | Conserver, secondaire |
| Graphe de connaissances | Neo4j et Cypher | 9 | 8 | 7 | 7 | 6 | 7/7/7/4/4 | Conserver (page clé) |
| | Couplage et mise à jour dynamique | 9 | 9 | 4 | 7 | 6 | 9/9/3/7/5 | Conserver (page clé) |
| Validation et conclusions | Résultats expérimentaux (E1) | 4 | 8 | 3 | 6 | 2 | 3/8/3/6/1 | Conserver, secondaire |
| | Données et qualité | 5 | 8 | 1 | 5 | 2 | 5/8/1/5/2 | Conserver, secondaire |
| | Conclusions | 9 | 8 | 1 | 7 | 6 | 3/7/1/6/2 | Conserver (page clé) |
| Études complémentaires | Optimisation inverse (E2) | 3 | 8 | 4 | 6 | 1 | 3/8/4/6/1 | Annexe |
| | Testabilité historique | 3 | 8 | 4 | 5 | 1 | 3/8/4/5/1 | Annexe |
| | Contexte historique | 4 | 8 | 5 | 6 | 2 | 4/8/5/6/2 | Annexe |
| | Atlas de la campagne | 4 | 8 | 3 | 7 | 1 | 4/8/3/7/1 | Annexe |
| | Analyse documentaire des épisodes | 2 | 7 | 3 | 6 | 1 | 2/7/3/6/1 | Annexe |

**Pages clés de la soutenance** : Aide à la décision, Cartographie, Modèles, Neo4j et Cypher, Couplage, Accueil,
Conclusions. Elles sont toutes dans les quatre premiers groupes du menu, visibles sans dérouler.

## Ce qui a changé, page par page (pages modifiées)

- **Accueil** : la problématique du couplage en tête, la chaîne de traitement visuelle, les modèles, les résultats
  vérifiés (11/72, 76/76, j6 → j10 → j6, 83/83, 56/56), un seul parcours. La testabilité est dans une section repliable.
  L'interactivité reste faible, ce qui est normal pour une page d'accueil.
- **Cartographie** :
  - 5 onglets ; carte pleine largeur de 720 px de haut ;
  - clic → fiche (épisode, étape, tronçon, point climatique), avec absences signalées ;
  - contraintes conservées par réseau, avec bandeaux ;
  - statut de la solution, PLNE sur demande, attente annotée ;
  - lecture du compromis.
  - **Défaut résiduel** : sélection ambiguë quand des marqueurs se recouvrent presque (halo d'une entité étendue près
    d'une étape).
- **Aide à la décision** :
  - section « 1. Le problème posé au solveur » ;
  - contraintes actives ou informatives ;
  - deux scénarios avec statut et rejeu ;
  - synthèse pour la décision (plan, contraintes, alertes, alternative) ;
  - figures communes à la Cartographie ; contrôle PLNE sur demande ;
  - compromis limités aux itinéraires admissibles ; ravitaillement seulement s'il s'applique.
  - **Défaut résiduel** : l'objectif reste lexicographique ; on ne peut que fixer un budget ε.
- **Modèles mathématiques** : M1, front, M2, M3 formulés, avec résultats recalculés et interprétation. Le modèle P/D/C
  est en onglet complémentaire.
- **Neo4j et Cypher** : correspondance du sujet avec les comptes réels, 5 relations, schémas lisibles, sous-graphe
  interactif, de la requête aux paramètres du modèle. La provenance historique et les 35 requêtes sont conservées.
- **Couplage** : exemple 2 correctement nommé, formats, contrôles lisibles, explication des boutons (mode Exploration).
- **Conclusions** : réponse à la problématique, tableau question → résultat → lecture, valeur ajoutée et limites, et la
  testabilité comme contribution complémentaire (matrice v2).
- **Climat, étapes et ressources** : carte des étapes lisible (cadre, fleuves, lacs, noms).
- **Fiche** : renvoi corrigé ; titre aligné sur le sujet.
- **Testabilité, Atlas, Contexte, E1, E2, Incertitude** : corrections ponctuelles seulement (libellés, placeholders,
  distance absente) ; pages déplacées selon leur rôle.

## Répétitions restantes

| Contenu | Pages | Statut |
|---|---|---|
| Carte historique | Cartographie (parcours principal) ; Contexte et Atlas (études complémentaires) | Assumé : seule la Cartographie est dans le parcours principal |
| Comparaison de scénarios | Aide à la décision ; onglet de la Cartographie | Même moteur, même palette, mêmes valeurs ; la Cartographie garde un onglet de visualisation |
| NET-DYN avant / après | Couplage (démonstration en direct) ; Cartographie (visualisation) | Cohérent : deux angles d'un même fait |
