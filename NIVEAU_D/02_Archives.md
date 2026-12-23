# D1 · Trouver une démonstration ou sa version antérieure

[Ouvrir l’index interactif](index_archives.html) depuis la copie locale du projet. La recherche accepte un nom, un chemin, une empreinte ou un numéro de groupe. Le sélecteur limite la liste à une collection. La case « Copies identiques » conserve les fichiers dont au moins un autre exemplaire figure dans le catalogue. Le [CSV](index_archives.csv) fournit les mêmes renseignements pour une vérification automatisée.

## Parcours de lecture court

| Besoin | Point d’entrée | Antériorité ou limite |
|---|---|---|
| Présenter le dashboard actuel | [Guide de démonstration](../documentation/DASHBOARD_PRESENTATION_GUIDE.md) puis [complément du comparateur civil](03_Provenance.md) | Les anciennes captures reflètent leur propre version |
| Comparer les démonstrations | [Première démonstration](../suivi/Dashboard_Evaluation/11_Defense_Demonstration.md) et [démonstration révisée](../suivi/Dashboard_Evaluation_Final/07_Defense_Demonstration.md) | Rechercher « Defense_Demonstration » pour retrouver les deux ensemble |
| Comprendre l’évolution de la carte | [Révision cartographique](../suivi/Cartographie_Revision/README.md), [navigation B](../NIVEAU_B/05_Neo4j_Interface.md) et [captures D](navigation.json) | Les essais de navigation ont des environnements différents |
| Interpréter les calculs | [Index de référence B](../NIVEAU_B/index_versions.csv), [reproduction B](../NIVEAU_B/06_Reproduction.md) et [expériences C](../NIVEAU_C/01_Bilan_Niveau_C.md) | Une sensibilité ultérieure ne remplace pas le résultat gelé |
| Faire rejouer le cas minimal | [Procédure C4](../NIVEAU_C/05_Replication.md) | L’archive de réplication est autonome. Le catalogue complet est privé |

## Versions et doublons

Le [catalogue local](catalogue.png) réunit **1 032 pièces dans 29 collections**. Les regroupements couvrent les démonstrations, captures, sources sauvegardées, versions antérieures de calculs, validations, preuves et références nécessaires pour les retrouver. Le script conserve les chemins et ne déplace aucun fichier. Les archives ZIP et la sauvegarde de base sont identifiées comme des fichiers opaques. Aucun contenu privé n’est extrait par l’indexeur. Les liens relatifs supposent que l’index reste dans NIVEAU_D.

Sur ce périmètre, 266 pièces se répartissent en 118 groupes de contenus identiques. Pour 80 pièces, un seul fichier courant du catalogue partage la même empreinte. Le lien « Équivalent actuel » est alors proposé. Les autres cas ne reçoivent aucune attribution automatique. Deux contenus identiques peuvent avoir des rôles scientifiques distincts.

Le [contrôle R05](groupes_R05.csv) réexamine séparément les **86 groupes de l’audit**. Tous leurs membres ont été retrouvés. Les groupes 1, 50, 57, 60, 63 et 78 réunissent désormais des versions différentes. Dans chacun, une pièce active avait déjà changé avant D. Les [empreintes initiales de l’audit](../AUDIT_INDEPENDANT/evidence/empreintes.csv) et celles de [l’entrée en D](initial.json) permettent cette distinction. Les 80 autres groupes restent identiques. Le périmètre élargi du catalogue explique pourquoi les chiffres 118 et 86 ne sont pas directement comparables.

## Vérifications

[Le test du catalogue](navigation_index.json) a exercé la recherche des deux démonstrations, la sélection de la première, la réinitialisation et le filtre des 266 copies. Une première version laissait le sélecteur dépasser la largeur mobile. La mise en page vérifiée permet son utilisation à 320 pixels sans débordement global. Le contrôle final vérifie chaque destination des liens HTML, chaque taille et chaque SHA-256. Le [générateur](archives.py) et les [effectifs par famille](inventaire.json) sont conservés.
