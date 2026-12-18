# Protocole — valeur ajoutée du couplage graphe de connaissances – solveurs, et banc d'essai complémentaire

Figé le 2026-12-16, après un calibrage exploratoire (4 réseaux, 2 mois, 1,4 s ; vérification des temps seulement)
et AVANT les calculs confirmatoires. Empreinte : `experiments/PROTOCOL_couplage_ABC_SHA256.txt`.
Tous les réseaux sont abstraits (aucun lieu réel) : `src/logistics/networks.py`, fichiers `Data/experimental/networks/`.

## 1. Question
Qu'apporte, à la décision, le fait que le solveur reçoive les contraintes du graphe de connaissances ? On
distingue l'effet de l'**information** (A contre B) de l'effet du **support** Neo4j (B contre C).

## 2. Configurations
- **A** — informations incomplètes : fichiers JSON ; les contraintes saisonnières SUBJECT_TO (neige, fermeture)
  sont ignorées. La topologie, les distances, le véhicule et les ressources aux étapes sont connus.
- **B** — informations complètes, fichiers JSON.
- **C** — informations complètes, extraites de Neo4j par Cypher (`networks.lire_neo4j`, 5 requêtes).

Le même solveur et les mêmes paramètres sont utilisés dans les trois cas.

## 3. Instances et scénarios (fixés)
- **Réseaux** : les 19 réseaux du manifeste, soit 7 pédagogiques et 12 générés (8, 12, 16 et 20 nœuds ; graines
  1000·n + i, i = 1, 2, 3).
- **Mois de départ** : 1, 4, 7 et 10 (hiver, printemps, été, automne), soit 76 cas.
- **Paramètres** : f = 1, m = 1, s = 0,5, ressources « inconnu » absentes, colonne avec bagages, attente permise,
  ε = ∞, horizon du réseau.
- **Méthode principale** : étiquetage. **Contrôle** : PLNE (SCIP, limite de 120 s) sur B.

## 4. Mesures
- **B contre C** :
  - égalité des données adaptées (Reseau et Besoins) ;
  - égalité des solutions (faisabilité, arrivée, déficit, arcs) ;
  - temps d'extraction (fichier, Cypher) et de résolution.
- **A contre B** :
  - faisabilité annoncée par A ;
  - plan de A **rejoué** sous les contraintes de B, d'où : réalisable (aucune fermeture violée, aucun jour sans
    vivres, horizon et budget respectés), nombre de violations, retard (arrivée réelle − annoncée) ;
  - plan identique à celui de B.
- **Étiquetage contre PLNE** sur B : égalité (arrivée, déficit) ; temps.

## 5. Critères de lecture, fixés à l'avance
- **H-BC** : données et solutions B et C identiques dans 100 % des cas ; tout écart est un défaut à rapporter.
- **H-AB** : aucune valeur cible. On rapporte la proportion de plans A irréalisables, par saison et par réseau.
  Résultat attendu : 0 en été (aucune contrainte saisonnière active), des plans irréalisables en hiver.
- **Temps** : rapportés, sans critère. Le support Neo4j n'est pas censé accélérer le solveur.

## 6. Mise à jour dynamique (réseau isolé NET-DYN)
Les étapes sont les suivantes : avant, puis ajout d'une fermeture sur d1 toute l'année dans Neo4j (provenance
écrite sur la contrainte, version du réseau incrémentée), puis restauration. Contrôles :
1. modification enregistrée ;
2. Cypher récupère la nouvelle version ;
3. le modèle reçoit la fermeture ;
4. le solveur évite d1 ;
5. le résultat change ;
6. le tableau de bord recalcule (test AppTest séparé) ;
7. la provenance est lisible ;
8. la restauration rend le résultat initial.

## 7. Banc d'essai complémentaire (exactitude et passage à l'échelle)
- **Réseaux en couches générés** (`networks.genere`, non importés dans Neo4j) : n ∈ {6, 10, 14, 18, 22}, 10 graines
  par taille (graine 50 000 + 100·n + k), mois 1 et 7, soit 100 cas.
- **Méthodes** :
  - étiquetage ;
  - PLNE espace-temps (SCIP, limite de 120 s) ;
  - explorateur exhaustif des états **sans dominance** (`model.exhaustif`), plafonné à 400 000 états. Au-delà,
    le résultat est « non exécuté (plafond) » ; ce n'est jamais une exclusion silencieuse.
- **Dépôts** : chaînes de K ∈ {4, 6, 8, 10, 12} arcs, 10 graines par taille (graine 70 000 + 100·K + k).
  - PL (GLOP) contre PL écrit sous forme matricielle et son dual (HiGHS) : dualité forte, écarts complémentaires ;
  - grand M (SCIP, ε-contrainte sur le nombre de dépôts) contre énumération de tous les sous-ensembles.
- **Mesures** : concordance des solutions, faisabilité, temps, nombre d'états ou de variables, effet de la taille.

Aucune instance n'est retirée après coup. Les instances non résolues dans la limite sont rapportées.
