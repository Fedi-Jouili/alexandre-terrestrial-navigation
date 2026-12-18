// Requêtes scientifiques du graphe de provenance — fichier GÉNÉRÉ depuis src/graphs/queries.py
// (ne pas modifier à la main). Dans Neo4j Browser, définir d'abord les paramètres : :param nom => valeur
// Version v1 (contrôle de provenance trompeur P1-07, requête Q6 tautologique P3-05) : archive/queries_v1.cypher

// Q01 — Inventaire des nœuds
// Question : Que contient la base, par type d'entité ?
// Fonctionnement : Compte les nœuds par étiquette principale.
// Limites : Un inventaire ne dit rien de la qualité des entités.
MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY n DESC;

// Q02 — Inventaire des relations
// Question : Quels liens relient les entités, et combien ?
// Fonctionnement : Compte les relations par type.
// Limites : GEOGRAPHIC_CONNECTION (Pleiades) n'est pas une route ; FOLLOWED_BY est une succession narrative.
MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS n ORDER BY n DESC;

// Q03 — Provenance des relations documentaires
// Question : Chaque relation qui affirme un fait cite-t-elle sa source ?
// Fonctionnement : Pour chaque type documentaire, compte les relations sans `source_id` ou avec une source de repli (« inconnue », chaîne vide), ce que la v1 ne détectait pas (P1-07).
// Limites : Vérifie la présence d'une source, pas l'exactitude de la citation (vérifiée à la lecture, DM2).
:param documentary => ["WRITTEN_BY", "DOCUMENTED_BY", "BELONGS_TO_PERIOD", "OCCURRED_AT", "HAS_OBSERVATION", "MENTIONED_IN", "FOLLOWED_BY", "GEOGRAPHIC_CONNECTION", "IN_SOURCE", "EXTRACTED_FROM", "DOCUMENTS", "EVIDENCED_BY", "HAS_RESOURCE", "FROM_SOURCE"];
MATCH ()-[r]->() WHERE type(r) IN $documentary RETURN type(r) AS relation, count(*) AS total, sum(CASE WHEN r.source_id IS NULL OR r.source_id IN ['', 'inconnue'] THEN 1 ELSE 0 END) AS sans_source ORDER BY relation;

// Q04 — Chronologie documentée
// Question : Quels événements de la campagne, quand, où, et selon quel passage d'Arrien ?
// Fonctionnement : Joint chaque événement à son passage d'Arrien et, s'il existe, à son lieu Pleiades.
// Limites : Années conventionnelles ; l'appariement d'un toponyme à un lieu Pleiades peut être ambigu.
MATCH (e:HistoricalEvent)-[d:DOCUMENTED_BY]->(s:Source) OPTIONAL MATCH (e)-[o:OCCURRED_AT]->(p:Place) RETURN e.event_id AS evenement, e.year_bce AS annee_av_JC, e.label AS libelle, p.title AS lieu_pleiades, p.lat AS lat, p.lon AS lon, d.citation AS citation, o.method AS appariement, o.uncertainty AS incertitude ORDER BY evenement;

// Q05 — Incertitude de localisation
// Question : Quels événements sont non localisés ou localisés par un nom porté par plusieurs lieux ?
// Fonctionnement : Remplace l'ancienne requête Q6, qui ne pouvait pas échouer (P3-05) : on liste les localisations réellement incertaines.
// Limites : « nom unique » signifie unique parmi les candidats retenus, pas certitude historique.
MATCH (e:HistoricalEvent) OPTIONAL MATCH (e)-[o:OCCURRED_AT]->(p:Place) WITH e, o, p WHERE p IS NULL OR o.method <> 'nom unique' RETURN e.event_id AS evenement, e.label AS libelle, coalesce(p.title, '— non localisé —') AS lieu, coalesce(o.method, 'aucun lieu') AS appariement, o.uncertainty AS incertitude ORDER BY evenement;

