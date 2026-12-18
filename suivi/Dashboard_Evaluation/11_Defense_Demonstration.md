# 11. Démonstration de soutenance (10 minutes)

Ce parcours est construit **sur ce qui fonctionne aujourd'hui** (vérifié dans le navigateur) et **contourne les défauts
connus**. Si les corrections P0 et P1 sont faites, les contournements signalés ⚠ deviennent inutiles.

## 11.1 Préparation (la veille et 15 minutes avant)

1. **Libérer le port 8501.** Le Streamlit local (PID 9632, lancé le 17 décembre à 10 h 42) sert d'anciens modules. Il
   doit être arrêté par son propriétaire. Ensuite : `docker compose up -d`, puis vérifier que `docker port
   ro-alexandre-dashboard` renvoie `127.0.0.1:8501` (D-12).
2. **Vérifier Neo4j** : la barre latérale doit afficher « Neo4j 5.26.35 en service : 10 974 nœuds, 38 299 relations ».
3. **Vérifier NET-DYN** : la page Aide à la décision, réseau NET-DYN, doit donner « jour 6, d1 → d2 ». Sinon, cliquer
   sur « Restaurer NET-DYN » (page Couplage, mode Exploration).
4. **Préchauffer les caches** : ouvrir une fois Aide à la décision, Cartographie et Couplage.
5. **Écran** : régler le navigateur en 1 280 px de large au moins, zoom à 90 %. Replier la barre latérale pendant la
   Cartographie.
6. **Ouvrir les onglets à l'avance** :
   - Aide à la décision ;
   - Cartographie avec `?reseau=NET-SAISON` ;
   - Couplage ;
   - Neo4j Browser (`http://localhost:7474`), si l'on veut montrer une requête « à la main ».

## 11.2 Déroulé minute par minute

| Temps | Page | Action | Ce qu'il faut dire | Résultat attendu (vérifié) |
|---|---|---|---|---|
| 0:00–1:00 | Accueil | Montrer la problématique et la barre latérale (état Neo4j) | « Un problème de décision : quel itinéraire et quelle date de départ, sous contraintes saisonnières et de ressources, avec des données tenues dans un graphe de connaissances. Adaptation terrestre autorisée ; deux espaces séparés : l'histoire décrit, la RO décide sur des réseaux abstraits. » | Neo4j en service, 10 974 / 38 299. ⚠ Ne pas faire défiler l'accueil actuel (E1/E2) |
| 1:00–2:00 | Aide à la décision, NET-SAISON | Ouvrir « Requêtes Cypher exécutées », puis le tableau des contraintes | « Le solveur ne lit rien en dur : 5 requêtes Cypher, Leg -SUBJECT_TO-> Constraint -APPLIES_TO-> Vehicle. Correspondance avec le sujet : Ship → NetVehicle, Port → NetNode, Regulation → NetConstraint, WeatherZone → NetZone. » | 4 contraintes (K-FERM : déc.–fév. ; K-NEIGE : janv.–mars) |
| 2:00–3:30 | Aide à la décision | Scénario 2 : mois de départ janvier, information « incomplète » | « Avec les données du graphe : jour 10 par la plaine. Sans les contraintes du graphe, le solveur annonce le col en 4 jours ; rejoué sous les vraies contraintes, le plan est irréalisable. » | Tableau : jour 10 contre jour 4 ; encadré : « irréalisable (2 arcs fermés empruntés, arrivée réelle jour 8) ». ⚠ Dire que le tableau montre le plan annoncé (D-16) |
| 3:30–4:30 | Aide à la décision | Revenir en information complète ; montrer le front et la sensibilité au mois | « Le modèle est un plus court chemin sous contraintes de ressources dépendant du temps, résolu par programmation dynamique (étiquetage) sur le réseau espace-temps. Le front (10 j et 2 j sans eau ; 68 j et 0) s'obtient par ε-contrainte. Le compromis est mauvais : 58 jours d'attente pour éviter 2 jours sans eau. Règle : passer par le col d'avril à novembre. » | Front de 2 points ; tableau mensuel : 10 / 10 / 8 / 4 … 4 / 10 |
| 4:30–5:30 | Aide à la décision, NET-PARETO | Budget ε du scénario 1 : 0, puis 1 | « ε-contrainte en direct : avec 0 jour sans eau autorisé, 8 jours par C ; avec 1, 7 jours par B. Ce sont les trois points efficaces. » | (8 ; 0) c1 → c2 ; (7 ; 1) b1 → b2. ⚠ Rester sur l'étiquetage |
| 5:30–6:30 | Aide à la décision, NET-RESSOURCES | Montrer la section « Ravitaillement » | « PL des dépôts : 11 250 jour·km (10 jours livrés en A, 11 en B). Le dual vaut 300 sur le premier arc, 750 ensuite : un jour de besoin de plus en fin de parcours coûte 750. Avec un seul dépôt (grand M) : 15 750. » | Coûts marginaux 300 / 750 / 750 / 750 ; 0 dépôt → infaisable, 1 → 15 750, 2 → 11 250. ⚠ Ne pas ouvrir NET-INCOMPATIBLE sur cette page (D-06, D-07) |
| 6:30–8:00 | Couplage (mode Exploration), puis Aide à la décision | A/B/C, puis bouton « Ajouter la fermeture de d1 dans Neo4j » ; NET-DYN dans Aide à la décision ; retour, « Restaurer NET-DYN » | « A contre B mesure l'intérêt de l'information : 11 plans sur 72 irréalisables. B contre C mesure le support : mêmes solutions, extraction plus lente. Neo4j n'est pas un solveur. Son apport : contraintes typées, provenance, mise à jour sans code. La preuve en direct : je ferme un arc dans le graphe… l'itinéraire passe de 6 à 10 jours. » | 76/76, 11/72 ; version +1 ; jour 6 → jour 10 (d3 → d4) → jour 6 |
| 8:00–9:00 | Cartographie (`?reseau=NET-SAISON`) | Carte historique : chronologie à 330, couche « climat moderne » ; fiche d'un épisode **par la liste** | « À gauche, ce que disent les sources : 24 épisodes localisés dans Pleiades ; un non localisé, jamais placé ; tirets schématiques, pas des routes. Climat moderne, pas antique. À droite, ce que calcule la RO, sur un réseau abstrait. On n'optimise pas sur la carte réelle, faute d'alternatives et de coûts documentés. » | 17 épisodes à 330 ; fiche avec lien Pleiades et sources. ⚠ Ne pas cliquer sur la carte (D-08) ; ne pas changer de réseau dans la liste (D-02) |
| 9:00–10:00 | Conclusions (ou diapositive) | Limites et réponse | « Réponse : le couplage rend les contraintes explicites, traçables et modifiables ; il change la décision quand l'information manque (A contre B), pas l'optimum à information égale (B contre C). Limites : réseaux abstraits, climat moderne, petite taille, ressources en jours. » | ⚠ La page Conclusions actuelle répond à une autre question (D-01) : la remplacer par une diapositive si elle n'est pas corrigée |

