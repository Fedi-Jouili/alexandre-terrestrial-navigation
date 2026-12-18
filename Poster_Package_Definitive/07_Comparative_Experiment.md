# 7. Expérience comparative A/B/C (protocole figé, SHA-256 `5f969af6b8c0f660…`)

| Configuration | Le solveur reçoit | Source |
|---|---|---|
| A | topologie, distances, véhicule, ressources ; **sans** contraintes saisonnières SUBJECT_TO | fichiers |
| B | toutes les informations | fichiers JSON |
| C | toutes les informations | Neo4j (Cypher) |

**Résultats** (76 cas : 19 réseaux × 4 mois) :
- **B contre C** :
  - données identiques 76/76 ;
  - solutions identiques 76/76 ;
  - extraction médiane : 230.7 ms par Cypher, contre 0.8 ms depuis un
    fichier.
- **A contre B** :
  - 72 plans A annoncés faisables, dont **11 irréalisables** sous les
    vraies contraintes ;
  - 14 arcs fermés empruntés ; retard maximal de 14 jours ;
  - 4 de ces plans comptent aussi des jours sans vivres ;
  - hors NET-INCOMPATIBLE (fermeture permanente, ignorée aussi par A : un plan irréalisable chaque mois), plans
    irréalisables : 7/17 au départ de janvier,
    0/51 en avril, juillet ou octobre ;
  - 4 cas où A annonce un plan alors que B prouve qu'il n'en existe aucun.
- **Contrôle PLNE sur B** (SCIP, limite de 120 s) :
  - conclue dans 58 cas sur 76 (50 optimums,
    8 infaisabilités prouvées) ;
  - étiquetage = PLNE dans 58/58 de ces cas (0 désaccord) ;
  - 18 cas non conclus, rapportés tels quels ; repris hors protocole : étiquetage confirmé dans
    19/19 des cas repris (exhaustif ≤ 1 000 000 d'états, PLNE ≤ 600 s).
- Les temps ont été mesurés sur une machine chargée : ils sont indicatifs.

**Mise à jour dynamique** (NET-DYN) : 7/7 contrôles. Itinéraires successifs :
[['avant', 6, ['d1', 'd2']], ['après modification', 10, ['d3', 'd4']], ['après restauration', 6, ['d1', 'd2']]].

**Interprétation.** L'information portée par le graphe change la décision : sans elle, des plans sont faux. Le
support Neo4j ne change pas l'optimum et ralentit l'extraction. Son apport est l'intégration typée des contraintes,
la provenance et la mise à jour sans code. Neo4j n'est pas un solveur.
