"""Démonstrations des modèles de recherche opérationnelle sur des RÉSEAUX ABSTRAITS (mission finale, 2026-12-16).

Aucun nœud ne correspond à un lieu réel : les nœuds s'appellent S, A, B, C, T ; les distances, ressources et profils
climatiques sont synthétiques et déclarés comme tels. Les modèles exécutés sont ceux de src/logistics/model.py.

1. Exemples calculables à la main (solution manuelle écrite ici, comparée aux solveurs) :
   - M1 : choix d'itinéraire et front (arrivée, déficit d'eau) par ε-contrainte ;
   - M2 : fenêtre saisonnière (attendre la fin de la neige) ;
   - M3 : PL des dépôts sur une chaîne S–A–B–C–T (simplexe, dual explicite, écarts complémentaires) et grand M.
2. Banc d'essai aléatoire : étiquetage (programmation dynamique) = PLNE (SCIP) = force brute.
3. Dépôts aléatoires : PLNE à grand M = énumération des sous-ensembles de dépôts.
4. Multicritère : alternatives (itinéraire × période), front de Pareto, ε-contrainte, somme pondérée normalisée,
   Proposition 1 comparée à l'échantillonnage des boîtes.
5. Sensibilité : vitesse et autonomie en eau (M1), capacité de portage (M3, pente = somme des duaux).
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import replace

import numpy as np
import pandas as pd

from . import model as lm

B = lm.Besoins(vitesse=30.0, ration_kg=0.845, orge_kg=7.57, eau_min=4.5, eau_25=6.0, eau_max=25.0,
               cheval_eau=(26.0, 39.0), autonomie_eau=4, autonomie_vivres={"bagages": 30, "legere": 2})
Z20 = tuple([20.0] * 12)


def arc(i, a, b, km, alt=0.0, neige_mois=(), T=None, option="o"):
    neige = tuple(2.0 if m + 1 in neige_mois else 0.0 for m in range(12))
    t = tuple(T) if T is not None else Z20
    return lm.Arc(f"a{i}", a, b, option, "arc abstrait", float(km), float(alt), (t,), (neige,))


def reseau(arcs, eau, vivres, o="S", d="T", episodes=None, temp=None):
    nodes = {a.de for a in arcs} | {a.vers for a in arcs}
    return lm.Reseau("abstrait", arcs, eau, vivres, episodes or {}, o, d, {n: (temp or Z20) for n in nodes})


# ============================================================================== 1. exemples calculables à la main
def m1():
    arcs = [arc(1, "S", "A", 90, option="par A"), arc(2, "A", "T", 90, option="par A"),
            arc(3, "S", "B", 150, option="par B"), arc(4, "B", "T", 60, option="par B"),
            arc(5, "S", "T", 240, option="direct")]
    net = reseau(arcs, {"S": "oui", "A": "non", "B": "oui", "T": "oui"},
                 {"S": "oui", "A": "non", "B": "non", "T": "oui"})
    manuel = {"par A": (6, 2), "par B": (7, 1), "direct": (8, 4)}   # (jours, jours sans eau), vitesse 30 km/j, f = 1
    return net, manuel


def m2():
    a = arc(1, "S", "T", 120, alt=3000, neige_mois=(1,))
    return reseau([a], {"S": "oui", "T": "oui"}, {"S": "oui", "T": "oui"}), a


def m3():
    arcs = [arc(1, "S", "A", 300), arc(2, "A", "B", 450), arc(3, "B", "C", 360), arc(4, "C", "T", 420)]
    net = reseau(arcs, {n: "oui" for n in "SABCT"}, {"S": "oui", "A": "non", "B": "non", "C": "non", "T": "oui"})
    return net, arcs


def exemples_manuels() -> dict:
    out = {}
    # ---- M1 : itinéraires, front par ε-contrainte
    net, manuel = m1()
    sc = lm.Scenario(f=1.0, horizon=30)
    sims = {lm.option_de(ch): lm.simuler(net, replace(sc, attente=False), B, ch) for ch in net.chemins()}
    calc = {k: (v["duree"], v["deficit_eau"]) for k, v in sims.items()}
    fe = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, B, lm.etiquetage)]
    fp = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, B, lm.plne)]
    F = np.array([manuel[k] for k in manuel], float)
    out["M1"] = dict(
        enonce="réseau S, A, B, T ; vitesse 30 km/j ; eau emportée 4 jours ; eau en S, B, T ; arcs S–A 90 km, "
               "A–T 90 km, S–B 150 km, B–T 60 km, S–T 240 km",
        calcul_manuel={k: dict(jours=v[0], deficit_eau=v[1]) for k, v in manuel.items()},
        detail_manuel=["par A : 3 + 3 = 6 jours ; arrivée en A avec 1 jour d'eau, A–T en demande 3 : 2 jours sans eau",
                       "par B : 5 + 2 = 7 jours ; S–B dépasse l'autonomie d'1 jour ; plein en B ; B–T : 0",
                       "direct : 8 jours ; 8 − 4 = 4 jours sans eau"],
        simulation=calc, accord_simulation=calc == manuel,
        front_etiquetage=fe, front_plne=fp, front_manuel=[(6, 2), (7, 1)],
        accord_front=fe == fp == [(6, 2), (7, 1)],
        pareto_manuel={k: bool(e) for k, e in zip(manuel, lm.efficaces(F))})
    # ---- M2 : fenêtre saisonnière
    net2, a = m2()
    sc2 = lm.Scenario(mois=1, f=1.0, m=1.0, s=0.1, horizon=60)
    sans = lm.simuler(net2, replace(sc2, attente=False), B, [a], vivres_dur=False)
    e2, p2 = lm.etiquetage(net2, sc2, B), lm.plne(net2, sc2, B)
    out["M2"] = dict(
        enonce="un arc de 120 km ; neige pendant la période 1 (jours 0–29) avec s = 0,1 ; 30 jours de vivres",
        calcul_manuel=dict(sans_attente_jours=40, sans_attente_faisable=False, attente_jours=30, arrivee=34),
        sans_attente_jours=sans["duree"], sans_attente_jours_sans_vivres=sans["deficit_vivres"],
        etiquetage=dict(arrivee=e2.arrivee, attente=e2.attente), plne=dict(arrivee=p2.arrivee, attente=p2.attente),
        accord=(e2.arrivee, e2.attente, p2.arrivee) == (34, 30, 34) and sans["duree"] == 40)
    # ---- M3 : PL des dépôts, dual, grand M
    out["M3"] = depots_manuel()
    return out


# ============================================================================== PL des dépôts : forme matricielle et dual
def pl_matrices(tau, cap, cout, local):
    """Primal : min cᵀx, A_eq x = b_eq, A_ub x ≤ b_ub, x ≥ 0 ; x = (y_0..y_{K-1}, q_0..q_{K-1}, r_0..r_{K-1})."""
    K = len(tau)
    n = 3 * K
    Y, Q, R = (lambda k: k), (lambda k: K + k), (lambda k: 2 * K + k)
    c = np.zeros(n)
    for k in range(K):
        c[Q(k)] = cout[k]
    Aeq, beq = [], []
    row = np.zeros(n)
    row[R(0)], row[Q(0)], row[Y(0)] = 1, 1, -1
    Aeq.append(row), beq.append(0.0)
    for k in range(1, K):                       # y_{k-1} + q_k + r_k − y_k = τ_{k-1}
        row = np.zeros(n)
        row[Y(k - 1)], row[Q(k)], row[R(k)], row[Y(k)] = 1, 1, 1, -1
        Aeq.append(row), beq.append(float(tau[k - 1]))
    Aub, bub = [], []
    for k in range(K):                          # y_k ≤ capacité
        row = np.zeros(n)
        row[Y(k)] = 1
        Aub.append(row), bub.append(float(cap))
    for k in range(K):                          # − y_k ≤ − τ_k : le stock au départ couvre l'arc
        row = np.zeros(n)
        row[Y(k)] = -1
        Aub.append(row), bub.append(-float(tau[k]))
    bounds = [(0, None)] * (2 * K) + [(0, None if local[k] else 0) for k in range(K)]
    return c, np.array(Aeq), np.array(beq), np.array(Aub), np.array(bub), bounds


def primal_dual(tau, cap, cout, local) -> dict:
    """Résout le primal (simplexe dual de HiGHS) et le dual écrit explicitement ; vérifie la dualité forte et les
    écarts complémentaires. Dual : max b_eqᵀu + b_ubᵀv s.c. A_eqᵀu + A_ubᵀv ≤ c (colonnes x ≥ 0 libres en haut),
    u libre, v ≤ 0 ; les colonnes r_k bornées à 0 (pas de ressource locale) n'imposent pas de contrainte."""
    from scipy.optimize import linprog
    c, Aeq, beq, Aub, bub, bounds = pl_matrices(tau, cap, cout, local)
    p = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs-ds")
    if p.status != 0:
        return dict(faisable=False)
    m_eq, m_ub = len(beq), len(bub)
    keep = [j for j, b_ in enumerate(bounds) if b_[1] is None]          # colonnes réellement libres en haut
    # variables du dual : u (m_eq, libres), v (m_ub, ≤ 0) ; on minimise −(bᵀ·)
    A_d = np.hstack([Aeq.T, Aub.T])[keep]
    d = linprog(-np.concatenate([beq, bub]), A_ub=A_d, b_ub=c[keep],
                bounds=[(None, None)] * m_eq + [(None, 0)] * m_ub, method="highs-ds")
    u, v = d.x[:m_eq], d.x[m_eq:]
    x = p.x
    red = c - Aeq.T @ u - Aub.T @ v                                     # coûts réduits
    slack = bub - Aub @ x
    ecarts = float(max(np.max(np.abs(x[keep] * red[keep])), np.max(np.abs(v * slack))))
    return dict(faisable=True, primal=float(p.fun), dual=float(-d.fun), ecart_dualite=abs(p.fun + d.fun),
                u=u.tolist(), v=v.tolist(), x=x.tolist(), ecarts_complementaires_max=ecarts,
                iterations_primal=int(p.nit))


