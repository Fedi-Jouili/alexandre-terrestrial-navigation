"""Construction du réseau géographique de transport terrestre CIVIL (lieux attestés, liaisons classées).

Nœuds :
- lieux Pleiades à localisation précise, de type habitat, ville, station ou point d'eau, attestés à l'époque classique
  ou achéménide (champ timePeriodsKeys) ; statut « attesté » ;
- sommets des routes du Barrington Atlas (AWMC) : points de passage, sans ressource.
Liaisons (classe portée par chaque liaison) :
- « documentée » : route du Barrington Atlas (AWMC, ODbL), tracé connu (Known_or_assumed = 1) ou supposé (0) ; la carte
  superpose plusieurs périodes, souvent romaines : la route n'est PAS datée de l'époque achéménide ;
- « connexion Pleiades » : lien connectsWith entre deux lieux (attesté, période non précisée), tracé MODÉLISÉ ;
- « hypothétique » : corridor de moindre coût vers les k lieux voisins (rien n'atteste ce trajet) ;
- « raccordement » : segment court entre un lieu et la route la plus proche (hypothétique).
Statut historique de chaque liaison (`statut_liaison`, protocole confirmatoire du 2026-12-19), quatre catégories :
« attestée à l'époque » (route dont le code de période Barrington chevauche 334–323 : C ou H) ; « attestée non datée »
(route sans code de période ; connexion Pleiades, période non précisée, tracé modélisé) ; « attestée à une autre
époque » (route seulement romaine ou tardive, ou seulement archaïque) ; « hypothétique » (raccordement, jonction de
numérisation, corridor de moindre coût).
Ressources aux lieux (hypothèses déclarées) :
- H-E1 : une ville (type urban) fournit eau et vivres ;
- H-E2 : un habitat ou une station fournit eau et vivres « peut-être » (statut inconnu : prudent = absent, favorable =
  présent) ;
- H-E3 : un point d'eau attesté (source, puits, oasis) fournit de l'eau, pas de vivres ;
- H-E4 ne s'applique qu'au pilote avec points d'eau activés. Dans le protocole civil confirmatoire,
  un fleuve n'ajoute aucun point de ravitaillement. L'exposition sèche est un indicateur climatique.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from src.geonet import relief as R

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "Data" / "raw"
TYPES_HABITAT = ("settlement", "urban", "station", "spring", "well", "oasis")
POINT_EAU = "point d'eau probable"
HYP_FLEUVE = ("H-E4 : contact avec un grand fleuve permanent (Natural Earth) ; eau probable, potabilité et accès non "
              "garantis : statut inconnu (prudent : absente ; favorable : présente)")
PERIODES = ("classical", "achaemenid")
# Statut historique d'une liaison (protocole confirmatoire, 2026-12-19) : quatre catégories, jamais fusionnées
STATUTS_LIAISON = ("attestée à l'époque", "attestée non datée", "attestée à une autre époque", "hypothétique")


def compatibles_vocabulaire(cles: pd.Series) -> pd.Series:
    """Vrai si l'une des périodes d'attestation chevauche 334–323 av. J.-C. (bornes du vocabulaire Pleiades)."""
    from src.geodata.harmonise import periodes_pleiades
    from src.geodata.zone import ALEXANDRE
    b = periodes_pleiades().dropna(subset=["debut"]).set_index("cle")
    ok = {k for k in b.index if b.loc[k, "debut"] <= ALEXANDRE[1] and b.loc[k, "fin"] >= ALEXANDRE[0]}
    return cles.fillna("").map(lambda v: any(k in ok for k in v.split(",")))


def lieux(emprise: tuple, obligatoires: tuple = (), selection: str = "pilote") -> pd.DataFrame:
    """Lieux Pleiades retenus comme nœuds (voir le module) ; `obligatoires` : identifiants Pleiades toujours inclus.
    selection = « pilote » : périodes classical ou achaemenid* (recherche de sous-chaîne, pilote du 2026-12-18) ;
    « protocole » : une période du vocabulaire Pleiades chevauche 334–323 av. J.-C. (protocole confirmatoire)."""
    o, e, s, n = emprise
    p = pd.read_csv(RAW / "pleiades" / "pleiades-places-latest.csv.gz", low_memory=False,
                    usecols=["id", "title", "reprLat", "reprLong", "featureTypes", "timePeriodsKeys", "locationPrecision"])
    p = p[p.reprLong.between(o, e) & p.reprLat.between(s, n)].copy()
    ft, tp = p.featureTypes.fillna(""), p.timePeriodsKeys.fillna("")
    compat = compatibles_vocabulaire(p.timePeriodsKeys) if selection == "protocole" else tp.str.contains("|".join(PERIODES))
    types_ok = ft.map(lambda v: bool(set(v.split(",")) & set(TYPES_HABITAT))) if selection == "protocole" else ft.str.contains("|".join(TYPES_HABITAT))
    garde = (types_ok & compat
             & (p.locationPrecision == "precise")) | p.id.isin([int(x.split(":")[1]) for x in obligatoires])
    p = p[garde].copy()
    p["place_id"] = "pleiades:" + p.id.astype(str)
    p["achemenide"] = p.timePeriodsKeys.fillna("").str.contains("achaemenid")

    def ressources(t, pid):
        if pid in obligatoires or "urban" in t:
            return "oui", "oui", "H-E1 (ville)" if "urban" in t else "H-E1 (extrémité du scénario)"
        if any(k in t for k in ("spring", "well", "oasis")):
            return "oui", "non", "H-E3 (point d'eau attesté)"
        return "inconnu", "inconnu", "H-E2 (habitat ou station)"
    r = [ressources(str(t), pid) for t, pid in zip(p.featureTypes, p.place_id)]
    p["eau"], p["vivres"], p["hyp_ressources"] = [x[0] for x in r], [x[1] for x in r], [x[2] for x in r]
    return p.rename(columns={"title": "nom", "reprLong": "lon", "reprLat": "lat", "featureTypes": "types",
                             "timePeriodsKeys": "periodes"})[
        ["place_id", "nom", "lon", "lat", "types", "periodes", "achemenide", "eau", "vivres", "hyp_ressources"]
    ].reset_index(drop=True)


def routes(emprise: tuple, pas_deg: float = 0.015) -> list:
    """Routes du Barrington Atlas (AWMC) dans l'emprise, découpées en polylignes densifiées (pas ≈ 1,5 km)."""
    import geopandas as gpd
    from shapely.geometry import box
    o, e, s, n = emprise
    r = gpd.read_file(RAW / "awmc" / "Cultural-Data__roads__roads.geojson").clip(box(o, s, e, n))
    out = []
    for row in r.itertuples():
        for part in getattr(row.geometry, "geoms", [row.geometry]):
            if part.is_empty or part.geom_type != "LineString":
                continue
            seg = part.segmentize(pas_deg)
            from src.geodata.zone import compatibilite_alexandre, periodes_barrington
            compat = compatibilite_alexandre(periodes_barrington(row.timeperiod)[0])
            statut = ("attestée à l'époque" if compat == "compatible" else
                      "attestée non datée" if compat == "période inconnue" else "attestée à une autre époque")
            out.append(dict(coords=[(round(x, 3), round(y, 3)) for x, y in seg.coords],
                            statut=statut, code_periode=row.timeperiod if isinstance(row.timeperiod, str) else "",
                            connu=str(row.Known_or_a) == "1", majeure=str(row.Major_or_M) == "1",
                            source=f"Barrington Atlas ({row.Source}) via AWMC", nom=(row.Name if isinstance(row.Name, str) else "")))
    return out


