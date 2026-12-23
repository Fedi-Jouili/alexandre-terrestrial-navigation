# Niveau B · Protocole prospectif v1

Décision du 20 décembre 2026. Ce document précède les nouveaux calculs. Les références du niveau A sont connues. Ce travail de sensibilité interne ne constitue pas une validation indépendante hors pilote. Conserver ce document, son empreinte et les sorties dans NIVEAU_B. Les gels précédents restent inchangés.

## Ordre et périmètre

1. B1 après A5. Mesurer l'écart horaire et les franchissements de mois sur les 87 témoins, puis la sensibilité du choix à la règle temporelle, à la neige imputée et au relief.
2. B2 après B1 et A3. Séparer la liberté d'itinéraire, le report du départ initial, les pauses intermédiaires et la fenêtre de décision.
3. B3 après A6. Contrôler les relations, les listes ordonnées, les lieux isolés et comparer les plans PROFILE sur restauration privée. Ne retenir une optimisation qu'avec identité des résultats et bénéfice mesuré.
4. B4 après B3. Donner un accès direct à la comparaison civile, vérifier navigation par clavier, lecture des tableaux, calcul et mise en page.
5. B5 après A6. Répéter les contrôles dans une copie renommée, indexer les versions, profils d'installation et chemins de données.
6. B6 après A1. Examiner le niveau de regroupement des observations, les valeurs manquantes, les répétitions et les sources. Pas de modification des observations.

## Population et critères B1 et B2

Scénarios S1, S2, S3 et X1, mois initiaux 1, 4, 7, 10. X1 est exploratoire. S2 reste présenté même en l'absence de solution. Sur le graphe des étapes déjà construit, retenir les arcs compatibles avec les bornes inférieures des durées nominales depuis l'origine et vers la destination, sans élagage de dominance qui suppose une attente libre. En cas de déconnexion garder le graphe initial pour le diagnostic. Toutes les variantes ont des durées au moins nominales. Pas de nouvelle connexion. Minimiser T puis E, avec E en centièmes de jour et T en jours depuis la même origine du temps. Les mois ont 30 jours. Attente gratuite en exposition, comptée dans T. Seuil neige 1 mm/j, col 2 200 m, vitesse sous neige divisée par deux.

Le plafond H est celui de chaque scénario. Budgets E en centièmes de jour égaux à H multiplié par 0, 25, 40, 50, 55, 65 et 100. Chaque comparaison utilise les mêmes plafonds absolus. Séparer modification du couple (T,E), gain ou perte de faisabilité, et changement de séquence d'arcs. Un ex æquo de vecteurs sur des tracés différents reste un ex æquo. Compter les observations appariées, indiquer explicitement les dénominateurs et exclure les doubles absences du taux de changement conditionnel. Ces budgets se recouvrent et ne constituent pas des répétitions indépendantes.

## B1

Témoin nominal identique au modèle gelé, testé contre tous les fronts de base. Pour chaque occurrence d'étape publier départ, attentes, heures, écart signé h − 7d, franchissement pendant la marche, état de fermeture et jours de neige modifiés. Distinguer la réévaluation au départ archivé du recalcul de trajectoire. Les heures continues sont connues au centième. Le plafond strict est appliqué par étape, sans report d'une fraction inutilisée à l'étape suivante.

Comparer au témoin, un facteur à la fois, les variantes suivantes avec attente libre et horizon H.

- Plafond par étape max(1, ⌈h/7⌉), autres règles au départ inchangées.
- Calendrier journalier avec 2d unités de progression, 2 unités un jour sec de neige et 1 un jour enneigé, dernière journée entamée comptée. Recalculer à chaque frontière mensuelle. Interdire toute traversée incluant un jour fermé. Cumuler les fractions sèches des jours occupés puis arrondir par étape.
- Mailles manquantes. Refaire le choix de la maille la plus enneigée à l'année sur les mêmes positions échantillonnées. Si la maille la plus proche de la grille totale manque de série nivale, utiliser la deuxième station complète la plus proche à cette position au lieu de la première. Mesurer le déplacement des stations et les fermetures modifiées. Ne jamais assimiler une donnée absente à zéro.
- Altitude maximale perturbée uniformément de −400 et +400 mètres, seulement pour la fermeture. Cette amplitude de stress ne borne pas toute l'erreur de terrain.

## B2

Même modèle nominal, mêmes cas et budgets, horizons H et ⌊0,8 H⌋. L'horizon réduit filtre les arrivées, sans déplacer la date de référence ni recalculer les budgets. Comparer chaque combinaison de trois libertés binaires.

- Tracé fixé à la liste d'arcs du témoin le plus rapide archivé du mois, ou parcours libre. Sur parcours fixé les étapes et leur ordre sont conservés, y compris les visites répétées.
- Départ initial obligatoire au jour 0 ou report possible jusqu'au jour 29 inclus. Le délai initial entre dans le temps et consomme l'horizon.
- Attente intermédiaire interdite ou libre après le premier mouvement, même si le parcours revient à l'origine.

Un parcours libre peut inclure un détour et un retour. L'interdiction des pauses n'interdit pas le mouvement. Pour chaque comparaison emboîtée, ajouter une seule liberté et vérifier que le meilleur couple ne se dégrade jamais. Compter les nouveaux budgets réalisables, les améliorations strictes et les égalités. Rapporter séparément les alternatives à même couple qui changent de tracé, en distinguant les horaires différents sur un même tracé lorsque c'est identifiable. Les effets conditionnels ne s'additionnent pas. N3 reste une pénalité de vitesse sur les liens moins documentés. Le changement de source climatique et les résultats N3 relèvent des sensibilités archivées. Ne pas en déduire de disparition physique des routes.

Les différences de règle ou erreurs découvertes pendant l'implémentation sont à documenter dans un fichier distinct. Conserver les contre-exemples et interrompre l'interprétation de tout témoin non reproduit.
