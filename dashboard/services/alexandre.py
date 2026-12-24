"""Accès du tableau de bord à la comparaison des tronçons d'Alexandre : tout passe par Neo4j (Cypher).

- solutions de référence (a), (b), (c) précalculées par tools/build_alexandre.py et lues dans Neo4j (chargement
  instantané) ;
- géométries des itinéraires lues dans Neo4j (GeoSegment) ;
- simulateur « Et si ? » : sous-graphe du tronçon lu par Cypher, solveur exécuté à la demande
  (src/graphs/alexandre.resoudre), résultat mis en cache par jeu de réglages.
"""
from __future__ import annotations

import streamlit as st

from dashboard.services import graph
from src.retro import alexandre as A
from src.graphs import alexandre as GA

ORDRE = ("A1", "A2", "A3P", "A3E", "A4")
Q_SCENARIOS = """
MATCH (s:GeoScenario)-[:DEPARTS_FROM]->(o:Place), (s)-[:ARRIVES_AT]->(d:Place)
WHERE s.scenario_id STARTS WITH 'ALX-'
OPTIONAL MATCH (s)-[v:VIA]->(w:Place)
WITH s, o, d, v, w ORDER BY v.order
RETURN substring(s.scenario_id, 4) AS code, s.label AS nom, s.documented_days AS jours,
       s.documented_days_variant AS jours_variante, s.month AS mois, s.citation AS citation, s.excerpt AS extrait,
       s.season AS saison, s.caveat AS reserve, s.variant AS variante, s.distance_measurable AS distance_mesurable,
       s.network AS reseau, o.title AS o_nom, o.lon AS o_lon, o.lat AS o_lat, d.title AS d_nom, d.lon AS d_lon,
       d.lat AS d_lat, [x IN collect({nom: v.name, lon: w.lon, lat: w.lat}) WHERE x.nom IS NOT NULL] AS etapes
"""
Q_SOLUTIONS = """
MATCH (s:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x:GeoSolution)
RETURN x.kind AS kind, x.month AS mois, x.pace AS rythme, x.days AS jours, x.dry_exposure_days AS secs, x.km AS km,
       x.waiting_days AS attente, x.legs AS legs, x.departures AS departs, x.front_size AS front,
       x.min_dry_days AS secs_min,
       x.km_period AS km_epoque, x.km_undated AS km_non_datee, x.km_other_period AS km_autre,
       x.km_hypothetical AS km_hyp, x.pace_explaining_duration AS rythme_explicatif
"""


def _g():
    g = graph.client()
    if g is None:
        raise RuntimeError("Neo4j est indisponible : démarrer la base (docker compose up -d neo4j).")
    return g


@st.cache_data(ttl=3600, show_spinner=False)
def scenarios() -> dict:
    rows = _g().run(Q_SCENARIOS)
    out = {r["code"]: r for r in rows}
    return {k: out[k] for k in ORDRE if k in out}


@st.cache_data(ttl=3600, show_spinner=False)
def solutions(code: str) -> list[dict]:
    """Solutions (a), (b), (c) du tronçon, avec leurs étapes et leurs jours de départ (plan de marche). Modifier ce
    texte invalide le cache de Streamlit : à faire quand la requête change (cache indexé sur le code de la fonction)."""
    return _g().run(Q_SOLUTIONS, id="ALX-" + code)


@st.cache_data(ttl=3600, show_spinner=False)
def geometrie(reseau: str, legs: tuple) -> list:
    parts = GA.geometrie(_g(), reseau, list(legs))
    coords = []
    for k in legs:
        for r in parts.get(k, []):
            c = list(zip(r["lon"], r["lat"]))
            coords.extend(c[1:] if coords else c)
    return coords


Q_INVENTAIRE = """
MATCH (s:GeoScenario) WHERE s.scenario_id STARTS WITH 'ALX-'
WITH collect(DISTINCT s.network) AS reseaux, count(s) AS troncons
CALL { MATCH (s2:GeoScenario)-[v:VIA]->() WHERE s2.scenario_id STARTS WITH 'ALX-' RETURN count(v) AS via }
CALL { MATCH (x:GeoSolution) WHERE x.solution_id STARTS WITH 'ALX-' RETURN count(x) AS solutions }
CALL (reseaux) { UNWIND reseaux AS r MATCH ()-[e:GEO_STEP {scenario:r}]->() RETURN count(e) AS etapes }
RETURN troncons, via, solutions, etapes
"""


