# C2 · Génération par composante terrestre

**Le choix du voisinage explique une partie de la coupure de S2.** À masque, lieux et seuils constants, le générateur expérimental relie les extrémités de S2. Les autres scénarios conservent leur accessibilité origine–destination. L’infaisabilité publiée pour S2 reste exacte sur le graphe gelé.

## Comparaison contrôlée

Le [générateur expérimental](generateur_v2.py) étiquette à huit voisins les mailles terrestres de chaque emprise archivée. Le même rapprochement côtier de trois mailles par axe est appliqué. Zéro désigne l’absence de terre dans le voisinage. Sur chaque composante occupée, le générateur rassemble les arêtes de Delaunay jusqu’à 200 km, les quatre plus proches voisins et l’arbre couvrant. Le plafond de 200 km concerne seulement la triangulation. Les groupes trop petits ou alignés conservent les voisins et l’arbre. Aucune origine ou destination n’intervient dans cette sélection.

[Le programme de comparaison](connectivite.py) part des réseaux archivés. Il garde les liaisons documentées, les raccordements, les relations Pleiades et les corridors hypothétiques communs. Les nouvelles paires sans priorité documentaire passent par le même calcul de moindre coût, avec limite de 600 h, profils directionnels, accès aux centres et pénalité de 3 h à l’entrée dans un grand cours d’eau. Tous les ajouts ont le statut hypothétique. Les paires ci-dessous sont non orientées entre deux lieux distincts. Les liens du graphe fin ont deux sens.

| Cas | Lieux | Composantes terrestres occupées | Lieux sans terre | Candidats V1 → V2 | Séparés en V1 | Sans terre en V1, paires | Retraits / ajouts de candidats | Retraits / ajouts d’hypothèses effectivement tracées |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [S1](candidats_S1.csv) | 1 555 | 36 | 2 | 5 400 → 5 188 | 317 | 13 | 336 / 124 | 6 / 123 |
| [S2](candidats_S2.csv) | 78 | 3 | 0 | 255 → 248 | 12 | 0 | 12 / 5 | 0 / 5 |
| [S3](candidats_S3.csv) | 720 | 44 | 1 | 2 520 → 2 251 | 361 | 7 | 374 / 105 | 6 / 104 |
| [X1](candidats_X1.csv) | 39 | 1 | 0 | 122 → 122 | 0 | 0 | 0 / 0 | 0 / 0 |

Les 690 paires entre terres séparées et les 20 sans maille accessible disparaissent du voisinage V2. Aucune des 7 809 paires V2 ne relève de ces deux cas. Les 234 nouvelles paires comprennent deux relations déjà prioritaires, une en S1 et une en S3. Les 232 autres passent le filtre des 600 h. Le [contrôle des rejets communs](rejets_communs.csv) trouve 38 paires aboutissant dans une même maille, donc de longueur nulle entre centres, dont 23 en S1, 1 en S2 et 14 en S3. Le voisinage recalculé écarte aussi douze hypothèses tracées sur une même terre. Les différences de sélection ne dépendent donc pas uniquement des îles.

### Incidence sur le graphe fin

| Graphe | Composantes avant → après | Composantes sans lieu après | Sommets isolés après | Dont lieux isolés | Lieux accessibles depuis l’origine avant → après | Destination |
|---|---:|---:|---:|---:|---:|---|
| [S1](reseau_S1.json) | 364 → 364 | 326 | 313 | 19 | 1 322 → 1 322 | Accessible |
| [S2](reseau_S2.json) | 4 → 3 | 0 | 2 | 2 | 55 → 76 | Devient accessible |
| [S3](reseau_S3.json) | 71 → 71 | 26 | 39 | 21 | 486 → 486 | Accessible |
| [X1](reseau_X1.json) | 1 → 1 | 0 | 0 | 0 | 39 → 39 | Accessible |

