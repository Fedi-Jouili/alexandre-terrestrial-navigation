"""Comparaison rétrospective de tronçons documentés de la campagne d'Alexandre avec l'optimum du modèle.

Analyse EXPLORATOIRE (hors protocole confirmatoire civil, voir experiments/NOTE_alexandre_exploratoire.md) : tout verdict
est conditionnel aux hypothèses déclarées. Le modèle ne connaît ni les objectifs militaires, ni l'ennemi, ni la
politique : il compare un trajet documenté à l'optimum physique (durée, distance, exposition sèche, neige et cols).
Emplacement : src/retro/ et non src/geonet/, dont tous les fichiers appartiennent au périmètre gelé du protocole civil
(tools/gel_geo.py) ; ce module UTILISE le modèle gelé (bicritere, modele, logistics.model) sans le modifier.

Trois solutions par tronçon et par mois de départ :
- (a) optimum physique : front de Pareto exact (durée T, exposition sèche E) entre les deux extrémités ;
- (b) optimum sous contrainte d'étapes documentées : même modèle, passage imposé, dans l'ordre, par les lieux que la
  source nomme (réseau « par couches », exact) ; sans étape documentée, (b) = (a) ;
- (c) trajet documenté : durée rapportée par la source (et ses étapes s'il y en a) ; son tracé exact n'est pas connu.

Rythme de marche. Référence : 30 km/j pour les marcheurs, « armies on the march » comprises (Scheidel 2015, ORBIS) ;
préréglages ORBIS : 12 km/j (chars à bœufs), 20 km/j (porteurs ou mulets lourdement chargés), 30 km/j. Le rythme P est
la distance parcourue en H = 7 h sur route plane ; la pente agit par la fonction de Tobler. P fixe le facteur κ :
κ(P) = P / (H · v₀), v₀ = 6·exp(−0,175) km/h. Le temps de marche d'une étape est proportionnel à 1/κ ; le temps de
franchissement des fleuves (3 h) ne l'est pas : il est conservé séparément.
"""
from __future__ import annotations

import math

from src.geonet import bicritere as B, modele as M
from src.logistics import model as lm

H_JOUR = 7.0
V0 = 6.0 * math.exp(-3.5 * 0.05)                 # km/h sur le plat (Tobler)
RYTHME_REFERENCE = 30.0                          # km/j, Scheidel (2015)
PRESETS = {"Force légère (30 km/j)": 30.0, "Armée chargée (20 km/j)": 20.0, "Convoi lourd (12 km/j)": 12.0}
# Règle de neige de cette analyse (décision du 2026-12-22) : la neige RALENTIT (vitesse × s) mais ne ferme pas les cols ;
# la fermeture stricte (neige et altitude ≥ ALT_COL) est un réglage. Motif : la traversée de 329, en 16–17 jours dans la
# neige, contredit la fermeture stricte. Le protocole civil gelé garde sa propre règle.
FERMETURES_PAR_DEFAUT = False


def kappa(rythme_kmj: float, h_jour: float = H_JOUR) -> float:
    return rythme_kmj / (h_jour * V0)


KAPPA_CONSTRUCTION = kappa(RYTHME_REFERENCE)

