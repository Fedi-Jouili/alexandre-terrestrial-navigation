# 04 — Plan de correction

> Plan proposé, **non exécuté**. Aucune correction ne sera faite avant votre validation, point par point.
> Les durées sont des estimations indicatives de travail effectif (hors temps de calcul indiqué à part).
> Les identifiants renvoient à `03_Issues_Register.md`.

## Principes

1. **Décider avant de corriger** : cinq décisions vous reviennent (étape 0) ; plusieurs corrections en dépendent.
2. **Corriger le fond avant la forme** : analyses et formulations (P0/P1) avant la mise en page (P2-13, P3-07).
3. **Une seule régénération à la fin** : les corrections modifient des scripts `tools/build_*.py`, `src/`,
   `report_source.md` et `poster_template.tex` ; on régénère ensuite une fois, dans l'ordre de l'étape 5, puis on
   vérifie.
4. **Pas de fonctionnalité nouvelle sans justification** : les ajouts proposés corrigent une faiblesse précise.

---

## Étape 0 — Décisions à prendre par vous

| # | Décision | Options | Recommandation | Bloque |
|---|---|---|---|---|
| D1 | Traitement de la problématique (P0-01) | **A** : adopter officiellement la question reformulée (titre/sous-titre, §3, poster, oral) ; **B** : ajouter un pont empirique sur C (statistique agrégée sur la séquence documentée) | **A**. B entre en tension avec votre contrainte « pas d'itinéraires alternatifs » : à n'envisager que si vous la levez explicitement, et sous forme agrégée uniquement | 1.6, 1.8 |
| D2 | Scénario « somme pondérée égale » (P1-02) | (a) le garder, présenter les résultats **par problème** et la part d'optima triviaux ; (b) remplacer la normalisation par idéal–nadir (table des gains) et relancer le benchmark ; (c) le retirer | **(a)** : correct, rapide, sans nouveau calcul ; (b) seulement si vous voulez un second problème non trivial | 1.2 |
| D3 | Noms pour le poster et le rapport (P1-08) | à fournir par vous : étudiants, encadrant, établissement, année | — (je ne les inventerai pas) | 1.8 |
| D4 | Dépôt Git dédié dans `RO/` (P2-18) | oui / non ; commits locaux par phase, rien vers un dépôt distant | oui, **avant** les corrections, pour tracer chaque modification | toutes (traçabilité) |
| D5 | Nettoyage des résidus (P3-02) | supprimer ou archiver `neo4j/data/`, `notebooks/Data/`, doublons, `*.err`, fichiers `*_quick` périmés | archiver hors du livrable plutôt que supprimer | 4.x |

---

## Étape 1 — Corrections P1 et P0 (avant toute présentation)

Ordre imposé par les dépendances.

