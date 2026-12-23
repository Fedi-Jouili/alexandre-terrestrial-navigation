"""C3. Validation croisée spatiale des marges de deux produits climatiques."""
from commun import R, verifier, tableau, ecrire
import numpy as np
import pandas as pd

ZONES=('ouest','centre','est')


def region(lon):
    return np.searchsorted([40.,55.],lon,side='right')


def apprentissage(lon,z):
    return (lon>=42, (lon<=38)|(lon>=57), lon<=53)[z]


def chiffres(w,p,c):
    return dict(n=len(w),mae_avant=float(np.mean(np.abs(w-p))),mae_apres=float(np.mean(np.abs(c-p))),
                desaccords_avant=int(((w<0)!=(p<0)).sum()),desaccords_apres=int(((c<0)!=(p<0)).sum()))


def ajuster(d):
    lon=d.lon.to_numpy()
    zones=region(lon)
    mois=d.mois.to_numpy()
    w=(d.prec-(d.tmin+d.tmax)).to_numpy()
    p=(d.PRECTOTCORR*30.4-2*d.T2M).to_numpy()
    recale=np.full(len(d),np.nan)
    bornes=np.empty((3,12,3))
    lignes=[]
    synthese={}
    for z,nom in enumerate(ZONES):
        train=apprentissage(lon,z)
        test=zones==z
        assert not (train&test).any()
        for m in range(1,13):
            u=train&(mois==m)
            v=test&(mois==m)
            assert u.any() and v.any() and np.isnan(recale[v]).all()
            q=np.quantile((p-w)[u],[.05,.5,.95],method='linear')
            bornes[z,m-1]=q
            recale[v]=w[v]+q[1]
            lignes.append(dict(zone=nom,mois=m,apprentissage=int(u.sum()),
                tampon=int(((mois==m)&~train&~test).sum()),q05=q[0],mediane=q[1],q95=q[2],
                **chiffres(w[v],p[v],recale[v])))
        synthese[nom]=chiffres(w[test],p[test],recale[test])
    assert np.isfinite(recale).all()
    synthese['ensemble']=chiffres(w,p,recale)
    return bornes,lignes,synthese


def calculer():
    verifier()
    racine=R/'Data/processed/geo'
    sources=[pd.read_parquet(racine/('climat_'+s+'.parquet')) for s in ('power_grille','worldclim_points')]
    d=pd.concat(sources).pivot(index=['lon','lat','mois'],columns='variable',values='valeur').reset_index()
    utilisables=d.dropna(subset=['PRECTOTCORR','T2M','tmin','tmax','prec'])
    assert utilisables.groupby(['lon','lat']).size().eq(12).all()
    bornes,rows,stats=ajuster(utilisables)
    infos=dict(positions=len(d[['lon','lat']].drop_duplicates()),retenues=len(utilisables)//12,
        periodes=[sorted(s.periode.unique().tolist()) for s in sources],validation=stats)
    tableau('plis_climat.csv',rows)
    ecrire('hors_zone.json',infos)
    print(infos,flush=True)
    return bornes


if __name__=='__main__':
    calculer()