@st.cache_data(ttl=3600, show_spinner=False)
def inventaire() -> dict:
    return _g().run(Q_INVENTAIRE)[0]


Q_ITINERAIRE = """
UNWIND range(0, size($legs) - 1) AS i
MATCH (a:Place)-[r:GEO_STEP {scenario:$net, leg:$legs[i]}]->(b:Place)
RETURN i, a.title AS de, a.lon AS de_lon, a.lat AS de_lat, b.title AS vers, b.lon AS vers_lon, b.lat AS vers_lat
ORDER BY i
"""


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def itineraire(reseau: str, legs: tuple, departs: tuple, arrivee: int) -> list[dict]:
    """Plan de marche lu dans Neo4j : lieux nommés traversés par l'itinéraire calculé, avec le jour de départ de chacun
    (et le jour d'arrivée au terme). Les sommets sans nom (points de raccordement) ne sont pas listés."""
    from dashboard.components.alexandre import nom_lisible
    rows = _g().run(Q_ITINERAIRE, net=reseau, legs=list(legs))
    out = []
    for r in rows:
        nom = nom_lisible(r["de"])
        if nom and (not out or out[-1]["lieu"] != nom):
            out.append(dict(jour=departs[r["i"]], lieu=nom, lon=r["de_lon"], lat=r["de_lat"], etape="départ"))
    if rows and nom_lisible(rows[-1]["vers"]):
        r = rows[-1]
        out.append(dict(jour=arrivee, lieu=nom_lisible(r["vers"]), lon=r["vers_lon"], lat=r["vers_lat"],
                        etape="arrivée"))
    return out


@st.cache_resource(show_spinner=False, max_entries=5)
def _charge(code: str):
    return GA.charger(_g(), code)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def et_si(code: str, mois: int, rythme: float, fermetures: bool, etapes: bool, plafond: float | None,
          seuil: float, col: float, s: float) -> dict:
    """Simulation « Et si ? » : lecture Cypher du sous-graphe, puis solveur exact, avec les réglages donnés."""
    r = GA.resoudre(_g(), code, rythme, mois, seuil=seuil, col=col, fermetures=fermetures, etapes_documentees=etapes,
                    budget_jours_secs=plafond, snow_speed=s, charge=_charge(code))
    r.pop("troncon", None)
    return r


DEFAUTS = dict(seuil=1.0, col=2200.0, s=0.5, rythme=A.RYTHME_REFERENCE, fermetures=A.FERMETURES_PAR_DEFAUT)


def reference(code: str, kind: str, mois: int, rythme: float = A.RYTHME_REFERENCE) -> dict | None:
    """Solution précalculée (a) ou (b) d'un tronçon, pour un mois et un rythme donnés (lue dans Neo4j)."""
    return next((x for x in solutions(code) if x["kind"] == kind and x["mois"] == mois and x["rythme"] == rythme),
                None)


def synthese() -> list[dict]:
    """Une ligne par tronçon : durée documentée (c), optimum (a) au mois documenté et à 30 km/j, rythme explicatif."""
    out = []
    for code, t in scenarios().items():
        c = next((x for x in solutions(code) if x["kind"] == "c"), None)
        out.append(dict(code=code, troncon=t, a=reference(code, "a", t["mois"]),
                        b=reference(code, "b", t["mois"]), rythme_explicatif=c["rythme_explicatif"] if c else None))
    return out


# ---------------------------------------------------------------------------------------------- affichage seulement
# Attribution des extraits : une ligne par observation antique (TravelObservation) et par source, avec l'œuvre et sa
# traduction telles qu'elles sont enregistrées dans Neo4j (propriété `work` du nœud Source). Lecture seule.
Q_OBSERVATIONS = """
MATCH (o:TravelObservation)-[:DOCUMENTS]->(:GeoScenario {scenario_id:$id})
MATCH (o)-[:FROM_SOURCE]->(src:Source)
OPTIONAL MATCH (src)-[:WRITTEN_BY]->(au:Author)
RETURN o.obs_id AS id, o.citation AS citation, o.excerpt AS extrait, src.source_id AS source, src.work AS oeuvre,
       au.name AS auteur ORDER BY id
"""
Q_OEUVRES = """
MATCH (src:Source) WHERE src.source_id IN $ids
OPTIONAL MATCH (src)-[:WRITTEN_BY]->(au:Author)
RETURN src.source_id AS source, src.work AS oeuvre, au.name AS auteur
"""


