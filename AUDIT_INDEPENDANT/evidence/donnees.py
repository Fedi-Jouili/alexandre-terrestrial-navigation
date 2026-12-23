from base_audit import *
import pandas as pd,numpy as np,zipfile,gzip,collections,sqlite3,calendar,statistics,math
from PIL import Image
import pyogrio
from src.geodata import metrologie
from tools.verifier_ro import verifier_protocoles
D=R/'Data';P=D/'processed/geo'
def bruts():
    docs=list(csv.DictReader((D/'metadata/download_log.csv').open('r',encoding='utf-8-sig')))
    log=collections.defaultdict(list)
    for a in docs:
        if a['sha256']:log[a['local_path'].replace('\\','/')].append(a['sha256'])
    fp={r['chemin']:r['sha256'] for r in csv.DictReader((E/'empreintes.csv').open('r',encoding='utf-8-sig'))}
    rows=[];prof=[];gis=[];errors=[]
    for k,h in fp.items():
        if not k.startswith(('Data/raw/','Data/processed/','Data/metadata/')):continue
        p=R/k;ex=p.suffix.lower()
        r=dict(fichier=k,octets=p.stat().st_size,journal='hors brut' if not k.startswith('Data/raw/') else 'absent' if k not in log else 'dernier SHA' if h==log[k][-1] else 'ancien' if h in log[k] else 'différent',verification="empreinte",n='',doublons='',vides='')
        rows.append(r)
        try:
            if ex=='.zip':
                with zipfile.ZipFile(p) as z:
                    r['n']=len(z.filelist);assert z.testzip() is None;r['verification']='CRC'
            if ex=='.gz':
                with gzip.open(p,'rb') as f:
                    while f.read(2**20):pass
                r['verification']='gzip CRC'
            if ex in ['.tif','.jpg','.png']:
                with Image.open(p) as im:
                    r["n"]=str(im.size)
                    if ex=='.tif':
                        gis.append(dict(fichier=k,couche='raster',crs=str(im.tag_v2.get(34735))[:220],n=str(im.size),emprise=str(im.tag_v2.get(33922)),infos=str(im.tag_v2.get(33550)),invalides=''))
                    im.verify()
                r['verification']='Pillow'
            if ex in ('.json','.geojson') and p.stat().st_size<30e6:
                o=lire(p);r['n']=len(o) if isinstance(o,(list,dict)) else 1;r['verification']='JSON'
            if ex=='.gpkg':
                with sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
                r['verification']='sqlite & couches'
                for layer,typ in pyogrio.list_layers(p):
                    info=pyogrio.read_info(p,layer=layer)
                    data=pyogrio.read_dataframe(p,layer=layer)
                    gis.append(dict(fichier=k,couche=layer,crs=info.get('crs'),n=len(data),emprise=str(info['total_bounds']),infos=typ,invalides=int((~data.is_valid).sum()) if hasattr(data,'geometry') else ''))
                    for col in ('region','statut','compat_alexandre','majeure','trace_connu'):
                        if col in data:prof.append(dict(fichier=k,champ=layer+'/'+col,n=len(data),manquants=int(data[col].isna().sum()),distincts=data[col].nunique(),min='',max='',repartition=str(data[col].value_counts().to_dict())[:350]))
            if ex in ('.csv','.parquet','.xlsx'):
                a=pd.read_csv(p,low_memory=False) if ex=='.csv' else pd.read_excel(p) if ex=='.xlsx' else pd.read_parquet(p)
                r.update(n=len(a),verification='table',vides=int(a.isna().sum().sum()))
                try:r['doublons']=int(a.duplicated().sum())
                except TypeError:r['doublons']=int(a.astype(str).duplicated().sum())
                for k2,v in a.items():
                    num=pd.api.types.is_numeric_dtype(v)
                    prof.append(dict(fichier=k,champ=k2,n=len(v),manquants=int(v.isna().sum()),distincts=v.astype(str).nunique(),min=v.min() if num else '',max=v.max() if num else '',repartition=''))
        except Exception as exc:
            r['verification']='limite '+type(exc).__name__;errors.append((k,type(exc).__name__))
    tab('fichiers_donnees.csv',rows);tab('champs.csv',prof);tab('spatial.csv',gis)
    return dict(n=len(rows),verification=collections.Counter(x['verification'] for x in rows),journal=collections.Counter(x['journal'] for x in rows),hors_log=[x['fichier'] for x in rows if x['journal'] not in ['hors brut','dernier SHA']],limites=errors,entrees_journal=len(docs),sans_fichier=[k for k in log if k not in fp][:30])
def eda():
    r={}
    a=pd.read_parquet(P/'climat_power_grille.parquet')
    b=pd.read_parquet(P/'climat_worldclim_points.parquet')
    c=pd.concat([a,b]).pivot(index=['lon','lat','mois'],columns='variable',values='valeur')
    r['climat']=c.describe().to_dict()
    for k,x,y in [('temp',c.T2M,(c.tmin+c.tmax)/2),('prec',c.PRECTOTCORR*c.index.get_level_values('mois').map(lambda i:calendar.monthrange(2001,int(i))[1]),c.prec)]:
        z=(x-y).dropna()
        gr=z.groupby(level=[0,1]).mean()
        r[k]=dict(n=len(z),pearson=x.corr(y),biais=z.mean(),mae=z.abs().mean(),rmse=np.sqrt(z.pow(2).mean()),q05=z.quantile(.05),q95=z.quantile(.95),n_cellules=len(gr),quantiles_biais_cellules=gr.quantile([.05,.5,.95]).to_dict())
    d=pd.read_csv(P/'mnt_gmted_vs_copernicus.csv')
    r['relief']=d.groupby('region').agg({'rmse_m':['min','max','median','count'],'biais_m':['min','max'],'max3s_moins_gmted1min_p90_m':['min','max']}).to_string()
    r['sources']=pd.read_csv(D/'metadata/sources.csv').groupby(['lot','decision'],dropna=False).size().to_string()
    obs=pd.read_csv(P/'observations_antiques.csv')
    r['observations']=obs[['obs_id','auteur','citation','extrait_verifie','extrait_grc_verifie']].to_dict('records')
    r["verif_empreintes_textes"]={typ:[(str(v.obs_id),sha(R/str(v['fichier_'+typ]))==v['sha256_'+typ] if (R/str(v['fichier_'+typ])).is_file() else None) for _,v in obs.iterrows()] for typ in ['original','traduction']}
    r['metrologie']=[{k:v for k,v in x.items() if k not in ('citation','contexte')} for x in metrologie.verifier()]
    return r
if __name__=='__main__':
    save('gels.json',verifier_protocoles())
    r={'fichiers':bruts()}
    save("donnees.json",r);print(str(r)[:700])
    r.update(eda());save("donnees.json",r);print(r['temp'],r['prec'])
