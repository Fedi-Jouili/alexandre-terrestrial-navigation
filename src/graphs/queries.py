"""Requêtes Cypher documentées du graphe de provenance (validation finale, P2-16).

Chaque requête répond à une question scientifique précise. Les résultats ne sont jamais écrits ici : ils sont
produits par tools/neo4j_validate.py (neo4j/validation/) et affichés par le dashboard. Les paramètres sont
toujours passés séparément ($param), jamais concaténés dans le texte Cypher.

Règles du projet rappelées dans les requêtes :
- une relation GEOGRAPHIC_CONNECTION reprend la relation « connectsWith » du gazetteer Pleiades : elle n'est ni
  datée ni une route antique attestée ;
- FOLLOWED_BY et NarrativeSegment décrivent une succession dans le récit d'Arrien, pas un itinéraire attesté ;
- aucune requête ne classe des lieux réels ni ne construit d'itinéraire alternatif.
"""
from __future__ import annotations

# Types de relations qui affirment un fait tiré d'une source : chacune doit porter `source_id`.
DOCUMENTARY = ["WRITTEN_BY", "DOCUMENTED_BY", "BELONGS_TO_PERIOD", "OCCURRED_AT", "HAS_OBSERVATION", "MENTIONED_IN",
               "FOLLOWED_BY", "GEOGRAPHIC_CONNECTION", "IN_SOURCE", "EXTRACTED_FROM", "DOCUMENTS", "EVIDENCED_BY",
               "HAS_RESOURCE", "FROM_SOURCE", "IN_PERIOD"]
# Relations d'analyse, établies par la lecture du projet (DM2) et non par une source : pas de `source_id`.
ANALYTIC = ["DUPLICATE_OF", "FROM_EVENT", "TO_EVENT", "INFORMS", "DIVERGES_FROM", "NOT_COMPARABLE_WITH", "AGREES_WITH",
            # révision de la matrice (2026-12-12) : rattachements et classements établis par le projet
            "IN_TRADITION", "AT_SEGMENT", "AT_EVENT", "COMPONENT_OF", "MISSING_FOR", "CONCERNS",
            # logistique de marche (mission v3) : schéma du sujet et rattachements du projet
            "DEPARTS_FROM", "ARRIVES_AT", "CROSSES", "SUBJECT_TO", "APPLIES_TO", "HAS_LEG", "FOR_ARMY", "MEASURES",
            "ASSESSES", "LOCATED_AT",
            # réseaux expérimentaux abstraits (couplage graphe – solveurs) : appartenance au réseau
            "IN_NETWORK", "IN_REGION", "HAS_STATUS", "ASSUMES", "HAS_SOLUTION", "VALIDATES",
            "USES_PARAMETERS", "USES_SOURCE", "USES_SEGMENT", "GEO_STEP",
            # comparaison rétrospective des tronçons d'Alexandre : étapes documentées imposées, dans l'ordre
            "VIA"]

