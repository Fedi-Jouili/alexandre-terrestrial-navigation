"""B6. Contrastes descriptifs par réseau ou graine et sensibilités des classements."""
from collections import Counter
import json, hashlib, itertools
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
from etat_b import A,B,R,lire,ecrire,sha
from entrees import csv_ecrire
from src.decision import resistance as res

D=R/'Data/processed'
V=R/'results/v2'


def diplomatique():
    faits=pd.read_csv(D/'historical_connections.csv')
    lieux=pd.read_csv(D/'places.csv',keep_default_na=False)
    ids=set(lieux.place_id)
    cw=faits[faits.relation=='CONNECTS_WITH_PLEIADES']
    bruts=[]
    for x in lieux.itertuples():
        for pos,other in enumerate(x.connects_with.split(','),1):
            if other.strip():
                bruts.append((x.place_id,'pleiades:'+other.strip(),pos))
    couples=Counter((a,b) for a,b,i in bruts)
    coffre=Counter(zip(cw.from_place,cw.to_place))
    assert coffre==couples,(len(coffre),len(couples),len(coffre-couples),len(couples-coffre))
    lignes=[dict(source='pleiades',origine=u,destination=v,position_source=i,
                 multiplicite=couples[u,v],boucle=u==v,extremites_retenues=u in ids and v in ids)
            for u,v,i in bruts]
    assert len({(x['origine'],x['position_source']) for x in lignes})==len(lignes)
    csv_ecrire('occurrences.csv',lignes)
    isoles=pd.read_csv(B/'lieux_isoles.csv')
    incidents={u for u,v in couples if v in ids}|{v for u,v in couples if v in ids}
    assert not set(isoles.place_id)&incidents
    isoles['statut']=np.where(isoles.mention_connexion,'autre extrémité absente du socle','aucune connexion historique listée')
    isoles.to_csv(B/'motifs_isolement.csv',index=False,encoding='utf-8-sig')
    obs=pd.read_csv(D/'geo/observations_antiques.csv',keep_default_na=False)
    seuls=obs[obs.fichier_original=='']
    cas=[]
    for x in seuls.itertuples():
        assert x.fichier_traduction and sha(R/x.fichier_traduction)==x.sha256_traduction
        cas.append(dict(obs_id=x.obs_id,auteur=x.auteur,citation=x.citation,statut='traduction seule',
                        source=x.fichier_traduction,empreinte=x.sha256_traduction))
    csv_ecrire('traductions.csv',cas)
    return dict(total=len(cw),distincts=len(couples),doublons=int(cw.duplicated().sum()),
                couples_repetes=sum(n>1 for n in couples.values()),boucles=sum(u==v for u,v in couples),
                paires_importables=sum(v in ids for u,v in couples),traductions=len(cas),
                isoles=isoles.statut.value_counts().to_dict())


def reechantillonner(v,seed=20261220):
    x=np.array(v,float)
    rng=np.random.default_rng(seed)
    draws=np.concatenate([rng.choice(x,(250,len(x))).mean(axis=1) for _ in range(40)])
    return [float(x.mean()),*map(float,np.quantile(draws,[.025,.975]))]


def abc():
    df=pd.read_csv(R/'results/final/abc.csv')
    assert not df.duplicated(['reseau','mois']).any()
    rows=[]
    for net,g in df.groupby('reseau'):
        annonces=g[g.A_faisable_annonce==True]
        e=int((annonces.A_realisable==False).sum())
        assert annonces.A_realisable.notna().all()
        rows.append(dict(reseau=net,type='genere' if net.startswith('NET-G') else 'pedagogique',
             mois=len(g),annonces=len(annonces),echecs=e,taux=e/len(annonces) if len(annonces) else None,
             accords_BC=int(g.B_egal_C.sum())))
    csv_ecrire('ABC_par_reseau.csv',rows)
    d=pd.DataFrame(rows)
    out={}
    for nom,g in [('ensemble',d),*d.groupby('type')]:
        valide=g[g.annonces>0]
        loo=[(g.echecs.sum()-r.echecs)/(g.annonces.sum()-r.annonces) for r in g.itertuples()]
        out[nom]=dict(reseaux=len(g),avec_annonce=len(valide),echecs=int(g.echecs.sum()),annonces=int(g.annonces.sum()),
            avec_echec=int((g.echecs>0).sum()),accord_BC=int(g.accords_BC.sum()),
            taux_moyen_reseau=float(valide.taux.mean()),retrait_un_reseau=list(map(float,[min(loo),max(loo)])))
        if nom=='genere':
            out[nom]['bootstrap_reseaux']=reechantillonner(valide.taux)
    return out


