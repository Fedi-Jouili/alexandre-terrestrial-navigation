# 13 — Questions de jury (26), par difficulté

Format de chaque question : **Pourquoi** l'enseignant la pose · **Réponse correcte** · **Preuves** · **À éviter**.

## Niveau 1 — Attendues

**Q1. Pourquoi Alexandre le Grand pour un sujet de navigation ?**
- *Pourquoi* : tester la conformité.
- *Réponse* : la consigne orale autorisait le terrestre. Une armée en marche a un véhicule (l'armée et ses
  ressources), des escales, des contraintes, une météo et des itinéraires. C'est le premier cas de navigation
  terrestre documenté sur plus de 20 000 km, avec des sources lisibles.
- *Preuves* : schéma Neo4j ; correspondance Ship → Army, etc.
- *À éviter* : « parce que c'est original » sans la correspondance avec le sujet.

**Q2. Où sont Ship, Port, Regulation, WeatherZone, Route, Leg ?**
- *Réponse* : Army, Place, Constraint, WeatherZone, Route, Leg, plus les 5 relations exigées.
- *Preuves* : requête lancée en direct en p04, ou `evidence/E02`.
- *À éviter* : réciter les nombres sans savoir les retrouver.

**Q3. Montrez une requête Cypher qui alimente un modèle.**
- *Réponse* : Q28 (`solver_inputs`) : arcs, ressources des étapes, distances, zones climatiques ; `solver_parameters`
  pour les besoins.
- *Preuves* : `src/graphs/logistics_kg.py`.
- *À éviter* : prétendre que la page 16 lit Neo4j. Elle ne le lit pas (sauf correction A4).

**Q4. Que représentent les « régulations » dans votre cas ?**
- *Réponse* : des contraintes physiques et logistiques (neige, chaleur, pluie, col, eau ≤ 4 j, vivres ≤ 30 j). Ce
  ne sont pas des normes juridiques.
- *À éviter* : parler de « lois de la guerre ».

**Q5. Quelles données climatiques utilisez-vous, et pour quelle époque ?**
- *Réponse* : NASA POWER (MERRA-2) 2001–2025, moyenne des maxima journaliers recalculée. C'est une approximation
  déclarée, pas le climat antique.
- *Preuves* : `PROTOCOL_v3_ecarts.md`.
- *À éviter* : dire que c'est le climat de 330 av. J.-C.

**Q6. Combien de tests, et que testent-ils ?**
- *Réponse* : 183 :
  - 59 pour le tableau de bord ;
  - 35 pour la testabilité ;
  - 24 pour la logistique ;
  - 23 pour l'optimisation ;
  - 10 pour le simplexe ;
  - 10 pour les données ;
  - et d'autres.

  La force brute et le test de mutation en font partie.
- *À éviter* : « tout est prouvé correct ».

**Q7. Le tableau de bord est-il connecté aux solveurs ?**
- *Réponse* : oui, en p06 et p16 (étiquetage et PLNE OR-Tools en direct, 0,3 à 0,6 s). Sur des réseaux abstraits.
- *Preuves* : démonstration avec les curseurs.

## Niveau 2 — Méthodes

**Q8. Définissez l'état de votre programmation dynamique et justifiez la dominance.**
- *Réponse* : (étape, date, eau, vivres, jours sans eau). Dominance à étape et date égales, si les ressources
  sont au moins égales et le déficit au plus égal. Elle est valide parce que les transitions sont monotones.
- *À éviter* : une dominance entre dates sans attente explicite.

**Q9. Pourquoi un réseau espace-temps ?**
- *Réponse* : la durée d'un arc dépend de la date (neige). Le temps n'est pas FIFO, donc l'attente doit être une
  décision ; le réseau espace-temps la rend explicite.

**Q10. Écrivez la PLNE et justifiez M.**
- *Réponse* : flot unitaire, ressources W, F, Δ. Les valeurs M_W = W̄ + c_max, M_F et M_Δ sont minimales pour
  relâcher la contrainte quand x = 0.
- *À éviter* : « M = 10⁶ ».

**Q11. Votre PLNE peut-elle « tricher » avec la variable de manque g ?**
- *Réponse* : oui, elle peut gonfler g, mais elle paie exactement autant de jours de déficit : le déficit minimal et
  l'arrivée sont inchangés. C'est confirmé sur 450 instances.
- *À éviter* : nier la possibilité.

**Q12. Écrivez le dual du PL des dépôts et interprétez 300 et 750.**
- *Réponse* : u libre (bilans), v ≤ 0 (capacité), w ≥ 0 (couverture). Un jour de besoin en plus sur S–A coûte la
  distance de A (300 km) ; sur les arcs suivants, celle de B (750 km), car A est plein.
- *Preuves* : `03_Formulations_mathematiques.pdf`, différences finies.

