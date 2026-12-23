# B6 · Unités indépendantes, sensibilité et répétitions

Les [calculs](stabilite.py) portent sur les résultats existants. Les estimations sont descriptives et conditionnelles aux données retenues. Les [résultats numériques complets](stabilite.json) permettent de distinguer choix de population, répétitions d’un algorithme et information documentaire manquante.

## ABC · Le taux dépend des réseaux retenus

Sur 19 réseaux et 76 couples réseau–mois, A annonce 72 plans. Onze échouent au rejeu, soit 15,28 %. Le réseau NET-RESSOURCES ne contribue à aucune annonce. Huit réseaux présentent au moins un échec. B et C donnent le même résultat dans les 76 cas.

| Population | Réseaux avec annonces | Échecs / annonces | Taux | Plage après retrait d’un réseau |
|---|---:|---:|---:|---:|
| Ensemble | 18 sur 19 | 11 / 72 | 15,28 % | 10,29 à 16,18 % |
| Générés | 12 sur 12 | 6 / 48 | 12,50 % | 11,36 à 13,64 % |
| Pédagogiques | 6 sur 7 | 5 / 24 | 20,83 % | 5,00 à 25,00 % |

Le [détail par réseau](ABC_par_reseau.csv) montre que NET-INCOMPATIBLE fournit quatre échecs pour une fermeture permanente. Hors ce réseau, sept échecs subsistent sur 68 annonces. Ils concernent tous janvier, soit 7 sur 17, contre 0 sur 51 aux trois autres départs. Le rééchantillonnage par réseau généré, en gardant ensemble les quatre mois, donne un intervalle percentile descriptif à 95 % de 6,25 à 18,75 % pour les douze réseaux générés. Les exemples pédagogiques sont des cas choisis. Aucun de ces pourcentages ne mesure une fréquence de trajets antiques.

## E1 et E2 · Stabilité par graine

Pour E1, la mesure [par graine et problème](succes_par_graine.csv) moyenne d’abord les répétitions de chaque méthode. Les deux problèmes d’une même graine sont ensuite pondérés également. Sur les 720 graines du bloc principal, le bootstrap apparié utilise 10 000 réplications et la graine 20261220. Les bornes percentiles à 95 % sont marginales. Aucune correction de multiplicité n’est revendiquée pour ces intervalles descriptifs.

| Écart de succès | Différence en points de pourcentage | Intervalle à 95 % |
|---|---:|---:|
| Glouton − recherche locale | −5,56 | −6,94 à −4,24 |
| Glouton − recuit | −17,65 | −19,91 à −15,45 |
| Recherche locale − recuit | −12,10 | −14,03 à −10,24 |

L’ordre recuit, recherche locale puis glouton se conserve pour OP-C et OP-CD pris séparément. Le taux du recuit décrit la moyenne des répétitions. Il ne mesure pas la probabilité de réussir au moins une fois en dix essais.

Pour E2, une ligne correspond à une graine. Les modèles binomiaux à lien logit utilisent le score I0_PE_aR1 et des erreurs robustes HC0. Le tableau donne le coefficient du logarithme naturel du nombre de chemins et son intervalle à 95 %. Les groupes de décisions dérivés ne sont pas ajoutés aux observations.

| Population | Sans ajustement | Avec ρ | Avec ρ et logarithme de la taille |
|---|---|---|---|
| Principale, 990 graines | −0,908 [−0,937 à −0,879] | −0,913 [−0,942 à −0,884] | −1,032 [−1,065 à −0,999] |
| En couches, 360 graines | −0,657 [−0,728 à −0,586] | −0,677 [−0,737 à −0,617] | Taille constante |

L’association négative reste observée dans ces spécifications. Le changement d’amplitude et la corrélation des dimensions du graphe limitent l’interprétation causale.

## Sensibilité des rangs documentaires

Les six variantes reproduisent les rangs moyens archivés à leur précision d’arrondi. Le [contrôle de transitivité](dominance.csv) ne trouve aucun triplet en défaut sur ces petits ensembles. Les relations n’ont qu’une ou deux paires par variante. La transitivité générale d’une règle dont les critères communs changent selon la paire reste indémontrée. En exigeant les cinq critères ou tous les critères de la variante, avec les inconnues sur l’intervalle entier, certaines paires disparaissent.

Les [88 perturbations](bornes_rangs.csv) utilisent les mêmes 20 000 tirages et la même graine que le calcul SMAA local. Les critères totalement inconnus sont fixés simultanément à 0, 0,5 ou 1 puis, un à un, aux extrémités. Ces valeurs sont des hypothèses de sensibilité sur l’échelle normalisée. Elles ne complètent aucune observation source.

**Le premier rang moyen change dans 9 essais sur 88.** Dans l’enveloppe principale, fixer toutes les valeurs inconnues à zéro fait passer le premier rang de E08 à E07. Le τ de Kendall vaut 0,444 et le déplacement maximal de rang moyen atteint 1,591 pour E02. La valeur centrale conserve l’ordre de cette variante. Sous la tradition vulgate, la borne basse de R2 ou de R3 pour E08 suffit individuellement à faire passer E07 en tête. Ces tests ciblent des valeurs extrêmes et ne constituent pas une probabilité de changement. Le verdict de classement unique est donc à éviter.

## D04 et D05 · Clés et portée des sources

Les 4 468 occurrences Pleiades sont reconstituées dans l’ordre de la liste connects_with. Le [fichier d’occurrences](occurrences.csv) distingue la source, le lieu d’origine et la position dans sa liste. Pour un fait orienté, on utilise la source, le type de relation et la paire origine–destination. Les 4 449 paires distinctes comprennent 19 paires répétées et quatre boucles. Parmi elles, 3 160 ont deux extrémités du socle. La multiplicité brute ne mesure pas le nombre d’attestations indépendantes. Les 23 successions narratives forment une autre relation et sont exclues de ce rapprochement.

Les [quatre fiches](traductions.csv) GA20, GA21, GA30 et GA31 gardent une traduction locale dont l’empreinte a été vérifiée. La version originale correspondante reste absente du jeu local. Aucune validation du texte original ni autorisation de diffusion supplémentaire n’est présumée.
