# 13. Textes prêts à intégrer

**Alexandre le Grand a-t-il choisi le bon trajet ?** (exploratoire, sous les hypothèses du modèle)
- Pella → Sestos : 20 j documentés, 17 j pour l'optimum ; la route par les étapes
  d'Arrien diffère de l'optimum de -0.1 % en longueur : l'écart tient au rythme, pas au trajet.
- Hindou Kouch 329 : 16–17 j documentés, 18 j pour l'optimum ;
  rythme de base équivalent 36 km/j **sur route plate**, soit 13.0 km/j **au sol**.
- **La neige ralentit, elle ne ferme pas** : la fermeture stricte des cols donne 39 j en avril
  et aucun trajet de janvier à mars, contre 16–17 j rapportés : règle réfutée.
- **Le plafond ε bat la somme pondérée** : Babylone → Suse, 9 compromis exacts, une somme pondérée
  n'en atteint que 4 ; avec 0,5 jour sec, 47 j et une autre route de
  432 km.
- Correspondance du sujet : Ship → Army / GeoParameters / NetVehicle ; Port → Place / NetNode ; Route/Leg → Route,
  Leg, GEO_STEP, GeoSegment / NetLeg ; WeatherZone → WeatherZone, ClimateCell / NetZone ; Regulation → Constraint,
  règle de neige / NetConstraint.

**Toute la campagne : l'ordre des villes** (exploratoire, relief continu, 30 km/j)
- Trajectoire documentée d'Ilion (334) à Babylone (323), 31 lieux : 603 jours de marche,
  14240 km.
- Meilleur ordre des mêmes villes, batailles imposées respectées : 587 jours ; l'ordre suivi coûte
  16 jours de plus (2.7 %).
- L'ordre suivi est le meilleur dans 4 des 5 phases où il pouvait varier ;
  Haute-Asie : rang 28 sur 362880, 15.6 jours de plus (Hindou Kouch
  franchi deux fois).
- Sans aucune contrainte (borne) : 503 jours, 66 de moins que l'ordre suivi
  des mêmes villes (13.1 %) ; la même boucle dans l'autre sens coûte 0.1 jour
  de plus.
- Contrôles : mailles de 1′ contre 2′, écart ≤ 1.8 % ; déserts deux fois plus lents, même meilleur
  ordre dans 6 phases sur 6.

**Transport de l'armée : la charge compte.** Durée minimale à 30, 20 et 12 km/j (mois documenté) : A1
17, 26, 47 j ; A2 16, 24, 41 j ;
A3 (329) 18, 28, 46 j ; A3 (327) 9, 14,
23 j ; A4 12, 18, 30 j.

**1. Problématique.** Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?

**2. Données et contraintes.**
- Sources antiques vérifiées : 220 observations, chacune avec son extrait.
- Climat moderne NASA POWER 2001–2025 (43 points, moyenne des maxima journaliers ; approximation
  déclarée).
- Contraintes physiques : neige, fermetures saisonnières, 4 jours d'eau, 30 jours de vivres.

**3. Neo4j et Cypher.**
- 117852 nœuds et 400550 relations.
- Relations du sujet : DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO.
- 19 réseaux expérimentaux, séparés du volet historique.
- 18/18 contrôles.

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
- 571 tests réussis.

**8. Conclusion.** Le graphe n'est pas un solveur ; il rend les contraintes explicites, traçables et à jour, et
c'est cette information qui fiabilise la décision.

**9. Limites.** Réseaux abstraits ; climat moderne ; ordres de grandeur déclarés ; confrontation historique
descriptive ; comparaison des tronçons exploratoire, conditionnelle au rythme de référence et au réseau reconstitué.
