# 6. Aide à la décision : test d'utilisation réelle

**Rôle joué** : un décideur qui veut comparer plusieurs décisions de déplacement sur un réseau expérimental, à partir
des pages Aide à la décision et Cartographie, en mode Présentation.
**Preuves** : `evidence/interactions_p16_decision.json`, `interactions_p16_plne_limite.json`,
`interactions_p18_complement.json` ; captures `t16_*`, `t18_*`.

## 6.1 Parcours de l'utilisateur, action par action

| Action | Possible ? | Comment, et avec quelle facilité | Constat |
|---|---|---|---|
| Choisir un réseau | Oui, facile | Liste « Réseau expérimental (lu dans Neo4j) », 19 réseaux | Libellés clairs (« NET-SAISON — Col saisonnier contre plaine ») ; dans la Cartographie, changer de réseau **désactive les contraintes** (D-02) |
| Comprendre le problème | Partiellement | Une phrase de description du réseau, 4 indicateurs du véhicule, tableau des contraintes | Ni l'objectif (arriver au plus tôt, puis minimiser les jours sans eau) ni le modèle ne sont énoncés (D-05) |
| Sélectionner un objectif | **Non directement** | Objectif lexicographique fixe ; budget ε réglable ; point du front choisi dans la Cartographie | Pas de choix « minimiser les jours sans eau », ni de pondération durée / eau / ressources |
| Consulter les contraintes | Oui, facile | Tableau « Contraintes saisonnières lues dans le graphe » (arc, mois, type) ; Cypher en section repliable | Les contraintes inactives dans le modèle (chaleur, autonomies) ne sont pas distinguées (D-26) |
| Modifier un paramètre | Oui, facile | Mois, méthode, information transmise, facteur de neige, ε, attente : 6 réglages par scénario | Recalcul immédiat pour l'étiquetage (moins de 3 s) |
| Lancer une optimisation | Oui (automatique) | Recalcul à chaque changement | PLNE bloquante : 70 s (NET-G16-2), 139 s (NET-G20-1), sans indicateur dans la page (D-13) |
| Visualiser la solution | Oui | Tableau (faisable, arrivée, jours sans eau, attente, itinéraire, ressources, neige) et graphe du réseau | Attente invisible sur le graphe ; plan irréalisable au rejeu affiché « faisable » (D-16) |
| Comparer deux scénarios | Oui, c'est le point fort | Deux colonnes de réglages, un tableau commun, un graphe commun | NET-SAISON janvier, information complète contre incomplète : « Scénario 2 : décidé SANS les contraintes saisonnières du graphe ; rejoué avec elles, le plan est irréalisable (2 arcs fermés, arrivée réelle jour 8) ». Démonstration directe de l'intérêt de l'information |
| Comprendre les différences | Partiellement | Boîte « Pourquoi les résultats diffèrent » | Pertinente pour A contre B et l'infaisabilité ; générique ailleurs (D-25) ; **fausse** à la limite de temps (D-03) |
| Examiner les compromis | Partiellement | Front exact (tableau), graphique des compromis sur 5 critères, sensibilité au mois | Front sans attente ni lecture du compromis (D-22) ; graphique mêlant des plans infaisables (D-07) |
| Identifier les limites | Oui | Encadré « Nature : réseaux expérimentaux et abstraits… » | Clair, honnête |

## 6.2 Les six questions d'un décideur

| Question | Le dashboard y répond-il ? | Exemple constaté |
|---|---|---|
| **Quelle solution est proposée ?** | Oui | NET-PARETO, ε = 0 : « c1 → c2, jour 8, 0 j sans eau » |
| **Pourquoi cette solution ?** | **Faiblement** | L'ordre lexicographique n'est écrit nulle part. Rien n'explique que la solution affichée est la plus rapide parmi les plans respectant ε, ni pourquoi elle bat l'alternative |
| **Quelles contraintes sont respectées ?** | Partiellement | La Cartographie affiche « contraintes violées (rejeu) : 0 ». La page Aide à la décision n'a pas de liste de contrôle du plan (fermetures évitées, autonomies respectées, jours sans eau tolérés) |
| **Quelles alternatives existent ?** | Oui | Front exact (NET-PARETO : 3 points ; NET-G20-1 : 5 points), itinéraires élémentaires du graphique des compromis, sensibilité aux 12 mois |
| **Quels compromis sont nécessaires ?** | **Pas lisiblement** | Le front de NET-SAISON (10 j et 2 j sans eau, contre 68 j et 0) n'est pas commenté. Que coûte un jour sans eau évité (29 jours d'attente) ? Est-ce raisonnable ? Rien ne le dit |
| **Comment la solution change-t-elle avec les paramètres ?** | Oui, c'est le point fort | Deux scénarios, tableau mensuel (NET-SAISON : 10 j de décembre à février, 8 j en mars, 4 j d'avril à novembre), retrait de contraintes, avant/après Neo4j |

