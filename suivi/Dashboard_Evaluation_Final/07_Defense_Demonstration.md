# 7. Démonstration de soutenance (10 minutes), version corrigée

Ce parcours utilise le tableau de bord corrigé. Les contournements de l'audit initial ne sont plus nécessaires : changer
de réseau, cliquer sur la carte et lancer la PLNE sont désormais sûrs.

## 7.1 Préparation (la veille et 15 minutes avant)

1. **Instance.**
   - Conteneur Docker sur **http://localhost:8501** (`docker compose up -d` ; Docker Desktop doit être démarré). C'est
     la configuration en service depuis le 18/12.
   - Si le port 8501 est de nouveau occupé (un `streamlit run` oublié, par exemple) :
     `$env:RO_DASHBOARD_PORT=8502; docker compose up -d dashboard`, puis http://localhost:8502.
   - **Contrôle** : la barre latérale doit afficher « Instance : Docker (conteneur ro-alexandre-dashboard) · version
     2026-12-17 · révision finale ».
2. **Neo4j.** La barre latérale doit afficher « Neo4j 5.26.35 en service : 10 974 nœuds, 38 299 relations ».
3. **NET-DYN.** La page Aide à la décision, réseau NET-DYN, doit donner « jour 6, d1 → d2 ». Sinon, cliquer sur
   « Restaurer NET-DYN » (page Couplage, mode Exploration).
4. **Préchauffage.** Ouvrir d'abord la racine, puis Aide à la décision, Cartographie et Couplage. Au tout premier accès
   direct à une URL après le démarrage du serveur, Streamlit peut afficher « Page not found » une fois.
5. **Écran.** 1 280 px de large au moins ; replier la barre latérale pendant la Cartographie ; zoom du navigateur à 90 %.

## 7.2 Déroulé

| Temps | Page | Action | Ce qu'il faut dire | Résultat attendu (vérifié) |
|---|---|---|---|---|
| 0:00–1:00 | Accueil et problématique | Problématique, puis la chaîne en six boîtes | « Décider d'un itinéraire et d'une date de départ sous contraintes saisonnières et de ressources, avec des données tenues dans Neo4j. Adaptation terrestre autorisée ; deux espaces séparés. » | Problématique en tête ; chaîne Neo4j → … → aide à la décision ; 11/72, 76/76, j6 → j10 → j6 |
| 1:00–2:00 | Neo4j et Cypher | Tableau de correspondance, puis § 4 « de la requête aux paramètres » | « Ship → système de déplacement (Army, NetVehicle), Port → étape, Regulation → contraintes physiques et saisonnières. Voici ce que reçoit le solveur : τ = ⌈km / (v × s)⌉, arcs fermés retirés. » | Comptes réels ; τ de chaque arc selon le mois |
| 2:00–3:30 | Aide à la décision (NET-SAISON) | « 1. Le problème posé au solveur », puis scénario 2 en janvier, information incomplète | « Avec le graphe : jour 10 par la plaine. Sans les contraintes du graphe, le solveur annonce le col en 4 jours ; rejoué sous les vraies contraintes, le plan est irréalisable. » | Tableau : « réalisable sous les vraies contraintes : NON, 2 arcs fermés ; arrivée réelle jour 8 » |
| 3:30–4:30 | Aide à la décision | Synthèse pour la décision, puis tableau du front | « Plan conseillé : jour 10, 2 jours sans eau. Alternative efficace : jour 68 sans manque d'eau, après 60 jours d'attente : 29 jours par jour sans eau évité. Le front est exact (ε-contrainte). » | Synthèse avec alertes ; front avec la colonne attente |
| 4:30–5:30 | Modèles mathématiques | Onglet M1, puis onglet M2 | « M1 : étiquetage exact, PLNE espace-temps en contrôle. M2 : PL des dépôts ; la valeur duale 750 dit combien coûte un jour de besoin de plus. M3 : grand M = F, valide et serré. » | Formules ; 11 250 jour·km ; 300 / 750 / 750 / 750 ; 15 750 avec un dépôt |
| 5:30–6:30 | Aide à la décision (NET-INCOMPATIBLE) | Choisir le réseau dans la liste | « Infaisabilité démontrée par l'étiquetage, avec ses causes ; le modèle des dépôts est déclaré non applicable : un ravitaillement ne lève pas une fermeture. » | « Infaisabilité démontrée » ; « non applicable » pour les deux itinéraires |
| 6:30–8:00 | Couplage (mode Exploration) | A/B/C, puis « Ajouter la fermeture de d1 », Aide à la décision NET-DYN, retour, « Restaurer » | « A contre B : l'information compte (11/72). B contre C : à information égale, Neo4j ne change pas l'optimum. Son apport : contraintes typées, provenance, mise à jour sans code. Je ferme un arc dans le graphe : l'itinéraire passe de 6 à 10 jours. » | Version +1 ; jour 6 → 10 → 6 |
| 8:00–9:00 | Cartographie | Carte pleine largeur ; cliquer sur Gaugamèles puis sur une étape ; couche climat | « Ce que disent les sources : 24 épisodes localisés, un non localisé jamais placé ; tirets schématiques ; climat moderne. On n'optimise pas ici, faute d'alternatives et de coûts documentés. » | Fiches d'épisode et d'étape, avec les absences signalées |
| 9:00–10:00 | Conclusions | Réponse, puis limites | « Le couplage intègre les contraintes de façon explicite, traçable et modifiable ; il change la décision quand l'information manque, pas l'optimum à information égale. Limites : réseaux abstraits, vitesse fixe, réglementation physique, climat moderne. » | Réponse et tableau des résultats |

**Option (si une question porte sur la PLNE).**
- Cartographie, onglet « Réseau expérimental », NET-SAISON : bouton « Contrôler ce scénario par la PLNE » → « Solution
  optimale, accord ✔ », en environ 5 s.
- Sur NET-G20-1 : « Limite de temps atteinte, aucune solution trouvée — ce n'est pas une preuve d'infaisabilité ;
  référence étiquetage jour 76 ». Compter environ 40 s.

## 7.3 À éviter faute de temps

- Pages « Études complémentaires » : les citer en une phrase, comme question complémentaire.
- Pages « Résultats expérimentaux (E1) » et « Données et qualité » : seulement sur question.
- Le contrôle PLNE des deux scénarios d'un grand réseau sur la page Aide à la décision : environ 80 s.
