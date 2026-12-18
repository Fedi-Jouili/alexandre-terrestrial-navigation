# 12 — Revue pédagogique de DM2 : comprendre et expliquer le travail soi-même

> **Pour qui ?** Pour vous, afin que vous puissiez présenter le projet devant le professeur sans réciter des
> chiffres. Chaque expérience suit le même plan : question, objectif, principe mathématique, données, protocole,
> résultats, interprétation, lien avec la problématique, limites.
>
> **Comment lire les chiffres ?** Ce sont les valeurs réelles des fichiers indiqués, issus des exécutions
> confirmatoires du protocole gelé. Pour vérifier un chiffre, ouvrez le fichier cité.

---

## 0. L'idée du projet en une minute

On se demande si l'itinéraire d'Alexandre était « optimal ». Avant de répondre, il faut se demander **ce qu'il
faudrait savoir** pour pouvoir répondre. C'est le cœur de DM2 :

1. **Mathématiques** : ce que veut dire « optimal » quand il y a trois critères (valeur, difficulté, coût).
2. **Expérience E2** : sur des cartes inventées, on simule des décideurs dont on connaît le comportement, et l'on
   regarde si nos tests savent les reconnaître.
3. **Sources** : on regarde si les textes antiques fournissent les informations dont les tests ont besoin.

Une phrase pour le jury : *« Nous ne prouvons pas qu'Alexandre était optimal ou non : nous montrons à quelles
conditions une telle preuve serait possible, et nous vérifions si les sources les remplissent. »*

---

## 1. Les notions indispensables, avec des exemples à refaire à la main

### 1.1 Dominer, être efficace (Pareto)

Un chemin **en domine** un autre s'il est au moins aussi bon sur les trois critères **et** strictement meilleur
sur au moins un.

*Exemple.* Le chemin A vaut (valeur 10, difficulté 6, coût 8) et le chemin B vaut (10, 5, 8). Ils ont même valeur
et même coût, mais B est moins difficile : B domine A.

Un chemin est **efficace** (Pareto-optimal) si aucun autre ne le domine.

**Piège à éviter** : « meilleur sur les trois critères à la fois » est une définition trop faible. Avec elle,
dans l'exemple, A ne serait pas dominé, parce que B n'est pas meilleur sur la valeur.

### 1.2 Supporté ou non supporté

Une **somme pondérée** donne des poids w = (w_P, w_D, w_C), positifs et de somme 1, aux trois critères, puis choisit
le chemin de meilleur score. Un chemin efficace est **supporté** s'il est le meilleur pour au moins un jeu de poids.

*Exemple de l'exemple jouet (`suivi/Audit/figures/dm2_toy_weight_triangle.png`).*
- Le chemin 0-2-3-4 vaut (10, 6, 8).
- La moyenne de deux autres chemins efficaces, (7, 3, 9) et (13, 8, 7), vaut (10 ; 5,5 ; 8) : même valeur, même
  coût, moins difficile.
- Pour tous les poids, l'un des deux bat donc 0-2-3-4 : il est efficace mais **non supporté**.
- Morale : un décideur qui raisonne par « budgets » peut le choisir, alors qu'aucun décideur à somme pondérée ne le
  choisira.

### 1.3 Optimisation directe et optimisation inverse

- **Directe** : on connaît les poids, on cherche le meilleur chemin.
- **Inverse** : on **observe** un chemin choisi, et on cherche quels poids le rendent optimal. L'ensemble de ces
  poids est la **région compatible** W. On la dessine dans un triangle : chaque point du triangle est un jeu de
  poids, et chaque coin correspond à « tout sur un seul critère ».

### 1.4 Identifiabilité

Plus la région compatible est **petite**, mieux on connaît les préférences du décideur.
- **Aire** : la part du triangle encore possible.
- **Diamètre** : la plus grande distance entre deux jeux de poids encore possibles.

Les deux sont nécessaires. Une région très fine mais très longue a une petite aire et pourtant une direction mal
connue (`suivi/Audit/figures/dm2_two_decisions_intersection.png`).

L'aire n'est **pas** la probabilité que le décideur ait tels poids. Elle ne prend ce sens que si l'on suppose au
départ que tous les poids étaient également probables.

### 1.5 Tester un comportement, ce n'est pas tester une propriété

