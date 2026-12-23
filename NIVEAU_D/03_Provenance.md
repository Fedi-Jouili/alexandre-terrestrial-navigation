# D2 · Expliquer le coût d’une étape civile

Dans le [comparateur local](http://127.0.0.1:8501/cartographie?vue=civil), activer **Expliquer le coût d’une étape** sous la synthèse des deux choix. Sélectionner le trajet A ou B et le numéro d’étape. Le jour de départ distingue les passages répétés. La fiche suit le choix effectivement calculé. En l’absence d’option admissible sur les deux trajets, aucun détail de coût n’est proposé.

La table de B4 reste disponible. Elle donne les départs et identifiants mais ne relie pas les heures, la maille et les segments. La nouvelle fiche regroupe ces valeurs, indique le mois réel de départ et donne deux tableaux accessibles au clavier pour les composantes du coût et les sources.

## Exemple reproductible

Sur S3 en juillet, l’étape g06943 du départ initial va de Pleiades 599612 à 550741. Le corridor hypothétique GEO-S3/20572 mesure environ 21,117 km. Le temps de profil est de 4,2437 h. Avec un facteur de caravane de 0,75, un facteur de voie de 0,8 et aucun temps de gué, on retrouve 7,0729 h avant conversion. Le quotient par 7 vaut environ 1,0104. L’arrondi donne un jour nominal. Le dépassement d’environ 0,073 h reste visible. La convention des sept heures ne garantit pas un plafond strict.

La cellule POWER clim2deg:+38.0:+28.0 indique 0 mm/j de neige pour juillet. L’altitude de l’étape atteint 346 m. Avec le réglage initial, l’étape est ouverte et la vitesse n’est pas réduite. La fraction sèche WorldClim vaut 1, d’où un jour d’exposition. L’arrivée est au jour 1. Avec l’étape suivante, le trajet arrive au jour 5 et cumule cinq jours d’exposition. Voir [la capture du calcul direct](preuve_directe.png).

## Chaîne de preuve

- **Version enregistrée**. L’[extracteur](extraire_etapes.py) vérifie les empreintes des entrées, des réseaux et des résultats du protocole. Il conserve dans [un extrait de lecture](../dashboard/etapes_reference.json) les seuls 237 identifiants d’étape distincts des parcours publiés, avec les extrémités, les segments orientés, les douze fractions sèches, la cellule et la neige mensuelle. L’extrait n’ajoute aucun résultat.
- **Calcul direct**. La [requête paramétrée Q_ETAPES](../dashboard/services/provenance_civile.py) lit uniquement les identifiants du choix, en contrôlant l’état prêt, le gel et les paramètres. Les identifiants sont demandés une fois par parcours, même si un arc est emprunté plusieurs fois. La géométrie issue du calcul direct est comparée à chaque segment de l’archive. Un calcul direct dont la base devient indisponible entraîne un avertissement.
- **Profils et arrondis**. Le fichier du graphe fin doit avoir l’empreinte attendue. Chaque segment coûte le temps à pied divisé successivement par les deux facteurs, augmenté des heures de gué. Les jours nominaux sont calculés sur la somme avant arrondi d’affichage. Le mois de départ est calculé par périodes de trente jours. En cas de neige au seuil, une altitude atteignant le seuil du col ferme l’étape. Sinon la durée est ajustée par la vitesse et arrondie au jour supérieur. La fraction sèche pondérée est l’entrée WorldClim enregistrée. La fiche ne refait pas l’extraction des pixels. Le [contrôle C3](../NIVEAU_C/04_Stabilite.md) l’a vérifiée sur les témoins.
- **Rapprochement**. La chronologie, les attentes, les extrémités et les expositions arrondies par étape doivent redonner le triplet du choix. Une incohérence interrompt la restitution détaillée. Le [composant](../dashboard/components/preuve_civile.py) est isolé dans un fragment Streamlit. Sélectionner une autre étape ne relance pas le solveur.

## Différence entre base d’usage et restauration B

**Constat confirmé, gravité modérée pour la traçabilité.** La propriété r.hours est absente sur les 237 étapes des témoins interrogées dans la base d’usage, soit 212 pour S1, 2 pour S3 et 23 pour X1. Les autres champs comparés concordent. Aucune étape de S2 ne figure dans ces témoins. Les [écarts bruts](comparaison_base.json) concernent la base d’usage. Le [contrôle de B3](../NIVEAU_B/05_Neo4j_Interface.md) portait sur une restauration distincte.

Un [comptage séparé](comptage_heures.py) étend le constat à l’ensemble des quatre réseaux dans la base d’usage. Sur **149 258 relations GEO_STEP**, aucune ne possède la propriété horaire. Les 117 050 relations de S1, 626 de S2, 31 306 de S3 et 276 de X1 renseignent toutes les propriétés de jours, de maille et de liste de segments. Cette [mesure de présence](proprietes_base.json) ne vérifie pas chaque contenu. Le rapprochement détaillé porte sur les seuls témoins.

L’interface étiquette les heures reconstituées, conserve les jours du calcul direct et rejette une heure renseignée en contradiction avec les profils. Une future harmonisation de la propriété en base demanderait une sauvegarde et une validation d’import distinctes. Aucun import ou changement de schéma n’a été appliqué. Cette absence ne modifie pas les couples durée–exposition vérifiés.

## Vérifications

- [87 parcours](controle_parcours.csv), 1 712 passages d’étape et 44 459 occurrences de segments fins concordent. Les répétitions d’un même segment sont comptées.
- [Neo4j 5.26.35](cypher.json) a également servi à trois calculs directs. S3 en janvier arrive au jour 5. S2 en juillet reste infaisable sur le réseau de référence. X1 en juillet avec un seuil de col de 1 800 m et une vitesse sous neige de 0,3 arrive au jour 49.
- [Le navigateur](navigation.json) a activé la fiche et changé l’étape au clavier, puis soumis le formulaire. [Version enregistrée](preuve_archive.png), [sélection B](preuve_choix.png), [vue à 420 pixels](preuve_mobile_420.png) et [vue à 320 pixels](preuve_mobile_320.png). Aucun débordement global ou exception observé. Le défilement horizontal reste local aux tableaux. La restitution par lecteur d’écran n’a pas été testée.
