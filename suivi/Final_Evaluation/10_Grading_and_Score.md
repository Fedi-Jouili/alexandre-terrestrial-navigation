# 10 — Notation

Aucun barème officiel n'est disponible dans le dépôt. Le barème indicatif de la mission est utilisé, **comme une
proposition**. Les notes reposent sur les preuves de `evidence/`, et non sur le volume de travail.

## 1. Barème proposé (20 points)
| Dimension | Max | Note | Justification | Points perdus | Correction nécessaire |
|---|---:|---:|---|---|---|
| Conformité au sujet | 4 | **2,0** | Entités, relations et requêtes du sujet présentes ; adaptation terrestre recevable | Aide à la décision non démontrée sur le domaine ; couplage graphe → solveur → décision absent de bout en bout ; validation de l'intérêt du couplage absente (NS) ; scénarios comparables seulement abstraits | Faire lire à p16 un réseau stocké dans Neo4j ; une expérience « avec / sans graphe » |
| Données et sources | 2 | **1,6** | Provenance exemplaire (extraits vérifiés, SHA-256), correctif climatique justifié, contradictions conservées | Réseau historique grossier, points de région, autonomies généralisées | Discussion, pas de recalcul |
| Modélisation et RO | 4 | **3,2** | Modèles corrects et vérifiés indépendamment : DP, PLNE espace-temps, PL et dual, grand M, Pareto, Proposition 1, simplexe pédagogique (v2) ; défaut N-21 trouvé et corrigé | Instances minuscules ; Proposition 1 v3 non informative ; critères redondants ; eau en jours indépendante de la chaleur | Discussion des limites ; au besoin, une instance plus grande |
| Neo4j et Cypher | 2 | **1,4** | Schéma riche, 23 contraintes, idempotence et persistance vérifiées, 30 requêtes, provenance | Rôle surtout documentaire ; pas de réseau d'optimisation dans le graphe ; aucune Route calculée | Voir conformité |
| Dashboard et aide à la décision | 2 | **1,1** | 16 pages fonctionnelles, testées ; solveurs en direct (p06, p16) ; gestion d'erreur Neo4j | Décisions limitées à des graphes figés ; pages du domaine descriptives ; surtout du précalculé | Un scénario paramétrable lu dans Neo4j |
| Validation scientifique | 3 | **2,1** | Validation algorithmique très solide (force brute, formulation indépendante, mutation, dualité) ; E2 rigoureuse (v2) | Validation historique peu discriminante (8–20 j), calage, désaccord ×4–5 ; aucune validation du couplage | Présenter honnêtement ; expérience de couplage |
| Qualité informatique et reproductibilité | 1,5 | **1,0** | 183 tests verts, Docker sain, secrets protégés, scripts générateurs | `ortools` et `pypdf` absents de `requirements.txt` ; README obsolète ; pas de notebook v3 ; pas de Git | Corrections locales (1 h) |
| Rapport et poster | 1,5 | **0,3** | Forme correcte | Rapport et poster de la v1 : ne représentent ni la v2 ni la v3 ; poster sans auteurs | Réécriture complète des deux (indispensable) |
| **Total** | **20** | **12,7** | | | |

## 2. Trois notes distinctes
| Note | Estimation centrale | Fourchette | Commentaire |
|---|---:|---:|---|
| 1. Qualité scientifique et technique (hors présentation) | **15/20** | 14 – 16 | Rigueur de vérification rare en 2e année ; données tracées ; Neo4j et Docker solides. Pertinence des instances et de la validation historique limitée |
| 2. Conformité aux attentes de l'enseignant | **10/20** | 8,5 – 11,5 | Le schéma du sujet est respecté, mais l'objectif central (outil d'aide à la décision optimisant la navigation, avec un couplage graphe – RO validé) n'est démontré que partiellement et hors du domaine |
| 3. Évaluation académique globale (tel que présenté aujourd'hui) | **12,5/20** | 11 – 13,5 | Rabaissée par un rapport et un poster obsolètes ; elle remonterait à environ 14–15 avec des livrables réécrits et le couplage démontré |

## 3. Incertitudes
- Le barème de l'enseignant est inconnu. S'il pondère fortement l'aide à la décision « réelle », la note 2 domine et
  le global baisse d'environ 1 point. S'il valorise la rigueur RO, le global monte d'environ 1 point.
- L'enseignant n'a pas validé la problématique.
- Le jugement sur le choix d'Alexandre (originalité ou hors-sujet partiel) dépend de l'enseignant.
- La soutenance orale n'est pas évaluée : une défense solide (voir 13) peut gagner 1 à 2 points.