@st.cache_data(ttl=3600, show_spinner=False)
def observations(code: str) -> list[dict]:
    """Extraits antiques vérifiés d'un tronçon, chacun avec sa propre référence, son auteur et sa traduction."""
    return _g().run(Q_OBSERVATIONS, id="ALX-" + code)


@st.cache_data(ttl=3600, show_spinner=False)
def oeuvres(ids: tuple) -> dict:
    """« Auteur, œuvre (traduction) » de chaque source demandée, lus dans Neo4j."""
    return {r["source"]: ", ".join(x for x in (r["auteur"], r["oeuvre"]) if x) for r in _g().run(Q_OEUVRES, ids=list(ids))}


def regle_cols(code: str = "A3P") -> dict | None:
    """Constat (i) : optimum au mois documenté sous la règle stricte (col enneigé au-dessus de l'altitude de fermeture
    = infranchissable), comparé à la règle par défaut (la neige ralentit) et à la durée rapportée. Recalculé depuis
    Neo4j avec le solveur exact (mêmes réglages que le simulateur) ; aucun chiffre écrit d'avance."""
    t = scenarios().get(code)
    if t is None:
        return None

    def strict(rythme):
        r = et_si(code, t["mois"], rythme, True, True, None, DEFAUTS["seuil"], DEFAUTS["col"], DEFAUTS["s"])
        return r["a"]["choix"] if r["a"] else None
    x, x_max = strict(A.RYTHME_REFERENCE), strict(RYTHME_MAX)
    doc_max = max(t["jours"], t.get("jours_variante") or 0)
    return dict(troncon=t, strict=x, defaut=reference(code, "a", t["mois"]), col=DEFAUTS["col"],
                rapporte=f"{t['jours']}–{t['jours_variante']} j" if t.get("jours_variante") else f"{t['jours']} j",
                strict_max=x_max, rythme_max=RYTHME_MAX,
                # réfutée : même au rythme le plus élevé testé par le projet, la règle stricte dépasse la durée rapportée
                refutee=x_max is None or x_max["T"] > doc_max)


RYTHME_MAX = 40.0       # borne haute des rythmes testés par le projet (src/graphs/alexandre.rythme_explicatif : 6 à 40)


def compromis(code: str = "A2") -> dict | None:
    """Constat (ii) : front de Pareto exact (durée × jours de marche en mois sec) au mois documenté, et nombre de
    compromis « supportés » (trouvables par une somme pondérée des deux critères)."""
    t = scenarios().get(code)
    if t is None:
        return None
    r = et_si(code, t["mois"], A.RYTHME_REFERENCE, False, True, None, DEFAUTS["seuil"], DEFAUTS["col"], DEFAUTS["s"])
    front = r["a"]["front"] if r["a"] else []
    return dict(troncon=t, n=len(front), supportes=sum(A.supportes(front)) if front else 0)


# Deux vitesses à ne pas confondre (clarification du 2026-12-23) :
# - rythme de base : distance couverte en 7 h sur ROUTE PLATE (référence ORBIS 30 km/j) ; la pente (Tobler), les gués
#   et la neige ralentissent la marche réelle, de sorte qu'un rythme de base élevé reste compatible avec une progression
#   lente en montagne ;
# - vitesse au sol : longueur du tracé optimal du modèle divisée par la durée documentée (le tracé réel est inconnu).
DEF_RYTHME = ("rythme de base : distance couverte en 7 h sur route plate (ORBIS : 30 km/j) ; pente, gués et neige "
              "ralentissent la marche réelle")
DEF_SOL = "vitesse au sol : longueur du tracé optimal du modèle divisée par la durée documentée"
LEGENDE = ("Rythme de base : distance couverte en 7 h sur route plate (ORBIS : 30 km/j) ; la pente, les gués et la "
           "neige ralentissent la marche réelle. Vitesse au sol : longueur du tracé optimal du modèle divisée par la "
           "durée documentée (non comparable quand l'arrivée n'est qu'un point de région).")