def sensibilite_statistique():
    # Un seul poids par problème et par instance, indépendamment du nombre de répétitions du recuit.
    rows=[]
    with (V/'e1/e1_raw.jsonl').open(encoding='utf8') as f:
        for line in f:
            x=json.loads(line)
            if x["block"]!='principal':
                continue
            for pb in ('OP-C','OP-CD'):
                p=x[pb]
                assert p['milp']['status']=='Optimal'
                gains={a:np.mean([r['success'] for r in p['runs'] if r['method']==a])
                       for a in ('glouton','recherche_locale','recuit')}
                rows.append(dict(seed=x['seed'],probleme=pb,n=x['n'],rho=x['rho'],**gains))
    frame=pd.DataFrame(rows)
    assert frame.seed.nunique()==720 and len(frame)==1440
    frame.to_csv(B/'succes_par_graine.csv',index=False)
    e1={}
    for k,f in [('deux_problemes',frame),*frame.groupby('probleme')]:
        z=f.groupby('seed')[['glouton','recherche_locale','recuit']].mean()
        e1[k]={a+'_moins_'+b:reechantillonner(z[a]-z[b]) for a,b in itertools.combinations(z.columns,2)}
    e2={}
    df=pd.read_csv(V/'e2/analysis/instances_flat.csv')
    assert not df.seed.duplicated().any()
    for bloc in ['principal','couches']:
        g=df[df.block==bloc].copy()
        g['log_chemins']=np.log(g.n_paths)
        modeles={'base':['log_chemins'],'avec_rho':['log_chemins','rho']}
        if g.n.nunique()>1:
            g['log_taille']=np.log(g.n)
            modeles['avec_taille_rho']=['log_chemins','log_taille','rho']
        e2[bloc]={'graines':len(g)}
        for nom,col in modeles.items():
            X=sm.add_constant(g[col])
            fit=sm.GLM(g.I0_PE_aR1,X,family=sm.families.Binomial()).fit(cov_type='HC0')
            assert fit.converged
            lo,hi=fit.conf_int().loc['log_chemins']
            e2[bloc][nom]=[float(fit.params['log_chemins']),float(lo),float(hi)]
    return e1,e2


def relations(pairs):
    p={(a,b) for a,b,*_ in pairs}
    trous={(a,b,c) for a,b in p for u,c in p if u==b and (a,c) not in p}
    return sorted(trous)


def rangs():
    obs,dfn,_=res.load()
    ancien=pd.read_csv(D/'resistance_smaa.csv')
    rows=[]
    relations_obs=[]
    for scen in res.TRADITIONS:
        for var,crits in res.VARIANTES.items():
            if scen!='enveloppe' and var!='principale':
                continue
            iv=res.intervals(obs,dfn,scen,battle_rule=var!='V3_sans_R1_batailles')
            cls=res.classable(iv,crits)
            norm=res.normalized(iv,crits,cls)
            pairs=res.necessary_dominance(norm,crits,cls)
            trous=relations(pairs)
            complet=res.necessary_dominance({k:(a,b,True) for k,(a,b,_) in norm.items()},crits,cls)
            assert not relations(complet)
            relations_obs.append(dict(scenario=scen,variante=var,paires=len(pairs),manques_transitifs=len(trous),
                triplets=str(trous),paires_tous_criteres=len(complet),inconnues=sum(not x[2] for x in norm.values())))
            eps,r,_,_=res.smaa(norm,crits,cls)
            base=r.mean(axis=0)
            tab=ancien[(ancien.scenario==scen)&(ancien.variante==var)].set_index('episode')
            assert all(abs(float(tab.loc[ep,'rang_moyen'])-x)<=.00501 for ep,x in zip(eps,base))
            def comparer(label,crit,borne,n2):
                _,r2,_,_=res.smaa(n2,crits,cls)
                alt=r2.mean(axis=0)
                i=int(np.argmax(abs(base-alt)))
                rows.append(dict(scenario=scen,variante=var,essai=label,critere=crit,borne=borne,
                    premier=eps[int(np.argmin(base))],premier_apres=eps[int(np.argmin(alt))],
                    tau=float(stats.kendalltau(base,alt).statistic) if len(eps)>1 else None,
                    plus_sensible=eps[i],delta_rang=float(alt[i]-base[i])))
            for v in (0.,.5,1.):
                comparer('ensemble','tous',v,{k:(a,b,obs) if obs else (v,v,False) for k,(a,b,obs) in norm.items()})
            for key,(a,b,obs_ok) in norm.items():
                if not obs_ok:
                    for v in (0.,1.):
                        comparer(key[0],key[1],v,{**norm,key:(v,v,False)})
    csv_ecrire('dominance.csv',relations_obs)
    csv_ecrire('bornes_rangs.csv',rows)
    maxi=max(rows,key=lambda x:abs(x['delta_rang']))
    return dict(variantes=len(relations_obs),manques=sum(r['manques_transitifs'] for r in relations_obs),
            essais=len(rows),premier_modifie=sum(x['premier']!=x['premier_apres'] for x in rows),maximum=maxi)


if __name__=='__main__':
    d={}
    for nom,fn in [('sources',diplomatique),('abc',abc),('statistique',sensibilite_statistique),('rangs',rangs)]:
        d[nom]=fn()
        ecrire('stabilite.json',d)
        print(nom,str(d[nom])[:275],flush=True)
