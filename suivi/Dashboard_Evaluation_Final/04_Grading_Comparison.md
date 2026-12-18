# 4. Notation : avant et après les corrections

**Barème** : exactement celui du premier audit. **Note initiale** : 12,25/20.

La nouvelle note ne tient compte que des corrections **réalisées et vérifiées** : dans le navigateur, par les tests, ou
par l'absence de modification des résultats.

## 4.1 Limites de cette auto-évaluation (à lire avant la note)

- **Biais d'auteur.** Le même agent a écrit l'audit, corrigé le code et réévalué. Il connaît les défauts qu'il a
  corrigés, mais il est mal placé pour trouver ceux qu'il n'a pas vus. Un correcteur externe peut découvrir d'autres
  défauts.
- **Biais de conception.** Les tests ajoutés verrouillent les défauts connus, pas les inconnus.
- **Conditions de démonstration non vérifiées.** Vidéoprojecteur réel, écran tactile et daltonisme n'ont pas été testés.
- **Ce que l'interface ne peut pas corriger.** La note de conformité dépend de choix de modélisation (vitesse,
  ordonnancement, réglementation) que la mission demandait de ne pas reprendre.
- **Recommandation.** Faire relire l'application par une personne qui ne connaît pas le projet, avant la soutenance.

## 4.2 Barème détaillé

| Critère | Max | Avant | Après | Justification de l'écart (preuves) | Points encore perdus |
|---|---:|---:|---:|---|---|
| Conformité aux consignes du professeur | 4 | 2,5 | **3** | Accueil et Conclusions répondent à la problématique (D-01) ; correspondance Ship/Port/Regulation montrée (D-09) ; alertes du plan (synthèse) | −1 : ni ordonnancement, ni vitesse comme décision, réglementation physique et non juridique, routes calculées jamais sur une carte réelle (choix justifié mais visible) |
| Qualité des modèles de RO | 3 | 2 | **2,75** | M1, front, M2 et M3 formulés, avec ensembles, variables, objectif, contraintes, méthode, résultats recalculés et limites (D-05) | −0,25 : incertitude et sensibilité toujours traitées hors des réseaux de navigation |
| Couplage Neo4j–Cypher–solveurs | 3 | 2 | **2,75** | Contraintes conservées par réseau (D-02) ; de la requête aux paramètres (D-09) ; contraintes actives et informatives distinguées (D-26) ; instance identifiable (D-12) | −0,25 : seuls 2 types de contraintes sur 5 agissent sur le modèle ; apport propre de Neo4j qualitatif |
| Utilité réelle pour l'aide à la décision | 3 | 1,5 | **2,25** | Plus aucun résultat faux sur les parcours de l'audit (D-02, D-03, D-06, D-07, D-16) ; synthèse pour la décision (plan, contraintes, alertes, alternative et coût) ; lecture des compromis | −0,75 : objectif lexicographique fixe (ε seulement), pas de pondération libre ; réseaux abstraits et petits ; recommandation fondée sur la seule priorité à la durée |
| Cartographie et visualisations scientifiques | 2 | 1,25 | **1,75** | Clic → fiche (D-08 ; premier clic après chargement parfois perdu : 6 sur 8) ; carte pleine largeur (D-11) ; légende (D-14) ; attente et arcs fermés visibles (D-15) ; schéma Neo4j lisible ; carte Logistique lisible ; graphique des compromis correct (D-07) | −0,25 : marqueurs qui se recouvrent presque ; surcharge possible avec deux barres de couleur (D-27) |
| Interactivité et ergonomie | 2 | 1 | **1,5** | Toutes les pages du sujet visibles (D-04) ; PLNE sur demande avec indicateur (D-13) ; contrastes (D-36) ; formats (D-29) ; libellés français (D-28) | −0,5 : menu de 18 entrées qui défile sur un petit écran ; pages complémentaires très longues (D-23) ; contrôle PLNE de 40 s par scénario sur les grands réseaux |
| Validation et fiabilité des résultats | 2 | 1,5 | **1,75** | 45 tests ajoutés (statuts, parcours d'interface, valeurs absentes, Pareto, applicabilité, clic) ; validation navigateur des parcours de l'audit ; résultats, données et protocoles intacts | −0,25 : les tests d'interface ne couvrent pas un vrai navigateur (le clic est validé à part, dans `evidence/`) |
| Qualité pédagogique | 1 | 0,5 | **0,75** | Récit cohérent : une problématique, un parcours, une réponse ; modèles expliqués | −0,25 : pages encore denses ; pages complémentaires longues |
| **Total** | **20** | **12,25** | **16,5** | | |

## 4.3 Notes distinctes (sur 20)

| Dimension | Avant | Après | Raison principale |
|---|---:|---:|---|
| Qualité scientifique du tableau de bord | 13 | **16** | Modèles formulés ; statuts de résolution exacts ; aucune interprétation erronée sur les parcours vérifiés ; une seule matrice (v2) |
| Qualité informatique et fonctionnelle | 12 | **16** | Défauts d'état de widget et de statut corrigés et testés ; clic fiable ; PLNE sur demande ; instance Docker identifiable ; 45 tests de plus |
| Design et expérience utilisateur | 11 | **14,5** | Navigation par le sujet, carte pleine largeur, contrastes, formats ; menu et pages complémentaires encore longs |
| Conformité aux attentes du professeur | 11 | **15** | Récit aligné sur le sujet ; concepts du sujet montrés ; manques de modélisation inchangés (vitesse, ordonnancement, réglementation) |

## 4.4 Note académique globale

- **Avant : 12,25/20** (fourchette 11,5 – 13,5).
- **Après : 16,5/20 au barème, fourchette prudente 15 – 17.**
  - **Borne basse (15)** : un correcteur exigeant sur le fond du sujet. Il pénalise davantage l'absence de décision sur la
    vitesse, l'ordonnancement et la réglementation, et la nature abstraite des réseaux.
  - **Borne haute (17)** : un correcteur qui valorise la rigueur, le couplage réel et la qualité de la démonstration.

Ce gain de 4 points vient de corrections d'interface, de structure et de rédaction. **Aucun modèle n'a été modifié, aucune
expérience relancée, aucun résultat changé.**
