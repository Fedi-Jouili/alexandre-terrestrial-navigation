# Protocole confirmatoire — Extension géographique : déplacements civils dans l'espace d'Alexandre

Version 1.0 — rédigé le 2026-12-19, **gelé avant toute exécution des scénarios confirmatoires** (empreintes SHA-256 :
`experiments/PROTOCOL_geo_SHA256.txt`). Toute modification ultérieure est consignée dans
`experiments/PROTOCOL_geo_deviations.md`, sans réécrire ce fichier ni ses empreintes. Les protocoles antérieurs
(DM2 v1.0, v3, couplage A/B/C) et leurs empreintes ne sont pas modifiés.

Auteur : Fedi Jouili — 2e année, groupe A — ESSAI, Université de Carthage.

## 1. Problématique

Dans l'espace historique d'Alexandre (334–323 av. J.-C.), un réseau de déplacement **civil** construit uniquement à partir
de lieux et de liaisons attestés, complétés de liaisons hypothétiques explicitement déclarées, et des modèles exacts de
recherche opérationnelle permettent-ils de calculer des itinéraires dont (a) les solveurs concordent exactement, (b)
les longueurs sont compatibles avec les distances antiques indépendantes, compte tenu de l'incertitude métrologique, et
(c) qui révèlent un compromis réel entre durée et exposition climatique ?

Le projet ne reconstitue aucun mouvement militaire et ne conclut jamais à l'optimalité historique d'un déplacement. Les
itinéraires calculés sont des **simulations** d'un voyageur civil générique, conditionnelles à des hypothèses déclarées.

## 2. Hypothèses testables et règles de décision

| | Hypothèse | Règle de décision (appliquée par `tools/run_geo_confirmatoire.py`, fonction `decisions`) |
|---|---|---|
| H1 | Exactitude : les solveurs concordent. | Acceptée pour un scénario si, pour tout jeu de paramètres et tout mois, l'arrivée au plus tôt (Dijkstra dépendant du temps) égale la durée du premier point du front (PD), ET si, sur l'instance réduite, la PLNE ε-contrainte retrouve exactement (T, E) de chaque point du front (mois 1 et 7). Un cas PLNE non conclu dans la limite de temps est déclaré « non conclu » et rend H1 non démontrée pour ce scénario. |
| H2 | Non-redondance : durée et exposition ne sont ni redondantes ni proportionnelles. | Acceptée pour un scénario si au moins un mois de départ du cas de base donne un front d'au moins deux points ET si le rapport E/T n'est constant (coefficient de variation nul) sur les k = 50 itinéraires alternatifs pour aucun mois. |
| H3 | Les longueurs modélisées sont compatibles avec la distance antique. | Acceptée si l'intervalle [min, max] des longueurs de l'itinéraire le plus rapide, sur le cas de base et toutes les variantes de sensibilité et les quatre mois, recoupe l'intervalle converti de la distance antique (variante métrologique principale de l'auteur). Le résultat avec la variante étendue est aussi rapporté. **Une concordance de longueur ne valide pas le tracé.** |
| H4 | Saisonnalité : le départ en janvier et le départ en juillet donnent des itinéraires les plus rapides différents. | Acceptée si la durée ou la suite d'arcs de l'itinéraire le plus rapide diffère entre les mois 1 et 7 (cas de base). |
| H5 | Le statut historique des liaisons pèse sur le résultat. | Acceptée si, pour au moins un mois, la durée la plus courte est plus longue quand seules les routes attestées à l'époque comptent comme routes (variante N3) que dans la variante N1. |

Les hypothèses sont évaluées pour les scénarios confirmatoires S1, S2, S3. Le scénario X1 est exploratoire : ses
résultats sont rapportés, jamais présentés comme une confirmation.

## 3. Sélection des scénarios

Critères, appliqués dans cet ordre :

1. **Extrémités** : lieux Pleiades à localisation précise, attestés dans une période qui chevauche 334–323.
2. **Distance indépendante** : une distance, ou une durée, entre les deux extrémités figure dans un texte antique
   collecté et vérifié mot pour mot (`Data/processed/geo/observations_antiques.csv`). Elle sert à la validation, jamais
   à la calibration.
3. **Pertinence civile** : route administrative ou commerciale. Aucun trajet n'est choisi parce qu'Alexandre l'aurait
   emprunté.
4. **Documentation** : qualité des liaisons dans l'emprise, mesurée par le notebook 16.