[Un second calcul](diagnostic.py) reconstitue les deux graphes à partir des décisions par paire et des liaisons inchangées. Il vérifie la symétrie avec les multiplicités et les classes, puis compare les tailles des composantes. Les [effectifs par type](diagnostic_graphes.json) distinguent les fragments de numérisation dépourvus de lieu et les lieux isolés. Une composante du masque peut contenir plusieurs fragments de réseau. Les deux lieux isolés de S2 demeurent isolés. Une meilleure accessibilité de la destination ne vaut donc pas connexité globale.

### Cas particulier de S1

Deux lieux coïncident en longitude 34,6041416498 et latitude 36,801262222. Le voisinage historique fournit une auto-paire supplémentaire sans trajet exploitable. Le décompte comparatif l’exclut. Dans un [premier essai conservé](essai_initial/reseau_S1.json), la présence du doublon supprimait toute triangulation du groupe et ramenait son total régional à 3 980 candidats. Cette implémentation ne respectait pas le protocole pour une composante non alignée. Le calcul retenu laisse la triangulation traiter les coordonnées coïncidentes, supprime les auto-paires et réserve le repli aux groupes non triangulables. Le [journal du premier essai](essai_initial/candidats_S1.csv) est exclu des totaux.

## S2, du graphe fin au calendrier

Les tailles 93, 55, 1, 1 deviennent 148, 1, 1. L’essai de chaque paire seule, son retrait individuel et la suppression conjointe des deux franchissements isolent le mécanisme. Deux des cinq hypothèses suffisent chacune à relier les deux grandes composantes. Retirer l’une laisse le passage par l’autre. Retirer les deux ferme le passage. Les trois autres ne suffisent pas, même ensemble.

| Passage hypothétique dans le sens testé | Longueur | Heures aller / retour après facteurs du modèle | Admissibilité entre deux haltes |
|---|---:|---:|---|
| Apologos – al-Hinna, 912807–932430 | 443,11 km | 146,71 / 146,56 | Dépasse le plafond dans les deux sens |
| Tell Tendy – Tepe Suruvan, 912963–922734 | 228,46 km | 76,99 / 75,02 | Passe le plafond dans les deux sens |

Avec 7 h par jour et 20 jours au plus entre lieux adjacents, le plafond vaut 140 h avant arrondi. Les heures de profil sont divisées par 0,75 et 0,8 avant ajout des heures de gué. L’autre règle de construction des étapes se limite à 3 jours. Le seul passage utilisable dans les solutions est donc le second, identifié par g00489 dans cette variante. Son sens aller est modélisé en 11 jours. L’arrondi des durées et les hypothèses sur les ressources restent ceux du modèle de base.

L’horizon demeure de 90 jours. Les 632 étapes ont des fractions climatiques exploitables. La programmation dynamique et le calcul d’arrivée au plus tôt concordent. Les 19 solutions non dominées ont été rejouées. Le [fichier S2](reseau_S2.json) contient les ajouts, les horaires, les arcs des fronts, les retraits individuels et les identifiants des lieux.

| Mois initial | Points du front | Arrivée minimale en jours | Exposition à cette arrivée en jours | Dernier couple du front, en jours |
|---|---:|---:|---:|---|
| Janvier | 1 | 29 | 0 | (29, 0) |
| Avril | 1 | 29 | 29 | (29, 29) |
| Juillet | 1 | 29 | 29 | (29, 29) |
| Octobre | 16 | 29 | 29 | (84, 0) |

Le premier trajet utilise six étapes sans attente, avec départs aux jours 0, 1, 6, 11, 22 et 27. Tous les points empruntent le même franchissement hypothétique. Le changement est une **sensibilité à la génération des candidats**. La présence d’une route antique, l’eau, les haltes et la faisabilité matérielle de onze jours sur cette liaison demeurent à établir. Le générateur reste expérimental et aucun résultat gelé n’a été remplacé.