QUERIES = [
    dict(id="Q01", titre="Inventaire des nœuds",
         question="Que contient la base, par type d'entité ?",
         cypher="MATCH (n) RETURN labels(n)[0] AS type, count(*) AS n ORDER BY n DESC",
         fonctionnement="Compte les nœuds par étiquette principale.",
         limites="Un inventaire ne dit rien de la qualité des entités."),
    dict(id="Q02", titre="Inventaire des relations",
         question="Quels liens relient les entités, et combien ?",
         cypher="MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS n ORDER BY n DESC",
         fonctionnement="Compte les relations par type.",
         limites="GEOGRAPHIC_CONNECTION (Pleiades) n'est pas une route ; FOLLOWED_BY est une succession narrative."),
    dict(id="Q03", titre="Provenance des relations documentaires",
         question="Chaque relation qui affirme un fait cite-t-elle sa source ?",
         cypher="MATCH ()-[r]->() WHERE type(r) IN $documentary "
                "RETURN type(r) AS relation, count(*) AS total, "
                "sum(CASE WHEN r.source_id IS NULL OR r.source_id IN ['', 'inconnue'] THEN 1 ELSE 0 END) AS sans_source "
                "ORDER BY relation",
         params=dict(documentary=DOCUMENTARY),
         fonctionnement="Pour chaque type documentaire, compte les relations sans `source_id` ou avec une source de "
                        "repli (« inconnue », chaîne vide), ce que la v1 ne détectait pas (P1-07).",
         limites="Vérifie la présence d'une source, pas l'exactitude de la citation (vérifiée à la lecture, DM2)."),
    dict(id="Q04", titre="Chronologie documentée",
         question="Quels événements de la campagne, quand, où, et selon quel passage d'Arrien ?",
         cypher="MATCH (e:HistoricalEvent)-[d:DOCUMENTED_BY]->(s:Source) "
                "OPTIONAL MATCH (e)-[o:OCCURRED_AT]->(p:Place) "
                "RETURN e.event_id AS evenement, e.year_bce AS annee_av_JC, e.label AS libelle, p.title AS lieu_pleiades, "
                "p.lat AS lat, p.lon AS lon, d.citation AS citation, o.method AS appariement, o.uncertainty AS incertitude "
                "ORDER BY evenement",
         fonctionnement="Joint chaque événement à son passage d'Arrien et, s'il existe, à son lieu Pleiades.",
         limites="Années conventionnelles ; l'appariement d'un toponyme à un lieu Pleiades peut être ambigu."),
    dict(id="Q05", titre="Incertitude de localisation",
         question="Quels événements sont non localisés ou localisés par un nom porté par plusieurs lieux ?",
         cypher="MATCH (e:HistoricalEvent) OPTIONAL MATCH (e)-[o:OCCURRED_AT]->(p:Place) "
                "WITH e, o, p WHERE p IS NULL OR o.method <> 'nom unique' "
                "RETURN e.event_id AS evenement, e.label AS libelle, coalesce(p.title, '— non localisé —') AS lieu, "
                "coalesce(o.method, 'aucun lieu') AS appariement, o.uncertainty AS incertitude ORDER BY evenement",
         fonctionnement="Remplace l'ancienne requête Q6, qui ne pouvait pas échouer (P3-05) : on liste les "
                        "localisations réellement incertaines.",
         limites="« nom unique » signifie unique parmi les candidats retenus, pas certitude historique."),
    dict(id="Q06", titre="Observations chiffrées par auteur antique",
         question="Quelles valeurs chiffrées (durées, pertes) chaque auteur antique fournit-il ?",
         cypher="MATCH (e:HistoricalEvent)-[:HAS_OBSERVATION]->(o:Observation)-[m:MENTIONED_IN]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "RETURN e.label AS evenement, o.observation_type AS observation, o.value AS valeur, o.unit AS unite, "
                "a.name AS auteur, m.citation AS citation, m.verified AS passage_verifie ORDER BY evenement",
         fonctionnement="Chemin de provenance événement → observation → source → auteur.",
         limites="8 observations curées seulement ; leur rareté est elle-même un résultat (Q1)."),
    dict(id="Q07", titre="Couverture des sources",
         question="Combien de mentions vérifiées chaque œuvre fournit-elle, et de quelle portée ?",
         cypher="MATCH (o:VerifiedObservation)-[:EXTRACTED_FROM]->(:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "RETURN a.name AS auteur, o.portee AS portee, count(DISTINCT o) AS mentions ORDER BY auteur, mentions DESC",
         fonctionnement="Agrège les mentions vérifiées par auteur et par portée (segment complet, trajet partiel, "
                        "durée, pertes, hors sujet, doublon…).",
         limites="Seules les mentions chiffrées repérées puis lues sont présentes ; une absence n'est pas une "
                 "preuve d'absence dans la source."),
    dict(id="Q08", titre="Comparaison entre auteurs",
         question="Que disent les autres auteurs (Diodore, Plutarque, puis Quinte-Curce, Justin, Strabon, Pline) par "
                  "rapport à Arrien ?",
         cypher="MATCH (o:VerifiedObservation)-[:EXTRACTED_FROM]->(p:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "WHERE a.name <> 'Arrien' "
                "RETURN a.name AS auteur, p.citation AS citation, o.portee AS portee, o.valeur AS valeur, "
                "o.relation_arrien AS relation_avec_arrien ORDER BY auteur, citation",
         fonctionnement="Isole les mentions qui ne viennent pas d'Arrien et leur relation déclarée à Arrien "
                        "(concordance, ajout, divergence).",
         limites="Lecture de traductions (Quinte-Curce : texte latin) ; la relation à Arrien n'est déclarée que pour "
                 "les mentions de DM2 ; pour la révision, voir Q19 (règle de comparaison déclarée)."),
    dict(id="Q09", titre="Contradictions et concordances",
         question="Où les sources se contredisent-elles, s'accordent-elles, ou ne sont-elles pas comparables ?",
         cypher="MATCH (a)-[r:DIVERGES_FROM|NOT_COMPARABLE_WITH|AGREES_WITH]->(b) "
                "RETURN type(r) AS relation, coalesce(a.cand_id, a.obs_id) AS de, coalesce(b.cand_id, b.obs_id) AS vers, "
                "coalesce(r.sujet, r.raison) AS sujet, r.valeurs AS valeurs",
         fonctionnement="Lit les relations d'analyse établies à la lecture (DM2).",
         limites="Relations d'analyse, pas des faits de source : elles reflètent notre lecture vérifiée."),
    dict(id="Q10", titre="Informations manquantes : segments sans coût",
         question="Pour quels segments du récit aucun coût de déplacement n'est-il documenté ?",
         cypher="MATCH (g:NarrativeSegment) "
                "OPTIONAL MATCH (o:VerifiedObservation)-[:DOCUMENTS]->(g) "
                "WITH g, collect(DISTINCT o.portee) AS portees "
                "RETURN g.segment AS segment, g.cout_segment_complet AS cout_complet, g.cout_partiel_n AS portions, "
                "portees ORDER BY segment",
         fonctionnement="Pour chaque segment narratif, liste ce qui le documente.",
         limites="Un segment narratif est une succession dans le récit, pas une route."),
    dict(id="Q11", titre="Matrice de disponibilité",
         question="Les conditions d'un test d'optimalité sont-elles documentées ?",
         cypher="MATCH (c:TestabilityCondition) OPTIONAL MATCH (o:VerifiedObservation)-[:INFORMS]->(c) "
                "RETURN c.code AS code, c.condition AS condition, c.statut AS statut, count(o) AS observations "
                "ORDER BY code",
         fonctionnement="Joint chaque condition (issue d'E2) aux mentions vérifiées qui l'informent.",
         limites="Le statut est attribué par l'analyse (suivi/Audit/11 §5.4) ; la base en rend la preuve consultable."),
    dict(id="Q12", titre="Chaînes de provenance d'une condition",
         question="Sur quels passages, de quelles œuvres et de quels auteurs repose une condition donnée ?",
         cypher="MATCH path = (a:Author)<-[:WRITTEN_BY]-(s:Source)<-[:IN_SOURCE]-(p:Passage)<-[:EXTRACTED_FROM]-"
                "(o:VerifiedObservation)-[:INFORMS]->(c:TestabilityCondition {code: $code}) "
                "RETURN a.name AS auteur, s.work AS oeuvre, p.citation AS passage, o.cand_id AS mention, "
                "o.portee AS portee, o.valeur AS valeur, o.unite AS unite, length(path) AS longueur ORDER BY passage",
         params=dict(code="C-seg"),
         fonctionnement="Parcours de chemins à cinq sauts auteur → œuvre → passage → mention → condition : c'est "
                        "le type de requête qu'une base relationnelle exprime mal (P2-16).",
         limites="Seules les mentions classées sont reliées à une condition."),
    dict(id="Q13", titre="Plus court chemin de provenance",
         question="Quel est le lien documentaire le plus direct entre un auteur et une condition de testabilité ?",
         cypher="MATCH (a:Author {name: $auteur}), (c:TestabilityCondition {code: $code}) "
                "MATCH path = shortestPath((a)-[*..8]-(c)) "
                "RETURN [n IN nodes(path) | coalesce(n.name, n.work, n.label, n.citation, n.cand_id, n.segment, n.code)] AS chemin, "
                "[r IN relationships(path) | type(r)] AS relations, length(path) AS longueur",
         params=dict(auteur="Arrien", code="D"),
         fonctionnement="Algorithme de plus court chemin (en nombre de relations) de Neo4j.",
         limites="Plus court en nombre de liens, sans pondération de fiabilité."),
    dict(id="Q14", titre="Nœuds orphelins",
         question="Des entités sont-elles isolées, sans aucune relation ?",
         cypher="MATCH (n) WHERE NOT (n)--() RETURN labels(n)[0] AS type, count(*) AS orphelins ORDER BY orphelins DESC",
         fonctionnement="Recherche les nœuds de degré nul.",
         limites="Un lieu Pleiades sans période ni connexion peut être isolé sans erreur d'import."),
    dict(id="Q15", titre="Unicité des identifiants",
         question="Un même identifiant apparaît-il deux fois ?",
         cypher="UNWIND $checks AS c CALL (c) { MATCH (n) WHERE c.label IN labels(n) "
                "RETURN count(n) AS total, count(DISTINCT n[c.key]) AS distincts } "
                "RETURN c.label AS type, total, distincts, total - distincts AS doublons",
         params=dict(checks=[dict(label=l, key=k) for l, k in (
             ("Place", "place_id"), ("HistoricalEvent", "event_id"), ("Source", "source_id"), ("Author", "name"),
             ("Observation", "obs_id"), ("VerifiedObservation", "cand_id"), ("Passage", "citation"),
             ("NarrativeSegment", "segment"), ("TestabilityCondition", "code"), ("HistoricalPeriod", "name"),
             ("Army", "army_id"), ("Resource", "res_id"), ("Leg", "leg_id"), ("Route", "route_id"),
             ("WeatherZone", "zone_id"), ("Constraint", "constraint_id"), ("Parameter", "param_id"),
             ("ResistanceCriterion", "crit_id"), ("Network", "net_id"), ("NetNode", "uid"), ("NetLeg", "uid"),
             ("NetZone", "uid"), ("NetConstraint", "uid"), ("NetVehicle", "uid"), ("NetRoute", "uid"))]),
         fonctionnement="Compare, pour chaque type, le nombre de nœuds et le nombre d'identifiants distincts.",
         limites="Les contraintes d'unicité l'interdisent déjà ; la requête le vérifie."),
    dict(id="Q16", titre="Voisinage documentaire d'un lieu d'événement",
         question="Quels lieux le gazetteer Pleiades relie-t-il au lieu d'un événement ?",
         cypher="MATCH (e:HistoricalEvent {event_id: $event_id})-[:OCCURRED_AT]->(p:Place)-[c:GEOGRAPHIC_CONNECTION]-(q:Place) "
                "RETURN p.title AS lieu, q.title AS lieu_relie, c.validity AS validite, c.uncertainty AS datation LIMIT 25",
         params=dict(event_id="E04"),
         fonctionnement="Lit la relation « connectsWith » de Pleiades autour du lieu.",
         limites="Relation non datée et non routière : elle ne prouve aucun passage d'Alexandre."),
]