// Q06 — Observations chiffrées par auteur antique
// Question : Quelles valeurs chiffrées (durées, pertes) chaque auteur antique fournit-il ?
// Fonctionnement : Chemin de provenance événement → observation → source → auteur.
// Limites : 8 observations curées seulement ; leur rareté est elle-même un résultat (Q1).
MATCH (e:HistoricalEvent)-[:HAS_OBSERVATION]->(o:Observation)-[m:MENTIONED_IN]->(s:Source)-[:WRITTEN_BY]->(a:Author) RETURN e.label AS evenement, o.observation_type AS observation, o.value AS valeur, o.unit AS unite, a.name AS auteur, m.citation AS citation, m.verified AS passage_verifie ORDER BY evenement;

// Q07 — Couverture des sources
// Question : Combien de mentions vérifiées chaque œuvre fournit-elle, et de quelle portée ?
// Fonctionnement : Agrège les mentions vérifiées par auteur et par portée (segment complet, trajet partiel, durée, pertes, hors sujet, doublon…).
// Limites : Seules les mentions chiffrées repérées puis lues sont présentes ; une absence n'est pas une preuve d'absence dans la source.
MATCH (o:VerifiedObservation)-[:EXTRACTED_FROM]->(:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) RETURN a.name AS auteur, o.portee AS portee, count(DISTINCT o) AS mentions ORDER BY auteur, mentions DESC;

// Q08 — Comparaison entre auteurs
// Question : Que disent les autres auteurs (Diodore, Plutarque, puis Quinte-Curce, Justin, Strabon, Pline) par rapport à Arrien ?
// Fonctionnement : Isole les mentions qui ne viennent pas d'Arrien et leur relation déclarée à Arrien (concordance, ajout, divergence).
// Limites : Lecture de traductions (Quinte-Curce : texte latin) ; la relation à Arrien n'est déclarée que pour les mentions de DM2 ; pour la révision, voir Q19 (règle de comparaison déclarée).
MATCH (o:VerifiedObservation)-[:EXTRACTED_FROM]->(p:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) WHERE a.name <> 'Arrien' RETURN a.name AS auteur, p.citation AS citation, o.portee AS portee, o.valeur AS valeur, o.relation_arrien AS relation_avec_arrien ORDER BY auteur, citation;

// Q09 — Contradictions et concordances
// Question : Où les sources se contredisent-elles, s'accordent-elles, ou ne sont-elles pas comparables ?
// Fonctionnement : Lit les relations d'analyse établies à la lecture (DM2).
// Limites : Relations d'analyse, pas des faits de source : elles reflètent notre lecture vérifiée.
MATCH (a)-[r:DIVERGES_FROM|NOT_COMPARABLE_WITH|AGREES_WITH]->(b) RETURN type(r) AS relation, coalesce(a.cand_id, a.obs_id) AS de, coalesce(b.cand_id, b.obs_id) AS vers, coalesce(r.sujet, r.raison) AS sujet, r.valeurs AS valeurs;

// Q10 — Informations manquantes : segments sans coût
// Question : Pour quels segments du récit aucun coût de déplacement n'est-il documenté ?
// Fonctionnement : Pour chaque segment narratif, liste ce qui le documente.
// Limites : Un segment narratif est une succession dans le récit, pas une route.
MATCH (g:NarrativeSegment) OPTIONAL MATCH (o:VerifiedObservation)-[:DOCUMENTS]->(g) WITH g, collect(DISTINCT o.portee) AS portees RETURN g.segment AS segment, g.cout_segment_complet AS cout_complet, g.cout_partiel_n AS portions, portees ORDER BY segment;

// Q11 — Matrice de disponibilité
// Question : Les conditions d'un test d'optimalité sont-elles documentées ?
// Fonctionnement : Joint chaque condition (issue d'E2) aux mentions vérifiées qui l'informent.
// Limites : Le statut est attribué par l'analyse (Audit/11 §5.4) ; la base en rend la preuve consultable.
MATCH (c:TestabilityCondition) OPTIONAL MATCH (o:VerifiedObservation)-[:INFORMS]->(c) RETURN c.code AS code, c.condition AS condition, c.statut AS statut, count(o) AS observations ORDER BY code;

