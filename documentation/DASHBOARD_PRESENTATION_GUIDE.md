# Guide de présentation du dashboard (soutenance)

> Pour l'équipe qui présente le projet devant le jury. Parcours conseillé d'environ 12 minutes, démonstrations à
> faire en direct, questions probables et réponses fondées sur les résultats. Les chiffres cités sont ceux
> qu'affiche le dashboard le 2026-12-12, vérifiés par `tools/verify_dashboard_numbers.py` (44 sur 44).

## 1. Avant de commencer (5 minutes avant)

1. `docker compose ps` : `ro-alexandre-neo4j` et `ro-alexandre-dashboard` doivent être « healthy ». Sinon,
   lancer `docker compose up -d` et attendre environ une minute.
2. Ouvrir **http://localhost:8501** et vérifier, dans la barre latérale : « Neo4j 5.26.35 en service :
   9 627 nœuds, 34 016 relations ».
3. Choisir le mode **Présentation**, avec le zoom du navigateur à 100 % et le plein écran (F11).
4. Ouvrir le laboratoire une fois : le premier calcul est mis en cache et la démonstration sera instantanée.
5. **Plan B.** Si Neo4j ne répond pas, le dashboard reste utilisable : la page Neo4j le signale et affiche l'export
   daté. Si Docker ne démarre pas, lancer en local (`.venv\Scripts\python -m streamlit run dashboard\app.py`). En
   dernier recours, utiliser les captures de `dashboard/screenshots/`.

## 2. Parcours conseillé

