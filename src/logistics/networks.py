"""Réseaux EXPÉRIMENTAUX abstraits de navigation générique : définition, fichiers, Neo4j, extraction Cypher.

Aucun nœud ne correspond à un lieu réel ; aucune donnée historique n'est utilisée ici. Les valeurs du véhicule
générique reprennent les besoins de référence déclarés (protocole v3, section B) à titre d'ordre de grandeur.

Chaîne de données :
    définitions (ce module) → fichiers JSON (Data/experimental/networks/, empreintes SHA-256)
                            → Neo4j (MERGE, idempotent) → requêtes Cypher → adaptateur → modèles de src/logistics/model.py

Correspondance avec le sujet : Ship → NetVehicle ; Port → NetNode ; Leg → NetLeg ; Route → NetRoute (itinéraire
calculé, enregistrable) ; WeatherZone → NetZone ; Regulation → NetConstraint (contraintes physiques ou d'exploitation :
neige, fermeture saisonnière, autonomies ; ce ne sont pas des règles juridiques). Relations du sujet :
DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO ; appartenance au réseau : IN_NETWORK.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from pathlib import Path

from . import model as lm

ROOT = Path(__file__).resolve().parents[2]
NET_DIR = ROOT / "Data" / "experimental" / "networks"
NATURE = "expérimental abstrait (aucun lieu réel)"
GENERATEUR = "src/logistics/networks.py"
TYPES_CONTRAINTES = ("neige", "fermeture", "chaleur", "autonomie_eau", "autonomie_vivres")


class DonneesInvalides(ValueError):
    """Données d'un réseau incomplètes ou incohérentes (jamais complétées silencieusement)."""


def profil(base: float, amplitude: float, pic: int = 7) -> list:
    """Profil de température SYNTHÉTIQUE (sinusoïde déclarée, °C) : maximum au mois `pic`."""
    return [round(base + amplitude * math.cos(2 * math.pi * (m - pic) / 12), 1) for m in range(1, 13)]


VEHICULE = dict(nom="convoi générique (abstrait)", vitesse_km_j=30.0, autonomie_eau_j=4, autonomie_vivres_j=30,
                autonomie_vivres_legere_j=2, ration_kg=0.845, orge_kg=7.57, eau_min_l=4.5, eau_25_l=6.0, eau_max_l=25.0,
                cheval_eau_bas_l=26.0, cheval_eau_haut_l=39.0,
                note="ordres de grandeur de référence déclarés (protocole v3, section B), pour un véhicule abstrait")
Z_TEMPERE = dict(zone_id="Z-T", nom="zone tempérée (synthétique)", tmax=profil(22, 8))
Z_FROID = dict(zone_id="Z-F", nom="zone d'altitude (synthétique)", tmax=profil(12, 12))
Z_CHAUD = dict(zone_id="Z-C", nom="zone chaude (synthétique)", tmax=profil(33, 8))


def _net(net_id, nom, topologie, description, noeuds, arcs, contraintes=(), zones=(Z_TEMPERE,), mois=1, horizon=40,
         vehicule=None, role=""):
    v = dict(VEHICULE, **(vehicule or {}))
    return dict(net_id=net_id, nom=nom, topologie=topologie, description=description, role=role, nature=NATURE,
                origine="S", destination="T", mois=mois, horizon=horizon, vehicule=v, zones=[dict(z) for z in zones],
                noeuds=noeuds, arcs=arcs, contraintes=list(contraintes), generateur=GENERATEUR)


def N(node_id, eau, vivres, x, y, zone="Z-T", **kw):
    return dict(node_id=node_id, eau=eau, vivres=vivres, x=x, y=y, zone_id=zone, **kw)


def A(leg_id, de, vers, km, alt=0.0, option="", zones=("Z-T",)):
    return dict(leg_id=leg_id, de=de, vers=vers, km=float(km), alt=float(alt), option=option or f"{de}→{vers}",
                zones=list(zones))


def C(c_id, type_, description, arcs: dict, valeur=None):
    """arcs : {leg_id: [mois concernés]} (relations SUBJECT_TO)."""
    return dict(c_id=c_id, type=type_, description=description, arcs={k: list(v) for k, v in arcs.items()},
                valeur=valeur)


