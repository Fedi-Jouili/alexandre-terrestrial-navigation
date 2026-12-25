"""Toute la campagne d'Alexandre (334–323) : meilleur ordre des villes et meilleur chemin. Analyse EXPLORATOIRE.

Pourquoi les tronçons ne suffisent pas. Les tronçons (src/retro/alexandre.py) comparent un trajet documenté à l'optimum
entre deux lieux fixés : ils valident le modèle là où une source donne la durée. À ordre des villes fixé, le meilleur
chemin de toute la campagne est exactement la suite des meilleurs chemins entre villes consécutives (principe
d'optimalité de Bellman : coûts additifs, saison fixée). La vraie question d'ensemble est donc l'ORDRE des villes,
un problème de voyageur de commerce. Or les réseaux de lieux attestés du projet ne couvrent que l'ouest et quelques
tronçons de l'est : rien entre Ecbatane et l'Hindou Kouch, rien au Pendjab.

Modèle de déplacement : relief continu de toute la zone, avec les règles des corridors hypothétiques des réseaux
(src/geonet/relief, gelé, seulement importé) :
- vitesse de Tobler sur GMTED2010 (moyenne des mailles de 2′, environ 3,7 km) ; le corridor est cherché avec le temps
  moyen aller-retour, puis sa durée est calculée dans le sens de la marche, sur son profil ;
- mers et lacs infranchissables (Natural Earth 1:10 m) ; entrer dans une maille de grand fleuve coûte 3 h (gué) ;
- hors route partout (facteur φ_h = 0,8 des corridors) : aucune route datée de l'époque n'est numérisée à l'est, et à
  l'ouest les routes du Barrington Atlas sont surtout romaines ;
- jours d'armée au rythme P : (h_marche · κ_réf / κ(P) + h_gués) / 7 h, où h_marche = h_Tobler / (κ_réf · φ_h) est
  stocké au rythme de référence de 30 km/j (κ(P) = P / (7 h · v₀), src/retro/alexandre.kappa).

Problème d'ordre (chemin hamiltonien de coût minimal à extrémités fixées, coûts asymétriques) :
- ordre libre : départ d'Ilion (après le passage de l'Hellespont), arrivée à Babylone (323), toutes les villes ; les
  batailles et le demi-tour de l'Hyphase sont retirés (lieu et moment choisis par l'adversaire ou par l'armée).
  Programme linéaire en nombres entiers résolu exactement (PuLP + HiGHS), coupes d'élimination des sous-tours de
  Dantzig, Fulkerson et Johnson ajoutées tant que la solution contient un cycle ;
- par phases : les bornes imposées (batailles choisies par l'adversaire, repli de Darius à Ecbatane, refus de l'armée
  sur l'Hyphase) restent dans l'ordre documenté ; entre deux bornes, l'ordre des villes est libre. Énumération exacte
  de tous les ordres (au plus 9 villes : 362 880 ordres), d'où le rang de l'ordre documenté.
Les durées de siège et de séjour ne dépendent pas de l'ordre : elles sortent de la comparaison. Les saisons aussi :
c'est une borne statique, pas un plan praticable.
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path

import numpy as np

from src.retro import alexandre as A
from src.retro import conquetes as C

H_JOUR = 7.0
PHI_HORS_ROUTE = 0.8          # facteur des corridors hypothétiques (src/geonet/modele.Parametres.phi_hors_route)
GUE_H = 3.0                   # heures de franchissement d'un grand fleuve (hypothèse H-GUE du modèle)
FACTEUR_MAILLE = 4            # mailles de 4 × 30″ = 2′ (la campagne couvre 55° de longitude)
MARGE_DEG = 3.0               # emprise : lieux ± 3°
RYTHMES = (30.0, 20.0, 12.0, 53.0)    # unités de src/logistics/unites.py : armée, armée chargée, convoi, cavalerie
RESEAU = "CAMP-RELIEF"        # identifiant des corridors dans Neo4j (GEO_STEP.scenario, GeoParameters.uid)
SCENARIO = "CAMP-334-323"     # identifiant de la campagne (GeoScenario)

ARRIEN = "gutenberg_46976.txt"
# Lieux de la campagne, dans l'ordre documenté des premières visites. Emplacement : lieu de l'épisode dans Neo4j
# (« episode ») ou identifiant Pleiades (« place », emplacement précis) ; extrait vérifié mot pour mot dans la
# traduction d'Arrien téléchargée quand le lieu n'est pas un épisode de la base. Rôles : départ, ville (prise,
# assiégée, soumise ou fondée, ou lieu visité par choix : l'oracle d'Ammon à Siwa), bataille (lieu choisi par
# l'adversaire), poursuite (Darius s'y est replié), demi-tour (refus de l'armée), arrivée.
LIEUX = {
    "ILI": dict(nom="Ilion", role="départ", episode="E01", annee=334),
    "SAR": dict(nom="Sardes", role="ville", episode="E03", annee=334),
    "MIL": dict(nom="Milet", role="ville", episode="E04", annee=334),
    "HAL": dict(nom="Halicarnasse", role="ville", episode="E05", annee=334),
    "GOR": dict(nom="Gordion", role="ville", episode="E06", annee=333),
    "ISS": dict(nom="Issos", role="bataille", episode="E07", annee=333),
    "TYR": dict(nom="Tyr", role="ville", episode="E08", annee=332),
    "GAZ": dict(nom="Gaza", role="ville", episode="E09", annee=332),
    "MEM": dict(nom="Memphis", role="ville", episode="E10", annee=332),
    # Égypte, hiver 332–331 (Arrien 3.1–3.4) : fondation d'Alexandrie, puis l'oracle d'Ammon à Siwa (épisode E11, 331),
    # enfin retour à Memphis, seconde visite qui n'ajoute pas de lieu (ordre des premières visites). Année
    # d'Alexandrie : celle de Siwa, Arrien plaçant la fondation entre l'arrivée à Memphis et le voyage à l'oracle.
    "ALE": dict(nom="Alexandrie", role="ville", place="pleiades:727070", annee=331, citation="Arr. Anab. 3.1",
                extrait="disembarked where now is situated the city of Alexandria, which takes its name from him"),
    "SIW": dict(nom="Siwa (oracle d'Ammon)", role="ville", episode="E11", annee=331, citation="Arr. Anab. 3.3",
                extrait="Alexander was seized by an ardent desire to visit Ammon in Libya"),
    "GAU": dict(nom="Gaugamèles", role="bataille", episode="E12", annee=331),
    "BAB": dict(nom="Babylone", role="ville", episode="E13", annee=331),
    "SUS": dict(nom="Suse", role="ville", episode="E14", annee=331),
    "PER": dict(nom="Persépolis", role="ville", episode="E16", annee=330),
    "ECB": dict(nom="Ecbatane", role="poursuite", episode="E17", annee=330, citation="Arr. Anab. 3.19",
                extrait="but he himself stayed at Ecbatana, with the forces which had been collected"),
    "ART": dict(nom="Artacoana (Hérat)", role="ville", place="pleiades:961874", annee=330, citation="Arr. Anab. 3.25",
                extrait="600 stades in two days came near Artacoana"),
    "ALC": dict(nom="Alexandrie du Caucase", role="ville", place="pleiades:59668", annee=329,
                citation="Arr. Anab. 3.28", extrait="where he founded a city and named it Alexandreia"),
    "DRA": dict(nom="Drapsaka", role="ville", place="pleiades:971746", annee=329, citation="Arr. Anab. 3.29",
                extrait="Alexander now arrived at Drapsaca"),
    "BAC": dict(nom="Bactres", role="ville", place="pleiades:961886", annee=329, citation="Arr. Anab. 3.29",
                extrait="he marched to Aornus and Bactra, which are the largest cities in the land of the Bactrians. "
                        "These he took at the first assault"),
    "MAR": dict(nom="Maracanda (Samarcande)", role="ville", place="pleiades:59915", annee=329,
                citation="Arr. Anab. 3.30",
                extrait="He then led his army to Maracanda, which is the capital of the land of the Sogdianians"),
    "CYR": dict(nom="Cyropolis", role="ville", place="pleiades:59781", annee=329, citation="Arr. Anab. 4.3",
                extrait="he went to Cyropolis, the largest city in the country"),
    "MAS": dict(nom="Massaga", role="ville", place="pleiades:59922", annee=327, citation="Arr. Anab. 4.26",
                extrait="Alexander led his forces against Massaga, the largest of the cities in that district"),
    "AOR": dict(nom="Aornos", role="ville", episode="E19", annee=327),
    "TAX": dict(nom="Taxila", role="ville", place="pleiades:60083", annee=326, citation="Arr. Anab. 5.8",
                extrait="he arrived at Taxila, a large and prosperous city"),
    "HYD": dict(nom="Hydaspe (Nicée)", role="bataille", episode="E20", place="pleiades:59947", annee=326,
                citation="Arr. Anab. 5.19",
                extrait="Alexander founded two cities, one where the battle took place, and the other on the spot "
                        "whence he started to cross the river Hydaspes; the former he named Nicaea"),
    "SAN": dict(nom="Sangala", role="ville", place="pleiades:59812", annee=326, citation="Arr. Anab. 5.24",
                extrait="Alexander had taken Sangala by storm"),
    "HYP": dict(nom="Hyphase", role="demi-tour", episode="E21", annee=326, citation="Arr. Anab. 5.24",
                extrait="with his army, advanced to the river Hyphasis"),
    "MAL": dict(nom="Malles", role="ville", episode="E22", annee=325),
    "PAT": dict(nom="Patala", role="ville", place="pleiades:59987", annee=325, citation="Arr. Anab. 6.17",
                extrait="when he arrived at Patala, he found both the country and the city deserted"),
    "ORA": dict(nom="Ora (Rhambakia)", role="ville", place="pleiades:59675", annee=325, citation="Arr. Anab. 6.21",
                extrait="Arriving at the largest village of the tribe of the Oritians, which was called Rhambacia"),
    "PUR": dict(nom="Pura", role="ville", episode="E23", annee=325, citation="Arr. Anab. 6.24",
                extrait="He then advanced towards the capital of the Gadrosians, which was named Pura"),
    "OPI": dict(nom="Opis", role="ville", episode="E24", annee=324, citation="Arr. Anab. 7.8",
                extrait="When he arrived at Opis, he collected the Macedonians"),
    "BABF": dict(nom="Babylone", role="arrivée", episode="E25", annee=323),
}
ORDRE_DOCUMENTE = list(LIEUX)
# Emplacements approximatifs, déclarés : point de fleuve, de peuple ou de région (Pleiades), identification débattue.
APPROXIMATIFS = {"HYP": "point représentatif du fleuve", "MAL": "point représentatif du peuple",
                 "PUR": "point de région (Gédrosie) : Pura n'est pas localisée",
                 "ORA": "Ora ≈ Rhambakia, identification", "PAT": "identification de Patala débattue",
                 "ART": "Artacoana identifiée à Hérat (Alexandria Ariorum)"}

# Bornes imposées, dans l'ordre documenté ; entre deux bornes, l'ordre des villes est libre.
PHASES = {
    "P1": dict(nom="Asie Mineure (334–333)", debut="ILI", fin="ISS", villes=["SAR", "MIL", "HAL", "GOR"],
               borne="Issos : Darius choisit le lieu de la bataille"),
    "P2": dict(nom="Levant et Égypte (333–331)", debut="ISS", fin="GAU", villes=["TYR", "GAZ", "MEM", "ALE", "SIW"],
               borne="Gaugamèles : Darius choisit le champ de bataille"),
    "P3": dict(nom="Cœur de l'Empire (331–330)", debut="GAU", fin="ECB", villes=["BAB", "SUS", "PER"],
               borne="Ecbatane : Darius s'y est replié (Arr. 3.19)"),
    "P4": dict(nom="Haute-Asie (330–326)", debut="ECB", fin="HYD",
               villes=["ART", "ALC", "DRA", "BAC", "MAR", "CYR", "MAS", "AOR", "TAX"],
               borne="Hydaspe : Pôros attend sur l'autre rive"),
    "P5": dict(nom="Pendjab (326)", debut="HYD", fin="HYP", villes=["SAN"],
               borne="Hyphase : l'armée refuse d'aller plus loin"),
    "P6": dict(nom="Retour (326–323)", debut="HYP", fin="BABF", villes=["MAL", "PAT", "ORA", "PUR", "OPI"],
               borne="Babylone : arrivée documentée (323)"),
}
BORNES = ("ISS", "GAU", "HYD", "HYP")       # retirées de l'ordre libre (lieu choisi par l'adversaire ou l'armée)
# Ordre libre : toutes les villes entre le départ et l'arrivée. Babylone, prise en 331, est aussi le point d'arrivée :
# l'ordre libre peut ne la visiter qu'à la fin ; l'ordre documenté y passe deux fois (331 et 323).
LIBRE = dict(debut="ILI", fin="BABF",
             villes=[c for c in ORDRE_DOCUMENTE if c not in ("ILI", "BABF", "BAB", *BORNES)])
DOCUMENTE_LIBRE = [c for c in ORDRE_DOCUMENTE if c not in BORNES]


# ------------------------------------------------------------------------------------------------ sources
def verifier_extraits(dossier: Path) -> dict:
    """Chaque extrait cité doit figurer mot pour mot (espaces, balises et appels de note normalisés) dans Arrien."""
    p = dossier / ARRIEN
    texte = C._normaliser(p.read_text(encoding="utf-8", errors="replace")) if p.exists() else ""
    return {k: bool(texte) and C._normaliser(v["extrait"]) in texte for k, v in LIEUX.items() if "extrait" in v}


def coherent() -> None:
    """Phases contiguës, couvrant l'ordre documenté ; ordre libre = villes sans bornes ; aucun lieu oublié."""
    seq = [PHASES["P1"]["debut"]]
    for ph in PHASES.values():
        if ph["debut"] != seq[-1]:
            raise ValueError("phases non contiguës")
        seq += [*ph["villes"], ph["fin"]]
    if seq != ORDRE_DOCUMENTE:
        raise ValueError("les phases ne suivent pas l'ordre documenté")
    if sorted(LIBRE["villes"] + ["ILI", "BABF", "BAB", *BORNES]) != sorted(LIEUX):
        raise ValueError("ordre libre incomplet")


