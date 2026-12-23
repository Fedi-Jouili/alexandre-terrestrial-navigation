"""Inventaire par transactions READ et oracle indépendant sur tous les jours et arcs importés."""
from base_audit import *
import math,gc,statistics,collections
import numpy as np
from neo4j import READ_ACCESS
from src.graphs.neo4j_client import connect
from src.graphs import civil
from fractions import Fraction
D=R/'results/geo/confirmatoire'
q={
'n':'MATCH (n) RETURN count(n) AS n',
'r':'MATCH ()-[r]->() RETURN count(r) AS n',
'labels':'MATCH (n) UNWIND labels(n) AS label RETURN label,count(*) AS n ORDER BY label',
'types':'MATCH ()-[r]->() RETURN type(r) AS type,count(*) AS n ORDER BY type',
'unicite':"SHOW CONSTRAINTS YIELD name,type,labelsOrTypes,properties RETURN * ORDER BY name",
'index':"SHOW INDEXES YIELD name,type,state,labelsOrTypes,properties RETURN * ORDER BY name",
'isolés':'MATCH (n) WHERE NOT (n)--() RETURN labels(n) AS labels,count(*) AS n',
'boucles':'MATCH (n)-[r]->(n) RETURN type(r) AS t,count(*) AS n',
'multi':'MATCH (n) WHERE size(labels(n))>1 RETURN labels(n) AS labels,count(n) AS n',
'croisements':"MATCH (x)-[r]-(y) WHERE any(l in labels(x) WHERE l STARTS WITH 'Net') AND none(l in labels(y) WHERE l STARTS WITH 'Net') RETURN type(r) AS t,labels(y) AS labels,count(*) AS n",
'pas_id':"MATCH (x)-[r:GEO_STEP]->(y) WHERE r.uid IS NULL OR x.place_id<>r.u OR y.place_id<>r.v OR r.days<1 OR size(r.dry)<>12 OR size(r.segments)=0 OR any(v in r.dry WHERE v<0 OR v>1) RETURN count(r) AS n",
'types_geo':"MATCH ()-[r:GEO_STEP]->() RETURN valueType(r.days) AS jours,valueType(r.dry) AS sec,valueType(r.alt) AS altitude,count(*) AS n",
'segments':"MATCH (s:GeoSegment) RETURN s.status AS statut,s.kind AS nature,count(*) AS n,count(s.source) AS sources,sum(CASE WHEN size(s.lon)=size(s.lat) AND size(s.lat)>=2 THEN 1 ELSE 0 END) AS formes, min(s.km) AS dmin,max(s.alt) AS zmax",
'climat':"MATCH (c:ClimateCell) RETURN size(c.snow) AS mois,count(c) AS n",
'requete_reelle':"MATCH (o:Place)<-[:DEPARTS_FROM]-(s:GeoScenario)-[:ARRIVES_AT]->(d:Place) OPTIONAL MATCH (s)-[:USES_PARAMETERS]->(p:GeoParameters) OPTIONAL MATCH (s)-[:HAS_SOLUTION]->(x:GeoSolution) RETURN s.scenario_id AS id,s.kind AS nature,p.horizon AS horizon,p.expected AS prevu,count(x) AS solutions",
'sources':"MATCH (p:GeoParameters)-[:USES_SOURCE]->(s:Source) RETURN p.uid AS id,collect(s.source_id) AS sources",
'liens_geo':"MATCH (n:GeoSegment)-[r]-() RETURN type(r) AS type,count(r) AS n",
'usage_climat':"MATCH (n:ClimateCell)-[r]-() RETURN type(r) AS type,count(r) AS n",
'precisions':"MATCH (s:GeoSegment) WHERE s.period IS NOT NULL RETURN s.status AS statut, s.period AS periode,count(*) AS n ORDER BY n DESC LIMIT 35",
'doublons_relations':"MATCH (x)-[r]->(y) WITH elementId(x) AS a, elementId(y) AS b,type(r) AS t,count(*) AS k WHERE k>1 RETURN t,count(*) AS paires,sum(k-1) AS surplus,max(k) AS max",
'geosolutions':"MATCH (s:GeoSolution) RETURN s.scenario_id AS id, count(s) AS n,sum(CASE WHEN size(s.legs)=size(s.departures) AND size(s.legs)>0 THEN 1 ELSE 0 END) AS complets",
'null_geo':"MATCH (a)-[r:GEO_STEP]->(b) WHERE any(k IN ['uid','scenario','cell','days','dry','segments','alt','u','v','leg'] WHERE r[k] IS NULL) RETURN count(r) AS n",
'compte_legs':"MATCH ()-[r:GEO_STEP]->() RETURN r.scenario AS scenario, count(*) AS n,count(DISTINCT r.leg) AS ids",
}
ARCS="""MATCH (a:Place)-[r:GEO_STEP {scenario:$id}]->(b:Place)
OPTIONAL MATCH (c:ClimateCell {cell_id:r.cell})
RETURN a.place_id,b.place_id,r.days,r.alt,r.dry,c.snow,r.active,r.leg,r.segments"""
def dom(f):
    # Poids strictement positifs en arithmétique rationnelle. Intervalle des rapports wT/wE.
    sup=[]
    for i,(x,y) in enumerate(f):
        low=max([Fraction(0)]+[Fraction(y-v,u-x) for u,v in f if u>x])
        high=min([Fraction(v-y,x-u) for u,v in f if u<x],default=None)
        if high is None or high>=low and high>0:sup.append(i)
    return sup
