# 5. Cartographie et visualisation des trajectoires

**Page principale** : Cartographie et comparaison des trajectoires.
**Pages secondaires** : Contexte historique, Atlas, Logistique et climat.
**Preuves** :
- `screenshots/tour_13_cartographie_P.png`, `t18_*.png`, `zoom_legende_p18.png` ;
- `evidence/interactions_p18_cartographie.md`, `interactions_p18_complement.json`, `clic_carte_diagnostic.md`.

## 5.1 La carte historique

| Critère | Constat | Évaluation |
|---|---|---|
| Nature de la carte | Figure Plotly MapLibre construite à chaque affichage. Les points et segments viennent de Neo4j (5 requêtes historiques), les fonds de GeoJSON Natural Earth et AWMC. Les traces contiennent les identifiants d'épisodes E01…E25 et leurs coordonnées. **Ce n'est pas une illustration statique ni une image générée.** | ✔ |
| Coordonnées | Issues de Pleiades ; un test du projet les compare aux données sources. Échantillon contrôlé : Ilion 39,957° N, 26,239° E ; Gaugamèles 36,573° N, 43,494° E (plausibles) | ✔ |
| Chronologie | Le curseur filtre réellement : 5 épisodes à 334 av. J.-C. (Hellespont, Granique, Sardes, Milet, Halicarnasse), 17 à 330 | ✔ |
| Lieux et étapes | 24 épisodes datés sur 25 sont localisés. Le Rocher sogdien (327), non localisé, est cité sous la carte et jamais placé : « Aucune coordonnée n'est inventée. » | ✔ exemplaire |
| Itinéraires documentés | 5 itinéraires et 14 tronçons tirés de Neo4j ; succession chronologique sur 22 segments sur 24 | ✔ |
| Statut des tracés | Légende : « trajectoire historique documentée (schématique) ». Source : « Tirets : droites schématiques entre lieux attestés ; le tracé suivi n'est pas connu ». Encadré Limites : « jamais un tracé reconstitué » | ✔ Les tracés ne sont **pas** présentés comme des routes exactes |
| Provenance | Fiche : lien Pleiades, précision de localisation, région la plus proche, sources (« Anabase d'Alexandre, trad. Chinnock, 1884 »), convention de date (Bosworth 1988), observations vérifiées | ✔ |
| Incertitudes | Halos « localisation incertaine (fleuve, région, peuple, col) » ; mention « point représentatif d'une entité étendue » | ✔ |
| Fonds de carte | Fond local hors ligne par défaut (terres et mer de Natural Earth, eaux AWMC). Carto Positron et OpenTopoMap en option, avec la dépendance à Internet signalée ; Positron chargé lors du test (`t18_04`) | ✔ |
| Légende | Deux légendes (HTML en tête, légende Plotly sous la carte). **Pastille « arcs fermés » invisible** (CSS « dot », D-14). Item « étapes des itinéraires décrits » sans symbole visible | ◐ |
| Couches climatiques | « Climat moderne : Tmax moyenne de juillet », barre « Tmax (°C) 2001–2025 », alertes chaleur à 35 °C au moins, « Pas le climat antique » dans la fiche. Avec altitude et hydrographie activées, la carte est **surchargée** : deux barres de couleur, marqueurs climatiques sous les épisodes (D-27) | ◐ |
| Couches hydrographiques | Rivières et lacs de Natural Earth, eaux AWMC. Avertissement : « la proximité d'un cours d'eau n'est pas une preuve d'eau disponible » | ✔ |
| Filtres | Période, mois climatique, type d'épisode, itinéraires, région, noms, chronologie. **Testés en direct** : chronologie, couches, fond. Les autres sont présents et rendus, mais n'ont pas été testés un à un | ✔ / non vérifié en détail |
| Informations au clic | **Échec** : 0 fiche ouverte sur 4 clics réels (D-08). La liste « fiche d'un épisode » fonctionne | ✘ |
| Zoom et navigation | Molette et déplacement activés dans la configuration. Cadrage initial discutable : la moitié basse montre l'Arabie et l'océan, l'Inde est coupée à droite et la Méditerranée à gauche quand une barre de couleur s'affiche. Zoom à la souris non testé | ◐ |
| Lisibilité selon l'écran | Carte de 590 px à 1 600 px de large, 423 px à 1 280 px, 286 px à 1 024 px (D-11) | ✘ au vidéoprojecteur |

**Appréciation** :
- **sur le plan scientifique**, la carte historique est la meilleure partie visuelle du dashboard : honnête sur
  l'incertitude, sourcée, sans invention ;
- **sur le plan fonctionnel et graphique**, elle souffre du clic inopérant, de la surcharge des couches, du cadrage et
  surtout de sa largeur.

Elle reste « suffisamment développée » pour un projet de 2ᵉ année, à condition de corriger D-08, D-11 et D-14.

## 5.2 Les chemins optimisés sur réseaux abstraits

| Critère | Constat vérifié | Évaluation |
|---|---|---|
| Durée minimale (rouge) | NET-SAISON janvier : p1 → p2, jour 10 ; NET-PARETO : a1 → a2, jour 6 | ✔ conforme au solveur et à la vérification indépendante |
| Déficit minimal (vert) | NET-SAISON janvier : c1 → c2, jour 68, 0 j sans eau ; NET-G20-1 : jour 107, 7 j | ✔ |
| Point du front (orange) | NET-PARETO, curseur au point 3 : « jour 8, 0 j sans eau », chemin c1 → c2 | ✔ |
| Arcs non sélectionnés (gris) | Présents | ✔ |
| Arcs fermés (rouge foncé, pointillés) | Fermés au mois de départ, mais **recouverts** par le chemin vert dans NET-SAISON (passage après réouverture) ; pastille de légende invisible | ◐ (D-14, D-15) |
| Scénarios infaisables | NET-INCOMPATIBLE ouvert par l'URL : « Aucun itinéraire faisable », avec causes exactes | ✔ |
| | NET-INCOMPATIBLE choisi dans la liste : **affiché faisable** (contraintes vidées) | ✘ **D-02** |
| Calcul non conclu | NET-G20-1 en PLNE : bon message « n'a pas conclu dans la limite de 60 s », mais « faisabilité : non » dans les tableaux, après 168 s de blocage | ◐ (D-03, D-13) |
| Avant/après une modification | Référence (fichier, version 1) contre état actuel (Neo4j) : « jour 6 par d1 → d2 ; état actuel jour 10 par d3 → d4 » après le clic de modification | ✔ |
| Contraintes désactivées | Retrait de K-FERM : 8 j, 0 j sans eau par c1 → c2 ; front d'un seul point, expliqué | ✔ |
| Cohérence avec le solveur | Contrôles automatiques affichés : « durée minimale = premier point du front ✔ ; front strictement décroissant ✔ ; déficit minimal sur le front ✔ » | ✔ |
| Issues des calculs | Toutes les trajectoires viennent de `trajectoires()` ; aucune n'est dessinée à la main | ✔ |

## 5.3 Séparation et présentation côte à côte

- **Séparation** : respectée sans faille.
  - Le réseau abstrait est dessiné dans un repère sans axes, avec des zones fictives (« zone fictive tempérée »,
    « zone fictive froide ») et la source « Réseau abstrait (pas une carte) ».
  - Aucune solution n'est projetée sur un lieu réel.
  - Les badges « Données historiques » et « Démonstration mathématique (graphe fictif) » sont présents.
- **Valeur pédagogique du côte à côte** : l'intention est bonne (« ce qui est documenté » contre « ce qui est
  calculable »), mais le dispositif dessert le propos.
  1. À 1 280 px, ni la carte ni le réseau ne sont visibles dans le premier écran, et chacun n'occupe qu'un tiers de
     l'écran.
  2. Les deux moitiés n'ont pas de lien explicatif. Rien ne dit **pourquoi** on ne peut pas optimiser sur la carte de
     gauche, ce qui est pourtant l'argument central du projet : les sources ne donnent ni les alternatives ni leurs
     coûts. Une phrase reliant les deux espaces manque.
  3. La partie droite reprend presque toute la page Aide à la décision, avec des couleurs différentes (D-21).
