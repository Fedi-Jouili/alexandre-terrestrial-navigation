"""Toute la campagne (334–323) : Neo4j → Cypher → solveur d'ordre exact → Neo4j. Analyse exploratoire.

Lecture (Cypher) : lieux des épisodes datés (HistoricalEvent -[:OCCURRED_AT]-> Place) et lieux Pleiades de la campagne,
ordre documenté (GeoScenario CAMP-334-323 -[:VIA {order}]-> Place), corridors du relief continu (GEO_STEP du réseau
CAMP-RELIEF : heures de marche au rythme de référence, heures de gué, km) et leur tracé (GeoSegment).
Écriture : lieux absents de la base (Place, campaign_extension), corridors, scénario, extraits vérifiés
(TravelObservation CX…), solutions (GeoSolution CAMP:…, reliées au scénario par HAS_SOLUTION).
Aucune entrée du solveur ne vient d'un fichier : les corridors construits sur le relief sont d'abord importés, puis relus.
Préfixes distincts de ceux des tronçons (ALX-, AX) : la reconstruction des tronçons n'efface rien ici, et inversement.
"""
from __future__ import annotations

from src.graphs import alexandre as GA
from src.retro import alexandre as A, campagne as K

SOURCES = ("gmted2010", "natural_earth", "pleiades", "orbis_v2")
Q_EPISODES = """
MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place) WHERE e.event_id IN $ids
RETURN e.event_id AS id, p.place_id AS lieu, p.title AS titre, p.lon AS lon, p.lat AS lat
"""
Q_LIEUX = "MATCH (p:Place) WHERE p.place_id IN $ids RETURN p.place_id AS lieu, p.title AS titre, p.lon AS lon, p.lat AS lat"
Q_ORDRE = """
MATCH (s:GeoScenario {scenario_id:$id})-[v:VIA]->(p:Place)
RETURN v.order AS ordre, v.code AS code, v.name AS nom, v.role AS role, v.year AS annee, v.citation AS citation,
       v.approximate AS approximatif, p.place_id AS lieu, p.lon AS lon, p.lat AS lat
ORDER BY ordre
"""
Q_CORRIDORS = """
MATCH (a:Place)-[r:GEO_STEP {scenario:$net}]->(b:Place)
RETURN collect(a.place_id) AS u, collect(b.place_id) AS v, collect(r.leg) AS leg, collect(r.hours_walk) AS hm,
       collect(r.hours_ford) AS hg, collect(r.km) AS km
"""
Q_TRACE = """
UNWIND range(0, size($legs) - 1) AS i
MATCH ()-[r:GEO_STEP {scenario:$net, leg:$legs[i]}]->()
MATCH (x:GeoSegment {uid:r.segments[0]})
RETURN i, x.lon AS lon, x.lat AS lat
ORDER BY i
"""


# ------------------------------------------------------------------------------------------------ import
def importer_lieux(g, pleiades: dict) -> int:
    """Lieux Pleiades de la campagne absents de la base (emplacement précis vérifié par l'appelant) : créés avec
    campaign_extension = true ; un lieu déjà présent n'est pas modifié."""
    rows = [dict(place_id=pid, **x) for pid, x in pleiades.items()]
    return g.scalar("""UNWIND $rows AS r MERGE (p:Place {place_id:r.place_id})
        ON CREATE SET p.title=r.title, p.lat=r.lat, p.lon=r.lon, p.source_id='pleiades', p.geo_extension=true,
                      p.campaign_extension=true
        RETURN sum(CASE WHEN p.campaign_extension THEN 1 ELSE 0 END)""", rows=rows) or 0


def lieux(g) -> dict:
    """Code → lieu (identifiant Pleiades, titre, lon, lat), lu dans Neo4j : lieu Pleiades déclaré, sinon lieu de
    l'épisode."""
    ep = {r["id"]: r for r in g.run(Q_EPISODES, ids=[v["episode"] for v in K.LIEUX.values() if "episode" in v])}
    pl = {r["lieu"]: r for r in g.run(Q_LIEUX, ids=[v["place"] for v in K.LIEUX.values() if "place" in v])}
    out = {}
    for c, v in K.LIEUX.items():
        r = pl.get(v["place"]) if "place" in v else ep.get(v["episode"])
        if r is None:
            raise ValueError(f"lieu de {c} absent de Neo4j")
        out[c] = dict(lieu=r["lieu"], titre=r["titre"], lon=float(r["lon"]), lat=float(r["lat"]))
    return out


def lots(g, q: str, rows: list, n: int = 200, **kw) -> int:
    tot = 0
    for i in range(0, len(rows), n):
        tot += g.scalar(q, rows=rows[i:i + n], **kw) or 0
    return tot


