"""Couplage graphe de connaissances – solveurs : configurations A, B, C et mise à jour dynamique.

Protocole figé avant les calculs confirmatoires : experiments/PROTOCOL_couplage_ABC.md (empreinte SHA-256).

- A : informations INCOMPLÈTES (fichiers) : contraintes saisonnières SUBJECT_TO (neige, fermeture) ignorées.
- B : informations complètes lues dans les FICHIERS JSON.
- C : informations complètes extraites de NEO4J par Cypher.
A/B mesure l'effet de l'information ; B/C l'effet du support (mêmes données → mêmes résultats attendus).
Le plan de A est rejoué sous les vraies contraintes (celles de B) : faisabilité réelle, violations, retard.
"""
from __future__ import annotations

import time
from dataclasses import asdict, replace

import pandas as pd

from . import model as lm
from . import networks as nw


def charger(net_id: str, config: str, drv=None) -> tuple:
    """Renvoie (Reseau, Besoins, données, mesures) pour la configuration 'A', 'B' ou 'C'."""
    t0 = time.perf_counter()
    if config == "C":
        if drv is None:
            raise nw.DonneesInvalides("configuration C : connexion Neo4j requise (aucun repli sur les fichiers)")
        d, mes = nw.lire_neo4j(drv, net_id)
    else:
        d, mes = nw.lire_fichier(net_id), {}
    t1 = time.perf_counter()
    net, b = nw.vers_modele(d, complet=(config != "A"))
    mes = dict(mes, secondes_extraction=round(t1 - t0, 4), secondes_adaptation=round(time.perf_counter() - t1, 4))
    return net, b, d, mes


def resoudre(net, b, sc, methode: str = "etiquetage") -> lm.Solution:
    return {"etiquetage": lm.etiquetage, "plne": lm.plne}[methode](net, sc, b)


def rejouer(sol: lm.Solution, net_vrai: lm.Reseau, b, sc) -> dict:
    """Rejoue un plan (chemin et attentes) sous les vraies contraintes, sans les rendre bloquantes, pour mesurer
    ce que coûterait une décision prise avec des informations incomplètes."""
    legs = {a.leg_id: a for a in net_vrai.arcs}
    ch = [legs[x] for x in sol.arcs]
    r = lm.simuler(net_vrai, sc, b, ch, lm.attentes_de(sol), vivres_dur=False, fermetures_dures=False)
    ok = not r["violations"] and r["deficit_vivres"] == 0 and r["duree"] <= sc.horizon and r["deficit_eau"] <= sc.epsilon
    return dict(realisable=ok, arrivee_reelle=r["duree"], deficit_reel=r["deficit_eau"], jours_sans_vivres=r["deficit_vivres"],
                violations=len(r["violations"]), detail_violations=";".join(r["violations"]))


def comparer(drv, net_ids, mois_list=(1, 4, 7, 10), methode: str = "etiquetage") -> pd.DataFrame:
    rows = []
    for nid in net_ids:
        netB, bB, dB, mB = charger(nid, "B")
        netC, bC, dC, mC = charger(nid, "C", drv)
        netA, bA, _, mA = charger(nid, "A")
        egal = (netB == netC) and (bB == bC)
        for mois in mois_list:
            sc = nw.scenario_defaut(dB, mois=mois)
            res = {}
            for cfg, (net, b) in (("A", (netA, bA)), ("B", (netB, bB)), ("C", (netC, bC))):
                t0 = time.perf_counter()
                s = resoudre(net, b, sc, methode)
                res[cfg] = (s, time.perf_counter() - t0)
            sA, sB, sC = res["A"][0], res["B"][0], res["C"][0]
            row = dict(reseau=nid, mois=mois, methode=methode, donnees_B_egales_C=egal,
                       B_faisable=sB.faisable, B_arrivee=sB.arrivee, B_deficit=sB.deficit, B_arcs=";".join(sB.arcs),
                       C_faisable=sC.faisable, C_arrivee=sC.arrivee, C_deficit=sC.deficit,
                       B_egal_C=(sB.faisable, sB.arrivee, sB.deficit, sB.arcs) == (sC.faisable, sC.arrivee, sC.deficit, sC.arcs),
                       A_faisable_annonce=sA.faisable, A_arrivee_annoncee=sA.arrivee, A_deficit_annonce=sA.deficit,
                       A_arcs=";".join(sA.arcs),
                       s_extraction_fichiers=mB["secondes_extraction"], s_extraction_cypher=mC["secondes_extraction"],
                       s_resolution_A=round(res["A"][1], 4), s_resolution_B=round(res["B"][1], 4),
                       s_resolution_C=round(res["C"][1], 4))
            if sA.faisable:
                rj = rejouer(sA, netB, bB, sc)
                row.update({f"A_{k}": v for k, v in rj.items()})
                row["A_retard"] = rj["arrivee_reelle"] - sA.arrivee
                row["A_meme_plan_que_B"] = sA.arcs == sB.arcs and lm.attentes_de(sA) == lm.attentes_de(sB)
            rows.append(row)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------- mise à jour dynamique (isolée)