| Code | Trajet | Type | Validation (indépendante) | Remarque |
|---|---|---|---|---|
| S1 | Sardes (pleiades:550867) → Suse (pleiades:912936) | confirmatoire | Hdt. 5.53 : 450 parasanges = 13 500 stades ; 90 jours calculés par Hérodote à 150 stades/j | Route royale ; ouest documenté, centre hypothétique ; scénario du pilote |
| S2 | Suse → Persépolis (pleiades:922695) | confirmatoire | Strab. 15.3.1 (d'après Ératosthène) : 4 200 stades | aucune route numérisée : liaisons hypothétiques ; stade d'Ératosthène non établi |
| S3 | Éphèse (pleiades:599612) → Sardes | confirmatoire | Hdt. 5.54 : 540 stades ; « allongée de 3 jours » | ouest bien documenté |
| X1 | Hécatompylos ? (pleiades:942276) → Alexandrie d'Arie (pleiades:961874) | exploratoire | Strab. 11.8.9 (d'après Ératosthène) : 4 530 stades | est ; identification d'Hécatompylos marquée « ? » par Pleiades |

Écartés : les trajets de l'armée d'Alexandre (militaires) ; les trajets sans distance indépendante (Suse → Babylone,
Persépolis → Pasargades) ; l'itinéraire d'Isidore de Charax étape par étape (OCR non relu, schène non converti).

Départs : mois 1, 4, 7 et 10. Horizons : S1 180 jours, S2 90, S3 30, X1 150. Attente permise à toute étape.

## 4. Données

| Rôle | Données | Statut (registre) |
|---|---|---|
| Nœuds | Pleiades (extrait du 2026-12-09) : types habitat, ville, station, source, puits, oasis ; localisation précise ; période chevauchant 334–323 selon le vocabulaire `time-periods.ttl` | 1 |
| Liaisons | AWMC (Barrington Atlas, codes de période) ; connexions Pleiades (connectsWith) ; corridors de moindre coût sur GMTED2010 | 1, 2, 6 |
| Relief | GMTED2010 moyenne 30″ agrégée à 1′ ; contrôlé par Copernicus GLO-90 sur 16 dalles | 3 |
| Fleuves | Natural Earth 1:10 m, rang ≤ 5 : **coût de franchissement seulement** (aucun point d'eau n'est créé) | 3, 6 |
| Neige | NASA POWER, climatologie 2001–2025, grille de 2° | 3 |
| Exposition | WorldClim 2.1, 10′, 1970–2000 (principal) ; NASA POWER (variante) | 3 |
| Paramètres | Tobler (1993), facteur de caravane, heures de marche : valeurs a priori du pilote, sans ajustement | 5, 6 |
| Validation | Hérodote 5.53, 5.54 ; Strabon 15.3.1, 11.8.9 ; registre métrologique `src/geodata/metrologie.py` (Smith 1890) | 1, 2, 5 |

**Séparation calibration / validation.** Aucun paramètre n'est ajusté sur une donnée de validation. Les valeurs de
base (κ = 0,75 ; H = 7 h ; φ_h = 0,8 ; ALT_COL = 2 200 m ; seuil de neige 1 mm/j ; s = 0,5) sont celles du pilote,
fixées a priori. La seule confrontation avant le gel est un contrôle de plausibilité avec la littérature : vitesse sur
le plat 26,4 km/j, dans la plage 20–30 km/j de Scheidel (2015). Les distances antiques n'interviennent qu'après le
calcul.

## 5. Modèle et formulations

### 5.1 Réseau

Graphe fin G = (V, A) construit par `src/geonet/reseau.construire(emprise, selection="protocole",
points_eau_fleuves=False)`. L'emprise est la boîte des deux extrémités élargie de 3° de chaque côté.

Les nœuds sont les lieux retenus (§ 4) et les sommets des routes numérisées. Chaque liaison porte une classe de
construction (route, connexion Pleiades, raccordement, corridor) et l'un de quatre **statuts historiques**, jamais
fusionnés :
- **attestée à l'époque** : route AWMC dont le code de période contient C ou H ;
- **attestée non datée** : route AWMC sans code de période ; connexion Pleiades (tracé modélisé) ;
- **attestée à une autre époque** : route seulement romaine ou tardive, ou seulement archaïque ;
- **hypothétique** : raccordement d'un lieu à une route (≤ 5 km), jonction de numérisation (≤ 2 km), corridor de
  moindre coût (voisins de Delaunay ≤ 200 km, 4 plus proches voisins, arbre couvrant minimal).

Variantes d'admission des routes (vitesse de route, φ = 1) :

| Variante | Routes admises |
|---|---|
| N1 | attestées à l'époque, non datées et d'une autre époque |
| N2 | attestées à l'époque et non datées |
| N3 | attestées à l'époque seulement |

Toute autre liaison est parcourue à la vitesse hors route φ_h. Une route non admise reste franchissable comme une
piste.

### 5.2 Durées

