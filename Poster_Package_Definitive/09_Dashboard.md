# 9. Tableau de bord

Streamlit dans Docker (127.0.0.1:8501 ; 8502 si ce port est occupé, voir le README), connecté à Neo4j et à
OR-Tools. Un parcours principal en sept pages (accueil et résultats, choix d'Alexandre, cartographie, climat et
étapes, aide à la décision, Neo4j et Cypher, conclusions), puis les annexes de méthode et d'études historiques ; chaque
page principale commence par « Comment lire cette page ».

La page **Les choix d'Alexandre** lit dans Neo4j les solutions (a), (b), (c) de chaque tronçon : carte, verdict
conditionnel, vitesse au sol et rythme de base équivalent (route plate), durée par mois et par rythme. Son simulateur
« Et si ? » relance le solveur à la demande (mois, rythme 12 à 30 km/j, fermeture stricte des cols, étapes imposées,
plafond de jours secs, réglages de neige), avec trois scénarios prêts à l'emploi.

La page **Aide à la décision et scénarios** :
- liste les réseaux depuis Neo4j et affiche la fiche du véhicule et les contraintes SUBJECT_TO (actives ou
  informatives) ;
- règle **deux scénarios côte à côte** : mois, information complète ou incomplète, neige, budget ε, attente ;
- résout par étiquetage (exact) et affiche le statut de la solution ; la PLNE est un contrôle lancé sur demande
  (limite interactive de 30 s) : une limite atteinte n'est jamais présentée comme une infaisabilité ;
- compare les indicateurs, rejoue un plan décidé sans les contraintes et **explique pourquoi les résultats diffèrent** ;
- propose une **synthèse pour la décision** (plan, contraintes respectées, alertes, alternative et coût du compromis) ;
- montre le front exact, les compromis des itinéraires admissibles et la sensibilité au mois ;
- n'applique le modèle des dépôts qu'aux itinéraires que seule l'autonomie en vivres rend infaisables ;
- enregistre une NetRoute (mode Exploration).

La page **Cartographie et trajectoires** sépare trois usages.
- **transport de l'armée d'Alexandre** : une carte cadrée par tronçon (trajet optimal, étapes d'Arrien, lieux
  nommés), puis un planificateur (tronçon, mois, charge de l'armée, règle de neige) qui relance le solveur depuis
  Neo4j et donne le plan de marche jour par jour ;
- **carte historique** (descriptive) : relief hors ligne (Natural Earth, reprojeté en Web Mercator), régions antiques
  (AWMC), mers, fleuves et reliefs ; épisodes numérotés dans l'ordre chronologique et colorés par période ; ordre
  chronologique et itinéraires décrits tracés en droites schématiques, avec le sens des déplacements connus, jamais
  reliés quand la base ne le permet pas ; halos d'incertitude ; cadrage automatique sur les objets affichés, quelle que
  soit la largeur de l'écran ; filtres (périodes, chronologie, itinéraires, types, régions) ; fiche au clic et
  chronologie numérotée ;
- **espace expérimental** : vue d'ensemble des 19 réseaux abstraits (solutions des solveurs : durée minimale, déficit
  minimal, front de Pareto, sans contraintes, configuration A rejouée ; un clic ouvre le réseau), réseau détaillé avec
  superposition de la référence quand une contrainte est désactivée, comparaison de deux scénarios, avant / après une
  modification dans Neo4j. Aucune solution abstraite n'est projetée sur un lieu réel.

La validation du solveur sur des trajets civils (protocole gelé) est une page d'annexe. Une autre annexe, **Ordre des
conquêtes et détour côtier**, chiffre en jours de marche l'ordre des villes prises (comparé à tous les ordres possibles,
résolution exacte) et le détour par Tyr et l'Égypte ; elle ne juge pas la valeur des villes. Les étapes réellement
exécutées sont affichées avec leur durée. La page **Valeur ajoutée du couplage** présente
l'expérience A/B/C, la mise à jour dynamique et le banc d'essai. Toutes les captures (`figures/dashboard/`) sont
prises sur l'application réelle.
