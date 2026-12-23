# Audit indépendant du projet RO

**Verdict des 19 et 20 décembre 2026 · 15,8/20**  
**Démonstration universitaire convaincante. Réserves majeures sur quatre garanties de calcul, sur la faisabilité horaire et sur la réplication extérieure.** La publication intégrale et l’usage opérationnel sont prématurés. Les arbitrages civils peuvent être présentés avec leurs hypothèses et leurs échecs.

L’audit a retrouvé les 87 solutions civiles de référence et vérifié les 16 couples scénario–mois, y compris ceux sans solution. Les quatre défauts critiques apparaissent sur des cas construits dans des fonctions précises. Leur présence dans les résultats civils conservés n’est pas établie. Le poster et le rapport sont hors périmètre. Aucune correction du projet n’a été engagée.

## Réponses aux neuf questions de fond

| Question | Conclusion de la commission |
|---|---|
| 1. Achèvement technique | **Partiel.** L’application, la base et les solveurs fonctionnent sur le poste audité. Une reconstruction complète à partir du seul dépôt et les garanties de sortie aux bornes restent à démontrer. |
| 2. Solidité scientifique | **Bonne pour une étude expérimentale délimitée.** Les hypothèses réfutées, les scénarios inaccessibles et les incertitudes apportent de l’information. L’extrapolation à un voyage réel ou à une décision antique précise excède les preuves. |
| 3. Conformité aux consignes | **L’essentiel est réalisé.** La [matrice des 12 exigences](03_Conformite_Consignes.csv) retient quatre conformités sans réserve, une au niveau prototype, quatre avec réserves et trois partielles. Ces dernières portent sur les contraintes, le multicritère et la validation réaliste. |
| 4. Suffisance des données | **Suffisantes pour modéliser des scénarios conditionnels.** Les raccordements hypothétiques, la couverture inégale des routes et le manque de haltes vérifiées limitent la portée historique et logistique. |
| 5. Justesse des modèles | **Les formulations centrales sont défendables dans leurs domaines respectifs.** Le trajet civil, les stocks sur chemin fixé et l’optimisation de profit ne forment pas une garantie commune. Quatre contre-exemples invalident des promesses logicielles précises. |
| 6. Fiabilité des résultats | **Élevée pour les calculs civils reproduits sous les hypothèses fixées.** Le [recalcul indépendant](evidence/oracles_geo.json) retrouve les fronts et leurs témoins. Les grandes expériences historiques ont fait l’objet de recoupements statistiques et documentaires. Les durées nominales ne garantissent pas une journée limitée à sept heures. |
| 7. Pertinence du multicritère | **Démontrée localement.** Sur Sardes–Suse en juillet, le trajet rapide dure 98 jours avec 98 jours d’exposition sèche. Un plafond de 50 conduit à 153 jours dont 22 d’attente et 46,93 d’exposition. Seuls 6 des 42 points sont accessibles par pondération positive. La non-redondance générale H2 reste rejetée sur S1 et S3. |
| 8. Apport de Neo4j | **Réel et mesuré.** Sur un clone, fermer puis rouvrir d1 modifie le trajet calculé, de 6 à 10 puis 6 jours. La [base du projet](evidence/base_apres.json) conserve 88 663 nœuds, 270 628 relations et 41 contraintes dans les relevés disponibles. |
| 9. Aide à la décision | **Oui, au niveau du prototype.** Le tableau de bord compare des scénarios, permet une action sur les contraintes et recalcule une décision. L’entrée civile est dispersée, la lecture mobile imparfaite et deux effets de filtre restent à établir. |

## 10 et 11. Les cinq insuffisances prioritaires et les interventions les plus rentables

La priorité tient à l’effet sur une décision ou une preuve. Les quatre P0 concernent les garanties générales des fonctions testées. Le cinquième chantier rassemble les limites qui pèsent directement sur la lecture scientifique du cas civil.

| Rang | Insuffisance et preuve | Action proposée et bénéfice vérifiable |
|---|---|---|
| 1 · P0 M02 | Le simulateur accepte un trajet tronqué ou disjoint. [Un trajet de trois jours est validé en un jour](evidence/contre_tests.json). | Valider taille, continuité, dates, extrémités et ressources avant de chiffrer. Un plan mal formé doit être refusé. |
| 2 · P0 M01 | Le [front générique M1](evidence/contre_tests.json) perd le point (162, 0) et s’arrête à 50 points sur 51. | Exiger la preuve d’épuisement ou déclarer la troncature. Une décision sous budget nul redevient visible. |
| 3 · P0 M03 | Une visite répétée écrase une livraison dans [M2 et M3](evidence/autres_solveurs.json). Le plan justifie 9 jours sur 12 pour un coût de 54. | Identifier chaque visite, reconstituer les stocks et rapprocher chaque quantité du coût. Le plan doit expliquer les 12 jours. |
| 4 · P0 M04 | Le [départage de la grille ε V1](evidence/autres_solveurs.json) choisit un profit de 1 pour un optimum de 1,0001. E1 désactive ce terme. | Résoudre d’abord l’objectif principal, puis départager à optimum fixé. Rendre statut et borne pour chaque budget. |
| 5 · P1 G01–G04 | La convention horaire et la sélection des liaisons changent l’interprétation de la faisabilité. Voir les [heures](evidence/horaires.json) et les [coupures](evidence/coupure.json). | Publier les résidus horaires et la cause de chaque rupture. Distinguer effet d’itinéraire, calendrier, hypothèse de vitesse et disponibilité des liaisons. |

