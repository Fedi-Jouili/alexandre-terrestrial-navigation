# 15 — Révision de la matrice de testabilité : approfondissement des données historiques

*Révision du 2026-12-12 au 2026-12-13. Lecture vérifiée mécaniquement, chaque extrait étant retrouvé dans son texte. Elle a été faite par un assistant d'IA et doit être relue par l'équipe.*

La v1 de la matrice (`Data/processed/availability_matrix.csv`, suivi/Audit/11 §5.4) est **conservée telle quelle**. La v2 la complète : `src/graphs/availability_v2.py` produit `Data/processed/availability_matrix_v2.csv` et ses fichiers associés. Le protocole gelé d'E2 n'a pas été modifié : ses seuils C-A à C-D sont relus depuis `results/v2/e2/analysis/summary.json`.

---

## 1. Ce qui a été fait

### 1.1 Recherche documentaire

| Source | Statut avant | Ce qui a été fait | Fichier brut |
|---|---|---|---|
| Arrien, Diodore XVII, Plutarque | lus en DM2, avec un repérage limité | Nouveau repérage automatique (pertes, trésors, marches), suivi d'une lecture une à une. | déjà présents |
| Quinte-Curce, livres III–X | non obtenu (suivi/Audit/11 §9) | Texte latin (LacusCurtius). La traduction anglaise n'est pas en ligne. Les **suppléments modernes sont retirés** (§3, N-15). | `curtius_latin_book03..10_thayer.html` |
| Justin, livres XI–XII | absent | Traduction Watson (1853). | `justin_books11to20_watson_tertullian.htm` |
| Strabon 11.8.9 et 15.1–15.3 | absent | Distances d'Ératosthène, Gédrosie, trésors. | `strabo_*_jones_thayer.html` |
| Pline, *Histoire naturelle* 6.17 et 6.21 | absent | Distances des bématistes. | `pliny_nh_6_*_perseus.html` |
| Hérodote 5.52–54 | absent | Route royale : relais, parasanges, conversion en stades. | `herodotus_5_5*_godley_perseus.html` |
| Xénophon, *Anabase* I, 2 et 4 | absent | Étapes de l'armée de Cyrus (401) entre Tarse, Issos et Myriandros. | `xenophon_anabasis_1_*_perseus.html` |
| Couche des routes AWMC | collectée, **jamais exploitée** | Datation examinée : codes de période du Barrington Atlas. | `Data/raw/awmc/Cultural-Data__roads__roads.geojson` |
| Relations « route_next » de Pleiades | collectées, **jamais exploitées** | Datation examinée dans l'emprise de l'empire perse. | `Data/raw/pleiades_gis_data.zip` |

Chaque téléchargement est consigné dans `Data/metadata/download_log.csv` avec son empreinte SHA-256.

Trois pistes ont été identifiées sans être exploitées :
- **Tablettes de fortification de Persépolis** (Hallock 1969) : elles documentent des voyages dans l'empire achéménide vers 500 av. J.-C. Elles ne donnent ni durée de trajet ni valeur par lieu exploitable pour 334–323, et leur dépouillement dépasse ce projet.
- **Numismatique** (trésors monétaires, base PELLA) et **archéologie** : aucune grandeur ne se rattache à un épisode, à un segment ou à une décision.
- **Engels (1978)** sur la logistique de l'armée : non consulté, donc non cité pour un chiffre.

### 1.2 Volume

Le tableau unifié (`Data/processed/unified_observations.csv`) compte :
- **220 observations**, dont **214 retenues**. Les 6 doublons entre jeux sont signalés et ne sont pas recomptés.
- **135 nouvelles observations** (identifiants A001–A136 ; A093 est retiré, §3).
- **679 candidats** repérés : 156 sont exclus avec un motif, 523 ont été lus un par un (`Data/interim/event_candidates_review.csv`).
- **86 paires** comparées entre sources, **10 décisions** documentées et **8 divisions** de l'armée, appuyées par **36 extraits de preuve** vérifiés (`Data/metadata/decision_evidence.csv`).

---

## 2. Avant / après, condition par condition

**Dénominateurs.** Chaque dénominateur est justifié dans la colonne `justification_denominateur`. Aucun score global n'est calculé.

