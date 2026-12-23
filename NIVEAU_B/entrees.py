"""Reconstituer les positions d'échantillonnage et tester les cellules POWER manquantes."""
from etat_b import B, R, lire, sha
import csv, gzip, json, math, sys
from functools import lru_cache

import numpy as np
import pandas as pd
from tools.neo4j_civil import distance, charger_entrees

CONF=R/"results/geo/confirmatoire"
CODES=('S2','X1','S3','S1')
MOIS=(1,4,7,10)
FICHIER=B/"00_Protocole_B1_B2.md"


def protocole():
    assert sha(FICHIER)==lire(B/'etat_initial.json')['empreintes']['NIVEAU_B/00_Protocole_B1_B2.md']


def csv_ecrire(nom,lignes):
    with (B/nom).open('w',newline='',encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def charge(code):
    r=lire(CONF/code/'resultats.json')
    brut=charger_entrees(CONF/code/'entrees.json.gz')
    et,frac=brut['et'],brut['fractions']
    a=et['arcs']
    avant=distance(a,r['o'])
    apres=distance(a,r['d'],True)
    possibles=[x for x in a if avant.get(x['de'],9999)+x['jours']+apres.get(x['vers'],9999)<=r['horizon']]
    return r,possibles or a,frac,et['zones'],apres


def index_alt(zones):
    df=pd.read_parquet(R/'Data/processed/geo/climat_power_grille.parquet')
    sn=df[df.variable=='PRECSNOLAND']
    absents=sn[sn.valeur.isna()][['lon','lat']].drop_duplicates().to_numpy()
    assert len(absents)==20 and len(zones)==221
    xy=np.array([(z['lon'],z['lat']) for z in zones])
    assert len(set(map(tuple,np.vstack([xy,absents]))))==241
    neige=np.array([sum(z['neige']) for z in zones])
    @lru_cache(maxsize=300000)
    def nearest(x,y):
        cos=np.cos(np.radians(y))
        def dist(a):
            return (a[:,0]-x)**2*cos**2+(a[:,1]-y)**2
        d=dist(xy)
        i=int(d.argmin())
        m=dist(absents)
        j=int(m.argmin())
        if m[j]>=d[i]:
            return i,i,None
        d[i]=np.inf
        k=int(d.argmin())
        def km(p,q):
            x1,y1,x2,y2=map(math.radians,(*p,*q))
            return 12742*math.asin(min(1, math.sqrt(math.sin((y2-y1)/2)**2+math.cos(y1)*math.cos(y2)*math.sin((x2-x1)/2)**2)))
        return i,k,(j,km(absents[j],xy[i]),km(xy[i],xy[k]))
    def affecter(coords):
        pts=coords[::max(1,len(coords)//20)]+[coords[-1]]
        series=[nearest(x,y) for x,y in pts]
        i=max((v[0] for v in series),key=lambda x:neige[x])
        k=max((v[1] for v in series),key=lambda x:neige[x])
        manques=[v[2] for v in series if v[2] is not None]
        return zones[i],zones[k],manques,len(pts)
    return affecter


def extraire(code):
    r,arcs,frac,zones,retour=charge(code)
    affecter=index_alt(zones)
    with gzip.open(CONF/code/'reseau.json.gz','rt',encoding="utf8") as f:
        liens=json.load(f)['liens']
    lignes=[]
    for a in arcs:
        coords=[]
        for j in a["liens"]:
            pts=liens[j]['coords']
            coords.extend(pts[1:] if coords else pts)
        z,z2,miss,n=affecter(coords)
        assert z["zone_id"]==a["zone_id"],(code,a["leg_id"],z['zone_id'],a['zone_id'])
        def ferme(zone,alt):
            return {i+1 for i,x in enumerate(zone['neige']) if x>=1 and alt>=2200}
        alt=a["alt_max"]
        base=ferme(z,alt)
        lignes.append(dict(code=code,arc=a["leg_id"],heures=a['heures'],jours=a['jours'],
                     ecart_h=round(a['heures']-7*a['jours'],2),altitude=alt,
                     maille=z["zone_id"],variante=z2["zone_id"],positions=n,imputees=len(miss),
                     distance_absente_complete_km=round(max((p[1] for p in miss),default=0),3),
                     distance_entre_stations_km=round(max((p[2] for p in miss),default=0),3),
                     mois_fermes=len(base),fermetures_modifiees=len(base^ferme(z2,alt)),
                     fermetures_moins400=len(base^ferme(z,alt-400)),fermetures_plus400=len(base^ferme(z,alt+400))))
    csv_ecrire('mailles_'+code+'.csv',lignes)
    print(code,len(lignes),'étapes, touchées',sum(x['imputees']>0 for x in lignes),'changées',sum(x['maille']!=x['variante'] for x in lignes),flush=True)


if __name__=='__main__':
    protocole()
    for c in sys.argv[1:] or CODES:
        extraire(c)