- **Recommandation** : deux onglets, « Ce que disent les sources (carte) » et « Ce que calcule la RO (réseau
  abstrait) », avec un encadré commun « Pourquoi deux espaces ».

## 5.4 Visualisations scientifiques importantes

| Visualisation | Pertinence du type | Titres, axes, unités | Légende | Problème | Proposition |
|---|---|---|---|---|---|
| Carte historique | ✔ | ✔ (barres de couleur avec unités) | ◐ | Surcharge, cadrage, largeur | Couches exclusives ; cadrage sur l'emprise ; pleine largeur |
| Réseau abstrait (Cartographie) | ✔ (graphe positionné) | Sans axes (voulu) | ✔ légende Plotly détaillée | Attente invisible ; arcs fermés masqués | Annoter le nombre de jours d'attente sur l'arc ou le nœud |
| Front exact (Cartographie) | ✔ nuage arrivée × jours sans eau | ✔ | ✔ | 2 ou 3 points sur un grand graphique | Petit graphique et tableau avec attente |
| Compromis multicritères (Aide à la décision) | ◐ projection 2D de 5 critères | Axe « durée sans attente » | Couleurs expliquées en source | Infaisables marqués efficaces ; demi-jours en graduation | Ne garder que les réalisables ; graduations entières |
| Réseau (Aide à la décision) | ✔ | — | ◐ | Couleurs propres à la page ; pointillés masqués | Palette de la Cartographie |
| Carte de chaleur arc × mois (Logistique) | ✔ excellente pour des alertes | ✔ valeurs °C dans les cellules | Source explicative | — | — |
| Carte des étapes (Logistique) | ✘ presque vide | — | ✔ | Aucun repère | Remplacer |
| Barres A/B/C par mois (Couplage) | ✔ | ✔ | ✔ | — | Ajouter le nombre de cas réalisables en clair |
| Schéma du graphe (Graphe Neo4j) | ✔ en principe | — | ✘ illisible | Superposition des étiquettes | Schéma fixe en deux blocs |
