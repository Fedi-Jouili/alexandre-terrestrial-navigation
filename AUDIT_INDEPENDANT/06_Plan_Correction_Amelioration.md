# Plan de correction et d’amélioration

**Proposition soumise à accord.** Aucune action corrective n’a été lancée. Les estimations supposent une personne connaissant le dépôt, sept heures par jour et des ressources de calcul déjà disponibles. Les délais d’accès aux sources ne sont pas compris. La priorité du registre mesure la gravité. Le niveau du plan indique l’ordre utile de réalisation.

## Ordre de décision consolidé

Un jour représente sept heures de travail. Les fourchettes incluent les tests de réception du chantier. Les tâches détaillées dans le registre se recouvrent, en particulier quand plusieurs modèles ont le même validateur. L’ordre ci-dessous prévaut sur une addition ligne à ligne.

| Lot | Dépendances et séquence | Charge cumulable | Indicateur de bénéfice scientifique |
|---|---|---:|---|
| 1 · P0, garantir les sorties numériques | A1 → A2 → A3 et A4 | 4,5–8 j | Les quatre contre-exemples M01 à M04 sont résolus et les 87 points civils sont conservés ou tout écart est justifié par version |
| 2 · P1, borner les conclusions et sécuriser la livraison | A5 après A1, puis A6 après le lot 1 et A5 | 3,5–7 j | Les durées nominales sont distinguées des heures de marche, les coupures sont motivées, les cinq écarts de gel sont tracés et une démonstration autorisée est reconstructible |
| 3 · P1 puis P2, tester la robustesse et l’usage | B1 → B2, B3 → B4, B5 après A6, B6 après A1 | 8–15 j | Le gain du changement de trajet peut être séparé du calendrier. Les variations de décision et les coûts de requête deviennent vérifiables |
| 4 · Validation scientifique extérieure | C1 et C2 après définition des critères, C3 après C1, C4 sur livraison vérifiée | 9–18 j | Une équipe indépendante peut réfuter ou corroborer le résultat hors pilote |
| 5 · Facultatif | D1 à D3 après leurs prérequis | 2 j d’étude et de présentation | Réduire la charge de lecture sans ajouter de modèle insuffisamment documenté |

Les deux premiers lots représentent 8 à 15 jours-personne, les trois premiers 16 à 30. Le budget complet A à C serait de 25 à 48 jours-personne. Ces durées ne préjugent pas du temps nécessaire pour obtenir une autorisation de redistribution ou une nouvelle source. Le premier jalon est atteint quand les quatre tests critiques passent sur une nouvelle version et que les sorties de référence sont préservées.

## Niveau A — Indispensable

| Ordre et action | Prérequis | Effort | Risque de régression | Bénéfice et condition de sortie |
|---|---|---:|---|---|
| A1. Figer l’état audité, isoler les cas de régression et distinguer versions initiale et amendée (E01, R01) | Accord et accès aux artefacts originaux | 0,5–1 j | Faible, aucun écrasement | Les tests M01–M04 échouent sur l’ancienne version, les empreintes existantes restent lisibles |
| A2. Valider le plan et les entrées de M1 (M02, M06–M08) | A1 | 1–2 j | Moyen, nouveaux rejets | Chemin vide explicite, aucun plan tronqué accepté, accord sur les 100 petits réseaux |
| A3. Certifier les fronts, le départage et les statuts (M01, M04–M05, M10–M11) | A1 et contrat de solution A2 | 2–3 j | Élevé, temps de résolution et sérialisation | 51 points ou drapeau de troncature, optimum P=1,0001, statut natif conservé et absence de confusion entre arrêt et impossibilité |
| A4. Restituer les livraisons par visite et rattacher le calendrier (M03, M09) | A2 | 1–2 j | Élevé, modification des clés consommées par l’interface | Plan de 12 jours justifiant le coût 54, quatre visites de départ, 324 contrôles conservés, aucune circulation fermée validée |
| A5. Sécuriser les interprétations et les données auxiliaires (G01–G06, D01, D02, G10, T04) | A1, diagnostic de connectivité et de durée | 1,5–3 j | Moyen, chiffres dérivés à versionner | H2 reste rejetée, causes de S2 et X1 visibles, résidus nominaux publiés, coordonnées ORBIS aberrantes isolées, filiation explicitée |
| A6. Tester le parcours de bout en bout sur clone et préparer la diffusion (I01, I04–I05, R01–R04, T01) | A2–A5 | 2–4 j | Moyen, pertes de données si les volumes étaient partagés | Nouveau profil de démonstration isolé, accès direct et par menu sans faux dialogue, exceptions capturées séparément, sauvegarde restaurée sur instance vierge, comparaison des résultats et inventaire de droits sans objet indécis dans le lot public |