def vitesse_sol(t: dict, a: dict | None) -> float | None:
    """km/j au sol sur le tracé optimal (None si l'extrémité n'est qu'un point de région : distance non comparable)."""
    return round(a["km"] / t["jours"], 1) if a and t["distance_mesurable"] else None


def conclusions(lignes: list[dict]) -> str:
    """Conclusions tirées des lignes lues dans Neo4j (aucune phrase écrite d'avance sur un chiffre)."""
    nom = lambda x: x["troncon"]["nom"]  # noqa: E731
    p = lambda x: x["rythme_explicatif"]  # noqa: E731
    sol = lambda x: vitesse_sol(x["troncon"], x["a"])  # noqa: E731
    proches = [x for x in lignes if x["a"] and x["b"] and x["troncon"]["distance_mesurable"]
               and abs(x["b"]["km"] - x["a"]["km"]) / x["a"]["km"] < 0.05]
    dans = [x for x in lignes if p(x) and 12 <= p(x) <= 30]
    vite = [x for x in lignes if p(x) and p(x) > 30]
    hors = [x for x in lignes if x["a"] and p(x) is None]
    s = []
    if proches:
        s.append(f"Là où la source nomme les étapes, sur {', '.join(map(nom, proches))}, les imposer change à peine le "
                 "tracé (moins de 5 % de longueur en plus ou en moins) : **la route suivie est proche de l'optimum du "
                 "modèle.**")
    if dans:
        lo, hi = min(map(p, dans)), max(map(p, dans))
        s.append(f"Pour {len(dans)} tronçons, la durée documentée s'explique par un **rythme de base de {lo:.0f} à "
                 f"{hi:.0f} km/j sur route plate** le long de l'itinéraire optimal, dans la fourchette ORBIS (12 à 30 "
                 "km/j) : l'écart tient au rythme plus qu'au trajet.")
    for x in vite:
        v = sol(x)
        s.append(f"{nom(x)} : la source décrit une traversée plus rapide que l'optimum du modèle à 30 km/j ; il "
                 f"faudrait un rythme de base d'environ {p(x):.0f} km/j sur route plate"
                 + (f", soit **{L_fr(v)} km/j au sol** en montagne" if v else "") + ".")
    if hors:
        s.append(f"{', '.join(map(nom, hors))} : aucun rythme de marche plausible n'explique la durée documentée ; "
                 "l'écart désigne des facteurs que le modèle ne représente pas.")
    return " ".join(s) or "Aucune conclusion : solutions indisponibles."


def L_fr(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def tableau(lignes: list[dict], lien: bool = False) -> list[dict]:
    """Lignes du tableau de synthèse (accueil, conclusions, cartographie)."""
    out = []
    for x in lignes:
        t, a, p = x["troncon"], x["a"], x["rythme_explicatif"]
        v = vitesse_sol(t, a)
        out.append({"tronçon": f"[{t['nom']}](/alexandre)" if lien else t["nom"],
                    "durée documentée": f"{t['jours']} j",
                    "optimum du modèle": f"{a['jours']} j · {a['km']:.0f} km" if a else "—",
                    "écart": f"{100 * (t['jours'] - a['jours']) / a['jours']:+.0f}\u00a0%".replace("-", "−") if a else "—",
                    "vitesse au sol": f"{L_fr(v)} km/j" if v else "non comparable",
                    "rythme de base équivalent (route plate)": f"≈ {p:.0f} km/j" if p and p < 40 else
                    ("> 40 km/j" if p else "aucun"),
                    "ce que dit le modèle": lecture_courte(t["jours"], a, p)})
    return out


def lecture_courte(jours_doc: int, a: dict | None, pstar: float | None) -> str:
    """Lecture d'une ligne de synthèse, toujours conditionnelle au modèle (jamais une vérité historique)."""
    if a is None:
        return "aucun trajet calculé pour ce mois"
    if pstar is None:
        return "aucun rythme de marche plausible n'explique la durée : facteurs hors modèle"
    if pstar >= 40:
        return "plus rapide que tout rythme testé sur l'itinéraire du modèle"
    if jours_doc < a["jours"]:
        return "plus rapide que l'optimum du modèle au rythme de référence de 30 km/j"
    return "durée cohérente avec l'itinéraire optimal à un rythme de base ORBIS"
