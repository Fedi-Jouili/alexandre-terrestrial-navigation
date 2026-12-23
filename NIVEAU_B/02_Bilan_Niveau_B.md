# Niveau B · Verdict du 21 décembre 2026

**Les chantiers B1 à B6 sont terminés.** Le projet permet une démonstration locale et une interprétation plus précise des choix civils. Les résultats quantifient la sensibilité des modèles et du classement documentaire. Une généralisation à d’autres régions ou à une marche historique réelle reste à établir.

La suite complète donne **458 tests réussis**, aucun échec, aucune omission et trois avertissements de dépréciation SWIG. Les [résultats de contrôle](bilan_verifie.json), le [registre actualisé](04_Registre_Problemes.csv) et [l’index des versions](index_versions.csv) accompagnent ce bilan.

## Résultats qui changent l’interprétation

**1. Une journée nominale ne garantit pas sept heures de marche au maximum.** Le trajet rapide S1 de juillet passe de 98 jours nominaux à 114 jours si l’on plafonne chaque étape sur le tracé initial. En recherchant à nouveau le trajet sous cette règle, le meilleur temps devient **107 jours**. Deux méthodes le confirment. Le calendrier journalier change le couple de résultats dans 33 des 77 comparaisons où les deux variantes sont réalisables et rend une autre demande infaisable. Les variantes de station et d’altitude modifient des fermetures sans modifier les choix aux budgets étudiés. [Détail B1](03_Sensibilite_Civile.md)

**2. Le bénéfice du tracé dépend de la marge de temps.** En gardant les autres libertés disponibles, le tracé libre améliore 6 couples et rend une demande supplémentaire réalisable parmi 112. Les 87 vecteurs de base sont retrouvés. Chacun possède au moins deux séquences d’étapes optimales dans le graphe non élagué. Dans 76 paires construites, même les segments fins diffèrent. Le choix d’un représentant unique ne suffit donc pas à établir une route unique. [Protocole préalable](00_Protocole_B1_B2.md) · [Témoins alternatifs](doubles_temoins.csv)

**3. La requête la plus adaptée dépend du scénario.** L’accès indexé réduit les lectures logiques sur S2, S3 et X1. La requête initiale est maintenue pour S1. Le temps médian à chaud s’améliore nettement sur S2 et X1. Il reste légèrement supérieur sur S3. Aucun écart n’est relevé sur 149 258 étapes et 31 891 164 positions de segments. [Mesures B3](05_Neo4j_Interface.md)

**4. La décision civile est directement accessible.** Depuis l’accueil, [Comparer deux trajets civils](http://127.0.0.1:8501/cartographie?vue=civil) expose le choix, la borne, l’attente et les limites. Le parcours d’activation au clavier, le calcul Neo4j, les cinq tableaux et les deux noms de graphique sont vérifiés. Aucun débordement global n’a été observé à 320, 420 ou 1 440 pixels. Le contrôle reste ciblé sur cette vue. [Mesures B4](navigation.json)

**5. La reproduction locale progresse.** Les 17 localisateurs de carnet fonctionnent dans une copie renommée. Les carnets 14 et 17 y ont été exécutés intégralement. Les sorties d’origine n’ont pas changé. Les profils de calcul, des carnets, de validation et de l’image sont distincts. Une variante hors ligne avec wrapt 2.5.2 a été vérifiée car la version locale 2.6.0.dev1 manque au cache. Deux sorties historiques, dans les carnets 01 et 02, contiennent encore un chemin de poste. [Mode opératoire B5](06_Reproduction.md)

**6. Certaines conclusions sont stables et d’autres dépendent des hypothèses.** L’ordre des méthodes E1 se conserve par graine. L’association négative entre nombre de chemins et score I0_PE_aR1 reste observée dans les modèles testés d’E2. Les échecs ABC représentent 6 annonces sur 48 dans les réseaux générés et 5 sur 24 dans les exemples pédagogiques. Neuf des 88 perturbations documentaires changent le premier rang moyen. [Analyse B6](07_Stabilite_Statistique.md)

## État des problèmes et des contrôles

| Indicateur | Après A | Après B |
|---|---:|---:|
| P0 restant | 0 | 0 |
| P1 encore à considérer | 15 | 15 |
| Corrigés et vérifiés, sur 46 | 17 | 23 |
| Partiellement corrigés | 7 | 10 |
| Limitations assumées | 12 | 13 |
| Non résolus sans traitement | 10 | 0 |
| Tests réussis | 439 | 458 |
| Lignes atteintes sous pytest | 10 700 / 21 184 | 10 804 / 21 280 |
| Couverture indicative | 50,51 % | 50,77 % |
| [Évaluation indicative](08_Evaluation.md) | 17,10 / 20 | 17,65 / 20 |

Les 23 fiches visées par B comptent 9 corrections vérifiées, dont 3 déjà vérifiées en A, 6 interventions partielles et 8 limites assumées. Les 23 autres fiches conservent leur statut A. **Sur l’ensemble, 23 fiches restent partielles ou limitées**, dont 15 de priorité P1. La mise en évidence d’une limite explique son passage dans une autre catégorie sans effacer le risque. Les problèmes de durée, d’origine des données et de reproductibilité complète restent centraux.

La [suite complète](pytest.log) a été exécutée sur une restauration neuve de Neo4j. Les [19 nouveaux cas](../tests/test_niveau_b.py) confrontent entre autres les changements de mois à une boucle journalière, les huit régimes de liberté à une énumération indépendante et les agrégats à des exemples calculables à la main. La [couverture](couverture.csv) mesure les lignes atteintes dans le processus pytest selon la méthode A. Les calculs de sensibilité et les essais navigateur restent hors de ce pourcentage.

## Ce qui est conservé

L’[état de départ](etat_initial.json) porte sur 2 582 fichiers et concorde avec la remise A. La [vérification finale](integrite.json) identifie 26 changements de fichiers existants, dont les 17 carnets. Elle ne relève aucune altération des fichiers protégés de l’audit, du niveau A, des données, des résultats, des expériences ni du suivi. Les fichiers créés pour B sont comptés séparément.

Les limites de diffusion, les versions V2 introuvables, les quatre traductions seules, l’absence de validation extérieure et les biais géographiques demeurent. Aucun réseau n’a été artificiellement connecté. Aucun commit ni push n’a été réalisé. Le niveau C n’est pas engagé.