def importer_corridors(g, corr: dict, parametres: dict) -> dict:
    """Corridors du relief continu → GeoParameters, GeoSegment, GEO_STEP du réseau CAMP-RELIEF (sorties régénérées)."""
    net = K.RESEAU
    g.run("MATCH ()-[r:GEO_STEP {scenario:$net}]->() DELETE r", net=net)
    g.run("MATCH (x:GeoSegment) WHERE x.uid STARTS WITH $p DETACH DELETE x", p=net + "/")
    g.run("""MERGE (p:GeoParameters {uid:$net}) SET p = $params, p.uid = $net WITH p
        MATCH (src:Source) WHERE src.source_id IN $sources MERGE (p)-[:USES_SOURCE]->(src)""",
          net=net, params=parametres, sources=list(SOURCES))
    segs, steps = [], []
    for (a, b), x in sorted(corr.items()):
        leg = f"{a}>{b}"
        uid = f"{net}/{leg}"
        lon, lat = zip(*x["trace"])
        segs.append(dict(uid=uid, lon=list(lon), lat=list(lat), km=round(x["km"], 2), alt=round(x["alt_max"], 1),
                         status="hypothétique", kind="corridor de moindre coût (relief continu)",
                         source="GMTED2010 et Natural Earth 1:10 m, vitesse de Tobler (aucune attestation)"))
        steps.append(dict(uid=uid, u=a, v=b, leg=leg, hours_walk=round(x["heures_marche"], 4),
                          hours_ford=x["heures_gue"], fords=x["gues"], km=round(x["km"], 2),
                          alt=round(x["alt_max"], 1), segments=[uid]))
    ns = lots(g, "UNWIND $rows AS r MERGE (x:GeoSegment {uid:r.uid}) SET x += r RETURN count(x)", segs)
    g.run("""MATCH (p:GeoParameters {uid:$net}) MATCH (x:GeoSegment) WHERE x.uid STARTS WITH $pref
        MERGE (p)-[:USES_SEGMENT]->(x)""", net=net, pref=net + "/")
    na = lots(g, """UNWIND $rows AS r MATCH (a:Place {place_id:r.u}), (b:Place {place_id:r.v})
        MERGE (a)-[s:GEO_STEP {uid:r.uid}]->(b) SET s += r, s.scenario=$net RETURN count(s)""", steps, net=net)
    if na != len(steps) or ns != len(segs):
        raise ValueError("corridor sans extrémité dans Neo4j")
    return dict(segments=ns, etapes=na)


def importer_scenario(g, lx: dict) -> dict:
    """Scénario de la campagne : départ, arrivée, ordre documenté (VIA), paramètres, extraits vérifiés."""
    sid = K.SCENARIO
    g.run("""MATCH (o:Place {place_id:$o}), (d:Place {place_id:$d}), (p:GeoParameters {uid:$net})
        MERGE (s:GeoScenario {scenario_id:$id}) SET s += $props
        MERGE (s)-[:DEPARTS_FROM]->(o) MERGE (s)-[:ARRIVES_AT]->(d) MERGE (s)-[:USES_PARAMETERS]->(p)""",
          o=lx["ILI"]["lieu"], d=lx["BABF"]["lieu"], net=K.RESEAU, id=sid, props=dict(
              label="Toute la campagne, d'Ilion (334) à Babylone (323)", network=K.RESEAU,
              kind="ordre des villes de la campagne (exploratoire)",
              nature="analyse rétrospective : verdict conditionnel aux hypothèses du modèle",
              caveat="relief continu, hors route, sans saison ni ennemi ; sièges et séjours hors comparaison"))
    g.run("MATCH (s:GeoScenario {scenario_id:$id})-[v:VIA]->() DELETE v", id=sid)
    via = [dict(order=k, code=c, w=lx[c]["lieu"], name=K.LIEUX[c]["nom"], role=K.LIEUX[c]["role"],
                year=K.LIEUX[c]["annee"], citation=K.LIEUX[c].get("citation"), episode=K.LIEUX[c].get("episode"),
                approximate=K.APPROXIMATIFS.get(c), obs_id=f"CX{k:02d}" if "extrait" in K.LIEUX[c] else None)
           for k, c in enumerate(K.ORDRE_DOCUMENTE)]
    nv = lots(g, """UNWIND $rows AS r MATCH (s:GeoScenario {scenario_id:$id}), (w:Place {place_id:r.w})
        MERGE (s)-[v:VIA {order:r.order}]->(w)
        SET v.code=r.code, v.name=r.name, v.role=r.role, v.year=r.year, v.citation=r.citation, v.episode=r.episode,
            v.approximate=r.approximate, v.obs_id=r.obs_id
        RETURN count(v)""", via, id=sid)
    g.run("MATCH (o:TravelObservation) WHERE o.obs_id STARTS WITH 'CX' DETACH DELETE o")
    obs = [dict(obs_id=v["obs_id"], citation=K.LIEUX[v["code"]]["citation"], excerpt=K.LIEUX[v["code"]]["extrait"],
                file="Data/raw/historical_texts/" + K.ARRIEN, code=v["code"]) for v in via if v["obs_id"]]
    no = lots(g, """UNWIND $rows AS r MATCH (s:GeoScenario {scenario_id:$id}), (src:Source {source_id:'arrian_gutenberg'})
        MERGE (o:TravelObservation {obs_id:r.obs_id}) SET o.citation=r.citation, o.excerpt=r.excerpt, o.file=r.file,
          o.kind='étape documentée de la campagne', o.uncertainty_status=1, o.campaign_code=r.code
        MERGE (o)-[f:FROM_SOURCE]->(src) SET f.source_id='arrian_gutenberg'
        MERGE (o)-[d:DOCUMENTS]->(s) SET d.source_id='arrian_gutenberg'
        RETURN count(o)""", obs, id=sid)
    return dict(via=nv, observations=no)


