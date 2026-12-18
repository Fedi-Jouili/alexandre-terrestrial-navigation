# 13. Textes prêts à intégrer

**1. Problématique.** Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin d'éclairer la prise de décision ?

**2. Données et contraintes.**
- Sources antiques vérifiées : 220 observations, chacune avec son extrait.
- Climat moderne NASA POWER 2001–2025 (43 points, moyenne des maxima journaliers ; approximation
  déclarée).
- Contraintes physiques : neige, fermetures saisonnières, 4 jours d'eau, 30 jours de vivres.

**3. Neo4j et Cypher.**
- 10974 nœuds et 38299 relations.
- Relations du sujet : DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO.
- 19 réseaux expérimentaux, séparés du volet historique.
- 15/15 contrôles.

**4. Modèles.**
- RCSPP : programmation dynamique et PLNE sur réseau espace-temps.
- PL des dépôts et son dual.
- Ouverture des dépôts par grand M.
- Pareto, ε-contrainte, somme pondérée.

**5. Couplage.** Contraintes Neo4j → 5 requêtes Cypher → adaptateur → solveurs → deux scénarios comparés → route
réécrite dans le graphe. Une modification dans le graphe change le résultat (mise à jour dynamique).

**6. Résultats.**
- Sans les contraintes du graphe, 11 plans sur 72 annoncés faisables sont
  irréalisables.
- Fichiers et Neo4j donnent la même solution (76/76).
- Exemple manuel des dépôts (M2, PL) : 11250 jour·km ; duaux 300 / 750.
- Étiquetage = PLNE sur 83/83 cas du banc conclus par la PLNE ; aucun désaccord.

**7. Validation.**
- Calculs manuels, énumération, formulation indépendante, dual explicite.
- 336 tests réussis.

**8. Conclusion.** Le graphe n'est pas un solveur ; il rend les contraintes explicites, traçables et à jour, et
c'est cette information qui fiabilise la décision.

**9. Limites.** Réseaux abstraits ; climat moderne ; ordres de grandeur déclarés ; confrontation historique
descriptive.
