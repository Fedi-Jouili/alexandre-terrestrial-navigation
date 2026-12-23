"""Du réseau géographique aux modèles de recherche opérationnelle existants (M1 : étiquetage, PLNE, ε-contrainte).

Paramètres de déplacement (hypothèses déclarées, aucune calibration sur les données de validation) :
- κ (« kappa ») : vitesse d'une caravane chargée rapportée à la marche à pied de Tobler, intervalle [0,6 ; 0,9] ;
- H : heures de marche par jour, intervalle [6 ; 8] ;
- φ par classe de liaison : 1 sur une route documentée ; φ_h ∈ [0,6 ; 1] hors route documentée (piste supposée,
  corridor modélisé) ;
- W : autonomie en eau (jours), [2 ; 5] ; F : autonomie en vivres (jours), [10 ; 20].
Graphe d'étapes : un arc relie deux lieux attestés distants de 0,75 à 3 jours de marche, ou deux lieux adjacents (aucun
autre lieu sur le chemin, garantit la connexité) ; sa durée en jours entiers est
l'arrondi de heures / H (au moins 1 jour) : c'est le pas de temps des modèles M1 (une halte par soir). L'écart dû à
l'arrondi est mesuré par Dijkstra en temps continu sur le graphe fin.
Saisons (climat moderne, grille NASA POWER) : neige si la chute de neige moyenne du mois atteint 1 mm/jour (vitesse
× s) ; col fermé si, en plus, l'altitude maximale de l'arc atteint ALT_COL (hypothèse H-COL, [1 800 ; 2 600] m).
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra

from src.logistics import model as lm

ROOT = Path(__file__).resolve().parents[2]
GRILLE = ROOT / "Data" / "raw" / "logistics" / "climate" / "grille"
CLASSES = ("documentée", "connexion Pleiades", "raccordement", "hypothétique")
STATUTS = ("attestée à l'époque", "attestée non datée", "attestée à une autre époque", "hypothétique")
ADMIS = {"N1": STATUTS[:3], "N2": STATUTS[:2], "N3": STATUTS[:1]}


@dataclass(frozen=True)
class Parametres:
    kappa: float = 0.75
    h_jour: float = 7.0
    phi_hors_route: float = 0.8
    autonomie_eau: int = 3
    autonomie_vivres: int = 15
    alt_col: float = 2200.0
    jmin: float = 0.75
    jmax: float = 3.0
    jadj: float = 20.0                     # durée maximale d'un arc vers un lieu adjacent (jours)
    classes: tuple = CLASSES               # classes de liaison autorisées (réseau documenté seul : une partie)
    reseau: str = "N1"                     # variante d'admission des routes (protocole confirmatoire)
    seuil_neige: float = 1.0               # mm/jour : mois enneigé si la chute de neige moyenne l'atteint

    def phi(self, classe: str) -> float:
        return 1.0 if classe == "documentée" else self.phi_hors_route

    def phi_lien(self, l: dict) -> float:
        """Facteur de vitesse d'une liaison. Sans statut (réseau du pilote) : selon la classe. Avec statut : vitesse de
        route (1) seulement sur une route numérisée dont le statut est admis par la variante de réseau, sinon φ_h :
        N1 admet les routes attestées à l'époque, non datées et d'une autre époque ; N2 les deux premières ; N3 la
        première seulement. Une route non admise reste franchissable, comme une piste (φ_h)."""
        st = l.get("statut_liaison")
        if st is None:
            return self.phi(l["classe"])
        return 1.0 if (l["classe"] == "documentée" and st in ADMIS[self.reseau]) else self.phi_hors_route


class ReseauGeo(lm.Reseau):
    """Reseau du modèle M1 avec un index des arcs sortants (même résultat, accès en temps constant)."""

    def sortants(self, n: str) -> list:
        if not hasattr(self, "_sortants"):
            idx = {}
            for a in self.arcs:
                idx.setdefault(a.de, []).append(a)
            self._sortants = idx
        return self._sortants.get(n, [])


# ------------------------------------------------------------------------------------------------ climat
def climat_grille() -> list:
    """Points de la grille NASA POWER : neige (mm/j) et température moyenne (°C) mensuelles."""
    out = []
    for p in sorted(GRILLE.glob("power_clim_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        lon, lat = d["geometry"]["coordinates"][:2]
        par = d["properties"]["parameter"]
        mois = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
        sn = [float(par["PRECSNOLAND"][m]) for m in mois]
        if not all(0 <= x < 1e4 for x in sn):
            continue  # cellule sans normale terrestre, jamais assimilée à une absence de neige
        out.append(dict(zone_id=f"G{lat:+05.1f}{lon:+06.1f}", lon=float(lon), lat=float(lat),
                        neige=sn,
                        t2m=[float(par["T2M"][m]) for m in mois], pluie=[float(par["PRECTOTCORR"][m]) for m in mois]))
    return out


def zone_proche(zones: list, lon: float, lat: float) -> dict:
    return min(zones, key=lambda z: (z["lon"] - lon) ** 2 * math.cos(math.radians(lat)) ** 2 + (z["lat"] - lat) ** 2)


# ------------------------------------------------------------------------------------------------ graphe fin
def duree_lien(l: dict, p: Parametres) -> float:
    return l["h_pied"] / p.kappa / p.phi_lien(l) + l.get("gue_h", 0.0)


def graphe_fin(res: dict, p: Parametres, poids: str = "temps") -> dict:
    """Matrice des durées en heures de caravane (liaison la plus rapide entre deux nœuds) et index des liaisons."""
    ids = [n["node_id"] for n in res["noeuds"]]
    pos = {k: i for i, k in enumerate(ids)}
    best = {}
    for k, l in enumerate(res["liens"]):
        if l["classe"] not in p.classes:
            continue
        h = l["km"] if poids == "distance" else duree_lien(l, p)
        key = (pos[l["de"]], pos[l["vers"]])
        if key not in best or h < best[key][0]:
            best[key] = (h, k)
    r = np.array([k[0] for k in best]), np.array([k[1] for k in best])
    H = sparse.csr_matrix((np.array([v[0] for v in best.values()]), r), shape=(len(ids), len(ids)))
    L = {k: v[1] for k, v in best.items()}
    return dict(H=H, ids=ids, pos=pos, lien=L)


def _chemin(pred: np.ndarray, s: int, t: int) -> list:
    out = [t]
    while out[-1] != s:
        out.append(int(pred[out[-1]]))
    return out[::-1]


def resume_chemin(res: dict, gf: dict, noeuds: list, p: Parametres) -> dict:
    """Agrégats d'un chemin du graphe fin : heures, km, altitude, dénivelé, km par classe, géométrie."""
    ls = [res["liens"][gf["lien"][(a, b)]] for a, b in zip(noeuds, noeuds[1:])]
    km_cl = {c: 0.0 for c in CLASSES}
    km_st = {s: 0.0 for s in STATUTS}
    for l in ls:
        km_cl[l["classe"]] += l["km"]
        if l.get("statut_liaison") in km_st:
            km_st[l["statut_liaison"]] += l["km"]
    coords = []
    for l in ls:
        coords += l["coords"] if not coords else l["coords"][1:]
    return dict(heures=sum(duree_lien(l, p) for l in ls), km=sum(l["km"] for l in ls),
                alt_max=max((l["alt_max"] for l in ls), default=0.0), montee_m=sum(l["montee_m"] for l in ls),
                km_par_classe=km_cl, km_par_statut=km_st, coords=coords, sources=sorted({l["source"] for l in ls}),
                liens=[gf["lien"][(a, b)] for a, b in zip(noeuds, noeuds[1:])])