# ------------------------------------------------------------------------------------------------ déplacement
def jours(heures_marche: float, heures_gue: float, rythme: float = A.RYTHME_REFERENCE) -> float:
    """Jours de marche (continus) au rythme P, à partir des heures stockées au rythme de référence."""
    return (heures_marche * A.KAPPA_CONSTRUCTION / A.kappa(rythme) + heures_gue) / H_JOUR


def fermer_fleuves(fleuve: np.ndarray) -> np.ndarray:
    """Fermeture 4-connexe du tracé des fleuves (une maille de large) : là où deux mailles de fleuve ne se touchent que
    par un coin, la maille du coin opposé devient fleuve. Sans elle, un pas en diagonale traverse le fleuve entre deux
    coins sans entrer dans une maille de fleuve, donc sans payer le gué (défaut du graphe des corridors, constaté : aucun
    gué compté entre Babylone et Suse, Tigre compris)."""
    f = fleuve.copy()
    while True:                     # jusqu'à stabilité : une maille ajoutée peut créer un nouveau contact par un coin
        bas_droite = f[:-1, :-1] & f[1:, 1:] & ~f[:-1, 1:] & ~f[1:, :-1]
        f[:-1, 1:] |= bas_droite
        bas_gauche = f[:-1, 1:] & f[1:, :-1] & ~f[:-1, :-1] & ~f[1:, 1:]
        f[:-1, :-1] |= bas_gauche
        if not bas_droite.any() and not bas_gauche.any():
            return f