def recalcul(g,k):
    ident='GEO-'+k
    p=g.run(civil.Q_PARAM,id=ident,month=1)[0]
    H=p['horizon']
    ref=lire(D/k/'resultats.json')
    legs=set(x for m in ref['base']['mois'].values() for a in m['points'] for x in a['arcs'])
    segments=set(g.df("MATCH (s:GeoScenario {scenario_id:$id})-[:USES_SEGMENT]->(v) RETURN v.uid AS k",id=ident).k)
    tic=time.perf_counter()
    nb=p['nombre'][0]
    uv=np.empty((nb,2),dtype='int32');days=np.empty(nb,dtype='int32')
    z=np.empty(nb);dry=np.empty((nb,12));snow=np.empty_like(dry)
    nodes={};sel={};orphans=0;actifs=0;used=set()
    with g.driver.session(default_access_mode=READ_ACCESS,fetch_size=640) as s:
        for i,row in enumerate(s.run(ARCS,id=ident)):
            a,b,t,alt,f,c,act,key,parts=row.values()
            uv[i]=[nodes.setdefault(a,len(nodes)),nodes.setdefault(b,len(nodes))]
            days[i]=t;z[i]=alt;dry[i]=f;snow[i]=c;actifs+=int(act)
            if key in legs:sel[key]=i
            orphans+=sum(m not in segments for m in parts);used.update(parts)
        assert i+1==nb
    secs=time.perf_counter()-tic
    u,v=uv.T
    orig=nodes[p['o']];dst=nodes[p['d']]
    cache={}
    for m in range(12):
        snowy=snow[:,m]>=p['seuil'];ok=~(snowy & (z>=p['col'])) & (u!=dst)
        dur=np.ceil(days[ok]/np.where(snowy[ok],p['facteur'],1)-1e-9).astype('int32')
        exp=np.rint(100*dur*dry[ok,m]).astype('int32')
        cache[m]=u[ok],v[ok],dur,exp
    def front(month,wait):
        # Coût minimal par arrivée exacte sans élaguer les étiquettes d'un mois.
        m=month-1;INF=1000000
        costs=np.full((H+1,len(nodes)),INF,dtype=np.int32);costs[0,orig]=0
        for t in range(H):
            if wait:np.minimum(costs[t+1],costs[t],out=costs[t+1])
            x,y,d,e=cache[(m+t//30)%12]
            feasible=(t+d<=H)&(costs[t,x]<INF)
            np.minimum.at(costs,(t+d[feasible],y[feasible]),costs[t,x[feasible]]+e[feasible])
        best=INF;out=[]
        for t,val in enumerate(costs[:,dst]):
            if val<best:out.append((t,int(val)));best=val
        return out
    solution=g.run("MATCH (x:GeoSolution {scenario_id:$id}) RETURN x.month AS m,x.rank AS r,x.days AS t,x.dry_exposure_days AS e,x.legs AS l,x.departures AS d",id=ident)
    ids={(x['m'],x['r']):x for x in solution}
    coords={}
    for r in g.run(civil.Q_GEOMETRIE,id=ident,legs=sorted(legs)):
        c=coords.setdefault(r['leg'],[]);xy=list(map(list,zip(r['lon'],r['lat'],strict=True)))
        assert not c or c[-1]==xy[0]
        c.extend(xy[1:] if c else xy)
    paths={(f['properties']['mois'],f['properties']['rang']):f['geometry']['coordinates'] for f in lire(D/k/'itineraires.geojson')['features']}
    out=dict(arcs=nb,actifs=actifs,temps_lecture=round(secs,3),segments_absents=orphans,sans_usage=len(segments-used),noeuds=len(nodes),mois={})
    for m in [1,4,7,10]:
        pts=ref['base']['mois'][str(m)]['points']; f=[(x['T'],x['E']) for x in pts]
        t0=time.perf_counter();new=front(m,True);nw=front(m,False)
        keep=dom(f);ok=0;cycles=0;time_cross=0;pauses=[];arr=[]
        for j,x in enumerate(pts):
            db=ids[m,j];node=orig;clock=0;dry_days=0;seen={node};cy=False;line=[]
            good=(db['l']==x['arcs'] and db['d']==x['departs'])
            for leg,t in zip(db['l'],db['d'],strict=True):
                i=sel[leg];mm=(m-1+t//30)%12;alert=snow[i,mm]>=p['seuil']
                good &= bool(node==u[i] and t>=clock and not (alert and z[i]>=p['col']))
                dur=math.ceil(days[i]/(p['facteur'] if alert else 1)-1e-9)
                time_cross+=int((t+dur-1)//30>t//30)
                dry_days+=round(100*dur*dry[i,mm]);clock=t+dur;node=v[i];cy|=node in seen;seen.add(node)
                c=coords[leg];good&=not line or line[-1]==c[0];line.extend(c[1:] if line else c)
            cycles+=int(cy);pauses.append(x['attente'])
            ok+=int(good and node==dst and (clock,dry_days)==f[j]==(db['t'],round(100*db['e'])) and line==paths[m,j])
            if dry_days<=5000:arr.append([clock,dry_days/100,x['attente']])
        out['mois'][m]=dict(oracle_identique=new==f,points=len(f),temoins_et_coordonnees=ok,avec_cycle=cycles,arcs_chevauchant_mois=time_cross,indices_supportes=keep,nb_supportes=len(keep),sans_attente=nw,avec_attente_positive=sum(x>0 for x in pauses),plafond50=arr[:1],temps_oracle=round(time.perf_counter()-t0,3))
    return out
def inventaire():
    r={};save("requetes.json",{**q,'entrees':ARCS,'params':civil.Q_PARAM,'geometries':civil.Q_GEOMETRIE})
    with connect() as g:
        for key,sql in q.items():
            t=time.perf_counter()
            try:
                with g.driver.session(default_access_mode=READ_ACCESS) as s:
                    records=s.run(sql).data()
                r[key]=dict(lignes=records,ms=round((time.perf_counter()-t)*1000,2))
            except Exception as exc:r[key]=dict(erreur=type(exc).__name__,code=getattr(exc,'code',''))
        missing={}
        for a in r['unicite']['lignes']:
            p=a['properties']
            if len(p)!=1:continue
            label=a['labelsOrTypes'][0]
            typ='()-[x:'+label+']->()' if 'RELATIONSHIP' in a['type'] else '(x:'+label+')'
            missing[label]=g.scalar(f"MATCH {typ} WHERE x.{p[0]} IS NULL RETURN count(*)")
        r['sans_identifiants']=missing
        save('base_reelle.json',r)
        print(r['n'],r['r'],len(r['unicite']['lignes']),flush=True)
        out={}
        for k in ('S2','S3','X1','S1'):
            out[k]=recalcul(g,k);save('oracles_geo.json',out);gc.collect()
            print(k,[(m,x['points'],x['temoins_et_coordonnees'],x['oracle_identique']) for m,x in out[k]['mois'].items()],flush=True)
def profils():
    r=lire(E/'base_reelle.json')
    with connect() as g:
        for k,query,params in [('arcs',civil.Q_ARCS,dict(id='GEO-S3',threshold=1,base=True,pass_=2200)),('depart',civil.Q_PARAM,dict(id='GEO-S3',month=1)),('geom',civil.Q_GEOMETRIE,dict(id='GEO-S3',legs=g.run("MATCH (x:GeoSolution {scenario_id:'GEO-S3'}) RETURN x.legs AS legs LIMIT 1")[0]['legs']))]:
            if 'pass_' in params:params['pass']=params.pop('pass_')
            with g.driver.session(default_access_mode=READ_ACCESS) as s:
                records=s.run("PROFILE "+query,params)
                for _ in records:pass
                p=records.consume().profile
                def info(z):
                    return [z.get('operatorType'),z.get("args",{}).get('DbHits'),z.get("args",{}).get('Rows'),[info(c) for c in z.get('children',[])]]
                r['profil_'+k]=info(p)
        save('base_reelle.json',r)
if __name__=='__main__':
    if '--profils' not in sys.argv:inventaire()
    profils()