def pedagogiques() -> list:
    out = []
    out.append(_net(
        "NET-SIMPLE", "Réseau simple à trois itinéraires", "simple",
        "Exemple M1 calculable à la main : par A (6 j, 2 j sans eau), par B (7 j, 1 j), direct (8 j, 4 j, dominé).",
        [N("S", "oui", "oui", 0, 0), N("A", "non", "non", 1, 0.8), N("B", "oui", "non", 1, -0.8), N("T", "oui", "oui", 2, 0)],
        [A("a1", "S", "A", 90, option="par A"), A("a2", "A", "T", 90, option="par A"),
         A("a3", "S", "B", 150, option="par B"), A("a4", "B", "T", 60, option="par B"),
         A("a5", "S", "T", 240, option="direct")], horizon=30, role="exemple manuel M1"))
    out.append(_net(
        "NET-SAISON", "Col saisonnier contre plaine", "contraintes saisonnières",
        "Le col (4 j) est fermé de décembre à février et enneigé de janvier à mars ; la plaine (10 j) est toujours ouverte.",
        [N("S", "oui", "oui", 0, 0), N("P", "oui", "non", 1, 0.8, zone="Z-F"), N("L", "oui", "oui", 1, -0.8),
         N("T", "oui", "oui", 2, 0)],
        [A("c1", "S", "P", 60, 2600, "col", ("Z-F",)), A("c2", "P", "T", 60, 2600, "col", ("Z-F",)),
         A("p1", "S", "L", 150, 0, "plaine"), A("p2", "L", "T", 150, 0, "plaine")],
        [C("K-NEIGE", "neige", "neige au col (vitesse × s)", {"c1": [1, 2, 3], "c2": [1, 2, 3]}),
         C("K-FERM", "fermeture", "col fermé", {"c1": [12, 1, 2], "c2": [12, 1, 2]})],
        zones=(Z_TEMPERE, Z_FROID), horizon=120, role="fenêtre saisonnière (M2)"))
    out.append(_net(
        "NET-RESSOURCES", "Chaîne à ravitaillement (dépôts)", "ressources limitées",
        "Exemple M3 : 10 + 15 + 12 + 14 = 51 jours de besoin, 30 emportés : sans dépôt, infaisable ; PL des dépôts.",
        [N("S", "oui", "oui", 0, 0), N("A", "oui", "non", 1, 0), N("B", "oui", "non", 2, 0), N("C", "oui", "non", 3, 0),
         N("T", "oui", "oui", 4, 0)],
        [A("r1", "S", "A", 300), A("r2", "A", "B", 450), A("r3", "B", "C", 360), A("r4", "C", "T", 420)],
        horizon=80, role="exemples manuels M3 (dépôts, dual, grand M)"))
    out.append(_net(
        "NET-INCOMPATIBLE", "Contraintes incompatibles", "contraintes incompatibles",
        "Itinéraire par X fermé toute l'année ; itinéraire par Y : un arc de 40 jours sans vivres (> 30 j d'autonomie).",
        [N("S", "oui", "oui", 0, 0), N("X", "oui", "oui", 1, 0.8), N("Y", "oui", "non", 1, -0.8), N("T", "oui", "oui", 2, 0)],
        [A("x1", "S", "X", 90, option="par X"), A("x2", "X", "T", 90, option="par X"),
         A("y1", "S", "Y", 1200, option="par Y"), A("y2", "Y", "T", 60, option="par Y")],
        [C("K-FERM-X", "fermeture", "passage par X interdit toute l'année", {"x1": list(range(1, 13))})],
        horizon=120, role="infaisabilité expliquée"))
    out.append(_net(
        "NET-PARETO", "Plusieurs solutions efficaces", "compromis",
        "Front (arrivée, jours sans eau) à trois points : par A (6 ; 2), par B (7 ; 1), par C (8 ; 0) ; par D dominé.",
        [N("S", "oui", "oui", 0, 0), N("A", "non", "non", 1, 1.2), N("B", "oui", "non", 1, 0.4), N("C", "oui", "oui", 1, -0.4),
         N("D", "non", "non", 1, -1.2), N("T", "oui", "oui", 2, 0)],
        [A("a1", "S", "A", 90, option="par A"), A("a2", "A", "T", 90, option="par A"),
         A("b1", "S", "B", 150, option="par B"), A("b2", "B", "T", 60, option="par B"),
         A("c1", "S", "C", 120, option="par C"), A("c2", "C", "T", 120, option="par C"),
         A("d1", "S", "D", 150, option="par D"), A("d2", "D", "T", 150, option="par D")],
        horizon=40, role="front de Pareto non trivial"))
    out.append(_net(
        "NET-MULTICRITERE", "Col, plaine et désert sur douze périodes", "multicritère",
        "Trois itinéraires, profils de température synthétiques, neige au col de janvier à mars, difficulté D ∈ [0,2 ; 0,6] en A.",
        [N("S", "oui", "oui", 0, 0), N("A", "inconnu", "non", 1, 0.8, zone="Z-F", D_bas=0.2, D_haut=0.6),
         N("B", "oui", "inconnu", 1, 0), N("T", "oui", "oui", 2, 0)],
        [A("m1", "S", "A", 150, 2500, "col (par A)", ("Z-F",)), A("m2", "A", "T", 120, 0, "col (par A)", ("Z-T",)),
         A("m3", "S", "B", 240, 0, "plaine (par B)", ("Z-T",)), A("m4", "B", "T", 180, 0, "plaine (par B)", ("Z-T",)),
         A("m5", "S", "T", 330, 0, "désert (direct)", ("Z-C",))],
        [C("K-NEIGE", "neige", "neige au col", {"m1": [1, 2, 3]}),
         C("K-CHAUD", "chaleur", "chaleur sur le désert (alerte, consommation d'eau)", {"m5": [6, 7, 8]})],
        zones=(Z_TEMPERE, Z_FROID, Z_CHAUD), horizon=60, role="multicritère et Proposition 1"))
    out.append(_net(
        "NET-DYN", "Réseau isolé pour la mise à jour dynamique", "mise à jour dynamique",
        "Deux itinéraires ; l'expérience ajoute puis retire une fermeture dans Neo4j pour vérifier la propagation.",
        [N("S", "oui", "oui", 0, 0), N("A", "oui", "oui", 1, 0.8), N("B", "oui", "oui", 1, -0.8), N("T", "oui", "oui", 2, 0)],
        [A("d1", "S", "A", 90, option="par A"), A("d2", "A", "T", 90, option="par A"),
         A("d3", "S", "B", 150, option="par B"), A("d4", "B", "T", 150, option="par B")],
        horizon=60, role="expérience de mise à jour dynamique (isolée)"))
    return out