def graphe_relief(emprise: tuple, facteur: int = FACTEUR_MAILLE, gue_h: float = GUE_H, fermer: bool = True,
                  lenteur: np.ndarray | None = None) -> dict:
    """Graphe des mailles (8 voisins) pondéré par le temps de marche symétrique (Tobler) : mêmes formules que
    src/geonet/relief.graphe_cout (gelé), dont il reprend la grille et les masques ; seule différence, déclarée : le
    tracé des fleuves est fermé (fermer_fleuves). Avec fermer=False, le graphe est identique à graphe_cout (testé).
    lenteur : facteur de temps par maille (1 partout par défaut) ; un pas prend la moyenne de ses deux mailles. Il ne
    sert qu'au test de sensibilité des déserts."""
    from scipy import sparse
    from src.geonet import relief as R
    g = R.grille(*emprise, facteur)
    m = R.masques(emprise, facteur)
    fl = fermer_fleuves(m["fleuve"]) if fermer else m["fleuve"]
    z, (h, w) = g["z"], g["z"].shape
    ok = m["terre"]
    lat = g["nord"] - (np.arange(h) + 0.5) * g["pas"]
    dy = g["pas"] * math.pi / 180 * R.R_TERRE
    dx = dy * np.cos(np.radians(lat))[:, None] * np.ones((1, w))
    idx = np.arange(h * w).reshape(h, w)
    src, dst, wt = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, h - di), slice(max(0, -dj), w - max(0, dj)))
        b = (slice(di, h), slice(max(0, dj), w - max(0, -dj)))
        dist = np.sqrt((dj * dx[a]) ** 2 + (di * dy) ** 2) if dj else np.full(dx[a].shape, dy * di)
        dz = (z[b] - z[a]) / 1000.0
        t = dist * 0.5 * (1 / R.tobler(dz / dist) + 1 / R.tobler(-dz / dist))
        if lenteur is not None:
            t = t * 0.5 * (lenteur[a] + lenteur[b])
        sel = ok[a] & ok[b]
        for u, v, entre in ((idx[a], idx[b], fl[b] & ~fl[a]), (idx[b], idx[a], fl[a] & ~fl[b])):
            src.append(u[sel])
            dst.append(v[sel])
            wt.append((t + gue_h * entre)[sel])
    G = sparse.csr_matrix((np.concatenate(wt), (np.concatenate(src), np.concatenate(dst))), shape=(h * w, h * w))
    return dict(G=G, grille=g, masques=dict(terre=ok, fleuve=fl), dx=dx, dy=dy)


