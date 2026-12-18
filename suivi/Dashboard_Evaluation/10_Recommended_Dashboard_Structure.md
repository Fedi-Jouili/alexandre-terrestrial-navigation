# 10. Structure recommandée du dashboard

**Principe** : ne rien jeter, mais réorganiser pour que le parcours suive **le sujet du professeur** et non
l'historique du projet. Toutes les fonctionnalités ci-dessous existent déjà. Les seuls ajouts sont des textes, une
section de formulation et des corrections. Ce n'est pas une refonte complète : 4 pages changent de rôle, 3 fusions,
le reste passe en annexe.

## 10.1 Navigation proposée (8 pages principales + annexe)

| Ordre | Page proposée | Contenu repris de l'existant | Travail nécessaire |
|---|---|---|---|
| 1 | **Accueil : le problème de décision** | Problématique du couplage ; schéma de la chaîne Neo4j → Cypher → modèles → solveurs → décision ; indicateurs A/B/C (76/76, 11/72), 19 réseaux, 10 974 / 38 299 ; un seul parcours ; une ligne sur l'adaptation terrestre et les deux espaces | Réécriture (D-01, D-31) ; retirer Q1–Q4 et les critères P/D/C (vers l'annexe) |
| 2 | **Le véhicule et ses contraintes** | Fiche de l'armée (simplifiée) **et** fiche du véhicule abstrait (propriétés `NetVehicle`) ; Logistique et climat (carte de chaleur des alertes, normales contre sources) | Fusion de 2 pages ; remplacer la carte vide (D-19) |
| 3 | **Graphe de connaissances** | Page Graphe Neo4j : comptes, validation, explorateur, requêtes | Table de correspondance du sujet ; deux schémas propres ; les 5 requêtes qui alimentent les solveurs (D-09) |
| 4 | **Modèles de recherche opérationnelle** | Formulations existantes (Pareto, grand M, MTZ) | **Ajouter** : plus court chemin sous ressources dépendant du temps (réseau espace-temps), étiquetage et dominance, PLNE espace-temps, ε-contrainte, PL des dépôts et dual, grand M des dépôts (D-05) |
| 5 | **Aide à la décision** | Page Aide à la décision **et** partie droite de la Cartographie : réseau, méthode, paramètres, contraintes activables, deux scénarios, front avec point choisi, sensibilité au mois, dépôts, NetRoute | Fusion ; corrections D-02, D-03, D-06, D-07, D-16 ; carte « plan conseillé » ; une seule palette |
| 6 | **Carte des déplacements documentés** | Partie gauche de la Cartographie (pleine largeur) + chronologie de Contexte historique + 1 ou 2 cartes de l'Atlas en onglets | Fusion ; correction du clic (D-08) ; cadrage ; couches exclusives |
| 7 | **Valeur ajoutée du couplage et validation** | Page Couplage (A/B/C, mise à jour dynamique en direct, exemples manuels, banc d'essai) ; avant/après NET-DYN | Libellé exact de l'exemple 2 (D-17) ; bouton de mise à jour visible en Présentation, avec confirmation |
| 8 | **Conclusions** | Réponse à la problématique du couplage, limites, perspectives ; une ligne sur la question complémentaire | Réécriture (D-01) ; matrice v2 seulement (D-10) |
| Annexe A | **Question complémentaire : testabilité d'un itinéraire historique** | Laboratoire, Modélisation P/D/C, E1, E2, Incertitude, Testabilité | Déplacement ; une page d'introduction de 10 lignes |
| Annexe B | **Sources et données** | Données et qualité, Atlas complet, Analyse documentaire des épisodes | Déplacement (D-20) |

Avec 8 pages principales, la barre latérale affiche tout le sujet sans « View more » (D-04). Les annexes peuvent
rester dans un groupe replié.

## 10.2 Décisions page par page

| Page actuelle | Décision | Destination |
|---|---|---|
| Accueil | Simplifier et réécrire | 1 |
| Contexte historique | Fusionner | 6 (onglet « chronologie ») |
| Atlas de la campagne | Déplacer | Annexe B (1 carte reprise en 6) |
| Données et qualité | Déplacer | Annexe B |
| Graphe Neo4j | Améliorer | 3 |
| Modélisation mathématique | Améliorer | 4 (P/D/C en annexe A) |
| Laboratoire d'optimisation | Déplacer | Annexe A (page secondaire de qualité) |
| E1, E2, Incertitude, Testabilité | Déplacer et simplifier | Annexe A |
| Fiche historique de l'armée | Fusionner et simplifier | 2 |
| Logistique et climat | Fusionner et améliorer | 2 |
| Cartographie et comparaison | Scinder | Gauche → 6 ; droite → 5 |
| Aide à la décision | Améliorer (page centrale) | 5 |
| Valeur ajoutée du couplage | Conserver | 7 |
| Analyse documentaire des épisodes | Déplacer | Annexe B |
| Conclusions | Réécrire | 8 |

**Pages potentiellement inutiles pour ce sujet** :
- Analyse documentaire des épisodes : classement de batailles, hors navigation ;
- E1 : comparaison d'heuristiques pour l'orienteering.

Elles ne sont pas à supprimer, car elles documentent un travail réel, mais elles n'ont pas leur place dans le parcours
principal.

## 10.3 Meilleure page d'accueil

Une page qui répond en un écran aux questions du professeur :

1. **Problème** (2 lignes) : décider d'un itinéraire et d'une date de départ sous contraintes saisonnières et de
   ressources, avec des données tenues dans un graphe de connaissances.
2. **Schéma de la chaîne** (5 boîtes) : Neo4j → Cypher → adaptateur → étiquetage / PLNE / PL → scénarios comparés.
3. **Trois chiffres** :
   - 11 plans sur 72 deviennent irréalisables sans les contraintes du graphe ;
   - 76/76 solutions identiques entre fichiers et Neo4j ;
   - une modification dans Neo4j change l'itinéraire calculé (jour 6 → 10).
4. **Deux espaces** (1 ligne chacun) : historique descriptif (carte) et expérimental abstrait (décision), avec la
   raison de la séparation.
5. **Un seul parcours** de 4 pages : Décision → Graphe → Couplage → Conclusions.

## 10.4 Ordre de priorité des travaux

1. **P0** : D-01 (textes de l'accueil et des conclusions), D-02, D-03.
2. **P1 structurants** : D-04 (navigation), D-05 (page Modèles), D-09 (page Graphe), D-12 (environnement de
   démonstration).
3. **P1 d'interface** : D-06, D-07, D-08, D-10, D-11, D-13.
4. **P2 et P3**, selon le temps disponible.