**Q13. Que vaut la dualité forte ici, et comment l'avez-vous vérifiée ?**
- *Réponse* : z_P = z_D = 11 250. Le dual est écrit explicitement et résolu séparément ; les écarts
  complémentaires sont nuls ; 60/60 instances.

**Q14. Pourquoi M = 30 dans q ≤ M·z ?**
- *Réponse* : q_k ≤ F − a_k ≤ F = 30 jours ; c'est la plus petite valeur valide.

**Q15. Qu'est-ce qu'une solution efficace non supportée ? En avez-vous ?**
- *Réponse* : un point du front invisible à toute somme pondérée. E2 : 75 % des chemins efficaces ne sont pas
  supportés. Exemple de test : (2,2 ; 2,2).
- *À éviter* : confondre avec une solution dominée.

**Q16. Comment construisez-vous un front exact ?**
- *Réponse* : par ε-contrainte, ε ← δ* − 1, sur des objectifs entiers.
- *À éviter* : « la somme pondérée donne tout le front ».

## Niveau 3 — Validation et critique

**Q17. Que prouve « 300/300 » ?**
- *Réponse* : l'exactitude sur cette famille d'instances (petites, 71 % infaisables). La correction générale repose
  sur la preuve de dominance et sur les M. L'audit l'a recontrôlée sur 150 instances plus grandes.
- *À éviter* : « c'est prouvé en général ».

**Q18. Racontez l'erreur du stock négatif.**
- *Réponse* : seule la couverture du dernier arc était imposée. Le banc l'a détectée (6/60). La contrainte
  y_k ≥ τ_k a été ajoutée, avec un test de non-régression ; ce test échoue bien sur le code fautif (test de
  mutation).
- *À éviter* : la minimiser.

**Q19. Votre validation historique valide-t-elle le modèle ?**
- *Réponse* : faiblement :
  - 327 tombe dans une plage large (8 à 20 j) ;
  - 329 sert au calage ;
  - la Gédrosie est en désaccord (×4–5) ;
  - les Portes persiques montrent que f est probablement trop bas.

  Ce sont des cohérences et des désaccords, pas des preuves.
- *À éviter* : « le modèle retrouve l'histoire ».

**Q20. Pourquoi les 36 alternatives sont-elles toutes « possiblement efficaces » ?**
- *Réponse* : les boîtes sont indépendantes par alternative, alors que les paramètres sont communs : la Proposition 1
  est donc prudente. Les scénarios communs sont plus informatifs (5 efficaces partout, 26 jamais).
- *À éviter* : en faire un résultat décisionnel.

**Q21. Alexandre a-t-il suivi un itinéraire optimal ?**
- *Réponse* : la question est non testable avec les sources disponibles. Les conditions C-A à C-D et les hypothèses
  H1–H5 ne sont pas satisfaites (E2, matrice v2). C'est un résultat, pas un échec.
- *À éviter* : « oui » ou « non ».

**Q22. Pourquoi ne pas optimiser les vraies routes d'Alexandre ?**
- *Réponse* :
  - les données nécessaires manquent (distances de route, points d'eau, capacités) ;
  - E2 montre la non-testabilité ;
  - un choix éthique : pas d'optimisation de marche militaire sur une géographie réelle.

  Les méthodes sont démontrées sur des réseaux abstraits, et le schéma Neo4j est prêt pour un véhicule civil.
- *À éviter* : se contredire avec un poster qui trace des itinéraires.

## Niveau 4 — Difficiles

**Q23. En quoi Neo4j est-il indispensable ? Un CSV ne suffirait-il pas ?**
- *Réponse* : provenance traversable (observation → passage → source → auteur) ; contraintes liées aux arcs et aux
  mois (SUBJECT_TO) ; entrées du solveur par une requête.
- *Limite à reconnaître* : les démonstrations d'optimisation ne lisent pas encore le graphe (sauf correction A4).
- *À éviter* : « Neo4j est plus rapide ».

**Q24. Où est validé l'intérêt du couplage graphe – RO, exigé par le sujet ?**
- *Réponse honnête actuelle* : il n'est pas validé expérimentalement.
- *Réponse si B1 est fait* : on compare le coût et les violations quand les contraintes du graphe sont lues ou
  ignorées.
- *À éviter* : renvoyer à 183 tests.

**Q25. Votre modèle d'eau ignore la chaleur dans le déficit : pourquoi ?**
- *Réponse* : l'autonomie est documentée en jours (Diodore 17.49), sans volume connu ; c'est une limite déclarée.
  Une variante en volume, V / W(T), est possible.

**Q26. Le projet a-t-il tenu en un mois, et qu'auriez-vous retiré ?**
- *Réponse* : il a dépassé le cadre. À retirer en priorité : les heuristiques v1 et une partie de la SMAA. À garder :
  Neo4j + RCSPP + PL / dual + Pareto + tableau de bord.
- *À éviter* : défendre chaque ajout.