# ------------------------------------------------------------------------------------------------ lecture et calcul
def charger(g) -> dict:
    """Ordre documenté et corridors, relus dans Neo4j (seule entrée du solveur)."""
    ordre = g.run(Q_ORDRE, id=K.SCENARIO)
    if [r["code"] for r in ordre] != K.ORDRE_DOCUMENTE:
        raise ValueError("ordre documenté de la campagne absent ou différent dans Neo4j (lancer tools/build_campagne.py)")
    c = g.run(Q_CORRIDORS, net=K.RESEAU)[0]
    arcs = {(u, v): dict(leg=k, hm=hm, hg=hg, km=km)
            for u, v, k, hm, hg, km in zip(c["u"], c["v"], c["leg"], c["hm"], c["hg"], c["km"], strict=True)}
    return dict(ordre=ordre, lieu={r["code"]: r["lieu"] for r in ordre}, arcs=arcs)


def matrice(ch: dict, rythme: float = A.RYTHME_REFERENCE, grandeur: str = "jours") -> dict:
    """M[a][b] entre codes : jours de marche au rythme P (ou km). Même lieu (Babylone 331 et 323) : 0."""
    lieu, arcs = ch["lieu"], ch["arcs"]

    def val(a, b):
        if lieu[a] == lieu[b]:
            return 0.0
        x = arcs[(lieu[a], lieu[b])]
        return x["km"] if grandeur == "km" else K.jours(x["hm"], x["hg"], rythme)
    return {a: {b: val(a, b) for b in lieu} for a in lieu}


def legs(ch: dict, sequence: list) -> list:
    """Identifiants des corridors (GEO_STEP.leg) d'une suite de codes ; les lieux répétés n'ajoutent rien."""
    lieu = ch["lieu"]
    return [ch["arcs"][(lieu[a], lieu[b])]["leg"] for a, b in zip(sequence, sequence[1:]) if lieu[a] != lieu[b]]


def resoudre(g, rythmes=K.RYTHMES, ch: dict | None = None) -> dict:
    """Pour chaque rythme : trajectoire documentée, ordre par phases, ordre libre (src/retro/campagne.campagne)."""
    ch = ch or charger(g)
    km = matrice(ch, grandeur="km")
    out = {}
    for p in rythmes:
        r = K.campagne(matrice(ch, p))
        r["km"] = dict(documente=K.cout(km, r["documente"]["sequence"]),
                       par_phases=K.cout(km, r["par_phases"]["sequence"]),
                       libre_documente=K.cout(km, r["libre"]["documente"]),
                       libre_optimum=K.cout(km, r["libre"]["optimum"]))
        out[p] = r
    return dict(charge=ch, rythmes=out)


