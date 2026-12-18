# 01 — Conformité au sujet de l'enseignant

**Légende des statuts** :
- ES : entièrement satisfait ;
- SA : satisfait avec adaptation justifiée ;
- PS : partiellement satisfait ;
- NS : non satisfait ;
- NA : non applicable (justifié) ;
- NV : non vérifiable.

« Opérationnel » signifie exécuté et vérifié pendant cet audit (preuves dans `evidence/`). « Documenté » signifie
seulement décrit.

## 1. Matrice

| # | Exigence originale | Adaptation terrestre | Implémentation réelle | Preuve | Statut | Insuffisance |
|---|---|---|---|---|---|---|
| 1 | Système de déplacement : un paquebot donné | Armée d'Alexandre en marche (334–323 av. J.-C.) ; le terrestre est autorisé oralement | Army, Place, Leg, Route dans Neo4j ; besoins et autonomies documentés | E02 | SA | Le « véhicule » est une armée antique, peu instrumentée. Ses caractéristiques techniques sont des fourchettes de sources, pas une fiche technique |
| 2 | Fiche descriptive du véhicule | Fiche historique de l'armée | page p13 (effectifs de 16 passages, besoins, autonomies, pénuries) | capture `13_armee.png`, test AppTest | SA | Ni armement ni bêtes de somme chiffrés ; fiche descriptive, pas un paramétrage du solveur depuis la page |
| 3 | Caractéristiques techniques, ressources | Rations, eau (homme, cheval), orge, vitesses, autonomies | 22 paramètres avec source ; lus par Cypher (`solver_parameters`) | E02, `logistics_parameters.csv` | SA | Besoins modernes en hypothèses ; autonomies tirées d'épisodes isolés |
| 4 | Ports d'escale, déplacements | Places (lieux Pleiades), 14 Leg, 5 Route documentées | Neo4j : DEPARTS_FROM et ARRIVES_AT (14 chacune) | E02 | SA | Réseau très grossier (un arc = 70 à 1 000 km) ; 2 nœuds sont des points de région, 1 un point d'échantillonnage |
| 5 | Réglementations internationales et locales | Constraint : neige, chaleur, pluie, altitude, eau, vivres, colonne légère | 7 Constraint, SUBJECT_TO (44), APPLIES_TO (7) ; requête Q24 | E02 | SA | Les « réglementations » sont des contraintes physiques et logistiques, aucune n'est normative. Cette adaptation est défendable mais doit être expliquée |
| 6 | Conditions météorologiques | Épisodes météo rapportés par les sources | 15 observations, extraits vérifiés, affichées à côté des normales (p15) | `weather_observations.csv` | PS | Pas de météo exploitable par jour ; anecdotes qualitatives |
| 7 | Conditions climatiques | Normales NASA POWER 2001–2025 (climat moderne) | 43 WeatherZone, CROSSES (34) ; correctif N-19 vérifié | E02, `climate_monthly.csv` | SA | Climat moderne : approximation déclarée ; maille de 0,5° ; la neige rapportée n'apparaît pas dans les normales |
| 8 | Indicateurs : consommation, temps, confort | Durée, jours sans eau, ressources (t), coût jour·km, duaux | Calculés dans les démonstrations abstraites et dans le calcul rétrospectif | `results/v3/` | PS | Aucun indicateur de « confort » (pertes : indicateur déclaré seulement) ; indicateurs non calculés sur le domaine réel par l'outil |
| 9 | Graphe de connaissances Neo4j | Graphe de provenance et graphe logistique | 10 273 nœuds, 35 571 relations, 23 contraintes, 27 index | E02, E03 | ES | — |
| 10 | Nœuds Ship, Port, Regulation, WeatherZone, Route, Leg | Army, Place, Constraint, WeatherZone, Route, Leg | Tous présents | E02 | SA | Route = itinéraire **décrit**, jamais un résultat de solveur (aucune Route calculée enregistrée) |
| 11 | Relations DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO | Identiques | 14 / 14 / 34 / 44 / 7, entre les bons types | E02 | ES | — |
| 12 | Requêtes Cypher extrayant données et contraintes | Q01–Q30 ; Q24–Q28 pour la logistique | Exécutées par la validation ; Q24 vérifiée pendant l'audit | E02 | ES | — |
| 13 | Cypher alimente les modèles d'optimisation | `solver_inputs`, `solver_parameters` | Utilisés **seulement** par le calcul rétrospectif distance / vitesse (`tools/run_v3_results.py`). Les démonstrations d'optimisation et la page p16 n'utilisent **pas** Neo4j | E02 (« abstrait dans Neo4j : 0 »), code de `dashboard/services/logistics.py` | **PS** | **Le couplage graphe → solveur → décision n'est pas réalisé de bout en bout.** Les instances abstraites ne sont pas dans Neo4j |
| 14 | Modèles : routage météo-optimal | RCSPP dépendant du temps (neige → vitesse, attente) | Exécuté et vérifié, **sur réseaux abstraits seulement** | E04 | PS | Jamais appliqué au domaine choisi (décision éthique de la mission finale) |
| 15 | Ordonnancement des escales | Attentes aux étapes, ordre imposé par le chemin | Implicite dans le RCSPP (fenêtres saisonnières) | M2 | PS | Pas de modèle d'ordonnancement d'escales à proprement parler |
| 16 | Arbitrage vitesse / consommation / horaires | Front (arrivée, jours sans eau) ; sensibilité à la vitesse | Démonstrations M1 et sensibilité (abstraites) | E13 | PS | La vitesse est un paramètre, pas une variable de décision ; aucun arbitrage consommation–temps optimisé |
| 17 | Vérification des contraintes réglementaires | Alertes par arc et par mois ; contraintes dures (vivres) et budget ε (eau) | p15 (alertes) ; contraintes dans le solveur | captures | SA | Alertes calculées sur les données, pas vérifiées sur une route proposée par un solveur |
| 18 | Optimisation multi-objectif sous contraintes | Pareto exact, ε-contrainte, somme pondérée, solutions supportées, Proposition 1 | Exécuté (abstrait, plus E1 et E2 en v2) | E04, E05 | ES (méthode) / PS (domaine) | Uniquement abstrait pour la v3 |
| 19 | Outils : OR-Tools, Gurobi, NetworkX | OR-Tools (SCIP, GLOP), NetworkX, HiGHS | Vérifié dans le conteneur (ortools 9.15) | E13 | ES | — |
| 20 | Tableau de bord interactif | Streamlit, 16 pages | Fonctionnel (HTTP 200 ; 183 tests dont AppTest des 16 pages) | E01, E06 | SA | La plupart des pages présentent des résultats précalculés |
| 21 | Connecté à Neo4j | Barre latérale (état), Q27 (p14), page Neo4j (p04) | Opérationnel | captures, test « Neo4j indisponible » | PS | La page des scénarios ne lit pas Neo4j |
| 22 | Connecté aux solveurs | p16 : étiquetage et PLNE en direct sur M1 et M2 ; p06 laboratoire (v2) | Opérationnel (0,25 à 0,6 s par scénario) | E13 | PS | Un seul réseau abstrait figé (4 nœuds) ; l'utilisateur ne construit pas de scénario sur son propre réseau |
| 23 | Fiche véhicule | p13 | voir n° 2 | | SA | |
| 24 | Cartes | Atlas, carte des étapes (sans trait) ; graphe abstrait (pas une carte) | Opérationnel | captures | SA | Aucune carte d'itinéraire calculé, par choix éthique : cela réduit la lisibilité « navigation » |
| 25 | Indicateurs de performance | voir n° 8 | | | PS | |
| 26 | Alertes | Neige, chaleur, pluie, altitude, par arc et par mois | p15 | capture `15_logistique.png` | SA | |
| 27 | Scénarios d'optimisation comparables | Scénarios prudent et favorable, 36 alternatives abstraites, curseurs M1 | p16 | capture `16_demonstrations.png` | PS | Comparaison abstraite et en partie précalculée |
| 28 | Validation de l'intérêt du couplage graphe – RO | — | **Aucune expérience** ne compare une décision prise avec le graphe à une décision prise sans lui | — | **NS** | Exigence centrale non traitée |
| 29 | Validation sur cas réalistes | Rétrospective : Hindou Kouch, Gédrosie, Portes persiques | Calculs recontrôlés à la main | `04_Experimental_Validation.md` | PS | Plage non discriminante (8 à 20 jours) ; une donnée de calage ; un désaccord d'un facteur 4 à 5 |
| 30 | Durée d'un mois | — | — | — | NV | Le volume produit dépasse visiblement un mois (E1, E2, v3) |