def depots_manuel() -> dict:
    net, arcs = m3()
    sc = lm.Scenario(f=1.0)
    pl = lm.depots_pl(net, sc, B, arcs)
    h = 1e-3
    fd_need = {a.leg_id: (lm.depots_pl(net, sc, B, arcs, besoin_extra={a.leg_id: h})["cout"] - pl["cout"]) / h for a in arcs}
    fd_cap = {n: (lm.depots_pl(net, sc, B, arcs, capacite_extra={n: h})["cout"] - pl["cout"]) / h for n in "SABC"}
    tau = pl["jours_arcs"]
    cumul = [0.0, 300.0, 750.0, 1110.0]
    pd_ = primal_dual(tau, 30, cumul, [True, False, False, False])
    fr = lm.depots_front(net, sc, B, arcs)
    bf = lm.depots_force_brute(net, sc, B, arcs)
    return dict(
        enonce="chaîne S–A–B–C–T, arcs de 300, 450, 360 et 420 km à 30 km/j, soit 10, 15, 12 et 14 jours ; "
               "30 jours de vivres emportés au plus ; vivres seulement en S et T ; coût d'un jour livré = distance "
               "de S au dépôt (jour·km)",
        calcul_manuel=dict(livraisons={"A": 10, "B": 11}, cout=11250,
                           raisonnement="51 jours de besoin − 30 emportés = 21 jours à livrer ; on remplit A (10 j, "
                                        "300 km) puis B juste assez pour finir (11 j, 750 km) : 3 000 + 8 250 = 11 250",
                           duaux_besoin={"a1": 300, "a2": 750, "a3": 750, "a4": 750},
                           duaux_capacite={"S": -300, "A": -450, "B": 0, "C": 0}),
        glop=dict(cout=pl["cout"], livraisons=pl["livraisons"], duaux_besoin=pl["duaux_besoin"],
                  duaux_capacite=pl["duaux_capacite"]),
        differences_finies=dict(besoin=fd_need, capacite=fd_cap),
        dual_explicite=pd_,
        accord=bool(abs(pl["cout"] - 11250) < 1e-6 and pd_["ecart_dualite"] < 1e-6
                    and all(abs(fd_need[k] - pl["duaux_besoin"][k]) < 1e-6 for k in fd_need)
                    and all(abs(fd_cap[k] - pl["duaux_capacite"][k]) < 1e-6 for k in fd_cap)),
        grand_M=[dict(max_depots=x["max_depots"], faisable=x["faisable"], cout=x.get("cout"), depots=x.get("depots"))
                 for x in fr],
        force_brute=[dict(max_depots=x["max_depots"], faisable=x["faisable"], cout=x["cout"]) for x in bf],
        accord_grand_M=all(x["faisable"] == y["faisable"] and (not x["faisable"] or abs(x["cout"] - y["cout"]) < 1e-6)
                           for x, y in zip(fr, bf)))


