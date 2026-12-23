"""Construire deux marches optimales et vérifier chacune depuis les entrées, sans éliminer d'étape dominée."""
from temps import Calcul, CODES, MOIS, csv_ecrire


def deplier(pred):
    legs,dates=[],[]
    while pred:
        pred,k,t=pred
        legs.append(k)
        dates.append(t)
    return legs[::-1],dates[::-1]


def verifier(c,mois,fin,expo,x):
    legs,dates=deplier(x)
    u=c.o
    cumul=t=0
    liens=[]
    for k,dep in zip(legs,dates,strict=True):
        a=c.arcs[k]
        assert a['de']==u and t<=dep
        u=a['vers']
        m=(mois-1+dep//30)%12
        snow=c.neige[a['zone_id']][m]>=1
        assert not snow or a['alt_max']<2200
        d=a['jours']*(1+snow)
        t=dep+d
        cumul+=round(100*d*c.frac[k][m])
        liens.extend(a['liens'])
    assert (u,t,cumul)==(c.d,fin,expo)
    return ' '.join(legs),' '.join(map(str,dates)),liens


def temoins(c,mois,adj):
    # Étiquettes à date exacte. Garder deux préfixes distincts quand ils existent,
    # et ignorer la multiplicité des attentes sur le même préfixe.
    n=c.H
    couches=[{} for i in range(n+1)]
    couches[0][c.o]=(0,[None])
    for t,etats in enumerate(couches):
        for u,(e,prev) in etats.items():
            if u==c.d or t==n:
                continue
            etapes=adj(u,(mois-1+t//30)%12,0)
            def ajouter(v,fin,total,k):
                dst=couches[fin]
                ancien=dst.get(v)
                if ancien is not None and (ancien[0]<total or (ancien[0]==total and len(ancien[1])==2)):
                    return
                paths=ancien[1] if ancien and ancien[0]==total else []
                for arc in prev:
                    candidat=(arc,k,t) if k else arc
                    if paths:
                        p=paths[0]
                        while p and candidat and p[1]==candidat[1]:
                            p,candidat=p[0],candidat[0]
                        if not p and not candidat:
                            continue
                    paths.append((arc,k,t) if k else arc)
                    if len(paths)==2:
                        break
                dst[v]=(total,paths)
            if t+1+c.retour[u]<=n:
                ajouter(u,t+1,e,None)
            for v,d,z,k,borne in etapes:
                if t+borne<=n:
                    ajouter(v,t+d,e+z,k)
    for i,x in enumerate(c.temoins[mois]):
        t=x['T']
        e,paths=couches[t][c.d]
        assert x['E']==e and len(paths)==2,(c.code,mois,i,e,len(paths))
        a,b=(verifier(c,mois,t,e,p) for p in paths)
        assert a[0]!=b[0]
        yield dict(code=c.code,mois=mois,rang=i,T=t,E=e,parcours1=a[0],departs1=a[1],
                   parcours2=b[0],departs2=b[1],segments_distincts=a[2]!=b[2])


def cas(code):
    c=Calcul(code)
    adj=c.preparer('nominal')
    return [r for m in MOIS for r in temoins(c,m,adj)]


if __name__=='__main__':
    rows=[]
    for code in ('X1','S3','S1'):
        x=cas(code)
        print(code,len(x),sum(r['segments_distincts'] for r in x),flush=True)
        rows.extend(x)
        csv_ecrire('doubles_temoins.csv',rows)
    assert len(rows)==87