def genere(net_id: str, n: int, graine: int) -> dict:
    """Réseau en couches (graphe orienté sans circuit) de n nœuds : distances, altitudes, ressources, zones et
    contraintes tirées avec une graine ; véhicule plus ou moins contraint. Toujours au moins un chemin S → T."""
    rng = random.Random(graine)
    k = max(3, round(math.sqrt(n)))                       # couches intermédiaires
    inter = [f"N{i:02d}" for i in range(n - 2)]
    layers = [inter[i::k] for i in range(k)]
    layers = [sorted(lay) for lay in layers if lay]
    pos = {"S": (0, 0.0), "T": (len(layers) + 1, 0.0)}
    for li, lay in enumerate(layers):
        for j, nd in enumerate(lay):
            pos[nd] = (li + 1, j - (len(lay) - 1) / 2)
    zone_of = {}
    noeuds = [N("S", "oui", "oui", 0, 0.0), N("T", "oui", "oui", pos["T"][0], 0.0)]
    for nd in inter:
        z = rng.choice(["Z-T", "Z-T", "Z-F", "Z-C"])
        zone_of[nd] = z
        noeuds.append(N(nd, rng.choices(["oui", "non", "inconnu"], [0.5, 0.3, 0.2])[0],
                        rng.choices(["oui", "non", "inconnu"], [0.3, 0.5, 0.2])[0], pos[nd][0], pos[nd][1], zone=z))
    arcs, cnt = [], 0
    seq = [["S"]] + layers + [["T"]]

    def add(a, b):
        nonlocal cnt
        cnt += 1
        haut = zone_of.get(b) == "Z-F" or zone_of.get(a) == "Z-F"
        z = "Z-F" if haut else (zone_of.get(b) or zone_of.get(a) or "Z-T")
        arcs.append(A(f"e{cnt:03d}", a, b, round(rng.uniform(60, 220), 1), 2600 if haut else rng.choice([0, 400, 1200]),
                      f"{a}→{b}", (z,)))
    for li in range(len(seq) - 1):
        cur, nxt = seq[li], seq[li + 1]
        for a in cur:
            for b in rng.sample(nxt, min(len(nxt), rng.randint(1, 3))):
                add(a, b)
        for b in nxt:                                     # chaque nœud de la couche suivante a un prédécesseur
            if not any(x["vers"] == b for x in arcs):
                add(rng.choice(cur), b)
        if li + 2 < len(seq):                             # quelques arcs sautant une couche
            for a in cur:
                if rng.random() < 0.15:
                    add(a, rng.choice(seq[li + 2]))
    hauts = [a["leg_id"] for a in arcs if a["alt"] >= 2000]
    chauds = [a["leg_id"] for a in arcs if a["zones"] == ["Z-C"]]
    cons = []
    if hauts:
        cons.append(C("K-NEIGE", "neige", "neige sur les arcs d'altitude", {h: [12, 1, 2, 3] for h in hauts}))
        fermes = [h for h in hauts if rng.random() < 0.5]
        if fermes:
            cons.append(C("K-FERM", "fermeture", "arcs d'altitude fermés en hiver", {h: [12, 1, 2] for h in fermes}))
    if chauds:
        cons.append(C("K-CHAUD", "chaleur", "chaleur (alerte)", {c: [6, 7, 8] for c in chauds}))
    veh = dict(autonomie_eau_j=rng.choice([3, 4, 5]), autonomie_vivres_j=rng.choice([12, 18, 24, 30]))
    return _net(net_id, f"Réseau généré de {n} nœuds (graine {graine})", "couches",
                f"Graphe en {len(layers)} couches, {len(arcs)} arcs ; contraintes saisonnières tirées avec la graine.",
                noeuds, arcs, cons, zones=(Z_TEMPERE, Z_FROID, Z_CHAUD), horizon=150, vehicule=veh,
                role=f"banc A/B/C (taille {n})")