# --- Révision de la matrice de testabilité (2026-12-12) : chaque condition consultable avec ses preuves.
V2 = "r.matrice IN ['v2', 'v1+v2']"
QUERIES += [
    dict(id="Q17", titre="Matrice v2 : statut, nature et couverture",
         question="Pour chaque condition : statut avant et après la révision, nature de l'information, couverture et "
                  "nombre d'éléments qui l'informent ?",
         cypher="MATCH (c:TestabilityCondition) OPTIONAL MATCH (o)-[r:INFORMS]->(c) WHERE " + V2 + " "
                "RETURN c.code AS code, c.statut AS statut_v1, c.statut_v2 AS statut_v2, c.nature AS nature, "
                "c.couverture AS couverture, c.unite_de_compte AS denominateur, count(DISTINCT o) AS elements_informants "
                "ORDER BY code",
         fonctionnement="Lit les propriétés v2 de chaque condition et compte observations, décisions et divisions "
                        "reliées par INFORMS (matrice v2).",
         limites="Les statuts sont attribués par l'analyse (src/graphs/availability_v2.py) ; la base rend leurs "
                 "preuves consultables."),
    dict(id="Q18", titre="Observations, sources et traditions d'une condition",
         question="Quels auteurs, quelles traditions et combien d'observations informent une condition donnée ?",
         cypher="MATCH (o)-[r:INFORMS]->(c:TestabilityCondition {code: $code}) WHERE " + V2 + " "
                "AND (o:VerifiedObservation OR o:Observation) "
                "OPTIONAL MATCH (o)-[:IN_TRADITION]->(t:Tradition) "
                "OPTIONAL MATCH (o)-[:EXTRACTED_FROM|MENTIONED_IN]->(x)-[:IN_SOURCE|WRITTEN_BY*0..1]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "RETURN coalesce(a.name, o.auteur) AS auteur, t.name AS tradition, t.independance_etablie AS independance_etablie, "
                "count(DISTINCT o) AS observations, collect(DISTINCT coalesce(o.cand_id, o.obs_id))[..12] AS exemples "
                "ORDER BY observations DESC",
         params=dict(code="C-seg"),
         fonctionnement="Remonte de la condition aux observations, puis aux passages, œuvres et auteurs, et aux "
                        "traditions (indépendance établie ou non).",
         limites="L'indépendance n'est établie qu'entre Arrien et la vulgate, et pour Hérodote et Xénophon."),
    dict(id="Q19", titre="Concordances, contradictions et différences de contexte",
         question="Pour une condition, où les sources concordent-elles, se contredisent-elles, ou ne parlent-elles "
                  "pas de la même chose ?",
         cypher="MATCH (a)-[r:AGREES_WITH|DIVERGES_FROM|NOT_COMPARABLE_WITH]->(b) WHERE r.condition = $code "
                "RETURN r.groupe AS groupe, r.sujet AS grandeur, type(r) AS relation, coalesce(a.cand_id, a.obs_id) AS a, "
                "coalesce(b.cand_id, b.obs_id) AS b, r.ecart_relatif AS ecart_relatif, r.independantes AS traditions_differentes, "
                "r.perimetres AS perimetres ORDER BY groupe, relation",
         params=dict(code="D"),
         fonctionnement="Lit les relations de comparaison qualifiées par la règle déclarée (même grandeur et même "
                        "périmètre ; concordance si l'écart relatif ≤ 10 %).",
         limites="Relations d'analyse ; une contradiction n'est jamais tranchée (pas de moyenne, pas de vote)."),
    dict(id="Q20", titre="Informations manquantes d'une condition",
         question="Qu'est-ce qui manque pour une condition, et s'agit-il d'une absence de donnée, d'une "
                  "impossibilité d'identification ou d'une hypothèse non vérifiable ?",
         cypher="MATCH (g:InformationGap)-[:MISSING_FOR]->(c:TestabilityCondition {code: $code}) "
                "OPTIONAL MATCH (g)-[:CONCERNS]->(x) "
                "RETURN g.nature AS nature, g.description AS manque, coalesce(x.segment, x.event_id, x.did, '—') AS concerne, "
                "g.type_de_limite AS type_de_limite ORDER BY nature, concerne",
         params=dict(code="C-seg"),
         fonctionnement="Chaque lacune est un nœud relié à sa condition et, si elle est localisée, au segment, à "
                        "l'épisode ou à la décision qu'elle concerne.",
         limites="Une lacune signifie « non trouvé dans les sources lues », jamais « inexistant »."),
    dict(id="Q21", titre="Décisions documentées et leurs preuves",
         question="Quelles décisions d'itinéraire les sources attestent-elles, avec quel passage et quel motif ?",
         cypher="MATCH (d:DocumentedDecision)-[e:EVIDENCED_BY]->(p:Passage)-[:IN_SOURCE]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "OPTIONAL MATCH (d)-[:AT_SEGMENT]->(g:NarrativeSegment) "
                "RETURN d.did AS decision, g.segment AS segment, d.choix AS choix, d.option_retenue AS option_retenue, "
                "d.motif_rapporte AS motif, a.name AS auteur, p.citation AS passage, e.extrait AS extrait, e.verifie AS verifie "
                "ORDER BY decision, passage",
         fonctionnement="Chemin décision → passage → œuvre → auteur ; chaque extrait a été vérifié dans le chapitre.",
         limites="Inventaire non exhaustif ; il décrit des choix attestés, sans juger leur qualité."),
    dict(id="Q22", titre="Justification d'un statut (avant / après)",
         question="Pourquoi une condition a-t-elle tel statut, et qu'est-ce qui a changé depuis la v1 ?",
         cypher="MATCH (c:TestabilityCondition {code: $code}) OPTIONAL MATCH (k:ConditionComponent)-[:COMPONENT_OF]->(c) "
                "WITH c, k ORDER BY k.component_id "
                "RETURN c.code AS code, c.statut AS statut_v1, c.constat AS constat_v1, c.statut_v2 AS statut_v2, "
                "c.justification_v2 AS justification, c.consequence_v2 AS consequence, c.ce_qui_est_etabli AS etabli, "
                "c.limite AS limite, collect(k.composante + ' : ' + k.statut) AS composantes",
         params=dict(code="D"),
         fonctionnement="Rassemble les propriétés v1 et v2 de la condition et ses composantes.",
         limites="La justification est un texte calculé à partir des données ; ses chiffres sont recalculés à "
                 "chaque reconstruction."),
    dict(id="Q23", titre="Absence de données ou impossibilité d'identification",
         question="Pour chaque condition, combien de manques relèvent d'une absence de donnée, d'une impossibilité "
                  "d'identification, d'une incertitude ou d'une hypothèse non vérifiable ?",
         cypher="MATCH (g:InformationGap)-[:MISSING_FOR]->(c:TestabilityCondition) "
                "RETURN c.code AS code, g.nature AS nature, count(*) AS manques ORDER BY code, nature",
         fonctionnement="Agrège les lacunes par nature.",
         limites="Compte des lacunes, pas une note : les lacunes n'ont pas le même poids."),
]

