# 1. Vue d'ensemble

**Problématique.** Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?

**Objectifs.**
1. Graphe Neo4j conforme au schéma du sujet, avec la provenance des données historiques.
2. Extraction par Cypher des paramètres et des contraintes.
3. Modèles exacts validés : RCSPP (programmation dynamique, PLNE), PL et dualité, grand M, multicritère.
4. Démonstration expérimentale de l'apport du couplage.
5. Tableau de bord comparant deux scénarios.
6. Comparaison exploratoire, conditionnelle au modèle, de quatre tronçons documentés avec leur optimum.

**Volets.**
- *Historique* (descriptif) : 220 observations vérifiées, 16 effectifs,
  19 ravitaillements, 15 épisodes météo, 22 paramètres,
  43 points climatiques modernes.
- *Expérimental* (abstrait) : 19 réseaux enregistrés dans Neo4j.
- *Tronçons d'Alexandre* (exploratoire) : quatre tronçons, 99711 étapes et 89 solutions
  dans Neo4j ; voir `experiments/NOTE_alexandre_exploratoire.md` (copie : `tables/NOTE_alexandre_exploratoire.md`).
