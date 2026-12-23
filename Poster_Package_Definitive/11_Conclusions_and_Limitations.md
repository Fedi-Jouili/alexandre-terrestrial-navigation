# 11. Conclusion et limites

**Conclusion.** Le couplage graphe de connaissances – recherche opérationnelle fonctionne de bout en bout et
s'évalue :
- l'information structurée par le graphe change la décision : 11/72 plans
  faux sans elle ;
- le support Neo4j n'améliore ni l'optimum ni le temps, mais intègre, trace et propage les contraintes.

Les modèles exacts sont validés, et le tableau de bord compare des scénarios. Volet historique :
- la question « l'itinéraire historique était-il optimal ? » est **non testable** avec les sources disponibles ;
- les durées rapportées donnent une concordance large (Hindou Kouch 327), un calibrage (329) et un désaccord
  (Gédrosie) ;
- comparaison exploratoire des tronçons, sous les hypothèses du modèle : route proche de l'optimum là où elle est
  connue (Pella → Sestos) ; écart de durée expliqué par le rythme ; la traversée de 329 (13.0 km/j au sol,
  rythme de base de 36 km/j sur route plate) réfute la fermeture stricte des cols ; en Gédrosie,
  aucun rythme plausible n'explique la durée ;
- sur un front discret, l'ε-contrainte atteint des compromis qu'aucune somme pondérée ne trouve
  (5 sur 9 pour Babylone → Suse).

**Limites.**
- Réseaux abstraits de 22 nœuds au plus.
- Ordres de grandeur déclarés.
- Climat moderne.
- Eau modélisée en jours.
- Critères de ressources corrélés à la durée.
- Proposition 1 prudente.
- Pas d'indicateur de confort.
- Confrontation historique descriptive ; comparaison des tronçons exploratoire et conditionnelle au modèle.
