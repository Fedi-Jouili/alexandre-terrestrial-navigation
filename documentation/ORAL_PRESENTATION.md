# Trame de soutenance

**Fedi Jouili · ESSAI · Université de Carthage · 2e année, groupe A**

## Ouverture

« Une caravane peut-elle traverser un territoire plus lentement et réduire fortement sa marche en climat sec ? Entre Sardes et Suse, le choix dépend du mois, des liaisons qu’on accepte et du coût de l’attente. J’ai construit un outil qui rend ces hypothèses visibles. »

## Cadre et données

Situer Alexandre et montrer la carte descriptive. Expliquer que les relais cités par Hérodote et les archives de voyageurs motivent la simulation civile. Faire préciser la différence entre une mention, un tracé connu et un corridor obtenu sur une grille. Souligner la différence de couverture entre l’ouest et l’est.

## Modèles

Présenter les 19 réseaux de contrôle. Dans M1, les ressources et les dates déterminent les transitions admissibles. M2 relie une variation de capacité à la valeur marginale dans un programme linéaire. M3 décide de l’ouverture d’un dépôt. Pour les trajets civils, l’état devient le couple lieu–jour et le coût cumulé est l’exposition. Une contrainte fixe le plafond d’exposition, le solveur minimise la durée restante à parcourir.

## Démonstration

Suivre le [parcours chronométré](DASHBOARD_PRESENTATION_GUIDE.md). Commencer avec le trajet rapide S3, puis comparer S1 sans plafond et sous 50 jours secs. Justifier les 55 jours supplémentaires par la différence entre deux solutions. Seuls 22 jours du second parcours sont de l’attente. Le reste dépend des étapes et des conditions rencontrées. Afficher ensuite S2 pour expliquer une infaisabilité.

## Validation et conclusion

« Dijkstra retrouve les premières arrivées. Les contrôles en programmation entière portent sur des sous-graphes. La longueur d’un parcours peut être compatible avec un texte ancien alors que sa durée ne l’est pas. L’échec du test de non-redondance en juillet reste un résultat du protocole. L’outil permet de choisir entre des hypothèses de transport civil et de montrer où les informations manquent. »

Terminer sur le prolongement le plus utile, chiffrer le coût des jours d’arrêt, puis tester d’autres règles de liaison sur de nouvelles données avec un autre gel.
