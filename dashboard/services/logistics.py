"""Aide à la décision sur réseaux EXPÉRIMENTAUX abstraits : Neo4j → Cypher → adaptateur → solveurs.

Les données sont relues à chaque affichage (une modification dans Neo4j est visible immédiatement) ; seuls les
calculs sont mis en cache, indexés par le CONTENU des données extraites. Sans Neo4j, la page le dit ; le mode
« fichiers » est signalé explicitement comme mode hors connexion, qui ne démontre pas le couplage.
"""
from __future__ import annotations

import json
import math
import time
from dataclasses import asdict, replace

import numpy as np
import streamlit as st

from src.logistics import model as lm
from src.logistics import networks as nw
from src.logistics import resolution, statuts

from . import graph


class SolverUnavailable(RuntimeError):
    pass


def _driver():
    g = graph.client()
    if g is None:
        raise SolverUnavailable(st.session_state.get("_neo4j_error") or "Neo4j injoignable")
    return g.driver


def liste_reseaux(mode: str) -> list[dict]:
    if mode == "neo4j":
        with _driver().session() as s:
            return [r.data() for r in s.run(nw.Q["liste"])]
    return [dict(net_id=m["net_id"], nom=nw.lire_fichier(m["net_id"])["nom"], topologie="", role=m["role"], version=None)
            for m in nw.manifeste()]


def charger(net_id: str, mode: str) -> tuple[dict, dict]:
    """Extraction réelle (Cypher ou fichier) ; renvoie (données, mesures avec les étapes exécutées)."""
    t0 = time.perf_counter()
    if mode == "neo4j":
        d, mes = nw.lire_neo4j(_driver(), net_id)
        mes["source"] = "Neo4j (5 requêtes Cypher)"
    else:
        d, mes = nw.lire_fichier(net_id), dict(source="fichier JSON (mode hors connexion)")
    mes["secondes_extraction"] = round(time.perf_counter() - t0, 4)
    return d, mes


def _modele(djson: str, complet: bool):
    return nw.vers_modele(json.loads(djson), complet=complet)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=256)
def resoudre(djson: str, params: tuple, methode: str, complet: bool) -> dict:
    """Résolution d'un scénario. Étiquetage : méthode exacte, conclut toujours. PLNE : statut détaillé (limite de temps
    interactive) ; si elle ne conclut pas, la solution exacte de l'étiquetage est rendue dans `secours`."""
    d = json.loads(djson)
    net, b = _modele(djson, complet)
    sc = nw.scenario_defaut(d, **dict(params))
    t0 = time.perf_counter()
    if methode == "PLNE (SCIP)":
        s, code = resolution.plne(net, sc, b)
    else:
        s, code = resolution.etiquetage(net, sc, b)
    sec = time.perf_counter() - t0
    out = dict(asdict(s), arcs=s.arcs, attente=s.attente, secondes=sec, code=code, libelle=statuts.libelle(code))
    if methode == "PLNE (SCIP)" and code not in (statuts.OPTIMAL, statuts.INFAISABLE):
        e, ce = resolution.etiquetage(net, sc, b)
        out["secours"] = dict(methode="étiquetage", code=ce, faisable=e.faisable, arrivee=e.arrivee, deficit=e.deficit,
                              arcs=e.arcs)
    if s.faisable:
        legs = {a.leg_id: a for a in net.arcs}
        r = lm.simuler(net, sc, b, [legs[x] for x in s.arcs], lm.attentes_de(s), vivres_dur=False, fermetures_dures=False)
        out.update(R_hommes=r["R_hommes"], R_chevaux=r["R_chevaux"], jours_neige=r["jours_neige"],
                   jours_chaleur=r["jours_chaleur"])
        if not complet:                          # plan décidé avec des informations incomplètes : rejoué en vrai
            vrai, bv = _modele(djson, True)
            from src.logistics.coupling import rejouer
            out["rejeu"] = rejouer(s, vrai, bv, sc)
    elif statuts.infaisabilite_prouvee(code):   # causes seulement si l'infaisabilité est DÉMONTRÉE (jamais sur limite)
        out["diagnostic"] = lm.diagnostic(net, sc, b)
    return out


@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def front(djson: str, params: tuple) -> list:
    d = json.loads(djson)
    net, b = _modele(djson, True)
    sc = nw.scenario_defaut(d, **dict(params))
    return [(s.arrivee, s.deficit, s.arcs) for s in lm.front_rcspp(net, sc, b, lm.etiquetage)]


