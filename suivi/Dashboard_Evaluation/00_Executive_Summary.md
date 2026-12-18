# Évaluation académique indépendante du dashboard — synthèse

**Projet évalué** : « Aide à la navigation terrestre par la recherche opérationnelle — Alexandre le Grand (334–323 av.
J.-C.) : graphes de connaissances, climat et optimisation multicritère », Fedi Jouili, 2ᵉ année, groupe A, ESSAI.
**Date** : 17 décembre 2026. **Posture** : enseignant de RO qui découvre l'application, sans tenir compte des audits
antérieurs.

## Comment l'évaluation a été menée

| Étape | Ce qui a été fait réellement | Preuve |
|---|---|---|
| Architecture | `dashboard/app.py` : Streamlit 1.68, 18 pages en 5 groupes ; services Neo4j, solveurs, cartographie | lecture du code |
| Démarrage | Instance lancée sur le code actuel (`127.0.0.1:8502`). Le port 8501 est occupé par un Streamlit local étranger à l'évaluation (PID 9632, anciens modules), donc le conteneur Docker, sain, n'est pas joignable depuis l'hôte (D-12). | `docker port` vide ; santé interne « ok » |
| Neo4j | Connexion réelle : Neo4j 5.26.35, 10 974 nœuds, 38 299 relations, 19 réseaux expérimentaux | `evidence/neo4j_etat_initial.json` |
| Navigateur | Edge sans fenêtre piloté par DevTools, avec de vrais clics souris et de vraies frappes clavier | `evidence/scripts_evaluation/` |
| Pages | Les 18 pages, en mode Présentation et Exploration : 36 captures pleine page, texte et inventaire des widgets | `screenshots/tour_*.png`, `evidence/tour_*.json`, `evidence/texte_pages/` |
| Scénarios | Plus de 30 interactions : réseaux, mois, méthode, ε, information incomplète, contraintes, front de Pareto, couches, chronologie, fond Internet, clic carte | `evidence/interactions_*.json/.md` |
| Vérification indépendante | Solveur exhaustif écrit pour l'évaluation (sans dominance) sur des données lues par mes propres requêtes Cypher, 15 cas ; PL des dépôts refait avec HiGHS (SciPy) et différences finies | `evidence/verification_independante_*.json` |
| Couplage dynamique | Fermeture ajoutée par le bouton du dashboard, effets vérifiés dans Aide à la décision et Cartographie, restauration ; NetRoute enregistrée puis supprimée | `evidence/neo4j_modification_controlee.jsonl` |
| Robustesse | Instance pointée vers une base injoignable ; affichage à 1 280, 1 024 et 768 px | `evidence/neo4j_indisponible.json`, `affichage_largeurs.json` |
| Tests | Suite documentée relancée (`pytest tests dashboard\tests`) : **255 réussis, 0 échec** (5 min 42 s). Un `pytest` sans argument échoue à la collecte (D-33). | `evidence/pytest_evaluation.log` |

Le dashboard n'a pas été modifié. L'état initial de Neo4j est restauré (10 974 nœuds, 38 299 relations, aucune
fermeture ni NetRoute ajoutée) ; seul le compteur de version de NET-DYN a augmenté (77 → 79 après mon test, 85 après la suite de tests, qui modifie et restaure elle aussi ce réseau).

## Première impression (avant l'inspection détaillée)

| Question | Impression initiale | Après inspection |
|---|---|---|
| Le sujet est-il immédiatement compréhensible ? | Le titre l'est ; le corps de l'accueil parle d'autre chose (testabilité, critères P/D/C, E1/E2). | **Confirmée** : deux problématiques coexistent (D-01). |
| L'accueil explique-t-il la problématique ? | Il l'énonce en une phrase « sous réserve de validation », puis développe la question complémentaire. | Confirmée. |
| L'objectif d'aide à la décision est-il évident ? | Non : aucun chiffre ni visuel de décision sur l'accueil ; les pages de décision sont cachées sous « View 8 more ». | Confirmée (D-04). |
| Le dashboard paraît-il professionnel ? | Oui pour la charte (typographie, couleurs, encadrés « Lecture » et « Limites »). | Nuancée : finitions inégales, pages très longues (D-23, D-28 à D-30). |
| Comprend-on la place de la RO ? | Partiellement : la page « Modélisation » présente un autre modèle que celui de la décision. | Confirmée (D-05). |
| Comprend-on le rôle de Neo4j ? | Non sur la page Neo4j (« registre de provenance ») ; oui sur les pages Aide à la décision et Couplage. | Confirmée (D-09). |
| Le contexte historique occupe-t-il une place excessive ? | Oui : 4 pages historiques, 4 pages de testabilité, 1 page de classement d'épisodes. | Confirmée : environ la moitié des pages est hors du cœur du sujet. |
| Outil de décision ou ensemble de visualisations ? | Plutôt un ensemble de visualisations, avec un vrai noyau décisionnel (Aide à la décision, Couplage, Cartographie). | **Infirmée en partie** : le noyau décisionnel est réel, calculé et vérifié, mais mal mis en avant et entaché de 3 défauts critiques. |
| Convaincant en soutenance ? | Impressionnant par sa profondeur, mais déroutant par sa structure. | Confirmée : convaincant après correction des P0/P1. |

## Verdict en bref

- **Note actuelle : 12/20 environ (barème : 12,25), fourchette 11,5–13,5.**
- **Potentiel après correction des 3 problèmes P0 et des 10 problèmes P1 : 15–16/20.** Ces corrections sont du travail
  d'interface et de rédaction ; aucun modèle n'est à refaire.