# ============================================================================== 2–3. bancs d'essai aléatoires
def random_net(rng: random.Random, n_inter: int = 2):
    nodes = ["S"] + [chr(ord("A") + i) for i in range(n_inter)] + ["T"]
    arcs, k = [], 0
    for i, a in enumerate(nodes):
        for b_ in nodes[i + 1:]:
            if rng.random() < 0.7:
                arcs.append(arc(k, a, b_, rng.uniform(30, 160), alt=rng.choice([0, 2500]),
                                neige_mois=rng.sample(range(1, 4), rng.randint(0, 2))))
                k += 1
    if not any(a.de == "S" for a in arcs):
        arcs.append(arc(k, "S", "T", rng.uniform(30, 200)))
    ch = ["oui", "non", "inconnu"]
    eau = {n: rng.choice(ch) for n in nodes}
    viv = {n: rng.choice(ch) for n in nodes}
    eau["S"] = viv["S"] = "oui"
    return reseau(arcs, eau, viv)


def banc_rcspp(n: int = 300, graine: int = 20261216) -> pd.DataFrame:
    rng = random.Random(graine)
    rows = []
    for i in range(n):
        net = random_net(rng, rng.choice([1, 2]))
        sc = lm.Scenario(mois=rng.randint(1, 3), f=rng.choice([1.2, 1.5]), m=rng.choice([0.5, 1.0]),
                         s=rng.choice([0.4, 1.0]), inconnu=rng.choice(["absent", "present"]),
                         colonne=rng.choice(["bagages", "legere"]), horizon=rng.randint(8, 14),
                         epsilon=rng.choice([math.inf, 0, 2, 5]), attente=rng.random() < 0.8)
        res = {}
        for nom, f in (("etiquetage", lm.etiquetage), ("plne", lm.plne), ("force_brute", lm.force_brute)):
            t0 = time.perf_counter()
            s = f(net, sc, B)
            res[nom] = (s.faisable, s.arrivee, s.deficit, time.perf_counter() - t0)
        ok = res["etiquetage"][:3] == res["plne"][:3] == res["force_brute"][:3]
        rows.append(dict(instance=i, arcs=len(net.arcs), chemins=len(net.chemins()), horizon=sc.horizon,
                         epsilon=sc.epsilon, attente=sc.attente, faisable=res["etiquetage"][0],
                         arrivee=res["etiquetage"][1], deficit=res["etiquetage"][2], accord=ok,
                         ms_etiquetage=1000 * res["etiquetage"][3], ms_plne=1000 * res["plne"][3],
                         ms_force_brute=1000 * res["force_brute"][3]))
    return pd.DataFrame(rows)