| # | Page | Durée | À montrer | Message à faire passer |
|---|---|---|---|---|
| 1 | Accueil | 1 min | la problématique et Q1–Q4 | « Nous ne demandons pas si Alexandre était optimal, mais **à quelles conditions** on pourrait le tester, et si les sources les remplissent. » |
| 2 | Contexte historique | 1 min | la carte : numéros sans traits, losanges des entités étendues | « Les numéros suivent le récit d'Arrien ; nous ne les relions pas, car une succession dans le récit n'est pas une route. » |
| 2 bis | Atlas de la campagne | 1 min | la carte des territoires (empires perse et d'Alexandre, noms de régions attestés avant 330), puis le curseur des années | « Les emprises sont des reconstructions savantes (AWMC, Barrington Atlas) ; 20 des 24 lieux d'épisodes y tombent ; les épisodes du Pendjab sont au-delà de la limite tracée. » |
| 3 | Données et qualité | 1 min | section 3, les 160 mentions | « Sur 137 mentions chiffrées d'Arrien, une seule mesure un segment complet. » |
| 4 | Modélisation | 2 min | contraintes de flot et MTZ ; le tableau du graphe jouet | « Un chemin efficace peut n'être optimal pour aucune pondération : 0-2-3-4 est efficace mais non supporté. » |
| 5 | Laboratoire | 2 min | démonstrations A et B (§3) | l'optimisation directe et inverse en direct |
| 6 | E1 | 1 min | section 1 (strate « non triviales ») | « Même avec une information parfaite, le glouton n'atteint l'optimum que dans 21,8 % des cas non triviaux d'OP-C. » |
| 7 | E2 | 2 min | sections 2 et 3, puis le tableau C-A à C-D | « Un chemin efficace est un indice faible : rapport de vraisemblance médian de 5,6 contre le hasard, 2,3 contre une marche au hasard, 1,29 contre une règle myope. » |
| 8 | Incertitude | 1 min | le curseur ε de la démonstration | « Dès ±5 % d'erreur, on ne reconnaît l'optimisateur que dans 89,1 % des cas ; à ±50 %, 96,5 % des choix au hasard deviennent “possiblement efficaces”. » |
| 9 | Testabilité historique | 1 min | la matrice des 12 conditions | « Aucune des conditions n'est disponible dans les sources lues : 0 sur 12. » |
| 10 | Conclusions | 1 min | « Réponse à la problématique » | « L'hypothèse n'est ni confirmée ni réfutée : elle n'est pas testable avec ces sources. C'est un résultat sur l'information disponible, pas un jugement sur Alexandre. » |

## 3. Démonstrations en direct

**A. Optimisation directe (laboratoire, graphe jouet).**

1. Poids (34 ; 33 ; 33) : le chemin choisi est 0-1-2-3-4.
2. Mettre le poids du coût à 100 et les deux autres à 0 : on obtient toujours 0-1-2-3-4, le plus court chemin
   (C = 7).
3. Remettre (34 ; 33 ; 33), puis monter la difficulté à 66 : le choix passe à 0-1-2-4 (D = 3). Avec
   (20 ; 60 ; 20), il passe à 0-2-4 (D = 1).

Message : la pondération décide du compromis.

**B. Un décideur à budgets choisit un chemin qu'aucune somme pondérée ne choisit.**

1. Règle « Budgets », puis abaisser b_D à 6 : le chemin choisi devient **0-2-3-4** (P = 10, D = 6, C = 8). C'est le
   losange rouge du front, efficace mais non supporté.
2. Dans « Région des pondérations compatibles », sélectionner 0-2-3-4 : aucune pondération ne le rend optimal.

Message : observer ce choix réfute un décideur à somme pondérée ; c'est pourquoi le test T-WS rejette 38,3 % des
choix d'un vrai optimisateur à budgets (page E2).

**C. Optimisation inverse.**

Dans « Région des pondérations compatibles », sélectionner 0-1-2-3-4 : les pondérations compatibles couvrent
73,2 % du triangle. Message : une seule décision renseigne peu sur les préférences. Sur la page E2, section 5,
trois décisions resserrent la région, à condition d'être indépendantes.

**D. Incertitude.**

Page Incertitude, section 2 : déplacer ε de 0 à 0,5. Les verdicts « nécessairement efficace » deviennent
« possibles seulement ». Message : avec des données imprécises, le test ne discrimine plus.

**E. Provenance (page Graphe Neo4j, section 3).**

La requête Q12 avec la condition C-seg remonte 14 chaînes auteur → œuvre → passage → mention → condition.
Message : chaque statut de la matrice est traçable jusqu'au passage d'Arrien.

## 4. Questions probables et réponses

| Question | Réponse | Où le montrer |
|---|---|---|
| « Alors, Alexandre était-il optimal ? » | Ni confirmé ni réfuté : les sources ne contiennent pas ce qu'exige un test (alternatives chiffrées, mesures précises, décisions indépendantes). C'est notre réponse, et elle est démontrée. | Conclusions ; Testabilité historique |
| « Où est la recherche opérationnelle ? » | Modèle PLNE de chemin tri-objectif (flot et MTZ), méthode exacte contre heuristiques (E1), théorie multicritère : Pareto, chemins supportés, ε-contrainte, optimisation inverse et régions W(p). S'y ajoutent la Proposition 1 sur les données par intervalles, et le simplexe, le grand M et la dualité dans le notebook 14. | Modélisation ; Laboratoire ; E1 ; E2 |
| « Pourquoi ne pas donner des valeurs P et D aux villes ? » | Aucune source ne les mesure : toute valeur serait inventée. Et E2 montre que, même avec des valeurs parfaites, il manquerait les alternatives. | Données (section 4) ; Testabilité |
| « Un rapport de vraisemblance de 5,6, c'est une probabilité de 85 % ? » | Non. Un rapport de vraisemblance multiplie une cote a priori, que nous ne fixons pas ; nous ne donnons aucune probabilité a posteriori. | E2 (encadré « Limites ») |
| « Pourquoi des heuristiques si le PLNE est rapide ? » | E1 est l'expérience secondaire : à ces tailles, le PLNE prouve l'optimum en moins d'une minute ; les heuristiques montrent qu'une règle simple rate souvent l'optimum, même avec une information parfaite. | E1 |
| « Vos décideurs simulés sont-ils réalistes ? » | Ce sont des modèles déclarés à l'avance (protocole gelé) : nos conclusions sont conditionnelles à ces modèles, et les seuils (5 %, 80 %, LR 3, 10 %) sont des conventions publiées avec les courbes complètes. | E2 ; Conclusions (limites) |
| « Qu'est-ce que la correction A7 ? » | Après lecture des résultats, des chemins « jumeaux » (mêmes critères) faussaient des départages. 54 instances ont été recalculées et 80 valeurs du résumé ont changé, sans changer les conclusions. Les valeurs d'avant la correction sont publiées. | E2 (section 6) |
| « À quoi sert Neo4j ? » | C'est un registre de provenance interrogeable : chaque statut et chaque chiffre remonte à son passage. Neo4j ne calcule aucun itinéraire. | Graphe Neo4j |
| « Et si une valeur manque ? » | Une absence n'est jamais convertie en zéro. Sans P ni D, le test « nécessairement efficace » se réduit à « le chemin le moins cher » (Corollaire 4) : la condition C-C est remplie, mais dégénérée. | Incertitude (section 3) |
| « La séquence d'Arrien est-elle un chemin du modèle ? » | Non : elle repasse par Babylone (événements 13 et 25), alors que le modèle impose un chemin élémentaire (MTZ). C'est une limite de validité du modèle. | Testabilité (« Validité du modèle ») |

## 5. Ce qu'il ne faut pas dire

- « Alexandre était optimal » ou « n'était pas optimal ».
- « La route d'Alexandre passait par… » : la carte et Neo4j ne contiennent aucune route attestée.
- « Probabilité que… » à partir d'un rapport de vraisemblance.
- « Les lectures des sources ont été vérifiées par des historiens » : les verdicts de lecture ont été établis par
  l'assistant d'IA et doivent être relus par l'équipe (encadrés « Limites »).
- Toute valeur, difficulté ou rang attribué à une ville réelle.
