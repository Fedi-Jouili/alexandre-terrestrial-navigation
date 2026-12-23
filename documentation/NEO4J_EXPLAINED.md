# Comprendre le graphe

Le [guide de Neo4j](NEO4J_DOCKER_GUIDE.md) fournit les requêtes à exécuter. Les tables historiques et leurs sources retracent les observations disponibles. Les réseaux abstraits possèdent des identifiants indépendants. Les scénarios civils réemploient les lieux documentés et stockent séparément leurs paramètres, les attributs des étapes et leurs résultats.

Les relations GEO_STEP référencent les cellules climatiques et les clés ordonnées des segments. La requête de géométrie résout ces clés dans l’ordre de parcours. La contrainte de neige découle des paramètres et des cellules. La lecture d’un résultat conservé sert au contrôle de la nouvelle solution. L’interface affiche le type de calcul et sa provenance.

Pour suivre le code, consulter [l’import](../tools/neo4j_civil.py), [les requêtes et la résolution](../src/graphs/civil.py), [le composant de comparaison](../dashboard/components/civil.py) et [les tests](../tests/test_civil.py).