| Ordre | ID | Action | Fichiers | Effort | Dépend de | Critère de vérification |
|---|---|---|---|---|---|---|
| 1.1 | P1-01 | Compléter et figer `requirements.txt` (pulp, highspy, networkx, neo4j, lxml, openpyxl, pytest, nbformat, nbconvert, ipykernel) ; séparer les dépendances optionnelles du notebook 01 | `requirements.txt`, `README.md` | 20 min | — | environnement neuf : `pip install -r requirements.txt`, puis `pytest` et notebook 06 sans erreur |
| 1.2 | P1-02, P1-03, P2-06 | Tableau des taux **par problème** ; part d'optima égaux au plus court chemin ; définition et justification de la normalisation ; réécriture de l'effet de la corrélation (attribué à la dégénérescence, pas au « paysage de recherche ») | `tools/build_nb08.py`, `src/evaluation/key_numbers.py`, `report_source.md` §12–13, `scalar.py` l. 5 | 1 h 30 | D2 | le rapport donne 18,3 / 23,3 / 38,3 % et 55,0 / 57,5 / 59,2 % (ou les valeurs régénérées) ; aucune explication par le « paysage » ; test des clés vert |
| 1.3 | P1-05, P2-04 | « peut atteindre tout point du front si la grille est assez fine ; ici 40,2 % avec 64 résolutions » ; écart de la somme pondérée = théorie **et** grille de poids | `report_source.md` l. 47 et §13, `poster_template.tex` l. 107, `tools/build_nb07.py` l. 86–89 | 30 min | — | plus aucune occurrence de « atteint tout le front » |
| 1.4 | P1-04 | Formulation conditionnelle : « si les paramètres n'étaient connus qu'à ±20 % près, alors… » ; présenter le notebook 09 comme une étude de robustesse **du modèle** | `report_source.md` l. 169, 189 ; poster l. 133 ; `tools/build_nb09.py` l. 138 ; `QUESTIONS_AND_ANSWERS.md` Q14 | 30 min | — | aucune occurrence de « réaliste », « au moins de cet ordre », « voire optimiste » sans source |
| 1.5 | P1-06, P2-05 | Nouvelle sous-section « Validité du modèle » : hypothèses (chemin élémentaire, t fixé, statique, graphe donné) ; écarts constatés (Babylone deux fois, pas de destination fixée, décisions séquentielles) ; largeur des fronts (20/50 chemins non dominés à n = 9) | `report_source.md` §9 ou §14, notebook 05 §6, `MATHEMATICAL_MODEL_EXPLAINED.md` | 1 h | — | la sous-section existe et est citée dans la conclusion |
| 1.6 | P0-01 | Option retenue en D1. Pour A : titre ou sous-titre, §3 (question initiale → pourquoi non testable → question reformulée), conclusion qui répond explicitement à la question reformulée, bloc « Problématique » du poster, plan de l'oral | `report_source.md` (titre, §3, §14, §16), `tools/build_report.py` (titre), `poster_template.tex`, `ORAL_PRESENTATION.md` | 1 h | D1, 1.4, 1.5 | titre, §3, conclusion et poster posent la même question et y répondent |
| 1.7 | P1-07, P3-04, P2-09 (partie Neo4j) | Q3 compte aussi `'inconnue'` ; ne plus créer d'observation pour une valeur inconnue ; type « économique » renommé (« indirect ») ; phrase du rapport l. 98 corrigée avec le chiffre exact | `src/graphs/neo4j_kg.py` l. 116, `neo4j/queries/queries.cypher`, pipeline (nom de type), `report_source.md` l. 78 et l. 98 | 1 h (+ réimport Neo4j ≈ 2 min) | — | Q3 renvoie 0 ou le rapport annonce le nombre exact ; 0 observation sans valeur |
| 1.8 | P1-08 | Bloc de 5–6 références (Golden et al. 1987, Haimes et al. 1971, Ehrgott 2005, Arrien/Chinnock, Pleiades, Bosworth) ; noms (D3) ; formulations de 1.3 et 1.4 | `poster_template.tex`, `CANVA_LAYOUT.md` | 45 min | D3, 1.3, 1.4, 1.6 | le PDF contient références et noms ; compilation sans débordement |

**Total étape 1 : ≈ 6 h 30** de travail + régénération (étape 5).

---

## Étape 2 — Améliorations P2 à forte valeur (recommandées avant la soutenance)

| Ordre | ID | Action | Effort | Calcul | Critère |
|---|---|---|---|---|---|
| 2.1 | P2-12 | Intervalles de Wilson à 95 % pour tous les taux publiés ; ne commenter que les écarts hors intervalles | 30 min | — | chaque taux du rapport a son intervalle |
| 2.2 | P2-02 | Recuit : 10 graines par instance (moyenne ± écart-type, meilleur de 10) ; corriger le renvoi du notebook 08 §5 | 45 min | ≈ 15 min | le renvoi pointe vers une analyse qui existe |
| 2.3 | P2-01 | **Recadrer** les heuristiques comme points de comparaison pédagogiques (la PLNE résout n = 60 en < 10 s) ; dire explicitement que le voisinage n'a pas de réordonnancement. *Optionnel* : mouvement de relocalisation / 2-opt | 20 min (recadrage) ; 2–3 h (option) | option : ≈ 30 min | le rapport ne présente plus les heuristiques comme nécessaires à cette échelle |
| 2.4 | P2-17 | Remplacer « près de 50 % » par la distribution (médiane, étendue 5,8–48,2 %) et un exemple plausible | 20 min | — | — |
| 2.5 | P2-08 | Symbole distinct pour les 6 entités non ponctuelles sur la carte ; distance aussi calculée sur les seuls sites ; lacune E18 signalée | 1 h | — | la carte et le rapport distinguent sites et entités étendues |
| 2.6 | P2-13 | Regénérer le diagramme méthodologique et les projections de Pareto avec des polices ≥ 14 pt à l'échelle d'impression | 1 h | — | taille calculée ≥ 14 pt |
| 2.7 | P2-10 | Vérifier chaque licence sur sa page officielle ; corriger Diodore XVII (Loeb vol. VIII, 1963, Welles) ; conditions de la géodatabase des ports | 1 h | — | plus aucune ligne « à vérifier » |
| 2.8 | P2-11 | Revue de littérature : Orienteering multi-objectif (Schilde et al., 2009), approches quantitatives en histoire ancienne (ORBIS), positionnement de l'originalité | 1 h 30 | — | ≥ 3 références vérifiées ajoutées, chacune citée |
| 2.9 | P2-16, P2-15 | Assumer le rôle de « registre de provenance » ; 1–2 requêtes de provenance réellement graphe (auteur → source → observation → épisode → lieu) ; journaliser les 1 294 connexions écartées | 1 h | réimport ≈ 2 min | requêtes documentées ; écart journalisé |
| 2.10 | P2-09 | Renommer la table (« indicateurs indirects ») ou l'expliquer ; propager au pipeline, à Neo4j, au rapport | 30 min | pipeline ≈ 15 s | aucun « indicateurs économiques » trompeur |
| 2.11 | P2-14 | Encadré de 10 réponses courtes en fin de chaque notebook | 2 h 30 | — | 10 notebooks × 10 questions |

