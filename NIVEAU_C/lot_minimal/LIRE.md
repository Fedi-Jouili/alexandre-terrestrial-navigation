# Réplication C4 · Deux chemins et une ouverture saisonnière

Cette expérience synthétique est autonome. Elle demande Python 3.9 ou plus récent, sans installation de dépendances. Ne récupérez aucun fichier du projet. Conservez le ZIP et ses empreintes.

1. Calculez le SHA-256 du ZIP et comparez-le à celui reçu séparément. Sous Windows, utilisez `Get-FileHash -Algorithm SHA256 -LiteralPath .\C4_replication.zip`. Sous Linux, utilisez `sha256sum C4_replication.zip`.
2. Extrayez ce seul ZIP dans un nouveau dossier vide. Travaillez hors connexion si possible. Les cinq lignes de SHA256SUMS donnent les empreintes attendues des éléments extraits. Ne modifiez aucun original.
3. À partir de cas.json, dessinez les quatre arcs dirigés. Le départ a lieu au jour 0. L’attente est gratuite à chaque sommet. Un arc peut être emprunté à partir du jour indiqué, limite incluse. Ajoutez sa durée entière à la date de départ et son produit jours × sec_pct à l’exposition en centièmes de jour. Une arrivée est admissible si sa date et son exposition restent chacune inférieures ou égales à leur plafond. Minimisez la date, puis l’exposition, puis la liste des départs et identifiants.
4. Établissez les deux résultats avant de consulter attendu.json. Indiquez les départs, l’attente et les ressources consommées. Expliquez le cas irréalisable en examinant chacun des chemins.
5. Depuis le dossier extrait, exécutez `python -I -S -B repliquer.py`. Le programme vérifie SHA256SUMS, confronte programmation dynamique et énumération des horaires, puis compare au fichier de référence. Les couples du front sont calculés avant application du budget. Une valeur `null` signale l’absence de solution admissible.
6. Sur une copie de retour.csv hors du dossier, consignez l’environnement, votre explication, les empreintes et tout écart ou arrêt. Un pseudonyme suffit. Renvoyez la fiche et la sortie du programme à la personne qui vous a remis le ZIP. Signalez une éventuelle participation au projet.

Le contrôle porte sur le calcul de décision avec attente et budget. Il ne dépend d’aucune carte, source historique ou base privée.
