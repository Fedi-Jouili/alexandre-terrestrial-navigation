"""C3. Reconstruire les menus historiques, longueurs et pixels de chaque étape."""
import gc
import gzip
import io
import json
from zipfile import ZipFile
from commun import B, CODES, CONF, MOIS, lire, table, tableau, verifier
from src.geonet.bicritere import WC
from src.geonet.relief import haversine
from tools.neo4j_civil import charger_entrees
from PIL import Image
import numpy as np
from scipy.sparse import csr_matrix


def raster():
    def lire_image(v,m):
        with ZipFile(WC/f'wc2.1_10m_{v}.zip') as z:
            with Image.open(io.BytesIO(z.read(f'wc2.1_10m_{v}_{m:02d}.tif'))) as im:
                nod=np.float32(str(im.tag_v2.get(42113)).strip('\x00 '))
                a=np.asarray(im,dtype=np.float32)
                return np.where((a==nod)|(a< -1e30),np.nan,a)
    w=np.empty((12,1080,2160),dtype=np.float32)
    for m in range(1,13):
        w[m-1]=lire_image('prec',m)-(lire_image('tmin',m)+lire_image('tmax',m))
    return w


def mailles(coords,marge):
    c=np.asarray(coords,float)
    if len(c)<2:
        c=np.vstack([c,c])
    mid=(c[1:]+c[:-1])/2
    w=haversine(c[:-1,0],c[:-1,1],c[1:,0],c[1:,1])
    if w.sum()<=0:
        w=np.ones(len(mid))
    row=np.clip(((90-mid[:,1])/(1/6)).astype(int),0,1079)
    col=np.clip(((mid[:,0]+180)/(1/6)).astype(int),0,2159)
    vals=marge[:,row,col]
    ok=np.isfinite(vals).all(axis=0)
    assert w[ok].sum()>0
    fr=((vals<0).astype(np.float32)[:,ok]@w[ok]/w[ok].sum()).clip(0,1)
    return row[ok],col[ok],w[ok]/w[ok].sum(),fr,float(w[~ok].sum()/w.sum())


def arcs_utilises(code,ids,marge):
    raw=charger_entrees(CONF/code/'entrees.json.gz')
    arcs={a['leg_id']:a['liens'] for a in raw['et']['arcs'] if a['leg_id'] in ids}
    fractions={k:raw['fractions'][k] for k in ids}
    del raw
    assert len(arcs)==len(ids)
    with gzip.open(CONF/code/'reseau.json.gz','rt',encoding='utf8') as f:
        liens=json.load(f)['liens']
    out={}
    for leg,indices in arcs.items():
        coords=[]
        for i in indices:
            pts=liens[i]['coords']
            coords.extend(pts[1:] if coords else pts)
        out[leg]=mailles(coords,marge)
        np.testing.assert_allclose(out[leg][3],fractions[leg],atol=1e-12,rtol=0)
    return out


def exposition(menu,sec):
    parts=np.clip(menu['parts']@sec,0.,1.)
    return (menu['sommes']@np.rint(100*menu['durees'][:,None]*parts)).astype(np.int64)


def reconstruire():
    verifier()
    marge=raster()
    rows=table(B/'etapes_v1.csv')
    index={(x['code'],int(x['mois']),int(x['rang']),int(x['etape'])):x for x in rows}
    assert len(rows)==len(index)
    offres=[]
    horizons={}
    catalogues={}
    pixels={}
    durees,option,poids,ii,jj=[],[],[],[],[]
    nb_arcs=0
    for code in CODES:
        ref=lire(CONF/code/'resultats.json')
        horizons[code]=ref['horizon']
        pts={m:ref['base']['mois'][str(m)]['points'] for m in MOIS}
        ids={a for ps in pts.values() for p in ps for a in p['arcs']}
        arcs=arcs_utilises(code,ids,marge) if ids else {}
        nb_arcs+=len(arcs)
        for m in MOIS:
            catalogues[code,m]=[]
            for rang,p in enumerate(pts[m]):
                n=len(offres)
                catalogues[code,m].append(n)
                prev=total=exp=0
                manques=[]
                for i,(a,t) in enumerate(zip(p['arcs'],p['departs'],strict=True),1):
                    x=index.pop((code,m,rang,i))
                    assert x['arc']==a and int(x['depart'])==t and t>=prev
                    d=int(x['duree'])
                    k=(m-1+t//30)%12
                    r,c,w,fr,manque=arcs[a]
                    manques.append(manque)
                    for y,b,v in zip(r,c,w,strict=True):
                        cle=(int(y),int(b),k)
                        jj.append(pixels.setdefault(cle,len(pixels)))
                        ii.append(len(durees))
                        poids.append(v)
                    durees.append(d)
                    option.append(n)
                    prev=t+d
                    total+=d
                    exp+=round(100*d*float(fr[k]))
                assert (prev,exp,prev-total)==(p['T'],p['E'],p['attente'])
                offres.append(dict(code=code,mois=m,rang=rang,T=prev,E=exp,attente=prev-total,
                    etapes=len(p['arcs']),part_non_couverte_max=max(manques)))
            assert all(p['T']<q['T'] for p,q in zip(pts[m],pts[m][1:]))
        print(code,len(arcs),'étapes distinctes,',sum(map(len,pts.values())),'options',flush=True)
        del arcs
        gc.collect()
    assert not index and len(offres)==87 and len(catalogues)==16
    parts=csr_matrix((poids,(ii,jj)),shape=(len(durees),len(pixels)))
    np.testing.assert_allclose(np.asarray(parts.sum(axis=1)),1.,atol=1e-12,rtol=0)
    sommes=csr_matrix((np.ones(len(option)),(option,np.arange(len(option)))),shape=(len(offres),len(option)))
    r,c,k=np.array(list(pixels)).T
    menu=dict(offres=offres,horizons=horizons,catalogues=catalogues,parts=parts,sommes=sommes,
            durees=np.asarray(durees),lon=-180+(c+.5)/6,lat=90-(r+.5)/6,mois=k,
            marges=marge[k,r,c].astype(float),arcs=nb_arcs)
    base=exposition(menu,(menu['marges']<0)[:,None])[:,0]
    np.testing.assert_array_equal(base,[o['E'] for o in offres])
    tableau('verification_parcours.csv',offres)
    return menu


if __name__=='__main__':
    print(reconstruire()['parts'].shape)