**Traditions et indépendance.** L'indépendance n'est dite « établie » que dans deux cas : entre Arrien (Ptolémée, Aristobule) et la vulgate (Clitarque), et pour Hérodote et Xénophon, antérieurs à la campagne. Plutarque, Strabon et les bématistes forment des traditions distinctes, mais leur indépendance n'est pas établie.

| Code | Statut v1 | Statut v2 | Nouvelles informations | Couverture (dénominateur) | Limite restante | Nature de la limite |
|---|---|---|---|---|---|---|
| G | non identifiable | **Non identifiable** | 10 décisions où une alternative est nommée. Route royale (Hérodote) et 6 étapes de Xénophon. AWMC : 732 tronçons dans l'empire perse, dont 5 seulement attestés avant 330, tous entre 27 et 28° E. Pleiades : 32 relations d'itinéraire dans la zone, une seule datée avant 330 (deux temples de Khorsabad). | 7/24 segments portent une décision | les options connues du décideur | fondamentale ; le réseau est comblable en partie |
| C-seg | manquant | **Partiellement documenté** | Second coût complet : Hydaspe → Hyphase, 290 milles 390 pas (Pline 6.62). Portions chiffrées pour 16 autres segments. | complet 2/24 ; au moins une portion 18/24 ; indirect seulement 2/24 ; rien 4/24 | le coût complet de 22 segments | limite des sources |
| C-alt | manquant (0 observation) | **Partiellement documenté** | Hyphase (D07) : 12 jours de désert annoncés, Diodore = Quinte-Curce. Route royale : route documentée mais non suivie. | coût partiel de l'option rejetée : 1/10 décisions ; coût complet : 0/10 | le coût des options rejetées | **limite historique fondamentale** |
| C-unit | incertain | **Incertain** | Stade ↔ mille (× 8) concordant sur 4 des 5 étapes. Parasange = 30 stades (Hérodote 5.53). Vitesses observées de 40 à 600 stades par jour, soit un rapport de 15. | 4/5 étapes ; aucun facteur jours ↔ stades | une vitesse unique | fondamentale ; la longueur du stade est sans effet (Cor. 6) |
| D | manquant (7/25) | **Partiellement documenté** | 47 indicateurs rattachés à un épisode (pertes, durées, forces, blessures) et 11 pour des épisodes intermédiaires. | 11/25 épisodes ; 6/25 avec deux traditions | une règle pour obtenir D_i | limite du modèle |
| P | non identifiable (butin 2/25) | **Non identifiable** | Trésors chiffrés pour 7 épisodes. Valeur de l'option rejetée en D03 : 10 000 talents (Arrien, Plutarque) ou 30 000 (vulgate). | 7/25 épisodes | la valeur attendue par le décideur | **paramètre latent** |
| B | manquant | **Partiellement documenté** | Bornes explicites : 10 inférieures, 5 supérieures, 4 intervalles. Enveloppes entre sources pour 30 grandeurs. | 19/156 observations chiffrées | des bornes sûres | non comblable ; le régime sans borne s'en passe |
| X | contradictoire | **Contradictoire** | 33 concordances, 30 contradictions, 23 différences de contexte. Entre Arrien et la vulgate : 5 concordances, 11 contradictions. | 16/33 grandeurs présentent une contradiction | un arbitre entre traditions | fondamentale |
| K | non vérifiable | **Hypothèse non vérifiable** | 10 décisions documentées, dont aucune n'est exploitable pour C-D. | 0/10 | l'indépendance des décisions | hypothèse statistique |
| U | non vérifiable | **Documenté** (hypothèse contredite) | 6 divisions de l'armée et 2 décisions imposées ou contestées par l'armée, toutes avec preuve. | 8 cas | — | limite du modèle |
| H1 | non vérifiable | **Hypothèse non vérifiable** | 15 séjours séparés des marches. L'additivité est vérifiée pour une distance (Route royale), pas pour un coût de campagne. | 7/24 segments ont un séjour | — | hypothèse mathématique |
| W | non vérifiable | **Hypothèse non vérifiable** | Motifs rapportés pour 9 décisions, dont 4 hors valeur, difficulté et coût : gloire, émulation, présage, curiosité. | 4/10 | — | limite du modèle |

### Lacunes comblées, en partie

