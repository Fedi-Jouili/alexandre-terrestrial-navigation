# Questions difficiles et réponses

**1. Pourquoi ne pas avoir simplement calculé l'itinéraire optimal entre les villes réelles ?**
Parce qu'il faudrait des valeurs $P_i$ et $D_i$ pour chaque ville. Le notebook 03 montre qu'elles ne sont pas
documentées de façon homogène (aucune donnée monétaire intégrée, deux durées de siège chiffrées sur sept sièges).
Les inventer produirait un résultat d'apparence précise mais sans valeur scientifique.

**2. Votre problème est-il vraiment NP-difficile ?**
Oui. Avec $D\equiv 0$, maximiser $P$ sous la contrainte $C\le B$ est exactement l'Orienteering Problem, NP-difficile
(Golden et al., 1987). Toute instance de l'OP est donc une instance de notre problème scalarisé.

**3. Pourquoi MTZ plutôt que des contraintes d'élimination de sous-tours exponentielles (DFJ) ?**
MTZ est compacte ($O(|A|)$ contraintes) et simple à écrire avec PuLP. Sa relaxation est plus faible que DFJ, ce qui
ralentit les grandes instances ; sur nos tailles (≤ 60 sommets), toutes les instances sont résolues à l'optimum en
quelques secondes, donc ce choix est suffisant. Pour de plus grandes instances, on ajouterait des coupes DFJ à la
volée (séparation).

**4. Comment savez-vous que votre PLNE est correcte ?**
Trois vérifications indépendantes : l'exemple jouet résolu à la main ; l'égalité avec l'énumération exhaustive de
tous les chemins (tests automatiques et 20 instances au notebook 06) ; et l'expérience « sans MTZ » qui montre que
la contrainte élimine bien les solutions artificielles.

**5. Pourquoi la somme pondérée ne trouve-t-elle pas tout le front ?**
Elle ne peut atteindre que les points sur l'enveloppe convexe du front (points supportés). En optimisation
combinatoire, beaucoup de points Pareto sont non supportés. L'ε-contrainte les atteint ; nos mesures le
confirment (40,2 % contre 17,2 % de couverture).

**6. Pourquoi l'ε-contrainte ne trouve-t-elle pas 100 % du front ?**
Parce que la grille des $\varepsilon$ est finie (8 × 8 dans le benchmark). Avec une grille assez fine (ou une
méthode adaptative), elle trouverait tous les points ; c'est un compromis temps/complétude.

**7. Votre hypervolume dépend du point de référence. Est-ce un problème ?**
Oui, c'est une propriété connue. Nous fixons la référence au nadir du front exact décalé de 10 % de l'étendue, la
même pour toutes les méthodes d'une instance, et nous rapportons un **ratio** à l'hypervolume exact, ce qui rend
les comparaisons entre méthodes cohérentes.

**8. Pourquoi ne pas avoir utilisé NSGA-II ?**
Sur nos tailles, le front exact est calculable ; une métaheuristique évolutionnaire n'apporterait qu'une
approximation de ce que nous connaissons exactement. NSGA-II serait pertinent pour des instances où l'énumération
et l'ε-contrainte exacte deviennent trop coûteuses.

**9. Vos heuristiques sont faibles. Pourquoi les garder ?**
Elles illustrent l'écart entre solution rapide et solution optimale, mesuré rigoureusement. Leur faiblesse
s'explique : dans un graphe creux, insérer un sommet exige que deux arcs précis existent. Les améliorer (voisinages
plus riches, fermeture métrique) est une perspective.

**10. Les distances de 12 828 km entre épisodes représentent-elles la marche d'Alexandre ?**
Non. Ce sont des distances à vol d'oiseau entre lieux consécutifs du registre : une borne inférieure grossière, sur
une géographie moderne. Nous ne présentons aucun itinéraire réel.

**11. Comment avez-vous évité de confondre l'époque romaine et celle d'Alexandre ?**
Les réseaux routiers (ORBIS, Itiner-e, DARMC) sont classés « méthodologie » et non utilisés comme données ; les
relations `connectsWith` de Pleiades sont marquées « non datées » dans Neo4j ; la base des ports est signalée comme
majoritairement romaine.

**12. Votre graphe Neo4j sert-il vraiment à quelque chose ?**
Il rend la provenance interrogeable : pour toute observation, on obtient l'auteur, l'œuvre et le passage, et on
voit immédiatement les divergences (Tyr : Plutarque et Diodore, pas Arrien). Ses indicateurs de graphe sont
interprétés comme des propriétés de la documentation, pas de l'Antiquité.

**13. Corrélation, causalité : que pouvez-vous dire des choix d'Alexandre ?**
Rien de causal. Nos résultats expérimentaux portent sur des graphes synthétiques ; nos observations historiques
décrivent une séquence. Relier les deux exigerait des paramètres mesurés que les sources ne fournissent pas.

**14. Pourquoi votre analyse de sensibilité est-elle pertinente pour l'histoire ?**
Elle répond à : « si l'on connaissait les paramètres avec une erreur de ±ε, une conclusion d'optimalité
resterait-elle valable ? » À ±20 %, la même solution n'est optimale que dans 75,3 % des cas ; à ±50 %, dans 48 %.
Les paramètres historiques seraient, au mieux, connus avec cette imprécision.

**15. Quelle est votre contribution, finalement ?**
(1) Une chaîne reproductible et testée, de la donnée brute au résultat ; (2) un modèle formel validé ;
(3) une mesure quantitative de la fragilité des conclusions d'optimalité ; (4) une reformulation défendable de la
problématique en termes de conditions de données.

**16. Les années « 334 av. J.-C. » sont-elles des faits ?**
Ce sont des conversions modernes. Arrien date par archontes et mois attiques (ex. Gaugamèles : mois Pyanepsion,
archontat d'Aristophane) ; nous conservons ces datations d'origine comme observations et signalons les années
comme conventionnelles.
