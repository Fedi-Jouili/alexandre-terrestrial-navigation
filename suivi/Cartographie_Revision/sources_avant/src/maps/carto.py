"""Cartographie et comparaison des trajectoires : données de la page 18 du tableau de bord (sans Streamlit).

Deux espaces strictement séparés :
- **historique** (descriptif) : événements datés, lieux Pleiades, succession narrative, 5 itinéraires décrits par les
  sources et leurs segments, zones climatiques modernes. Tout est lu dans Neo4j par les requêtes `Q_HIST`, qui ne
  touchent que des étiquettes historiques (aucune étiquette Network ni Net*).
- **expérimental** (abstrait) : les 19 réseaux sans lieu réel, lus par `networks.lire_neo4j`, et les trajectoires
  effectivement calculées par les solveurs (`trajectoires`). Rien n'est projeté sur la géographie réelle.

Un segment historique est une **représentation schématique** : une droite entre deux lieux attestés, qui ne prétend
pas reproduire le tracé suivi, sauf si celui-ci est connu.
"""
from __future__ import annotations

import json
import time
from dataclasses import replace
from pathlib import Path

from src.logistics import model as lm
from src.logistics import networks as nw
from src.logistics import resolution, statuts

ROOT = Path(__file__).resolve().parents[2]
CARTO = ROOT / "Data" / "processed" / "cartographie"
INSTANTANE = CARTO / "historique_instantane.json"
ETENDUS = {"river", "region", "people", "label", "pass", "mountain"}     # point représentatif d'une entité étendue

Q_HIST = {
    "evenements": """MATCH (e:HistoricalEvent)
OPTIONAL MATCH (e)-[:OCCURRED_AT]->(p:Place)
OPTIONAL MATCH (e)-[:FOLLOWED_BY]->(n:HistoricalEvent)
OPTIONAL MATCH (e)-[:DOCUMENTED_BY]->(s:Source)
WITH e, p, n, collect(DISTINCT s.work) AS sources
OPTIONAL MATCH (v:VerifiedObservation)-[:DOCUMENTS]->(e)
RETURN e.event_id AS event_id, e.label AS libelle, e.type AS type, e.year_bce AS annee,
       e.date_certainty AS certitude_date, e.notes AS notes, p.place_id AS place_id, p.title AS lieu,
       p.lat AS lat, p.lon AS lon, p.location_precision AS precision, p.feature_types AS types_lieu,
       p.source_uri AS uri, n.event_id AS suivant, sources, count(DISTINCT v) AS n_observations
ORDER BY e.year_bce DESC, e.event_id""",
    "segments": """MATCH (s:NarrativeSegment)-[:FROM_EVENT]->(a:HistoricalEvent), (s)-[:TO_EVENT]->(b:HistoricalEvent)
OPTIONAL MATCH (a)-[:OCCURRED_AT]->(pa:Place)
OPTIONAL MATCH (b)-[:OCCURRED_AT]->(pb:Place)
RETURN s.segment AS segment, a.event_id AS de, b.event_id AS vers, s.note AS note,
       pa.lat AS lat_de, pa.lon AS lon_de, pb.lat AS lat_vers, pb.lon AS lon_vers
ORDER BY segment""",
    "itineraires": """MATCH (r:Route)-[h:HAS_LEG]->(l:Leg)-[:DEPARTS_FROM]->(a:Place), (l)-[:ARRIVES_AT]->(b:Place)
RETURN r.route_id AS route_id, r.nom AS route, r.nature AS nature_route, r.sources AS sources, r.note AS note_route,
       h.ordre AS ordre, l.leg_id AS leg_id, l.nature AS nature, l.justification AS justification,
       l.distance_orthodromique_km AS km, l.distance_bas_km AS km_bas, l.distance_haut_km AS km_haut,
       l.altitude_max_m AS altitude_max_m,
       a.place_id AS de_id, a.title AS de, a.lat AS lat_de, a.lon AS lon_de, a.eau AS eau_de, a.vivres AS vivres_de,
       a.location_precision AS precision_de, a.note AS note_de,
       b.place_id AS vers_id, b.title AS vers, b.lat AS lat_vers, b.lon AS lon_vers, b.eau AS eau_vers,
       b.vivres AS vivres_vers, b.location_precision AS precision_vers, b.note AS note_vers
ORDER BY route_id, ordre""",
    "zones_climat": """MATCH (w:WeatherZone)
OPTIONAL MATCH (w)-[:LOCATED_AT]->(p:Place)
RETURN w.zone_id AS zone_id, w.nom AS nom, w.lat AS lat, w.lon AS lon, w.altitude_m AS altitude_m,
       w.tmax AS tmax, w.tmin AS tmin, w.pluie AS pluie, w.neige AS neige, w.tmax_abs AS tmax_abs,
       w.source AS source, p.place_id AS place_id
ORDER BY zone_id""",
    "observations": """MATCH (v:VerifiedObservation)-[:DOCUMENTS]->(e:HistoricalEvent)
OPTIONAL MATCH (v)-[:EXTRACTED_FROM]->(pa:Passage)
RETURN e.event_id AS event_id, v.cand_id AS obs_id, v.auteur AS auteur, v.portee AS portee, v.valeur AS valeur,
       v.unite AS unite, v.qualificatif AS qualificatif, v.repere AS extrait, pa.citation AS citation
ORDER BY event_id, obs_id""",
}