// Q12 — Chaînes de provenance d'une condition
// Question : Sur quels passages, de quelles œuvres et de quels auteurs repose une condition donnée ?
// Fonctionnement : Parcours de chemins à cinq sauts auteur → œuvre → passage → mention → condition : c'est le type de requête qu'une base relationnelle exprime mal (P2-16).
// Limites : Seules les mentions classées sont reliées à une condition.
:param code => "C-seg";
MATCH path = (a:Author)<-[:WRITTEN_BY]-(s:Source)<-[:IN_SOURCE]-(p:Passage)<-[:EXTRACTED_FROM]-(o:VerifiedObservation)-[:INFORMS]->(c:TestabilityCondition {code: $code}) RETURN a.name AS auteur, s.work AS oeuvre, p.citation AS passage, o.cand_id AS mention, o.portee AS portee, o.valeur AS valeur, o.unite AS unite, length(path) AS longueur ORDER BY passage;

// Q13 — Plus court chemin de provenance
// Question : Quel est le lien documentaire le plus direct entre un auteur et une condition de testabilité ?
// Fonctionnement : Algorithme de plus court chemin (en nombre de relations) de Neo4j.
// Limites : Plus court en nombre de liens, sans pondération de fiabilité.
:param auteur => "Arrien";
:param code => "D";
MATCH (a:Author {name: $auteur}), (c:TestabilityCondition {code: $code}) MATCH path = shortestPath((a)-[*..8]-(c)) RETURN [n IN nodes(path) | coalesce(n.name, n.work, n.label, n.citation, n.cand_id, n.segment, n.code)] AS chemin, [r IN relationships(path) | type(r)] AS relations, length(path) AS longueur;

// Q14 — Nœuds orphelins
// Question : Des entités sont-elles isolées, sans aucune relation ?
// Fonctionnement : Recherche les nœuds de degré nul.
// Limites : Un lieu Pleiades sans période ni connexion peut être isolé sans erreur d'import.
MATCH (n) WHERE NOT (n)--() RETURN labels(n)[0] AS type, count(*) AS orphelins ORDER BY orphelins DESC;

// Q15 — Unicité des identifiants
// Question : Un même identifiant apparaît-il deux fois ?
// Fonctionnement : Compare, pour chaque type, le nombre de nœuds et le nombre d'identifiants distincts.
// Limites : Les contraintes d'unicité l'interdisent déjà ; la requête le vérifie.
:param checks => [{"label": "Place", "key": "place_id"}, {"label": "HistoricalEvent", "key": "event_id"}, {"label": "Source", "key": "source_id"}, {"label": "Author", "key": "name"}, {"label": "Observation", "key": "obs_id"}, {"label": "VerifiedObservation", "key": "cand_id"}, {"label": "Passage", "key": "citation"}, {"label": "NarrativeSegment", "key": "segment"}, {"label": "TestabilityCondition", "key": "code"}, {"label": "HistoricalPeriod", "key": "name"}, {"label": "Army", "key": "army_id"}, {"label": "Resource", "key": "res_id"}, {"label": "Leg", "key": "leg_id"}, {"label": "Route", "key": "route_id"}, {"label": "WeatherZone", "key": "zone_id"}, {"label": "Constraint", "key": "constraint_id"}, {"label": "Parameter", "key": "param_id"}, {"label": "ResistanceCriterion", "key": "crit_id"}];
UNWIND $checks AS c CALL (c) { MATCH (n) WHERE c.label IN labels(n) RETURN count(n) AS total, count(DISTINCT n[c.key]) AS distincts } RETURN c.label AS type, total, distincts, total - distincts AS doublons;

// Q16 — Voisinage documentaire d'un lieu d'événement
// Question : Quels lieux le gazetteer Pleiades relie-t-il au lieu d'un événement ?
// Fonctionnement : Lit la relation « connectsWith » de Pleiades autour du lieu.
// Limites : Relation non datée et non routière : elle ne prouve aucun passage d'Alexandre.
:param event_id => "E04";
MATCH (e:HistoricalEvent {event_id: $event_id})-[:OCCURRED_AT]->(p:Place)-[c:GEOGRAPHIC_CONNECTION]-(q:Place) RETURN p.title AS lieu, q.title AS lieu_relie, c.validity AS validite, c.uncertainty AS datation LIMIT 25;

