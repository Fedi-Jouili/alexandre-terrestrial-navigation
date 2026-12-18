# 8. Banc d'essai complémentaire

**RCSPP** : 100 cas sur des réseaux en couches de 6 à 22 nœuds, dont 92 faisables.
- Étiquetage = PLNE : 83/83 cas conclus par la PLNE en 120 s
  (17 non conclus, rapportés).
- Exploration exhaustive : exécutée sur 56 cas, concordante sur
  56/56. Les 44 cas restants dépassent le plafond de 400 000
  états et sont rapportés, pas exclus.
- Étiquetage confirmé par au moins une des deux méthodes : 99/100 ; aucun
  désaccord. Le cas restant a été repris hors protocole.
- Le temps médian de la PLNE ne croît pas avec le nombre de nœuds (il est le plus fort pour 10 nœuds). Temps mesurés
  sur une machine chargée : indicatifs.

**Dépôts** : 50 chaînes de 4 à 12 arcs, dont 32 faisables.
- Grand M = énumération : 32/32.
- Dualité forte : 32/32.

**Bancs antérieurs** :
- petits réseaux : 300/300 (étiquetage = PLNE = force brute) ;
- grand M : 60/60 ;
- contrôle indépendant de l'audit : 150/150 et 120/120.

**Temps par taille** : [{'n': 6, 'arcs': 6.2, 'faisables': 14, 'ms_etiquetage_med': 5.95, 'ms_plne_med': 47547.7, 'ms_plne_max': 122130.2}, {'n': 10, 'arcs': 18.0, 'faisables': 18, 'ms_etiquetage_med': 1.29, 'ms_plne_med': 110500.55, 'ms_plne_max': 126736.2}, {'n': 14, 'arcs': 26.2, 'faisables': 20, 'ms_etiquetage_med': 1.32, 'ms_plne_med': 67812.85, 'ms_plne_max': 123171.8}, {'n': 18, 'arcs': 34.0, 'faisables': 20, 'ms_etiquetage_med': 1.92, 'ms_plne_med': 69853.9, 'ms_plne_max': 120952.1}, {'n': 22, 'arcs': 46.3, 'faisables': 20, 'ms_etiquetage_med': 1.14, 'ms_plne_med': 23880.6, 'ms_plne_max': 105546.3}].