# Test de sensibilité : déserts de Natural Earth (régions physiques, classe « Desert »). Le « Punjab », rangé dans cette
# classe par Natural Earth, est la plaine alluviale des cinq rivières : il est exclu. Facteur : vitesse × 0,5, le même
# que la neige du modèle (src/retro/alexandre : « la neige ralentit », S_NEIGE = 0,5). Ce n'est pas le modèle retenu.
DESERTS_EXCLUS = ("PUNJAB",)
S_DESERT = 0.5


def deserts(emprise: tuple, facteur: int = FACTEUR_MAILLE) -> tuple[np.ndarray, list]:
    """Masque des déserts sur la grille du relief, et leurs noms (Natural Earth 1:10 m, régions physiques)."""
    import geopandas as gpd
    from shapely.geometry import box
    from src.geonet import relief as R
    g = R.grille(*emprise, facteur)
    r = gpd.read_file(f"zip://{R.NE / 'ne_10m_geography_regions_polys.zip'}")
    r = r[(r.FEATURECLA == "Desert") & ~r.NAME.isin(DESERTS_EXCLUS)]
    r = r[r.intersects(box(emprise[0], emprise[2], emprise[1], emprise[3]))]
    return R._raster(r.geometry, g), sorted(r.NAME_FR.fillna(r.NAME).tolist())


