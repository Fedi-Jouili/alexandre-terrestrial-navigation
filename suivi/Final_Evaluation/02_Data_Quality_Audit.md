# 02 — Audit des données

## Points forts (vérifiés)
- **Provenance** : chaque observation historique porte sa citation (auteur, livre, chapitre) et un extrait
  vérifié mécaniquement dans le texte téléchargé. Exemples recontrôlés pendant l'audit :
  - Diodore 17.68, « on the fifth day », compté depuis l'Uxiane ;
  - Quinte-Curce 5.3.16–17 ;
  - Strabon 15.3.1, « four thousand two hundred stadia ».

  Dans le graphe, chaque relation documentaire porte un `source_id` (contrôle Q03 de la validation : 0 relation sans
  source).
- **Intégrité** : `tests/test_data.py::test_raw_files_match_logged_sha256` passe (216 fichiers bruts, SHA-256
  journalisées). Les fichiers bruts sont dans `Data/raw/`.
- **Climat** : le correctif N-19 est justifié et vérifié (E-climat). `T2M_MAX` (maximum absolu) et `T2M_MAX_AVG`
  (moyenne des maxima mensuels) ont été remplacés par la moyenne des maxima journaliers, recalculée sur
  43 × 9 131 jours sans valeur manquante. Les valeurs obtenues sont plausibles : Drapsaka, 10 °C en janvier et
  39 °C en juillet.
- **Distinction des natures** : observation historique (extrait), approximation moderne (climat, besoins OMS, OMAFRA,
  FAO, USDA) et paramètre de scénario (f, m, s) sont distingués dans les fichiers, le protocole et l'interface.
- **Contradictions entre sources** : elles sont conservées et non moyennées (54 comparaisons pour la résistance :
  17 contradictions, 8 concordances, 16 bornes compatibles, 13 bornes incompatibles).

## Faiblesses
| Point | Constat | Gravité |
|---|---|---|
| Granularité du réseau | Un arc couvre de 70 à 1 000 km. Le « déficit d'eau » mesure donc surtout l'absence de points d'eau **documentés**, pas un manque réel d'eau | P2 |
| Points non attestés | GED est un point de région (Pura non localisée) et HK4 un point d'échantillonnage. Les distances qui en dépendent sont arbitraires dans une large mesure (Gédrosie) | P2 |
| Autonomies | Les 4 jours d'eau viennent d'une seule marche (Siwa, Diodore 17.49) et les 30 jours de vivres d'une seule mention (Plutarque 15, d'après Douris). Elles sont généralisées à tous les cas | P2 |
| Besoins modernes | W(T) est extrapolé hors de la plage OMS (de 4,5 à 6 L entre 25 et 30 °C, extrapolé jusqu'à 25 L). L'hypothèse est déclarée mais non validée | P3 |
| Climat moderne | Il est utilisé comme contexte, avec la mention « approximation déclarée ». La maille ne résout pas les cols : HK2 et HK3, au-dessus de 4 000 m, donnent des températures de maille | P2 (déclaré) |
| Données manquantes | Armement et bêtes de somme sont absents des extraits ; c'est correctement signalé « non documenté » | P3 |
| Rapport v1 | Il cite Engels (1978), que le projet déclare **ne pas avoir consulté** | P2 |
| Doublons | 6 doublons signalés et retirés dans la matrice v2 (220 → 214) ; DUPLICATE_OF (40) dans le graphe | OK |
| Unités | Stade de 177,4 à 199,8 m (Smith) ; chénice 1,094 L ; conversions documentées dans `solver_parameters` | OK |

## Appréciation
La qualité documentaire est **nettement au-dessus du niveau attendu**. Elle sert cependant surtout au volet descriptif.
Les données qui alimenteraient une décision (distances de route, points d'eau, capacités) sont précisément celles
que les sources ne donnent pas, ce que le projet reconnaît lui-même.
