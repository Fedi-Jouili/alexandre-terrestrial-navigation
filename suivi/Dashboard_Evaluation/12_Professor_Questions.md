# 12. Questions probables du professeur (26)

Pour chaque question : pourquoi elle est pertinente, la réponse scientifiquement correcte, la preuve disponible dans le
projet, et ce qui reste faible dans cette réponse.

---

### Pertinence du sujet et séparation historique / expérimental

**1. Pourquoi Alexandre le Grand, pour un sujet de navigation maritime ?**
- *Pertinence* : vérifier que l'adaptation garde les objectifs du sujet.
- *Réponse* : la trajectoire terrestre est autorisée. Une armée en marche pose les mêmes questions qu'un navire :
  itinéraire, escales (eau, vivres), contraintes saisonnières (cols enneigés ou fermés), autonomie, durée. Le graphe
  garde les concepts du sujet (Leg, Route, WeatherZone, relations SUBJECT_TO, APPLIES_TO…).
- *Preuve* : `04_Neo4j_Integration_Audit.md` §4.8 ; page Aide à la décision.
- *Insuffisance* : l'accueil et les conclusions actuels parlent surtout de testabilité (D-01). Sans réécriture, le
  professeur peut juger que le sujet a été déplacé.

**2. Pourquoi n'optimisez-vous jamais sur la carte réelle ?**
- *Pertinence* : c'est le choix le plus visible du projet.
- *Réponse* : un modèle de décision exige l'ensemble des alternatives et leurs coûts. Les sources ne donnent que le
  chemin suivi, très partiellement (1 segment sur 24 avec un coût complet, aucun itinéraire non suivi chiffré).
  Optimiser sur la carte reviendrait à inventer des données. La RO est donc démontrée sur des réseaux abstraits dont
  toutes les données sont connues.
- *Preuve* : pages Testabilité et Conclusions (Q1) ; encadrés « Limites » de la Cartographie.
- *Insuffisance* : l'argument est dans une annexe ; il doit figurer en une phrase entre les deux moitiés de la
  Cartographie.

**3. Comment garantissez-vous que les deux espaces ne se mélangent pas ?**
- *Réponse* : étiquettes distinctes (`Net*` contre historiques) ; aucune relation entre elles (requête de contrôle :
  0) ; requêtes historiques sans étiquette `Net*` (test) ; badges distincts à l'écran ; réseaux dessinés sans fond de
  carte.
- *Preuve* : `evidence/neo4j_etat_initial.json` (`melange_hist_exp` : []).
- *Insuffisance* : aucune.

**4. Pourquoi classer des batailles réelles par « résistance » (page Épisodes) ?**
- *Pertinence* : la pertinence et l'éthique.
- *Réponse* : c'est un classement descriptif de la résistance **rapportée** par les sources (SMAA, intervalles), sans
  prédiction ni recommandation.
- *Insuffisance* : hors du sujet de navigation. Mieux vaut le présenter en annexe ou ne pas le montrer (D-20).

---

### Modèles de recherche opérationnelle

**5. Quel est exactement votre modèle de décision ? Variables, objectif, contraintes.**
- *Pertinence* : question centrale d'un cours de RO.
- *Réponse* :
  - **problème** : plus court chemin sous contraintes de ressources, dépendant du temps, sur le réseau espace-temps
    (nœuds = (étape, jour)) ;
  - **variables** : arcs de marche et d'attente empruntés ; niveaux d'eau, de vivres et de déficit à chaque nœud ;
  - **objectif lexicographique** : jour d'arrivée, puis jours sans eau ;
  - **contraintes** : flot unitaire ; vivres (contrainte dure, autonomie de 30 jours) ; eau (autonomie de 4 jours,
    déficit compté, borné par ε) ; arcs fermés interdits les mois de fermeture ; vitesse × s les mois de neige ;
    réapprovisionnement aux étapes qui offrent la ressource.
- *Preuve* : `src/logistics/model.py` (`etiquetage`, `plne`).
- *Insuffisance* : **cette formulation n'apparaît pas dans le dashboard** (D-05). Il faut l'avoir sur une diapositive.

