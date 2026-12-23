# 3. Données et sources

- **Données brutes** : 561 fichiers, dont 558 empreintes conformes au journal de 37 sources. Trois empreintes locales seules.
- **Observations historiques** : 220 (214 retenues), chacune avec un
  extrait vérifié dans le chapitre cité. Auteurs : Arrien, Diodore, Plutarque, Quinte-Curce, Justin. Lieux :
  Pleiades.
- **Ressources** :
  - 16 effectifs ;
  - 19 ravitaillements ;
  - 15 épisodes météo ;
  - 22 paramètres : ration d'une chénice, eau OMS, cheval OMAFRA, énergie FAO, USDA, vitesse
    ORBIS de 30 km/j ;
  - autonomies : 4 jours d'eau, 30 jours de vivres.
- **Climat** : NASA POWER (MERRA-2) 2001–2025, 43 points, moyenne des **maxima journaliers**. Le
  maximum absolu dépasse cette moyenne de 9.0 °C en moyenne et n'est pas utilisé. On compte
  152 alertes, dont 116 de chaleur. C'est une **approximation moderne**.
- **Réseaux expérimentaux** : 19 réseaux définis dans `src/logistics/networks.py` (graines fixées),
  stockés en JSON avec SHA-256.
- **Non documenté, jamais complété** : distances de route exactes, points d'eau intermédiaires, effectifs d'ensemble
  de l'armement et des bêtes de somme (seules des mentions ponctuelles existent :
  `Data/metadata/army_equipment_observations.csv`), climat antique.