def heures_chemin(g: dict, ii: np.ndarray, jj: np.ndarray, lenteur: np.ndarray) -> float:
    """Heures de Tobler le long d'un chemin de mailles, dans son sens, chaque pas pondéré par la lenteur moyenne de
    ses deux mailles. Avec une lenteur de 1 partout, égale à relief.profil (h_aller) : testé."""
    from src.geonet import relief as R
    c = np.array([R.centre(g, i, j) for i, j in zip(ii, jj)])
    zz = g["z"][ii, jj].astype(float)
    km = R.haversine(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1])
    dz = np.diff(zz)
    s = np.where(km > 0, dz / 1000.0 / np.maximum(km, 1e-9), 0.0)
    f = 0.5 * (lenteur[ii[:-1], jj[:-1]] + lenteur[ii[1:], jj[1:]])
    return float(np.sum(km / R.tobler(s) * f))


def corridors_sensibilite(coords: dict, s: float = S_DESERT, facteur: int = FACTEUR_MAILLE, marge: float = MARGE_DEG,
                          gue_h: float = GUE_H) -> dict:
    """Mêmes corridors que corridors(), avec la vitesse × s dans les déserts : heures de marche et gués seulement."""
    from scipy.sparse.csgraph import dijkstra
    from src.geonet import relief as R
    xs, ys = [c[0] for c in coords.values()], [c[1] for c in coords.values()]
    emprise = (math.floor(min(xs) - marge), math.ceil(max(xs) + marge),
               math.floor(min(ys) - marge), math.ceil(max(ys) + marge))
    masque, noms = deserts(emprise, facteur)
    lenteur = np.where(masque, 1.0 / s, 1.0)
    gc = graphe_relief(emprise, facteur=facteur, gue_h=gue_h, lenteur=lenteur)
    g, fleuve = gc["grille"], gc["masques"]["fleuve"]
    w = g["z"].shape[1]
    ids = list(coords)
    cell = {p: R.maille_terre(gc, *coords[p]) for p in ids}
    arcs = {}
    for a in ids:
        si, sj = cell[a]
        _, pred = dijkstra(gc["G"], indices=si * w + sj, return_predecessors=True)
        for b in ids:
            if b == a:
                continue
            k = cell[b][0] * w + cell[b][1]
            chemin = [k]
            while chemin[-1] != si * w + sj:
                if pred[chemin[-1]] < 0:
                    raise ValueError(f"aucun chemin terrestre de {a} à {b}")
                chemin.append(int(pred[chemin[-1]]))
            ii, jj = np.divmod(np.array(chemin[::-1]), w)
            fl = fleuve[ii, jj]
            gues = int(np.sum(fl[1:] & ~fl[:-1]))
            arcs[(a, b)] = dict(heures_marche=heures_chemin(g, ii, jj, lenteur) / (A.KAPPA_CONSTRUCTION * PHI_HORS_ROUTE),
                                heures_gue=gue_h * gues, gues=gues, mailles_desert=int(np.sum(masque[ii, jj])))
    return dict(emprise=emprise, arcs=arcs, deserts=noms, s=s)


