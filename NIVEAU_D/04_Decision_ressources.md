# D3 · Faut-il intégrer l’eau et les vivres au choix du trajet civil ?

**Décision — maintenir les problèmes séparés.** Les 172 haltes intermédiaires distinctes des 87 parcours publiés présentent toutes une disponibilité inconnue pour l’eau et les vivres. Une contrainte de ravitaillement ajouterait une hypothèse déterminante sans observations suffisantes pour la vérifier. Le [témoin C1](../NIVEAU_C/02_Temoin_externe.md) reste non concluant et porte sur une distance, sans renseigner ces stocks.

## Que mesure le contrôle ?

[Le script de rapprochement](haltes.py) reconstruit les positions intermédiaires dans l’ordre des arcs de chaque témoin, sans compter la première origine ni la dernière destination. Une position est une arrivée suivie d’une autre étape. Un même lieu peut être compté plusieurs fois, sur un même trajet ou sur plusieurs options. Les 1 712 passages d’étapes donnent donc 1 625 positions intermédiaires après retrait des 87 arrivées finales. Une étape pouvant durer plusieurs jours, ces positions ne recensent pas les éventuels arrêts nocturnes intermédiaires.

| Réseau gelé | Lieux | Eau et vivres inconnus | Les deux supposés disponibles | Eau seule selon le modèle | Lieux intermédiaires distincts des choix | Passages intermédiaires |
|---|---:|---:|---:|---:|---:|---:|
| S1 | 1 555 | 1 527 | 18 | 10 | 156 | 1 416 |
| S2 | 78 | 73 | 5 | 0 | 0 | 0 |
| S3 | 720 | 708 | 5 | 7 | 1 | 4 |
| X1 | 39 | 37 | 2 | 0 | 15 | 205 |
| Total des appartenances | 2 392 | 2 345 | 30 | 17 | 172 | 1 625 |

Les emprises se chevauchent. Les 2 392 appartenances correspondent à **1 680 identifiants distincts**. Les 172 lieux intermédiaires sont tous codés H-E2, habitat ou station. Le [journal par lieu](haltes.csv) donne le codage et le nombre de passages. La ligne vide de S2 pour les haltes traversées résulte de son menu gelé sans solution. L’expérience C2 n’a pas été substituée à cette base.

[Les conventions du générateur](../src/geonet/reseau.py) attribuent les deux ressources aux villes ou extrémités par H-E1 et l’eau seule aux points d’eau par H-E3. La présence d’un point d’eau ne quantifie ni le débit accessible, ni la potabilité, ni la permanence saisonnière. Les contacts fluviaux H-E4 sont désactivés dans les quatre archives. Un gué donne lieu à un coût de traversée, sans garantie de ravitaillement.

## Vérification des éléments susceptibles de lever l’incertitude

| Données locales | Constat | Limite pour le modèle conjoint |
|---|---|---|
| [Approvisionnement](../Data/metadata/supply_observations.csv) | 19 observations rattachées à des épisodes ou des transitions. Six durées, une distance et douze mentions sans unité | Aucun inventaire de volumes ou de masses disponibles par halte civile et par date |
| [Paramètres](../Data/metadata/logistics_parameters.csv) | 22 lignes sur les rations, mesures, besoins ou la vitesse | Des besoins de consommation ne déterminent pas l’offre locale |
| [Observations géographiques](../Data/processed/geo/observations_antiques.csv) | 12 observations de métrologie, distance, temps, itinéraire ou relais | Les relais ne sont pas assortis d’une quantité de ressources exploitable |
| [Lieux des cas antérieurs](../Data/processed/case_nodes.csv) | 15 lignes et 14 identifiants Pleiades distincts renseignés. Deux identifiants communs aux réseaux, 912936 et 922695 | Aucun recoupement par identifiant avec les 172 haltes intermédiaires |
| [Hydrographie des lieux](../Data/processed/case_hydrography_nodes.csv) et [des étapes](../Data/processed/case_hydrography_legs.csv) | 15 lieux et 14 étapes. Distances aux points d’eau et traversées | Une distance ou une intersection ne mesure pas une capacité de recharge |

Le [relevé structuré](ressources.json) donne les colonnes et empreintes des six tables contrôlées. Le rapprochement utilise les identifiants exacts. Il ne permet pas d’exclure une correspondance toponymique non codée. Le constat porte sur les données locales étudiées.

## Conséquence scientifique

Une hypothèse donnant accès à un ravitaillement complet à chaque halte H-E2 et une hypothèse interdisant le ravitaillement aux mêmes endroits sont toutes deux compatibles avec le codage inconnu. Elles autorisent des trajectoires de stocks différentes. Les distances, la neige et l’exposition enregistrées ne permettent pas de trancher entre elles. En particulier, un résultat d’infaisabilité sous hypothèse prudente ne démontrerait pas une pénurie historique.

Pour réexaminer le couplage, il faudrait documenter les haltes et les arrêts internes aux étapes longues, la date d’accès, des quantités ou bornes justifiées d’eau et de vivres, la charge et la consommation de la caravane civile, ainsi que la consommation pendant les attentes. Il faudrait ensuite réserver des observations indépendantes permettant de vérifier les décisions. Aucun arc, stock, bilan logistique ou scénario de référence n’a été modifié.