**Total étape 2 : ≈ 10 h** (sans l'option de 2.3).

## Étape 3 — Améliorations P2 à valeur moindre ou coût élevé (facultatives)

| ID | Action | Effort | Remarque |
|---|---|---|---|
| P2-03 | Grille ε issue de la table des gains ; une taille où l'énumération devient impraticable (n ≈ 16–18) | 2 h + calcul | change les chiffres de §13 |
| P2-07 | Statut « compatible faible » pour les 880 lieux sans période classique ni hellénistique (sans les retirer) | 1 h | **cascade** : effectifs, Neo4j, carte, rapport ; à ne faire que si le temps le permet |
| P2-19 | Documenter la dépendance au notebook 01 ; distinguer volume téléchargé et volume utilisé ; justifier ou retirer AWMC, l'archive SIG et les textes grecs | 30 min | retrait = suppression : votre accord requis |
| P2-18 | Dépôt Git dédié (si D4 = oui) | 15 min | à faire en premier si validé |

## Étape 4 — P3 (finitions)

| ID | Action | Effort |
|---|---|---|
| P3-01 | Bibliographie : Bosworth (édition/DOI), de Graauw (2013, 3 créateurs, « Harbours »), « Micha\l », « and », « A. B.. », Huangfu (2017/2018) | 30 min |
| P3-02 | Résidus (selon D5) | 15 min |
| P3-03 | Chiffres de la documentation générés depuis `key_numbers.json` ou testés | 45 min |
| P3-05 | Tests : `epsilon_constraint_front` (sur l'instance jouet), sensibilité (une graine), Q6 utile | 1 h |
| P3-06 | Une phrase sur le terme de départage 10⁻⁴ | 5 min |
| P3-07 | Méthodologie détaillée, annexe B | 1 h |

---

## Étape 5 — Régénération et vérification finale (après chaque lot validé)

Ordre (chaque étape ne relance que ce qui dépend des fichiers modifiés) :

1. pipeline (`python -m src.preprocessing.pipeline`) — si 1.7, 2.10 ou P2-07 ;
2. notebook 04 (import Neo4j) — si 1.7, 2.9, 2.10 ;
3. benchmark (`experiments/run_benchmark.py`, ≈ 7 min) — si D2 = (b), 2.2 ou P2-03 ;
4. notebooks 03, 05–09 (scripts `tools/build_nbXX.py`) ;
5. notebook 10 (`key_numbers.json`, catalogue des figures) ;
6. rapport (`tools/build_report.py` → MD, LaTeX, PDF) et poster (`tools/build_poster.py` → PDF) ;
7. `pytest` (33 tests + tests ajoutés) ; contrôle visuel du PDF du rapport et du poster ;
8. relecture croisée titre / problématique / conclusion / poster / oral (critère de P0-01).

**Critère global de fin** : tous les tests réussis ; 0 avertissement LaTeX bloquant ; chaque ID corrigé a son
critère de vérification satisfait et noté dans `suivi/PROJECT_STATUS.md`.

## Calendrier indicatif

| Horizon | Contenu | Effet attendu |
|---|---|---|
| Présentation demain | D1–D3 ; 1.1 à 1.8 ; régénération | corrige toutes les erreurs détectables immédiatement |
| + 1 jour | étape 2 | renforce protocole, poster, littérature |
| + 2 jours | étapes 3–4 | finitions |