def corridors(coords: dict, facteur: int = FACTEUR_MAILLE, marge: float = MARGE_DEG, gue_h: float = GUE_H) -> dict:
    """Corridors de moindre coût entre tous les lieux (lon, lat) sur le relief continu : pour chaque paire ordonnée
    (a, b), heures de marche au rythme de référence (sens a → b, hors route), gués, km, altitude maximale, tracé.
    Calcul des corridors hypothétiques du réseau (src/geonet/relief : corridors, profil), sur graphe_relief."""
    from src.geonet import relief as R
    xs, ys = [c[0] for c in coords.values()], [c[1] for c in coords.values()]
    emprise = (math.floor(min(xs) - marge), math.ceil(max(xs) + marge),
               math.floor(min(ys) - marge), math.ceil(max(ys) + marge))
    gc = graphe_relief(emprise, facteur=facteur, gue_h=gue_h)
    g, fleuve = gc["grille"], gc["masques"]["fleuve"]
    ids = list(coords)
    arcs = {}
    for a in ids:
        cibles = [b for b in ids if b != a]
        for b, pr in zip(cibles, R.corridors(gc, coords[a], [coords[b] for b in cibles], limite_h=np.inf)):
            if pr is None:
                raise ValueError(f"aucun chemin terrestre de {a} à {b}")
            cells = [bool(fleuve[R.maille(g, *xy)]) for xy in pr["coords"]]
            gues = sum(1 for u, v in zip(cells, cells[1:]) if v and not u)
            arcs[(a, b)] = dict(heures_marche=pr["h_aller"] / (A.KAPPA_CONSTRUCTION * PHI_HORS_ROUTE),
                                heures_gue=gue_h * gues, gues=gues, km=pr["km"], alt_max=pr["alt_max"],
                                coords=pr["coords"])
    return dict(emprise=emprise, maille_arcmin=facteur / 2, arcs=arcs,
                mailles=int(g["z"].size), terre=int(gc["masques"]["terre"].sum()))


def simplifier(coords: list, tol: float = 0.01) -> list:
    """Tracé allégé pour l'affichage (Douglas–Peucker, tolérance en degrés) ; la longueur reste celle du tracé complet."""
    if len(coords) <= 2:
        return list(coords)
    from shapely.geometry import LineString
    return [(round(x, 4), round(y, 4)) for x, y in LineString(coords).simplify(tol, preserve_topology=False).coords]


# ------------------------------------------------------------------------------------------------ ordres
def cout(M: dict, sequence: list) -> float:
    return sum(M[a][b] for a, b in zip(sequence, sequence[1:]))


