"""Ordre des conquêtes et détour côtier : Neo4j (Cypher) → plus courts chemins exacts → ordres exacts.

Lecture seule : épisodes datés et leurs lieux (HistoricalEvent -[:OCCURRED_AT]-> Place), étapes des réseaux
géographiques (GEO_STEP des réseaux GEO-S1 et GEO-S2, heures de marche), facteur de marche des réseaux
(GeoParameters.kappa), durées de siège vérifiées (VerifiedObservation -[:DOCUMENTS]-> HistoricalEvent) et géométrie
des étapes retenues (GeoSegment). Aucune écriture : étude complémentaire calculée à l'affichage.
"""
from __future__ import annotations

from src.retro import alexandre as A, conquetes as C

Q_EPISODES = """
MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(p:Place)
RETURN e.event_id AS id, e.label AS episode, e.type AS type, e.year_bce AS annee, p.place_id AS lieu, p.title AS titre,
       p.lon AS lon, p.lat AS lat
"""
Q_ETAPES = """
MATCH (a:Place)-[r:GEO_STEP]->(b:Place) WHERE r.scenario IN $nets AND coalesce(r.active, true)
RETURN collect(a.place_id) AS u, collect(b.place_id) AS v, collect(r.hours) AS h, collect(r.scenario) AS net,
       collect(r.leg) AS leg
"""
Q_KAPPA = "MATCH (p:GeoParameters) WHERE p.uid IN $nets RETURN p.uid AS uid, p.kappa AS kappa, p.hours AS h_jour"
Q_SIEGE = """
MATCH (o:VerifiedObservation {portee:'duree_evenement'})-[:DOCUMENTS]->(e:HistoricalEvent {event_id:$id})
OPTIONAL MATCH (o)-[:EXTRACTED_FROM]->(s:Passage)
RETURN o.valeur AS valeur, o.unite AS unite, o.repere AS extrait, s.citation AS citation
"""
Q_GEOMETRIE = """
UNWIND range(0, size($etapes) - 1) AS i
MATCH ()-[r:GEO_STEP {scenario:$etapes[i][0], leg:$etapes[i][1]}]->()
UNWIND range(0, size(r.segments) - 1) AS pos
MATCH (x:GeoSegment {uid:r.segments[pos]})
RETURN i, pos, x.lon AS lon, x.lat AS lat, x.km AS km
ORDER BY i, pos
"""


def episodes(g) -> dict:
    return {r["id"]: r for r in g.run(Q_EPISODES)}


class Reseau:
    """Graphe orienté des étapes (plusieurs réseaux réunis : lieux Pleiades communs), coût = heures de marche."""

    def __init__(self, g, nets: tuple):
        from scipy.sparse import csr_matrix
        c = g.run(Q_ETAPES, nets=list(nets))[0]
        noms = sorted(set(c["u"]) | set(c["v"]))
        self.ix = {n: i for i, n in enumerate(noms)}
        meilleur = {}                                   # (i, j) -> (heures, réseau, étape) : arc le moins coûteux
        for u, v, h, net, leg in zip(c["u"], c["v"], c["h"], c["net"], c["leg"], strict=True):
            k = (self.ix[u], self.ix[v])
            if h is not None and (k not in meilleur or h < meilleur[k][0]):
                meilleur[k] = (float(h), net, leg)
        self.arc = meilleur
        i, j = zip(*meilleur)
        self.G = csr_matrix(([x[0] for x in meilleur.values()], (i, j)), shape=(len(noms), len(noms)))
        self.n_etapes = len(c["u"])
        k = {r["uid"]: r for r in g.run(Q_KAPPA, nets=list(nets))}
        kap = {r["kappa"] for r in k.values()}
        hj = {r["h_jour"] for r in k.values()}
        if len(kap) != 1 or len(hj) != 1:
            raise ValueError(f"réseaux construits avec des facteurs différents : {k}")
        self.kappa, self.h_jour = kap.pop(), hj.pop()

    def plus_courts(self, lieux: list) -> tuple[dict, dict]:
        """Plus courts chemins (Dijkstra exact) entre tous les lieux donnés : heures M[a][b] et prédécesseurs."""
        from scipy.sparse.csgraph import dijkstra
        absents = [p for p in lieux if p not in self.ix]
        if absents:
            raise ValueError(f"lieux hors réseau : {absents}")
        src = [self.ix[p] for p in lieux]
        D, P = dijkstra(self.G, directed=True, indices=src, return_predecessors=True)
        M = {a: {b: float(D[i, self.ix[b]]) for b in lieux} for i, a in enumerate(lieux)}
        pred = {a: P[i] for i, a in enumerate(lieux)}
        return M, pred

    def etapes(self, pred: dict, a: str, b: str) -> list[tuple]:
        """Étapes (réseau, identifiant) du plus court chemin a → b."""
        P, j, out = pred[a], self.ix[b], []
        while j != self.ix[a]:
            i = int(P[j])
            if i < 0:
                raise ValueError(f"aucun chemin {a} → {b}")
            out.append(self.arc[(i, j)][1:])
            j = i
        return out[::-1]