def banc_depots(n: int = 60, graine: int = 20261217) -> pd.DataFrame:
    rng = random.Random(graine)
    rows = []
    for i in range(n):
        K = rng.randint(3, 5)
        nodes = ["S"] + [chr(ord("A") + j) for j in range(K - 1)] + ["T"]
        arcs = [arc(j, nodes[j], nodes[j + 1], rng.uniform(120, 750)) for j in range(K)]
        viv = {nd: ("oui" if nd in ("S", "T") else rng.choice(["non", "non", "oui"])) for nd in nodes}
        net = reseau(arcs, {nd: "oui" for nd in nodes}, viv)
        sc = lm.Scenario(f=1.0)
        fr, bf = lm.depots_front(net, sc, B, arcs), lm.depots_force_brute(net, sc, B, arcs)
        pl = lm.depots_pl(net, sc, B, arcs)
        ok = all(x["faisable"] == y["faisable"] and (not x["faisable"] or abs(x["cout"] - y["cout"]) < 1e-6)
                 for x, y in zip(fr, bf))
        dual_ok = None
        if pl["faisable"]:
            tau = pl["jours_arcs"]
            cum = np.concatenate([[0.0], np.cumsum([a.ortho_km for a in arcs])])[:K]
            pdl = primal_dual(tau, 30, cum.tolist(), [viv[nodes[k]] == "oui" for k in range(K)])
            dual_ok = bool(pdl["ecart_dualite"] < 1e-6 and abs(pdl["primal"] - pl["cout"]) < 1e-6
                           and pdl["ecarts_complementaires_max"] < 1e-6)
        rows.append(dict(instance=i, arcs=K, faisable_pl=pl["faisable"], cout_pl=pl.get("cout"),
                         depots_candidats=len(fr) - 1, accord_grand_M_force_brute=ok, dualite_forte=dual_ok))
    return pd.DataFrame(rows)


