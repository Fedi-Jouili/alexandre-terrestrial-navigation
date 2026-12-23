# B3 et B4 · Du graphe à la comparaison civile

## Mesure du coût de lecture

[profils.py](profils.py) restaure la sauvegarde privée A. Pour chaque couple scénario–requête, un nouveau processus Neo4j est lancé sur le volume de contrôle. La première lecture PROFILE est dite froide au niveau du processus. Le cache disque du système hôte reste possible. Les temps chauds sont les médianes des trois lectures suivantes. L’ordre des deux requêtes alterne par scénario. Le chronomètre inclut la consommation des enregistrements via le pilote. Les lectures sont la somme des DbHits des opérateurs. Les octets comptent les réponses reçues par Bolt, profil compris, sans conserver leur contenu. Ces valeurs ne représentent pas la taille d’un fichier CSV.

| Cas | Lignes | Lectures initiales → index | Froid en s | Chaud en s | Octets à chaud | Plan actif en base |
|---|---:|---:|---:|---:|---:|---|
| S1 | 112 787 | 1 490 478 → 1 587 545 | 6,422 → 5,448 | 4,236 → 4,213 | 19 250 113 → 19 250 052 | Initial |
| S2 | 624 | 364 587 → 8 741 | 1,172 → 1,149 | 0,130 → 0,076 | 114 507 → 114 370 | Index |
| S3 | 30 672 | 665 699 → 430 677 | 2,573 → 2,918 | 1,236 → 1,249 | 5 223 945 → 5 223 843 | Index |
| X1 | 276 | 361 105 → 3 865 | 1,285 → 1,047 | 0,119 → 0,052 | 55 875 → 55 738 | Index |

Les [32 relevés et plans](profils.csv) présentent des empreintes identiques par scénario après tri des réponses par identifiant d’étape. La décision privilégie les lectures logiques à résultat identique. Leur baisse vaut 97,6 % sur S2, 35,3 % sur S3 et 98,9 % sur X1. S3 ne présente aucun gain de latence constaté. S1 demande 6,5 % de lectures de plus avec l’index. [Le chargeur](../src/graphs/civil.py) conserve la requête générale sur S1 et les variantes hors base. L’index composé déjà présent est utilisé pour les trois autres cas de base. Aucune migration de schéma, mise en cache applicative ou modification des données n’a été nécessaire. Reprofiler en cas de changement marqué des volumes ou du moteur.

## Intégrité de la restauration

Le [contrôle détaillé](integrite_graphe.py) confronte chaque identifiant d’étape à ses extrémités, jours, heures, altitude, douze fractions sèches, cellule et valeurs de neige, puis la liste ordonnée de segments aux entrées originales. Le [reçu du clone](liens_clone.json) couvre **149 258 étapes, 76 257 segments par scénario cumulés et 31 891 164 positions de segments**, sans divergence ni référence manquante. Les effectifs actifs et complets concordent. La programmation dynamique retrouve pour les quatre mois les vecteurs, arcs, attentes et dates des 87 solutions, contrôlés aussi sur les listes Neo4j. S2 n’a aucun témoin et reste testé. Les [tests de A](../NIVEAU_A/creation.json) de double import et d’import interrompu restent valables pour le format d’import inchangé.

Les 673 objets Place sans relation appartiennent au socle historique. Parmi eux, 604 identifiants se retrouvent aussi dans le fichier géographique étendu. Ce recoupement n’implique pas leur import dans toutes les couches. Le [rapprochement des identifiants](motifs_isolement.csv) distingue les 629 absences de connexion historique listée des 44 lieux dont l’autre extrémité est hors du socle retenu. Aucune paire Pleiades à deux extrémités du socle ne touche un de ces 673 isolés. La présence d’un lieu dans une table ne lui crée pas de liaison. Ces explications portent sur les tables locales et ne qualifient pas le terrain.

## Accès et contrôle de l’interface

Le bouton **Comparer deux trajets civils** de l’accueil ouvre [la vue civile](http://127.0.0.1:8501/cartographie?vue=civil). L’onglet Transport civil de la page cartographique demeure accessible. La vue directe charge le comparateur sans exécuter les autres onglets. Le résultat enregistré de départ est identifié. Après soumission, la source Neo4j, l’arrivée admissible, la borne obtenue sans plafond par Dijkstra, l’exposition, l’attente, l’horizon et les ressources hors modèle sont regroupés avant la carte.

L’utilisateur peut lire les deux compositions, les compromis, les étapes ordonnées et les extrémités sans suivre des couleurs, puis télécharger les coordonnées ordonnées. Les deux graphiques sont nommés dans le DOM. Les tableaux HTML natifs ont une légende, des en-têtes et une zone de défilement ciblable. Les données variables sont échappées. Les scripts d’étiquetage ne lisent aucune valeur du formulaire.

Le [dernier parcours navigateur](navigation.json) vérifie l’activation du lien avec Entrée, la tabulation dans le formulaire, la soumission par Espace et l’arrivée par tabulation dans le premier tableau après ouverture de la section. Le pilote place le focus au début de certaines séquences. Cette vérification ciblée ne couvre pas toute la navigation séquentielle ni la restitution vocale. Les vues à 320, 420 et 1 440 pixels n’ont aucune exception ni débordement global observé. [Calcul](captures/calcul_clavier.png) · [Tableaux](captures/tableaux_clavier.png) · [Mobile](captures/direct_320.png).

Le premier essai a montré une clé Streamlit commune au conteneur et au graphique. Des clés distinctes ont corrigé ce conflit. Deux essais supplémentaires du pilote ont servi à distinguer focus, activation effective et tableau ouvert. Le [contrôle abouti](validation_interface.json) montre un retour nul et la restauration des réseaux. L’ancien incident de page absente n’a pas été reproduit. Les deux services RO étaient sains après le redémarrage du seul dashboard d’usage. La base d’usage n’a pas servi aux essais d’écriture.
