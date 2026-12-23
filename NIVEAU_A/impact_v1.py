"""Reconstitue seulement les deux fronts V1 modifiés et leurs indicateurs."""
import ast
import json
import re
from collections import Counter
import numpy as np
import pandas as pd
from verification_v1 import A, R, generate, ecrire, exact, to_min
from src.optimization.pareto import hypervolume, spacing

fronts = pd.read_csv(A / 'fronts_v1.csv')
points = pd.read_csv(R / 'results/front_points_raw.csv')
qualite = pd.read_csv(R / 'results/front_quality_raw.csv')
corrections, differences = [], []


def valeurs(texte):
    return ast.literal_eval(re.sub(r'np.float64\(([^()]+)\)',r'\1',texte))


for row in fronts[~fronts.identique].itertuples():
    n, seed, methode = row.n, row.seed, row.methode
    lignes = (points.n==n)&(points.seed==seed)&(points.method==methode)
    old = points.loc[lignes,['P','D','C']].to_numpy()
    offre = list(map(tuple,old))
    perdu, gagne = valeurs(row.perdus), valeurs(row.ajoutes)
    assert len(perdu)==len(gagne)==1 and perdu[0][:2]==gagne[0][:2] and gagne[0][2]<perdu[0][2]
    offre[offre.index(perdu[0])] = gagne[0]
    inst = generate(n,.35,seed,correlation=.5)
    E = np.array([v for _,v in exact.exact_front_enumeration(inst)[0]])
    exacts = set(map(tuple,E))
    assert gagne[0] in exacts and perdu[0] not in exacts
    Emin = to_min(E)
    ref = Emin.max(0) + np.ptp(Emin,axis=0)*.1+1e-6
    base = hypervolume(Emin,ref)
    selection = (qualite.n==n)&(qualite.seed==seed)&(qualite.method==methode)
    for version, tableau in [('avant',old),('apres',np.array(offre))]:
        connus=len(set(map(tuple,tableau)) & exacts)
        scores=dict(true_pareto_found=connus,coverage=connus/len(E),
                    hv_ratio=hypervolume(to_min(tableau),ref)/base,spacing=spacing(to_min(tableau)))
        if version=='avant':
            assert all(np.isclose(qualite.loc[selection,k].iloc[0],v) for k,v in scores.items())
        else:
            for k,v in scores.items():
                qualite.loc[selection,k] = v
            qualite.loc[selection,'time_s']=np.nan
            points.loc[lignes,['P','D','C']]=tableau
        differences.append(dict(n=n,seed=seed,methode=methode,version=version,**scores))

assert len(differences)==4
ecrire('indicateurs_revises.csv', differences)
points.to_csv(A/'front_points_v1_A.csv',index=False)
qualite.to_csv(A/'front_quality_v1_A.csv',index=False)
refs=pd.read_csv(A/'references_v1.csv')
cells=pd.read_csv(A/'cellules_v1.csv')
assert len(cells)==1785 and cells.accord.all()
assert len(refs)==240 and refs.meme_score.all() and refs.meme_vecteur.all()
print(pd.DataFrame(differences).to_string(index=False))
print(qualite.groupby('method')[['coverage','hv_ratio']].mean())