# ============================================================================== 4. multicritère abstrait
def reseau_multicritere():
    """Trois itinéraires abstraits ; profil de température SYNTHÉTIQUE (sinusoïde déclarée) ; neige sur l'arc de
    montagne pendant les périodes 1 à 3 ; un épisode abstrait de difficulté D ∈ [0,2 ; 0,6] au nœud A."""
    prof = tuple(round(25 + 12 * math.sin(2 * math.pi * (m - 4) / 12), 1) for m in range(1, 13))
    arcs = [arc(1, "S", "A", 150, alt=2500, neige_mois=(1, 2, 3), T=prof, option="col (par A)"),
            arc(2, "A", "T", 120, T=prof, option="col (par A)"),
            arc(3, "S", "B", 240, T=prof, option="plaine (par B)"), arc(4, "B", "T", 180, T=prof, option="plaine (par B)"),
            arc(5, "S", "T", 330, T=prof, option="désert (direct)")]
    net = reseau(arcs, {"S": "oui", "A": "inconnu", "B": "oui", "T": "oui"},
                 {"S": "oui", "A": "non", "B": "inconnu", "T": "oui"},
                 episodes={"A": [("épisode abstrait", 0.2, 0.6, True)]}, temp=prof)
    return net, prof


def multicritere(echantillons: int = 400, graine: int = 7) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    net, prof = reseau_multicritere()
    df = lm.evaluer(net, B)
    an = lm.analyse(df)
    lo = an[[f"{c}_min" for c in lm.CRITERES]].to_numpy(float)
    hi = an[[f"{c}_max" for c in lm.CRITERES]].to_numpy(float)
    rng = np.random.default_rng(graine)
    ever, always = np.zeros(len(an), bool), np.ones(len(an), bool)
    for _ in range(echantillons):
        e = lm.efficaces(lo + (hi - lo) * rng.random(lo.shape))
        ever |= e
        always &= e
    v = an.verdict_prop1.to_numpy()
    coherent = bool(all((not (v[i] == "N")) or always[i] for i in range(len(v)))
                    and all((not (v[i] == "D")) or (not ever[i]) for i in range(len(v))))
    # ε-contrainte sur le scénario prudent : durée minimale sous un budget de déficit d'eau
    pr = an[["alternative", "duree_prudent", "deficit_eau_prudent"]].to_numpy()
    F = an[["duree_prudent", "deficit_eau_prudent"]].to_numpy(float)
    eps_rows = []
    for eps in sorted(set(F[:, 1])):
        i = lm.epsilon_contrainte(F, 0, 1, eps)
        eps_rows.append(dict(epsilon=eps, alternative=pr[i][0], duree=F[i, 0], deficit=F[i, 1]))
    info = dict(profil_temperature_synthetique=prof, alternatives=len(an), scenarios_grille=int(len(df) / len(an)),
                verdicts=an.verdict_prop1.value_counts().to_dict(), coherence_prop1_echantillonnage=coherent,
                echantillons=echantillons, epsilon_contrainte=eps_rows,
                efficaces_prudent=int(an.efficace_prudent.sum()), supportees_prudent=int(an.supportee_prudent.sum()),
                efficaces_favorable=int(an.efficace_favorable.sum()),
                supportees_favorable=int(an.supportee_favorable.sum()))
    return df, an, info