def voisinage(L: pd.DataFrame, k_voisins: int, rayon_km: float) -> dict:
    """Paires de lieux reliées par un corridor hypothétique : voisins naturels (triangulation de Delaunay) distants d'au
    plus rayon_km, k plus proches voisins, et arbre couvrant minimal (distance orthodromique), qui relie les candidats
    avant filtrage. Les corridors réalisables et le graphe d'étapes peuvent être déconnectés. Renvoie {indice: ensemble d'indices voisins}."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree
    from scipy.spatial import Delaunay, cKDTree
    lon, lat = L.lon.to_numpy(), L.lat.to_numpy()
    xy = np.c_[lon * np.cos(np.radians(lat.mean())), lat]
    paires = set()
    for s in Delaunay(xy).simplices:
        for a, b in ((s[0], s[1]), (s[1], s[2]), (s[0], s[2])):
            if float(R.haversine(lon[a], lat[a], lon[b], lat[b])) <= rayon_km:
                paires.add((min(a, b), max(a, b)))
    _, js = cKDTree(xy).query(xy, k=min(k_voisins + 1, len(L)))
    for a, row in enumerate(js):
        for b in np.atleast_1d(row)[1:]:
            paires.add((min(a, int(b)), max(a, int(b))))
    n = len(L)
    D = R.haversine(lon[:, None], lat[:, None], lon[None, :], lat[None, :])
    mst = minimum_spanning_tree(csr_matrix(np.triu(D, 1))).tocoo()
    paires |= {(min(a, b), max(a, b)) for a, b in zip(mst.row.tolist(), mst.col.tolist())}
    out = {}
    for a, b in paires:
        out.setdefault(a, set()).add(b)
    return out


def construire(emprise: tuple, obligatoires: tuple = (), k_voisins: int = 4, rayon_km: float = 200.0,
               raccord_km: float = 5.0, gue_h: float = 3.0, jonction_km: float = 2.0, selection: str = "pilote",
               points_eau_fleuves: bool = False) -> dict:
    """Graphe fin du réseau : nœuds (lieux et sommets de route) et liaisons dirigées, chacune avec sa classe, sa source,
    sa géométrie, sa longueur, ses altitudes et ses durées à pied (Tobler) dans chaque sens."""
    from scipy.spatial import cKDTree
    if selection == "protocole" and points_eau_fleuves:
        raise ValueError("Les fleuves ne fournissent aucune ressource dans le protocole civil")
    if selection == "protocole":
        # Aligner les limites sur les pixels du MNT, sans réduire la fenêtre.
        o, e, s, n = emprise
        cadre = (math.floor(o*60)/60, math.ceil(e*60)/60, math.floor(s*60)/60, math.ceil(n*60)/60)
    else:
        cadre = emprise
    gc = R.graphe_cout(cadre, gue_h=gue_h)
    g = gc["grille"]
    L = lieux(emprise, obligatoires, selection)
    noeuds = {r.place_id: dict(node_id=r.place_id, type="lieu", nom=r.nom, lon=float(r.lon), lat=float(r.lat),
                               eau=r.eau, vivres=r.vivres, hyp_ressources=r.hyp_ressources, achemenide=bool(r.achemenide),
                               types=r.types, periodes=r.periodes) for r in L.itertuples()}
    liens = []

    def ajoute(de, vers, classe, source, pr, sous_classe="", statut=None, code=""):
        # statut historique : routes AWMC selon leur code de période ; connexion Pleiades : attestée non datée
        # (tracé modélisé) ; raccordements, jonctions et corridors : hypothétiques
        statut = statut or ("attestée non datée" if classe == "connexion Pleiades" else "hypothétique")
        if selection == "protocole":
            # Le raster pénalise le choix du corridor. Le profil seul ne facturait
            # ensuite aucun franchissement, notamment sur les routes numérisées.
            mask = gc["masques"]["fleuve"]
            cells = [mask[R.maille(g, *xy)] for xy in pr["coords"]]
            pr["gue_aller"] = gue_h * sum(not a and b for a, b in zip(cells, cells[1:]))
            pr["gue_retour"] = gue_h * sum(a and not b for a, b in zip(cells, cells[1:]))
        for d_, v_, m_, de_, h_, c_ in ((de, vers, pr["montee_m"], pr["descente_m"], pr["h_aller"], pr["coords"]),
                                        (vers, de, pr["descente_m"], pr["montee_m"], pr["h_retour"], pr["coords"][::-1])):
            liens.append(dict(de=d_, vers=v_, classe=classe, sous_classe=sous_classe, statut_liaison=statut,
                              code_periode=code, source=source, km=pr["km"], alt_max=pr["alt_max"], montee_m=m_,
                              descente_m=de_, h_pied=h_, gue_h=float(pr.get("gue_aller" if d_ == de else "gue_retour", 0)),
                              coords=c_))
    # 1. routes documentées : sommets successifs (points de passage), profil sur le relief
    sommets = {}
    for rt in routes(emprise):
        c = rt["coords"]
        for k in range(len(c) - 1):
            a, b = c[k], c[k + 1]
            if a == b:
                continue
            for p in (a, b):
                sid = f"route:{p[0]:.3f},{p[1]:.3f}"
                sommets[sid] = p
            pr = R.profil([a, b], g)
            if not all(gc["masques"]["terre"][R.maille(g, *p)] for p in (a, b)):
                continue                                              # tronçon en mer (trait de côte) : ignoré
            ajoute(f"route:{a[0]:.3f},{a[1]:.3f}", f"route:{b[0]:.3f},{b[1]:.3f}", "documentée",
                   rt["source"] + (f", {rt['nom']}" if rt["nom"] else ""), pr,
                   "tracé connu" if rt["connu"] else "tracé supposé", rt["statut"], rt["code_periode"])
    fleuve = gc["masques"]["fleuve"]
    cases_eau = set()
    for sid, (x, y) in sommets.items():
        noeuds[sid] = dict(node_id=sid, type="sommet de route", nom="", lon=x, lat=y, eau="non", vivres="non",
                           hyp_ressources="", achemenide=False, types="")
        case = (round(x, 1), round(y, 1))
        if points_eau_fleuves and fleuve[R.maille(g, x, y)] and case not in cases_eau:
            cases_eau.add(case)
            noeuds[sid].update(type=POINT_EAU, eau="inconnu", hyp_ressources=HYP_FLEUVE)
    # 1 bis. jonctions de numérisation : une extrémité libre de route est reliée au sommet de route le plus proche
    # (≤ jonction_km), hors de son propre tronçon ; liaison hypothétique, déclarée comme telle
    if sommets:
        deg = {}
        for l in liens:
            deg[l["de"]] = deg.get(l["de"], 0) + 1
        voisins_de = {}
        for l in liens:
            voisins_de.setdefault(l["de"], set()).add(l["vers"])
        ids_s = list(sommets)
        arr_s = np.array([sommets[i] for i in ids_s])
        def xyz(x, y):
            u, v = np.radians(x), np.radians(y)
            return np.stack((np.cos(u)*np.cos(v), np.sin(u)*np.cos(v), np.sin(v)), axis=-1)
        tree_s = cKDTree(xyz(arr_s[:, 0], arr_s[:, 1]))
        faits_j = set()
        for sid in ids_s:
            if deg.get(sid, 0) != 1:
                continue
            x, y = sommets[sid]
            for d_, j in zip(*tree_s.query(xyz(x, y), k=min(8, len(ids_s)))):
                cible = ids_s[j]
                if cible == sid or cible in voisins_de.get(sid, set()) or frozenset((sid, cible)) in faits_j:
                    continue
                km = float(R.haversine(x, y, *sommets[cible]))
                if km <= jonction_km:
                    faits_j.add(frozenset((sid, cible)))
                    ajoute(sid, cible, "raccordement", "jonction de numérisation entre deux routes (hypothèse, ≤ 2 km)",
                           R.profil([(x, y), sommets[cible]], g))
                break
    # 2. raccordement de chaque lieu au sommet de route le plus proche (≤ raccord_km)
    if sommets:
        ids = list(sommets)
        arr = np.array([sommets[i] for i in ids])
        tree = tree_s
        for r in L.itertuples():
            d, j = tree.query(xyz(r.lon, r.lat))
            km = float(R.haversine(r.lon, r.lat, *arr[j]))
            if km <= raccord_km:
                ajoute(r.place_id, ids[j], "raccordement", "hypothèse : accès du lieu à la route la plus proche",
                       R.profil([(r.lon, r.lat), tuple(arr[j])], g))
    # 3. connexions Pleiades et 4. corridors hypothétiques (moindre coût), calculés depuis chaque lieu
    hc = pd.read_csv(ROOT / "Data" / "processed" / "historical_connections.csv")
    hc = hc[hc.relation == "CONNECTS_WITH_PLEIADES"]
    pid = set(L.place_id)
    conn = {}
    for a, b in zip(hc.from_place, hc.to_place):
        if a in pid and b in pid and a != b:
            conn.setdefault(a, set()).add(b)
            conn.setdefault(b, set()).add(a)
    voisins = voisinage(L, k_voisins, rayon_km)
    faits = set()
    for i, r in enumerate(L.itertuples()):
        cibles = {b: "connexion Pleiades" for b in sorted(conn.get(r.place_id, ()))}
        for j in sorted(voisins.get(i, ())):
            cibles.setdefault(L.place_id[j], "hypothétique")
        cibles = {b: c for b, c in cibles.items() if frozenset((r.place_id, b)) not in faits}
        if not cibles:
            continue
        pts = [(noeuds[b]["lon"], noeuds[b]["lat"]) for b in cibles]
        for (b, classe), pr in zip(cibles.items(), R.corridors(gc, (r.lon, r.lat), pts, limite_h=600.0)):
            faits.add(frozenset((r.place_id, b)))
            if pr is None or pr["km"] <= 0:
                continue
            src = ("Pleiades connectsWith (lien attesté, période non précisée) ; tracé modélisé (moindre coût)"
                   if classe == "connexion Pleiades" else "corridor de moindre coût modélisé (aucune attestation)")
            # coupure aux contacts avec un grand fleuve (au plus un point d'eau probable par maille de 0,1°)
            c = pr["coords"]
            if not points_eau_fleuves:
                # Inclure les accès au centre de maille dans le profil et la polyligne.
                c = [(r.lon, r.lat), *c, (noeuds[b]["lon"], noeuds[b]["lat"])]
                ajoute(r.place_id, b, classe, src, R.profil(c, g))
                continue
            coupes = [0]
            for k in range(1, len(c) - 1):
                case = (round(c[k][0], 1), round(c[k][1], 1))
                if fleuve[R.maille(g, *c[k])] and (k - coupes[-1]) > 3:
                    wid = f"eau:{case[0]:.1f},{case[1]:.1f}"
                    if wid not in noeuds:
                        noeuds[wid] = dict(node_id=wid, type=POINT_EAU, nom="", lon=c[k][0], lat=c[k][1], eau="inconnu",
                                           vivres="non", hyp_ressources=HYP_FLEUVE, achemenide=False, types="")
                        cases_eau.add(case)
                    coupes.append(k)
            coupes.append(len(c) - 1)
            bornes = [r.place_id] + [f"eau:{round(c[k][0], 1):.1f},{round(c[k][1], 1):.1f}" for k in coupes[1:-1]] + [b]
            for (k0, k1), (u, v) in zip(zip(coupes, coupes[1:]), zip(bornes, bornes[1:])):
                if u != v and k1 > k0:
                    ajoute(u, v, classe, src, R.profil(c[k0:k1 + 1], g))
    return dict(emprise=list(emprise), noeuds=list(noeuds.values()), liens=liens,
                parametres=dict(k_voisins=k_voisins, rayon_km=rayon_km, raccord_km=raccord_km, gue_h=gue_h,
                                selection=selection, points_eau_fleuves=points_eau_fleuves,
                                dem="GMTED2010 mea 30″ agrégé à 1′", tobler="6·exp(−3,5·|s+0,05|) km/h"),
                comptes=dict(lieux=len(L), sommets_route=len(sommets),
                             liens_par_statut={s_: sum(1 for x in liens if x["statut_liaison"] == s_) // 2
                                               for s_ in STATUTS_LIAISON},
                             points_eau=sum(1 for x in noeuds.values() if x["type"] == POINT_EAU),
                             liens={c: sum(1 for x in liens if x["classe"] == c) // 2 for c in
                                    ("documentée", "raccordement", "connexion Pleiades", "hypothétique")}))
