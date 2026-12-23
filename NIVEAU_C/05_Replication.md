# C4 · Réplication locale et contrôle par un tiers

**Essai local réussi. Réplication indépendante en attente.** Aucune exécution par un tiers n’a été fournie. Aucun envoi externe n’a été effectué.

## Ce que les lots contiennent

Les archives sont distinctes pour préserver l’aveugle de C1. [Les empreintes de diffusion](SHA256_lots.txt) sont fournies séparément. [Le générateur](lots.py) utilise une liste explicite de fichiers. Les empreintes vérifient l’intégrité des octets. Elles n’authentifient pas l’auteur d’un retour.

| Destinataire | Archive à remettre seule | Contenu en plus du manifeste SHA256SUMS |
|---|---|---|
| Codeur C1 | [C1_codage_aveugle.zip](C1_codage_aveugle.zip) | Consigne et deux grilles vierges, avec liens vers les sources |
| Réplicateur C4 | [C4_replication.zip](C4_replication.zip) | Données synthétiques, code original autonome, consigne, résultats attendus et formulaire vierge |

Les lots ne contiennent ni copie d’une édition, ni fichier géographique ou historique du projet, ni clé d’accès, ni identifiant personnel. L’accès aux sources publiques de C1 requiert leur consultation séparée. C4 fonctionne hors ligne. La date technique des entrées ZIP est fixée pour rendre la construction déterministe.

## Preuve mathématique sur le cas minimal

Dans [le cas synthétique](lot_minimal/cas.json), le départ est au jour 0 et le budget d’exposition vaut 150 centièmes de jour. L’attente est gratuite. L’arc A–T s’ouvre au jour 30. Le graphe orienté acyclique comporte exactement deux chemins.

| Chemin | Première arrivée possible | Exposition en centièmes | Conséquence |
|---|---:|---:|---|
| S–B–T | 1 + 3 = 4 | 1 × 0 + 3 × 100 = 300 | Budget dépassé à toutes les dates |
| S–A–T | max(2, 30) + 2 = 32 | 2 × 50 + 2 × 25 = 150 | Budget atteint exactement |

À l’horizon 35, l’optimum est (32, 150). Le témoin retenu part au jour 0, atteint A au jour 2, attend 28 jours et repart au jour 30. Des départs ultérieurs de S permettent le même couple. Le départ le plus précoce départage les horaires. À l’horizon 31, le premier chemin viole le budget et le second arrive trop tard. Le graphe reste connecté. L’infaisabilité porte sur la combinaison des deux plafonds.

## Contrôles exécutés

1. L’archive a été vérifiée puis extraite seule dans un répertoire temporaire initialement vide hors du dépôt. L’interpréteur système Windows 3.14.2 a exécuté `python -I -S -B repliquer.py` avec un environnement réduit, sans charger les paquets du projet. Le dossier n’a reçu aucun fichier supplémentaire.
2. [La programmation dynamique et l’énumération de tous les horaires](lot_minimal/repliquer.py) donnent les mêmes fronts et les mêmes solutions que [la référence](lot_minimal/attendu.json). Les fronts avant filtre valent (4, 300), (32, 150) à 35 jours et (4, 300) à 31 jours.
3. Un espace supplémentaire dans une copie temporaire de cas.json provoque l’arrêt attendu avant calcul. Les originaux sont conservés.
4. Un contrôle distinct dans l’environnement du projet a reconstruit l’ouverture au jour 30 par une fermeture du col synthétique pendant le premier mois. Le moteur de programmation dynamique du projet retrouve les deux fronts, les options retenues et les horaires. Le [journal](replication_locale.json) consigne les résultats.

Le service Docker local était arrêté. L’essai démontre l’autonomie de ce petit lot sous Windows, sans exécution Linux attestée. Le cas réduit ne couvre ni les données réelles, ni la génération des corridors, ni Neo4j, ni le dashboard.

## Acceptation d’une réplication indépendante

Transmettre le seul ZIP C4 et son empreinte par un canal autorisé. Demander le formulaire, l’environnement, la commande, le résultat brut et l’explication des deux chemins. Le tiers doit pouvoir vérifier le contenu depuis un dossier vierge, sans copie du dépôt. Avant acceptation, confronter le SHA-256, les dates, les deux horizons, le budget et l’explication de l’infaisabilité. Archiver aussi une divergence, un refus ou une impossibilité d’exécution. Une simple copie de la réponse de référence ne vaut pas réplication.
