from base_audit import *
import numpy as np, pandas as pd,statsmodels.api as sm, statsmodels.formula.api as sf
from statsmodels.stats.multitest import multipletests
from itertools import combinations
from statistiques import V,lines
import collections
r=[];d={};rng=np.random.default_rng(91)
for a in lines([V/'e1/e1_raw.jsonl']):
    if a['block']!='principal':continue
    for name in ['OP-C','OP-CD']:
        for b in a[name]['runs']:
            r.append(dict(seed=a['seed'],n=np.log2(a['n']),rho=a['rho'],dens=a['density'],beta=a['beta'],opcd=int(name=='OP-CD'),meth=b['method'],y=int(b['success'])))
df=pd.DataFrame(r)
# Permutation par instance après moyenne des répétitions. 50 000 simulations indépendantes.
stats=[]
for p,g in df.groupby('opcd'):
    a=g.pivot_table(index='seed',columns='meth',values='y')
    for x,y in combinations(a.columns,2):
        z=np.rint((a[x]-a[y])*10).astype(int).values;z=z[z!=0]
        obs=abs(z.sum());tail=0
        for _ in range(50):
            smp=(2*rng.integers(0,2,size=(1000,len(z)))-1)@z
            tail+=int((abs(smp)>=obs).sum())
        stats.append(dict(problem=int(p),A=x,B=y,p=(1+tail)/50001))
for x,p in zip(stats,multipletests([v['p'] for v in stats],method='holm')[1]):x['holm']=p
d['apparie']=stats;save('gee.json',d)
for nm,mat in [('echangeable',sm.cov_struct.Exchangeable()),('independance',sm.cov_struct.Independence())]:
    fit=sf.gee('y ~ C(meth) + n + dens + rho + beta + opcd','seed',df,cov_struct=mat,family=sm.families.Binomial()).fit()
    k=['n','dens','rho','beta','opcd']
    d[nm]=dict(OR=np.exp(fit.params[k]).to_dict(),p_holm=dict(zip(k,multipletests(fit.pvalues[k],method='holm')[1])),converge=bool(fit.converged))
    save('gee.json',d)
    print(nm,d[nm])
for name in ['resistance_smaa','resistance_extension/resistance_smaa']:
    x=pd.read_csv(R/('Data/processed/'+name+'.csv'))
    cols=[k for k in x if k.startswith('b') and k[1:].isdigit()]
    d[name]={'erreur_max_somme_rangs':float(abs(x[cols].sum(axis=1)-1).max()),'n':len(x)}
save('gee.json',d)