## Les sept investigations de reprise

- **Temps.** L’identité entre durée, marche saisonnière et attente est satisfaite sur les 87 témoins. Hors neige, 75 dépassent au total le budget de sept heures par jour nominal, dont les 55 de S1. En juillet, S1 demande 714,37 h pour 686 h nominales. L’arrondi prévu est appliqué. Son interprétation comme plafond physique strict est intenable.
- **Connectivité.** S2 échoue dans ses 64 configurations. Les composantes de 55 et 93 sommets contenant les extrémités ne sont reliées par aucune paire candidate directe, malgré la continuité du masque terrestre. Sur X1 à φ = 0,6, le [contre-test](evidence/terrain.json) passant de 20 à 40 jours d’adjacence rétablit un chemin nominal. Une impossibilité de déplacement sur le terrain n’en découle pas.
- **Sensibilité.** Les [240 variantes](evidence/sensibilite.csv) montrent 34 changements du meilleur temps sur 60 comparaisons S1, 12 sur 60 pour S3 et 21 sur 56 pour X1. Les quatre autres variantes X1 deviennent infaisables. Pour S1 en juillet, le changement de source climatique conserve 98 jours et modifie l’exposition minimale de 11,41 à 14,58 jours.
- **Gels.** [Cinq empreintes V2 divergent](evidence/historique_gel.csv), sur le protocole de travail, le pilote E2, son module, son test et les dépendances. Les copies canoniques du protocole contrôlées concordent. Les amendements expliquent une partie de l’évolution. Le lien intégral entre sources initiales et résultats révisés manque. Aucune falsification n’est établie.
- **ORBIS.** [23 lieux en (0,0) touchent 102 arêtes](evidence/coherence.json). Il s’agit de coordonnées inadaptées à ces lieux. Le défaut concerne la comparaison romaine. Aucun effet sur le calcul civil n’est démontré.
- **Dashboard.** Les deux alertes initiales agrégeaient plusieurs types d’événements. L’[accès direct à Décision](evidence/detail_decision.json) reproduit un dialogue « Page not found » en mode fichiers. Le trajet par l’accueil en est exempt. La PLNE aboutit deux fois, sans exception Streamlit observée. La cause exacte des signaux historiques sur clone reste indéterminée.
- **Tests.** Le [journal](evidence/pytest.log) établit 404 réussites, avec trois avertissements. La [mesure indicative](evidence/couverture.csv) atteint 46,5 % des lignes instrumentables retenues. Elle laisse notamment de côté la grille ε concernée et l’import civil pendant pytest. Ce dernier a été exercé séparément. Les contre-exemples démontrent aussi des lacunes d’assertion dans du code très parcouru.

## 12 à 14. Simplification, diffusion et excellence

**12. Simplifier.** Présenter d’abord un cas civil complet avec choix, hypothèses et justification. Rassembler les vues historiques et les démonstrations redondantes derrière un accès secondaire. Séparer les sources, les résultats de référence et les versions amendées. Conserver les archives utiles à la provenance. Écarter du futur lot public les caches, les chemins de poste et les copies sans fonction documentaire.

**13. Publication GitHub.** L’état actuel ne permet pas de recommander une publication intégrale. La reconstruction extérieure reste incomplète. Le dépôt suit déjà 252 fichiers bruts. Préparer un lot minimal dont la redistribution est documentée, vérifier les métadonnées et valider sa reconstruction sur un poste vierge. Le périmètre de redistribution est à instruire, aucune infraction n’a été établie.

**14. Excellence universitaire.** Préenregistrer une épreuve indépendante du pilote, obtenir des observations de durée ou de trajet sur une autre zone, mesurer les décisions sous incertitudes corrélées et faire reproduire un résultat positif et une infaisabilité par un tiers. Conserver le rejet de H2 et expliquer ce que le décideur gagne malgré ce rejet.

## Décision proposée

Le [registre des 46 constats](04_Registre_Problemes.csv) classe **12 erreurs démontrées, 23 limites établies, 10 risques non confirmés et une amélioration facultative**. Par priorité, on compte **4 P0, 24 P1, 17 P2 et 1 P3**. La gravité et la certitude sont deux axes distincts.

Le [plan consolidé](06_Plan_Correction_Amelioration.md) commence par les quatre contre-exemples et la conservation des références, soit 4,5 à 8 jours-personne. Le socle A complet demande 8 à 15 jours, A et B ensemble 16 à 30, et A à C 25 à 48. Ces efforts incluent les vérifications de sortie. Le [barème indépendant](07_Evaluation_Academique.md) situe le projet entre **15,0 et 16,6/20**, avec un potentiel conditionnel de **17,0 après A** et **18,2 après A et B**.

Le [diagnostic détaillé](02_Diagnostic_Complet.md), les [éléments manquants](05_Elements_Manquants.md) et la [notice des preuves](evidence/README.md) permettent de contrôler ces conclusions. La reprise a exploité les essais connectés déjà documentés puis des vérifications locales ciblées, Docker étant indisponible. Les [empreintes après reprise](evidence/fin_reprise.json) ne signalent aucun écart dans le périmètre surveillé. **La mission de correction attend un accord explicite.**
