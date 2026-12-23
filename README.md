# Alexandre le Grand a-t-il choisi le bon trajet ?

**Aide à la navigation terrestre par la recherche opérationnelle**

Fedi Jouili · 2e année, groupe A · ESSAI, Université de Carthage

[Les choix d’Alexandre](http://127.0.0.1:8501/alexandre) · [Transport de l’armée](http://127.0.0.1:8501/cartographie) · [Bilan final](CONSOLIDATION/BILAN_FINAL.md) · [46 constats de l’audit](CONSOLIDATION/REGISTRE.csv) · [Reproduire les contrôles](documentation/REPRODUCTIBILITE.md)

Le projet couple un graphe de connaissances Neo4j et des modèles de recherche opérationnelle pour la navigation terrestre de l’armée d’Alexandre. Pour quatre tronçons documentés de la campagne, il calcule le trajet le plus rapide selon le relief, les fleuves, la neige et les mois secs. Il le compare à la durée rapportée par les sources et planifie la marche selon le mois et la charge de l’armée. Aucune solution calculée ne constitue une trajectoire attestée, et chaque verdict vaut sous les hypothèses déclarées du modèle (analyse **exploratoire**).

Le solveur géographique a d’abord été validé sur des trajets civils fictifs, selon un protocole gelé. Cette validation est présentée en annexe (voir plus bas) ; ce n’est pas un résultat sur Alexandre.

## Lancer la démonstration locale

Une fois le fichier local d’environnement configuré et le volume initialisé, lancer les services depuis la racine de la copie de recherche.

```powershell
docker compose up -d
docker compose ps
```

Hors Docker, démarrer depuis la racine avec `streamlit run app_ro.py`. Ce point d’entrée évite la détection automatique de pages concurrente avec le routage de l’application.

Ouvrir [le tableau de bord](http://127.0.0.1:8501/alexandre), page **Les choix d’Alexandre** : solutions lues dans Neo4j, verdict et simulateur « Et si ? ». La page [Cartographie](http://127.0.0.1:8501/cartographie), onglet **Transport de l’armée d’Alexandre**, montre une carte par tronçon et planifie la marche jour par jour (mois, charge de l’armée, règle de neige). Le [guide de reproduction](documentation/REPRODUCTIBILITE.md) traite l’installation, la sauvegarde, l’import sur une base vierge et le recalcul.

## Trois usages du graphe

- Le contexte historique est descriptif. Les 25 épisodes du récit restent distincts des solutions civiles. L’optimalité absolue des décisions historiques est non testable avec ces observations ; la comparaison des tronçons mesure seulement un écart à un optimum calculé.
- Dix-neuf réseaux abstraits servent aux expériences contrôlées. M1 traite les parcours sous contraintes, M2 la programmation linéaire et la dualité, M3 les décisions binaires et le grand M. Dans A/B/C, 11 des 72 plans annoncés par A échouent au rejeu. B et C fournissent les mêmes résultats dans les 76 cas. Les 18 limites de temps de la PLNE initiale restent comptées séparément.
- Les scénarios civils partagent les identifiants des lieux. Cypher fournit les étapes dirigées, les fractions sèches et les fermetures. Python calcule les fronts durée–exposition et lit les coordonnées des segments choisis. Les hypothèses sur les liaisons, les franchissements et les ressources restent explicites.

## Les choix d’Alexandre face au modèle (exploratoire)

Chaîne : Neo4j (`GeoScenario`, `VIA`, `GEO_STEP`, `ClimateCell`, `GeoParameters`) → Cypher → solveur exact → Neo4j (`GeoSolution`) → page [Les choix d’Alexandre](http://127.0.0.1:8501/alexandre), avec un simulateur « Et si ? ». Rythme de référence : 30 km/j (ORBIS). Par défaut, la neige ralentit la marche sans fermer les cols.

| Tronçon | Documenté | Optimum (a) | Vitesse au sol | Rythme de base équivalent (route plate) |
|---|---:|---:|---:|---:|
| A1 Pella → Sestos, mars 334 | 20 j | 17 j, 542 km | 27,1 km/j | 26 km/j |
| A2 Babylone → Suse, nov. 331 | 20 j | 16 j, 396 km | 19,8 km/j | 25 km/j |
| A3 Hindou Kouch, avril 329 | 16–17 j | 18 j, 208 km | **13,0 km/j** | 36 km/j |
| A3 Hindou Kouch, juin 327 | 10 j | 9 j, 208 km | 20,8 km/j | 29 km/j |
| A4 Gédrosie, oct. 325 | 60 j | 12 j, 281 km | non comparable | aucun |

- **Rythme de base :** distance couverte en 7 h sur route plate. La pente, les gués et la neige ralentissent la marche réelle.
- **Vitesse au sol :** longueur du tracé optimal divisée par la durée documentée.

**Lecture, sous les hypothèses du modèle :**

- À Pella → Sestos, la route par les étapes d’Arrien est proche de l’optimum (−0,1 % de longueur). L’écart de durée tient au rythme.
- **La fermeture stricte des cols est réfutée.** Elle donne 39 jours en avril (601 km, 13 jours d’attente) et aucun trajet de janvier à mars, alors que les sources rapportent 16 à 17 jours sous la neige.
- **L’ε-contrainte atteint des compromis que la somme pondérée manque.** Sur Babylone → Suse en novembre, seuls 4 des 9 compromis exacts sont supportés.

Détails : [note exploratoire](experiments/NOTE_alexandre_exploratoire.md), [synthèse](results/alexandre/synthese.csv), `src/retro/`, `src/graphs/alexandre.py`, `tools/build_alexandre.py`, `tools/verifier_alexandre.py` (solveur vectorisé identique à la référence dans 144 cas sur 144).

### Étude complémentaire : l'ordre des conquêtes et le prix du détour côtier

Le modèle ne dit pas si Alexandre a choisi les « bonnes » villes : leur valeur n'est pas documentée (condition « non identifiable » de l'étude de testabilité). Il mesure ce que les choix documentés ont coûté en jours de marche, sur les réseaux GEO-S1 et GEO-S2 lus dans Neo4j : plus courts chemins exacts, puis ordres exacts (énumération, Held et Karp).

- **Ordre des villes prises.** L'ordre suivi est à moins de 1 % du meilleur ordre dans chaque phase. Pour l'Asie Mineure : 63,6 jours contre 63,2, alors que le pire ordre en demanderait 97,4. Sur l'ensemble 334–330, l'ordre optimal des dix villes ne ferait gagner qu'un demi-jour sur 270.
- **Détour côtier.** La campagne par Tyr, Gaza et l'Égypte a ajouté ≈ 71 jours de marche (2 751 km contre 750) et 9 mois de sièges documentés à une marche directe d'Issos à Gaugamèles. Alexandre en donne la raison lui-même (Arrien 2.17), et Arrien en rapporte le gain : les flottes phénicienne et chypriote (2.20). Le modèle chiffre le prix, pas la valeur.

Page d'annexe [Ordre des conquêtes et détour côtier](http://127.0.0.1:8501/ordre-conquetes) ; code : `src/retro/conquetes.py`, `src/graphs/conquetes.py`.

## Annexe : validation du solveur sur des trajets civils

Simulations de caravanes civiles, protocole confirmatoire gelé (page d’annexe « Validation du solveur » du tableau de bord). Entre Sardes et Suse en juillet, l’arrivée la plus rapide du modèle est à 98 jours nominaux. Un plafond de 50 jours secs la porte à 153 jours, dont 22 jours d’attente.


| Simulation | Première arrivée en juillet | Exposition | Distance | Part hypothétique | Points du front |
|---|---:|---:|---:|---:|---:|
| S1 Sardes → Suse | 98 j | 98 j | 2 339,5 km | 47,57 % | 42 |
| S2 Suse → Persépolis | Réseau déconnecté | — | — | — | 0 |
| S3 Éphèse → Sardes | 5 j | 5 j | 112,2 km | 21,68 % | 1 |
| X1 Hécatompylos ? → Alexandrie d’Arie, exploratoire | 49 j | 49 j | 1 034,3 km | 100 % | 9 |

La campagne porte sur 256 cas, dont 188 faisables et 68 infaisables. Les quatre cas supplémentaires sans chemin concernent X1 avec un facteur hors route de 0,6. Dijkstra vérifie la première arrivée dans chaque cas. Les 59 confrontations à SCIP portent sur des instances réduites en janvier et juillet. Les 87 points des fronts de base sont retrouvés depuis Neo4j. Les volumes horaires des 149 258 relations civiles ont été contrôlés puis synchronisés sans changer les solutions. Le critère de non-redondance échoue sur S1 et S3. Les enveloppes de distances recoupent les intervalles antiques. Les premières arrivées de juillet prises isolément en sortent. La compatibilité des longueurs ne prouve aucun tracé.

Ces résultats sont détaillés dans [les comparaisons](results/geo/confirmatoire/comparaison.csv), [les décisions](results/geo/confirmatoire/decisions.json), [le protocole](experiments/PROTOCOL_geo.md) et [son addendum préalable](experiments/PROTOCOL_geo_deviations.md).

## État vérifié et organisation

Le [relevé pytest du 23 décembre 2026](results/final/evidence/pytest_final.log) (`python -m pytest tests dashboard/tests`) compte **525 tests, tous réussis**, sans désélection : les contrôles du poster et de son dossier sont inclus (le rapport final, non demandé, a été retiré et archivé). La validation Neo4j avec réimport réussit 18 contrôles sur 18, et la persistance après redémarrage est vérifiée (116 840 nœuds, 398 555 relations). La [couverture de lignes](CONSOLIDATION/preuves/couverture.csv), mesurée le 21 décembre, était de 49,32 %. Les contrôles complémentaires sont détaillés séparément dans le bilan.

| Besoin | Référence |
|---|---|
| Lire l’application et le graphe | [Dashboard](documentation/DASHBOARD_GUIDE.md) · [Neo4j et Docker](documentation/NEO4J_DOCKER_GUIDE.md) |
| Examiner les sources et restrictions | [Licences](Data/metadata/licenses.md) · [Contrôles des données](CONSOLIDATION/preuves/donnees.json) |
| Examiner le calcul | `src/geodata/`, `src/geonet/`, `src/graphs/`, `src/logistics/`, `dashboard/` |
| Distinguer références et révisions | `experiments/` et `results/` conservent les gels. Les [deux révisions V1](NIVEAU_A/indicateurs_revises.csv) restent dans A. Les analyses de B et C ont leurs propres sorties. |
| Retrouver une preuve | [Registre courant](CONSOLIDATION/REGISTRE.csv) · [Catalogue local des archives au niveau D](NIVEAU_D/index_archives.html) |

La copie complète reste destinée à l’usage local. L’archive de code ne suffit pas pour reconstruire la base. La diffusion du dépôt entier sur GitHub reste déconseillée compte tenu des droits par source, des fichiers déjà suivis et des chemins personnels présents dans l’historique. Voir le [contrôle de diffusion](CONSOLIDATION/preuves/diffusion.json).