- « Ce chemin est-il efficace ? » est une question **mathématique** : la réponse est oui ou non.
- « Ce chemin a-t-il été choisi par un optimisateur ? » est une question **comportementale**. Un chemin tiré au
  hasard peut être efficace par chance.

On compare donc deux taux :
- **α** (fausse alarme) : la part des choix **au hasard** que le test déclare efficaces ;
- **β** (détection) : la part des choix **d'un optimisateur** que le test déclare efficaces.

Le **rapport de vraisemblance** LR = β/α dit combien de fois l'observation « le test est passé » est plus probable
sous l'hypothèse « optimisateur » que sous l'hypothèse « hasard ». Repères de Kass et Raftery (1995) : en dessous de
3, la preuve est négligeable ; au-delà de 20, forte ; au-delà de 150, très forte.

*Exemple.* Si 50 % des chemins sont efficaces, un choix au hasard passe le test une fois sur deux. Un optimisateur
passe toujours, donc LR = 1/0,5 = 2 : observer un chemin efficace ne prouve presque rien.

### 1.6 Possiblement et nécessairement efficace

Quand on ne connaît les valeurs que dans des **intervalles** :
- un chemin est **possiblement efficace** s'il l'est pour au moins une valeur possible ;
- il est **nécessairement efficace** s'il l'est pour toutes.

**Proposition 1 (adaptation de résultats classiques, pas une découverte).** Il suffit de tester un seul cas : le
scénario le plus favorable au chemin (pour « possible ») et le plus défavorable (pour « nécessaire »). La raison :
quand on compare deux chemins, ce qu'ils ont en commun s'annule ; seules comptent les différences, et le scénario
extrême les pousse toutes dans le même sens.

Quand **on ne sait rien** de la valeur et de la difficulté, mais que le coût est connu (corollaire 4) :
- un chemin est possiblement efficace sauf si un réordonnancement des **mêmes** sommets coûte moins cher. Dans E2,
  c'est le cas d'environ la moitié des chemins tirés au hasard (47,9 %, `results/v2/e2/analysis/summary.json`,
  scénario `I2inf_m1.0`) ;
- seul le chemin le moins coûteux (à des réordonnancements de ses propres sommets près) est nécessairement
  efficace.

Le résultat ne dépend d'aucune borne inventée. Il a une conséquence importante pour E2 : sans information sur la
valeur et la difficulté, « nécessairement efficace » veut seulement dire « le moins cher ». Le test ne dit alors
plus rien d'un compromis.

---

## 2. Les expériences

Les chiffres ci-dessous sont les valeurs réelles d'`suivi/Audit/11_DM2_Experimental_Results.md`. Le fichier source
est cité à chaque fois.

### 2.1 E1 — Les méthodes simples trouvent-elles le meilleur chemin ?

**Question.** Si l'on connaissait parfaitement les gains, les difficultés et les coûts, une règle simple
suffirait-elle pour trouver le meilleur chemin ?

**Objectif.** Savoir si « avoir un bon chemin » et « avoir le meilleur chemin » sont la même chose. Si les règles
simples atteignaient presque toujours l'optimum, un itinéraire raisonnable serait déjà un indice d'optimalité.

**Principe mathématique.**
- **OP-C** : choisir un chemin de s à t qui **maximise le gain P**, avec un coût C au plus égal à (1 + β) fois le
  coût du plus court chemin (pcc). β vaut 0,5 ou 1 : on accepte 50 % ou 100 % de détour.
- **OP-CD** : même chose, avec en plus une limite sur la difficulté D, fixée à mi-chemin entre la difficulté du
  pcc et celle de l'optimum d'OP-C. Ainsi, la contrainte de difficulté gêne vraiment.
- **Référence** : le PLNE (programme linéaire en nombres entiers) donne l'**optimum prouvé**.
- **Méthodes comparées** :
  - le **glouton** part du plus court chemin et insère, à chaque pas, le sommet qui augmente le plus le gain,
    tant que les budgets le permettent ;
  - la **recherche locale** part du glouton et essaie des échanges ;
  - le **recuit simulé** accepte parfois une solution moins bonne pour sortir d'un piège, avec 10 graines.

**Exemple simple.** Trois sommets intermédiaires A (gain 5), B (gain 4) et C (gain 3). Le glouton insère d'abord
A, qui augmente le plus le gain, mais A coûte cher : il n'a ensuite plus le budget pour B et C. Or B + C
rapportait 7, plus que A seul. Le glouton s'arrête sur
un « bon » chemin qui n'est pas le meilleur. Le recuit, lui, peut retirer A pour essayer B + C.