## 11.3 À éviter faute de temps (ou à cause des défauts)

- **E1, E2, Incertitude, Testabilité, Laboratoire** : c'est la question complémentaire. La citer en une phrase et la
  garder pour les questions.
- **Analyse documentaire des épisodes** : hors sujet ; risque de question éthique.
- **Données et qualité, Atlas** : utiles en annexe seulement.
- ⚠ **La PLNE sur NET-G16 ou NET-G20** : 70 à 170 s de blocage, puis un affichage « infaisable » erroné (D-03, D-13).
- ⚠ **Changer de réseau dans la liste de la Cartographie** (D-02). Utiliser l'URL `?reseau=…`.
- ⚠ **Le clic sur un épisode de la carte** (D-08) : utiliser la liste.

## 11.4 Comment démontrer le rôle de Neo4j en 60 secondes

1. Barre latérale : base en service, comptes en direct.
2. Section « Requêtes Cypher exécutées » et tableau « Étapes réellement exécutées » : connexion, requête de 20 ms,
   données validées, résolution.
3. Modification dans le graphe, en direct, avec recalcul (NET-DYN : 6 → 10 jours), puis restauration.
4. **Option plus convaincante** : faire la même modification dans **Neo4j Browser**, par une requête Cypher tapée
   devant le jury, puis rafraîchir la page Aide à la décision. Le dashboard relit la base à chaque affichage ; cette
   option n'a pas été répétée pendant l'évaluation, il faut donc la tester avant.

## 11.5 Comment présenter les limites scientifiques (30 secondes)

- **Réseaux abstraits** : la RO est démontrée, pas appliquée à l'armée réelle. C'est un choix de rigueur : les sources
  ne donnent ni les alternatives ni leurs coûts (page Testabilité, en annexe).
- **Climat moderne** (NASA POWER 2001–2025, écart à ERA5 affiché), et non antique.
- **Ressources exprimées en jours d'autonomie** : il n'y a pas de charge documentée des bêtes de somme.
- **Neo4j ne change pas l'optimum** à information égale ; il est plus lent que des fichiers.
- **La PLNE ne conclut pas toujours** en 120 s sur 16 à 20 nœuds (18 cas sur 76) ; l'étiquetage reste exact et rapide.
