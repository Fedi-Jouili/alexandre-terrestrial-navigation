# 05 — Audit Neo4j et Cypher

## Faits vérifiés pendant l'audit (E02, E03)
- Neo4j **5.26.35 Community** tourne dans Docker (`ro-alexandre-neo4j`, sain). Bolt écoute sur 127.0.0.1:7687 ;
  l'authentification est active (identifiants dans `.env`).
- **10 273 nœuds et 35 571 relations**, répartis en 23 types de nœuds et 37 types de relations.
- **23 contraintes d'unicité et 27 index** ; aucun doublon d'identifiant (Q15).
- Relations du sujet, toutes entre les bons types :

  | Relation | Origine → cible | Nombre |
  |---|---|---|
  | DEPARTS_FROM | Leg → Place | 14 |
  | ARRIVES_AT | Leg → Place | 14 |
  | CROSSES | Leg → WeatherZone | 34 |
  | SUBJECT_TO | Leg → Constraint | 44 |
  | APPLIES_TO | Constraint → Army | 7 |

- **5 Route**, toutes de nature « itinéraire décrit par les sources », reliées à 14 Leg et à l'Army.
- **Idempotence** : le réimport complet (v1, DM2, révision v2, logistique) laisse tous les comptes identiques ;
  il dure 10,9 s.
- **Persistance** : comptes identiques après un redémarrage réel du conteneur.
- **Orphelins** : 673 Place sans relation. Ce sont des lieux Pleiades sans période ni connexion ; l'exception est
  admise et documentée.
- **Q24** (contraintes d'une Route documentée) donne des lignes cohérentes. Pour DOC-PG-PORTES, on trouve la chaleur
  en mai–octobre et en juin–août, et l'eau et les vivres tous les mois, mais pas de neige. Le constat est
  cohérent avec les normales (0,46 mm/j aux Portes en janvier) et contredit Diodore : ce désaccord est consigné.

## Correspondance avec le sujet
Ship → Army, Port → Place, Regulation → Constraint, Route, Leg, WeatherZone : tous présents et peuplés. Deux
adaptations sont à défendre :
- **Route** ne contient que des itinéraires **décrits** ; aucun itinéraire **calculé** n'est enregistré. Le sujet
  attend plutôt des Route issues de l'optimisation.
- **Regulation** ne couvre que des contraintes physiques et logistiques ; c'est acceptable en terrestre antique.

## Neo4j est-il un composant fonctionnel ou une couche documentaire ?
| Maillon de la chaîne Neo4j → Cypher → solveur → résultats → dashboard | État |
|---|---|
| Neo4j → Cypher (requêtes Q01–Q30) | **fonctionnel** |
| Cypher → entrées du solveur (`solver_inputs`, `solver_parameters`, `reported_speeds`) | **fonctionnel**, sans repli silencieux |
| Entrées → modèle de **calcul** | utilisé seulement pour la comparaison **rétrospective** (distance / vitesse, calage), en traitement par lots |
| Entrées → modèles d'**optimisation** | **absent** : les démonstrations d'optimisation utilisent des réseaux abstraits construits en Python ; Neo4j ne contient aucun réseau abstrait (« abstrait dans Neo4j : 0 ») |
| Résultats → Neo4j (Route calculée) | **absent** (retiré par décision) |
| Neo4j → dashboard | état de la base, page Neo4j (requêtes et sous-graphe), Q27 en p14 ; **pas** pour la page des scénarios |

**Conclusion.** Neo4j est un composant **fonctionnel de provenance et de requêtage**, et il alimente un calcul
rétrospectif. Il n'est **pas** le point d'entrée des modèles d'optimisation présentés comme aide à la décision. Le
couplage graphe – RO exigé par le sujet est **construit techniquement** (`solver_inputs` existe et fonctionne) mais
**non démontré de bout en bout** sur une démonstration d'optimisation. C'est la principale lacune de conformité
(problème V-02).

## Autres remarques
- Les 30 requêtes sont documentées (question, fonctionnement, limites) ; la plupart sont des parcours simples. Q16,
  Q24 et Q27 exploitent réellement des chemins dans le graphe ; plusieurs autres resteraient faisables en pandas
  (problème P2-16 du premier audit, partiellement corrigé).
- `documentation/NEO4J_DOCKER_GUIDE.md` §12 indique « MEASURES 58 ». La base en compte **61**, dont 58 depuis
  VerifiedObservation et 3 depuis Observation : erreur de documentation mineure.
- Le dossier local `neo4j/data/`, ancien stockage v1, est toujours présent : artefact (P3-02).
