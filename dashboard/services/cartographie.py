"""Services de la page 18 : données historiques (Neo4j, ou instantané déclaré), couches préparées, trajectoires."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.logistics import networks as nw, resolution  # noqa: E402
from src.maps import carto  # noqa: E402

from . import graph  # noqa: E402


def historique() -> tuple[dict, str]:
    """Renvoie (données, mode) : mode = « neo4j » (5 requêtes exécutées maintenant) ou « instantané »."""
    g = graph.client()
    if g is not None:
        try:
            return _historique_neo4j(), "neo4j"
        except Exception as err:  # noqa: BLE001 — base arrêtée pendant la session
            st.session_state["_carto_err"] = f"{type(err).__name__}: {err}"
    return carto.lire_instantane(), "instantané"


@st.cache_data(ttl=300, show_spinner=False)
def _historique_neo4j() -> dict:
    return carto.lire_historique(graph.client().driver)


@st.cache_data(show_spinner=False)
def couches() -> dict:
    out = {k: carto.couche(k) for k in ("mer", "land", "lakes", "rivers", "awmc_eau", "empires")}
    reg = pd.read_csv(carto.CARTO / "regions_lieux.csv")
    out["regions"] = dict(zip(reg.place_id, reg.region))
    out["regions_table"] = reg.to_dict("records")
    hy = pd.read_csv(ROOT / "Data/processed/case_hydrography_nodes.csv")
    cn = pd.read_csv(ROOT / "Data/processed/case_nodes.csv")[["node_id", "place_id"]].dropna()
    hy = hy.merge(cn, on="node_id", how="left")
    fmt = (lambda n, d: "—" if pd.isna(d) else f"{n} à {d:.0f} km")
    out["hydro_lieux"] = {r.place_id: dict(riviere=fmt(r.riviere_la_plus_proche, r.distance_riviere_km),
                                           awmc=("—" if pd.isna(r.distance_eau_awmc_km) else f"{r.distance_eau_awmc_km:.0f} km"))
                          for r in hy.itertuples() if isinstance(r.place_id, str)}
    e5 = pd.read_csv(ROOT / "Data/processed/climate_era5_crosscheck.csv")
    out["era5"] = e5.groupby("point_id").ecart_tmax_c.mean().round(2).to_dict()
    return out


@st.cache_data(ttl=60, show_spinner=False)
def reseaux_charges(mode: str) -> list[dict]:
    """Les réseaux expérimentaux tels que lus maintenant (Neo4j, ou fichiers JSON hors connexion) ; cache d'une minute
    pour ne pas relire le graphe à chaque interaction."""
    from dashboard.services import logistics as S
    out = []
    for r in S.liste_reseaux(mode):
        d, mes = S.charger(r["net_id"], mode)
        out.append(dict(d=d, source=mes.get("source"), version=mes.get("version")))
    return out


def vue_ensemble(mode: str) -> list[dict]:
    """Pour chaque réseau abstrait : scénario de référence, toutes contraintes désactivées (scénario modifié en mémoire)
    et configuration A (contraintes SUBJECT_TO ignorées par le solveur, plan rejoué sous les vraies contraintes).
    Toutes les valeurs sont des sorties des solveurs (carto.trajectoires, étiquetage exact et front par ε-contrainte)."""
    lignes = []
    for x in reseaux_charges(mode):
        d = x["d"]
        dj = json.dumps(d, sort_keys=True, ensure_ascii=False)
        pt = params_tuple(int(d["mois"]))
        cons = tuple(sorted(c["c_id"] for c in d["contraintes"]))
        lignes.append(dict(net_id=d["net_id"], nom=d.get("nom"), n_noeuds=len(d["noeuds"]), n_arcs=len(d["arcs"]),
                           contraintes=cons, mois=int(d["mois"]), source=x["source"], version=x["version"],
                           ref=trajectoires(dj, pt, "etiquetage", True, ()),
                           sans=trajectoires(dj, pt, "etiquetage", True, cons) if cons else None,
                           info_a=trajectoires(dj, pt, "etiquetage", False, ())))
    return lignes


@st.cache_data(ttl=3600, show_spinner=False, max_entries=256)
def trajectoires(djson: str, params: tuple, methode: str, complet: bool, desactivees: tuple = ()) -> dict:
    d = carto.sans_contraintes(json.loads(djson), desactivees)
    return carto.trajectoires(d, dict(params), methode=methode, complet=complet)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def controle_plne(djson: str, params: tuple, complet: bool, desactivees: tuple = (),
                  limite_s: float = resolution.LIMITE_INTERACTIVE_S) -> dict:
    """Contrôle d'un scénario par la PLNE (SCIP), lancé sur demande ; mis en cache par contenu des données et
    paramètres : un même scénario n'est jamais résolu deux fois."""
    d = carto.sans_contraintes(json.loads(djson), desactivees)
    net, b = nw.vers_modele(d, complet=complet)
    return resolution.controle_plne(net, nw.scenario_defaut(d, **dict(params)), b, limite_s)


def params_tuple(mois: int, s: float = 0.5, attente: bool = True, epsilon: float = math.inf) -> tuple:
    return tuple(sorted(dict(mois=int(mois), s=float(s), attente=bool(attente), epsilon=epsilon).items()))
