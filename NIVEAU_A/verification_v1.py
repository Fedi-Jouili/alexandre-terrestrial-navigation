"""Niveau A. Rejoue uniquement les résolutions exactes V1, jamais les heuristiques ni E1/E2."""
import csv
import itertools
import json
import sys
from pathlib import Path

A = Path(__file__).resolve().parent
R = A.parent
sys.path.insert(0, str(R))
import numpy as np
from experiments.run_benchmark import generate, scales, scalarizations
from src.optimization import exact
from src.optimization.scalar import Scalarization
from src.optimization.pareto import to_min, nondominated_mask


def lignes(f):
    with (R/"results"/f).open(encoding="utf-8-sig") as h:
        return list(csv.DictReader(h))


def ecrire(f, rows):
    with (A/f).open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def verifier_fronts():
    cfg = json.loads((R/"results/benchmark_config.json").read_text())
    old = lignes("front_points_raw.csv")
    rows, solves = [], []
    for n, seed in itertools.product(cfg["front_sizes"], cfg["front_seeds"]):
        inst = generate(n, cfg["front_density"], seed, correlation=.5)
        sp, sd, sc = scales(inst)
        valeurs = [v for _, v in exact.enumerate_paths(inst)]
        E = np.array([v for _, v in exact.exact_front_enumeration(inst)[0]])
        cs = np.linspace(E[:, 2].min(), E[:, 2].max(), cfg["eps_steps"])
        ds = np.linspace(E[:, 1].min(), E[:, 1].max(), cfg["eps_steps"])
        grille = exact.epsilon_constraint_front(inst, cs, ds, sp, sd, sc, cfg["milp_time_limit"])
        for c in grille.cellules:
            admis = [v for v in valeurs if v[2] <= c['c_max']+1e-9 and v[1] <= c['d_max']+1e-9]
            opt = max((v[0]/sp for v in admis), default=None)
            ok = (c['statut']=='Infeasible' if opt is None else
                  c['statut']==c['departage']=='Optimal' and abs(c['objectif']-opt)<1e-8)
            solves.append(dict(n=n,seed=seed,type="epsilon",budget=str((float(c["c_max"]),float(c["d_max"]))),
                               attendu=opt,objectif=c['objectif'],statut=c['statut'],departage=c['departage'],accord=ok))
        sols = []
        for w in itertools.product(np.linspace(0, 1, cfg["w_steps"]), repeat=3):
            if abs(sum(w)-1) >= 1e-9 or w[0] <= 0:
                continue
            crit = Scalarization(*w, sp, sd, sc)
            tr = {}
            _, val, st, _ = exact.solve_milp(inst, crit, cfg["milp_time_limit"], details=tr)
            opt = max(crit.score(*v) for v in valeurs)
            solves.append(dict(n=n,seed=seed,type="poids",budget=str(tuple(map(float,w))),attendu=opt,
                               objectif=tr['objectif'],statut=st,departage=tr['departage'],
                               accord=st==tr['departage']=='Optimal' and abs(crit.score(*val)-opt)<1e-8))
            sols.append(val)
        for label, pts in [('Somme pondérée (PLNE)',sols),('Epsilon-contrainte (PLNE)',[v for _,v in grille])]:
            avant = {tuple(float(x[k]) for k in "PDC") for x in old
                     if int(x['n'])==n and int(x['seed'])==seed and x['method']==label}
            assert avant, {x["method"] for x in old}
            apres = {tuple(v) for v in np.array(pts)[nondominated_mask(to_min(pts))]}
            rows.append(dict(n=n,seed=seed,methode=label,avant=len(avant),apres=len(apres),
                             perdus=sorted(avant-apres),ajoutes=sorted(apres-avant),identique=avant==apres))
        ecrire("fronts_v1.csv",rows)
        ecrire("cellules_v1.csv",solves)
        print(n,seed,len(solves),sum(not s["accord"] for s in solves),flush=True)


def verifier_references():
    rows = []
    for x in lignes('benchmark_raw.csv'):
        if not x['method'].startswith("PLNE"):
            continue
        inst = generate(int(x['n']), float(x['density']), int(x['seed']), correlation=float(x['correlation']))
        sc = scalarizations(inst)[x['scalarization']]
        trace = {}
        _, val, status, _ = exact.solve_milp(inst, sc, 30, details=trace)
        score = sc.score(*val) if val else None
        avant = float(x['score']) if x['score'] else None
        rows.append(dict(n=x["n"],densite=x['density'],correlation=x['correlation'],seed=x['seed'],
                         critere=x['scalarization'],avant=avant,apres=score,statut_avant=x['milp_status'],
                         statut=status,departage=trace['departage'],borne=trace['borne'],vecteur=val,
                         meme_score=avant is not None and score is not None and abs(avant-score)<1e-8,
                         meme_vecteur=val==tuple(float(x[k]) for k in "PDC") if x["P"] else False))
        ecrire('references_v1.csv',rows)
        if len(rows)%10==0:
            print(len(rows),status,flush=True)


if __name__ == '__main__':
    (verifier_references if 'references' in sys.argv else verifier_fronts)()
