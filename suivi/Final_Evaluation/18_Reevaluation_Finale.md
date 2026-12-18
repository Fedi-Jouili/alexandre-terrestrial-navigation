# 18 — Réévaluation finale (2026-12-16)

**Réserve d'indépendance.** Deux relectures indépendantes ont été lancées : une vérification contradictoire du
rapport, du dossier et de la conformité, puis une notation. Elles ont échoué sur une limite d'usage, avant tout
résultat. La présente évaluation est donc faite par l'assistant qui a réalisé la finalisation, avec un risque de
complaisance. Pour le réduire :
- chaque note s'appuie sur une preuve présente dans le dépôt ;
- les points annoncés mais non démontrés ne sont pas comptés ;
- les fourchettes sont larges.

Aucun barème officiel de l'enseignant n'est disponible. Le barème ci-dessous est celui du dernier audit
(`10_Grading_and_Score.md`) : c'est une proposition, pas le barème officiel.

**Poster graphique.** Il a été réalisé séparément et n'a pas été examiné. Il n'est pas noté. La dimension
« Rapport et poster » ne note que le rapport et le dossier documentaire du poster.

## 1. Barème orienté sujet (même barème que le dernier audit)

| Dimension | Max | Avant | Actuelle | Évolution | Preuves | Insuffisances restantes |
|---|---:|---:|---:|---:|---|---|
| Conformité au sujet | 4 | 2,0 | **3,0** | +1,0 | Couplage Neo4j → Cypher → adaptateur → solveurs → tableau de bord exécuté et testé ; expérience A/B/C à protocole figé ; matrice 19 (n° 28 désormais satisfait) | Réseaux abstraits seulement ; pas d'indicateur de confort ; problématique non validée par l'enseignant |
| Données et sources | 2 | 1,6 | **1,6** | 0 | Inchangé : 220 observations à extraits vérifiés, 216 fichiers bruts avec SHA-256, correctif climatique | Réseau historique grossier ; armement et bêtes de somme non chiffrés |
| Modélisation et RO | 4 | 3,2 | **3,3** | +0,1 | Fermetures saisonnières ; formulation PLNE complétée ; constantes de grand M justifiées sans abus ; contrôle des duaux par sous-gradients | Instances jusqu'à 22 nœuds ; eau en jours ; critères corrélés |
| Neo4j et Cypher | 2 | 1,4 | **1,7** | +0,3 | 19 réseaux importés par MERGE ; espaces séparés (contrôle automatique) ; 35 requêtes ; 15/15 contrôles, idempotence, persistance (y compris après un arrêt complet de Docker) ; NetRoute réécrite | Neo4j n'apporte aucun gain de performance (extraction 231 ms contre 0,8 ms) |
| Tableau de bord et aide à la décision | 2 | 1,1 | **1,5** | +0,4 | p16 : réseau lu dans Neo4j, deux scénarios côte à côte, étapes réellement exécutées, explication des écarts, front, sensibilité ; p17 : validation ; tests AppTest | Pas d'éditeur de réseau ; décisions sur réseaux abstraits |
| Validation scientifique | 3 | 2,1 | **2,5** | +0,4 | A/B/C : B = C 76/76, 11/72 plans A irréalisables, 58/58 accords PLNE sur les cas conclus ; banc : 99/100 confirmés ; complément hors protocole : 19/19 ; dynamique 7/7 | 18 + 17 cas non conclus dans le protocole ; temps mesurés sous charge ; attendu « 0 en été » non vérifié (NET-INCOMPATIBLE) ; validation historique peu discriminante |
| Qualité informatique et reproductibilité | 1,5 | 1,0 | **1,3** | +0,3 | `requirements.txt` complet ; installation propre ; README ; 225 tests réussis, passage de contrôle identique ; résumés dérivés des CSV | Pas d'historique Git propre au projet ; duplication de code mineure |
| Rapport et poster (rapport et dossier seulement) | 1,5 | 0,3 | **1,0** | +0,7 | Rapport LaTeX de 24 pages, chiffres générés et gardés par des tests de contenu ; dossier du poster complet (59 fichiers) | Poster graphique non examiné ; conclusion courte |
| **Total** | **20** | **12,7** | **15,9** | **+3,2** | | Fourchette : 15,0 – 16,5 |