**6. Pourquoi l'étiquetage est-il exact ? Quelle règle de dominance ?**
- *Réponse* : programmation dynamique dans l'ordre chronologique du réseau espace-temps (graphe sans circuit, car le
  temps croît). À même étape et même jour, une étiquette en domine une autre si elle a au moins autant d'eau, au moins
  autant de vivres et au plus autant de déficit. La première date où la destination est atteinte est minimale ; parmi
  les étiquettes de cette date, on garde le déficit minimal.
- *Preuve* : accord avec la PLNE (83/83 cas conclus) et avec l'exploration exhaustive (56/56) ; ma vérification
  exhaustive indépendante (15 cas).
- *Insuffisance* : la complexité (pseudo-polynomiale en horizon × autonomies) n'est pas discutée.

**7. À quoi sert la PLNE si l'étiquetage donne le même résultat, plus vite ?**
- *Réponse* : c'est une validation croisée par une méthode indépendante, et la formulation « grand M » des ressources
  illustre le cours. L'étiquetage est la méthode de production.
- *Preuve* : page Couplage (58/58 accords sur B ; banc 83/83).
- *Insuffisance* : la PLNE bloque l'interface 70 à 170 s sur les grands réseaux ; à la limite de temps, elle est
  affichée « infaisable » (D-03). À corriger, ou à ne pas montrer.

**8. Votre front par ε-contrainte est-il complet ?**
- *Réponse* : oui, pour deux objectifs entiers. À chaque itération, on impose déficit ≤ ε et on minimise
  lexicographiquement (arrivée, déficit) ; on fait ensuite ε ← déficit − 1. Chaque point obtenu est non dominé, et
  aucun point non dominé n'est sauté, puisque les déficits sont entiers.
- *Preuve* : NET-PARETO (3 points), NET-G20-1 (5 points), identiques à ma vérification exhaustive.
- *Insuffisance* : à ne pas confondre avec le graphique « compromis sur 5 critères » (sans attente), qui est un autre
  problème (D-07).

**9. Attendre 58 jours pour éviter 2 jours sans eau : est-ce une bonne décision ?**
- *Pertinence* : distinguer efficacité et choix raisonnable.
- *Réponse* : le point est efficace (aucun autre ne fait mieux sur les deux critères), mais l'efficacité ne dit rien de
  la préférence. Un décideur qui valorise le temps choisira 10 jours et 2 jours sans eau. Le taux de compromis
  (29 jours par jour sans eau évité) aide à trancher.
- *Preuve* : front de NET-SAISON (Aide à la décision, Cartographie).
- *Insuffisance* : le dashboard ne commente pas ce compromis (D-22).

**10. Que signifie la valeur duale 750 dans le PL des dépôts ?**
- *Réponse* : c'est le coût marginal d'un jour de besoin supplémentaire sur les arcs 2 à 4 : il faut livrer un jour de
  plus en B, à 750 km de S. Sur l'arc 1, il vaut 300, car la livraison se fait en A. Coût optimal : 11 250 jour·km
  (10 jours en A, 11 en B).
- *Preuve* : confirmé par différences finies avec un autre solveur (HiGHS) :
  `evidence/verification_independante_depots.json`.
- *Insuffisance* : le PL est dégénéré (duaux non uniques selon la formulation) ; le dashboard n'écrit ni le primal ni
  le dual.

**11. Pourquoi un grand M ? Comment l'avez-vous choisi ?**
- *Réponse* : il sert à activer la livraison d'un dépôt seulement s'il est ouvert (binaire). Dans la PLNE
  espace-temps, il désactive les contraintes de ressources des arcs non empruntés. M est borné par l'autonomie plus la
  durée maximale d'un arc, pour rester serré.
- *Preuve* : `model.py` (`MW`, `MF`, `MD`) ; grand M = énumération (32/32).
- *Insuffisance* : rien n'est montré dans le dashboard sur l'effet d'un M trop grand (relaxation faible).

**12. Où sont la sensibilité et l'incertitude dans la décision de navigation ?**
- *Réponse* : la sensibilité au mois de départ (tableau), au facteur de neige s et au budget ε est disponible dans la
  page Aide à la décision. L'incertitude par intervalles (Proposition 1) est traitée dans la question complémentaire.