GENERES = [(f"NET-G{n:02d}-{i}", n, 1000 * n + i) for n in (8, 12, 16, 20) for i in (1, 2, 3)]


def tous() -> list:
    return pedagogiques() + [genere(nid, n, g) for nid, n, g in GENERES]


# ============================================================================== fichiers (configuration B)
def valider(d: dict) -> None:
    """Contrôle les données d'un réseau ; lève DonneesInvalides (aucune valeur complétée)."""
    req = ("net_id", "origine", "destination", "mois", "horizon", "vehicule", "noeuds", "arcs", "zones", "contraintes")
    manq = [k for k in req if k not in d or d[k] is None]
    if manq:
        raise DonneesInvalides(f"{d.get('net_id', '?')} : champs manquants {manq}")
    ids = {x["node_id"] for x in d["noeuds"]}
    if d["origine"] not in ids or d["destination"] not in ids:
        raise DonneesInvalides(f"{d['net_id']} : origine ou destination inconnue")
    zones = {z["zone_id"] for z in d["zones"]}
    for z in d["zones"]:
        if len(z.get("tmax") or []) != 12:
            raise DonneesInvalides(f"{d['net_id']} : zone {z.get('zone_id')} sans 12 températures")
    for x in d["noeuds"]:
        if x.get("eau") not in ("oui", "non", "inconnu") or x.get("vivres") not in ("oui", "non", "inconnu"):
            raise DonneesInvalides(f"{d['net_id']} : ressource invalide au nœud {x.get('node_id')}")
        if x.get("zone_id") not in zones:
            raise DonneesInvalides(f"{d['net_id']} : zone inconnue au nœud {x.get('node_id')}")
    legs = set()
    for a in d["arcs"]:
        if a.get("de") not in ids or a.get("vers") not in ids:
            raise DonneesInvalides(f"{d['net_id']} : arc {a.get('leg_id')} entre nœuds inconnus")
        if a.get("km") is None or not (a["km"] > 0):
            raise DonneesInvalides(f"{d['net_id']} : distance invalide sur l'arc {a.get('leg_id')}")
        if not set(a.get("zones") or []) <= zones or not a.get("zones"):
            raise DonneesInvalides(f"{d['net_id']} : zones invalides sur l'arc {a.get('leg_id')}")
        legs.add(a["leg_id"])
    for c in d["contraintes"]:
        if c.get("type") not in TYPES_CONTRAINTES:
            raise DonneesInvalides(f"{d['net_id']} : type de contrainte inconnu {c.get('type')}")
        for leg, mois in c["arcs"].items():
            if leg not in legs:
                raise DonneesInvalides(f"{d['net_id']} : contrainte {c['c_id']} sur un arc inconnu {leg}")
            if not mois or any(not (1 <= int(m) <= 12) for m in mois):
                raise DonneesInvalides(f"{d['net_id']} : mois invalides pour {c['c_id']} sur {leg}")
    v = d["vehicule"]
    for k in ("vitesse_km_j", "autonomie_eau_j", "autonomie_vivres_j"):
        if v.get(k) is None or v[k] <= 0:
            raise DonneesInvalides(f"{d['net_id']} : véhicule sans {k} valide")