## 2. Trois notes distinctes

| Note | Avant | Actuelle | Fourchette | Commentaire |
|---|---:|---:|---:|---|
| Qualité scientifique et technique | 15 | **16** | 15 – 16,5 | Validation plus large, erreurs de présentation corrigées |
| Conformité aux attentes de l'enseignant | 10 | **14** | 13 – 15 | L'objectif central (couplage validé) est démontré, mais sur des réseaux abstraits |
| Évaluation globale | 12,5 | **15** | 14 – 16 | Le rapport et le dossier représentent enfin le projet ; le poster graphique n'est pas évalué |

## 3. Premier barème (18 dimensions, 8 blocs pondérés ; `14_Previous_Audit_Comparison.md`)

| Dimension | Avant | Actuelle | Justification |
|---|---:|---:|---|
| Pertinence de la problématique | 12 | 14 | Problématique unique, traitée de bout en bout |
| Originalité | 14 | 14 | — |
| Cohérence globale | 10 | 13 | Rapport, notebook, tableau de bord et dossier alignés ; numérotation harmonisée |
| Sources et données | 15 | 15 | Inchangé |
| Analyse exploratoire | 12 | 12 | Inchangé |
| Rigueur mathématique | 15 | 15,5 | Formulations alignées sur le code ; sous-gradients |
| Optimisation multicritère | 14,5 | 14,5 | Inchangé |
| Algorithmes | 14 | 15 | Banc 6–22 nœuds ; trois méthodes exactes concordantes |
| Protocole expérimental | 14 | 15 | Second protocole figé ; écarts et cas non conclus rapportés |
| Validité des conclusions | 14 | 15 | Lecture prudente ; affirmations contredites par les données retirées |
| Théorie des graphes | 13 | 13 | — |
| Neo4j | 13 | 15 | Graphe au service du solveur |
| Validité historique | 14 | 14 | Inchangé |
| Qualité du code | 14 | 14,5 | Tests de garde ; statuts de solveur |
| Reproductibilité | 12 | 14 | Dépendances, README, environnement propre |
| Rapport | 8 | 14 | Réécrit |
| Poster | 7 | non noté | Poster graphique non examiné |
| Documentation | 14 | 15 | Dossier, guides, registre |

Blocs :
- B1 = 13,67 × 0,15 ;
- B2 = 13,5 × 0,15 ;
- B3 = 15 × 0,20 ;
- B4 = 15 × 0,20 ;
- B5 = 14 × 0,10 ;
- B6 = 14 × 0,05 ;
- B7 = 14,25 × 0,05 ;
- B8 = 14,5 × 0,10, avec le poster exclu : moyenne du rapport et de la documentation.

Total : **14,3/20**, contre 13,2.

## 4. Verdict final

1. **Le projet correspond-il désormais au sujet ?** Oui, avec adaptation justifiée.
   - Schéma, relations et requêtes du sujet sont présents.
   - Le graphe alimente les solveurs, et le tableau de bord compare des scénarios.
   - L'intérêt du couplage est validé expérimentalement.
   - La réserve reste que toute optimisation porte sur des réseaux abstraits.
2. **Le couplage Neo4j–solveurs–tableau de bord est-il opérationnel ?** Oui. Il est exécuté et testé :
   - 18 tests de couplage ;
   - tests AppTest de lecture de Neo4j et de modification visible ;
   - B = C dans 76/76 cas.
3. **La valeur ajoutée du graphe est-elle démontrée ?**
   - Celle de l'information qu'il structure, oui : 11 plans sur 72 annoncés faisables sans ses contraintes sont
     irréalisables, et 4 cas annoncent un plan alors qu'aucun n'existe.
   - Celle du support Neo4j lui-même ne l'est que pour l'intégration, la provenance et la mise à jour (7/7). Il
     n'apporte aucun gain de performance.
