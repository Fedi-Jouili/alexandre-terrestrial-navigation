# Notice des preuves de l’audit

Ces fichiers permettent de contrôler le [diagnostic](../02_Diagnostic_Complet.md) et le [registre](../04_Registre_Problemes.csv) sans relancer les expériences. Sauf indication contraire, un nom de preuve dans le registre désigne un fichier de ce dossier. Les chemins de code et numéros de ligne sont relatifs à la copie de RO examinée. Les chiffres décimaux des fichiers de calcul utilisent un point. Les fichiers Markdown emploient la convention française.

## Périmètre et intégrité

- [Inventaire](inventaire.json), [2 377 empreintes](empreintes.csv), [état Git et archive](git.json), [environnement](environnement.json), [diffusion](diffusion.json). Le périmètre des empreintes est défini dans `inventaire.py`. Il écarte les productions exclues par la consigne, le dossier d’audit, Git, liens symboliques, environnements locaux, caches, archives, données et sauvegardes techniques de la base ainsi que le fichier de secrets. Les volumes de certains dossiers sont comptés séparément.
- Les relevés [avant interruption](fin.json) et [après reprise](fin_reprise.json) comparent les fichiers actifs au même état initial. Aucun ajout, retrait ou changement de contenu n’a été trouvé dans ce périmètre. La comparaison ne permet pas de conclure sur les éléments exclus.
- Les contre-exemples sont des **instances synthétiques** confinées à l’audit. Les expériences archivées et les protocoles restent inchangés. Les scripts décrivent la méthode. Les pilotes d’intégration dépendent de services et de ressources locales. Ils ne sont pas nécessaires pour consulter les preuves.

## Où vérifier un constat

| Objet | Pièces principales et lecture |
|---|---|
| Données et géographie | [Fichiers](fichiers_donnees.csv), [champs](champs.csv), [tables](tables.json), [données](donnees.json), [couches](spatial.csv), [cohérence](coherence.json). Séparer la présence d’un fichier, l’égalité d’empreinte et la validité d’une valeur. |
| Petits modèles et cas limites | [Contre-tests](contre_tests.json), [autres solveurs](autres_solveurs.json), [100 graphes M1](m1.csv) et [dépôts](depots.csv). Les scripts `contre_tests.py` et `complements.py` permettent de lire les entrées construites. |
| Réseaux et solutions | [Topologie](terrain.json), [sélection S2](coupure.json), [oracles](oracles_geo.json), [non-redondance](proportions.json). La première tentative de masque non aligné est consignée dans la preuve S2. Le test pertinent respecte l’alignement du protocole. |
| Durées et paramètres | [87 témoins](heures_87.csv) et [résumé horaire](horaires.json), [240 écarts appariés](sensibilite.csv) et [résumé des effets](sensibilite.json). Le script `sensibilite.py` conserve le numéro de ligne du fichier de comparaison. Une cellule vide pour une paire infaisable signifie que la différence n’est pas définie. |
| Expériences et gels | [Contrôles statistiques](statistiques.json), [recoupements](analyses.json), [empreintes de protocoles](gels.json) et [cinq écarts](historique_gel.csv). Les comparaisons numériques et les vérifications d’empreinte répondent à des questions distinctes. |
| Neo4j | [Requêtes](requetes.json), [lecture de la base](base_reelle.json), [état après contrôles](base_apres.json) et [intégration isolée](isolation.json). Les essais d’écriture visent les clones. |
| Interface | [Navigation](navigation.json), [captures](captures/), [commandes du clone](commandes.json), [lignes d’action](actions.csv), [bilan](interactions.json), [diagnostic du lien direct](detail_decision.json). Les variations de contrôle ne certifient pas le résultat de tous les calculs sous-jacents. |
| Tests et code | [Journal pytest](pytest.log), [couverture indicative](couverture.csv), [statique](statique.json), [dépendances](dependances.csv), [carnets](carnets.csv) et [cellules](cellules.csv). Les 17 carnets ont été inspectés sans réexécution globale. La mesure par lignes concerne le processus instrumenté et exclut les actions du navigateur. |

## Essais interrompus et interprétation des traces

Un changement de port lors du redémarrage a interrompu une [première tentative](premiere_tentative.json). La [tentative suivante](tentative_1797718710406444800.json) comparait encore l’adresse dynamique. Le contrôle qui aboutit dans `isolation.json` compare les contenus. Dans le [clone des commandes](isolation_commandes.json), la sauvegarde volontaire d’une route ajoute un nœud et trois relations. L’égalité globale après interface est donc fausse, les empreintes des réseaux restaurés concordent. Les deux clones sont arrêtés. Les relevés de la base du projet datent de la phase connectée.

Après interruption, Docker était indisponible. Les [14 contrôles repris](filtres_verifies.json) ont utilisé une [session locale](session_locale.json) en mode fichiers. La [première trace](filtres.json) est conservée malgré un défaut de retour d’état du pilote. Les deux contrôles dont l’effet reste indéterminé figurent dans `interactions.json`. Les neuf boutons sont comptés à part.

Le champ historique `exceptions` cumule deux signaux. Les traces [du premier contrôle](exception_ui.json) et [des journaux](incidents.json) ne suffisent pas à les attribuer. La [session différentielle](session_detail.json) distingue les dialogues « Page not found » des éléments Streamlit `stException` et teste les deux voies d’accès à Décision. Cette reprise sans écriture ne reproduit pas la sauvegarde du clone.

## Contrôle final

`verification_finale.py` consolide les traces dans `actions.csv` et `interactions.json` puis vérifie les structures, liens locaux, images, décomptes et somme du barème. Il écrit `verification_finale.json` avec les empreintes des sept livrables. Ce contrôle interne n’effectue aucune requête en base et ne réexécute ni les solveurs, ni les benchmarks, ni les 404 tests.
