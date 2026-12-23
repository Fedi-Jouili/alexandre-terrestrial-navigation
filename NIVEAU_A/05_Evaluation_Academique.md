# Évaluation académique après le niveau A

**17,10/20**, soit une progression de **1,30 point**. Les dix critères, les intitulés, les poids et les plafonds reprennent l’[évaluation initiale](../AUDIT_INDEPENDANT/07_Evaluation_Academique.md). Les points sont directement pondérés sur 20. Les améliorations de qualité sont appréciées en fonction des preuves disponibles. Il n’y a pas de prime automatique par test ajouté ou problème clôturé.

| Critère | Poids | Avant | Après | Plafond | Justification et réserve |
|---|---:|---:|---:|---:|---|
| Conformité aux consignes | 10 % | 1,80 | 1,85 | 2 | Domaine civil explicite et chaîne vérifiée. Le contrôle réaliste reste limité |
| Qualité scientifique | 10 % | 1,40 | 1,50 | 2 | Résultats négatifs conservés, H2 et H3 délimitées. La portée hors pilote reste étroite |
| Données et EDA | 10 % | 1,45 | 1,55 | 2 | ORBIS isolé avec mesure d’impact et deux filiations établies. Biais spatial, 134 sinuosités suspectes et origine GIS incomplète |
| Théorie des graphes | 10 % | 1,55 | 1,60 | 2 | Coupures et contraintes de temps distinguées. Sélection des candidats toujours sensible aux paramètres |
| Modèles mathématiques | 15 % | 2,25 | 2,60 | 3 | Contrats de chemin et de stock, calendrier et quatre visites vérifiés. Couplage séquentiel et jours nominaux limitent la généralisation |
| Solveurs et optimisation multicritère | 15 % | 2,40 | 2,70 | 3 | Front certifié dans son domaine, verrou de l’objectif et contrôles par énumération. Grilles finies et tolérances numériques subsistent |
| Neo4j et Cypher | 10 % | 1,80 | 1,85 | 2 | Double import, restauration, persistance et effets réversibles. Coût de la requête d’arcs et intégrité des références secondaires à approfondir |
| Validation expérimentale | 10 % | 1,60 | 1,70 | 2 | Recalculs bornés, écarts publiés et oracles indépendants. Quatre versions manquantes, absence de validation externe étendue |
| Dashboard et cartographie | 5 % | 0,80 | 0,90 | 1 | Accès direct, menu, deux PLNE, écritures sur clone et vues étroites vérifiés. L’accessibilité générale reste à évaluer |
| Code, Docker et reproductibilité | 5 % | 0,75 | 0,85 | 1 | 439 tests réussis et deux lots extraits hors dépôt. Les images et le dépôt entier ne sont pas intégralement reproductibles à partir de Git seul |
| **Total** | **100 %** | **15,80** | **17,10** | **20** | **+1,30 point** |

Les modèles et solveurs expliquent 0,65 point du gain. Les contre-exemples indépendants ont conduit à modifier la logique du calcul et deux sorties V1. Les autres 0,65 point reposent sur les contrôles de données, de restitution et de reproductibilité. La [comparaison détaillée](01_Bilan_Niveau_A.md) permet de vérifier les bases de ce jugement.

La note porte sur l’état local vérifié. Elle reste indicative et ne constitue ni un résultat statistique ni une garantie de notation par un jury. Les obstacles principaux à une note supérieure sont la validation physique et historique limitée, la difficulté de reproduire certaines versions et les réserves de généralisation expérimentale. Aucun crédit n’est accordé aux travaux futurs.
