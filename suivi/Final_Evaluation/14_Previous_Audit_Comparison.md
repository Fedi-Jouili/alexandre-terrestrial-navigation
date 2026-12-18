# 14 — Comparaison avec le premier audit (12,4/20)

Le barème est celui d'`suivi/Audit/05_Professor_Evaluation.md`, appliqué à l'identique : 18 dimensions notées sur 20,
regroupées en 8 blocs pondérés (B1 15 %, B2 15 %, B3 20 %, B4 20 %, B5 10 %, B6 5 %, B7 5 %, B8 10 %).

**Avertissement.** Ce barème a été établi **avant** que le sujet de l'enseignant ne soit connu. Il ne contient
aucun critère de conformité au sujet : la comparaison mesure la progression scientifique, pas la conformité.

| Dimension | Initiale | Actuelle | Évolution | Justification (prouvée / seulement annoncée) |
|---|---:|---:|---:|---|
| Pertinence de la problématique | 11 | 12 | +1 | Prouvé : question reformulée en testabilité et résultat « non testable » argumenté (E2, suivi/Audit/11, 15). Le titre « conquérant optimal ? » et le rapport n'ont pas suivi |
| Originalité | 13 | 14 | +1 | Croisement graphe de provenance, RO et testabilité, inhabituel |
| Cohérence globale | 12 | 10 | −2 | **Régression** : 4 problématiques successives ; rapport et poster v1 face à un projet v3 ; documents qui divergent |
| Sources et données | 13 | 15 | +2 | Prouvé : 220 observations vérifiées, Quinte-Curce sans suppléments, correctif climat, licences |
| Analyse exploratoire | 12 | 12 | 0 | Peu d'évolution |
| Rigueur mathématique | 14 | 15 | +1 | Prouvé : dual explicite, Proposition 1 démontrée et testée, simplexe exact |
| Optimisation multicritère | 14 | 14,5 | +0,5 | Prouvé (supportées, E2). Le rapport garde « ε atteint tout le front » |
| Algorithmes | 12 | 14 | +2 | Prouvé : DP, PLNE espace-temps, séparation et évaluation, vérifiés indépendamment |
| Protocole expérimental | 11 | 14 | +3 | Prouvé : protocoles gelés avec empreintes, écarts consignés, graines |
| Validité des conclusions | 12 | 14 | +2 | Prouvé : conclusions prudentes, désaccords rapportés. Le rapport v1 conserve 2 formulations excessives |
| Théorie des graphes | 11 | 13 | +2 | Prouvé : réseau espace-temps, unimodularité (v2) |
| Neo4j | 10 | 13 | +3 | Prouvé : 30 requêtes, entrées du solveur par Cypher, idempotence et persistance. Rôle décisionnel limité |
| Validité historique | 14 | 14 | 0 | Rigueur accrue, mais validation rétrospective peu discriminante |
| Qualité du code | 14 | 14 | 0 | Bonne ; dépendances manquantes |
| Reproductibilité | 13 | 12 | −1 | **Régression** : ortools et pypdf non déclarés ; README obsolète ; pas de Git |
| Rapport | 12 | 8 | −4 | **Régression relative** : inchangé sur le fond, il ne représente plus le projet |
| Poster | 11 | 7 | −4 | Idem ; toujours sans auteurs |
| Documentation | 13 | 14 | +1 | suivi/Audit/16, guides, Poster_Package_Final |

| Bloc | Poids | Moyenne actuelle | Contribution |
|---|---:|---:|---:|
| B1 | 0,15 | (12 + 14 + 10) / 3 = 12,00 | 1,80 |
| B2 | 0,15 | (15 + 12) / 2 = 13,50 | 2,03 |
| B3 | 0,20 | (15 + 14,5) / 2 = 14,75 | 2,95 |
| B4 | 0,20 | (14 + 14 + 14) / 3 = 14,00 | 2,80 |
| B5 | 0,10 | (13 + 13) / 2 = 13,00 | 1,30 |
| B6 | 0,05 | 14,00 | 0,70 |
| B7 | 0,05 | (14 + 12) / 2 = 13,00 | 0,65 |
| B8 | 0,10 | (8 + 7 + 14) / 3 = 9,67 | 0,97 |
| **Total** | | | **13,2/20** (contre 12,4) |

**Lecture.**
- La progression scientifique est réelle et démontrée (+0,8). Elle est **freinée par la communication** : rapport et
  poster n'ont pas suivi.
- Avec le barème orienté sujet (document 10), la note est plus basse (12,7), car la conformité au sujet compte.
- Si le rapport et le poster étaient réécrits au niveau de la documentation (14), le même barème donnerait
  environ 13,7 à 14.