def dijkstra_continu(res: dict, p: Parametres, origine: str, destination: str, poids: str = "temps") -> dict:
    """Plus court chemin en temps continu sur le graphe fin (Dijkstra), sans ressource ni saison.
    poids = « temps » (heures de caravane) ou « distance » (km), pour vérifier que les critères diffèrent."""
    gf = graphe_fin(res, p, poids)
    M = gf["H"]
    s, t = gf["pos"][origine], gf["pos"][destination]
    d, pred = dijkstra(M, indices=s, return_predecessors=True)
    if not np.isfinite(d[t]):
        return dict(faisable=False)
    ch = _chemin(pred, s, t)
    out = resume_chemin(res, gf, ch, p)
    out.update(faisable=True, jours_continus=out["heures"] / p.h_jour, noeuds=[gf["ids"][i] for i in ch])
    return out


# ------------------------------------------------------------------------------------------------ graphe d'étapes
def etapes(res: dict, p: Parametres, zones: list | None = None, elaguer_arcs: bool = True) -> dict:
    """Graphe d'étapes entre lieux attestés (format des réseaux du projet) : arcs de 0,75 à 3 jours, durée arrondie,
    saisons d'après la grille climatique ; arcs dominés retirés (voir elaguer)."""
    zones = zones or climat_grille()
    gf = graphe_fin(res, p)
    lieux = [n for n in res["noeuds"] if n["type"] in ("lieu", "point d'eau probable")]   # nœuds d'étape
    idx = [gf["pos"][n["node_id"]] for n in lieux if n["node_id"] in gf["pos"]]
    lieux = [n for n in lieux if n["node_id"] in gf["pos"]]
    n = len(gf["ids"])
    est_lieu = np.zeros(n, bool)
    est_lieu[idx] = True
    chemins = {}
    # (a) arcs « sautant » d'autres lieux, de jmin à jmax jours
    for k0 in range(0, len(idx), 100):
        src = idx[k0:k0 + 100]
        D, P = dijkstra(gf["H"], indices=src, limit=p.jmax * p.h_jour, return_predecessors=True)
        for a, s in enumerate(src):
            for t in np.flatnonzero(est_lieu & (D[a] >= p.jmin * p.h_jour) & np.isfinite(D[a])):
                chemins[(s, int(t))] = _chemin(P[a], s, int(t))
    # (b) arcs vers les lieux ADJACENTS (atteints sans traverser un autre lieu), de toute durée ≤ jadj jours :
    # graphe éclaté où chaque lieu reçoit ses arcs entrants sur une copie sans arc sortant
    copie = {v: n + k for k, v in enumerate(idx)}
    Hc = gf["H"].tocoo()
    cols = np.array([copie.get(int(c), int(c)) for c in Hc.col])
    G2 = sparse.csr_matrix((Hc.data, (Hc.row, cols)), shape=(n + len(idx), n + len(idx)))
    retour = {n + k: v for k, v in enumerate(idx)}
    for k0 in range(0, len(idx), 100):
        src = idx[k0:k0 + 100]
        D, P = dijkstra(G2, indices=src, limit=p.jadj * p.h_jour, return_predecessors=True)
        for a, s in enumerate(src):
            for tc in np.flatnonzero(np.isfinite(D[a][n:])) + n:
                t = retour[int(tc)]
                if t == s or (s, t) in chemins:
                    continue
                ch = [tc]
                while ch[-1] != s:
                    ch.append(int(P[a][ch[-1]]))
                chemins[(s, t)] = [retour.get(c, c) for c in ch[::-1]]
    arcs = []
    zlon = np.array([z_["lon"] for z_ in zones])
    zlat = np.array([z_["lat"] for z_ in zones])
    zsum = np.array([sum(z_["neige"]) for z_ in zones])
    for (s, t), ch in chemins.items():
        r = resume_chemin(res, gf, ch, p)
        pts = np.array(r["coords"][:: max(1, len(r["coords"]) // 20)] + [r["coords"][-1]], dtype=float)
        # maille la plus enneigée parmi les mailles les plus proches des points échantillonnés : même métrique et même
        # départage des égalités que zone_proche (premier minimum) et max (premier maximum), en vectoriel
        d2 = ((zlon[None, :] - pts[:, :1]) ** 2 * np.cos(np.radians(pts[:, 1:2])) ** 2
              + (zlat[None, :] - pts[:, 1:2]) ** 2)
        proche = np.argmin(d2, axis=1)
        z = zones[int(proche[int(np.argmax(zsum[proche]))])]
        arcs.append(dict(de=gf["ids"][s], vers=gf["ids"][int(t)], jours=max(1, int(round(r["heures"] / p.h_jour))),
                         heures=round(r["heures"], 2), km=round(r["km"], 1), alt_max=round(r["alt_max"]),
                         montee_m=round(r["montee_m"]), km_par_classe={k: round(v, 1) for k, v in r["km_par_classe"].items()},
                         km_par_statut={k: round(v, 3) for k, v in r["km_par_statut"].items()},
                         zone_id=z["zone_id"], coords=r["coords"], sources=r["sources"], liens=r["liens"]))
    if elaguer_arcs:                          # exact pour M1 ; PAS pour l'exposition climatique (protocole : désactivé)
        arcs = elaguer(arcs, zones)
    for i, x in enumerate(arcs):
        x["leg_id"] = f"g{i:05d}"
    return dict(noeuds=lieux, arcs=arcs, zones=zones)


def elaguer(arcs: list, zones: list) -> list:
    """Retire un arc u→w quand un lieu v donne u→v→w en au plus autant de jours, par deux arcs JAMAIS enneigés (donc
    jamais ralentis ni fermés, quel que soit le mois) : passer par v ne fait alors perdre ni temps ni ressource (eau,
    vivres, déficit : voir les tests) et peut en faire gagner. Exact pour M1, pour tout mois et toute valeur de ALT_COL."""
    zon = {z["zone_id"]: z for z in zones}
    sans_neige = {id(a): max(zon[a["zone_id"]]["neige"]) < lm.SEUIL_NEIGE for a in arcs}
    out_ = {}
    for a in arcs:
        out_.setdefault(a["de"], {})[a["vers"]] = a
    garde = []
    for a in arcs:
        u, w = a["de"], a["vers"]
        domine = False
        for v, a1 in out_.get(u, {}).items():
            a2 = out_.get(v, {}).get(w)
            if (v != w and a2 and a1["jours"] + a2["jours"] <= a["jours"] and sans_neige[id(a1)] and sans_neige[id(a2)]):
                domine = True
                break
        if not domine:
            garde.append(a)
    return garde


def vers_modele(et: dict, p: Parametres, origine: str, destination: str, cas: str = "GEO") -> tuple:
    """Graphe d'étapes → (ReseauGeo, Besoins) du modèle M1 ; la durée d'un arc est son nombre de jours d'étape."""
    zon = {z["zone_id"]: z for z in et["zones"]}
    arcs = []
    for a in et["arcs"]:
        z = zon[a["zone_id"]]
        nz = [x / p.seuil_neige for x in z["neige"]]          # seuil variable : neige rapportée au seuil (≥ 1 = enneigé)
        neige_mois = [m + 1 for m in range(12) if nz[m] >= lm.SEUIL_NEIGE]
        ferm = tuple(m for m in neige_mois if a["alt_max"] >= p.alt_col)
        arcs.append(lm.Arc(a["leg_id"], a["de"], a["vers"], "étape", "étape géographique (scénario civil)",
                           float(a["jours"]), float(a["alt_max"]), (tuple(z["t2m"]),), (tuple(nz),),
                           fermeture=ferm))
    noeuds = {n["node_id"]: n for n in et["noeuds"]}
    tn = {k: tuple(zone_proche(et["zones"], n["lon"], n["lat"])["t2m"]) for k, n in noeuds.items()}
    net = ReseauGeo(cas, arcs, {k: n["eau"] for k, n in noeuds.items()}, {k: n["vivres"] for k, n in noeuds.items()},
                    {}, origine, destination, tn)
    b = lm.Besoins(vitesse=1.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
                   cheval_eau=(26.0, 39.0), autonomie_eau=p.autonomie_eau,
                   autonomie_vivres={"bagages": p.autonomie_vivres, "legere": max(1, p.autonomie_vivres // 3)})
    return net, b


def scenario(mois: int, horizon: int = 150, inconnu: str = "absent", s: float = 0.5, **kw) -> lm.Scenario:
    """Scénario M1 : f = 1 (la durée d'étape intègre déjà le relief), m = 1 (Tobler intègre la pente)."""
    return lm.Scenario(mois=mois, f=1.0, m=1.0, s=s, inconnu=inconnu, horizon=horizon, **kw)


def km_hypothetiques(et: dict, sol) -> dict:
    """Composition d'une solution M1 : km par classe de liaison, km totaux, part non documentée."""
    a = {x["leg_id"]: x for x in et["arcs"]}
    km = {c: 0.0 for c in CLASSES}
    for leg in sol.arcs:
        for c, v in a[leg]["km_par_classe"].items():
            km[c] += v
    tot = sum(km.values())
    return dict(km=round(tot, 1), km_par_classe={k: round(v, 1) for k, v in km.items()},
                part_non_documentee=round(1 - km["documentée"] / tot, 3) if tot else None)