// Q17 — Matrice v2 : statut, nature et couverture
// Question : Pour chaque condition : statut avant et après la révision, nature de l'information, couverture et nombre d'éléments qui l'informent ?
// Fonctionnement : Lit les propriétés v2 de chaque condition et compte observations, décisions et divisions reliées par INFORMS (matrice v2).
// Limites : Les statuts sont attribués par l'analyse (src/graphs/availability_v2.py) ; la base rend leurs preuves consultables.
MATCH (c:TestabilityCondition) OPTIONAL MATCH (o)-[r:INFORMS]->(c) WHERE r.matrice IN ['v2', 'v1+v2'] RETURN c.code AS code, c.statut AS statut_v1, c.statut_v2 AS statut_v2, c.nature AS nature, c.couverture AS couverture, c.unite_de_compte AS denominateur, count(DISTINCT o) AS elements_informants ORDER BY code;

// Q18 — Observations, sources et traditions d'une condition
// Question : Quels auteurs, quelles traditions et combien d'observations informent une condition donnée ?
// Fonctionnement : Remonte de la condition aux observations, puis aux passages, œuvres et auteurs, et aux traditions (indépendance établie ou non).
// Limites : L'indépendance n'est établie qu'entre Arrien et la vulgate, et pour Hérodote et Xénophon.
:param code => "C-seg";
MATCH (o)-[r:INFORMS]->(c:TestabilityCondition {code: $code}) WHERE r.matrice IN ['v2', 'v1+v2'] AND (o:VerifiedObservation OR o:Observation) OPTIONAL MATCH (o)-[:IN_TRADITION]->(t:Tradition) OPTIONAL MATCH (o)-[:EXTRACTED_FROM|MENTIONED_IN]->(x)-[:IN_SOURCE|WRITTEN_BY*0..1]->(s:Source)-[:WRITTEN_BY]->(a:Author) RETURN coalesce(a.name, o.auteur) AS auteur, t.name AS tradition, t.independance_etablie AS independance_etablie, count(DISTINCT o) AS observations, collect(DISTINCT coalesce(o.cand_id, o.obs_id))[..12] AS exemples ORDER BY observations DESC;

// Q19 — Concordances, contradictions et différences de contexte
// Question : Pour une condition, où les sources concordent-elles, se contredisent-elles, ou ne parlent-elles pas de la même chose ?
// Fonctionnement : Lit les relations de comparaison qualifiées par la règle déclarée (même grandeur et même périmètre ; concordance si l'écart relatif ≤ 10 %).
// Limites : Relations d'analyse ; une contradiction n'est jamais tranchée (pas de moyenne, pas de vote).
:param code => "D";
MATCH (a)-[r:AGREES_WITH|DIVERGES_FROM|NOT_COMPARABLE_WITH]->(b) WHERE r.condition = $code RETURN r.groupe AS groupe, r.sujet AS grandeur, type(r) AS relation, coalesce(a.cand_id, a.obs_id) AS a, coalesce(b.cand_id, b.obs_id) AS b, r.ecart_relatif AS ecart_relatif, r.independantes AS traditions_differentes, r.perimetres AS perimetres ORDER BY groupe, relation;

// Q20 — Informations manquantes d'une condition
// Question : Qu'est-ce qui manque pour une condition, et s'agit-il d'une absence de donnée, d'une impossibilité d'identification ou d'une hypothèse non vérifiable ?
// Fonctionnement : Chaque lacune est un nœud relié à sa condition et, si elle est localisée, au segment, à l'épisode ou à la décision qu'elle concerne.
// Limites : Une lacune signifie « non trouvé dans les sources lues », jamais « inexistant ».
:param code => "C-seg";
MATCH (g:InformationGap)-[:MISSING_FOR]->(c:TestabilityCondition {code: $code}) OPTIONAL MATCH (g)-[:CONCERNS]->(x) RETURN g.nature AS nature, g.description AS manque, coalesce(x.segment, x.event_id, x.did, '—') AS concerne, g.type_de_limite AS type_de_limite ORDER BY nature, concerne;

