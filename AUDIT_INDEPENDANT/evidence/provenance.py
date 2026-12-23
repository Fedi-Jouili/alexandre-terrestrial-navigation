from base_audit import *
import re,collections
import pandas as pd,networkx as nx,pyogrio
def git(*args):
    run=subprocess.run(['git','--no-optional-locks',*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    return run.stdout if run.returncode==0 else None
def hashes():
    rr=[]
    for h,p in re.findall(r'^([a-f0-9]{64})  (\S+)',(R/'experiments/PROTOCOL_v2_SHA256.txt').read_text('utf8'),re.M):
        f=next((d/p for d in (R,R/'experiments',R/'suivi') if (d/p).exists()),None)
        if not f:continue
        def accord(b):
            if not b:return False
            lf=b.replace(b'\r\n',b'\n')
            return any(hashlib.sha256(a).hexdigest()==h for a in (b,lf,lf.replace(b'\n',b'\r\n')))
        b=f.read_bytes()
        if accord(b):continue
        k=f.relative_to(R).as_posix()
        history=(git('log','--format=%H','--all','--',k) or b'').decode().splitlines()
        ok=next((a for a in history if accord(git('show',a+':'+k))),None)
        rr.append(dict(fichier=k,gel=h,actuel=sha(f),HEAD_conforme=accord(git('show','HEAD:'+k)),revisions=len(history),version_retrouvee=ok))
    tab("historique_gel.csv",rr)
    tracked=(git('ls-files') or b'').decode('utf8',errors='replace').splitlines()
    save('diffusion.json',dict(bruts=collections.Counter(p.split('/')[2] for p in tracked if p.startswith('Data/raw/')),geo=[x for x in tracked if x.startswith('Data/processed/geo/')],licence_racine=[p for p in tracked if '/' not in p and p.lower().startswith('licen')],manquants_gel=[x for x in ['Data/metadata/download_log.csv','Data/experimental/networks/manifest.json','experiments/PROTOCOL_geo_SHA256.txt','tools/neo4j_civil.py','results/geo/confirmatoire/comparaison.csv'] if x not in tracked]))
def invent():
    rows=[];graphs=[]
    for p in (R/'Data').rglob('*'):
        if not p.is_file() or p.relative_to(R/'Data').parts[0] in ('raw','processed','metadata'):continue
        k=p.relative_to(R).as_posix()
        d=dict(fichier=k,lecture='empreinte',n='',doublons='',vides='')
        if p.suffix=='.csv':
            x=pd.read_csv(p);d.update(lecture='csv',n=len(x),doublons=x.duplicated().sum(),vides=x.isna().sum().sum())
        if p.suffix=='.json':
            x=lire(p);d.update(lecture='json',n=len(x))
            if '/instances/' in k and 'arcs' in x and 'n' in x:
                G=nx.DiGraph();G.add_nodes_from(range(x['n']));G.add_weighted_edges_from(x['arcs'])
                graphs.append(dict(fichier=k,n=len(G),arcs=G.size(),isolés=len(list(nx.isolates(G))),paires_répétées=len(x['arcs'])-G.size(),connexe=nx.is_weakly_connected(G),atteignable=nx.has_path(G,x['source'],x['target']),cycle=not nx.is_directed_acyclic_graph(G),cout_min=min(v[2] for v in x['arcs'])))
        rows.append(d)
    tab("autres_donnees.csv",rows);tab('graphes_v1.csv',graphs)
    k=R/'Data/processed/geo/routes_antiques.gpkg'
    n=pyogrio.read_dataframe(k,layer='orbis_noeuds')
    a=pyogrio.read_dataframe(k,layer='orbis_aretes')
    n=n[(n.lon==0)&(n.lat==0)]
    bad=a.source.isin(n.id)|a.target.isin(n.id)
    x=pd.read_csv(R/'Data/processed/historical_connections.csv')
    d=dict(zero_zero=len(n),affectes=int(bad.sum()),distance_inferieure_99pct_hors_zero=int(((a.sinuosite<.99)&~bad).sum()),n_v1=len(graphs),cycles=sum(v['cycle'] for v in graphs),coupures=sum(not v['atteignable'] for v in graphs),doublons_histo=x.duplicated().sum().item(),champs=list(x))
    for layer in ('lieux','awmc_barrington'):
        data=pyogrio.read_dataframe(k if layer!='lieux' else k.with_name('lieux_pleiades_zone.gpkg'),layer=layer)
        d[layer]=pd.crosstab(data.region,data.compat_alexandre,dropna=False).to_string()
    save("coherence.json",d)
def carnets():
    rows=[]
    for p in sorted((R/'notebooks').glob('*.ipynb')):
        d=lire(p)
        for j,c in enumerate(d['cells']):
            s=''.join(c['source'])
            if c['cell_type']!='markdown':continue
            if not re.search('biais|d[ée]pend|limite|incerti|attention|pruden|hypoth|donn[ée]es|conclusion|erreur|obsol|corr[ée]lat|interpr|insuff|approx|synth|estimat|[0-9] %',s,re.I):continue
            rows.append(dict(carnet=p.name[:2],cellule=j+1,titre=s.strip().splitlines()[0][:70],mentions=' '.join(sorted(set(re.findall('biais|limite|incerti|pruden|hypoth|conclusion|erreur|obsol|corr.lat|interpr|insuff|approx|synth|estimat',s.lower())))),nombres=' '.join(re.findall(r'\b\d+(?:[.,]\d+)?\s?%?',s))[:160]))
    tab("lectures_carnets.csv",rows)
if __name__=='__main__':
    for fn in [hashes,carnets,invent]:
        try:fn();print(fn.__name__,flush=True)
        except Exception:
            import traceback
            traceback.print_exc()
