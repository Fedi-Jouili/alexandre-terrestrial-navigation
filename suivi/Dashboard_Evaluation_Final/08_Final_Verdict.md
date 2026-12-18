# 8. Verdict final (après corrections)

**1. Le tableau de bord répond-il au travail demandé ?**
- **Oui.**
  - L'accueil et les conclusions répondent désormais à la problématique du couplage.
  - Les concepts du sujet sont montrés avec leurs étiquettes réelles.
  - Les requêtes Cypher alimentent visiblement les modèles.
  - Les scénarios sont comparables et la mise à jour dynamique est démontrable.
- **Restent partiels**, et relèvent de la modélisation : la décision sur la vitesse, l'ordonnancement des étapes et une
  réglementation au sens juridique.

**2. Est-ce un véritable outil d'aide à la décision ?**
- **Oui, sur réseaux abstraits.**
  - Il calcule, compare et explique ;
  - il indique le plan conseillé, les contraintes respectées, les alertes et l'alternative efficace avec le coût du
    compromis ;
  - il distingue une infaisabilité démontrée d'un calcul non conclu.
- **Limite** : l'objectif reste lexicographique (budget ε seulement) ; on ne peut pas pondérer librement les critères.

**3. Les modèles de RO sont-ils visibles et compréhensibles ?**
- **Oui.** M1 (étiquetage et PLNE espace-temps), front (ε-contrainte), M2 (PL et dual) et M3 (grand M) sont formulés,
  résolus en direct sur des réseaux de référence, interprétés, et leurs limites sont données.

**4. Le rôle de Neo4j est-il suffisamment démontré ?**
- **Oui.**
  - La correspondance avec le sujet est montrée ;
  - la requête est reliée aux paramètres du modèle ;
  - le sous-graphe d'un réseau est explorable ;
  - une modification écrite dans la base change la solution en direct ;
  - le mode sans Neo4j est explicite.
- **Reste qualitatif** : l'apport propre de Neo4j par rapport à des fichiers. Le tableau de bord le dit honnêtement
  (76/76 identiques).

**5. Les cartes sont-elles correctes et suffisamment développées ?**
- **Oui.**
  - Données Pleiades, aucune coordonnée inventée, tracés schématiques déclarés, climat moderne déclaré ;
  - carte pleine largeur, clic → fiche pour quatre types d'objets, absences signalées.
- **Limites** : des marqueurs qui se recouvrent presque (rare) se départagent par le zoom ou la liste ; le tout premier
  clic après le chargement est parfois perdu (6 réussis sur 8 observés), il suffit de recliquer.

**6. Les comparaisons de scénarios sont-elles convaincantes ?**
- **Oui.**
  - L'information incomplète est rejouée dans le tableau (« NON, arrivée réelle jour 8 ») ;
  - l'explication est précise et n'apparaît que si les résultats diffèrent ;
  - même moteur et même palette sur les deux pages.

**7. Y a-t-il trop de pages ?**
- **Le problème de visibilité est résolu** : 18 pages en 6 groupes, toutes visibles ; les pages du sujet viennent en
  premier.
- **Le volume reste important** : le menu défile sur un petit écran.

**8. Des fonctionnalités sont-elles hors sujet ?**
- Elles sont désormais **regroupées et signalées** dans « Études complémentaires » : testabilité, atlas, analyse
  documentaire.
- Aucune ne se présente plus comme la réponse principale.

**9. Cinq principales qualités**
1. Couplage Neo4j → Cypher → solveurs réel, visible jusqu'aux paramètres du modèle, et modifiable en direct.
2. Solveurs exacts, et statuts de résolution honnêtes : une limite de temps n'est jamais une infaisabilité.
3. Récit cohérent : une problématique, un parcours, une réponse fondée sur des résultats vérifiés.
4. Séparation stricte entre l'histoire décrite et la décision calculée, expliquée à l'écran.
5. Fiabilité : 45 tests de non-régression de plus ; validation dans le navigateur des parcours de l'audit ; données,
   résultats et protocoles intacts.

**10. Cinq principales faiblesses restantes**
1. Décisions de navigation limitées : itinéraire et date de départ ; ni vitesse, ni ordonnancement.
2. Objectif lexicographique fixe ; pas de pondération libre des critères.
3. Réseaux abstraits et petits ; PLNE lente au-delà de 16 nœuds (gérée sur demande).
4. Réglementation réduite à des contraintes physiques et saisonnières.
5. Menu long et pages complémentaires très longues.

**11. Modifications encore souhaitables avant la soutenance**
- ~~Libérer le port 8501~~ : fait le 18/12 (le processus local n'existait plus ; conteneur de retour sur 8501). Vérifier
  la veille que Docker Desktop est démarré.
- Répéter la démonstration à 1 280 px.
- Faire relire l'application par une personne extérieure.
- **Aucune modification n'est bloquante.**

**12. Quelle note mérite-t-il ?**
- **16,5/20 au barème, fourchette prudente 15 – 17** (12,25 avant correction).
- Il s'agit d'une **auto-évaluation**, avec les limites indiquées dans `04_Grading_Comparison.md`.

**13. Est-il prêt à être présenté au professeur ?**
- **Oui**, avec la préparation de `07_Defense_Demonstration.md` : instance identifiée, préchauffage, écran.
- Les défauts critiques et importants de l'audit sont corrigés et vérifiés.
- Les faiblesses restantes sont des choix de modélisation, à présenter comme limites et perspectives.