- **C-seg** : de 9 à 18 segments avec au moins une portion chiffrée, et de 1 à 2 coûts complets.
- **D** : de 7 à 11 épisodes avec un indicateur chiffré.
- **P** : de 2 à 7 épisodes avec un indicateur économique.
- **C-alt** : de 0 à 1 décision dont l'option rejetée est chiffrée.
- **G, K et W** : 10 décisions inventoriées avec preuve, contre aucune en v1.

### Limites historiques fondamentales, établies après recherche

- Les **options connues du décideur** (G) et la **valeur qu'il attachait aux lieux** (P) sont des paramètres latents. Aucun texte supplémentaire ne les rendrait observables.
- Les sources chiffrent rarement **ce qui n'a pas été fait** : C-alt ne compte aucun coût complet.
- Les **contradictions entre traditions** indépendantes n'ont pas d'arbitre.
- La **vitesse de marche** dépend du contexte : il n'existe pas de conversion unique entre jours et distances.

---

## 3. Errata découverts pendant la révision

| N° | Constat | Correction |
|---|---|---|
| N-14 | X017 : le marqueur « trois mois » venait d'une note de l'éditeur (Perrin), pas de Plutarque. | Remarque corrigée ; X017 était déjà hors sujet ; ancien fichier archivé. |
| **N-15** | L'édition en ligne de Quinte-Curce contient des **passages non antiques** : suppléments de Freinsheim (4.6.26 ; 10.1.45–10.2 ; 10.4.3–10.5.1), fin moderne du livre V, insertion de Frobenius (10.3.14–10.4.1), restitution de Vogel (7.4.9), apparat critique en fin de page. | Ces passages sont retirés de l'extraction (règle déclarée, liste contrôlée). Effets : A093 retiré ; « Curt. 10.4 » retiré des sources de D09 ; la concordance X25 disparaît (10 candidats perdus). Les anciennes sorties sont archivées sous `Data/metadata/archive/*_avant_N15_20261212.csv`. |
| N-16 | A052 (Persépolis, 120 000 talents chez Quinte-Curce) repose sur le mot *milia*, **restitué par l'éditeur**. | Signalé (colonne `restitution_editoriale`). La concordance X12 avec Diodore n'est pas une confirmation indépendante. |
| N-17 | Doublons X013/A090, X014/A091, X021/A088, X001/O02, X002/O08, X018/O01. Le rattachement de X013 et X014 à E23→E24 est erroné : chez Diodore, la marche vers Sambana suit la mutinerie (17.109 puis 17.110), donc E24→E25. | Les doublons sont signalés et non recomptés. Le fichier DM2 n'est pas modifié ; la v2 fait foi. |
| N-18 | U06 citait Strabon 15.2.5 au lieu de 15.2.4. | Citation corrigée. |
| — | Séjours : la v2 les rattache à H1, comme la v1, et non à C-seg. A050 décrit l'option *retenue* (G, pas C-alt). A102 (messagers) n'est pas une alternative. | Corrections appliquées. |

---

## 4. Conditions mathématiques : rôle et méthodes concernées

Tableau complet : `Data/processed/method_requirements.csv`. Il est issu d'une lecture du protocole gelé (§3, §4.5, §20.4), qui n'a pas été modifié.

| Condition | Rôle |
|---|---|
| G, C-seg, C-alt | strictement nécessaires à toutes les méthodes |
| C-unit | strictement nécessaire, à un facteur commun près (Cor. 6) |
| D, P | spécifiques aux tests de compromis (T-PE, T-WS, Prop. 1) ; inutiles au test dégénéré du Cor. 4 |
| B | spécifique au régime I1 ; inutile sous I2-∞ et I3 (Cor. 4–5) |
| X | utile mais non indispensable : se traite par scénarios, une source à la fois |
| K | spécifique aux décisions multiples (C-D) et au cumul des LR |
| U, H1 | hypothèses simplificatrices, exigées par toutes les méthodes telles qu'elles sont formulées (H1 : Lemme 1 de la Prop. 1) |
| W | spécifique à T-WS et à la région de poids ; T-PE ne la suppose pas |

Aucune condition n'est suffisante seule. Deux ensembles sont suffisants ensemble :
- **{G, C-seg, C-alt, C-unit, D, P, U, H1}** pour T-PE sous I0 ;
- **{G, C-seg, C-alt, C-unit, U, H1}** pour le test dégénéré du Cor. 4.

### Conclusions partielles sous information inconnue

