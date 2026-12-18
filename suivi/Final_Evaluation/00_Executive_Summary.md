# 00 — Synthèse de l'évaluation finale indépendante (2026-12-16)

**Objet** : projet de recherche opérationnelle « Aide à la navigation terrestre — Alexandre le Grand », évalué au
niveau d'une 2e année d'école d'ingénieurs (ESSAI). Aucun fichier du projet n'a été modifié pendant l'audit. Les
vérifications sont dans `evidence/`.

## Note
| Note | Centrale | Fourchette |
|---|---:|---:|
| Qualité scientifique et technique | **15/20** | 14 – 16 |
| Conformité au sujet de l'enseignant | **10/20** | 8,5 – 11,5 |
| **Évaluation académique globale (en l'état)** | **12,5/20** | 11 – 13,5 |

Le barème du premier audit, appliqué à l'identique, donne **13,2/20** contre 12,4. La progression est réelle mais
freinée par les livrables écrits.

## Ce qui a été vérifié indépendamment
- **Tests** : 183 tests réussis, 0 échec, 0 ignoré (relancés, E01).
- **Neo4j** :
  - 10 273 nœuds, 35 571 relations, 23 contraintes, 27 index ;
  - relations du sujet DEPARTS_FROM 14, ARRIVES_AT 14, CROSSES 34, SUBJECT_TO 44, APPLIES_TO 7 ;
  - 5 Route documentées ;
  - réimport idempotent et persistance après redémarrage réel (E02, E03).
- **Modèles de RO** :
  - RCSPP : étiquetage = PLNE = explorateur exhaustif **écrit par l'audit**, 150/150 sur des instances plus
    grandes que celles du projet ;
  - PL des dépôts et grand M = formulation et énumération indépendantes, 120/120 dont 57 infaisables ;
  - dualité forte vérifiée ;
  - Proposition 1 cohérente sur tous les sommets ;
  - exemples M1, M2 et M3 recalculés à la main (E04, E05).
- **Non-régression** : l'ancienne erreur du stock négatif, réintroduite dans une copie, est **détectée** par le
  test (E04).
- **Tableau de bord** : sain dans Docker (HTTP 200, OR-Tools présent) ; 16 pages sans exception (AppTest) ; calcul
  en direct de 0,25 à 0,6 s.

## Principales insuffisances
1. **P0 — Rapport et poster de la v1** : aucune mention de la non-testabilité, de la navigation, du tableau de bord,
   de la dualité, du grand M ou du climat. Le poster n'a pas d'auteurs. Les livrables ne représentent pas le projet.
2. **P0 — Couplage graphe → solveur → décision non démontré de bout en bout** : les démonstrations d'optimisation
   (page 16) n'utilisent pas Neo4j ; le graphe ne contient aucun réseau abstrait ni aucune Route calculée. La
   validation de l'intérêt du couplage, exigée par le sujet, est absente.
3. **P1 — Aide à la décision surtout démonstrative** : un réseau abstrait figé de 4 nœuds ; les pages du domaine sont
   descriptives ; les comparaisons sont précalculées.
4. **P1 — Validation historique peu discriminante** : une plage de 8 à 20 jours, un calage, un désaccord d'un facteur
   4 à 5.
5. **P1 — Reproductibilité** : `ortools` et `pypdf` non déclarés ; README obsolète ; problématique non stabilisée.

## Corrections prioritaires (détail : 12)
- A1 et A2 : réécrire le rapport et le poster.
- A3 : fixer une problématique unique.
- A4 : faire lire à la page 16 un réseau abstrait stocké dans Neo4j, puis B1 (expérience « avec / sans graphe »).
- A5 et A6 : dépendances et README.

## Verdict
Le projet **n'est pas prêt à être remis en l'état**, à cause des livrables écrits et du couplage exigé. Le cœur
scientifique et technique est solide et vérifié. **Il faut garder le sujet** et recentrer la présentation sur la
navigation (détail : 15).