# Tronçons retenus (validés le 2026-12-22). Mois : saison documentée ; « mois_test » : variantes de sensibilité.
TRONCONS = {
    "A1": dict(nom="Pella → Sestos (334 av. J.-C.)", reseau="ALX-A1", o="pleiades:491687", d="pleiades:501609",
               etapes=["pleiades:501347", "pleiades:501323", "pleiades:501507"],
               etapes_noms=["Amphipolis", "Abdère", "Maronée"], jours=20, mois=3, mois_test=[3, 4], horizon=60,
               citation="Arr. Anab. 1.11.3–5",
               extrait="arrived at Sestus, in twenty days altogether from the time of his starting from home",
               saison="« At the beginning of the spring he marched towards the Hellespont » (Arr. 1.11.3) : mars",
               reserve="point de départ supposé : Pella (« from home ») ; l'Hèbre et le Mélas, fleuves cités, ne sont "
                       "pas des lieux"),
    "A2": dict(nom="Babylone → Suse (331 av. J.-C.)", reseau="ALX-A2", o="pleiades:893951", d="pleiades:912936",
               etapes=[], etapes_noms=[], jours=20, mois=11, mois_test=[11, 12], horizon=60,
               citation="Arr. Anab. 3.16.7", extrait="In twenty days the king arrived at Susa from Babylon",
               saison="estimée : Gaugamèles « in the month Pyanepsion » (Arr. 3.15.7) puis séjour à Babylone : "
                      "novembre ou décembre",
               reserve="tracé non documenté : seul l'écart de durée est mesurable"),
    "A3P": dict(nom="Hindou Kouch au printemps, Alexandrie du Caucase → Drapsaka (329)", reseau="ALX-A3",
                o="pleiades:59668", d="pleiades:971746", etapes=[], etapes_noms=[], jours=16, jours_variante=17,
                mois=4, mois_test=[3, 4, 5], horizon=60, citation="Diod. 17.83.1 ; Curt. 7.3.22",
                extrait="In sixteen days he marched across this range from side to side",
                saison="printemps 329, sous la neige (Diodore, Quinte-Curce) : avril, variantes mars et mai",
                reserve="comparaison seulement : ces durées ont servi à caler un facteur de neige dans l'ancien protocole "
                        "logistique (v3) ; elles ne calent rien ici"),
    "A3E": dict(nom="Hindou Kouch à la fin du printemps, Drapsaka → Alexandrie du Caucase (327)", reseau="ALX-A3",
                o="pleiades:971746", d="pleiades:59668", etapes=[], etapes_noms=[], jours=10, mois=6,
                mois_test=[5, 6], horizon=60, citation="Arr. Anab. 4.22.3–4",
                extrait="He crossed the Caucasus in ten days",
                saison="« As the spring was now over » (Arr. 4.22.3) : juin, variante mai",
                reserve="les dix jours portent sur la traversée de la chaîne : départ au pied nord (Drapsaka, même "
                        "couloir qu'en 329, en sens inverse). Variante déclarée : depuis Bactres (Arrien part de "
                        "Bactres), environ 190 km de plaine en plus. Tracé et cols non documentés",
                variante="Bactres (pleiades:961886) → Alexandrie du Caucase : 17 jours dans le modèle (juin, 30 km/j)"),
    "A4": dict(nom="Gédrosie, Ora (≈ Rhambakia) → Pura (325)", reseau="ALX-A4", o="pleiades:59675",
               d="pleiades:29573", etapes=[], etapes_noms=[], jours=60, mois=10, mois_test=[9, 10, 11], horizon=150,
               citation="Arr. Anab. 6.24.1", extrait="he arrived there in sixty days after starting from Ora",
               saison="automne 325 (cas logistique du projet) : octobre, variantes septembre et novembre",
               reserve="Pura n'est pas localisée : point de région de la Gédrosie ; Ora ≈ Rhambakia est une "
                       "identification. Verdict sur la durée et l'exposition sèche, pas sur la distance"),
}


def jours_au_rythme(heures_marche: float, heures_gue: float, rythme_kmj: float, h_jour: float = H_JOUR) -> int:
    """Durée d'étape (jours entiers) au rythme P : le temps de marche est rapporté à κ(P), le franchissement non."""
    h = heures_marche * KAPPA_CONSTRUCTION / kappa(rythme_kmj, h_jour) + heures_gue
    return max(1, int(round(h / h_jour)))


def par_couches(net: lm.Reseau, frac: dict, etapes: list[str]) -> tuple[M.ReseauGeo, dict]:
    """Réseau « par couches » : la couche k compte les k premières étapes imposées déjà atteintes, dans l'ordre.
    Un arc qui arrive sur l'étape k+1 depuis la couche k passe à la couche k+1. Origine o#0, destination d#K.
    Exact : tout itinéraire du réseau par couches est un itinéraire du réseau qui visite les étapes dans l'ordre."""
    K = len(etapes)
    arcs, fr = [], {}
    for k in range(K + 1):
        for a in net.arcs:
            k2 = k + 1 if (k < K and a.vers == etapes[k]) else k
            leg = f"{a.leg_id}#{k}"
            arcs.append(lm.Arc(leg, f"{a.de}#{k}", f"{a.vers}#{k2}", a.option, a.nature, a.ortho_km, a.alt_max,
                               a.tmax, a.neige, a.tmax_sd, fermeture=a.fermeture))
            fr[leg] = frac[a.leg_id]
    o, d = f"{net.origine}#0", f"{net.destination}#{K}"
    return M.ReseauGeo(net.cas + "-couches", arcs, {}, {}, {}, o, d, {}), fr


BESOINS = lm.Besoins(vitesse=1.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
                     cheval_eau=(26.0, 39.0), autonomie_eau=99, autonomie_vivres={"bagages": 99, "legere": 99})


