# Niveau C · Bilan des travaux locaux du 21 décembre 2026

**La génération des candidats peut inverser le verdict de faisabilité de S2. Le choix sous incertitude dépend fortement du budget.** Les analyses du réseau et du climat sont terminées sur le périmètre fixé. La validation externe reste ouverte. Le témoin documentaire est ambigu et aucune des deux pièces tierces n’est disponible.

Le [plan de l’audit](../AUDIT_INDEPENDANT/06_Plan_Correction_Amelioration.md) et le [protocole prospectif C](00_Protocole_C.md) fixent le périmètre. Les expériences C sont séparées des résultats de référence. L’empreinte du protocole atteste son contenu local. Aucun service d’horodatage externe n’est intervenu.

| Action | Verdict | Preuve déterminante |
|---|---|---|
| [C1 · Témoin civil](02_Temoin_externe.md) | Non concluant, codage tiers absent | 52,113 km prédits avant consultation. Deux lectures locales de l’[Itinéraire, p. 9](https://zadborda.com/wp-content/uploads/2023/11/Itinerarium-Burd.pdf#page=9) conduisent à 11,97 % et 16,16 % d’écart autour du seuil de 15 %. Aucune distance retenue |
| [C2 · Connexité](03_Connectivite.md) | Expérience achevée sur quatre emprises | 7 809 paires proposées sur terre accessible. En S2, 55 puis 76 lieux accessibles sur 78. Une seule des deux liaisons qui franchissent la coupure respecte le plafond entre haltes |
| [C3 · Stabilité](04_Stabilite.md) | Validation interne terminée | 87 couples reproduits et 448 000 comparaisons recomptées. Sur les demandes ayant au moins un choix, changement dans 14,00 % des cas indépendants et 13,31 % par blocs |
| [C4 · Réplication](05_Replication.md) | Essai local réussi, retour tiers absent | Même optimum au jour 32 par deux méthodes autonomes et par le solveur du projet. Infaisabilité expliquée à 31 jours. Altération détectée |

## Décisions scientifiques

1. Conserver la conclusion initiale de S2 sur son réseau gelé. Avec la variante, l’arrivée la plus précoce est au jour 29 dans les quatre mois, avec passage obligé par une hypothèse de 228,46 km de Tell Tendy à Tepe Suruvan. La sensibilité au voisinage est démontrée. La réalité historique et matérielle du passage demeure inconnue.
2. Présenter les résultats climatiques par budget et par région. Le désaccord sec/humide entre produits passe de 204 à 186 sur 2 640 comparaisons hors zone. La correction augmente l’écart absolu moyen à l’ouest. Au budget de 25 %, les changements de choix augmentent de 30,10 % à 39,77 % avec les blocs, à rebours du taux global. Les calculs portent sur les menus archivés.
3. Maintenir le verdict non concluant de C1 sans sélection d’une nouvelle route. Préserver l’aveugle du lecteur. L’auto-vérification de C4 établit la cohérence du lot synthétique sous Windows. La preuve d’une réplication indépendante reste à obtenir.

## Conditions de clôture et priorités

| Priorité | Action restante | Dépendance | Effort indicatif | Critère d’acceptation |
|---|---|---|---|---|
| 1 | Faire coder le témoin à l’aveugle | Lecteur indépendant disposant des éditions | 0,5 à 1 jour de lecture et de confrontation | Deux grilles motivées, variantes et éventuelle impossibilité consignées |
| 1, en parallèle | Faire rejouer le cas minimal | Réplicateur indépendant avec Python standard | 1 à 2 heures | Empreintes, commande, sortie et preuve des deux contraintes |
| 2 | Consigner les retours dans un complément daté | Fiches reçues, y compris les désaccords | 0,5 jour | Traçabilité des écarts et maintien du présent état de référence |

Ces estimations concernent le travail restant sur des lots déjà préparés. Aucun envoi extérieur n’a eu lieu. Confier uniquement [le lot aveugle C1](C1_codage_aveugle.zip) au lecteur et [le lot minimal C4](C4_replication.zip) au réplicateur, avec [leurs empreintes](SHA256_lots.txt). Ce bilan révèle la prédiction. Aucun travail de niveau D n’est lancé.

## Contrôles et reproduction

Le [registre](registre_C.csv), les [20 tests ciblés](tests_C.txt) et le [bilan vérifié](bilan_verifie.json) récapitulent l’état local. Le contrôle compare les 2 686 empreintes de l’[état initial](initial.json), vérifie les pièces C, les lots et les totaux, puis recompte les décisions à partir des deux matrices de tirages. Le niveau C est contenu dans ce dossier. Les 458 tests et la couverture consignés en B restent des mesures antérieures. Aucune nouvelle campagne de tests globale, Neo4j ou dashboard n’a été menée ici.

Depuis la racine du projet sous PowerShell, les deux commandes suivantes vérifient l’état présent sans recalculer les expériences.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 NIVEAU_C/test_niveau_c.py
.\.venv\Scripts\python.exe -B -X utf8 NIVEAU_C/controle_final.py
```

Pour reproduire les calculs coûteux, utiliser une copie de travail distincte avec les données locales autorisées et les dépendances du projet. Les scripts [connectivite.py](connectivite.py) puis [diagnostic.py](diagnostic.py) régénèrent C2. [stabilite.py](stabilite.py) puis [contre_calcul.py](contre_calcul.py) régénèrent C3. [lots.py](lots.py) reconstruit les archives et rejoue le contrôle local. La prévision C1 et l’état initial sont des enregistrements uniques. Ne pas les réinitialiser lors d’une vérification. Les deux ZIP de diffusion n’exigent aucune copie du projet.

L’[estimation académique provisoire](06_Evaluation.md) s’établit à **17,80/20**, contre 17,65 après B. Les apports retenus sont la caractérisation de la coupure et la qualité du protocole. Aucun point ne dépend d’une validation tierce supposée.