# --- Logistique de marche (mission v3) : schéma du sujet (Army, Place, Leg, Route, WeatherZone, Constraint).
QUERIES += [
    dict(id="Q24", titre="Contraintes applicables à l'armée sur un itinéraire",
         question="Quelles contraintes (neige, chaleur, eau, vivres…) s'appliquent à l'armée sur chaque arc d'une route ?",
         cypher="MATCH (r:Route {route_id: $route_id})-[h:HAS_LEG]->(l:Leg)-[s:SUBJECT_TO]->(c:Constraint)-[:APPLIES_TO]->(a:Army) "
                "RETURN h.ordre AS ordre, l.leg_id AS arc, l.option AS option, c.type AS contrainte, c.contraignant AS contraignant, "
                "s.mois AS mois_concernes, c.description AS description ORDER BY ordre, contrainte",
         params=dict(route_id="DOC-PG-PORTES"),
         fonctionnement="Chemin Route → Leg → Constraint → Army (relations SUBJECT_TO et APPLIES_TO du sujet). Les Route "
                        "sont les itinéraires décrits par les sources (étapes attestées, tracé inconnu).",
         limites="Les contraintes climatiques viennent de normales modernes (approximation déclarée) ; une Route "
                 "documentée n'est ni optimisée ni recommandée."),
    dict(id="Q25", titre="Arcs praticables selon le mois",
         question="Pour un cas et un mois donnés, quels arcs traversent une zone de neige, de chaleur ou de fortes pluies ?",
         cypher="MATCH (l:Leg {cas: $cas})-[:CROSSES]->(z:WeatherZone) "
                "WITH l, max(z.neige[$mois - 1]) AS neige, max(z.tmax[$mois - 1]) AS tmax, max(z.pluie[$mois - 1]) AS pluie "
                "RETURN l.leg_id AS arc, l.option AS option, round(neige, 2) AS neige_mm_j, round(tmax, 1) AS tmax_c, "
                "round(pluie, 2) AS pluie_mm_j, neige >= 1.0 AS alerte_neige, tmax >= 35.0 AS alerte_chaleur ORDER BY arc",
         params=dict(cas="HK", mois=3),
         fonctionnement="Lit les normales mensuelles des zones traversées (CROSSES) et applique les seuils du protocole v3 (C).",
         limites="Résolution d'environ 50 km : un col étroit peut être plus enneigé que la cellule."),
    dict(id="Q26", titre="Zones climatiques sensibles",
         question="Quelles zones dépassent un seuil de chaleur ou de neige pour un mois donné ?",
         cypher="MATCH (z:WeatherZone) WHERE z.tmax[$mois - 1] >= 35.0 OR z.neige[$mois - 1] >= 1.0 "
                "RETURN z.zone_id AS zone, z.nom AS nom, z.altitude_m AS altitude_m, z.tmax[$mois - 1] AS tmax_c, "
                "z.neige[$mois - 1] AS neige_mm_j ORDER BY tmax_c DESC",
         params=dict(mois=7),
         fonctionnement="Filtre les zones sur les seuils déclarés.",
         limites="Normales 2001–2025, pas le climat de 334–323."),
    dict(id="Q27", titre="Provenance d'un critère de résistance",
         question="Sur quelles observations, passages, œuvres et auteurs repose un critère de résistance d'un épisode ?",
         cypher="MATCH (c:ResistanceCriterion {crit_id: $crit_id})<-[m:MEASURES]-(o) "
                "OPTIONAL MATCH (o)-[:EXTRACTED_FROM|MENTIONED_IN]->(x)-[:IN_SOURCE|WRITTEN_BY*0..1]->(s:Source)-[:WRITTEN_BY]->(a:Author) "
                "RETURN c.episode AS episode, c.critere AS critere, coalesce(o.cand_id, o.obs_id) AS observation, m.retenu AS retenu, "
                "coalesce(o.valeur, toString(o.value)) AS valeur, coalesce(o.unite, o.unit) AS unite, o.repere AS extrait, "
                "coalesce(x.citation, o.citation) AS passage, a.name AS auteur ORDER BY observation",
         params=dict(crit_id="E08-R1"),
         fonctionnement="Remonte du critère aux observations (MEASURES), puis aux passages et aux auteurs.",
         limites="« retenu = false » : observation d'un autre périmètre, consignée mais hors du critère."),
    dict(id="Q28", titre="Entrées du solveur logistique",
         question="Pour un cas d'étude : arcs, nœuds de départ et d'arrivée (eau, vivres), distances et zones climatiques ?",
         cypher="MATCH (l:Leg {cas: $cas})-[:DEPARTS_FROM]->(a:Place), (l)-[:ARRIVES_AT]->(b:Place) "
                "MATCH (l)-[c:CROSSES]->(z:WeatherZone) WITH l, a, b, z ORDER BY c.ordre "
                "WITH l, a, b, collect(z.zone_id) AS zones "
                "RETURN l.leg_id AS arc, a.case_node AS de, b.case_node AS vers, a.eau AS eau_de, b.eau AS eau_vers, "
                "b.vivres AS vivres_vers, l.distance_bas_km AS distance_bas_km, l.distance_haut_km AS distance_haut_km, "
                "l.altitude_max_m AS altitude_max_m, zones ORDER BY arc",
         params=dict(cas="GD"),
         fonctionnement="Même lecture que src/graphs/logistics_kg.solver_inputs, qui alimente le solveur.",
         limites="Un corridor modélisé n'est pas une route attestée."),
    dict(id="Q29", titre="Effectifs de l'armée dans le temps",
         question="Quels effectifs, renforts et démobilisations les sources donnent-elles, et où ?",
         cypher="MATCH (a:Army)-[h:HAS_RESOURCE]->(r:Resource) "
                "RETURN h.annee AS annee, h.obs_id AS observation, h.nature AS nature, r.res_id AS ressource, h.bas AS bas, "
                "h.haut AS haut, h.citation AS passage ORDER BY annee, observation, ressource",
         fonctionnement="Relations documentaires HAS_RESOURCE (avec source_id).",
         limites="Effectifs d'auteurs différents, parfois contradictoires ; un renfort n'est pas un effectif total."),
    dict(id="Q30", titre="Classement de résistance des épisodes",
         question="Quel est le rang de résistance observée de chaque épisode de confrontation, et son incertitude ?",
         cypher="MATCH (e:HistoricalEvent) WHERE e.resistance_classable IS NOT NULL "
                "RETURN e.event_id AS episode, e.label AS libelle, e.year_bce AS annee, e.resistance_classable AS classable, "
                "e.resistance_rang_moyen AS rang_moyen, e.resistance_rang_p05 AS rang_p05, e.resistance_rang_p95 AS rang_p95, "
                "e.D_bas AS D_bas, e.D_haut AS D_haut ORDER BY classable DESC, rang_moyen",
         fonctionnement="Propriétés calculées par SMAA (protocole v3, A).",
         limites="Résistance OBSERVÉE dans les sources ; aucune valeur de recommandation."),
]

