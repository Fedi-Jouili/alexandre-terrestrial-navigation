# Métadonnées de captures du 17/12 écrasées le 18/12 (erreur, consignée)

Le 18/12 à 12 h 51, `tools/dashboard_screenshots.py` a réécrit dans `dashboard/screenshots/` les fichiers
`captures.json`, `captures_climat.json`, `captures_hydrographie.json`, `captures_comparaison.json` et
`captures_neo4j_avant.json`, sans archivage préalable. Ce sont des métadonnées (page, hauteur, graphiques rendus),
pas des résultats scientifiques ; les captures PNG du 17/12 sont, elles, archivées dans ce dossier.

## Récapitulatif de la série complète du 17/12 (18 pages, conteneur Docker, 1 600 px)

Reconstitué mot pour mot d'après la sortie de l'outil conservée dans le journal de la session (colonnes : page,
statut, hauteur de la page, graphiques dessinés / présents, titre) :

```
accueil      ok                 2401 px  graphiques 0/0  « Aide à la navigation terrestre par la recherche opérationnelle »
contexte     ok                 2549 px  graphiques 2/2  « Contexte historique »
atlas        ok                 4099 px  graphiques 4/4  « Atlas de la campagne »
donnees      ok                 3082 px  graphiques 3/3  « Données et qualité »
neo4j        ok                 5896 px  graphiques 4/4  « Neo4j et Cypher : le graphe de connaissances »
modele       ok                 2091 px  graphiques 1/1  « Modèles mathématiques de recherche opérationnelle »
laboratoire  ok                 2942 px  graphiques 4/4  « Laboratoire d'optimisation »
e1           ok                 3903 px  graphiques 7/7  « E1 — Les méthodes simples trouvent-elles l'optimum ? »
e2           ok                 4419 px  graphiques 7/7  « E2 — Peut-on reconnaître un optimisateur à ses choix ? »
incertitude  ok                 2636 px  graphiques 2/2  « Incertitude et analyse de sensibilité »
testabilite  ok                 9042 px  graphiques 5/5  « Testabilité historique »
conclusions  ok                 3296 px  graphiques 0/0  « Conclusions »
armee        ok                 2798 px  graphiques 2/2  « Fiche du système de déplacement : l'armée d'Alexandre »
episodes     ok                 2771 px  graphiques 2/2  « Analyse documentaire des épisodes »
logistique   ok                 2550 px  graphiques 2/2  « Logistique et climat »
decision     ok                 3623 px  graphiques 3/3  « Aide à la décision et comparaison des scénarios »
couplage     ok                 2681 px  graphiques 2/2  « Valeur ajoutée du couplage et validation des modèles »
cartographie ok                 2328 px  graphiques 7/7  « Cartographie et comparaison des trajectoires »
```

## Captures thématiques du 17/12 (une page chacune)

Leur contenu (une entrée « cartographie, ok, 7/7 graphiques » et une hauteur) n'est pas reconstitué : le journal ne
permet pas d'attribuer chaque hauteur à sa capture avec certitude. Toutes indiquaient « ok » et aucune exception.