def front_couches(net: lm.Reseau, frac: dict, sc: lm.Scenario, etapes: list[str] | None = None,
                  b: lm.Besoins = BESOINS) -> list[dict]:
    """Front de Pareto exact (T, E) avec étapes imposées : le calcul de B.front_pd sur par_couches(net), vectorisé.

    Même programmation dynamique, même résultat (testé : mêmes points, itinéraires, jours de départ et attentes). Le
    temps reste parcouru jour par jour ; seuls les arcs qui partent le même jour sont traités en bloc, ce qui est exact
    car une étape dure au moins un jour (aucune mise à jour du jour t ne modifie une valeur du jour t). Durée et
    exposition d'un arc ne dépendent du jour de départ que par son mois (lm.duree_arc, B.exposition) : elles sont
    calculées une fois par mois avec les mêmes opérations flottantes. Départage des égalités identique à B.front_pd :
    à valeur égale, l'arc qui vient le premier (lieu de départ dans l'ordre des noms, puis ordre des arcs) l'emporte,
    et une valeur inscrite n'est remplacée que par une valeur strictement plus petite."""
    import numpy as np
    etapes, H, base = list(etapes or []), sc.horizon, net.arcs
    K = len(etapes)
    noms = sorted({net.origine, net.destination} | {a.de for a in base} | {a.vers for a in base})
    ix = {n: i for i, n in enumerate(noms)}
    N, nb = len(noms), len(base)
    u0 = np.fromiter((ix[a.de] for a in base), np.int64, nb)
    v0 = np.fromiter((ix[a.vers] for a in base), np.int64, nb)
    U = np.concatenate([u0 + k * N for k in range(K + 1)])
    V = np.concatenate([v0 + (np.where(v0 == ix.get(etapes[k], -1), k + 1, k) if k < K else k) * N
                        for k in range(K + 1)])
    bidx = np.tile(np.arange(nb), K + 1)
    nom_c = noms if K == 0 else [f"{n}#{k}" for k in range(K + 1) for n in noms]     # noms de par_couches
    rang = np.empty(len(nom_c), np.int64)
    rang[sorted(range(len(nom_c)), key=nom_c.__getitem__)] = np.arange(len(nom_c))
    o = np.lexsort((bidx, rang[U]))                    # ordre de B.front_pd : lieu de départ, puis ordre des arcs
    U, V, bidx = U[o], V[o], bidx[o]
    O, D = ix[net.origine], ix[net.destination] + K * N

    ortho = np.fromiter((a.ortho_km for a in base), float, nb)
    alt = np.fromiter((a.alt_max for a in base), float, nb)
    if all(len(a.neige) == 1 for a in base):            # une maille par arc (réseaux des tronçons)
        neige = np.array([a.neige[0] for a in base], dtype=float).reshape(nb, 12)
    else:
        neige = np.array([[max((z[m] for z in a.neige), default=-math.inf) for m in range(12)] for a in base],
                         dtype=float).reshape(nb, 12)
    fr = np.array([frac[a.leg_id] for a in base], dtype=float).reshape(nb, 12)
    vit = b.vitesse if sc.vitesse is None else sc.vitesse
    vfac = vit * np.where(alt >= lm.ALT_MONTAGNE, sc.m, 1.0)
    mois_t = [lm.mois_du_jour(sc, t) for t in range(H + 1)]
    dur, expo, ferme = {}, {}, {}
    for m in set(mois_t):
        v = np.where(neige[:, m - 1] >= lm.SEUIL_NEIGE, vfac * sc.s, vfac)
        d = np.maximum(1, np.ceil(ortho * sc.f / v - 1e-9)).astype(np.int64)
        dur[m] = d[bidx]
        expo[m] = np.rint(100 * d * fr[:, m - 1]).astype(np.int64)[bidx]
        ferme[m] = np.fromiter((m in a.fermeture for a in base), bool, nb)[bidx]

    NN = N * (K + 1)
    E = np.full((NN, H + 1), B.INF, dtype=np.int64)
    nature = np.zeros((NN, H + 1), np.int8)            # 0 : aucun prédécesseur ; 1 : attente ; 2 : marche
    arc_p = np.full((NN, H + 1), -1, np.int64)
    dep_p = np.full((NN, H + 1), -1, np.int64)
    E[O, 0] = 0
    for t in range(H + 1):
        if sc.attente and t > 0:                        # attente gratuite
            mk = E[:, t - 1] < E[:, t]
            E[mk, t] = E[mk, t - 1]
            nature[mk, t] = 1
        col = E[:, t]
        actif = col < B.INF
        actif[D] = False
        if sc.attente and t % lm.JOURS_MOIS:
            actif &= col < E[:, t - 1]
        m = mois_t[t]
        idx = np.nonzero(actif[U] & ~ferme[m])[0]
        if idx.size == 0:
            continue
        t2 = t + dur[m][idx]
        ok = t2 <= H
        idx, t2 = idx[ok], t2[ok]
        e2 = col[U[idx]] + expo[m][idx]
        cle = V[idx] * (H + 1) + t2
        s = np.lexsort((idx, e2, cle))                  # par cible : valeur minimale, puis premier arc
        prem = np.ones(s.size, bool)
        prem[1:] = cle[s][1:] != cle[s][:-1]
        w = s[prem]
        vv, tt, ee, aa = V[idx[w]], t2[w], e2[w], idx[w]
        mieux = ee < E[vv, tt]
        vv, tt, ee, aa = vv[mieux], tt[mieux], ee[mieux], aa[mieux]
        E[vv, tt], nature[vv, tt], arc_p[vv, tt], dep_p[vv, tt] = ee, 2, aa, t

    points, best = [], B.INF
    for t in range(H + 1):
        if E[D, t] < best:
            best = int(E[D, t])
            arcs, departs, attente, n, k = [], [], 0, D, t
            while nature[n, k]:
                if nature[n, k] == 2:
                    a = int(arc_p[n, k])
                    arcs.append(base[bidx[a]].leg_id)
                    departs.append(int(dep_p[n, k]))
                    n, k = int(U[a]), int(dep_p[n, k])
                else:
                    attente += 1
                    k -= 1
            points.append(dict(T=t, E=best, arcs=arcs[::-1], departs=departs[::-1], attente=attente))
    return points


