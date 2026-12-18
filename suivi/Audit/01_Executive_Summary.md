# 01 — Synthèse de l'audit

> Audit indépendant du projet « Alexandre le Grand — Le conquérant optimal ? », réalisé le 2026-12-10.
> Aucun fichier du projet n'a été modifié ; aucune correction n'a été faite. Les vérifications sont décrites et
> datées dans `02_Complete_Scientific_Audit.md` (§14, 40 vérifications).

## Verdict

Le projet est **techniquement solide et entièrement reproductible**, mais **sa présentation promet plus que ce
qu'il démontre**. Le modèle d'optimisation est correct et validé ; les données historiques sont tracées avec soin ;
toutes les sorties ont été régénérées à l'identique dans une copie propre. En revanche, la problématique du titre
n'est pas traitée, et plusieurs conclusions écrites dépassent les preuves.

**Note indicative : ≈ 12,4/20** (fourchette 11,5–13,5) selon le barème explicité dans
`05_Professor_Evaluation.md`. Elle ne remplace pas le barème officiel du professeur. Après les corrections
prioritaires (≈ 6 h 30 de travail) : ≈ 13,4 ; après les améliorations recommandées : ≈ 14,1.

**Prêt pour la soutenance : non, pas en l'état.** Prêt après l'étape 1 du plan de correction.

## Ce qui a été vérifié et tient

| Élément | Preuve |
|---|---|
| Formulation PLNE + MTZ | preuve d'admissibilité et d'absence de sous-tours ; PLNE = énumération sur 20/20 instances |
| Fronts de Pareto | recalculés par un code indépendant : identiques sur 15/15 instances ; hypervolume à 0,03 % du Monte-Carlo |
| Benchmark | 960 exécutions, PLNE optimale 240/240, taux publiés recalculés à l'identique |
| Reproductibilité | pipeline, benchmark complet, fronts, ablation MTZ, sensibilité : **identiques** dans une copie propre |
| Données | effectifs Pleiades recalculés depuis le fichier brut (42 545 → 9 040) ; 8 citations retrouvées mot pour mot ; 25 années conformes |
| Code | 33 tests réussis ; aucun secret écrit en dur |

## Problèmes principaux

| ID | Gravité | Problème |
|---|---|---|
| P0-01 | critique | Le titre et la problématique demandent si les choix d'Alexandre s'expliquent par un compromis P/D/C ; aucune partie ne le teste (ce n'est pas possible sous les contraintes du projet). La question reformulée n'est pas assumée. |
| P1-02 / P1-03 | important | Le scénario « somme pondérée égale » est dégénéré (optimum = plus court chemin dans 49 % des cas) ; l'effet de la corrélation attribué aux heuristiques vient de cette dégénérescence. |
| P1-04 | important | « Incertitude réaliste » : la phrase centrale de la conclusion n'a ni source ni mesure. |
| P1-05 | important | « L'ε-contrainte atteint tout le front » alors que la couverture mesurée est de 40,2 %. |
| P1-06 | important | Le modèle (chemin élémentaire, destination fixe, statique) ne peut pas représenter la campagne (Babylone visitée deux fois) ; non discuté. |
| P1-07 | important | Contrôle de provenance Neo4j trompeur (23 relations « inconnue ») ; phrase inexacte du rapport. |
| P1-01 | important | `requirements.txt` incomplet (PuLP, HiGHS, NetworkX, Neo4j…). |
| P1-08 | important | Poster sans références ni auteurs. |

Au total : 1 P0, 8 P1, 19 P2, 7 P3 (`03_Issues_Register.md`).

## Trois contributions réelles

1. Un registre historique tracé jusqu'à la phrase citée, avec un graphe de provenance.
2. Une chaîne d'optimisation tri-objectif correcte, validée et reproductible au bit près.
3. Un résultat négatif argumenté : les sources ne permettent pas de mesurer valeur et difficulté, et les
   conclusions d'optimalité du modèle sont instables sous perturbation des paramètres.

## Priorités

1. **Décisions à prendre par vous** : traitement de la problématique (option A recommandée), scénario dégénéré,
   noms pour le poster, dépôt Git, résidus (`04_Correction_Plan.md`, étape 0).
2. **Corrections avant toute présentation** : P0-01, P1-01 à P1-08 (étape 1, ≈ 6 h 30).
3. **Améliorations recommandées** : intervalles de confiance, recuit multi-graines, littérature, rôle de Neo4j,
   polices du poster (étape 2, ≈ 10 h).

## Documents de l'audit

| Fichier | Contenu |
|---|---|
| `01_Executive_Summary.md` | cette synthèse |
| `02_Complete_Scientific_Audit.md` | audit par dimension, journal des 40 vérifications, limites de l'audit |
| `03_Issues_Register.md` | 35 problèmes P0–P3 avec preuve, conséquence, correction, critère de vérification |
| `04_Correction_Plan.md` | décisions, ordre des corrections, efforts, régénération |
| `05_Professor_Evaluation.md` | notes par dimension, barème, projection, réponses aux 15 questions |
| `06_Defense_Questions.md` | questions probables du jury et réponses, faiblesses signalées |
| `07_Project_Readiness.md` | liste de contrôle de préparation |
