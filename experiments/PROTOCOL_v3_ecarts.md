# Protocole v3 — écarts consignés

Le protocole `PROTOCOL_v3_logistique_resistance.md` est figé (empreintes dans `PROTOCOL_v3_SHA256.txt`) et n'est
pas modifié. Ce fichier consigne, datés, les écarts entre ce qu'il prévoit et ce qui a été exécuté, avec leur
motif et leur effet. Un écart est consigné ici AVANT tout calcul qui en dépend.

## Écart 1 — Source climatique (section C) — 2026-12-13

- **Prévu par la mission** : normales ERA5 1991–2020 via l'API Open-Meteo Archive.
- **Exécuté** : NASA POWER (réanalyse MERRA-2), période 2001–2025.
- **Motif** : des séries journalières de 30 ans pour 43 points dépassent le quota gratuit d'Open-Meteo. La
  substitution est déjà écrite dans la section C du protocole, figée avant tout calcul.
- **Effet** : la période (2001–2025) et la réanalyse diffèrent. Dans tous les cas, le climat moderne reste une
  approximation déclarée du climat de 334–323 av. J.-C.

## Écart 2 — Variable de température maximale (sections B et C) — 2026-12-13, avant tout calcul logistique

- **Prévu** :
  - « chaleur si T2M_MAX ≥ 35 °C » (section C) ;
  - besoin en eau W(T) « selon la température maximale mensuelle T » (section B).

  L'intention est la température maximale journalière, en moyenne sur le mois.
- **Constat** : dans la climatologie de NASA POWER, aucune des deux variables disponibles n'est la moyenne des
  maxima journaliers.
  - `T2M_MAX` est le maximum absolu de la période. Définition officielle : « the maximum hourly air (dry bulb)
    temperature at 2 meters … in the period of interest », dans
    `Data/raw/logistics/climate/power_parameters_climatology_AG.json`.
  - `T2M_MAX_AVG` est, d'après un contrôle sur les séries journalières, la moyenne interannuelle du maximum du mois.
    L'écart à la moyenne des maxima mensuels recalculée ne dépasse pas 0,66 °C sur les 43 points × 12 mois.
  - La vraie moyenne des maxima journaliers est inférieure de 5,3 °C en moyenne à `T2M_MAX_AVG`. Exemple, Drapsaka
    en janvier : 10,1 °C contre 20,3 °C.
- **Exécuté** :
  - `tmax_c` est la moyenne, mois par mois, des maxima journaliers 2001–2025, calculée sur les séries journalières
    POWER (`nasa_power_daily_<point>.json`, 9 131 jours par point, aucune valeur manquante).
  - `tmin_c` est calculée de même sur les minima journaliers.
  - Le maximum absolu est conservé pour information (`tmax_abs_c`).
  - Seuils et formule W(T) inchangés.
- **Effet** :
  - Les alertes chaleur passent de 274 à 116 mois-points, et l'ensemble des alertes de 303 à 152.
  - Les tables calculées avec l'ancienne lecture sont archivées dans `Data/processed/archive/`, suffixe
    `_tmax_maximum_absolu_20261213`.
  - Les fichiers bruts précédents sont conservés.
  - Les nœuds WeatherZone et les relations SUBJECT_TO de Neo4j sont recalculés : celles du 2026-12-13, issues de
    l'ancienne lecture, sont remplacées après sauvegarde de la base.
  - Aucun résultat de modèle n'avait été produit avec l'ancienne lecture.
- **Limite** : la maille de MERRA-2 (environ 0,5° × 0,625°) ne résout pas l'altitude d'un col. La température d'un
  point de col est celle d'une maille d'altitude moyenne.