- **Cor. 4** : avec P et D inconnus, le test ne demande plus que les coûts. Il reste pourtant non exécutable : aucune option rejetée n'a de coût complet (0/10).
- **Cor. 6** : la longueur inconnue du stade est sans effet. La conversion jours ↔ distance, elle, varie d'un facteur 15 : des coûts exprimés dans des unités différentes restent incomparables.
- **C-B** (ε ≤ 5 %) : pour les 30 paires contradictoires, l'écart relatif g va de 11 % à 87 % (médiane 43 %). Au moins une des deux sources s'écarte donc d'au moins g/2 de toute valeur vraie, soit plus de 5 % dans tous les cas, ce qui découle directement de la règle des 10 %.
- **C-D** (k ≥ 4) : 10 décisions documentées, mais 0 exploitable.
- **C-A** (|𝒫| ≥ 1 101) : non évaluable, car G n'est pas identifiable.

**Résultat.** Aucune méthode n'est calculable avec les sources (`calculable_avec_les_sources = non` partout). La conclusion d'suivi/Audit/11 §5.6 est **confirmée**, cette fois sur une base documentaire environ trois fois plus large : l'hypothèse d'un compromis optimal n'est ni confirmée ni réfutée, elle est **non testable**. Le facteur limitant n'est pas le volume de chiffres : c'est l'absence d'information sur les alternatives et sur les préférences.

---

## 5. Neo4j et dashboard

### Neo4j

L'import est **non destructif** : sauvegardes `neo4j/backups/dump_20261213T125402` (avant) et `dump_20261213T125740` (après). La base passe de 9 627 à 9 990 nœuds et de 34 016 à 35 110 relations.

Nouveaux nœuds :
- `DocumentedDecision`, `ArmyDivision`, `Tradition`, `ConditionComponent`, `InformationGap` (nature de chaque lacune : absence de donnée, impossibilité d'identification, incertitude, hypothèse non vérifiable) ;
- les nouvelles `Source`, `Passage` et `VerifiedObservation`.

Nouvelles relations :
- `EVIDENCED_BY` (documentaire, avec `source_id`) ;
- `IN_TRADITION`, `AT_SEGMENT`, `AT_EVENT`, `COMPONENT_OF`, `MISSING_FOR`, `CONCERNS` (relations d'analyse) ;
- `INFORMS {matrice}`, qui distingue v1 et v2.

Nouvelles requêtes Q17–Q23 : matrice v2, sources et traditions d'une condition, concordances et contradictions, manques, décisions et preuves, justification d'un statut, absence de donnée ou non-identification.

Validation (`tools/neo4j_validate.py`) :
- **14/14 contrôles** passés, dont les comptes recalculés depuis les fichiers, les rattachements v2, le vocabulaire des statuts et l'idempotence du ré-import ;
- persistance vérifiée après redémarrage.

### Dashboard

La page *Testabilité historique* (p10) a été refaite :
- indicateurs de ce que la recherche a apporté ;
- matrice interactive v1 → v2 ;
- filtres par auteur et par condition ;
- couvertures C-seg, D et P ;
- information nécessaire et disponible, avec les dénominateurs ;
- composantes : absence de donnée ou impossibilité d'identification ;
- preuves (observations, comparaisons, manques lus dans Neo4j) ;
- conséquences par méthode ;
- avant / après.

Résultats des contrôles :
- **132 tests** passent (45 pour le dashboard) ;
- 44/44 chiffres affichés sont vérifiés ;
- capture d'écran : `dashboard/screenshots/10_testabilite.png`.

---

## 6. À reporter dans le rapport et le poster (non modifiés ici)

- Q4 : remplacer les statuts v1 par ceux de la v2 et citer les nouvelles sources (Quinte-Curce, Justin, Strabon, Pline, Hérodote, Xénophon).
- Retirer la phrase « Quinte-Curce n'a pas été obtenu ».
- `results/key_numbers.json` n'est plus à jour : 69 fichiers bruts au lieu de 44, 16 sources au lieu de 10. Le test `test_report_and_poster_quote_current_key_numbers` échoue **volontairement** tant que le rapport n'est pas régénéré (notebook 10, puis `tools/build_report.py`).
- `references.bib` : ajouter Hérodote (trad. Godley 1920), Xénophon (trad. Brownson 1922), Strabon (trad. Jones), Pline (trad. Bostock et Riley 1855), Justin (trad. Watson 1853) et Quinte-Curce (éd. Vogel).