// Q21 — Décisions documentées et leurs preuves
// Question : Quelles décisions d'itinéraire les sources attestent-elles, avec quel passage et quel motif ?
// Fonctionnement : Chemin décision → passage → œuvre → auteur ; chaque extrait a été vérifié dans le chapitre.
// Limites : Inventaire non exhaustif ; il décrit des choix attestés, sans juger leur qualité.
MATCH (d:DocumentedDecision)-[e:EVIDENCED_BY]->(p:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) OPTIONAL MATCH (d)-[:AT_SEGMENT]->(g:NarrativeSegment) RETURN d.did AS decision, g.segment AS segment, d.choix AS choix, d.option_retenue AS option_retenue, d.motif_rapporte AS motif, a.name AS auteur, p.citation AS passage, e.extrait AS extrait, e.verifie AS verifie ORDER BY decision, passage;

// Q22 — Justification d'un statut (avant / après)
// Question : Pourquoi une condition a-t-elle tel statut, et qu'est-ce qui a changé depuis la v1 ?
// Fonctionnement : Rassemble les propriétés v1 et v2 de la condition et ses composantes.
// Limites : La justification est un texte calculé à partir des données ; ses chiffres sont recalculés à chaque reconstruction.
:param code => "D";
MATCH (c:TestabilityCondition {code: $code}) OPTIONAL MATCH (k:ConditionComponent)-[:COMPONENT_OF]->(c) WITH c, k ORDER BY k.component_id RETURN c.code AS code, c.statut AS statut_v1, c.constat AS constat_v1, c.statut_v2 AS statut_v2, c.justification_v2 AS justification, c.consequence_v2 AS consequence, c.ce_qui_est_etabli AS etabli, c.limite AS limite, collect(k.composante + ' : ' + k.statut) AS composantes;

// Q23 — Absence de données ou impossibilité d'identification
// Question : Pour chaque condition, combien de manques relèvent d'une absence de donnée, d'une impossibilité d'identification, d'une incertitude ou d'une hypothèse non vérifiable ?
// Fonctionnement : Agrège les lacunes par nature.
// Limites : Compte des lacunes, pas une note : les lacunes n'ont pas le même poids.
MATCH (g:InformationGap)-[:MISSING_FOR]->(c:TestabilityCondition) RETURN c.code AS code, g.nature AS nature, count(*) AS manques ORDER BY code, nature;

// Q24 — Contraintes applicables à l'armée sur un itinéraire
// Question : Quelles contraintes (neige, chaleur, eau, vivres…) s'appliquent à l'armée sur chaque arc d'une route ?
// Fonctionnement : Chemin Route → Leg → Constraint → Army (relations SUBJECT_TO et APPLIES_TO du sujet). Les Route sont les itinéraires décrits par les sources (étapes attestées, tracé inconnu).
// Limites : Les contraintes climatiques viennent de normales modernes (approximation déclarée) ; une Route documentée n'est ni optimisée ni recommandée.
:param route_id => "DOC-PG-PORTES";
MATCH (r:Route {route_id: $route_id})-[h:HAS_LEG]->(l:Leg)-[s:SUBJECT_TO]->(c:Constraint)-[:APPLIES_TO]->(a:Army) RETURN h.ordre AS ordre, l.leg_id AS arc, l.option AS option, c.type AS contrainte, c.contraignant AS contraignant, s.mois AS mois_concernes, c.description AS description ORDER BY ordre, contrainte;

// Q25 — Arcs praticables selon le mois
// Question : Pour un cas et un mois donnés, quels arcs traversent une zone de neige, de chaleur ou de fortes pluies ?
// Fonctionnement : Lit les normales mensuelles des zones traversées (CROSSES) et applique les seuils du protocole v3 (C).
// Limites : Résolution d'environ 50 km : un col étroit peut être plus enneigé que la cellule.
:param cas => "HK";
:param mois => 3;
MATCH (l:Leg {cas: $cas})-[:CROSSES]->(z:WeatherZone) WITH l, max(z.neige[$mois - 1]) AS neige, max(z.tmax[$mois - 1]) AS tmax, max(z.pluie[$mois - 1]) AS pluie RETURN l.leg_id AS arc, l.option AS option, round(neige, 2) AS neige_mm_j, round(tmax, 1) AS tmax_c, round(pluie, 2) AS pluie_mm_j, neige >= 1.0 AS alerte_neige, tmax >= 35.0 AS alerte_chaleur ORDER BY arc;