- **Vitesse de marche** (Tobler 1993) : v(s) = 6·exp(−3,5·|s + 0,05|) km/h, appliquée sur le profil de chaque liaison
  dans chaque sens. Elle est multipliée par κ (caravane) et par φ (route ou hors route).
- **Franchissement** : entrer dans une maille de grand fleuve coûte 3 h (hypothèse H-GUE).
- **Graphe d'étapes** : un arc relie deux lieux distants de 0,75 à 3 jours, ou deux lieux adjacents (jusqu'à 20
  jours). Sa durée en jours entiers est d_a = max(1, arrondi(heures / H)).
- **Élagage exact pour (durée, exposition)** : la règle du pilote, exacte pour la durée mais pas pour l'exposition, est
  remplacée par `src/geonet/bicritere.elaguer`. L'arc u→w est retiré seulement si un lieu v donne u→v→w par deux arcs
  jamais enneigés, en au plus autant de jours, et avec e(u→v, m) + max(e(v→w, m), e(v→w, m+1)) ≤ e(u→w, m) pour les
  douze mois de départ. L'attente étant gratuite, tout itinéraire par u→w est égalé ou amélioré ; l'exactitude est
  vérifiée par `tests/test_bicritere.py`.
- **Neige** : un mois est enneigé si la neige POWER de la maille la plus enneigée de l'arc atteint le seuil. La durée
  devient alors ⌈d_a / s⌉, et l'arc est fermé si son altitude maximale atteint ALT_COL. Mois courant : m(t) = (m₀ − 1 +
  ⌊t / 30⌋) mod 12 + 1.

### 5.3 Exposition climatique

**Mois sec** (Bagnouls et Gaussen 1957, *Annales de Géographie* 66 : 193–220) : P < 2T, avec P les précipitations
mensuelles (mm) et T la température moyenne mensuelle (°C).
- Source principale : WorldClim 2.1 (10′), avec T = (tmin + tmax) / 2.
- Variante : POWER, avec P = PRECTOTCORR × 30,4 et T = T2M.
- La forme stricte P < 2T est celle que rapporte la littérature secondaire ; le texte original n'a pas été relu.

**Exposition d'un arc** :
- f_a(m) est la part de la longueur de l'arc située en mailles sèches au mois m, pondérée par la longueur des segments
  et évaluée au milieu de chaque segment.
- Pour un arc parcouru à partir du jour t : e_a(t) = arrondi(100 · d_a(t) · f_a(m(t))), en centièmes de jour.
- E d'un itinéraire est la somme des e_a(t) de ses arcs ; l'attente n'expose pas.
- Unité : jours de marche en mois sec.

**Hypothèses de l'indicateur** :
- le climat moderne approche le climat de l'époque (H-CLIMAT, statut 6) ;
- le mois du départ de l'arc vaut pour tout l'arc ;
- les mailles sans donnée sont exclues du calcul de la fraction (part rapportée).

**Limites** : l'indicateur ne dit rien de l'eau disponible. Aucune donnée hydrographique n'intervient : la
proximité d'un fleuve n'est jamais comptée comme de l'eau.

### 5.4 Problème bicritère et front de Pareto

Le réseau espace-temps a pour sommets les couples (n, t), t ∈ {0, …, H}. Il comporte :
- un arc de marche (u, t) → (v, t + d_a(t)) si l'arc a n'est pas fermé au mois m(t) et si t + d_a(t) ≤ H ;
- un arc d'attente (n, t) → (n, t + 1).

On cherche les chemins de (o, 0) à (d, T) qui minimisent (T, E). Programmation dynamique exacte :

