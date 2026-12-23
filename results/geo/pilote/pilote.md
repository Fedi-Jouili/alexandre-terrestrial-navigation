# Pilote exploratoire : transport civil de Sardes à Suse (2026-12-18)

Calculs : `tools/run_pilote_geo.py` ; valeurs : `pilote.json`. Pilote **exploratoire**, avant tout protocole gelé.
Scénario civil choisi pour sa documentation (Route royale perse), pas d'après les déplacements d'Alexandre.

## Données et réseau

| Élément | Valeur | Statut |
|---|---|---|
| Lieux Pleiades (habitat, ville, station, point d'eau ; époque classique ou achéménide ; localisation précise) | 794 | attesté |
| Routes du Barrington Atlas (AWMC) | 36 113 tronçons, 442 fragments de numérisation | documenté, période non précisée (souvent romaine) |
| Jonctions de numérisation et raccordements des lieux | 1 300 | hypothèse (≤ 2 km et ≤ 5 km) |
| Connexions Pleiades | 17 | attesté, période non précisée ; tracé modélisé |
| Corridors de moindre coût (Delaunay ≤ 200 km, 4 voisins, arbre couvrant) | 2 512 | hypothèse |
| Points d'eau probables (contact avec un grand fleuve) | 75 | hypothèse H-E4, statut inconnu |
| Relief | GMTED2010, 30″ agrégé à 1′ | observé moderne (crêtes lissées) |
| Climat | grille NASA POWER 2° (104 points) | observé moderne |

## Résultats

| Contrôle | Résultat |
|---|---|
| Plus court chemin en temps (Dijkstra, temps continu) | 2 363 km, 103,3 jours, 43 % sur routes documentées |
| Plus court chemin en distance | 2 331 km, 107,8 jours, 15 % documentés : les deux critères diffèrent |
| Étiquetage sans contrainte = Dijkstra en jours entiers | 101 = 101 (accord exact) ; écart d'arrondi : 2,3 jours (2 %) |
| M1, hypothèse favorable (habitats et points d'eau ravitaillent) | 102 jours en avril, juillet, octobre ; 106 jours en janvier (autre trajet) |
| Front (arrivée, jours sans eau), juillet, favorable | 19 points, de (102 ; 45) à (123 ; 14) |
| M1, hypothèse prudente (seules 11 villes ravitaillent) | infaisable en tout mois, même avec 30 jours de vivres |
| Réseau documenté seul | ne relie pas Sardes à Suse (aucune route numérisée à l'est de 45° E) |
| Sensibilité de la longueur (κ, H, φ, autonomies, col) | 2 504 à 2 599 km (± 2 %) |
| Sensibilité de la durée | 88 à 133 jours (κ et H surtout) |
| Validation, Hérodote V, 52-54 (non utilisé pour fixer un paramètre) | 450 parasanges = 2 120 à 2 590 km : compatible ; 90 jours : dans l'intervalle de sensibilité |

## Conclusions du pilote

- **Réseau et solveurs** : utilisables. Connexité garantie, accord exact des méthodes, critères temps et distance
  distincts, longueur robuste.
- **Critère « jours sans eau » : non pertinent en l'état.** Sur ce réseau, il mesure surtout la densité de l'inventaire
  Pleiades : de longues étapes de 7 à 10 jours n'ont aucun lieu attesté à l'époque classique. 45 « jours sans point d'eau
  attesté » ne signifient pas 45 jours sans eau.
- **Hypothèse prudente : trop extrême pour être informative.** Elle est infaisable pour toute valeur des paramètres.
- **Durée** : très sensible aux paramètres de marche. Elle ne peut être présentée qu'avec son intervalle.
- **Rien ne permet de conclure sur la route réellement suivie par les relais perses**, ni sur les déplacements d'Alexandre.
