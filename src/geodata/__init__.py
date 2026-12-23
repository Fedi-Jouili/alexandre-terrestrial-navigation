"""Données de l'extension géographique : collecte, harmonisation, statuts d'incertitude, préparation Neo4j.

- collecte   : téléchargement journalisé, reprenable et vérifié (SHA-256, format, doublons) vers Data/raw/ ;
- zone       : zone d'étude (espace de l'empire d'Alexandre), découpage ouest / centre / est, périodes ;
- harmonise  : lecture des sources brutes et production des jeux harmonisés de Data/processed/geo/ ;
- textes     : observations antiques de distances et de durées, vérifiées dans les textes téléchargés ;
- neo4j_geo  : fichiers d'import (non importés) et contrôles d'identifiants et de relations.

Aucune donnée n'est inventée : une valeur absente reste absente et reçoit le statut « inconnue ».
"""