def lignes_solutions(res: dict) -> list:
    """GeoSolution à écrire : trajectoire, phases et ordre libre, documentés et optimaux, pour chaque rythme."""
    ch, rows = res["charge"], []
    km = matrice(ch, grandeur="km")

    def row(var, kind, p, seq, jours, **extra):
        return dict(solution_id=f"CAMP:{var}:{kind}:p{int(p)}", scenario_id=K.SCENARIO, variant=var, kind=kind,
                    pace=float(p), sequence=list(seq), places=[ch["lieu"][c] for c in seq], legs=legs(ch, seq),
                    days=round(jours, 2), km=round(K.cout(km, seq), 1),
                    nature="simulation calculée (modèle), pas un itinéraire attesté",
                    **{k: v for k, v in extra.items() if v is not None})
    for p, r in res["rythmes"].items():
        rows.append(row("trajectoire", "documente", p, r["documente"]["sequence"], r["documente"]["cout"]))
        rows.append(row("phases", "optimum", p, r["par_phases"]["sequence"], r["par_phases"]["cout"],
                        gap_days=round(r["documente"]["cout"] - r["par_phases"]["cout"], 2)))
        lb = r["libre"]
        rows.append(row("libre", "documente", p, lb["documente"], lb["cout_documente"]))
        inv = lb.get("boucle_inverse")
        rows.append(row("libre", "optimum", p, lb["optimum"], lb["cout_optimum"], gap_days=round(lb["ecart"], 2),
                        gap_pct=round(lb["ecart_pct"], 2), method=lb["methode"], cuts=lb.get("coupes"),
                        solves=lb.get("resolutions"), local_search_days=round(lb["recherche_locale"], 2),
                        reverse_loop_days=round(inv["cout"], 2) if inv else None,
                        reverse_loop=inv["sequence"] if inv else None))
        for k, ph in r["phases"].items():
            rows.append(row(k, "documente", p, ph["documente"], ph["cout_documente"], rank=ph["rang"],
                            orders=ph["n_ordres"]))
            rows.append(row(k, "optimum", p, ph["optimum"], ph["cout_optimum"], gap_days=round(ph["ecart"], 2),
                            gap_pct=round(ph["ecart_pct"], 2), rank=1, orders=ph["n_ordres"], method=ph["methode"],
                            worst_days=round(ph["cout_pire"], 2), same_order=ph["meme_ordre"]))
    return rows


def ecrire(g, rows: list) -> int:
    g.run("MATCH (x:GeoSolution) WHERE x.solution_id STARTS WITH 'CAMP:' DETACH DELETE x")   # sorties régénérées
    return GA.ecrire(g, rows)


def trace(g, legs_: list) -> list:
    """Tracé (lon, lat) d'une suite de corridors, lu dans GeoSegment."""
    coords = []
    for r in g.run(Q_TRACE, net=K.RESEAU, legs=list(legs_)):
        c = list(zip(r["lon"], r["lat"]))
        coords.extend(c[1:] if coords and c and c[0] == coords[-1] else c)
    return coords


INVENTAIRE = {   # éléments de cette analyse dans la base (tools/build_campagne.py, tools/neo4j_validate.py)
    "GeoScenario": "MATCH (s:GeoScenario {scenario_id:'CAMP-334-323'}) RETURN count(s)",
    "GeoParameters": "MATCH (p:GeoParameters {uid:'CAMP-RELIEF'}) RETURN count(p)",
    "GeoSegment": "MATCH (x:GeoSegment) WHERE x.uid STARTS WITH 'CAMP-RELIEF/' RETURN count(x)",
    "GeoSolution": "MATCH (x:GeoSolution) WHERE x.solution_id STARTS WITH 'CAMP:' RETURN count(x)",
    "TravelObservation": "MATCH (o:TravelObservation) WHERE o.obs_id STARTS WITH 'CX' RETURN count(o)",
    "Place": "MATCH (p:Place) WHERE p.campaign_extension RETURN count(p)",
    "GEO_STEP": "MATCH ()-[r:GEO_STEP {scenario:'CAMP-RELIEF'}]->() RETURN count(r)",
    "USES_SEGMENT": "MATCH (:GeoParameters {uid:'CAMP-RELIEF'})-[r:USES_SEGMENT]->() RETURN count(r)",
    "USES_SOURCE": "MATCH (:GeoParameters {uid:'CAMP-RELIEF'})-[r:USES_SOURCE]->() RETURN count(r)",
    "USES_PARAMETERS": "MATCH (:GeoScenario {scenario_id:'CAMP-334-323'})-[r:USES_PARAMETERS]->() RETURN count(r)",
    "DEPARTS_FROM": "MATCH (:GeoScenario {scenario_id:'CAMP-334-323'})-[r:DEPARTS_FROM]->() RETURN count(r)",
    "ARRIVES_AT": "MATCH (:GeoScenario {scenario_id:'CAMP-334-323'})-[r:ARRIVES_AT]->() RETURN count(r)",
    "VIA": "MATCH (:GeoScenario {scenario_id:'CAMP-334-323'})-[r:VIA]->() RETURN count(r)",
    "HAS_SOLUTION": "MATCH (:GeoScenario {scenario_id:'CAMP-334-323'})-[r:HAS_SOLUTION]->() RETURN count(r)",
    "FROM_SOURCE": "MATCH (o:TravelObservation)-[r:FROM_SOURCE]->() WHERE o.obs_id STARTS WITH 'CX' RETURN count(r)",
    "DOCUMENTS": "MATCH (o:TravelObservation)-[r:DOCUMENTS]->() WHERE o.obs_id STARTS WITH 'CX' RETURN count(r)",
}


def inventaire(g) -> dict:
    return {k: int(g.scalar(q)) for k, q in INVENTAIRE.items()}
