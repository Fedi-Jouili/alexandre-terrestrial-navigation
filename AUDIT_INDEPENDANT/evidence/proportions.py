from base_audit import *
import gc,collections,networkx as nx,itertools,math
from fractions import Fraction
from tools.neo4j_civil import charger_entrees
from src.geonet.bicritere import elaguer
D=R/'results/geo/confirmatoire'
def audit(code):
    r=lire(D/code/'resultats.json')
    data=charger_entrees(D/code/'entrees.json.gz')
    f=data['fractions'];et=elaguer(data['et'],1,f);G=nx.DiGraph()
    z={v['zone_id']:v['neige'] for v in et['zones']}
    for a in et['arcs']:
        u,v=a['de'],a['vers']
        if not G.has_edge(u,v) or a['jours']<G[u][v]['w']:G.add_edge(u,v,w=a['jours'],a=a)
    if not nx.has_path(G,r['o'],r['d']):paths=[]
    else:paths=list(itertools.islice(nx.shortest_simple_paths(G,r['o'],r['d'],weight="w"),50))
    ctr=r['plne']['controles']
    out=dict(n=len(paths),arcs=len(et['arcs']),apres_simple=G.size(),comparaisons=len(ctr),accords=sum(x['accord'] for x in ctr),validation=r.get('validation_resultat'),mois={})
    for month in (1,4,7,10):
        pts=[]
        for p in paths:
            t=0;e=0
            for u,v in zip(p,p[1:]):
                j=(month-1+t//30)%12
                a=G[u][v]['a'];sn=z[a['zone_id']][j]>=1
                if sn and a['alt_max']>=2200:break
                h=a['jours']*(2 if sn else 1)
                e+=round(100*h*f[a['leg_id']][j]);t+=h
            else:pts.append((t,e))
        vals=[Fraction(e,100*t) for t,e in pts]
        out['mois'][month]=dict(n=len(pts),hors_horizon=sum(t>r['horizon'] for t,e in pts),paires_distinctes=len(set(pts)),ratios=len(set(vals)),plage_ratio=[float(min(vals)),float(max(vals))] if vals else None,T=sorted(set(t for t,e in pts)),publie=r['proportionnalite'][str(month)])
    return out
if __name__=='__main__':
    d={}
    for k in ['S2','S3','X1','S1']:
        d[k]=audit(k);save('proportions.json',d);print(k,d[k]['mois'][7]);gc.collect()
