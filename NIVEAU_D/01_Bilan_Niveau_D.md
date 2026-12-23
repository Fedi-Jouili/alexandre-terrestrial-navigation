# Niveau D · Bilan du 21 décembre 2026

Les trois actions du [plan indépendant](../AUDIT_INDEPENDANT/06_Plan_Correction_Amelioration.md) sont traitées dans le [périmètre annoncé](00_Perimetre.md). Le comparateur explique les coûts à la demande. La contrainte commune de trajet et de ressources est écartée faute d’observations suffisantes.

| Action | Résultat | Accès |
|---|---|---|
| D1 · Archives | Regroupement logique de 1 032 pièces dans 29 collections, avec recherches et liens vérifiés. Aucun déplacement des pièces | [Catalogue interactif](index_archives.html) · [Guide court](02_Archives.md) |
| D2 · Provenance | Nouvelle fiche par trajet, étape et jour de départ. Concordance des 87 témoins, 1 712 passages d’étapes et 44 459 occurrences de segments | [Ouvrir le comparateur local](http://127.0.0.1:8501/cartographie?vue=civil) · [Calcul expliqué](03_Provenance.md) |
| D3 · Ressources | Étude d’identifiabilité achevée. Les 172 haltes intermédiaires ont des disponibilités d’eau et de vivres inconnues | [Décision et preuves](04_Decision_ressources.md) |

## Utilisation

Sur le dashboard, ouvrir « Comparer deux trajets civils », puis activer « Expliquer le coût d’une étape ». La fiche est disponible sur les exemples enregistrés et après un calcul direct. Les tableaux des segments sont accessibles au clavier. Le moteur Docker local a été démarré pour les essais. Les deux services existants ont répondu, sans reconstruction ni réimport.

Le [catalogue](index_archives.html) s’ouvre directement dans un navigateur local. Il conserve les références vers le projet et des sauvegardes privées. Seuls les lots autonomes explicitement prévus pour un tiers sont destinés à une éventuelle transmission. Aucun envoi n’a été effectué.

## Point de vigilance pour la démonstration

Le [comptage en lecture seule](proprietes_base.json) montre que les **149 258 relations civiles de la base d’usage sont dépourvues de la propriété r.hours**. Les jours, références de maille et listes de segments sont renseignés. La fiche annonce la source du temps de marche et le recalcule sur les profils du graphe fin du même gel. Les jours et expositions des 87 parcours de référence sont retrouvés, y compris les attentes. La restitution ne donne pas de garantie sur les parcours jamais testés.

La correction en base relèverait d’une opération de maintenance distincte. Si elle devient nécessaire, comparer d’abord une restauration de contrôle à la base d’usage, puis valider les heures, les géométries et l’invariance des fronts avant toute migration. Aucune écriture Cypher n’a été effectuée dans cette mission.

## Vérifications et limites

- **D1.** Sur les 86 groupes de doublons historiques, 80 restent identiques. Les six différences de versions sont antérieures au niveau D. Les 1 117 destinations de liens du catalogue ont été vérifiées. Le filtre des copies, la recherche et l’affichage mobile ont été exercés.
- **D2.** Le [test navigateur](navigation.json) couvre la fiche enregistrée, un changement au clavier, le calcul direct et les largeurs 1 440, 420 et 320 pixels. [La suite ciblée](pytest.log) réussit avec **168 tests**, dont 22 nouveaux contrôles de provenance. Un test de livrables hors périmètre est explicitement écarté. Trois avertissements de dépréciation SWIG subsistent. Le nombre 168 est celui de la sélection exécutée et ne s’ajoute pas à l’ancienne suite de B.
- **Incident de validation.** Le [premier essai](pytest_premier_essai.log) avait 163 succès, cinq erreurs de préparation par refus d’accès au répertoire temporaire partagé et un signal natif Windows mentionnant pandas. Le second essai utilise un répertoire temporaire propre. Le signal n’a pas été reproduit. Sa cause reste indéterminée. La réussite du second passage ne prouve pas la disparition d’un éventuel incident intermittent.
- **D3.** Les six tables examinées ne permettent pas d’estimer les quantités disponibles aux haltes. L’incertitude sur le témoin [C1](../NIVEAU_C/02_Temoin_externe.md) et l’absence de réplication tierce [C4](../NIVEAU_C/05_Replication.md) demeurent. L’estimation de 17,80/20 après C reste une appréciation provisoire. Aucun gain de note automatique n’est appliqué.

## Intégrité et reprise

Les 2 746 empreintes héritées ont été vérifiées à l’entrée. **2 745 fichiers demeurent identiques.** Le seul fichier antérieur modifié est [le composant du comparateur](../dashboard/components/civil.py). Sa [version avant D](civil_avant_D.zip) est conservée et vérifiée contre l’empreinte initiale. Par conséquent, le contrôle historique C exécuté sur l’arbre courant signalerait l’intégration de ce composant. Pour contrôler l’état C à l’identique, utiliser une copie séparée avec sa version avant D. Pour l’état actif, utiliser le [contrôle D](controle_final.py) qui vérifie les deux versions. Aucun protocole, résultat scientifique ou dossier A, B ou C n’a été réécrit.

Depuis la racine du projet, cette commande vérifie les pièces de clôture sans solliciter Neo4j.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 NIVEAU_D/controle_final.py
```

Le [bilan de vérification](bilan_verifie.json) recense aussi les empreintes des cinq fichiers actifs du dashboard concernés. Sur une copie de recherche, [les tests](tests.py) nécessitent les services locaux pour les lectures du graphe. [Le contrôle des parcours](parcours.py) sans argument lit seulement les fichiers. Avec l’argument `neo4j`, il contrôle aussi les propriétés et géométries de la base. Les scripts de génération de preuves doivent être exécutés sur une copie distincte si l’on souhaite conserver les mesures et captures de cette session.
