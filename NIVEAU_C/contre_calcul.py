"""Recompter par recherche exhaustive à partir des tirages enregistrés, sans NumPy."""
import csv
from collections import Counter,defaultdict
from commun import C, CODES, CONF, MOIS, lire, table, tableau, verifier

MESURES=('comparaisons','doubles_absences','gains','pertes','changement_option',
          'inchange_realisable','changements')


def meilleur(options,e,limite):
    elus=[(t,e[col],rang) for col,t,rang in options if e[col]<=limite]
    return min(elus)[2] if elus else -1


def recompter():
    verifier()
    options=defaultdict(list)
    attendu=[]
    base=[]
    horizons={}
    ref=lire(C/'stress.json')
    for code in CODES:
        f=lire(CONF/code/'resultats.json')
        horizons[code]=f['horizon']
        for m in MOIS:
            for rang,p in enumerate(f['base']['mois'][str(m)]['points']):
                options[code,m].append((len(base),p['T'],rang))
                attendu.append(f'{code}_m{m}_r{rang}')
                base.append(p['E'])
    assert len(base)==ref['options']==87
    lignes=table(C/'decisions.csv')
    assert len(lignes)==224
    synthese=[]
    for modele in ('independant','blocs'):
        with (C/f'expositions_{modele}.csv').open(encoding='utf8',newline='') as f:
            reader=csv.reader(f)
            assert next(reader)==attendu
            echantillons=[list(map(int,r)) for r in reader]
        assert len(echantillons)==ref['repetitions']==2000
        plafonds=[t*100 for os in options.values() for _,t,_ in os]
        assert all(len(v)==87 and all(0<=e<=p for e,p in zip(v,plafonds)) for v in echantillons)
        comptes=defaultdict(Counter)
        vus=set()
        for x in lignes:
            if x['modele']!=modele:
                continue
            code=x['code']
            m,pct=int(x['mois']),int(x['pourcentage'])
            vus.add((code,m,pct))
            sel=options[code,m]
            budget=horizons[code]*pct
            b=meilleur(sel,base,budget)
            assert int(x['rang_reference'])==b and int(x['budget'])==budget
            choix=Counter(meilleur(sel,t,budget) for t in echantillons)
            absents=choix[-1]
            n=len(echantillons)
            effectifs=dict(comparaisons=n,doubles_absences=absents if b==-1 else 0,
                gains=n-absents if b==-1 else 0,pertes=absents if b!=-1 else 0,
                changement_option=n-absents-choix[b] if b!=-1 else 0,
                inchange_realisable=choix[b] if b!=-1 else 0,changements=n-choix[b])
            assert all(int(x[k])==v for k,v in effectifs.items()),x
            for cle in (code,pct,'ensemble'):
                comptes[cle].update(effectifs)
        assert vus=={(c,m,p) for c in CODES for m in MOIS for p in (0,25,40,50,55,65,100)}
        for cle,d in comptes.items():
            if isinstance(cle,int):
                synthese.append(dict(modele=modele,pourcentage=cle,**d))
            else:
                a=ref[modele][cle]
                assert all(a[k]==d[k] for k in MESURES)
                n=d['comparaisons']-d['doubles_absences']
                assert a['conditionnel']==(d['changements']/n if n else None)
                assert a['taux']==d['changements']/d['comparaisons']
        print(modele,dict(comptes['ensemble']))
    return synthese


if __name__=='__main__':
    tableau('par_budget.csv',recompter())