def enumerer(M: dict, debut, fin, villes: list) -> dict:
    """Tous les ordres des villes (au plus 9), extrémités fixées : coûts triés, meilleur et pire ordre. Exact."""
    n = len(villes)
    if n > 9:
        raise ValueError("énumération limitée à 9 villes : utiliser ordre_optimal")
    if n == 0:
        c = M[debut][fin]
        return dict(couts=np.array([c]), meilleur=[], pire=[], cout_min=c, cout_max=c, n_ordres=1)
    D = np.array([[M[a][b] for b in villes] for a in villes], dtype=float)
    dep = np.array([M[debut][v] for v in villes], dtype=float)
    arr = np.array([M[v][fin] for v in villes], dtype=float)
    P = np.array(list(itertools.permutations(range(n))), dtype=np.int16)
    c = dep[P[:, 0]] + arr[P[:, -1]]
    for k in range(n - 1):
        c = c + D[P[:, k], P[:, k + 1]]
    o = np.argsort(c, kind="stable")
    return dict(couts=c[o], meilleur=[villes[i] for i in P[o[0]]], pire=[villes[i] for i in P[o[-1]]],
                cout_min=float(c[o[0]]), cout_max=float(c[o[-1]]), n_ordres=len(c))


def ordre_optimal(M: dict, debut, fin, villes: list, temps_max: float = 900.0) -> dict:
    """Chemin hamiltonien de coût minimal de `debut` à `fin` par toutes les `villes` (coûts asymétriques).

    Programme linéaire en nombres entiers : x_ij = 1 si l'on va de i à j ; un seul départ de chaque lieu sauf l'arrivée,
    une seule arrivée en chaque lieu sauf le départ ; coupes de Dantzig, Fulkerson et Johnson Σ_{i,j∈S} x_ij ≤ |S| − 1
    ajoutées pour chaque cycle S de la solution courante, jusqu'à une solution sans cycle. Elle est alors optimale pour le
    programme complet : les coupes ajoutées sont valides et le relâché (moins contraint) atteint déjà ce coût."""
    import pulp
    V = [debut, *villes, fin]
    if len(set(V)) != len(V):
        raise ValueError("lieux répétés")
    if not villes:
        return dict(ordre=[], cout=M[debut][fin], coupes=0, resolutions=0)
    arcs = [(i, j) for i in V for j in V if i != j and i != fin and j != debut and not (i == debut and j == fin)]
    prob = pulp.LpProblem("ordre_des_villes", pulp.LpMinimize)        # PuLP ≥ 4 : variables via add_variable
    x = {a: prob.add_variable(f"x_{k}", cat="Binary") for k, a in enumerate(arcs)}
    prob += pulp.lpSum(M[i][j] * x[(i, j)] for (i, j) in arcs)
    for v in V:
        if v != fin:
            prob += pulp.lpSum(x[(v, j)] for j in V if (v, j) in x) == 1
        if v != debut:
            prob += pulp.lpSum(x[(i, v)] for i in V if (i, v) in x) == 1
    # mêmes réglages que le PLNE du projet (src/optimization/exact._solver) : écart d'optimalité nul. Un seul fil, comme
    # les expériences E1 : HiGHS fixe son nombre de fils une fois par processus, et une demande explicite différente
    # échoue ensuite (« NotSolved ») ; un fil demandé d'abord reste compatible avec le réglage par défaut (testé).
    solveur = pulp.HiGHS(msg=False, timeLimit=temps_max, gapRel=0, gapAbs=0, mip_feasibility_tolerance=1e-9,
                         primal_feasibility_tolerance=1e-9, threads=1)
    coupes = resolutions = 0
    while True:
        res = prob.solve(solveur)
        resolutions += 1
        if res.status.name != "Optimal":
            raise RuntimeError(f"programme non résolu à l'optimum : {res.status.name}")
        succ = {i: j for (i, j), var in x.items() if (var.value() or 0) > 0.5}
        chemin, v = [debut], debut
        while v != fin:
            v = succ[v]
            chemin.append(v)
        reste = [v for v in V if v not in set(chemin)]
        if not reste:
            break
        vus = set()
        for s in reste:
            if s in vus:
                continue
            cycle, v = [], s
            while v not in cycle:
                cycle.append(v)
                v = succ[v]
            vus.update(cycle)
            prob += pulp.lpSum(x[(i, j)] for i in cycle for j in cycle if (i, j) in x) <= len(cycle) - 1
            coupes += 1
    return dict(ordre=chemin[1:-1], cout=cout(M, chemin), coupes=coupes, resolutions=resolutions)


