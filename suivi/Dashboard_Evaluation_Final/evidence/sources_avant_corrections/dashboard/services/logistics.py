"""Aide à la décision sur réseaux EXPÉRIMENTAUX abstraits : Neo4j → Cypher → adaptateur → solveurs.

Les données sont relues à chaque affichage (une modification dans Neo4j est visible immédiatement) ; seuls les
calculs sont mis en cache, indexés par le CONTENU des données extraites. Sans Neo4j, la page le dit ; le mode
« fichiers » est proposé explicitement comme mode hors connexion, qui ne démontre pas le couplage.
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
    d = json.loads(djson)
    net, b = _modele(djson, complet)
    sc = nw.scenario_defaut(d, **dict(params))
    t0 = time.perf_counter()
    s = (lm.plne if methode == "PLNE (SCIP)" else lm.etiquetage)(net, sc, b)
    sec = time.perf_counter() - t0
    out = dict(asdict(s), arcs=s.arcs, attente=s.attente, secondes=sec)
    if s.faisable:
        legs = {a.leg_id: a for a in net.arcs}
        r = lm.simuler(net, sc, b, [legs[x] for x in s.arcs], lm.attentes_de(s), vivres_dur=False, fermetures_dures=False)
        out.update(R_hommes=r["R_hommes"], R_chevaux=r["R_chevaux"], jours_neige=r["jours_neige"],
                   jours_chaleur=r["jours_chaleur"])
        if not complet:                          # plan décidé avec des informations incomplètes : rejoué en vrai
            vrai, bv = _modele(djson, True)
            from src.logistics.coupling import rejouer
            out["rejeu"] = rejouer(s, vrai, bv, sc)
    else:
        out["diagnostic"] = lm.diagnostic(net, sc, b)
    return out


@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def front(djson: str, params: tuple) -> list:
    d = json.loads(djson)
    net, b = _modele(djson, True)
    sc = nw.scenario_defaut(d, **dict(params))
    return [(s.arrivee, s.deficit, s.arcs) for s in lm.front_rcspp(net, sc, b, lm.etiquetage)]


@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def compromis(djson: str, params: tuple) -> list:
    """Itinéraires élémentaires évalués sans attente sur 5 critères ; efficaces et supportés (scénario choisi)."""
    d = json.loads(djson)
    net, b = _modele(djson, True)
    sc = nw.scenario_defaut(d, **dict(params, attente=False))
    rows = []
    for ch in net.chemins()[:400]:
        r = lm.simuler(net, sc, b, ch, vivres_dur=False, fermetures_dures=False)
        rows.append(dict(itineraire=" → ".join([net.origine] + [a.vers for a in ch]), duree=r["duree"],
                         deficit_eau=r["deficit_eau"], R_hommes=r["R_hommes"], R_chevaux=r["R_chevaux"], D=r["D"],
                         fermetures=len(r["violations"]), jours_sans_vivres=r["deficit_vivres"]))
    if not rows:
        return rows
    F = np.array([[x[c] for c in lm.CRITERES] for x in rows], float)
    ok = np.array([x["fermetures"] == 0 for x in rows])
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
    return rows


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def saisonnalite(djson: str, params: tuple) -> list:
    d = json.loads(djson)
    net, b = _modele(djson, True)
    out = []
    for mois in range(1, 13):
        s = lm.etiquetage(net, nw.scenario_defaut(d, **dict(params, mois=mois)), b)
        out.append(dict(mois=mois, faisable=s.faisable, arrivee=s.arrivee, deficit=s.deficit, attente=s.attente,
                        arcs=" ; ".join(s.arcs)))
    return out


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def depots(djson: str, arcs: tuple) -> dict:
    net, b = _modele(djson, True)
    legs = {a.leg_id: a for a in net.arcs}
    ch = [legs[x] for x in arcs]
    sc = lm.Scenario(f=1.0)
    pl = lm.depots_pl(net, sc, b, ch)
    fr = lm.depots_front(net, sc, b, ch) if pl["faisable"] else []
    return dict(pl=pl, front=fr)


def enregistrer(net_id: str, uid: str, sol: dict, params: dict) -> None:
    nw.enregistrer_route(_driver(), net_id, uid, sol, params)


def modifier_dynamique(appliquer: bool) -> dict:
    from src.logistics import coupling as cp
    return cp.appliquer_modification(_driver()) if appliquer else cp.restaurer(_driver())
