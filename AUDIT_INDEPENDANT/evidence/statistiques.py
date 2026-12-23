from base_audit import *
import pandas as pd,numpy as np,itertools,collections,math,scipy.stats as st
import statsmodels.api as sm
V=R/"results/v2";F=R/"results/final"
def counts(x):
    return {str(a):int(b) for a,b in x.value_counts(dropna=False).items()}
def lines(ps):
    for p in sorted(ps):
        for l in p.open('r',encoding='utf-8-sig'):
            if l.strip():yield json.loads(l)
def checkr(df):
    x=df.groupby(['n','rho']).r_emp.agg(['mean','count','std']).reset_index()
    x['z']=(x['mean']-x.rho)*np.sqrt(x['count'])/x['std']
    return x.round(5).to_dict('records')
def interval(x,med=False,t=.025):
    rng=np.random.default_rng(231)
    f=np.median if med else np.mean
    draws=np.hstack([f(rng.choice(np.array(x),size=(100,len(x))),axis=1) for _ in range(50)])
    return [float(f(x)),*np.quantile(draws,[t,1-t]).round(6).tolist()]
def e1():
    rows=[];bad=0
    for r in lines([V/'e1/e1_raw.jsonl']):
        for name in ['OP-C','OP-CD']:
            p=r[name];m=p['milp']
            z={k:r[k] for k in ('n','rho','seed','density','rep','beta','block','r_emp')}
            z.update(name=name,status=m.get('status'),trivial=p.get('trivial'),D=p.get('D_active'))
            for algo,n in [('glouton',1),('recherche_locale',1),('recuit',10)]:
                a=[x for x in p.get('runs',[]) if x['method']==algo]
                if m['status']=='Optimal':
                    bad+=int(len(a)!=n or len(set(x['run'] for x in a))!=n)
                    bad+=sum(int((abs(x['P']-m['P'])<1e-6)!=bool(x['success'])) for x in a)
                    z[algo]=np.mean([x['success'] for x in a])
            rows.append(z)
    df=pd.DataFrame(rows);g=df[df.block=='principal']
    out=dict(blocs=counts(df.block),statuts=counts(g.status),seeds=df.seed.nunique(),principales=g.seed.nunique(),plage=[df.seed.min().item(),df.seed.max().item()],doublons=int(df.duplicated(['seed','name']).sum()),anomalies=bad,correlations=checkr(g.drop_duplicates('seed')))
    tab('correlation_e1.csv',out.pop('correlations'))
    for k,v in g[g.status=='Optimal'].groupby('name'):
        algos=['glouton','recherche_locale','recuit']
        info=dict(n=len(v),trivial=int(v.trivial.sum()),actif=int(v.D.sum()),taux=v[algos].mean().to_dict(),non_trivial=v.loc[v.trivial==False,algos].mean().to_dict(),paires={})
        for a,b in itertools.combinations(algos,2):
            x=v[a]-v[b]
            info['paires'][a+'/'+b]=[interval(x),int((x>0).sum()),int((x<0).sum())]
        out[k]=info
    return out,set(df.seed)
def e2(other):
    rows=list(lines((V/'e2/instances').glob('*.jsonl')))
    df=pd.read_csv(V/'e2/analysis/instances_flat.csv')
    G=list(lines((V/'e2/groups').glob('*.jsonl')))
    ix=df.set_index('seed')
    err=0
    for r in rows:
        z=ix.loc[r['seed']]
        for col in ('n','n_paths','n_eff','n_supported','soundness_violations','ows_prob_sum'):
            err+=int(not np.isclose(z[col],r[col],atol=1e-9,rtol=1e-10,equal_nan=True))
        for t in ('WS','PE'):
            for k in ('aR1','aR2','bMY','bEPS','bOWS'):
                err+=int(not np.isclose(z['I0_'+t+'_'+k],r['I0_'+t][k],atol=1e-9,rtol=1e-10,equal_nan=True))
    a=df[df.block=='principal']
    q=dict(blocs=counts(df.block),lignes=len(rows),graines_brutes=len(set(x['seed'] for x in rows)),graines=df.seed.nunique(),partage=len(set(df.seed)&other),groupes=len(G),groupes_k=collections.Counter(str(x['k']) for x in G),ecarts=err,echantillon=int(df.sampled.sum()),violations=int(df.soundness_violations.sum()),max_ecart_aires=float(abs(df.ows_prob_sum-1).max()),max_chemins=int(df.n_paths.max()),part_supportees=float(df.n_supported.sum()/df.n_eff.sum()),taux=a[['I0_PE_aR1','I0_PE_aR2','I0_WS_aR1']].mean().to_dict())
    tab('correlation_e2.csv',checkr(a))
    for name,g in [('principal',a),('couches',df[df.block=='couches'])]:
        v=np.log(g.n_paths)
        X=sm.add_constant(v if name=='principal' else pd.concat([v,g.rho],axis=1))
        fit=sm.GLM(g.I0_PE_aR1,X,family=sm.families.Binomial()).fit(cov_type='HC0')
        q['logit_'+name]=[float(fit.params['n_paths']),float(fit.bse['n_paths']),float(fit.pvalues['n_paths'])]
        q['corr_'+name]=float(v.corr(g.n)) if g.n.nunique()>1 else None
    q['H2b']=interval(a.I0_PE_aR1-a.I0_PE_aR2)
    q['nuls_MY']=int((a.I0_PE_bMY==0).sum())
    q['H2c']=interval(a.I0_PE_bOWS/np.where(a.I0_PE_bMY>0,a.I0_PE_bMY,1-.05**.001),True,.0125)
    q['H2d']=interval(1-a.I0_WS_bEPS,t=.0125)
    return q
def tables():
    d={}
    for f in ['abc','banc_rcspp','banc_depots','complement_non_conclus']:
        a=pd.read_csv(F/(f+'.csv'));v={'n':len(a)}
        for k in a:
            if k in ['source','mois','faisable','plne_statut','A_realisable','A_faisable_annonce','B_faisable','donnees_B_egales_C','dualite_forte','grand_M_egal_enumeration'] or 'egal' in k or 'accord' in k:v[k]=counts(a[k])
        if f=='abc':
            z=a[a.A_faisable_annonce==True]
            v.update(dupl=int(a.duplicated(['reseau','mois']).sum()),echecs=counts(z.loc[z.A_realisable==False,'reseau']),median_s=a[['s_extraction_fichiers','s_extraction_cypher','s_resolution_B','s_resolution_C']].median().to_dict())
        if f=='complement_non_conclus':v['par_source']=pd.crosstab(a.source,a.plne_statut).to_string()
        d[f]=v
    a=pd.read_csv(R/'results/geo/confirmatoire/comparaison.csv')
    d['geo']=dict(n=len(a),statut=pd.crosstab(a.code,a.statut).to_string(),infaisables=pd.crosstab(a.loc[a.statut!='optimal','code'],a.parametre).to_string(),dijkstra_ecarts=int((a['T'].fillna(-1)!=a.Dijkstra.fillna(-1)).sum()),absents=counts(a.sans_climat))
    return d
if __name__=='__main__':
    r=tables();save("statistiques.json",r);print("tables")
    r['e1'],s=e1();save('statistiques.json',r);print('e1')
    r['e2']=e2(s);save("statistiques.json",r);print("e2")
