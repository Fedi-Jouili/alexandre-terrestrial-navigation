"""Mesures de requêtes en lecture seule sur copie isolée. Les octets sont seulement comptés."""
import hashlib, json, time, sys, gc
from unittest.mock import patch
from clone import B,R,ecrire,clone,connect,journal
from entrees import csv_ecrire
from src.graphs import civil
from neo4j._sync.io._bolt._bolt_socket import BoltSocket

SOURCE=civil.Q_ARCS
INDEX=SOURCE.replace('MATCH (c:ClimateCell','USING INDEX r:GEO_STEP(scenario,leg)\nWHERE r.leg IS NOT NULL\nMATCH (c:ClimateCell')


def plan(p):
    yield (p['operatorType'],p['args'].get('DbHits',0),p['args'].get('Rows',0))
    for c in p.get('children',[]):
        yield from plan(c)


def mesure(g,code,requete,phase):
    compteur=0
    recv=BoltSocket.recv_into
    def compter(sock,*args,**kwargs):
        nonlocal compteur
        n=recv(sock,*args,**kwargs)
        compteur+=n
        return n
    params={'id':'GEO-'+code,'threshold':1.,'pass':2200.,'base':True}
    with g.driver.session(database=g.database) as session:
        liste=[]
        with patch.object(BoltSocket,'recv_into',compter):
            tic=time.perf_counter()
            res=session.run('PROFILE '+requete,params)
            for row in res:
                liste.append(row.values())
            summary=res.consume()
            duree=time.perf_counter()-tic
        assert compteur>0
        prof=list(plan(summary.profile))
        digest=hashlib.sha256()
        for x in sorted(liste,key=lambda v:v[2]):
            digest.update(json.dumps(x,separators=(',',':')).encode())
        return dict(code=code,phase=phase,lignes=len(liste),octets_bolt=compteur,secondes=round(duree,5),
                    lectures=sum(r[1] for r in prof),sha256=digest.hexdigest(),plan=json.dumps(prof))


if __name__=='__main__':
    mesures=[]
    with clone('profil') as start:
        for i,code in enumerate(('S3','S2','X1','S1')):
            candidats=[('indice',INDEX),('initial',SOURCE)]
            for nom,q in (candidats if i%2==0 else candidats[::-1]):
                cid=start()
                with connect() as g:
                    g.scalar('RETURN 1')
                    for ph in ['froid','chaud1','chaud2','chaud3']:
                        x=dict(methode=nom,**mesure(g,code,q,ph))
                        assert all(l['sha256']==x['sha256'] for l in mesures if l['code']==code)
                        mesures.append(x)
                        csv_ecrire('profils.csv',mesures)
                        print(code,nom,ph,x['lectures'],x['secondes'],x['octets_bolt'],flush=True)
            gc.collect()
        journal('profils',len(mesures))
