# Utiliser les 18 pages

Consulter le [bilan final](../CONSOLIDATION/BILAN_FINAL.md) pour le périmètre des tests. Ouvrir [l’accueil local](http://127.0.0.1:8501). Vérifier l’instance et l’état de la connexion dans la barre latérale. Le mode Présentation donne les principaux résultats. Le mode Exploration détaille les calculs.

| Étape | Pages conseillées | Ce qu’il faut examiner |
|---|---|---|
| Poser la question | Accueil, Contexte historique, Atlas | Origine des épisodes, absence de localisation inventée |
| Qualifier les sources | Données et qualité, Fiche du système, Analyse documentaire, Logistique et climat | Pertes de couverture, unités, inconnues |
| Lire les contraintes | Neo4j et Cypher | Schéma, requêtes et provenance |
| Vérifier les modèles | Modèles mathématiques, Laboratoire | Contraintes, PLNE, dualité, fronts sur exemples |
| Décider | Aide à la décision, Cartographie et trajectoires | Réseaux abstraits, calcul civil, comparaison côte à côte |
| Interpréter | Valeur ajoutée du couplage, E1, E2, Incertitude, Testabilité historique, Conclusions | Contrôles, limites et portée historique |

## Comparer deux simulations civiles

1. Ouvrir [Cartographie](http://127.0.0.1:8501/cartographie) puis **Transport civil**. Le bandeau initial désigne les résultats enregistrés de S3 en janvier et en juillet.
2. Garder les valeurs par défaut et utiliser **Calculer A et B depuis Neo4j**. Le bandeau de calcul direct confirme la lecture des paramètres, la programmation dynamique et Dijkstra. Les deux parcours se superposent. Le rouge est dessiné plus fin pour laisser le bleu visible.
3. Sélectionner S1 dans les deux colonnes, départ en juillet, fermeture à 2 200 m, facteur sous neige de 0,5. Laisser le plafond A vide et saisir 50 pour B. Relancer. Comparer les écarts, la part hypothétique et les 42 points du front. Une modification non soumise ne remplace pas le dernier résultat.
4. Pour isoler un facteur, ne modifier qu’un réglage à la fois. Les seuils 1 800, 2 200 et 2 600 m ou les facteurs 0,3, 0,5 et 0,7 correspondent à des explorations. Une combinaison interactive ne change pas le protocole.
5. Essayer S2 ou un plafond de 4 jours sur S3 en juillet. Dans le premier cas le réseau est coupé. Dans le second il existe un parcours sans plafond. Les deux diagnostics se distinguent par l’arrivée minimale sans plafond et le front.
6. Dans les couches, activer séparément les épisodes d’Alexandre, les lieux, le relief, la neige du mois A, les liaisons selon leur période et les deux parcours. La légende fournit la couleur. Les tirets indiquent les classes incertaines. La neige est en mm/j, le seuil en mètres et l’exposition en jours équivalents de marche. Les trajets ne sont jamais des tracés antiques prouvés.
7. Activer **Expliquer le coût d’une étape**, choisir A ou B puis l’étape au clavier. Lire départ, jours, heures de marche, source, maille, neige et segments. Sur S3 en juillet, les deux étapes donnent 31,97 heures pour cinq jours nominaux. La première dépasse sept heures. Les jours se calculent avant arrondi des heures pour affichage. Les points du front sont discrets. Les traits d’un graphique ne créent aucune solution intermédiaire.

## Lire la provenance et les limites

- Les exemples enregistrés utilisent les résultats du gel, les profils fins et un extrait local de 237 étapes distinctes. Le calcul direct consulte les paramètres et les relations de Neo4j. La fiche rapproche chaque segment de son profil. La [base vérifiée](../CONSOLIDATION/preuves/lecture_graphe.json) fournit les heures de toutes les étapes. Sur un ancien volume sans heures, une reconstruction signalée est possible si le profil est disponible. Une contradiction ou un profil indisponible empêche de certifier le détail.
- La connexité du graphe fin ne garantit pas la faisabilité après filtrage des étapes et du calendrier. La liaison expérimentale étudiée dans C pour S2 reste hors des scénarios de référence. Les ressources aux 172 haltes intermédiaires restent inconnues. Un jour d’attente ne consomme aucune exposition dans cette simulation.
- Pour les chiffres détaillés, ouvrir **Données et qualité**, **E1** et **E2**. Le [rapprochement des anciens libellés](../CONSOLIDATION/preuves/lecture_interface.json) distingue les libellés déplacés, les totaux absents et la matrice V2. L’accueil et les conclusions ne reprennent pas chaque résultat.
- Les contrôles de largeur concernent la vue civile à 320, 420 et 1 440 pixels. La restitution par lecteur d’écran reste à vérifier.

## En cas de problème

- Vérifier `docker compose ps` et les ports locaux. La page historique peut relire un instantané. Le calcul civil direct requiert la base importée. Un message d’échec ou un résultat enregistré ne vaut pas validation en direct.
- Le premier appel sur S1 lit plus de cent mille étapes. Attendre le bandeau de fin avant de modifier les paramètres. Sur écran étroit les comparaisons apparaissent l’une sous l’autre.
- Si une table manque, restaurer la table indiquée depuis la copie de recherche puis recharger. Un contrôle du chemin et des métadonnées précède l’utilisation du cache CSV/JSON.
- Les [instructions de réimport](REPRODUCTIBILITE.md) permettent de rétablir une base vierge. Ne jamais supprimer le volume pour résoudre un problème d’affichage.
