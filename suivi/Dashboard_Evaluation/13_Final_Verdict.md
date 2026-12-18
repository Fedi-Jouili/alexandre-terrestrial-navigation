# 13. Verdict final

**1. Le dashboard répond-il au travail demandé par le professeur ?**
- **Oui sur le plan technique, partiellement sur le fond, non dans son récit actuel.**
- Le graphe porte les concepts et les 5 relations du sujet. Les requêtes Cypher alimentent réellement les solveurs. Le
  dashboard est interactif, connecté et comparatif. Une mise à jour dans Neo4j change la décision calculée.
- Mais :
  - l'accueil et les conclusions répondent à une autre question (la testabilité de l'itinéraire d'Alexandre) ;
  - la décision de navigation est appauvrie (ni vitesse, ni ordonnancement, réglementation réduite à des fermetures) ;
  - aucune route calculée n'apparaît sur une carte.
- Bilan : 7 exigences entièrement satisfaites, 10 avec adaptation justifiée, 7 partiellement, aucune ignorée.

**2. Constitue-t-il réellement un outil d'aide à la décision ?**
- **Oui, comme démonstrateur ; pas encore comme outil qui éclaire un choix jusqu'au bout.**
- Il calcule, compare, explique les infaisabilités et montre l'effet de l'information.
- Il ne recommande rien, n'interprète pas les compromis, ne laisse pas choisir l'objectif. Sur trois parcours
  plausibles, il affiche un résultat faux ou trompeur (D-02, D-03, D-06/D-07).

**3. Les modèles de RO sont-ils suffisamment visibles et compréhensibles ?**
- **Non.**
- Les modèles utilisés sont justes : 16 accords sur 18 avec une vérification indépendante, les 2 écarts relevant de
  l'interface.
- Mais le modèle central (plus court chemin sous ressources dépendant du temps, étiquetage, PLNE espace-temps, PL des
  dépôts et dual) n'est formulé nulle part dans le dashboard. La page « Modélisation » présente le modèle de la question
  complémentaire (D-05).

**4. Le rôle de Neo4j est-il suffisamment démontré ?**
- **Oui dans les pages Aide à la décision et Couplage ; non sur la page Neo4j.**
- La chaîne est réelle, chronométrée, et la mise à jour dynamique a été vérifiée de bout en bout.
- La page Graphe Neo4j montre un schéma illisible centré sur la provenance, sans la correspondance Ship / Port /
  Regulation (D-09).
- La valeur ajoutée propre au graphe, par rapport à des fichiers, reste qualitative ; elle est honnêtement présentée
  comme telle.

**5. Les cartes sont-elles scientifiquement correctes et suffisamment développées ?**
- **Correctes : oui. Suffisamment développées : oui pour un projet de 2ᵉ année.**
- Aucune coordonnée inventée ; tracés déclarés schématiques ; climat déclaré moderne ; incertitudes visibles ; sources
  citées.
- Défauts d'usage : clic inopérant (D-08), largeur insuffisante au vidéoprojecteur (D-11), surcharge des couches
  (D-27), pastille de légende manquante (D-14).

**6. Les comparaisons de scénarios sont-elles convaincantes ?**
- **Oui, c'est le meilleur atout.** « Information complète contre incomplète » (jour 10 contre un plan annoncé en
  4 jours, irréalisable au rejeu), A/B/C (11/72) et avant/après NET-DYN (6 → 10 jours) sont clairs et vérifiés.
- Réserves :
  - le tableau affiche « faisable » pour un plan irréalisable (D-16) ;
  - l'explication est parfois générique (D-25) ;
  - deux pages font la même comparaison avec des codes différents.

**7. Le dashboard contient-il trop de pages ?**
- **Oui.** 18 pages ; seules 10 sont visibles sans dérouler le menu, et ce ne sont pas celles du sujet (D-04).
- 8 pages principales suffisent ; le reste peut passer en annexe (`10_Recommended_Dashboard_Structure.md`).

**8. Certaines fonctionnalités sont-elles hors sujet ?**
- **Oui.**
  - E1 : heuristiques d'orienteering ;
  - E2, Testabilité et Incertitude : testabilité d'un choix historique ;
  - Analyse documentaire des épisodes : classement SMAA de batailles réelles, discutable dans ce cadre.
- Ces travaux sont rigoureux, mais doivent quitter le parcours principal.

**9. Ses cinq principales qualités**
1. **Couplage Neo4j → Cypher → solveurs réel**, avec mise à jour dynamique démontrable en direct.
2. **Solveurs justes et validés** de plusieurs façons : méthodes croisées, calculs à la main, vérification
   indépendante.
3. **Expérience A/B/C rigoureuse et honnête**, qui distingue l'effet de l'information de celui du support.
4. **Séparation exemplaire** entre historique descriptif et expérimental abstrait ; aucune donnée inventée.
5. **Robustesse et identité visuelle** : repli explicite sans Neo4j, aucune exception, charte professionnelle.

**10. Ses cinq principales faiblesses**
1. **Problématique incohérente** entre l'accueil et les conclusions (D-01).
2. **Résultats erronés affichés** : contraintes perdues au changement de réseau, limite de temps présentée comme
   infaisabilité, PL des dépôts et « efficacité » hors de propos (D-02, D-03, D-06, D-07).
3. **Modèle de décision non formulé** ; page Neo4j qui ne montre pas le schéma du sujet (D-05, D-09).
4. **Navigation et volume** : 18 pages, pages du sujet cachées, pages très longues (D-04, D-23).
5. **Démonstrabilité** : carte étroite au vidéoprojecteur, clic inopérant, PLNE bloquante, port de démonstration
   occupé par une ancienne version (D-08, D-11, D-13, D-12).

**11. Modifications indispensables avant la soutenance**

Par ordre de priorité :
1. Réécrire l'Accueil et les Conclusions autour de la problématique du couplage ; un seul parcours ; matrice v2 partout
   (D-01, D-10).
2. Corriger la perte des contraintes au changement de réseau (D-02) et l'affichage de la limite de temps de la PLNE
   (D-03).
3. Remonter les pages du sujet dans la navigation (D-04).
4. Ajouter la formulation du modèle de décision (D-05) et la correspondance des concepts du sujet sur la page Neo4j
   (D-09).
5. Masquer le PL des dépôts hors de propos et les « efficaces » infaisables (D-06, D-07).
6. Préparer l'environnement : libérer le port 8501, vérifier Docker, répéter la démonstration à 1 280 px (D-12, D-11).

Les autres points (D-08, D-13 et les P2/P3) sont souhaitables, pas bloquants, si la démonstration suit le parcours de
`11_Defense_Demonstration.md`.

**12. Quelle note mérite-t-il actuellement ?**
- **12/20 (barème : 12,25), fourchette 11,5 – 13,5.**
- Après correction des P0 et des P1 : **15 à 16/20**.

**13. Est-il prêt à être présenté au professeur ?**
- **Pas en l'état.**
- Le fond scientifique et technique est prêt : rien n'est à recalculer.
- Le message (accueil, conclusions, navigation) et trois défauts d'affichage de résultats ne le sont pas. Présenté
  aujourd'hui, le dashboard exposerait l'étudiant à deux questions difficiles : « où est mon sujet dans votre
  conclusion ? » et « pourquoi ce réseau infaisable devient-il faisable ? ».
- Avec les modifications 1 à 6, dont aucune ne touche aux modèles ni aux résultats, il sera prêt.