def lire_historique(drv) -> dict:
    """Exécute les 5 requêtes historiques ; renvoie les enregistrements et le temps de chaque requête."""
    out, temps = {}, {}
    with drv.session() as s:
        for k, q in Q_HIST.items():
            t0 = time.perf_counter()
            out[k] = [r.data() for r in s.run(q)]
            temps[k] = round(time.perf_counter() - t0, 4)
    out["meta"] = dict(source="Neo4j (5 requêtes Cypher, espace historique)", temps_s=temps,
                       date=time.strftime("%Y-%m-%dT%H:%M:%S"))
    return out


def ecrire_instantane(h: dict) -> Path:
    """Instantané utilisé seulement si Neo4j est arrêté (mode hors connexion, déclaré comme tel)."""
    CARTO.mkdir(parents=True, exist_ok=True)
    INSTANTANE.write_text(json.dumps(h, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return INSTANTANE


def lire_instantane() -> dict:
    h = json.loads(INSTANTANE.read_text(encoding="utf-8"))
    h["meta"] = dict(h["meta"], source=f"instantané du {h['meta']['date']} (Neo4j indisponible)")
    return h


def couche(nom: str) -> dict:
    """Couche GeoJSON préparée par tools/build_cartographie.py (aucune bibliothèque géographique requise ici)."""
    return json.loads((CARTO / f"{nom}.geojson").read_text(encoding="utf-8"))


def etendu(types_lieu) -> bool:
    return bool({t.strip() for t in str(types_lieu or "").split(",")} & ETENDUS)


def controles_historiques(h: dict) -> dict:
    """Cohérence chronologique et géographique de ce qui est affiché (aucune valeur complétée)."""
    ev = {e["event_id"]: e for e in h["evenements"]}
    suite = [(a, e["suivant"]) for a, e in ev.items() if e["suivant"]]
    chrono = all(ev[a]["annee"] >= ev[b]["annee"] for a, b in suite)        # années av. J.-C. : décroissantes
    coords = all(-90 <= e["lat"] <= 90 and -180 <= e["lon"] <= 180 for e in ev.values() if e["lat"] is not None)
    segs = all(s["lat_de"] is not None and s["lat_vers"] is not None for s in h["segments"]) if h["segments"] else True
    return dict(evenements=len(ev), localises=sum(e["lat"] is not None for e in ev.values()),
                non_localises=sorted(a for a, e in ev.items() if e["lat"] is None),
                chronologie_croissante=chrono, coordonnees_valides=coords,
                segments=len(h["segments"]), segments_entre_lieux_localises=sum(
                    s["lat_de"] is not None and s["lat_vers"] is not None for s in h["segments"]),
                segments_tous_localises=segs, itineraires=len({r["route_id"] for r in h["itineraires"]}),
                troncons=len(h["itineraires"]), zones_climat=len(h["zones_climat"]))


# ---------------------------------------------------------------------------------------------- espace expérimental
def sans_contraintes(d: dict, desactivees) -> dict:
    """Copie du réseau sans les contraintes désactivées par l'utilisateur (en mémoire : rien n'est écrit dans Neo4j)."""
    desactivees = set(desactivees or ())
    return dict(d, contraintes=[c for c in d["contraintes"] if c["c_id"] not in desactivees])


def arcs_fermes(d: dict, mois: int) -> set:
    return {leg for c in d["contraintes"] if c["type"] == "fermeture" for leg, m in c["arcs"].items() if int(mois) in m}


def arcs_enneiges(d: dict, mois: int) -> set:
    return {leg for c in d["contraintes"] if c["type"] == "neige" for leg, m in c["arcs"].items() if int(mois) in m}


def _indicateurs(net, sc, b, sol) -> dict:
    legs = {a.leg_id: a for a in net.arcs}
    r = lm.simuler(net, sc, b, [legs[x] for x in sol.arcs], lm.attentes_de(sol), vivres_dur=False, fermetures_dures=False)
    attentes = [(e[1], int(e[3] - e[2])) for e in sol.etapes if e[0] == "attente" and e[3] > e[2]]
    return dict(faisable=True, arrivee=int(sol.arrivee), deficit=int(sol.deficit), arcs=list(sol.arcs),
                attente=int(sum(lm.attentes_de(sol))), attentes=attentes, R_hommes=round(float(r["R_hommes"]), 2),
                R_chevaux=round(float(r["R_chevaux"]), 2), jours_neige=int(r["jours_neige"]),
                violations=len(r["violations"]), jours_sans_vivres=int(r["deficit_vivres"]), methode=sol.methode,
                statut=statuts.statut_de(sol))


def trajectoires(d: dict, params: dict, methode: str = "etiquetage", complet: bool = True,
                 limite_s: float = resolution.LIMITE_INTERACTIVE_S) -> dict:
    """Solutions effectivement calculées sur un réseau abstrait :
    - duree_min : optimum lexicographique (arrivée, puis jours sans eau), calculé par l'étiquetage (méthode exacte) ;
    - front : front exact (arrivée, jours sans eau) par ε-contrainte (étiquetage) ;
    - deficit_min : point du front de plus petit déficit (puis plus petite arrivée).
    methode = "plne" : la PLNE est AUSSI résolue (contrôle, limite `limite_s`) ; son statut est rendu dans `plne` et la
    solution affichée ne vient d'elle que si elle est optimale. Une limite de temps n'est jamais une infaisabilité.
    complet = False : le solveur ignore les contraintes saisonnières SUBJECT_TO ; chaque plan est alors rejoué sous les
    contraintes complètes (`rejeu`)."""
    net, b = nw.vers_modele(d, complet=complet)
    sc = nw.scenario_defaut(d, **params)
    t0 = time.perf_counter()
    s, code = resolution.etiquetage(net, sc, b)
    out = dict(params=dict(params), methode=methode, complet=complet,
               fermes=sorted(arcs_fermes(d, sc.mois)) if complet else [],
               enneiges=sorted(arcs_enneiges(d, sc.mois)) if complet else [], statut=code,
               solution_par="étiquetage (programmation dynamique, exacte)")
    if methode == "plne":
        sp, cp = resolution.plne(net, sc, b, limite_s)
        out["plne"] = dict(statut=cp, libelle=statuts.libelle(cp), secondes=round(float(sp.secondes), 2),
                           limite_s=limite_s, arrivee=sp.arrivee if sp.faisable else None,
                           deficit=sp.deficit if sp.faisable else None, accord=resolution.accord(sp, cp, s, code))
        if cp == statuts.OPTIMAL:
            s, code = sp, cp
            out["solution_par"] = "PLNE (SCIP), optimum démontré"
        else:
            out["solution_par"] = (f"étiquetage (méthode exacte) : la PLNE n'a pas conclu — {statuts.libelle(cp).lower()}"
                                   if not statuts.infaisabilite_prouvee(cp) else out["solution_par"])
    out["secondes"] = round(time.perf_counter() - t0, 4)
    if not s.faisable:
        out.update(duree_min=dict(faisable=False, statut=code), front=[], deficit_min=dict(faisable=False, statut=code))
        if statuts.infaisabilite_prouvee(code):           # infaisabilité DÉMONTRÉE : causes par itinéraire
            out["diagnostic"] = lm.diagnostic(net, sc, b)
        return out
    out["duree_min"] = _indicateurs(net, sc, b, s)
    fr = lm.front_rcspp(net, replace(sc), b, lm.etiquetage)
    out["front"] = [_indicateurs(net, sc, b, x) for x in fr]
    out["deficit_min"] = min(out["front"], key=lambda x: (x["deficit"], x["arrivee"])) if out["front"] else out["duree_min"]
    if not complet:
        from src.logistics.coupling import rejouer
        vrai, bv = nw.vers_modele(d, complet=True)
        out["rejeu"] = {k: rejouer(sol, vrai, bv, sc) for k, sol in (("duree_min", s),)}
    return out


def coherence_trajectoires(t: dict) -> dict:
    """Contrôles : la solution de durée minimale est le premier point du front ; le front est strictement décroissant en
    déficit ; la solution de déficit minimal appartient au front."""
    if not t["duree_min"].get("faisable"):
        return dict(faisable=False)
    fr = t["front"]
    return dict(faisable=True,
                duree_min_egale_premier_point=(t["duree_min"]["arrivee"], t["duree_min"]["deficit"]) == (fr[0]["arrivee"], fr[0]["deficit"]),
                front_decroissant=all(a["deficit"] > b["deficit"] and a["arrivee"] < b["arrivee"] for a, b in zip(fr, fr[1:])),
                deficit_min_dans_front=t["deficit_min"] in fr)
