# 15 — Verdict final

1. **Le projet correspond-il au travail demandé ?**
   - **En partie.** Le cadre technique du sujet est respecté et vérifié :
     - graphe Neo4j avec les entités et les relations exigées ;
     - requêtes Cypher ;
     - solveurs OR-Tools ;
     - tableau de bord Streamlit ;
     - Docker.
   - L'objectif central, un outil d'aide à la décision qui optimise des choix de navigation à partir du graphe, avec
     un couplage validé, n'est démontré que sur des réseaux abstraits **non reliés au graphe**.
2. **Est-il encore partiellement hors sujet ?**
   - **Oui, partiellement.** Le volet historique (testabilité, résistance par SMAA, atlas) occupe une place qui ne
     sert pas la navigation. Les livrables écrits (rapport et poster v1) sont, eux, hors du sujet actuel.
3. **L'aide à la décision est-elle démontrée ?**
   - **Comme méthode, oui :** RCSPP, PL et dual, grand M et Pareto tournent en direct sur des réseaux abstraits.
   - **Comme outil, non :** aucun scénario défini sur des données du graphe n'est optimisé ni comparé.
4. **Les modèles de RO sont-ils corrects ?**
   - **Oui**, dans les limites testées. L'audit l'a vérifié indépendamment :
     - 150/150 pour le RCSPP contre un explorateur exhaustif ;
     - 120/120 pour le PL et le grand M, dont 57 instances infaisables ;
     - dualité forte ;
     - mutation détectée ;
     - Proposition 1 cohérente avec tous les sommets.
   - Il n'y a pas d'erreur connue aujourd'hui. L'erreur de stock négatif est corrigée.
5. **Les résultats scientifiques sont-ils fiables ?**
   - **Oui pour les résultats algorithmiques et pour E2** : protocole gelé, résultats reproduits par les tests.
   - **Faiblement informatifs** pour la validation historique (calage, plage large, désaccord) et pour la
     Proposition 1 en v3 (36/36 « possiblement efficaces »). Ils sont présentés honnêtement.
6. **Neo4j apporte-t-il une vraie valeur ajoutée ?**
   - **Oui pour la provenance** et le requêtage des contraintes.
   - **Pas encore pour la décision** : la chaîne graphe → solveur ne sert qu'au calcul rétrospectif.
7. **Le tableau de bord est-il suffisamment fonctionnel ?**
   - **Fonctionnel et testé** : 16 pages, Docker sain, gestion d'erreur.
   - **Insuffisant comme outil de décision** : surtout du précalculé et des graphes figés.
8. **Le rapport et le poster représentent-ils le travail ?**
   - **Non.** Ils datent de la v1 et omettent la réponse principale (non-testabilité), l'adaptation au sujet et les
     méthodes du cours. Le poster n'a pas d'auteurs.
9. **Le niveau universitaire est-il adapté ?**
   - **Il est dépassé** en rigueur de vérification et en volume.
   - Le projet est **dispersé** : quatre problématiques successives, une SMAA, l'optimisation inverse, une matrice de
     testabilité.
   - Un jury de 2e année valorisera la rigueur, mais pourrait reprocher le manque de focalisation sur le sujet.
10. **Est-il prêt à être remis ?**
    - **Non, en l'état.** Le code, la base et le tableau de bord sont prêts.
    - Le rapport et le poster ne le sont pas, et le couplage exigé par le sujet doit au moins être démontré
      localement.
11. **Corrections indispensables** (12, niveau A) :
    - A1 : réécrire le rapport ;
    - A2 : réécrire le poster, avec l'identité ;
    - A3 : fixer une problématique unique ;
    - A4 : faire lire à la page 16 un réseau abstrait stocké dans Neo4j ;
    - A5 : compléter `requirements.txt` ;
    - A6 : mettre à jour le README.
12. **Note actuelle**
    - **12,5/20** (fourchette 11–13,5) pour l'évaluation globale telle que présentée.
    - 15/20 pour la qualité scientifique et technique ; 10/20 pour la conformité.
    - Après les corrections de niveau A et B1 : environ 14,5–15,5/20.
13. **Ce qui peut distinguer le projet**
    - Une vérification rare à ce niveau : force brute, formulation indépendante, test de mutation, dual explicite,
      protocoles gelés avec empreintes.
    - Une provenance ligne par ligne dans Neo4j.
    - Un résultat négatif argumenté (non-testabilité), plutôt qu'une conclusion complaisante.
14. **Garder ou changer de sujet ?**
    - **Garder le sujet.** Le changer à ce stade détruirait l'essentiel de la valeur (données tracées, Neo4j,
      vérifications) pour un gain incertain.
    - Il faut en revanche **recentrer la présentation sur la navigation** (véhicule, étapes, contraintes, météo,
      décision) et réduire la place des volets annexes.
    - La correction locale A4/B1 permet de démontrer le couplage graphe – RO exigé.

## Risque académique (§24)
- **Cinq raisons de sanction** :
  1. Rapport et poster obsolètes.
  2. Couplage graphe – RO non démontré.
  3. Aide à la décision hors domaine.
  4. Dispersion : quatre problématiques et des volets annexes.
  5. Validation « réaliste » faible.
- **Cinq éléments convaincants** :
  1. Vérification indépendante (force brute, mutation, dual explicite).
  2. Neo4j propre, idempotent et persistant, avec la provenance.
  3. Réseau espace-temps avec attente (non-FIFO).
  4. Résultat de non-testabilité argumenté (E2).
  5. Tableau de bord dockerisé et testé.
- **Trois contributions** :
  1. Le protocole de testabilité de l'optimalité d'un itinéraire historique (E2, Proposition 1).
  2. Le graphe de provenance reliant chaque nombre à son passage source.
  3. La chaîne RCSPP, PL et dual, grand M, vérifiée de bout en bout sur réseaux abstraits.
- **Trois faiblesses** :
  1. Les livrables écrits.
  2. Le couplage décisionnel.
  3. Le volume au détriment de la focalisation.
- **Risques de hors-sujet** : présenter l'atlas, la SMAA ou la testabilité comme le cœur du projet.
- **Affirmations difficiles à défendre** :
  - « le tableau de bord aide à la navigation » (il démontre des méthodes) ;
  - « validation sur cas réels » (concordance et calage seulement) ;
  - « Neo4j alimente les solveurs » (seulement le calcul rétrospectif) ;
  - les formulations v1 du rapport (« ε atteint tout le front », « incertitude réaliste »).
