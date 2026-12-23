"""Contrastes appariés de B1 et B2. Les absences doubles restent dénombrées."""
from entrees import B,CODES,protocole,csv_ecrire
from etat_b import ecrire
import csv,itertools

def table(n):
    with (B/n).open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)

def comparer(ref,alt):
    assert ref.keys()==alt.keys()
    paires=[(ref[k],alt[k]) for k in ref]
    commun=[(u,v) for u,v in paires if u and v]
    return dict(cas=len(paires),communs=len(commun),absents=sum(not u and not v for u,v in paires),
        pertes=sum(bool(u) and not v for u,v in paires),gains=sum(not u and bool(v) for u,v in paires),
        ameliores=sum(v[:2]<u[:2] for u,v in commun),degrades=sum(v[:2]>u[:2] for u,v in commun),
        egaux=sum(v[:2]==u[:2] for u,v in commun),traces_distincts=sum(v[2]!=u[2] for u,v in commun),
        ex_aequo_alt=sum(v[3] for u,v in commun),delta_T_min=min((v[0]-u[0] for u,v in commun),default=None),
        delta_T_max=max((v[0]-u[0] for u,v in commun),default=None))


def vecteur(x):
    if x['faisable']=='True':
        return int(x['T']),int(x['E']),x['arcs'],x['ex_aequo']=='True'


def main():
    protocole()
    b1={};b2={};resume={};etapes=[]
    for c in CODES:
        for x in table('B1_'+c+'.csv'):
            b1.setdefault(x['mode'],{})[c,int(x['mois']),int(x['budget_pct'])]=vecteur(x)
        h=max(int(x['horizon']) for x in table('B2_'+c+'.csv'))
        for x in table('B2_'+c+'.csv'):
            cle=tuple(int(x[k]) for k in ('libre','report','pauses'))+(int(int(x['horizon'])==h),)
            b2.setdefault(cle,{})[c,int(x['mois']),int(x['budget_pct'])]=vecteur(x)
        if (B/f'etapes_{c}.csv').exists():
            etapes.extend(table(f'etapes_{c}.csv'))
        m=list(table('mailles_'+c+'.csv'))
        resume[c]=dict(etapes=len(m),imputees=sum(int(x['imputees'])>0 for x in m),
            changees=sum(x['maille']!=x['variante'] for x in m),
            distance_max_km=max(float(x['distance_absente_complete_km']) for x in m),
            distance_entre_stations_max_km=max(float(x['distance_entre_stations_km']) for x in m),
            **{k:sum(int(x[k]) for x in m) for k in ('fermetures_modifiees','fermetures_moins400','fermetures_plus400')})
    assert len(b1)==6 and len(b2)==16 and all(len(x)==112 for x in list(b1.values())+list(b2.values()))
    csv_ecrire('etapes_v1.csv',etapes)
    res=[]
    for nom,d in b1.items():
        if nom=='nominal':
            continue
        for code in ('Tous',*CODES):
            def choisir(t):
                return {k:v for k,v in t.items() if code=='Tous' or k[0]==code}
            res.append(dict(variante=nom,code=code,**comparer(choisir(b1['nominal']),choisir(d))))
    csv_ecrire('comparaison_B1.csv',res)
    effets=[]
    for k,ref in sorted(b2.items()):
        for i,nom in enumerate(('trace','depart','pauses','horizon')):
            if k[i]:
                continue
            alt=b2[k[:i]+(1,)+k[i+1:]]
            stats=comparer(ref,alt)
            assert stats['pertes']==stats['degrades']==0
            effets.append(dict(libertes=''.join(map(str,k)),effet=nom,**stats))
    csv_ecrire('effets_B2.csv',effets)
    archive=comparer(b2[1,1,1,1],b1['nominal'])
    assert not archive['pertes'] and not archive['degrades']
    fronts=[r for c in CODES for r in table('fronts_B1_'+c+'.csv') if r['mode']=='nominal']
    assert sum(int(x['n']) for x in fronts)==87
    t=dict(mailles=resume,occurrences=len(etapes),passages=sum(x['traverse_mois']=='True' for x in etapes),
        nouvelles_fermetures=sum(x['fermeture_journaliere']=='True' for x in etapes),
        neige_modifiee=sum(bool(x['delta_neige']) and int(x['delta_neige'])!=0 for x in etapes),
        exposition_modifiee=sum(bool(x['delta_E']) and int(x['delta_E'])!=0 for x in etapes),
        ex_aequo_sur_87=sum(int(x['ex_aequo']) for x in fronts),
        reference_sans_borne_depart=archive)
    t['contrastes']={n:{k:sum(e[k] for e in effets if e['effet']==n) for k in
                         ('cas','communs','absents','gains','ameliores','egaux')} for n in ('trace','depart','pauses','horizon')}
    ecrire('synthese_temps.json',t)
    print(t['contrastes'])
    for x in res:
        if x['code']=='Tous': print(x['variante'],list(x.values())[2:])
if __name__=='__main__':
    main()