DYN, DYN_C, DYN_LEG = "NET-DYN", "K-DYN-FERMETURE", "d1"


def appliquer_modification(drv, mois=tuple(range(1, 13)), motif: str = "expérience de mise à jour dynamique") -> dict:
    """Ajoute une fermeture sur l'arc d1 du réseau isolé NET-DYN (aucune donnée historique touchée) ; la provenance
    (auteur, date, motif) est portée par le nœud NetConstraint ; la version du réseau est incrémentée."""
    with drv.session() as s:
        r = s.run("MATCH (n:Network {net_id: $id}), (v:NetVehicle {uid: $id + ':VEH'}), (l:NetLeg {uid: $id + ':' + $leg}) "
                  "MERGE (k:NetConstraint {uid: $id + ':' + $c}) "
                  "SET k.net_id = $id, k.c_id = $c, k.type = 'fermeture', k.description = 'fermeture ajoutée par expérience', "
                  "k.source = 'modification : ' + $motif, k.modifie_le = toString(datetime()) "
                  "MERGE (k)-[:IN_NETWORK]->(n) MERGE (k)-[:APPLIES_TO]->(v) "
                  "MERGE (l)-[s:SUBJECT_TO]->(k) SET s.mois = $mois "
                  "SET n.version = coalesce(n.version, 1) + 1 RETURN n.version AS version, k.source AS source",
                  id=DYN, leg=DYN_LEG, c=DYN_C, mois=list(mois), motif=motif).single()
    return dict(version=r["version"], provenance=r["source"])


def restaurer(drv) -> dict:
    with drv.session() as s:
        r = s.run("MATCH (n:Network {net_id: $id}) OPTIONAL MATCH (k:NetConstraint {uid: $id + ':' + $c}) "
                  "DETACH DELETE k SET n.version = coalesce(n.version, 1) + 1 RETURN n.version AS version",
                  id=DYN, c=DYN_C).single()
    return dict(version=r["version"])


def experience_dynamique(drv, mois_depart: int = 1) -> dict:
    """Avant / après modification / après restauration : chaque étape est vérifiée et journalisée."""
    log = []

    def etat(lbl):
        net, b, d, mes = charger(DYN, "C", drv)
        sc = nw.scenario_defaut(d, mois=mois_depart)
        s = resoudre(net, b, sc)
        with drv.session() as ss:
            cons = [r.data() for r in ss.run("MATCH (l:NetLeg {net_id: $id})-[s:SUBJECT_TO]->(k:NetConstraint) "
                                             "WHERE k.type = 'fermeture' RETURN l.leg_id AS arc, k.c_id AS c, s.mois AS mois, "
                                             "k.source AS source", id=DYN)]
        log.append(dict(etape=lbl, version=mes.get("version"), fermetures=cons,
                        fermeture_dans_le_modele=[a.leg_id for a in net.arcs if a.fermeture],
                        arrivee=s.arrivee, deficit=s.deficit, arcs=s.arcs, faisable=s.faisable))
        return log[-1]
    e0 = etat("avant")
    m = appliquer_modification(drv)
    e1 = etat("après modification")
    r = restaurer(drv)
    e2 = etat("après restauration")
    checks = {
        "1_modification_enregistree": bool(e1["fermetures"]) and e1["fermetures"][0]["arc"] == DYN_LEG,
        "2_cypher_recupere": e1["version"] == m["version"],
        "3_modele_recoit": DYN_LEG in e1["fermeture_dans_le_modele"],
        "4_solveur_applique": DYN_LEG not in e1["arcs"],
        "5_resultat_recalcule": (e1["arrivee"], e1["arcs"]) != (e0["arrivee"], e0["arcs"]),
        "7_provenance": bool(e1["fermetures"]) and e1["fermetures"][0]["source"].startswith("modification"),
        "restauration": (e2["arrivee"], e2["arcs"]) == (e0["arrivee"], e0["arcs"]) and not e2["fermetures"],
    }
    return dict(journal=log, modification=m, restauration=r, controles=checks, tout_ok=all(checks.values()))


def solution_dict(s: lm.Solution) -> dict:
    return dict(asdict(s), arcs=s.arcs, attente=s.attente)
