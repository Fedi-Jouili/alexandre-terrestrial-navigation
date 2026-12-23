"""Voisinage terrestre expérimental. Aucune dépendance à un couple origine–destination."""
from collections import defaultdict
import numpy as np
from scipy.ndimage import label
from scipy.spatial import QhullError
from src.geonet import reseau as rs, relief as rel


def etiqueter(L,gc):
    terre=gc['masques']['terre']
    labels,_=label(terre,structure=np.ones((3,3),dtype=int))
    return [int(labels[rel.maille_terre(gc,r.lon,r.lat)]) for r in L.itertuples()]


def petits_groupes(P,k):
    """Voisinage et arbre de Kruskal lorsque la triangulation est indéfinie."""
    n=len(P)
    lon=P.lon.to_numpy()
    lat=P.lat.to_numpy()
    xy=np.c_[lon*np.cos(np.radians(lat.mean())),lat]
    out=set()
    for i in range(n):
        dist=((xy-xy[i])**2).sum(axis=1)
        for j in sorted((j for j in range(n) if j!=i),key=lambda j:(dist[j],j))[:k]:
            out.add(tuple(sorted((i,j))))
    parent=list(range(n))
    def racine(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    paires=sorted((float(rel.haversine(lon[i],lat[i],lon[j],lat[j])),i,j)
                   for i in range(n) for j in range(i+1,n))
    for _,i,j in paires:
        u,v=racine(i),racine(j)
        if u!=v:
            parent[u]=v
            out.add((i,j))
    return out


def paires(L,k,rayon):
    if len(L)<2:
        return set()
    # Qhull accepte des points coïncidents si le groupe reste de rang deux.
    # Conserver alors la triangulation du groupe et filtrer les auto-paires.
    if len(L)>=3:
        try:
            return {(int(i),int(j)) for i,js in rs.voisinage(L,k,rayon).items() for j in js if i!=j}
        except QhullError:
            pass
    return petits_groupes(L,k)


def voisinage_terrestre(L,groupes,k=4,rayon=200.):
    if len(L)!=len(groupes) or k<1 or rayon<=0:
        raise ValueError('Paramètres de voisinage incohérents')
    sous_groupes=defaultdict(list)
    for i,g in enumerate(groupes):
        if g>0:
            sous_groupes[g].append(i)
    out=set()
    for ids in sous_groupes.values():
        sub=L.iloc[ids].reset_index(drop=True)
        out.update((ids[i],ids[j]) for i,j in paires(sub,k,rayon))
    return out


def liaisons(a,b,profil,gc,gue=3.):
    """Accès aux deux centres et profil directionnel comme dans le générateur historique."""
    if profil is None or profil['km']<=0:
        return []
    pts=[(a.lon,a.lat),*profil['coords'],(b.lon,b.lat)]
    grille=gc['grille']
    pr=rel.profil(pts,grille)
    eau=[gc['masques']['fleuve'][rel.maille(grille,*p)] for p in pr['coords']]
    aller=sum(not u and v for u,v in zip(eau,eau[1:]))
    retour=sum(u and not v for u,v in zip(eau,eau[1:]))
    lignes=[]
    for sens,u,v,nb in [('aller',a,b,aller),('retour',b,a,retour)]:
        rev=sens=='retour'
        lignes.append(dict(de=u.node_id,vers=v.node_id,classe='hypothétique',sous_classe='',
              statut_liaison='hypothétique',code_periode='',source='corridor terrestre C2 sans attestation',
              km=pr['km'],alt_max=pr['alt_max'],montee_m=pr['descente_m' if rev else 'montee_m'],
              descente_m=pr['montee_m' if rev else 'descente_m'],h_pied=pr['h_'+sens],gue_h=float(gue*nb),
              coords=pr['coords'][::-1] if rev else pr['coords']))
    return lignes
