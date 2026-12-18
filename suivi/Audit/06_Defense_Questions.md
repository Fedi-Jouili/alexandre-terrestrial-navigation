# 06 — Questions de soutenance et réponses possibles

> Réponses fondées **uniquement** sur le travail réellement effectué et vérifié pendant l'audit. Quand aucune
> réponse satisfaisante n'est possible aujourd'hui, la question est marquée **⚠ faiblesse** et renvoie au registre
> (`03_Issues_Register.md`).

## A. Pertinence et originalité

**A1. « Votre titre demande si Alexandre était un conquérant optimal. Quelle est votre réponse ? »**
Réponse possible : « Les données ne permettent ni de l'affirmer ni de l'infirmer. Sur les trois critères, seule la
distance est partiellement mesurable (bornes à vol d'oiseau) ; la valeur et la difficulté des villes ne sont pas
documentées de façon homogène — deux durées de siège chiffrées seulement, aucune donnée monétaire intégrée. Notre
contribution est de montrer pourquoi, et ce qu'il faudrait pour pouvoir répondre. »
⚠ **faiblesse** (P0-01) : le jury répondra que le titre promet un test. Tant que le titre et la problématique ne sont
pas reformulés, cette réponse ressemble à un aveu d'échec plutôt qu'à un résultat.

**A2. « Qu'apporte votre projet de plus qu'une démonstration informatique sur des graphes aléatoires ? »**
Réponse possible : « Trois choses vérifiables : une chaîne de données historiques traçables jusqu'au passage cité,
avec vérification automatique des citations (25/25, 8/8) ; un modèle formel validé contre l'énumération exhaustive ;
et une démonstration que les conclusions d'optimalité sont fragiles — sensibles aux paramètres et aux pondérations,
et faiblement discriminantes puisqu'une grande part des chemins est Pareto-optimale. »
⚠ partielle : le troisième point repose sur des instances synthétiques et sur une hypothèse d'incertitude non
étayée (P1-04). L'argument de la largeur des fronts (P2-05) est solide mais absent du rapport.

**A3. « Pourquoi ne pas avoir calculé l'itinéraire optimal entre les vraies villes ? »**
Réponse : « Il faudrait des valeurs P_i et D_i pour chaque ville : elles n'existent pas dans les sources de façon
homogène, et les inventer produirait une précision illusoire. C'était aussi une règle du projet : pas de paramètre
attribué à une ville réelle, et pas d'itinéraire alternatif. »

## B. Données

**B1. « D'où viennent vos 9 040 lieux ? Comment garantissez-vous qu'ils existaient en 334 ? »**
Réponse : « Du gazetteer Pleiades (42 545 lieux), filtré par emprise (15–80°E, 20–48°N) et par chevauchement de
l'intervalle de dates avec 334–323 ; 908 lieux à datation inconnue sont gardés mais marqués. »
⚠ **faiblesse** (P2-07) : le chevauchement d'intervalle garde 880 lieux sans attestation classique ni hellénistique.
Il faut l'admettre et préciser que cela ne touche que l'ensemble de contexte, pas les 24 lieux d'épisodes.

**B2. « Comment savez-vous que vos 25 épisodes sont bien cités ? »**
Réponse : « Le registre est saisi à la main mais vérifié par le code : la traduction d'Arrien est découpée en
205 chapitres et le toponyme de chaque épisode est recherché dans les chapitres cités (25/25). Cette vérification
a corrigé une erreur réelle : les sept mois du siège de Tyr ne sont pas chez Arrien mais chez Plutarque (24) et
Diodore (XVII.46). » (vérifié pendant l'audit par une recherche textuelle indépendante.)

**B3. « Vos distances à la côte sont-elles valables pour l'Antiquité ? »**
Réponse : « Non : elles reposent sur Natural Earth, donc sur des côtes modernes. Milet, port en 334, est aujourd'hui
à 7,1 km de la mer ; Tyr était une île. Nous les classons comme indicateurs indirects de géographie **moderne** et
ne les utilisons dans aucune conclusion. »

**B4. « La base des ports antiques est-elle contemporaine d'Alexandre ? »**
Réponse : « Non, elle couvre toute l'Antiquité et surtout l'époque romaine ; chaque valeur porte cette mention.
Elle n'est utilisée que comme indicateur indirect. »

**B5. « Pourquoi la Gédrosie est-elle un point sur votre carte ? »**
⚠ **faiblesse** (P2-08) : six épisodes sur 24 sont rattachés à un fleuve, un peuple, une région ou un col ; leur
« point » est un point représentatif Pleiades. À reconnaître, et à signaler sur la carte.

## C. Modèle mathématique

**C1. « Définissez exactement votre problème. »**
Réponse : « Graphe orienté G=(V,A), départ s, arrivée t ; x_ij ∈ {0,1}, y_i ∈ {0,1}, u_i ∈ [1,n]. Trois objectifs :
max Σ P_i y_i, min Σ D_i y_i, min Σ C_ij x_ij. Contraintes : un arc sort de s et aucun n'y entre, un arc entre en t
et aucun n'en sort, conservation du flot avec Σ_entrant = Σ_sortant = y_i, et MTZ
u_i − u_j + 1 ≤ (n−1)(1 − x_ij) pour j ≠ s. C'est un chemin élémentaire s–t tri-objectif. »

**C2. « Votre MTZ est-elle correcte ? Ne coupe-t-elle pas des chemins admissibles ? »**
Réponse (vérifiée pendant l'audit) : « Pour un arc emprunté, u_j ≥ u_i + 1, ce qui interdit tout cycle ne passant
pas par s — or s n'a pas d'arc entrant. Pour un arc non emprunté, la contrainte impose u_i − u_j ≤ n − 2 : on peut
toujours la satisfaire en numérotant les sommets du chemin 1, 2, …, k et en donnant u = 2 aux sommets non visités.
Aucun chemin élémentaire n'est donc exclu. Empiriquement : sans MTZ, 18 instances sur 30 contiennent un sous-tour. »

**C3. « Pourquoi est-ce NP-difficile ? »**
Réponse : « Avec D ≡ 0 et une contrainte C ≤ B, c'est exactement l'Orienteering Problem (Golden et al., 1987). Sur
un graphe complet à coûts nuls, max P sous D ≤ ε est un sac à dos 0-1. Et imposer de visiter tous les sommets donne
un chemin hamiltonien. »

**C4. « Quel problème classique résolvez-vous réellement dans le benchmark ? »**
Réponse : « Deux problèmes scalarisés : (1) une somme pondérée P/ΣP − D/ΣD − C/(n·C̄), une variante « chemin » du
problème de tournée rentable de la famille des tournées avec profits (Feillet et al., 2005) ; (2) l'Orienteering
avec budget C ≤ 2 × plus court chemin. »
⚠ **faiblesse** (P1-02) : le jury peut demander pourquoi l'optimum du premier est le plus court chemin dans 49 %
des cas. Réponse honnête : la normalisation choisie rend le gain moyen d'une visite proche de zéro ; ce scénario
est donc en partie trivial et doit être présenté séparément.

**C5. « Votre modèle pourrait-il représenter la campagne réelle si vous aviez les données ? »**
⚠ **faiblesse** (P1-06) : non, pas tel quel. La séquence documentée repasse par Babylone (331 et 323), donc ce n'est
pas un chemin élémentaire ; Alexandre n'avait pas de destination fixée ; ses décisions étaient séquentielles, sous
incertitude et sous contraintes logistiques et saisonnières (Engels, 1978). Il faut le dire et l'écrire.

**C6. « À quoi sert le terme 1e-4 dans votre fonction objectif ? »**
Réponse : « C'est un départage : parmi des solutions de même score principal, il favorise celle qui est meilleure
sur les trois critères, ce qui évite de renvoyer une solution faiblement dominée. Nous avons vérifié qu'il ne biaise
pas le benchmark : aucune heuristique ne dépasse jamais le score de la PLNE (960 exécutions). » (À ajouter au rapport,
P3-06.)

## D. Algorithmes

**D1. « Comment savez-vous que votre PLNE donne l'optimum ? »**
Réponse : « Statut optimal prouvé par HiGHS pour 240/240 résolutions avec un écart relatif de 1e-9 ; égalité avec
l'énumération exhaustive sur 20 instances (notebook 06) et dans les tests ; front exact recalculé indépendamment
pendant l'audit (15/15 identiques). »

**D2. « Pourquoi des heuristiques, si la PLNE résout n = 60 en moins de 10 s ? »**
⚠ **faiblesse** (P2-01) : à ces tailles, la PLNE est plus rapide que le recuit (médiane 0,08 s contre 0,40 s) et
optimale. Réponse honnête : « Elles servent de point de comparaison pédagogique ; pour qu'elles aient un intérêt
pratique, il faudrait des instances où la PLNE atteint sa limite de temps, que nous n'avons pas testées. »

**D3. « Votre recuit simulé est aléatoire : combien de fois l'avez-vous lancé ? »**
⚠ **faiblesse** (P2-02) : une seule fois par instance. Le 48,8 % est un tirage unique. À corriger avant la
soutenance (10 graines ou plus).

**D4. « Pourquoi vos heuristiques échouent-elles autant sur l'Orienteering ? »**
Réponse : « Leur voisinage n'insère, ne retire ou n'échange un sommet qu'à position fixe, et seulement si les deux
arcs nécessaires existent ; dans un graphe creux, beaucoup de chemins sont inaccessibles par ces mouvements. Il n'y
a pas de réordonnancement (2-opt). À n = 60, aucune n'atteint l'optimum de l'Orienteering. »

## E. Multicritère

**E1. « La somme pondérée trouve 17 % du front, l'ε-contrainte 40 %. Est-ce la théorie ? »**
Réponse (vérifiée) : « En partie. La somme pondérée ne trouve jamais de point non supporté — c'est la théorie. Mais
les points supportés ne forment que 21,8 % des fronts, et notre grille de 55 poids n'en trouve que 61,8 % : le reste
de l'écart vient de la grossièreté de la grille. L'ε-contrainte trouve des points non supportés (54 % des siens). »

**E2. « Votre grille ε est construite à partir du front exact : n'est-ce pas tricher ? »**
⚠ **faiblesse** (P2-03) : oui, c'est une grille oracle. En pratique, on utiliserait la table des gains (points
idéal et nadir), qui donne ici les mêmes bornes extrêmes, mais il faut le dire.

**E3. « Qu'est-ce que l'hypervolume, et dépend-il du point de référence ? »**
Réponse : « Le volume de l'espace des objectifs dominé par l'ensemble de points, borné par une référence (nadir +
10 % de l'étendue). Il en dépend ; nous rapportons donc un ratio à l'hypervolume exact, avec la même référence pour
toutes les méthodes. Le calcul exact a été contrôlé pendant l'audit par Monte Carlo (écart 0,03 %). »

**E4. « Un itinéraire historique serait-il « optimal » s'il était sur le front de Pareto ? »**
Réponse (argument fort, à ajouter au rapport, P2-05) : « Ce serait un critère faible : sur nos instances, 40 % des
chemins sont Pareto-optimaux à n = 9, 13 % à n = 11. On ne pourrait conclure qu'à la **non**-optimalité, en
exhibant un itinéraire meilleur sur les trois critères à la fois — ce qui exige des valeurs fiables. »

## F. Neo4j

**F1. « Neo4j sert-il réellement à quelque chose, ou est-il là parce qu'il était demandé ? »**
Réponse honnête : « C'est un registre de provenance interrogeable : pour chaque observation, on remonte à l'auteur,
à l'œuvre et au passage, et les divergences entre sources sont visibles (Tyr : Plutarque et Diodore, pas Arrien).
Nous n'y exécutons aucun algorithme de graphe, et l'optimisation ne l'utilise pas. »
⚠ **faiblesse** (P2-16) : toutes nos requêtes se feraient aussi simplement avec pandas.

**F2. « Vous affirmez zéro relation sans provenance. Vraiment ? »**
⚠ **faiblesse** (P1-07) : 23 relations portent `source_id = 'inconnue'` ; notre contrôle ne testait que l'absence de
valeur. À corriger avant la soutenance.

**F3. « Une connexion Pleiades entre deux lieux est-elle une route antique ? »**
Réponse : « Non. Les 3 160 relations `GEOGRAPHIC_CONNECTION` portent `validity = 'période non précisée par Pleiades
(peut être romaine)'` et `uncertainty = 'non datée'`. Les réseaux routiers romains (ORBIS, Itiner-e, DARMC) ne sont
pas utilisés comme données. »

## G. Résultats et histoire

**G1. « Vos 12 828 km, c'est la marche d'Alexandre ? »**
Réponse : « Non : c'est une somme de distances à vol d'oiseau entre épisodes consécutifs localisés, une borne
inférieure grossière ; elle contient des points représentatifs de régions et de fleuves, et saute la Sogdiane. »

**G2. « Vous écrivez que l'incertitude historique est « réaliste » à ±20 %. Sur quelle base ? »**
⚠ **faiblesse** (P1-04) : aucune. Réponse acceptable seulement après correction : « C'est une hypothèse de travail ;
notre résultat est conditionnel : *si* les paramètres n'étaient connus qu'à ±20 %, la même solution ne resterait
optimale que dans 75,3 % des cas. »

**G3. « Les années 334, 333… sont-elles des faits ? »**
Réponse : « Ce sont des conversions modernes, marquées « années conventionnelles ». Arrien date par archontes et
mois attiques ; ces datations d'origine sont conservées comme observations (Hécatombéon pour Tyr, Pyanepsion pour
Gaugamèles, Maimaktérion pour Issos). »

## H. Reproductibilité

**H1. « Je veux tout relancer sur ma machine. Que dois-je faire ? »**
⚠ **faiblesse** (P1-01) : aujourd'hui, `pip install -r requirements.txt` n'installe ni PuLP, ni HiGHS, ni NetworkX,
ni le pilote Neo4j : les tests échoueraient (déduit de l'inventaire, V04). Après correction : README, `pytest`, pipeline, benchmark, notebooks ; Neo4j
via Docker avec mot de passe dans `.env`.

**H2. « Vos résultats sont-ils déterministes ? »**
Réponse : « Oui, hors temps de calcul : graines fixées pour les instances, le recuit et la sensibilité. Le
pipeline, le benchmark complet (960 exécutions, 1 397 points de fronts) et les notebooks 05–09 ont été relancés
dans une copie propre : toutes les sorties sont identiques à l'original ; voir le journal de reproduction
(`02_Complete_Scientific_Audit.md`, §14, V32–V34). »
⚠ À éviter : montrer les fichiers `results/*_quick.*`, périmés (P3-02).