def recherche_locale(M: dict, debut, fin, ordre: list) -> tuple[float, list]:
    """Contrôle indépendant : amélioration locale (déplacer une ville, échanger deux villes, inverser un segment)
    jusqu'à ce qu'aucun mouvement n'améliore. Ne peut pas battre l'optimum exact ; sert à le vérifier."""
    best = list(ordre)
    best_c = cout(M, [debut, *best, fin])
    n = len(best)
    ameliore = True
    while ameliore:
        ameliore = False
        candidats = []
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                o = best[:i] + best[i + 1:]
                o.insert(j, best[i])
                candidats.append(o)
                if i < j:
                    s = list(best)
                    s[i], s[j] = s[j], s[i]
                    candidats.append(s)
                    candidats.append(best[:i] + best[i:j + 1][::-1] + best[j + 1:])
        for o in candidats:
            c = cout(M, [debut, *o, fin])
            if c < best_c - 1e-9:
                best, best_c, ameliore = o, c, True
    return best_c, best


def analyser(M: dict, debut, fin, villes: list, documente: list) -> dict:
    """Ordre documenté contre le meilleur ordre des mêmes villes (extrémités fixées). `documente` va de debut à fin."""
    if documente[0] != debut or documente[-1] != fin:
        raise ValueError("l'ordre documenté doit aller du départ à l'arrivée de la phase")
    doc = cout(M, documente)
    if len(villes) <= 9:
        e = enumerer(M, debut, fin, villes)
        best, best_c = e["meilleur"], e["cout_min"]
        rang = 1 + int(np.sum(e["couts"] < doc - 1e-9))
        extra = dict(methode="énumération exacte", n_ordres=e["n_ordres"], rang=rang, pire=e["pire"],
                     cout_pire=e["cout_max"])
    else:
        o = ordre_optimal(M, debut, fin, villes)
        best, best_c = o["ordre"], o["cout"]
        loc_c, _ = recherche_locale(M, debut, fin, [v for v in documente[1:-1] if v in set(villes)])
        if loc_c < best_c - 1e-6:
            raise ValueError("la recherche locale bat l'optimum exact : erreur de résolution")
        extra = dict(methode="programme linéaire en nombres entiers (PuLP + HiGHS, coupes DFJ)",
                     n_ordres=math.factorial(len(villes)), rang=None, coupes=o["coupes"],
                     resolutions=o["resolutions"], recherche_locale=loc_c)
    return dict(documente=list(documente), cout_documente=doc, optimum=[debut, *best, fin], cout_optimum=best_c,
                ecart=doc - best_c, ecart_pct=100 * (doc - best_c) / best_c if best_c else 0.0,
                meme_ordre=[v for v in documente if v in set(villes)] == list(best), **extra)


OUEST = ("SAR", "MIL", "HAL", "GOR", "TYR", "GAZ", "MEM", "ALE", "SIW")     # Asie Mineure, Levant, Égypte


def boucle_inverse(M: dict, sequence: list) -> dict | None:
    """La même boucle parcourue dans l'autre sens : après l'ouest (Asie Mineure, Levant, Égypte), le segment qui
    précède l'arrivée est inversé. None si l'ordre ne commence pas par tout l'ouest (la notion de boucle ne s'applique
    pas). Les coûts étant asymétriques (pente, gués à l'entrée d'un fleuve), le sens compte : on le mesure."""
    k = max(i for i, c in enumerate(sequence) if c in OUEST)
    if set(sequence[1:k + 1]) != set(OUEST):
        return None
    inv = sequence[:k + 1] + sequence[k + 1:-1][::-1] + sequence[-1:]
    return dict(sequence=inv, cout=cout(M, inv))


def campagne(M: dict) -> dict:
    """Trajectoire documentée, ordre libre et ordre par phases, sur une matrice de coûts M[a][b] (codes de LIEUX)."""
    coherent()
    phases = {k: dict(nom=ph["nom"], borne=ph["borne"],
                      **analyser(M, ph["debut"], ph["fin"], ph["villes"], [ph["debut"], *ph["villes"], ph["fin"]]))
              for k, ph in PHASES.items()}
    libre = analyser(M, LIBRE["debut"], LIBRE["fin"], LIBRE["villes"], DOCUMENTE_LIBRE)
    libre["boucle_inverse"] = boucle_inverse(M, libre["optimum"])
    par_phases = [ORDRE_DOCUMENTE[0]]
    for r in phases.values():
        par_phases += r["optimum"][1:]
    return dict(documente=dict(sequence=ORDRE_DOCUMENTE, cout=cout(M, ORDRE_DOCUMENTE)),
                phases=phases, par_phases=dict(sequence=par_phases, cout=cout(M, par_phases)), libre=libre)
