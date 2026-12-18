# Protocole v3 — Résistance des épisodes de confrontation, logistique de marche et climat

*Protocole pré-enregistré. La section A est figée le 2026-12-13, AVANT tout calcul de classement ; son empreinte
SHA-256 est consignée dans `PROTOCOL_v3_SHA256.txt`. Les sections suivantes sont ajoutées, datées et figées avant
leurs propres calculs. Le protocole v2 (E1, E2) reste inchangé.*

Cadre : analyse historique d'une armée antique (334–323 av. J.-C.). Le classement porte sur des épisodes de
confrontation datés ; il décrit la résistance observée dans les sources et n'a aucune valeur de recommandation.

---

## A. Résistance des 12 épisodes de confrontation (figée le 2026-12-13)

### A.1 Unités classées
Sièges : Milet (E04, 334), Halicarnasse (E05, 334), Tyr (E08, 332), Gaza (E09, 332), Rocher sogdien (E18, 327),
Aornos (E19, 326), Malles (E22, 325). Batailles : Granique (E02, 334), Issos (E07, 333), Gaugamèles (E12, 331),
Portes persiques (E15, 330), Hydaspe (E20, 326). Les autres épisodes (redditions, séjours, déplacements, décisions)
ne mesurent pas une résistance et ne sont pas classés.

### A.2 Critères (tous « plus = résistance plus forte »)
| Code | Critère | Unité | Transformation |
|---|---|---|---|
| R1 | durée de la résistance | jours (1 mois = 30 jours) | log10 |
| R2 | effectifs adverses engagés | hommes (fantassins + cavaliers ; chars, éléphants et navires exclus) | log10 |
| R3 | pertes macédoniennes (tués) | hommes | log10 |
| R4 | pertes adverses (tués) | hommes | log10 |
| R5 | nature de la défense | échelle ordinale 1 à 5 | aucune |

Échelle R5, définie avant la cotation ; chaque cote repose sur un extrait vérifié :
1 = terrain ouvert ; 2 = obstacle naturel franchi sous le feu (fleuve, col) ; 3 = ville fortifiée (rempart) ;
4 = île fortifiée ; 5 = forteresse de hauteur (rocher). L'ordre de 1 à 5 est une hypothèse de modélisation.

### A.3 Règles de codage
- Une valeur vient d'un extrait original vérifié mécaniquement dans le chapitre cité, avec sa tradition (Arrien ;
  vulgate : Diodore, Quinte-Curce, Justin ; Plutarque) et son qualificatif.