def resoudre(net: lm.Reseau, frac: dict, sc: lm.Scenario, etapes: list[str] | None = None,
             controle: bool = True) -> dict:
    """Front (T, E) exact, avec ou sans étapes imposées (front_couches) ; contrôle indépendant par l'arrivée au plus
    tôt (Dijkstra dépendant du temps, B.plus_tot) sur le réseau par couches."""
    front = front_couches(net, frac, sc, etapes)
    if controle:
        n, _ = (par_couches(net, frac, etapes) if etapes else (net, frac))
        tot = B.plus_tot(n, sc, BESOINS)
        if tot != (front[0]["T"] if front else None):
            raise ValueError("désaccord entre l'arrivée au plus tôt et la programmation dynamique")
    return dict(points=front, faisable=bool(front))


def supportes(points: list[dict]) -> list[bool]:
    """Points du front (T, E) atteignables par une somme pondérée w·T + (1−w)·E à poids strictement positifs :
    ceux de l'enveloppe convexe inférieure, points alignés compris. Calcul exact en entiers (T en jours, E en
    centièmes de jour). Les autres points efficaces, « non supportés », ne sont trouvés par aucune pondération ;
    l'ε-contrainte (plafond de jours secs) les atteint tous."""
    pts = [(p["T"], p["E"]) for p in points]
    if len(pts) <= 2:
        return [True] * len(pts)
    o = sorted(range(len(pts)), key=lambda i: pts[i])          # T croissant, E décroissant sur un front
    env = []
    for i in o:                                                 # enveloppe inférieure (chaîne monotone)
        while len(env) >= 2:
            (x1, y1), (x2, y2), (x3, y3) = pts[env[-2]], pts[env[-1]], pts[i]
            if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) < 0:   # virage à droite : env[-1] au-dessus de la corde
                env.pop()
            else:
                break
        env.append(i)
    sommets = [pts[i] for i in env]
    out = []
    for p in pts:                                               # sur l'enveloppe : sommet ou point aligné sur une arête
        out.append(any((x2 - x1) * (p[1] - y1) == (y2 - y1) * (p[0] - x1) and x1 <= p[0] <= x2
                       for (x1, y1), (x2, y2) in zip(sommets, sommets[1:])) or p in sommets)
    return out


def verdict(doc_jours: float, a: dict | None, b: dict | None, a_km: float | None, b_km: float | None,
            rythme_explicatif: float | None, mesurable_distance: bool) -> dict:
    """Décomposition : écart de TRACÉ (géométrie, indépendante du rythme) et écart de DURÉE (dépend du rythme)."""
    out = dict(jours_documentes=doc_jours)
    if a:
        out["T_optimum"] = a["T"]
        out["ecart_duree_pct"] = round(100 * (doc_jours - a["T"]) / a["T"], 1)
    if a and b and a_km and b_km and mesurable_distance:
        out["ecart_trace_km"] = round(b_km - a_km, 1)
        out["ecart_trace_pct"] = round(100 * (b_km - a_km) / a_km, 1)
        out["ecart_exposition_j"] = round((b["E"] - a["E"]) / 100, 2)
    out["rythme_qui_explique_la_duree_kmj"] = rythme_explicatif
    return out
