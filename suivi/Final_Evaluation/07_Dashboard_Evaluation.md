# 07 — Évaluation du tableau de bord

## Ce qui a été réellement testé
- L'application est servie par Docker (`ro-alexandre-dashboard:1.1`, saine). Le point de santé
  `/_stcore/health` répond HTTP 200 en 9 ms (E06). Le conteneur contient OR-Tools 9.15 (E13).
- **AppTest** : les 16 pages tournent sans exception en modes Présentation et Exploration (32 tests). Les autres
  tests couvrent :
  - la navigation et la barre latérale ;
  - Neo4j indisponible, annoncé et non simulé ;
  - l'absence de trait entre lieux réels (p02, p12, p15) ;
  - l'absence de carte sur la page abstraite ;
  - la concordance des méthodes affichée (E01).
- **Captures réelles** des 16 pages, prises le 2026-12-16 par un navigateur sans interface : tous les graphiques
  sont rendus, selon le journal de capture.
- **Temps** :
  - page la plus lente : Neo4j en mode Exploration, 12 s sous AppTest ;
  - autres pages : moins de 3 s ;
  - calcul en direct de la page 16 : 0,25 à 0,6 s par scénario, avec le front (E13).
- **Non testé à la main** : la manipulation de chaque curseur dans un vrai navigateur, au-delà de ce que font
  AppTest et les captures.

## Page par page
| Page | Rôle | Interactivité réelle | Appréciation |
|---|---|---|---|
| p01 Accueil | présentation, chiffres | aucune | clair |
| p02 Contexte historique | épisodes, carte sans trait | filtres | descriptif |
| p12 Atlas | empires, régions, épisodes ; couverture documentaire par segment | cases à cocher | soigné, mais historique pur |
| p03 Données et qualité | inventaire, licences, qualité | tableaux | utile au jury |
| p04 Graphe Neo4j | état, requêtes du catalogue, sous-graphe | **requêtes en direct** | meilleure démonstration de Neo4j |
| p05 Modélisation | formulation v1/v2 | aucune | — |
| p06 Laboratoire | graphe jouet abstrait : poids, chemin observé contre optimal, régions W(p) | **calcul en direct** | bonne démonstration pédagogique |
| p07 E1, p08 E2, p09 Incertitude | résultats synthétiques gelés | filtres | précalculé |
| p10 Testabilité historique | matrice v2 des conditions | filtres | cœur de la réponse « non testable » |
| p11 Conclusions | synthèse | aucune | — |
| p13 Fiche historique de l'armée | effectifs, besoins, autonomies | aucune | fiche « véhicule » descriptive |
| p14 Analyse documentaire des épisodes | SMAA, ordre partiel, provenance (Q27) | sélection d'épisode | rigoureux ; éloigné de la navigation |
| p15 Logistique et climat | étapes (carte sans trait), alertes par arc et par mois, météo rapportée, comparaison rétrospective | cas, mois | répond aux « alertes » du sujet |
| p16 Démonstrations sur réseaux abstraits | RCSPP en direct (M1, M2), PL / dual / grand M, Pareto, bancs, sensibilité | **curseurs et solveurs en direct** | seule page « aide à la décision » ; sur un réseau figé de 4 nœuds |

## Question centrale : comprendre et comparer des décisions, ou présenter des résultats ?
**Surtout présenter.** Trois pages calculent vraiment à la demande : p04 (Cypher), p06 (graphe jouet) et p16
(RCSPP, PL). Leurs décisions portent sur des graphes **abstraits et figés** : l'utilisateur ne peut ni charger un
réseau, ni le modifier, ni choisir un véhicule.

Les pages du domaine choisi (p13–p15) sont **descriptives** et ne proposent aucune décision. La comparaison de
scénarios se limite aux réglages prudent et favorable et aux curseurs de M1 ; la comparaison multicritère est
précalculée. Le tableau de bord démontre donc des **méthodes**, pas un **outil d'aide à la navigation**.

## Points positifs
- Ergonomie cohérente (thème, badges de nature, encadrés « Lecture » et « Limites »).
- Séparation explicite historique / abstrait.
- Gestion d'erreur honnête : Neo4j indisponible est annoncé et testé.
- Aucune carte d'itinéraire sur une géographie réelle.

## Faiblesses
- Seize pages, c'est beaucoup. La v3 est rangée dans une section à part, et le parcours de démonstration (sujet →
  graphe → modèle → décision) n'est pas évident.
- p16 ne lit pas Neo4j (voir 05) ; p13 n'alimente aucun calcul.
- Le front multicritère abstrait est peu contrasté : de nombreux points se superposent dans le scénario prudent.