- *Insuffisance* : rien de robuste ou de stochastique sur les réseaux de navigation ; pas de sensibilité à l'autonomie
  ni à la vitesse.

**13. Que deviennent l'arbitrage vitesse / consommation et l'ordonnancement des étapes, demandés dans le sujet ?**
- *Réponse honnête* :
  - l'arbitrage traité est durée contre jours sans eau, avec la consommation de ressources calculée en indicateur ;
  - la vitesse est fixe (30 km/j) ; seul le facteur de neige la module ;
  - l'ordonnancement se réduit au choix des dates de départ (attentes).
- *Insuffisance* : réelle. Ce sont des extensions possibles, par exemple deux allures de marche sous forme d'arcs
  parallèles « rapide, plus consommateur » contre « lent ».

---

### Neo4j et couplage

**14. Qu'apporte Neo4j par rapport à des fichiers JSON, puisque B = C ?**
- *Pertinence* : la question décisive du sujet.
- *Réponse* :
  - à information égale, Neo4j ne change pas l'optimum, et il est plus lent (231 ms contre 1 ms) : c'est mesuré et
    assumé ;
  - son apport est structurel : contraintes typées, reliées aux arcs et au véhicule (SUBJECT_TO, APPLIES_TO) ;
    provenance interrogeable ; mise à jour par une requête sans toucher au code ; une seule source pour le solveur et
    le dashboard ;
  - l'intérêt **de l'information** est mesuré par A contre B : 11 plans sur 72 irréalisables.
- *Preuve* : page Couplage ; démonstration NET-DYN.
- *Insuffisance* : l'apport propre à Neo4j n'est pas quantifié ; un seul réseau démontre la mise à jour.

**15. Le résultat 11/72, c'est l'effet de Neo4j ?**
- *Réponse* : non. C'est l'effet de l'**information** saisonnière (A contre B, toutes deux lues dans des fichiers).
  L'effet du **support** (B contre C) est nul sur les solutions.
- *Preuve* : la lecture de la page Couplage le dit explicitement.

**16. Où sont Ship, Port et Regulation dans votre graphe ?**
- *Réponse* :
  - Ship → `Army` (historique) et `NetVehicle` (expérimental) ;
  - Port → `Place` et `NetNode` ;
  - Regulation → `Constraint` et `NetConstraint` (contraintes physiques ou d'exploitation : fermetures, neige,
    autonomies, et non des règles juridiques) ;
  - Leg, Route et WeatherZone portent leur nom ; les 5 relations du sujet existent.
- *Preuve* : `04_Neo4j_Integration_Audit.md` §4.8.
- *Insuffisance* : cette correspondance n'est pas affichée dans le dashboard (D-09). Il faut la montrer.

**17. Si je modifie une contrainte dans Neo4j maintenant, que se passe-t-il ?**
- *Réponse* : le dashboard relit les données à chaque affichage (seuls les calculs sont en cache, indexés par le
  contenu). Une fermeture ajoutée sur d1 fait passer NET-DYN de 6 jours (d1 → d2) à 10 jours (d3 → d4).
- *Preuve* : vérifié par les boutons du dashboard pendant l'évaluation (`neo4j_modification_controlee.jsonl`).
- *Insuffisance* : à répéter depuis Neo4j Browser pour être plus convaincant.

**18. Que se passe-t-il si Neo4j tombe pendant la démonstration ?**
- *Réponse* : chaque page le dit ; la Cartographie bascule sur un instantané daté ; la page Aide à la décision refuse de
  « démontrer le couplage » et propose un mode fichiers explicite.
- *Preuve* : `evidence/neo4j_indisponible.json`.

---

### Validation et fiabilité

