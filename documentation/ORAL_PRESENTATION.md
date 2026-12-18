# Présentation orale (≈ 15 minutes) — trame

Support visuel : `poster/poster.pdf` et figures de `Data/figures/`. Chiffres : `results/key_numbers.json`.

## 1. Accroche et originalité (1 min 30)
« Alexandre a-t-il été un conquérant optimal ? La question est séduisante, mais que veut dire *optimal* ? Nous
avons utilisé la recherche opérationnelle pour rendre cette question précise, puis vérifié si les données
historiques permettent d'y répondre. » Originalité : croiser un graphe de connaissances historiques sourcé et un
modèle d'optimisation multicritère, en refusant de mélanger les deux.

## 2. Problématique (1 min)
Compromis entre valeur des villes (P), difficulté (D) et déplacement (C). Nous ne présupposons ni optimalité ni
non-optimalité.

## 3. Données (2 min) — montrer la carte du poster
* 10 sources obtenues sur 34 inventoriées, empreintes SHA-256.
* 25 épisodes référencés dans Arrien, **vérifiés automatiquement dans le texte** ; 24 localisés dans Pleiades.
* Anecdote méthodologique : la vérification a montré que la durée de 7 mois du siège de Tyr n'est pas chez Arrien
  mais chez Plutarque et Diodore.
* Biais : la couverture des lieux connus s'effondre vers l'est.

## 4. Graphes et Neo4j (1 min 30)
Graphe de connaissances : lieux, événements, sources, auteurs, observations ; chaque relation porte sa source.
Contrôles : 0 relation sans provenance, 0 orphelin. Démonstration possible d'une requête Cypher.

## 5. Modèle mathématique (2 min 30) — montrer la formulation du poster
Variables binaires d'arcs et de sommets ; trois objectifs ; conservation du flot ; MTZ. « Sans MTZ, le solveur
crée des cycles parasites dans 18 instances sur 30 : nous l'avons vérifié. » Généralise l'Orienteering Problem →
NP-difficile. Exemple jouet résolu à la main = résultat du solveur.

## 6. Algorithmes (2 min)
Plus courts chemins (cas polynomial), PLNE exacte (HiGHS), glouton, recherche locale, recuit simulé. Chaque
méthode validée contre une référence indépendante.

## 7. Résultats (2 min) — montrer le front de Pareto et le tableau des algorithmes
* PLNE : optimum prouvé dans 240 cas sur 240, jusqu'à 60 sommets.
* Heuristiques : optimum atteint dans 36,7 % (glouton) à 48,8 % (recuit) des cas.
* Multicritère : ε-contrainte 40,2 % du front exact, somme pondérée 17,2 % — la somme pondérée manque les points
  non supportés.

## 8. Retour à l'histoire et limites (1 min 30) — montrer la courbe de sensibilité
À ±20 % d'incertitude, la solution optimale ne reste la même que dans 75,3 % des cas ; à ±50 %, 48 %. Or P et D
ne sont pas mesurés dans les sources. Limites : source dominante, géographie moderne, pas de relief.

## 9. Conclusion et contribution (1 min)
« Notre réponse est négative mais rigoureuse : on ne peut ni affirmer ni infirmer l'optimalité d'Alexandre. Notre
contribution est une chaîne reproductible et testée qui montre précisément pourquoi, et quelles données seraient
nécessaires. »

## Conseils
* Toujours dire si une figure est historique ou synthétique (étiquette sur chaque figure).
* Ne jamais parler d'« itinéraire optimal d'Alexandre » : parler de « solution optimale d'une instance synthétique ».