BY_ID = {q["id"]: q for q in QUERIES}


def run(client, qid: str, **params):
    """Exécute une requête du catalogue (paramètres par défaut, éventuellement remplacés) ; renvoie un DataFrame."""
    q = BY_ID[qid]
    p = dict(q.get("params", {}))
    p.update(params)
    return client.df(q["cypher"], **p)


def write_cypher_file(path) -> None:
    """Régénère neo4j/queries/queries.cypher (usage dans Neo4j Browser) à partir de ce catalogue."""
    import json
    lines = ["// Requêtes scientifiques du graphe de provenance — fichier GÉNÉRÉ depuis src/graphs/queries.py",
             "// (ne pas modifier à la main). Dans Neo4j Browser, définir d'abord les paramètres : :param nom => valeur",
             "// Version v1 (contrôle de provenance trompeur P1-07, requête Q6 tautologique P3-05) : archive/queries_v1.cypher", ""]
    for q in QUERIES:
        lines += [f"// {q['id']} — {q['titre']}", f"// Question : {q['question']}", f"// Fonctionnement : {q['fonctionnement']}",
                  f"// Limites : {q['limites']}"]
        for k, v in q.get("params", {}).items():
            lines.append(f":param {k} => {json.dumps(v, ensure_ascii=False)};")
        lines += [q["cypher"] + ";", ""]
    from pathlib import Path
    Path(path).write_text("\n".join(lines), encoding="utf-8")