E*(o, 0) = 0 ;
E*(n, t) = min( E*(n, t−1), min_{a = (u→n), t' : t' + d_a(t') = t} [ E*(u, t') + e_a(t') ] ).

Comme l'attente est gratuite, E*(n, ·) est décroissante. Le front de Pareto est
{ (t, E*(d, t)) : E*(d, t) < E*(d, t−1) } ; son premier point est l'arrivée au plus tôt.

### 5.5 Formulation PLNE (ε-contrainte)

Variables :
- x_k ∈ {0, 1} pour chaque arc k du réseau espace-temps accessible depuis (o, 0) et menant à la destination
  (`lm._espace_temps`) ;
- y_t ∈ {0, 1} pour chaque sommet d'arrivée (d, t).

Problème :

min Σ_t t·y_t
sous Σ_{k sortant de (o,0)} x_k − Σ_{k entrant} x_k = 1 ;
conservation du flot en tout autre sommet, sauf aux sommets (d, t), où Σ_{entrant} x_k − Σ_{sortant} x_k = y_t ;
Σ_t y_t = 1 ;
Σ_k e_k x_k ≤ ε.

Résolu par OR-Tools (SCIP), limite de 600 s par appel, sur une instance réduite : étapes à moins de 80 km d'un nœud
d'un itinéraire du front, mois 1 et 7. Sur cette même instance, PD et PLNE doivent concorder exactement.

### 5.6 Autres calculs

- Arrivée au plus tôt par Dijkstra dépendant du temps (attente permise) : contrôle indépendant du premier point.
- Dijkstra en temps continu sur le graphe fin, sans saison : écart dû à l'arrondi aux jours entiers.
- Test de proportionnalité : T et E des 50 plus courts chemins sans saison (algorithme de Yen), parcourus sans attente
  depuis le jour 0.

## 6. Validation historique

Les longueurs comparées sont celles de l'itinéraire le plus rapide (premier point du front), sur le cas de base et
toutes les variantes de sensibilité. Elles sont confrontées à la distance antique convertie selon l'**auteur**
(`src/geodata/metrologie.py`) :
- **Hérodote** : stade de 600 pieds, pied entre l'attique (295,7 mm) et l'éginétique ou ionien (333 mm), soit 177,4 à
  199,8 m (variante principale) ; 166,5 à 199,8 m avec le pied phrygien (variante étendue). Valeur ponctuelle
  rapportée : parasange = 4 milles romains selon Smith, soit 197,3 m le stade.
- **Strabon** : 8 stades au mille romain, soit 185,0 m (valeur ponctuelle, dans l'intervalle principal).
- **Ératosthène via Strabon** : stade non établi par les sources du projet ; l'intervalle grec est une **hypothèse de
  comparaison** (statut 6).
- **Isidore** : non converti.

Les durées antiques (90 jours pour S1, calculés par Hérodote ; « 3 jours » pour S3) sont comparées à titre
descriptif seulement : ce ne sont pas des mesures de voyage.

Une concordance de longueur totale **ne valide pas** le tracé d'un itinéraire modélisé. Elle montre seulement que
l'ordre de grandeur est compatible.

## 7. Analyse de sensibilité

Un facteur à la fois autour du cas de base (N1, WorldClim) :

| Facteur | Valeurs testées |
|---|---|
| κ (facteur de caravane) | 0,6 ; 0,9 |
| H (heures de marche par jour) | 6 ; 8 |
| φ_h (vitesse hors route) | 0,6 ; 1,0 |
| ALT_COL (altitude de fermeture des cols) | 1 800 ; 2 600 m |
| Seuil de neige | 0,5 ; 2 mm/j |
| s (facteur de vitesse sous la neige, sans source) | 0,3 ; 0,7 |
| Réseau | N2 ; N3 |
| Source de l'exposition | POWER |

La plage ±400 m de ALT_COL couvre la sous-estimation des sommets par GMTED2010 à l'échelle de 1′ : 90e centile de 130
à 460 m dans les dalles de relief marqué (`Data/processed/geo/mnt_gmted_vs_copernicus.csv`).

## 8. Critères d'acceptation globaux

- Le protocole est réputé exécuté si les scénarios S1, S2 et S3 sont calculés intégralement.
- Un échec de H1 suspend l'interprétation des autres hypothèses pour le scénario concerné. La correction est consignée
  dans le fichier des déviations, puis le calcul est relancé à l'identique.
- H2 à H5 sont rapportées scénario par scénario, avec leur valeur (acceptée, rejetée ou non conclue), sans
  regroupement favorable.

## 9. Limites déclarées

- Réseau : liaisons hypothétiques majoritaires au centre et à l'est ; routes attestées à l'époque rares (1 373 km,
  toutes à l'ouest) ; Pleiades inégal.
- Relief, climat et fleuves modernes ; la neige vient d'une seule source.
- Paramètres de déplacement issus de la littérature ou supposés (κ, φ_h, s).
- Arrondi aux jours entiers ; mois de départ de l'arc appliqué à tout l'arc.
- Aucune donnée sur le ravitaillement, la sécurité, les péages ni la charge : non modélisés.
- Validation limitée aux longueurs totales (et à des durées descriptives). Les unités antiques sont incertaines,
  d'où une validation par intervalles.

## 10. Exécution et traçabilité

1. Gel : calcul des SHA-256 de ce fichier et des fichiers de code listés dans `PROTOCOL_geo_SHA256.txt`.
2. Exécution : `python tools/run_geo_confirmatoire.py S3 S2 S1 X1`. Le script refuse de s'exécuter sans le fichier
   d'empreintes.
3. Sorties : `results/geo/confirmatoire/<scénario>/resultats.json` et `itineraires.geojson` ;
   `results/geo/confirmatoire/decisions.json`.
4. Avant le gel, le script n'a été exécuté que sur un trajet technique hors protocole (Pergame → Smyrne, `--essai`).