def ecrire_fichiers() -> list:
    NET_DIR.mkdir(parents=True, exist_ok=True)
    man = []
    for d in tous():
        valider(d)
        raw = json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
        (NET_DIR / f"{d['net_id']}.json").write_bytes(raw)
        man.append(dict(net_id=d["net_id"], fichier=f"Data/experimental/networks/{d['net_id']}.json",
                        sha256=hashlib.sha256(raw).hexdigest(), noeuds=len(d["noeuds"]), arcs=len(d["arcs"]),
                        contraintes=len(d["contraintes"]), role=d["role"]))
    (NET_DIR / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    return man


def lire_fichier(net_id: str) -> dict:
    p = NET_DIR / f"{net_id}.json"
    if not p.exists():
        raise DonneesInvalides(f"fichier absent : {p.relative_to(ROOT).as_posix()}")
    d = json.loads(p.read_text(encoding="utf-8"))
    valider(d)
    return d


def manifeste() -> list:
    return json.loads((NET_DIR / "manifest.json").read_text(encoding="utf-8"))


# ============================================================================== Neo4j (configuration C)
CONSTRAINTS_DB = [f"CREATE CONSTRAINT {n} IF NOT EXISTS FOR (x:{l}) REQUIRE x.{k} IS UNIQUE" for n, l, k in (
    ("net_id", "Network", "net_id"), ("netnode_uid", "NetNode", "uid"), ("netleg_uid", "NetLeg", "uid"),
    ("netzone_uid", "NetZone", "uid"), ("netconstraint_uid", "NetConstraint", "uid"),
    ("netvehicle_uid", "NetVehicle", "uid"), ("netroute_uid", "NetRoute", "uid"))]

IMPORT = {
    "network": """MERGE (n:Network {net_id: $d.net_id})
        SET n.nom = $d.nom, n.topologie = $d.topologie, n.description = $d.description, n.role = $d.role,
            n.nature = $d.nature, n.origine = $d.origine, n.destination = $d.destination, n.mois = $d.mois,
            n.horizon = $d.horizon, n.source_fichier = $f, n.sha256 = $h, n.generateur = $d.generateur,
            n.version = coalesce(n.version, 1)""",
    "vehicle": """MATCH (n:Network {net_id: $id}) MERGE (v:NetVehicle {uid: $id + ':VEH'}) SET v += $v, v.net_id = $id
        MERGE (v)-[:IN_NETWORK]->(n)""",
    "zones": """MATCH (n:Network {net_id: $id}) UNWIND $rows AS r MERGE (z:NetZone {uid: $id + ':' + r.zone_id})
        SET z.net_id = $id, z.zone_id = r.zone_id, z.nom = r.nom, z.tmax = r.tmax,
            z.note = 'profil de température synthétique (déclaré)' MERGE (z)-[:IN_NETWORK]->(n)""",
    "nodes": """MATCH (n:Network {net_id: $id}) UNWIND $rows AS r MERGE (x:NetNode {uid: $id + ':' + r.node_id})
        SET x.net_id = $id, x.node_id = r.node_id, x.eau = r.eau, x.vivres = r.vivres, x.x = r.x, x.y = r.y,
            x.zone_id = r.zone_id, x.D_bas = r.D_bas, x.D_haut = r.D_haut MERGE (x)-[:IN_NETWORK]->(n)""",
    "legs": """MATCH (n:Network {net_id: $id}) UNWIND $rows AS r MERGE (l:NetLeg {uid: $id + ':' + r.leg_id})
        SET l.net_id = $id, l.leg_id = r.leg_id, l.km = r.km, l.alt = r.alt, l.option = r.option
        MERGE (l)-[:IN_NETWORK]->(n)
        WITH l, r MATCH (a:NetNode {uid: $id + ':' + r.de}), (b:NetNode {uid: $id + ':' + r.vers})
        MERGE (l)-[:DEPARTS_FROM]->(a) MERGE (l)-[:ARRIVES_AT]->(b)""",
    "crosses": """UNWIND $rows AS r MATCH (l:NetLeg {uid: $id + ':' + r.leg_id}), (z:NetZone {uid: $id + ':' + r.zone_id})
        MERGE (l)-[c:CROSSES]->(z) SET c.ordre = r.ordre""",
    "constraints": """MATCH (n:Network {net_id: $id}), (v:NetVehicle {uid: $id + ':VEH'}) UNWIND $rows AS r
        MERGE (k:NetConstraint {uid: $id + ':' + r.c_id})
        SET k.net_id = $id, k.c_id = r.c_id, k.type = r.type, k.description = r.description, k.valeur = r.valeur,
            k.source = coalesce(k.source, 'définition : ' + $f)
        MERGE (k)-[:IN_NETWORK]->(n) MERGE (k)-[:APPLIES_TO]->(v)""",
    "subject_to": """UNWIND $rows AS r MATCH (l:NetLeg {uid: $id + ':' + r.leg_id}), (k:NetConstraint {uid: $id + ':' + r.c_id})
        MERGE (l)-[s:SUBJECT_TO]->(k) SET s.mois = r.mois""",
    # resynchronisation : ce qui n'est plus dans la définition du réseau est retiré (données générées seulement)
    "sync_nodes": """MATCH (x)-[:IN_NETWORK]->(:Network {net_id: $id})
        WHERE (x:NetNode OR x:NetLeg OR x:NetZone OR x:NetConstraint) AND NOT x.uid IN $keep DETACH DELETE x""",
    "sync_subject": """MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint)
        WHERE NOT [l.leg_id, k.c_id] IN $keep DELETE s""",
}


def payload(d: dict) -> dict:
    """Lignes d'import d'un réseau : les contraintes d'autonomie du véhicule deviennent des NetConstraint
    s'appliquant (APPLIES_TO) au véhicule, et SUBJECT_TO depuis chaque arc (tous les mois)."""
    v = d["vehicule"]
    cons = [dict(c_id=c["c_id"], type=c["type"], description=c["description"], valeur=c.get("valeur"))
            for c in d["contraintes"]]
    cons += [dict(c_id="K-AUTO-EAU", type="autonomie_eau", description="eau emportée (jours)", valeur=v["autonomie_eau_j"]),
             dict(c_id="K-AUTO-VIVRES", type="autonomie_vivres", description="vivres emportés (jours)",
                  valeur=v["autonomie_vivres_j"])]
    subj = [dict(leg_id=leg, c_id=c["c_id"], mois=list(m)) for c in d["contraintes"] for leg, m in c["arcs"].items()]
    subj += [dict(leg_id=a["leg_id"], c_id=k, mois=list(range(1, 13))) for a in d["arcs"]
             for k in ("K-AUTO-EAU", "K-AUTO-VIVRES")]
    nodes = [dict(x, D_bas=x.get("D_bas"), D_haut=x.get("D_haut")) for x in d["noeuds"]]
    crosses = [dict(leg_id=a["leg_id"], zone_id=z, ordre=i) for a in d["arcs"] for i, z in enumerate(a["zones"])]
    keep = ([f"{d['net_id']}:{x['node_id']}" for x in d["noeuds"]] + [f"{d['net_id']}:{a['leg_id']}" for a in d["arcs"]]
            + [f"{d['net_id']}:{z['zone_id']}" for z in d["zones"]] + [f"{d['net_id']}:{c['c_id']}" for c in cons])
    return dict(vehicle={k: v[k] for k in v}, zones=d["zones"], nodes=nodes, legs=d["arcs"], crosses=crosses,
                constraints=cons, subject_to=subj, keep=keep)


def import_neo4j(drv, net_ids=None) -> dict:
    man = {m["net_id"]: m for m in manifeste()}
    counts = {}
    with drv.session() as s:
        for c in CONSTRAINTS_DB:
            s.run(c)
        for nid in (net_ids or list(man)):
            d = lire_fichier(nid)
            p = payload(d)
            f, h = man[nid]["fichier"], man[nid]["sha256"]
            s.run(IMPORT["network"], d=d, f=f, h=h)
            s.run(IMPORT["sync_nodes"], id=nid, keep=p["keep"])
            s.run(IMPORT["vehicle"], id=nid, v=p["vehicle"])
            for k in ("zones", "nodes", "legs", "crosses"):
                s.run(IMPORT[k], id=nid, rows=p[k])
            s.run(IMPORT["constraints"], id=nid, rows=p["constraints"], f=f)
            s.run(IMPORT["sync_subject"], id=nid, keep=[[x["leg_id"], x["c_id"]] for x in p["subject_to"]])
            s.run(IMPORT["subject_to"], id=nid, rows=p["subject_to"])
            counts[nid] = {k: len(p[k]) for k in ("nodes", "legs", "zones", "constraints", "subject_to")}
    return counts


def attendus() -> dict:
    """Comptes attendus dans Neo4j, recalculés depuis les fichiers (validation)."""
    tot = dict(Network=0, NetNode=0, NetLeg=0, NetZone=0, NetConstraint=0, NetVehicle=0, DEPARTS_FROM=0,
               ARRIVES_AT=0, CROSSES=0, SUBJECT_TO=0, APPLIES_TO=0, IN_NETWORK=0)
    for m in manifeste():
        p = payload(lire_fichier(m["net_id"]))
        tot["Network"] += 1
        tot["NetVehicle"] += 1
        for lab, key in (("NetNode", "nodes"), ("NetLeg", "legs"), ("NetZone", "zones"), ("NetConstraint", "constraints")):
            tot[lab] += len(p[key])
        tot["DEPARTS_FROM"] += len(p["legs"])
        tot["ARRIVES_AT"] += len(p["legs"])
        tot["CROSSES"] += len(p["crosses"])
        tot["SUBJECT_TO"] += len(p["subject_to"])
        tot["APPLIES_TO"] += len(p["constraints"])
        tot["IN_NETWORK"] += 1 + len(p["nodes"]) + len(p["legs"]) + len(p["zones"]) + len(p["constraints"])
    return tot


# ---------------------------------------------------------------------------------------- extraction Cypher
Q = {
    "liste": "MATCH (n:Network) RETURN n.net_id AS net_id, n.nom AS nom, n.topologie AS topologie, n.role AS role, "
             "n.version AS version ORDER BY n.net_id",
    "reseau": "MATCH (n:Network {net_id: $id}) OPTIONAL MATCH (v:NetVehicle)-[:IN_NETWORK]->(n) "
              "RETURN n {.*} AS reseau, v {.*} AS vehicule",
    "noeuds": "MATCH (x:NetNode)-[:IN_NETWORK]->(:Network {net_id: $id}) RETURN x {.*} AS noeud ORDER BY x.node_id",
    "zones": "MATCH (z:NetZone)-[:IN_NETWORK]->(:Network {net_id: $id}) RETURN z {.*} AS zone ORDER BY z.zone_id",
    "arcs": "MATCH (l:NetLeg)-[:IN_NETWORK]->(:Network {net_id: $id}) "
            "MATCH (l)-[:DEPARTS_FROM]->(a:NetNode), (l)-[:ARRIVES_AT]->(b:NetNode) "
            "OPTIONAL MATCH (l)-[c:CROSSES]->(z:NetZone) WITH l, a, b, z, c ORDER BY c.ordre "
            "RETURN l {.*} AS arc, a.node_id AS de, b.node_id AS vers, collect(z.zone_id) AS zones ORDER BY arc.leg_id",
    "contraintes": "MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle) "
                   "RETURN l.leg_id AS arc, k.c_id AS contrainte, k.type AS type, s.mois AS mois, k.valeur AS valeur, "
                   "k.description AS description, k.source AS source, v.nom AS vehicule ORDER BY arc, contrainte",
}


def lire_neo4j(drv, net_id: str) -> tuple[dict, dict]:
    """Extrait un réseau par Cypher et le remet au format des fichiers. Renvoie (données, mesures)."""
    t0 = time.perf_counter()
    with drv.session() as s:
        head = s.run(Q["reseau"], id=net_id).single()
        if head is None:
            raise DonneesInvalides(f"réseau {net_id} absent de Neo4j (lancer tools/neo4j_import.py)")
        noeuds = [r["noeud"] for r in s.run(Q["noeuds"], id=net_id)]
        zones = [r["zone"] for r in s.run(Q["zones"], id=net_id)]
        arcs = [r.data() for r in s.run(Q["arcs"], id=net_id)]
        cons = [r.data() for r in s.run(Q["contraintes"], id=net_id)]
    t1 = time.perf_counter()
    R, V = dict(head["reseau"]), dict(head["vehicule"] or {})
    par_c = {}
    for c in cons:
        if c["type"] in ("autonomie_eau", "autonomie_vivres"):
            continue
        e = par_c.setdefault(c["contrainte"], dict(c_id=c["contrainte"], type=c["type"], description=c["description"],
                                                    valeur=c["valeur"], arcs={}))
        e["arcs"][c["arc"]] = list(c["mois"])
    d = dict(net_id=R["net_id"], nom=R.get("nom"), topologie=R.get("topologie"), description=R.get("description"),
             role=R.get("role"), nature=R.get("nature"), origine=R.get("origine"), destination=R.get("destination"),
             mois=R.get("mois"), horizon=R.get("horizon"), generateur=R.get("generateur"),
             vehicule={k: V[k] for k in V if k not in ("uid", "net_id")} or None,
             zones=[dict(zone_id=z["zone_id"], nom=z.get("nom"), tmax=list(z["tmax"]) if z.get("tmax") else None) for z in zones],
             noeuds=[{k: x.get(k) for k in ("node_id", "eau", "vivres", "x", "y", "zone_id", "D_bas", "D_haut")} for x in noeuds],
             arcs=[dict(leg_id=a["arc"]["leg_id"], de=a["de"], vers=a["vers"], km=a["arc"].get("km"), alt=a["arc"].get("alt"),
                        option=a["arc"].get("option"), zones=a["zones"]) for a in arcs],
             contraintes=list(par_c.values()))
    # autonomies : lues sur les contraintes APPLIES_TO du véhicule (valeur), pas seulement sur le véhicule
    for c in cons:
        if c["type"] == "autonomie_eau" and d["vehicule"] is not None:
            d["vehicule"]["autonomie_eau_j"] = c["valeur"]
        if c["type"] == "autonomie_vivres" and d["vehicule"] is not None:
            d["vehicule"]["autonomie_vivres_j"] = c["valeur"]
    valider(d)
    return d, dict(secondes_cypher=round(t1 - t0, 4), version=R.get("version"), requetes=len(Q) - 1)


# ---------------------------------------------------------------------------------------- adaptateur
def vers_modele(d: dict, complet: bool = True) -> tuple:
    """Données d'un réseau → (Reseau, Besoins) des modèles de src/logistics/model.py.
    complet = False : configuration A (informations incomplètes) : les contraintes saisonnières SUBJECT_TO (neige,
    fermeture) sont ignorées ; topologie, distances, véhicule et ressources des étapes restent connus."""
    valider(d)
    ztmax = {z["zone_id"]: tuple(float(t) for t in z["tmax"]) for z in d["zones"]}
    neige, ferm = {}, {}
    for c in d["contraintes"]:
        for leg, mois in c["arcs"].items():
            if c["type"] == "neige":
                neige.setdefault(leg, set()).update(int(m) for m in mois)
            elif c["type"] == "fermeture":
                ferm.setdefault(leg, set()).update(int(m) for m in mois)
    arcs = []
    for a in sorted(d["arcs"], key=lambda x: x["leg_id"]):
        nm = neige.get(a["leg_id"], set()) if complet else set()
        arcs.append(lm.Arc(a["leg_id"], a["de"], a["vers"], a["option"], "arc abstrait", float(a["km"]), float(a["alt"]),
                           tuple(ztmax[z] for z in a["zones"]),
                           (tuple(2.0 if m + 1 in nm else 0.0 for m in range(12)),),
                           fermeture=tuple(sorted(ferm.get(a["leg_id"], set()))) if complet else ()))
    nodes = sorted(d["noeuds"], key=lambda x: x["node_id"])
    epi = {x["node_id"]: [(f"difficulté {x['node_id']}", float(x["D_bas"]), float(x["D_haut"]), True)]
           for x in nodes if x.get("D_bas") is not None}
    net = lm.Reseau(d["net_id"], arcs, {x["node_id"]: x["eau"] for x in nodes}, {x["node_id"]: x["vivres"] for x in nodes},
                    epi, d["origine"], d["destination"], {x["node_id"]: ztmax[x["zone_id"]] for x in nodes})
    v = d["vehicule"]
    b = lm.Besoins(vitesse=float(v["vitesse_km_j"]), ration_kg=float(v["ration_kg"]), orge_kg=float(v["orge_kg"]),
                   eau_min=float(v["eau_min_l"]), eau_25=float(v["eau_25_l"]), eau_max=float(v["eau_max_l"]),
                   cheval_eau=(float(v["cheval_eau_bas_l"]), float(v["cheval_eau_haut_l"])),
                   autonomie_eau=int(v["autonomie_eau_j"]),
                   autonomie_vivres={"bagages": int(v["autonomie_vivres_j"]), "legere": int(v["autonomie_vivres_legere_j"])})
    return net, b


def scenario_defaut(d: dict, **kw) -> lm.Scenario:
    base = dict(mois=int(d["mois"]), f=1.0, m=1.0, s=0.5, inconnu="absent", horizon=int(d["horizon"]))
    base.update(kw)
    return lm.Scenario(**base)


def enregistrer_route(drv, net_id: str, route_uid: str, sol: dict, scenario: dict) -> None:
    """Enregistre une route CALCULÉE sur un réseau expérimental (NetRoute -[:HAS_LEG]-> NetLeg)."""
    legs = [dict(leg_id=x[1], ordre=i, depart_jour=x[2], arrivee_jour=x[3])
            for i, x in enumerate([e for e in sol["etapes"] if e[0] == "marche"])]
    if not sol.get("faisable") or not legs:
        raise ValueError("Une route réalisable avec étapes est requise")

    def sauvegarder(tx):
        # La contrainte d'unicité empêche tout écrasement, même en cas de collision.
        record = tx.run("""
            MATCH (n:Network {net_id:$id})
            CREATE (r:NetRoute {uid:$rid, net_id:$id, arrivee_jour:$arr, jours_sans_eau:$dfc,
                    methode:$m, scenario:$sc, nature:'itinéraire calculé sur un réseau expérimental abstrait',
                    cree_le:datetime()})-[:IN_NETWORK]->(n)
            WITH r UNWIND $legs AS x
            MATCH (l:NetLeg {uid:$id + ':' + x.leg_id})
            CREATE (r)-[h:HAS_LEG]->(l) SET h += x RETURN count(h) AS nb
            """, id=net_id, rid=route_uid, legs=legs, arr=sol["arrivee"], dfc=sol["deficit"],
            m=sol["methode"], sc=json.dumps(scenario, ensure_ascii=False)).single()
        if not record or record["nb"] != len(legs):
            raise ValueError("Réseau ou étape absente, sauvegarde annulée")

    with drv.session() as s:
        s.execute_write(sauvegarder)