## 6.3 Ce qui fonctionne bien

1. **Le principe « information complète contre incomplète » se démontre en un clic.** La différence entre un plan
   annoncé (jour 4) et sa réalisation sous les vraies contraintes (irréalisable, jour 8) est l'argument décisionnel le
   plus fort du projet.
2. **Les valeurs sont justes** : 16 cas sur 18 en accord avec ma vérification indépendante ; les 2 désaccords viennent
   de l'interface.
3. **L'infaisabilité est expliquée** quand elle est réelle. NET-INCOMPATIBLE : « S → X → T : arc(s) fermé(s) au
   départ : x1 (mois 1) ; S → Y → T : arc(s) plus long(s) que l'autonomie en vivres (30 j) : y1 ».
4. **Le ravitaillement de NET-RESSOURCES** est une vraie aide à la décision. Elle montre :
   - le coût minimal (11 250 jour·km) ;
   - la valeur d'un jour de besoin sur chaque arc ;
   - le coût selon le nombre de dépôts autorisés (15 750 avec un dépôt, 11 250 avec deux).
5. **La sensibilité au mois** donne une règle de décision lisible : passer par le col d'avril à novembre.

## 6.4 Ce qui empêche une excellente note

1. **Trois résultats faux ou trompeurs** sur des cas qu'un jury peut tomber par hasard :
   - D-02 : changer de réseau dans la Cartographie ;
   - D-03 : choisir la PLNE sur un grand réseau ;
   - D-06 et D-07 : ouvrir NET-INCOMPATIBLE.
2. **Pas de « recommandation argumentée »**. L'outil calcule et compare, mais ne conclut jamais du type : « si la
   priorité est la durée, choisir … ; si c'est l'eau, … ; le compromis coûte … jours ».
3. **Objectif non choisi par l'utilisateur.** L'arbitrage vitesse / consommation / durée du sujet n'existe pas comme
   décision : la vitesse est fixe, la consommation n'est qu'un indicateur.
4. **Réseaux de 4 nœuds** pour presque tous les cas pédagogiques. Les réseaux de 8 à 20 nœuds existent, mais leurs
   itinéraires (« e003 → e008 → e014 → e022 → e032 ») ne parlent pas à l'utilisateur.
5. **Deux pages font la même chose** (Aide à la décision et partie droite de la Cartographie) avec des couleurs et des
   tableaux différents.

## 6.5 Verdict sur l'utilité décisionnelle

Le dashboard est **un véritable démonstrateur d'aide à la décision** :
- il calcule réellement, à partir de données lues dans Neo4j ;
- il compare des scénarios ;
- il explique l'infaisabilité ;
- il montre l'effet de l'information.

Ce n'est pas un simple ensemble de visualisations. Mais **il n'éclaire pas encore la décision jusqu'au bout**. Il donne
des chiffres justes sans les interpréter en termes de choix. Et sur trois parcours plausibles, il affiche un résultat
faux.

**Note de la partie (barème) : 1,5/3.**

## 6.6 Améliorations à fort rendement (sans nouveau modèle)

1. **Corriger D-02, D-03, D-06 et D-07.** Ce sont quelques lignes chacune, et chaque correction mérite un test
   d'interface.
2. **Ajouter une carte « Plan conseillé »** qui affiche :
   - l'objectif (lexicographique, ou priorité à l'eau par ε) ;
   - l'itinéraire, les dates de départ et d'arrivée, l'attente ;
   - les contraintes respectées, sous forme de liste ;
   - les alertes du plan (jours sans eau, attente longue, arc enneigé emprunté) ;
   - l'alternative la plus proche sur le front, et ce qu'elle coûte.
3. **Ajouter un sélecteur d'objectif** qui réutilise les modèles existants (minimiser l'arrivée, minimiser les jours
   sans eau, ou un point du front), sans créer de critère nouveau.
4. **Compléter le tableau du front** par la colonne « attente » et une ligne de lecture du type « −1 jour sans eau
   coûte +29 jours ».
5. **Fusionner** la partie droite de la Cartographie et la page Aide à la décision en un seul module, avec une seule
   palette.