# ============================================================================== 5. sensibilité
def sensibilite() -> dict:
    net, _ = m1()
    rows = []
    for v in (20, 25, 30, 35, 40):
        for W in (2, 3, 4, 5, 6):
            b = replace(B, vitesse=float(v), autonomie_eau=W)
            sc = lm.Scenario(f=1.0, horizon=40)
            s = lm.etiquetage(net, sc, b)
            fr = lm.front_rcspp(net, sc, b, lm.etiquetage)
            rows.append(dict(vitesse=v, autonomie_eau=W, arrivee=s.arrivee, deficit=s.deficit,
                             itineraire=lm.option_de([a for a in net.arcs if a.leg_id in s.arcs]),
                             front=[(x.arrivee, x.deficit) for x in fr]))
    net3, arcs3 = m3()
    caps = []
    for F_ in range(26, 41):
        pl = lm._depot_model(net3, lm.Scenario(f=1.0), B, arcs3, "vivres", "GLOP", capacite_extra={n: F_ - 30 for n in "SABC"})
        caps.append(dict(capacite=F_, faisable=pl["faisable"], cout=pl.get("cout"),
                         somme_duaux_capacite=sum(pl["duaux_capacite"].values()) if pl["faisable"] else None))
    paires = [(a_, b_) for a_, b_ in zip(caps, caps[1:]) if a_["faisable"] and b_["faisable"]]
    # ancien contrôle (conservé pour comparaison) : la pente égale la somme des duaux à gauche OU à droite
    pente_ok = all(abs((b_["cout"] - a_["cout"]) - a_["somme_duaux_capacite"]) < 1e-6 or
                   abs((b_["cout"] - a_["cout"]) - b_["somme_duaux_capacite"]) < 1e-6 for a_, b_ in paires)
    # contrôle rigoureux : le coût optimal est convexe en F et la somme des duaux y(F) en est un sous-gradient,
    # d'où y(F) <= z(F+1) - z(F) <= y(F+1) ; l'égalité n'est pas exigée aux points de rupture (dégénérescence)
    tol = 1e-6
    encadre = [a_["somme_duaux_capacite"] - tol <= b_["cout"] - a_["cout"] <= b_["somme_duaux_capacite"] + tol
               for a_, b_ in paires]
    return dict(itineraires=rows, capacite=caps, pente_egale_somme_des_duaux=bool(pente_ok),
                pente_encadree_par_les_duaux=bool(all(encadre)) and len(paires) > 0, paires_controlees=len(paires),
                points_de_rupture=[a_["capacite"] for a_, b_ in paires
                                   if abs(a_["somme_duaux_capacite"] - b_["somme_duaux_capacite"]) > tol])