**Ordre recommandé.** Travailler sur une copie versionnée et garder les résultats historiques intacts. A3 et A4 sont indépendantes après A2. A5 peut être préparée dès A1. Avant toute publication, exiger A6 même si la démonstration locale fonctionne. Charge indicative du socle de 8 à 15 jours. Une licence non établie impose de limiter le lot public aux objets dont la distribution est autorisée.

## Niveau B — Important

| Ordre et action | Prérequis | Effort | Risque de régression | Bénéfice et condition de sortie |
|---|---|---:|---|---|
| B1. Mesurer l’erreur des durées continues, les passages de mois et la sensibilité aux cellules imputées (G01, G07, D03) | A5 | 2–3 j | Moyen, ordres des solutions différents | Nouveau tableau versionné par étape avec écarts signés, fermetures modifiées et taux de changement de choix |
| B2. Décomposer tracé, attente, départ et horizon par protocole prospectif (G04–G05, G09) | A3 et B1 | 2–4 j | Élevé, risque d’analyse a posteriori | Règles publiées avant calcul, mêmes critères et budgets pour les variantes, résultats négatifs conservés |
| B3. Contrôler l’import et le profil Cypher par scénario (N01–N03, T01) | A6 | 1–2 j | Moyen, cache périmé ou changement d’arcs | Même ensemble de témoins, mesure à froid et à chaud, coût en lectures et volume transféré, aucune référence invalide |
| B4. Rendre la comparaison civile immédiatement accessible et contrôlable au clavier (I01–I03) | A6 et B3 | 1–2 j | Moyen, navigation et état de formulaire | Choix, preuve, attente et hypothèses en une vue, équivalent tabulaire de la carte, contrôle des largeurs |
| B5. Clarifier articles de données, carnets, chemins et journaux (T02–T04, R03–R05) | A6 | 1–2 j | Faible si anciennes versions préservées | Exécution en copie renommée, un index des versions et un profil de dépendances par usage |
| B6. Tester stabilité des conclusions statistiques et sens des doublons (D04–D05, E02–E03) | A1 | 1–2 j | Faible, analyses complémentaires | Coefficients et verdicts par unité indépendante, bornes sensibles identifiées, clé d’occurrence documentée |

Les mesures de B1 et B2 ont plus de valeur que l’ajout de nombreux trajets semblables. Le bénéfice de B3 se juge sur la latence mesurée et l’équivalence des solutions. Une modification de schéma sans gain observé peut être abandonnée.

## Niveau C — Excellence

| Ordre et action | Prérequis | Effort | Risque | Apport et preuve attendue |
|---|---|---:|---|---|
| C1. Réserver une comparaison civile hors pilote, contrôlée par une personne indépendante | A5, B1 et accès documentaire | 3–6 j | Moyen, données insuffisantes | Règle de rejet fixée avant examen des résultats. Publier aussi l’impossibilité de constituer un témoin recevable |
| C2. Réévaluer la génération de candidats sur des composantes terrestres accessibles | A5, B2, données de contrôle | 3–5 j | Élevé, biais de sélection et réseau changé | Nouvelle version du générateur éprouvée sur plusieurs régions, avec pertes de connexité expliquées et aucune route inventée pour réussir S2 |
| C3. Valider la stabilité du choix par blocs spatiaux et incertitudes corrélées | B1, B2, C1 | 2–4 j | Moyen, dépendance au schéma d’incertitude | Mesure du changement de décision et de l’erreur hors zone, hypothèses explicites et comparaison aux boîtes indépendantes |
| C4. Réplication tierce limitée aux artefacts autorisés | A6, B3–B5 | 1–3 j | Faible | Un tiers reconstruit le cas minimal, reproduit une solution, explique une infaisabilité et compare les empreintes sans copie locale cachée |

## Niveau D — Facultatif

| Ordre et action | Prérequis | Effort | Risque | Bénéfice et règle d’arrêt |
|---|---|---:|---|---|
| D1. Regrouper les anciennes démonstrations et indexer les archives (R05) | B5 | 0,5 j | Faible si liens vérifiés | Lecture plus courte. Conserver les pièces utilisées pour la provenance |
| D2. Ajouter une vue détaillée du chemin de provenance d’une étape (N02) | B3 et B4 | 1 j | Faible | Expliquer à la demande le calcul d’un coût. Inutile si la table de B4 suffit |
| D3. Examiner l’opportunité d’un modèle civil conjoint de trajet et de ressources | C1 et données fiables de haltes | 0,5 j d’étude | Élevé sur le sens scientifique | Décider sur preuves si la contrainte peut être identifiée. En l’absence de données, maintenir les problèmes séparés |

Le point d’arrêt raisonnable pour une démonstration solide est la validation du niveau A suivie de B1 à B4. Le niveau C vise une contribution expérimentale reproductible et extérieure. Aucune nouvelle hypothèse ne doit effacer un test ancien défavorable.
