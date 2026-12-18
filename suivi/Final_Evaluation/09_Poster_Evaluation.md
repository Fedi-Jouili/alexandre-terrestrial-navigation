# 09 — Évaluation du poster

Le document évalué est le PDF réel `poster/poster.pdf` : 1 page de **841 × 594 mm (A1 paysage)**, régénéré le
2026-12-16. Il a été rendu en image (`evidence/E08_poster_render.png`) et son texte inspecté (E07, E12).
`Poster_Package_Final/` n'est **pas** un poster : c'est un dossier pour en construire un.

## Constat
- **Format et mise en page** : correct. A1 en trois colonnes, bandeau-titre, palette cohérente, encadrés titrés,
  badges de nature ([historique], [synthétique], [expérimental]). La hiérarchie visuelle est bonne de loin.
- **Contenu** : le poster est celui de la **v1** :
  - problématique « compromis valeur / difficulté / coût » ;
  - carte des épisodes ;
  - modèle tri-objectif ;
  - comparaison d'heuristiques sur 120 instances ;
  - front de Pareto ;
  - sensibilité.

  Il ne contient **ni** la non-testabilité (E2), **ni** Neo4j au sens du sujet (Army, Leg, Route, WeatherZone,
  Constraint), **ni** le tableau de bord, **ni** le climat, **ni** le RCSPP, la dualité ou le grand M. Ni la
  navigation ni le sujet de l'enseignant n'y apparaissent.
- **Comptes et chiffres à jour** : absents (aucun compte Neo4j, aucun nombre de tests, aucune comparaison de
  solveurs v3, aucune donnée climatique).
- **Identité académique** : **absente** (aucun auteur, groupe ni établissement), comme au premier audit (P1-08).
  Une section « Sources » existe.
- **Carte** : elle trace des segments droits « ordre narratif » entre lieux réels, contraire à la règle adoptée
  ensuite (« aucun trait entre les lieux »). La légende précise que ce n'est pas un itinéraire.
- **Lisibilité** : le texte des figures est petit (P2-13 du premier audit, non corrigé). Les axes du front de Pareto
  et de la figure du modèle sont illisibles à 2 m.
- **Place du contexte historique** : la colonne de gauche (contexte, problématique, critères, sources) est
  historique, comme la carte centrale. La RO occupe la moitié de la surface, sans les méthodes du cours mises en avant
  depuis.

## Améliorations, section par section (pour le poster définitif)
| Section | Proposition |
|---|---|
| Bandeau | Titre et sous-titre du sujet (aide à la navigation terrestre) ; **auteur, groupe, ESSAI**, année ; nature des résultats |
| Problématique | Une phrase : graphe de connaissances + RO pour un tableau de bord ; ce que les sources permettent ou non (Poster_Package_Final/01) |
| Correspondance avec le sujet | Petit tableau Ship → Army, Port → Place, Regulation → Constraint ; relations du sujet |
| Neo4j | Le **schéma réel** (`figures/neo4j/v3_neo4j_schema.png`) ; 10 273 nœuds, 35 571 relations, 14/14 contrôles ; **une** requête Cypher montrée (Q24 ou Q28) |
| Modèles | Une colonne RO avec trois équations au plus (RCSPP espace-temps, PL / dual des dépôts, grand M) et l'exemple M1 dessiné |
| Résultats | Bloc « Vérification » : 300/300, 60/60, dualité forte, test de mutation ; front M1 ; valeurs duales 300 / 750 |
| Tableau de bord | 2 captures (p16, p15) |
| Volet historique | Un seul bloc : la conclusion « non testable » (E2), la comparaison rétrospective (validation, calage, désaccord), le climat moderne déclaré |
| Conclusion et limites | 3 + 3 puces, dont le couplage graphe – RO non démontré de bout en bout (ou démontré, s'il est corrigé) |
| Références | 6 à 8 références (Irnich et Desaulniers, Lahdelma et Salminen, MTZ, Ehrgott, Neo4j, OR-Tools, sources antiques) |

**Verdict** : le poster actuel **ne représente pas** le projet. Note proposée pour le poster seul : **7/20** (forme
correcte, contenu obsolète, sans auteurs).