def admissibilite(r: dict, horizon: int) -> tuple[bool, str]:
    """Un itinéraire évalué sans attente est ADMISSIBLE s'il n'emprunte aucun arc fermé, ne manque jamais de vivres
    (contrainte dure du modèle) et arrive dans l'horizon. Les jours sans eau sont un critère, pas une contrainte (ε
    n'est pas imposé ici). Correctif D-07 : seuls les itinéraires admissibles entrent dans la dominance de Pareto."""
    motifs = []
    if r["fermetures"]:
        motifs.append(f"{r['fermetures']} arc(s) fermé(s) emprunté(s)")
    if r["jours_sans_vivres"]:
        motifs.append(f"{r['jours_sans_vivres']} jour(s) sans vivres")
    if r["duree"] > horizon:
        motifs.append(f"durée {r['duree']} j > horizon {horizon} j")
    return (not motifs), " ; ".join(motifs)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def compromis(djson: str, params: tuple) -> list:
    """Itinéraires élémentaires évalués sans attente sur 5 critères. Efficacité (Pareto) et support (somme pondérée)
    calculés UNIQUEMENT parmi les itinéraires admissibles ; un itinéraire inadmissible n'est jamais « efficace »."""
    d = json.loads(djson)
    net, b = _modele(djson, True)
    sc = nw.scenario_defaut(d, **dict(params, attente=False))
    rows = []
    for ch in net.chemins()[:400]:
        r = lm.simuler(net, sc, b, ch, vivres_dur=False, fermetures_dures=False)
        row = dict(itineraire=" → ".join([net.origine] + [a.vers for a in ch]), duree=r["duree"],
                   deficit_eau=r["deficit_eau"], R_hommes=r["R_hommes"], R_chevaux=r["R_chevaux"], D=r["D"],
                   fermetures=len(r["violations"]), jours_sans_vivres=r["deficit_vivres"])
        row["admissible"], row["motif"] = admissibilite(row, sc.horizon)
        rows.append(row)
    if not rows:
        return rows
    F = np.array([[x[c] for c in lm.CRITERES] for x in rows], float)
    ok = np.array([x["admissible"] for x in rows])
    eff = np.zeros(len(rows), bool)
    if ok.any():
        idx = np.flatnonzero(ok)
        e = lm.efficaces(F[idx])
        s = lm.supportees(F[idx], e)
        eff[idx] = e
        for j, i in enumerate(idx):
            rows[i]["supportee"] = bool(s[j])
    for i, x in enumerate(rows):
        x["efficace"] = bool(eff[i])
        x.setdefault("supportee", False)
        x["classe"] = ("efficace" if x["efficace"] else "dominé") if x["admissible"] else "inadmissible"
    return rows


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def ravitaillement(djson: str, params: tuple) -> dict:
    """Applicabilité des modèles de dépôts (M2 : PL et dual ; M3 : grand M) au scénario (correctif D-06).

    Ces modèles supposent un itinéraire FIXÉ que seule l'autonomie en vivres rend infaisable. Pour chaque itinéraire
    élémentaire, on relit la cause de l'infaisabilité ; le PL n'est résolu que sur un itinéraire où il s'applique,
    sinon « non applicable » avec la raison (jamais un coût nul par défaut)."""
    d = json.loads(djson)
    net, b = _modele(djson, True)
    sc = nw.scenario_defaut(d, **dict(params))
    lignes, cible = [], None
    for ch, x in zip(net.chemins(), lm.diagnostic(net, sc, b)):
        c = x["causes"]
        if any(k.startswith("arc(s) fermé(s)") for k in c):
            dec = "non applicable : itinéraire bloqué par une fermeture (un ravitaillement n'y change rien)"
        elif any(k.startswith("arc(s) plus long(s)") for k in c):
            dec = "non applicable : un arc dure plus longtemps que la capacité de transport (aucun dépôt ne peut le couvrir)"
        elif any(k.startswith("durée") or "sans eau > budget" in k for k in c):
            dec = "non applicable : l'itinéraire dépasse l'horizon ou le budget de jours sans eau"
        elif x["jours_sans_vivres"] > 0:
            dec = "applicable : seule l'autonomie en vivres manque"
            cible = cible or tuple(a.leg_id for a in ch)
        else:
            dec = "non applicable : les vivres ne manquent pas sur cet itinéraire"
        lignes.append(dict(itineraire=x["itineraire"], causes=" ; ".join(c), decision=dec))
    return dict(lignes=lignes, arcs=cible, resultat=depots(djson, cible, params) if cible else None)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def saisonnalite(djson: str, params: tuple) -> list:
    d = json.loads(djson)
    net, b = _modele(djson, True)
    out = []
    for mois in range(1, 13):
        sc = nw.scenario_defaut(d, **dict(params, mois=mois))
        s = lm.etiquetage(net, sc, b)
        cause = ""
        if not s.faisable:      # pourquoi aucun itinéraire : l'itinéraire le moins bloqué et ses causes (sans attente)
            diag = lm.diagnostic(net, sc, b)
            x = min(diag, key=lambda r: (len(r["causes"]), r["duree"])) if diag else None
            cause = (f"{x['itineraire']} bloqué : {' ; '.join(x['causes'])}" + (
                f" (et {len(diag) - 1} autre(s) itinéraire(s) bloqué(s))" if len(diag) > 1 else "")
                     if x else "aucun itinéraire ne relie le départ à l'arrivée")
        out.append(dict(mois=mois, faisable=s.faisable, arrivee=s.arrivee, deficit=s.deficit, attente=s.attente,
                        arcs=" ; ".join(s.arcs), cause=cause))
    return out


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def depots(djson: str, arcs: tuple, params: tuple = ()) -> dict:
    net, b = _modele(djson, True)
    legs = {a.leg_id: a for a in net.arcs}
    ch = [legs[x] for x in arcs]
    sc = nw.scenario_defaut(json.loads(djson), **dict(params))
    pl = lm.depots_pl(net, sc, b, ch)
    fr = lm.depots_front(net, sc, b, ch) if pl["faisable"] else []
    return dict(pl=pl, front=fr)


def enregistrer(net_id: str, uid: str, sol: dict, params: dict) -> None:
    nw.enregistrer_route(_driver(), net_id, uid, sol, params)


def modifier_dynamique(appliquer: bool) -> dict:
    from src.logistics import coupling as cp
    return cp.appliquer_modification(_driver()) if appliquer else cp.restaurer(_driver())
