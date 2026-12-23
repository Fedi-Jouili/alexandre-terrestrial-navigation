"""C3. Stress par pixel et par bloc à marges et budgets inchangés."""
from commun import C, CODES, verifier, tableau, ecrire
from hors_zone import calculer, region
from parcours import reconstruire, exposition
import numpy as np

BUDGETS=(0,25,40,50,55,65,100)
GRAINE=20261221
N=2000


def blocs(lon,lat,mois):
    # Mois de 0 à 11. Décembre, janvier et février partagent la saison 0.
    return np.unique(np.column_stack((region(lon),np.floor(lon/6),
        np.floor(lat/6),((mois+1)%12)//3)),axis=0,return_inverse=True)[1].reshape(-1)


def simulations(menu,quantiles,groupes,rng,n=N):
    z=region(menu['lon'])
    lo,_,hi=quantiles[z,menu['mois']].T
    assert np.isfinite(lo+hi).all() and (lo<=hi).all()
    resultats=[]
    for depart in range(0,n,100):
        u=rng.random((min(100,n-depart),int(groupes.max())+1)).T[groupes]
        sec=menu['marges'][:,None]+lo[:,None]+(hi-lo)[:,None]*u<0
        resultats.append(exposition(menu,sec))
    return np.concatenate(resultats,axis=1)


def choix(E,budget):
    # Le front archivé est strictement croissant en T (contrôle dans parcours).
    if E.shape[0]==0:
        return np.full(E.shape[1],-1,dtype=int)
    ok=E<=budget
    return np.where(ok.any(axis=0),ok.argmax(axis=0),-1)


def compter(base,tirages):
    gains=(base<0)&(tirages>=0)
    pertes=(base>=0)&(tirages<0)
    option=(base>=0)&(tirages>=0)&(tirages!=base)
    absents=(base<0)&(tirages<0)
    change=gains|pertes|option
    assert np.array_equal(change,base!=tirages)
    return np.array([np.ones_like(tirages,dtype=bool),absents,gains,pertes,option,change],dtype=int)


def bilan(tab):
    n,absence,gain,perte,option,change=map(int,tab.sum(axis=1))
    assert gain+perte+option==change and change+absence<=n
    return dict(comparaisons=n,doubles_absences=absence,gains=gain,pertes=perte,
        changement_option=option,inchange_realisable=n-absence-change,changements=change,
        taux=change/n,conditionnel=change/(n-absence) if n>absence else None)


def comparer(menu,E,modele):
    lignes=[]
    synthese={}
    cumuls=[]
    for code in CODES:
        cas=[]
        for (c,m),ids in menu['catalogues'].items():
            if c!=code:
                continue
            ref=np.array([menu['offres'][i]['E'] for i in ids])[:,None]
            for pct in BUDGETS:
                budget=menu['horizons'][c]*pct
                base=int(choix(ref,budget)[0])
                tab=compter(base,choix(E[ids,:],budget))
                if pct==100:
                    assert not tab[-1].any()
                cas.append(tab)
                lignes.append(dict(modele=modele,code=c,mois=m,pourcentage=pct,budget=budget,
                    rang_reference=base,**bilan(tab)))
        assert len(cas)==28
        total=np.sum(cas,axis=0)
        synthese[code]=bilan(total)
        cumuls.append(total)
    ensemble=np.sum(cumuls,axis=0)
    stats=bilan(ensemble)
    par_tirage=ensemble[-1]/ensemble[0]
    stats.update(ecart_type_tirage=float(par_tirage.std(ddof=1)),
        erreur_mc=float(par_tirage.std(ddof=1)/np.sqrt(E.shape[1])),
        quantiles_taux=np.quantile(par_tirage,[.05,.5,.95]).tolist())
    synthese['ensemble']=stats
    return lignes,synthese


def produire():
    verifier()
    q=calculer()
    menu=reconstruire()
    colonnes=[f"{o['code']}_m{o['mois']}_r{o['rang']}" for o in menu['offres']]
    t=blocs(menu['lon'],menu['lat'],menu['mois'])
    sortie=dict(graine=GRAINE,repetitions=N,pixels_mois=len(t),blocs_saisons=int(t.max()+1),
         arcs=menu['arcs'],passages=len(menu['durees']),options=len(colonnes),budgets=list(BUDGETS))
    lignes=[]
    flux=np.random.SeedSequence(GRAINE).spawn(2)
    for i,(modele,groupes) in enumerate([('independant',np.arange(len(t))),('blocs',t)]):
        E=simulations(menu,q,groupes,np.random.default_rng(flux[i]))
        assert E.shape==(87,N)
        np.savetxt(C/f'expositions_{modele}.csv',E.T,fmt='%d',delimiter=',',
                 header=','.join(colonnes),comments='')
        detail,sortie[modele]=comparer(menu,E,modele)
        lignes.extend(detail)
        print(modele,sortie[modele]['ensemble'])
    tableau('decisions.csv',lignes)
    ecrire('stress.json',sortie)


if __name__=='__main__':
    produire()
