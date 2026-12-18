# 8. Notation académique

Barème indicatif de la mission ; aucun barème officiel n'a été communiqué. La note porte sur **le dashboard tel qu'il
fonctionne aujourd'hui** (instance du 17 décembre 2026), pas sur la documentation ni sur le rapport écrit. La quantité
de pages, de modèles ou de données ne rapporte aucun point en soi.

## 8.1 Barème détaillé

| Critère | Max | Note | Justification | Points perdus |
|---|---:|---:|---|---|
| Conformité aux consignes du professeur | 4 | **2,5** | Schéma (Leg, Route, WeatherZone et équivalents `Net*`), 5 relations, requêtes Cypher, solveurs connectés, scénarios comparables, mise à jour dynamique : tout existe et a été vu fonctionner. 7 exigences entièrement satisfaites, 10 avec adaptation justifiée, 7 partiellement | −0,75 : l'accueil et les conclusions répondent à une autre problématique (D-01). −0,25 : Ship, Port et Regulation ne sont jamais montrés (D-09). −0,25 : ni ordonnancement, ni arbitrage vitesse / consommation, réglementation réduite à des fermetures. −0,25 : aucune route calculée sur une carte, et alertes absentes du plan choisi |
| Qualité des modèles de RO | 3 | **2** | Modèles justes et variés : plus court chemin sous ressources dépendant du temps (étiquetage et PLNE espace-temps), ε-contrainte exacte, PL des dépôts avec dual, grand M, Pareto, solutions supportées. Vérifiés indépendamment : 16 accords sur 18, les 2 écarts relevant de l'interface | −0,75 : le modèle de décision n'est formulé nulle part dans le dashboard, alors que la page Modélisation formule un autre modèle (D-05). −0,25 : incertitude et sensibilité traitées hors des réseaux de navigation |
| Couplage Neo4j–Cypher–solveurs | 3 | **2** | Chaîne réelle et chronométrée ; données relues à chaque affichage ; modification par le dashboard → recalcul → restauration vérifiés ; repli explicite sans Neo4j ; séparation stricte des espaces ; A/B/C honnête | −0,5 : la Cartographie perd les contraintes au changement de réseau (D-02), ce qui contredit l'argument du couplage. −0,25 : schéma du sujet et correspondance absents de la page Neo4j (D-09). −0,25 : 3 types de contraintes stockés sans effet sur le modèle (D-26) |
| Utilité réelle pour l'aide à la décision | 3 | **1,5** | Deux scénarios réglables, effet de l'information démontré en un clic, infaisabilité expliquée, front, sensibilité au mois, dépôts | −0,5 : trois résultats faux ou trompeurs sur des parcours plausibles (D-02, D-03, D-06/D-07). −0,5 : aucune recommandation argumentée, compromis non interprétés (D-22). −0,5 : objectif non choisi par l'utilisateur ; vitesse et consommation ne sont pas des décisions |
| Cartographie et visualisations scientifiques | 2 | **1,25** | Carte historique issue des données, honnête sur l'incertitude, tracés schématiques déclarés, couches climatiques et hydrographiques étiquetées « modernes » ; bons graphiques statistiques | −0,25 : clic inopérant (D-08). −0,25 : carte trop étroite, surchargée, cadrage (D-11, D-27). −0,25 : schéma Neo4j illisible, carte Logistique vide, graphique des compromis trompeur (D-09, D-19, D-07) |
| Interactivité et ergonomie | 2 | **1** | Interactivité riche et réelle (plus de 30 interactions testées sans exception) ; mode Présentation / Exploration | −0,5 : pages du sujet cachées (« View 8 more »), 18 pages, pages très longues (D-04, D-23). −0,25 : PLNE bloquante sans retour visuel (D-13). −0,25 : finitions (libellés anglais, formats, troncatures, contrastes) |
| Validation et fiabilité des résultats | 2 | **1,5** | A/B/C à protocole figé, banc de 100 cas, exemples manuels, 255 tests réussis, vérification indépendante concordante sur les solveurs | −0,5 : la fiabilité **de l'interface** n'est pas au niveau de celle des modèles ; 4 défauts d'affichage de résultats échappent aux tests (D-02, D-03, D-06, D-07) |
| Qualité pédagogique | 1 | **0,5** | Encadrés « Lecture » et « Limites » exemplaires ; laboratoire Pareto remarquable | −0,5 : récit contradictoire (deux problématiques, deux parcours, deux matrices) et modèle central non expliqué |
| **Total** | **20** | **12,25** | | |

## 8.2 Notes distinctes

| Dimension | Note /20 | Justification courte |
|---|---:|---|
| Qualité scientifique du dashboard | **13** | Modèles justes et vérifiés, honnêteté remarquable sur les limites et les sources ; mais modèle central non formulé, trois erreurs d'interprétation affichées, incohérence v1 / v2 |
| Qualité informatique et fonctionnelle | **12** | Chaîne Neo4j–solveurs réelle, repli robuste, 255 tests, Docker ; mais état de widget mal géré (D-02), statut de solveur mal traduit (D-03), clic carte inopérant, calculs bloquants, port de démonstration occupé |
| Design et expérience utilisateur | **11** | Identité visuelle professionnelle ; architecture de navigation inadaptée, pages longues, page phare illisible au vidéoprojecteur, finitions |
| Conformité aux attentes du professeur | **11** | Exigences techniques couvertes ; message principal décalé (testabilité), concepts du sujet non montrés, décision de navigation appauvrie |

## 8.3 Note académique globale

**Note actuelle : 12/20, fourchette raisonnable 11,5 – 13,5.**

- La borne haute (13,5) correspond à un correcteur sensible à la profondeur et à l'honnêteté scientifique, qui ne tombe
  pas sur les défauts D-02 et D-03 pendant la démonstration.
- La borne basse (11,5) correspond à un correcteur qui ouvre l'application seul, ne trouve pas les pages du sujet, lit
  la conclusion et provoque une erreur en changeant de réseau.

**Potentiel après correction** :
- **3 problèmes P0 et 10 problèmes P1 corrigés : 15 à 16/20.** Aucun modèle n'est à refaire ; il s'agit d'interface,
  de structure et de rédaction.
- **Corrections P2 en plus**, carte « plan conseillé » (06, §6.6) et page Modèles complète : la note pourrait
  approcher **17/20**.
