# 6. Couplage Neo4j – solveurs (exécuté et testé)

1. **Connexion** : authentification par `.env`.
2. **Requêtes** : 5 requêtes (`networks.Q`).
3. **Données** : réseau, véhicule, étapes, zones, arcs (DEPARTS_FROM, ARRIVES_AT, CROSSES), contraintes
   (SUBJECT_TO → APPLIES_TO).
4. **Adaptation** : `vers_modele`, qui refuse les données invalides.
5. **Résolution** : étiquetage, PLNE, PL, grand M.
6. **Résultats** : itinéraire, front, duaux ou diagnostic d'infaisabilité.
7. **Comparaison** : deux scénarios dans le tableau de bord ; route calculée réécrite (NetRoute).

**Preuves** (`tests/test_coupling.py`, `dashboard/tests/test_dashboard.py`) :
- modèle Neo4j = modèle fichier pour les 19 réseaux ;
- valeurs manuelles retrouvées depuis Neo4j ;
- infaisabilité expliquée ;
- données invalides refusées ;
- absence de connexion signalée ;
- import idempotent ;
- modification dans Neo4j visible dans le tableau de bord ;
- NetRoute enregistrée.