4. **Les modèles sont-ils correctement validés ?** Oui, dans les limites testées. Aucune méthode n'a contredit
   l'étiquetage :
   - calculs manuels ;
   - force brute (300/300) ;
   - explorateur indépendant (150/150) ;
   - PLNE (58/58 et 83/83 sur les cas conclus) ;
   - exploration exhaustive (56/56) ;
   - complément (19/19) ;
   - dépôts : dualité forte et grand M (32/32).
5. **Les résultats sont-ils reproductibles ?** Oui :
   - graines ;
   - protocoles à empreinte ;
   - résumés dérivés des CSV ;
   - environnement propre ;
   - 225 tests, avec un passage de contrôle identique, y compris après un arrêt de Docker.

   Les temps, eux, dépendent de la machine.
6. **Le tableau de bord est-il un véritable outil pédagogique d'aide à la décision ?** Oui pour l'enseignement de
   la méthode :
   - scénarios paramétrables ;
   - étapes de la chaîne visibles ;
   - explications des écarts.

   Il n'est pas un outil opérationnel, et ce n'est pas l'objectif.
7. **Le notebook 15 est-il complet et exécuté ?** Oui : 12 parties, 15 cellules de code, 0 erreur.
8. **Le rapport représente-t-il fidèlement le travail ?** Oui. Ses chiffres sont générés depuis les fichiers, et ses
   affirmations écrites en prose sont gardées par des tests. Plusieurs affirmations fausses ont été retirées pendant
   la finalisation (N-28, N-32, N-33).
9. **Le dossier du poster est-il complet ?** Oui pour le dossier documentaire : 59 fichiers, intégrité vérifiée,
   aucun secret. Le poster graphique n'a pas été examiné.
10. **Quels problèmes subsistent ?**
    - Bloquants : aucun identifié.
    - Non bloquants :
      - poster graphique à vérifier (identité, chiffres actuels) ;
      - problématique à faire valider ;
      - réseaux abstraits de taille modérée ;
      - indicateur de confort absent ;
      - validation historique peu discriminante ;
      - temps mesurés sous charge ;
      - pas d'historique Git propre ;
      - registre : `17_Issues_Register_Final.csv`, 77 entrées.
11. **Le projet est-il prêt à être remis ?** Oui pour le code, la base, le tableau de bord, le notebook, le rapport et
    le dossier. Il faut seulement vérifier que le poster graphique reprend les chiffres de
    `Poster_Package_Definitive/key_numbers.csv`.
12. **Note indicative.**
    - Environ **15/20** (fourchette 14 – 16) au global.
    - 16/20 en qualité scientifique, 14/20 en conformité.
    - 15,9/20 au barème orienté sujet et 14,3/20 au premier barème.
    - Ces notes sont une auto-évaluation : une relecture indépendante reste souhaitable.

## 5. Addendum — améliorations des données (2026-12-17)

Après cette réévaluation, plusieurs contrôles descriptifs ont été ajoutés (registre N-36 à N-41 ; `suivi/PROJECT_STATUS.md`
§ 13) :
- climat corrigé de l'altitude ;
- seconde réanalyse ERA5 ;
- hydrographie ;
- facteur de détour des bématistes ;
- double codage aveugle de R5 ;
- 4 épisodes supplémentaires ;
- 122 mentions d'équipement et de bêtes de somme, à extraits vérifiés.

Aucun résultat figé n'est modifié.

Le rapport passe à 25 pages, avec une nouvelle section 2.6. La suite compte **233 tests réussis, 0 échec, 0 ignoré**,
avec un passage de contrôle identique.

**Effet sur la note.** Il est limité, et toujours en auto-évaluation :
- « Données et sources » passe de 1,6 à 1,7, grâce aux contrôles croisés et au double codage ;
- « Validation » reste à 2,5 : les contrôles sont descriptifs, et les codeurs sont des agents d'IA.

Le total au barème orienté sujet devient environ **16,0/20**, dans la même fourchette de 15 à 16,5. L'évaluation
globale reste d'environ 15/20.

**Nouvelle limite déclarée.** Les relevés historiques supplémentaires ont été faits par des agents d'IA. Les extraits
et les valeurs sont vérifiés mécaniquement, mais pas les catégories, les périmètres ni les rattachements. Une relecture
humaine est recommandée avant tout usage au-delà de la description.