- **Les modèles de RO sont justes.** Sur 18 comparaisons avec un calcul indépendant, 16 concordent exactement
  (arrivée, jours sans eau, itinéraire, coût du PL des dépôts 11 250, coûts marginaux 300 / 750 / 750 / 750, grand M
  infaisable / 15 750 / 11 250). Les 2 désaccords viennent de l'interface (D-02, D-03), pas des solveurs.
- **Le couplage Neo4j → Cypher → solveurs → dashboard est réel et démontrable en direct** : une modification écrite par
  le dashboard dans Neo4j change l'itinéraire calculé (jour 6 par d1 → d2, puis jour 10 par d3 → d4), et la
  restauration fonctionne.
- **Mais l'interface affiche trois résultats faux ou trompeurs**, et c'est ce qu'un correcteur exigeant relèverait
  d'abord :
  - **D-02** : dans la Cartographie, après changement de réseau, les contraintes sont désactivées sans avertissement ; NET-INCOMPATIBLE
    apparaît alors faisable par un arc fermé toute l'année.
  - **D-03** : un calcul PLNE interrompu par la limite de temps est présenté comme « infaisable », avec de fausses causes ;
    NET-G20-1 est pourtant faisable.
  - **D-01** : la conclusion répond à une autre problématique que celle de l'accueil.

## Cinq qualités vérifiées

1. **Chaîne réelle Neo4j → Cypher → modèle → solveur.** Requêtes visibles, journal d'exécution chronométré, version du
   réseau, mise à jour dynamique de bout en bout.
2. **Exactitude des solveurs.** Étiquetage, PLNE espace-temps, ε-contrainte, PL avec dual et grand M sont confirmés par
   des méthodes indépendantes.
3. **Expérience A/B/C rigoureuse et honnête.** Protocole figé, 76/76 solutions identiques entre fichiers et Neo4j,
   11 plans irréalisables sur 72 annoncés faisables sans l'information du graphe. La lecture reconnaît que Neo4j ne
   change pas l'optimum et extrait plus lentement (231 ms contre 1 ms).
4. **Séparation stricte historique / expérimental.** Aucune relation entre les nœuds `Net*` et les nœuds historiques
   (requête de contrôle : 0). Les segments historiques sont en tirets « schématiques », le climat est étiqueté
   « moderne », le Rocher sogdien non localisé n'est jamais placé.
5. **Robustesse.** Sans Neo4j, chaque page le dit et bascule sur un export daté, sans exception. Aucune erreur sur les 36
   affichages ; la suite de tests documentée réussit.

## Cinq faiblesses principales

1. **Récit incohérent** : problématique de l'accueil contre réponse des Conclusions, deux parcours conseillés, matrice
   v1 contre v2 (D-01, D-10).
2. **Résultats erronés dans l'interface de décision** (D-02, D-03, D-06, D-07).
3. **Modèle de décision non formulé** dans le dashboard, et page Neo4j qui ne montre ni le schéma du sujet ni sa
   correspondance (D-05, D-09).
4. **Architecture de navigation** : 18 pages, dont les pages du sujet cachées sous « View 8 more » ; environ la moitié
   des pages porte sur la question complémentaire (D-04, D-18, D-20).
5. **Ergonomie de démonstration** : carte trop étroite au vidéoprojecteur, clic sur la carte non fonctionnel, calculs
   PLNE bloquants (D-08, D-11, D-13).

## Chiffres de référence revérifiés

| Chiffre annoncé | Valeur constatée | Source |
|---|---|---|
| 76/76 concordances B = C | 76/76 (données et solutions) | `results/final/summary.json` ; page Couplage |
| 11 plans irréalisables sur 72 | 11/72 (dont 4 sur NET-INCOMPATIBLE ; 7 en janvier) | idem ; `results/final/abc.csv` |
| 19 réseaux abstraits | 19 (requête directe dans Neo4j) | `evidence/neo4j_etat_initial.json` |
| 10 974 nœuds / 38 299 relations | identiques, en direct | idem ; barre latérale |
| 233 tests avant la cartographie | 255 tests aujourd'hui (journal final et relance de l'évaluation : 255 réussis) | `results/final/evidence/pytest_final.log` ; `evidence/pytest_evaluation.log` |
| Contrôle PLNE sur B | 58 accords sur 58 cas conclus ; 18 cas non conclus en 120 s | `summary.json` |

## Ce qui n'a pas pu être vérifié

- **Le conteneur Docker dans le navigateur** : son port n'est pas publié tant que le Streamlit local occupe 8501 (D-12).
  Je ne pouvais pas arrêter ce processus, qui n'a pas été lancé par moi. Sa santé interne a été vérifiée
  (`/_stcore/health` → « ok »).
- **L'affichage sur un vrai vidéoprojecteur, un écran tactile ou pour un daltonien** : seules des largeurs d'écran
  émulées ont été testées.
- **Le barème officiel du professeur** : le barème indicatif de la mission a été appliqué (`08_Grading.md`).

## Fichiers de l'évaluation

`01_Professor_Compliance.md` (conformité) · `02_Page_by_Page_Evaluation.md` · `03_Operations_Research_Audit.md` ·
`04_Neo4j_Integration_Audit.md` · `05_Cartography_Evaluation.md` · `06_Decision_Support_Evaluation.md` ·
`07_UI_UX_Evaluation.md` · `08_Grading.md` · `09_Issues_Register.csv` (36 problèmes : 3 P0, 10 P1, 14 P2, 9 P3) ·
`10_Recommended_Dashboard_Structure.md` · `11_Defense_Demonstration.md` · `12_Professor_Questions.md` ·
`13_Final_Verdict.md` · `evidence/` · `screenshots/`.