- Qualificatifs : « environ », « said », « rapporté » → valeur ponctuelle ; « plus de », « au moins », « pas moins
  de » → borne inférieure seule ; « moins de » → borne supérieure seule ; somme d'épisodes partiels rapportés
  (ex. deux sorties d'un siège) → borne inférieure.
- Périmètres : seules les valeurs portant sur la même grandeur (ex. tous les tués, et non les seuls cavaliers ou
  les seuls « hommes de marque ») entrent dans un critère ; les autres sont consignées comme différences de contexte.
- R1 pour une bataille racontée comme un engagement unique : 1 jour (règle de codage déclarée, non une donnée
  imputée) ; si les sources décrivent un blocage de plusieurs jours sans le chiffrer (Portes persiques), R1 est non
  documenté.
- Aucune valeur manquante n'est imputée. Une borne absente est remplacée, pour les seuls calculs d'intervalles et
  de SMAA, par la borne correspondante de l'étendue observée du critère sur les épisodes classables (hypothèse
  déclarée : « valeur inconnue dans l'étendue observée »).

### A.4 Seuil de classement
Un épisode est « non classable » s'il a moins de 3 critères documentés (R5 compris). Il reste affiché avec ses
données, sans rang.

### A.5 Valeurs par scénario
- **Enveloppe** : pour chaque épisode et critère, intervalle [plus petite borne basse ; plus grande borne haute] sur
  toutes les sources de même périmètre.
- **Arrien** et **vulgate** : mêmes intervalles calculés sur une seule tradition ; un critère non documenté dans
  la tradition est traité comme inconnu (A.3).

### A.6 Méthodes
1. **Dominance nécessaire** (sans poids) : A domine nécessairement B si, sur chaque critère documenté pour les deux,
   la borne basse de A ≥ la borne haute de B, avec au moins une inégalité stricte, et s'ils partagent au moins 3
   critères. Ordre partiel ; diagramme de Hasse par réduction transitive (NetworkX).
2. **SMAA-2** : poids uniformes sur le simplexe (Dirichlet(1, …, 1)), valeurs uniformes dans chaque intervalle
   (échelle transformée), normalisation min–max de chaque critère sur les bornes des épisodes classables, score =
   somme pondérée. Indices d'acceptabilité des rangs b_i^r, rang moyen, intervalle de rang 5 %–95 %.
   **Graine : 20261213 ; tirages : 20 000** (erreur de Monte-Carlo d'un indice ≤ 0,0036).
3. **Concordance entre traditions** : τ de Kendall entre les rangs moyens des scénarios Arrien et vulgate, sur les
   épisodes classables dans les deux.
4. **Intervalle de difficulté D** pour le modèle d'itinéraire : quantiles 5 % et 95 % du score SMAA (enveloppe) ;
   épisode non classable : D ∈ [0 ; 1].

### A.7 Variantes de sensibilité (déclarées ici, calculées toutes)
- V1 sans R4 (des pertes adverses élevées peuvent signaler une déroute plutôt qu'une résistance) ;
- V2 sans R5 (l'ordre de l'échelle est une hypothèse) ;
- V3 sans R1 pour les batailles (la règle du jour unique est une convention).

### A.8 Ce qui ne sera pas affirmé
Aucun rang n'est présenté comme une mesure de l'importance d'un lieu, ni comme une cause des choix d'Alexandre. Un
rang est conditionnel aux sources lues, aux règles de codage et aux poids (SMAA les fait tous varier).

---

## B. Ressources et besoins (figée le 2026-12-13, avant tout calcul logistique)

Toutes les valeurs ci-dessous sont vérifiées dans leur source (tools/verified_army_resources.py) ; elles sont des
hypothèses de modèle, pas des données sur l'armée d'Alexandre, sauf mention contraire.
- Ration d'un homme : 1 chénice de blé par jour (Hérodote 7.187 ; Polybe 6.39 concorde) ; 1 chénice = 1,094 L
  (Smith) ; masse volumique du blé 0,7723 kg/L (USDA AH-697) ; d'où 0,845 kg et environ 2 760 kcal par jour.
- Eau d'un homme en marche (travail dur) selon la température maximale mensuelle T : W(T) = 6 L à 25 °C (OMS 2020,
  d'après White et al. 1972), + 0,3 L par °C au-dessus de 25 °C (pente entre 4,5 L et 6 L, extrapolée : hypothèse),
  4,5 L au minimum, 25 L au maximum.
- Eau d'un cheval : 26 à 39 L par jour (OMAFRA 2023, d'après NRC 1989) ; 39 L si T ≥ 30 °C (« they drink more in hot
  weather » : borne haute retenue, hypothèse).
- Orge d'un cheval de cavalerie : 7,57 kg par jour (Polybe 6.39, 7 médimnes par mois et par cavalier, converti).
- Autonomie emportée, en JOURS (aucune source ne donne la charge des bêtes de somme) : vivres ≤ 30 jours avec les
  bagages (Plutarque 15, d'après Douris), 2 jours pour une colonne légère (Arrien 3.21 ; Quinte-Curce 7.11) ; eau
  ≤ 4 jours (Diodore 17.49).
- Vitesse de base : 30 km par jour sur route (ORBIS v2). Le stade vaut de 177,4 à 199,8 m (600 pieds ; Smith).

## C. Climat, terrain et alertes (figée le 2026-12-13)
- Climat : normales mensuelles NASA POWER (MERRA-2, 2001–2025), approximation déclarée du climat antique ; la
  substitution à ERA5 (Open-Meteo) est due au quota de l'API, sans autre motif.
- Alertes : chaleur si T2M_MAX ≥ 35 °C ; neige si chute de neige ≥ 1 mm/jour (moyenne mensuelle) ; fortes pluies si
  précipitations ≥ 5 mm/jour ; altitude d'un col ≥ 3 000 m signalée.
- Les épisodes météo rapportés par les sources (15, extraits vérifiés) sont affichés à côté des normales, jamais
  remplacés par elles.

## D–E. Modèles (figée le 2026-12-13)
- Réseaux des cas d'étude : nœuds = lieux Pleiades localisés (ou point de région déclaré) ; arcs = variantes
  documentées par les sources, ou corridors modélisés signalés comme tels. Longueur d'un arc = distance
  orthodromique × facteur de détour f ∈ [1,2 ; 1,5] (hypothèse) ; ressources (eau, vivres) disponibles aux nœuds
  seulement si une source ou la géographie (fleuve pérenne, ville) l'indique, sinon « inconnu » traité comme absent
  (scénario prudent) et comme présent (scénario favorable).
- Vitesse sur un arc = 30 km/j × facteur de terrain (1 en plaine ; facteur de montagne m ∈ [0,5 ; 1] si l'altitude
  maximale échantillonnée ≥ 2 000 m) × facteur de neige s ∈ [0,4 ; 1] pour un mois d'alerte neige. m et s n'ont pas de
  source : ce sont des paramètres de scénario, explorés sur toute leur plage.
- Plus court chemin sous contraintes de ressources : étiquetage (programmation dynamique, dominance sur (date,
  eau, vivres)) ET PLNE sur réseau espace-temps (OR-Tools) ; les deux doivent donner la même durée optimale.
- Ravitaillement : programme linéaire (simplexe, GLOP) de stocks aux dépôts couvrant les besoins de l'itinéraire, coût
  = quantité × distance de la base ; lecture des valeurs duales ; ouverture des dépôts par binaires et grand M (SCIP).
- Multi-objectif : durée, déficit d'eau (homme-jours sans eau suffisante : indicateur DÉCLARÉ de pertes), ressources
  consommées (t), difficulté D (intervalles de la section A) ; Pareto par énumération exacte des scénarios et
  ε-contrainte.
- Incertitude : D et durées en intervalles ; Proposition 1 appliquée aux chemins des cas (H1 supposée au niveau du
  chemin).

## G. Validation (figée le 2026-12-13)
- Calage et validation sont séparés. Hindou Kouch : la traversée d'été 327 (Arrien 4.22 : 10 jours, sans neige)
  valide la vitesse de base et le facteur de montagne SANS facteur de neige ; la traversée de printemps 329
  (Diodore 17.83 : 16 jours, neige) sert seulement à CALER s, présenté comme calage. Gédrosie : comparaison d'ordre
  de grandeur (Arrien 6.24 : 60 jours ; Plutarque 66 : pertes) ; Portes persiques : comparaison des options (forcer
  le passage, contourner, route des chariots) avec les faits rapportés.
- Un accord est une cohérence, pas une preuve d'optimalité (E2). Un désaccord est rapporté et analysé, jamais corrigé
  en modifiant les paramètres après coup.