// Q26 — Zones climatiques sensibles
// Question : Quelles zones dépassent un seuil de chaleur ou de neige pour un mois donné ?
// Fonctionnement : Filtre les zones sur les seuils déclarés.
// Limites : Normales 2001–2025, pas le climat de 334–323.
:param mois => 7;
MATCH (z:WeatherZone) WHERE z.tmax[$mois - 1] >= 35.0 OR z.neige[$mois - 1] >= 1.0 RETURN z.zone_id AS zone, z.nom AS nom, z.altitude_m AS altitude_m, z.tmax[$mois - 1] AS tmax_c, z.neige[$mois - 1] AS neige_mm_j ORDER BY tmax_c DESC;

// Q27 — Provenance d'un critère de résistance
// Question : Sur quelles observations, passages, œuvres et auteurs repose un critère de résistance d'un épisode ?
// Fonctionnement : Remonte du critère aux observations (MEASURES), puis aux passages et aux auteurs.
// Limites : « retenu = false » : observation d'un autre périmètre, consignée mais hors du critère.
:param crit_id => "E08-R1";
MATCH (c:ResistanceCriterion {crit_id: $crit_id})<-[m:MEASURES]-(o) OPTIONAL MATCH (o)-[:EXTRACTED_FROM|MENTIONED_IN]->(x)-[:IN_SOURCE|WRITTEN_BY*0..1]->(s:Source)-[:WRITTEN_BY]->(a:Author) RETURN c.episode AS episode, c.critere AS critere, coalesce(o.cand_id, o.obs_id) AS observation, m.retenu AS retenu, coalesce(o.valeur, toString(o.value)) AS valeur, coalesce(o.unite, o.unit) AS unite, o.repere AS extrait, coalesce(x.citation, o.citation) AS passage, a.name AS auteur ORDER BY observation;

// Q28 — Entrées du solveur logistique
// Question : Pour un cas d'étude : arcs, nœuds de départ et d'arrivée (eau, vivres), distances et zones climatiques ?
// Fonctionnement : Même lecture que src/graphs/logistics_kg.solver_inputs, qui alimente le solveur.
// Limites : Un corridor modélisé n'est pas une route attestée.
:param cas => "GD";
MATCH (l:Leg {cas: $cas})-[:DEPARTS_FROM]->(a:Place), (l)-[:ARRIVES_AT]->(b:Place) MATCH (l)-[c:CROSSES]->(z:WeatherZone) WITH l, a, b, z ORDER BY c.ordre WITH l, a, b, collect(z.zone_id) AS zones RETURN l.leg_id AS arc, a.case_node AS de, b.case_node AS vers, a.eau AS eau_de, b.eau AS eau_vers, b.vivres AS vivres_vers, l.distance_bas_km AS distance_bas_km, l.distance_haut_km AS distance_haut_km, l.altitude_max_m AS altitude_max_m, zones ORDER BY arc;

// Q29 — Effectifs de l'armée dans le temps
// Question : Quels effectifs, renforts et démobilisations les sources donnent-elles, et où ?
// Fonctionnement : Relations documentaires HAS_RESOURCE (avec source_id).
// Limites : Effectifs d'auteurs différents, parfois contradictoires ; un renfort n'est pas un effectif total.
MATCH (a:Army)-[h:HAS_RESOURCE]->(r:Resource) RETURN h.annee AS annee, h.obs_id AS observation, h.nature AS nature, r.res_id AS ressource, h.bas AS bas, h.haut AS haut, h.citation AS passage ORDER BY annee, observation, ressource;

// Q30 — Classement de résistance des épisodes
// Question : Quel est le rang de résistance observée de chaque épisode de confrontation, et son incertitude ?
// Fonctionnement : Propriétés calculées par SMAA (protocole v3, A).
// Limites : Résistance OBSERVÉE dans les sources ; aucune valeur de recommandation.
MATCH (e:HistoricalEvent) WHERE e.resistance_classable IS NOT NULL RETURN e.event_id AS episode, e.label AS libelle, e.year_bce AS annee, e.resistance_classable AS classable, e.resistance_rang_moyen AS rang_moyen, e.resistance_rang_p05 AS rang_p05, e.resistance_rang_p95 AS rang_p95, e.D_bas AS D_bas, e.D_haut AS D_haut ORDER BY classable DESC, rang_moyen;