**Données.** 840 cartes **inventées** :
- 6 tailles (10 à 60 sommets), 2 densités, 3 corrélations entre gain et difficulté, 2 budgets, 10 répétitions ;
- plus 120 cartes avec des gains très inégaux (loi exponentielle).

**Protocole.** Chaque carte est résolue par les 4 méthodes, sur les deux problèmes. Le plan, les graines et les
tests statistiques ont été fixés **avant** les calculs (protocole gelé).

**Résultats** (`results/v2/e1/analysis/summary.json`) :
- **PLNE** : optimal dans 1 680 cas sur 1 680, en moins d'une minute.
- **Cartes « triviales »** : sur 18 % des cartes OP-C et 35 % des cartes OP-CD, le meilleur chemin est
  simplement le plus court. Il n'y a rien à chercher, et toutes les méthodes réussissent.
- **Sur les autres cartes**, la part des cas où la méthode trouve l'optimum est la suivante :

  | Problème | Glouton | Recherche locale | Recuit |
  |---|---|---|---|
  | OP-C | 22 % | 27 % | 42 % |
  | OP-CD | 23 % | 34 % | 53 % |

- **Classement** : recuit > recherche locale > glouton, avec des différences significatives après correction
  pour 6 comparaisons.
- **Taille** : quand le nombre de sommets double, la cote de réussite est divisée par deux environ.
- **Corrélation ρ** entre gain et difficulté : pas d'effet démontré. Pour OP-C, c'est même impossible par
  construction : ρ ne change que D, qu'OP-C n'utilise pas. Ce « placebo » sort bien nul.

**Interprétation.** Même avec une information parfaite, une règle simple rate souvent l'optimum. Elle s'en
approche pourtant : l'écart médian du recuit n'est que de 1,5 %. Un chemin « raisonnable » n'est donc pas une
preuve d'optimalité.

**Lien avec la problématique.** E1 répond à la partie algorithmique de Q2 : « calculer l'optimum » et « se
comporter de façon sensée » sont deux choses différentes. C'est pourquoi E2 se demande ce qu'on peut **inférer**
d'un choix observé.

**Limites.**
- Les cartes sont abstraites.
- Les heuristiques gardent les réglages de la v1, sans réglage fin.
- Les temps ont été mesurés pendant qu'une autre expérience tournait.
- E1 ne dit rien de la campagne réelle.

**Question piège possible.** *« Pourquoi ne pas avoir comparé à l'itinéraire d'Alexandre ? »* — Parce qu'il
faudrait les gains, difficultés et coûts de tous les itinéraires possibles. Le §5 de l'Audit 11 montre que les
sources ne les donnent pas.

### 2.2 E2 — Peut-on reconnaître un optimisateur à ses choix ?

**Question.** Si l'on observe seulement le chemin choisi, peut-on dire si celui qui l'a choisi optimisait ?

**Objectif.** Mesurer ce que valent les tests d'optimalité **avant** de les appliquer à l'histoire. On le fait sur
des cartes inventées où l'on **sait** qui optimise : comme un médecin qui teste un examen sur des patients dont il
connaît déjà le diagnostic.