**19. Comment savez-vous que vos résultats sont justes ? Des tests qui passent ne prouvent pas l'exactitude.**
- *Réponse* :
  - comparaison croisée de trois méthodes : étiquetage, PLNE, exploration exhaustive (100 cas, 99 vérifiés, aucun
    désaccord) ;
  - exemples calculés à la main ;
  - grand M = énumération ; dualité forte vérifiée ;
  - A/B/C à protocole figé ;
  - une vérification indépendante externe concorde (16/18 ; les 2 écarts relèvent de l'interface).
- *Insuffisance* : les tests ne couvrent pas les parcours d'interface (changement de réseau, limite de temps). C'est
  pourquoi D-02 et D-03 leur ont échappé.

**20. (si D-03 n'est pas corrigé) Pourquoi la PLNE dit-elle « infaisable » sur NET-G20-1 alors que l'étiquetage trouve 76 jours ?**
- *Réponse correcte* : ce n'est pas une infaisabilité. SCIP a atteint la limite de temps sans prouver l'optimalité,
  et l'interface traduit à tort « non conclu » par « non faisable ».
- *Insuffisance* : c'est une erreur d'interprétation du dashboard. Il vaut mieux l'avoir corrigée avant.

**21. (si D-02 n'est pas corrigé) Pourquoi NET-INCOMPATIBLE devient-il faisable quand je change de réseau ?**
- *Réponse correcte* : l'état du sélecteur de contraintes est conservé d'un réseau à l'autre. Les identifiants
  n'existant pas dans le nouveau réseau, toutes ses contraintes sont désactivées. Le résultat affiché est celui du
  réseau sans contrainte.
- *Insuffisance* : défaut critique, à corriger.

**22. Vos réseaux abstraits sont-ils représentatifs d'un vrai problème ?**
- *Réponse* :
  - 7 réseaux pédagogiques de 4 à 6 nœuds, calculables à la main ;
  - 12 réseaux générés de 8 à 20 nœuds (graphes en couches), pour la taille et le banc d'essai.
  - Ils démontrent les mécanismes (fenêtres saisonnières, ressources, compromis), pas une échelle réelle.
- *Insuffisance* : aucun réseau de taille réaliste (des centaines de nœuds) ; la PLNE ne passe déjà pas à l'échelle à
  20 nœuds.

**23. D'où viennent les paramètres du véhicule (30 km/j, 4 jours d'eau, 30 jours de vivres) ?**
- *Réponse* : ordres de grandeur sourcés : vitesse ORBIS et Hérodote (150 stades/jour) ; eau emportée chez Diodore
  17.49 (marche vers Siwa) ; vivres de 30 jours avec bagages. Ils sont repris pour un véhicule abstrait, sans
  prétention historique.
- *Preuve* : page Fiche de l'armée ; propriétés `NetVehicle`.
- *Insuffisance* : les 4 jours d'eau viennent d'une marche au désert, pas des cas étudiés (c'est écrit dans la page).

**24. Pourquoi le climat moderne ? Quelle erreur commettez-vous ?**
- *Réponse* : il n'existe pas de série climatique antique exploitable à cette échelle. Les normales 2001–2025 (NASA
  POWER) sont une approximation **déclarée**. L'écart entre deux réanalyses (POWER et ERA5) est affiché ; il atteint
  plusieurs degrés en montagne.
- *Insuffisance* : les réseaux expérimentaux utilisent des profils synthétiques, pas ces normales. C'est cohérent avec
  la séparation, mais à dire.

---

### Utilité décisionnelle et conclusion

**25. Un décideur peut-il utiliser ce dashboard ? Que lui manque-t-il ?**
- *Réponse* : il peut choisir un réseau, régler le mois et les contraintes, comparer deux scénarios, voir le front et
  la sensibilité, et comprendre une infaisabilité.
- *Insuffisance* : il lui manque une recommandation argumentée (plan conseillé, contraintes respectées, alertes du
  plan, coût du compromis) et le choix de l'objectif (06, §6.6).

**26. Votre conclusion dit que l'optimalité de l'itinéraire d'Alexandre n'est pas testable. Quel rapport avec ma question ?**
- *Pertinence* : la cohérence du travail.
- *Réponse attendue* : c'est une question **complémentaire**, qui justifie pourquoi la décision est démontrée sur des
  réseaux abstraits. La réponse à la problématique du sujet est ailleurs : le couplage rend les contraintes
  explicites, traçables et modifiables ; il change la décision quand l'information manque, pas l'optimum à information
  égale.
- *Insuffisance* : **la page Conclusions actuelle ne contient pas cette réponse** (D-01). C'est la question la plus
  probable et la plus dangereuse.