def geometrie(g, etapes: list) -> tuple[list, float]:
    """Coordonnées (lon, lat) et longueur (km) d'une suite d'étapes, lues dans GeoSegment."""
    if not etapes:
        return [], 0.0
    coords, km = [], 0.0
    for r in g.run(Q_GEOMETRIE, etapes=[list(e) for e in etapes]):
        c = list(zip(r["lon"], r["lat"]))              # un GeoSegment porte la liste de ses sommets
        coords.extend(c[1:] if coords and c and c[0] == coords[-1] else c)
        km += r["km"] or 0.0
    return coords, km


def _sequence(g, R, M, pred, ep, seq, rythme):
    etapes = [e for a, b in zip(seq, seq[1:]) for e in R.etapes(pred, ep[a]["lieu"], ep[b]["lieu"])]
    coords, km = geometrie(g, etapes)
    h = C.cout_ordre(M, [ep[x]["lieu"] for x in seq])
    return dict(sequence=seq, heures=round(h, 1), jours=round(C.jours_armee(h, R.kappa, A.kappa(rythme), R.h_jour), 1),
                km=round(km, 1), coords=coords)


def analyser_phase(g, code: str, rythme: float = A.RYTHME_REFERENCE, reseaux: dict | None = None) -> dict:
    """Ordre documenté contre tous les ordres possibles des mêmes villes (extrémités de la phase fixées)."""
    ph = C.PHASES[code]
    ep = episodes(g)
    R = (reseaux or {}).get(ph["reseaux"]) or Reseau(g, ph["reseaux"])
    ids = [ph["debut"], *ph["villes"], ph["fin"]]
    lieux = [ep[i]["lieu"] for i in ids]
    M, pred = R.plus_courts(lieux)
    lieu_de = {ep[i]["lieu"]: i for i in ids}
    debut, fin, villes = ep[ph["debut"]]["lieu"], ep[ph["fin"]]["lieu"], [ep[i]["lieu"] for i in ph["villes"]]
    doc_h = C.cout_ordre(M, lieux)
    if len(villes) <= 8:
        ordres = C.tous_les_ordres(M, debut, fin, villes)
        best_h, best = ordres[0]
        rang = 1 + sum(1 for h, _ in ordres if h < doc_h - 1e-9)
        pire_h, n_ordres = ordres[-1][0], len(ordres)
    else:
        best_h, best = C.held_karp(M, debut, fin, villes)
        rang, pire_h, n_ordres = None, None, None
    doc = _sequence(g, R, M, pred, ep, ids, rythme)
    opt = _sequence(g, R, M, pred, ep, [ph["debut"], *[lieu_de[x] for x in best], ph["fin"]], rythme)
    conv = lambda h: round(C.jours_armee(h, R.kappa, A.kappa(rythme), R.h_jour), 1)  # noqa: E731
    return dict(code=code, nom=ph["nom"], note=ph["note"], rythme=rythme, documente=doc, optimum=opt,
                rang=rang, n_ordres=n_ordres, pire_jours=None if pire_h is None else conv(pire_h),
                ecart_jours=round(doc["jours"] - opt["jours"], 1),
                ecart_pct=round(100 * (doc_h - best_h) / best_h, 1) if best_h else 0.0,
                meme_ordre=doc["sequence"] == opt["sequence"], episodes={i: ep[i] for i in ids},
                kappa_reseau=R.kappa, etapes_reseau=R.n_etapes)


def analyser_detour(g, rythme: float = A.RYTHME_REFERENCE, reseaux: dict | None = None) -> dict:
    """Jours de marche de la campagne côtière documentée contre la marche directe Issos → Gaugamèles."""
    ep = episodes(g)
    R = (reseaux or {}).get(C.DETOUR["reseaux"]) or Reseau(g, C.DETOUR["reseaux"])
    ids = sorted(set(C.DETOUR["documente"]))
    M, pred = R.plus_courts([ep[i]["lieu"] for i in ids])
    doc = _sequence(g, R, M, pred, ep, C.DETOUR["documente"], rythme)
    direct = _sequence(g, R, M, pred, ep, C.DETOUR["direct"], rythme)
    sieges = {}
    for i, s in C.SIEGES.items():
        rows = g.run(Q_SIEGE, id=i) if s["source"] == "neo4j" else []
        if s["source"] == "neo4j" and (not rows or int(rows[0]["valeur"]) != s["mois"]):
            raise ValueError(f"durée de siège {i} absente de Neo4j ou différente")
        sieges[i] = dict(s, neo4j=bool(rows))
    return dict(rythme=rythme, documente=doc, direct=direct, supplement_jours=round(doc["jours"] - direct["jours"], 1),
                supplement_km=round(doc["km"] - direct["km"], 1), sieges=sieges,
                mois_sieges=sum(s["mois"] for s in sieges.values()), duree_documentee_mois=C.DUREE_DOCUMENTEE_MOIS,
                episodes={i: ep[i] for i in ids})


def jours_par_rythme(resultat: dict, rythmes=(30.0, 20.0, 12.0)) -> dict:
    """Mêmes itinéraires, autre rythme : les jours sont proportionnels à 1/κ(P) (l'ordre optimal ne change pas)."""
    base = A.kappa(resultat["rythme"])
    return {r: round(resultat["jours"] * base / A.kappa(r), 1) for r in rythmes} if "jours" in resultat else {}