# Réseaux expérimentaux abstraits (aucun lieu réel) : requêtes du couplage Neo4j → solveurs → tableau de bord.
# Ce sont les requêtes exécutées par src/logistics/networks.py (lire_neo4j) ; leur texte est repris ici pour la
# documentation et la validation.
QUERIES += [
    dict(id="Q31", titre="Réseaux expérimentaux disponibles",
         question="Quels réseaux abstraits peut-on charger dans les solveurs ?",
         cypher="MATCH (n:Network) OPTIONAL MATCH (l:NetLeg)-[:IN_NETWORK]->(n) "
                "RETURN n.net_id AS reseau, n.topologie AS topologie, n.role AS role, n.version AS version, count(l) AS arcs "
                "ORDER BY reseau",
         fonctionnement="Liste les nœuds Network et compte leurs arcs (IN_NETWORK).",
         limites="Réseaux synthétiques : aucune correspondance avec des lieux réels."),
    dict(id="Q32", titre="Arcs d'un réseau expérimental (entrées du solveur)",
         question="Quels arcs, extrémités, distances et zones traversées le solveur reçoit-il ?",
         cypher="MATCH (l:NetLeg {net_id: $id})-[:DEPARTS_FROM]->(a:NetNode), (l)-[:ARRIVES_AT]->(b:NetNode) "
                "OPTIONAL MATCH (l)-[:CROSSES]->(z:NetZone) "
                "RETURN l.leg_id AS arc, a.node_id AS de, b.node_id AS vers, l.km AS km, l.alt AS altitude, "
                "collect(z.zone_id) AS zones ORDER BY arc",
         params=dict(id="NET-SAISON"),
         fonctionnement="Relations du sujet DEPARTS_FROM, ARRIVES_AT, CROSSES sur les entités expérimentales.",
         limites="Même texte que l'extraction de lire_neo4j, simplifiée pour l'affichage."),
    dict(id="Q33", titre="Contraintes appliquées au véhicule sur chaque arc",
         question="Quelles contraintes (neige, fermeture, autonomies) s'appliquent, sur quels arcs et quels mois ?",
         cypher="MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle) "
                "RETURN l.leg_id AS arc, k.type AS contrainte, s.mois AS mois, k.valeur AS valeur, k.source AS provenance "
                "ORDER BY arc, contrainte",
         params=dict(id="NET-SAISON"),
         fonctionnement="Chemin Leg -SUBJECT_TO-> Constraint -APPLIES_TO-> Vehicle (relations du sujet).",
         limites="Contraintes physiques ou d'exploitation, pas des règles juridiques."),
    dict(id="Q34", titre="Fiche du véhicule d'un réseau",
         question="Quelles caractéristiques du véhicule (vitesse, autonomies, besoins) le modèle utilise-t-il ?",
         cypher="MATCH (v:NetVehicle)-[:IN_NETWORK]->(:Network {net_id: $id}) RETURN v {.*} AS vehicule",
         params=dict(id="NET-SAISON"),
         fonctionnement="Propriétés du nœud NetVehicle (équivalent du Ship du sujet).",
         limites="Ordres de grandeur déclarés, réutilisés pour un véhicule abstrait."),
    dict(id="Q35", titre="Routes calculées enregistrées",
         question="Quels itinéraires calculés ont été enregistrés, et par quels arcs passent-ils ?",
         cypher="MATCH (r:NetRoute)-[h:HAS_LEG]->(l:NetLeg) WITH r, h, l ORDER BY h.ordre "
                "RETURN r.uid AS route, r.net_id AS reseau, r.arrivee_jour AS arrivee, r.methode AS methode, "
                "collect(l.leg_id) AS arcs ORDER BY route",
         fonctionnement="Résultats du solveur réécrits dans le graphe (NetRoute -HAS_LEG-> NetLeg).",
         limites="Itinéraires calculés sur des réseaux abstraits seulement."),
]

BY_ID = {q["id"]: q for q in QUERIES}   # recalculé après l ajout de Q31–Q35