**Principe mathématique.**
- Deux tests : **T-PE** (« le chemin est-il efficace ? ») et **T-WS** (« est-il le meilleur pour au moins un jeu de
  poids strictement positifs ? », c'est-à-dire supporté).
- Trois décideurs : **O-WS** (somme pondérée avec des poids tirés au hasard), **O-EPS** (maximise la valeur sous un
  budget de difficulté et un budget de coût), **M-MYOPE** (à chaque carrefour, prend le meilleur pas suivant, sans
  regarder plus loin).
- Deux « hasards » de référence : **R1** (un chemin tiré au sort parmi tous) et **R2** (un voyageur qui choisit
  chaque route au hasard).
- Pour chaque carte : α = probabilité qu'un chemin du hasard passe le test, β = probabilité qu'un chemin du
  décideur passe, et **LR = β/α** (voir 1.5).
- On dégrade ensuite l'information : erreurs de mesure (ε), valeurs manquantes (m), coûts connus par une borne
  (κ). La Proposition 1 donne les verdicts « nécessairement / possiblement efficace » sans approximation.

**Exemple simple.** Une carte a 4 chemins : 3 sont efficaces, 1 est dominé. Un optimisateur prend toujours un
efficace (β = 1). Un chemin tiré au sort est efficace 3 fois sur 4 (α = 0,75). LR = 1/0,75 ≈ 1,3 : voir un chemin
efficace ne prouve presque rien. Sur une carte à 1 000 chemins dont 10 efficaces, α = 0,01 et LR = 100 : là,
l'observation devient une vraie preuve. **Tout dépend du nombre d'alternatives.**

**Données.** 1 440 cartes inventées : 990 « géométriques » de 8 à 14 sommets, 360 « en couches » (18 sommets, dont 16
intermédiaires ; même taille, nombre de chemins variable) et 90 avec des valeurs très inégales. Chaque carte a de 1 à
568 811 chemins, tous énumérés.

**Protocole.** Plan, graines, tests et seuils fixés avant les calculs (protocole gelé). Un défaut découvert après
coup (chemins « jumeaux », amendement A7) a été corrigé en appliquant la règle écrite au protocole ; les valeurs
d'avant correction sont publiées et les conclusions n'ont pas changé.

**Résultats** (`results/v2/e2/analysis/summary.json`, détail dans `suivi/Audit/11` §4) :
- **Le hasard passe souvent le test.** Dans les petites cartes, 83 % des chemins tirés au sort sont efficaces. La
  part baisse quand le nombre de chemins augmente (H2a), mais pas pour le voyageur au hasard R2, qui choisit des
  chemins courts, souvent efficaces : une seule carte sur 990 descend sous 5 %.
- **Preuve modeste contre R1, négligeable contre R2.** LR médian de T-PE : 5,6 contre R1,
  2,3 contre R2 (seuil de 3).
- **Le myope ressemble à l'optimisateur.** Le décideur myope choisit un chemin efficace 75 % du temps ;
  LR(optimisateur contre myope) = 1,3 (H2c retenue).
- **T-WS rejette un vrai optimisateur.** 38 % des choix du décideur à budgets ne sont pas supportés (H2d
  retenue).
- **Une seule décision dit peu des préférences.** Le chemin choisi reste optimal pour 58 % des jeux de
  poids possibles en médiane. Il faut **4 décisions indépendantes** pour descendre sous 10 % (C-D).
- **L'information compte.** Avec 10 % d'erreur sur les mesures, l'optimisateur n'est plus reconnu que dans
  79,5 % des cas (C-B : 5 % d'erreur au plus). Sans valeur ni difficulté, le test ne vérifie plus que
  « est-ce le chemin le moins cher ? » (C-C dégénérée).

**Interprétation.** Un test d'optimalité ne prouve presque jamais l'optimisation ; il peut en revanche la
**réfuter** : un chemin dominé exclut l'optimisateur à somme pondérée. Pour qu'une confirmation ait de la valeur,
il faut beaucoup d'alternatives connues, des mesures précises et plusieurs décisions indépendantes.

**Lien avec la problématique.** E2 fournit la liste chiffrée des conditions (C-A à C-D) que le volet historique
confronte aux sources (2.3).

**Limites.**
- Cartes abstraites et décideurs simulés : d'autres modèles donneraient d'autres chiffres.
- Énumération limitée à 14 sommets (18 en couches).
- Données manquantes tirées au hasard, décisions multiples indépendantes : deux hypothèses favorables.
- Le LR suppose que l'on connaît toute la carte, ce qui n'est jamais le cas en histoire.

**Question piège possible.** *« Si l'itinéraire d'Alexandre était efficace, ne serait-ce pas une preuve ? »* —
Non : un voyageur qui avance au hasard tombe souvent sur un chemin efficace, et une règle myope aussi (LR
1,3 seulement entre optimisateur et myope). Et sans connaître les itinéraires non suivis, on ne peut même
pas savoir s'il était efficace.

### 2.3 Volet historique — Les sources donnent-elles ce qu'un test exige ?

**Question.** Les textes antiques fournissent-ils les informations dont les tests d'E2 ont besoin ?

**Objectif.** Répondre à Q4 sans rien inventer : on ne calcule aucun optimum historique, on dresse l'**inventaire**
de ce qui est mesuré dans les sources.

**Principe.** Un test d'optimalité a besoin de cinq informations :
1. **l'ensemble des choix possibles** : les itinéraires qu'Alexandre aurait pu prendre ;
2. **les valeurs des trois critères** pour le chemin suivi et pour les autres ;
3. **la précision** de ces valeurs ;
4. **plusieurs décisions indépendantes** du même décideur ;
5. les **hypothèses du modèle** : additivité, un seul chemin, un seul décideur.

**Données.**
- Arrien, *Anabase*, dans la traduction anglaise de Chinnock (205 chapitres).
- Diodore, livre XVII.
- Plutarque, *Vie d'Alexandre*.
- Le corpus de 25 événements et de 24 « segments » entre événements consécutifs, déjà constitué.

**Protocole.**
1. Un programme repère toutes les mentions chiffrées : « 20 days », « 600 stades »…
2. **Chaque mention est lue** et classée : mesure-t-elle vraiment un trajet entre deux événements, ou autre
   chose ?

**Exemple simple.** « Alexandre campa à 5 stades de la ville » contient un nombre, mais ce n'est pas la longueur
d'un trajet. Un programme le compterait comme une information de coût ; la lecture le classe en « dimension
locale ».

**Résultats** (`Data/metadata/verified_segment_observations.csv`, `Data/processed/availability_matrix.csv`) :
- **Arrien** : 137 mentions repérées, dont **une seule** mesure un segment complet (Babylone → Suse, 20 jours).
- **Couverture des 24 segments** : 1 avec un coût complet, 8 avec des morceaux, 15 sans rien.
- **Diodore et Plutarque** confirment deux durées (Tyr, 7 mois ; Gédrosie, 60 jours) et ajoutent quelques
  portions.
- **Fausse contradiction évitée** : 16 jours chez Diodore et 10 jours chez Arrien semblaient se contredire, mais
  ils décrivent deux traversées différentes du Caucase.
- **Matrice de disponibilité** : aucune des 12 conditions n'est « disponible ».
  - L'ensemble des itinéraires possibles est **non identifiable**.
  - Les coûts des alternatives sont **manquants**.
  - L'indépendance des décisions, l'unicité du décideur et l'additivité sont **non vérifiables**.

**Interprétation.** Le manque principal n'est pas la précision des chiffres : c'est l'**absence des
alternatives**. Les sources racontent le chemin suivi, presque jamais ceux qui ne l'ont pas été. Or, sans
alternatives, on ne peut calculer ni α ni l'ensemble efficace.

**Lien avec la problématique.** C'est la réponse à Q4. Elle s'appuie sur les conditions mesurées par E2 (voir
2.2).

**Limites.**
- Les sources sont lues en traduction anglaise.
- Seules les mentions chiffrées ont été repérées.
- Les verdicts de lecture ont été établis par l'assistant d'IA qui a conduit le travail : **relisez-les** dans
  `Data/metadata/verified_segment_observations.csv` et `verified_cross_source_observations.csv` avant de les
  présenter comme les vôtres.
- Quinte-Curce n'a pas été obtenu.
- Une absence dans nos repérages n'est pas une preuve d'absence dans les sources.

**Question piège possible.** *« Avec plus de sources, le test deviendrait-il possible ? »* — Plus de chiffres
amélioreraient la précision, condition C-B. Mais le manque d'alternatives (C-A) et de décisions indépendantes
(C-D) tient à la nature même des récits, pas à leur nombre.

---

## 3. Les méthodes de RO, montrées sur l'exemple jouet (notebook 14)

Le projet relève d'un cours de recherche opérationnelle. Le solveur HiGHS fait tout cela en interne ; le notebook
14 le montre pas à pas sur le petit graphe du notebook 05 (5 sommets, 8 arcs, 6 chemins). Voir aussi `suivi/Audit/14`.

### 3.1 Le plus court chemin est un programme linéaire

**Idée.** Une variable par arc (1 si on l'emprunte). Un chemin de s à t est un flot d'une unité : en chaque
sommet, ce qui entre moins ce qui sort vaut 1 en t et 0 ailleurs. Ces contraintes forment la **matrice
d'incidence** du graphe.

**Le fait remarquable.** Cette matrice est **totalement unimodulaire** : toute sous-matrice carrée a un
déterminant −1, 0 ou 1. Les 1 286 sous-matrices de l'exemple ont été vérifiées. Conséquence : le programme
linéaire donne directement un chemin entier, sans imposer « 0 ou 1 ».

**Question piège.** *« Alors pourquoi le projet a-t-il besoin d'un PLNE ? »* — Parce qu'ajouter une contrainte
de difficulté (une ligne avec des coefficients 2 et 5) casse l'unimodularité (§3.5).

### 3.2 Le simplexe et la méthode du grand M

**Idée.** Le simplexe va de sommet en sommet du polyèdre en améliorant l'objectif. Les contraintes de flot sont
des égalités : il faut une base de départ artificielle. On ajoute une variable **artificielle** par égalité, avec un
coût M énorme ; le simplexe les chasse s'il existe une solution.

**Sur l'exemple.** Il faut 7 pivots. Les 5 premiers sont **dégénérés** : ils changent la base sans changer la
solution. Le 6ᵉ donne 0-1-2-4 (coût 9), le 7ᵉ donne 0-1-2-3-4 (coût 7), le même résultat que Dijkstra.

### 3.3 La dualité : ce que calcule vraiment Dijkstra

**Idée.** Le dual attache un « potentiel » π à chaque sommet : π_j − π_i ≤ coût de l'arc (i, j). On maximise π_t.

**Sur l'exemple.** Les potentiels duaux optimaux valent (0, 2, 3, 5, 7) : ce sont exactement les étiquettes de
Dijkstra. **Dualité forte** : π_t = 7 = coût du plus court chemin. **Écarts complémentaires** : chaque arc
emprunté vérifie π_j − π_i = coût.

**Phrase pour le jury.** *« L'algorithme de Dijkstra construit une solution duale optimale du programme linéaire
du plus court chemin. »*

### 3.4 L'analyse de sensibilité, et ce qu'est vraiment W(p)

**Idée.** De combien un coût peut-il bouger sans changer la solution optimale ? Le tableau final du simplexe le dit
sans rien recalculer. Exemple : le coût de l'arc 0→2 (4) peut descendre jusqu'à 3 ; en dessous, 0-2-3-4 devient
meilleur.

**Lien avec E2.** Avec trois critères pondérés, la même question devient : pour quels poids le chemin reste-t-il
optimal ? C'est la **région W(p)**. Une grande région, par exemple 73,2 % du triangle pour 0-1-2-3-4, veut dire
que le choix est stable, et donc qu'il révèle mal les préférences.

### 3.5 Le test « chemin supporté », le grand M et le lemme de Farkas

**Idée.** « Existe-t-il des poids qui rendent ce chemin optimal ? » est un programme linéaire. Si le simplexe
termine avec une artificielle encore positive, la réponse est **non**.

**Sur l'exemple.** Pour 0-2-3-4, c'est non. La **partie M des valeurs duales** donne la raison (lemme de Farkas) :
un mélange d'autres chemins, meilleur que 0-2-3-4 sur les trois critères à la fois. Par exemple, 13/42 de 0-2-4
et 29/42 de 0-1-2-3-4 donnent environ (10,2 ; 5,8 ; 7,9) contre (10 ; 6 ; 8).

### 3.6 Séparation et évaluation, et simplexe dual

**Idée.** On résout le problème sans « 0 ou 1 » (la relaxation), ce qui donne une borne. Si la solution est
fractionnaire, on sépare en deux sous-problèmes. Une branche dont la borne est moins bonne que la meilleure
solution connue est **élaguée**. Chaque sous-problème repart du tableau de son parent par le **simplexe dual** :
une contrainte ajoutée rend la solution inadmissible, mais les coûts réduits restent bons.

**Sur l'exemple** (« max P avec D ≤ 6 ») :
- la relaxation vaut 10,6, en mélangeant 3/5 de 0-1-2-3-4 et 2/5 de 0-1-2-4 ;
- on sépare sur l'arc 2→3 ;
- la branche « arc emprunté » donne 10, une solution entière : 0-2-3-4 ;
- la branche « arc interdit » donne 8,5 < 10 : elle est élaguée.

**Le point clé.** 0-2-3-4 est **non supporté** : aucune somme pondérée ne le trouvera jamais, mais les contraintes
d'intégrité le trouvent. C'est le mécanisme derrière H2d : le décideur à budgets choisit des chemins que le test
« somme pondérée » rejette.

**Question piège.** *« Pourquoi ne pas toujours utiliser la somme pondérée, plus simple ? »* — Parce qu'elle ne
voit que les chemins supportés. Sur l'exemple, elle manque 0-2-3-4 ; dans E2, 75 % des chemins efficaces sont non
supportés.