## 2. Synthèse
- **Entièrement ou justement satisfait** : modélisation Neo4j (entités, relations, contraintes, requêtes), outils,
  multicritère (méthode), alertes, fiche, tableau de bord fonctionnel.
- **Partiellement satisfait** : tout ce qui touche à l'**aide à la décision sur le domaine choisi**. Les modèles sont
  justes mais tournent sur un réseau abstrait de 4 nœuds sans lien avec le graphe. Les comparaisons sont surtout
  précalculées.
- **Non satisfait** : la validation de l'intérêt du couplage graphe de connaissances – recherche opérationnelle
  (n° 28). C'est l'objectif de validation explicitement demandé.
- **Fonctionnalités seulement documentées** :
  - l'optimisation des cas historiques, archivée et jamais exécutée ;
  - l'enregistrement de Route calculées, retiré ;
  - le confort des passagers, sans équivalent.

## 3. Pertinence du sujet (§6 de la mission)
| Question | Arguments favorables | Arguments défavorables | Appréciation |
|---|---|---|---|
| Alexandre est-il pertinent ? | Navigation terrestre longue, documentée par des sources lisibles ; contraintes réelles (eau, neige, chaleur, cols) ; originalité | Les données décisionnelles (routes, points d'eau, capacités) manquent ; c'est le projet lui-même qui le montre (E2) | Pertinent comme **cas d'étude de données** ; faible comme **cas de décision** |
| L'adaptation terrestre est-elle justifiée ? | Autorisée oralement ; correspondance d'entités complète | Pas de véhicule moderne, ni de consommation ou de confort au sens du sujet | Recevable |
| Est-ce une problématique de navigation ? | Étapes, contraintes, météo, itinéraires, autonomies | Le livrable écrit pose une question historique (« conquérant optimal ? ») | À recentrer |
| Outil d'aide à la décision ou étude historique ? | Solveurs en direct, scénarios, alertes | Les décisions portent sur des graphes abstraits ; le domaine est seulement décrit | **Les deux, séparés** : la décision n'est pas appliquée au domaine |
| Les modèles abstraits suffisent-ils à montrer la maîtrise de la RO ? | Oui : DP, PLNE, PL et dual, grand M, Pareto, vérifiés | Pas de transfert démontré vers le domaine ni vers le graphe | Oui pour la maîtrise ; non pour l'objectif du sujet |
| Le contexte historique apporte-t-il une valeur scientifique ? | Provenance, contradictions entre sources, test de testabilité (E2), données climatiques | La résistance par SMAA et l'atlas ne servent pas la navigation | Valeur réelle mais **en partie narrative** pour le sujet |
| Reste-t-il un écart important ? | — | Couplage graphe – décision et sa validation ; livrables écrits | **Oui** (V-01, V-02, V-03) |
| Des parties peuvent-elles être jugées hors sujet ? | — | Atlas, SMAA de la résistance, matrice de testabilité, si elles ne sont pas reliées au tableau de bord de navigation | Risque réel, réductible par la présentation |

Originalité ≠ conformité : le sujet est original et rigoureux, mais la conformité dépend de la démonstration du
couplage et de la décision, aujourd'hui incomplète.
