"""Périmètre, état Git, analyse AST et carnets. Aucune donnée secrète n'est journalisée."""
from base_audit import *
import re,collections,ast,zipfile,io,tokenize
C=collections.Counter
def git(*a):return subprocess.check_output(['git','--no-optional-locks',*a]).decode('utf-8')
def dedans(p):
    return not any(q in p.lower() for q in ('poster','rapport_final','reports/','rapport_acad','build_report','test_final_report'))
def files():
    for d,dirs,fs in os.walk(R,followlinks=False):
        d=Path(d)
        dirs[:]=[n for n in dirs if n not in ('.git',A.name) and dedans((d/n).relative_to(R).as_posix()+'/') and not (d/n).is_symlink()]
        for n in fs:
            f=d/n
            if not f.is_symlink() and dedans(f.relative_to(R).as_posix()):yield f
def suivi(p):
    return not any(x in p.split('/') for x in ('.venv','.venv-validation','.vscode','.pytest_cache','__pycache__','.ipynb_checkpoints')) and not p.startswith(('archive/','neo4j/data/','neo4j/backups/')) and p!='.env'
def state():
    positions=collections.defaultdict(lambda:[0,0]);index=[];doublons=collections.defaultdict(list)
    for f in files():
        rel=f.relative_to(R).as_posix();siz=f.stat().st_size
        folder=rel.split('/')[0] if '/' in rel else 'racine'
        positions[folder][0]+=1;positions[folder][1]+=siz
        if not suivi(rel):continue
        h=sha(f)
        if siz>=1024:doublons[h].append(rel)
        index.append(dict(chemin=rel,octets=siz,sha256=h))
    return positions,index,[l for l in doublons.values() if len(l)>1]
def code(index):
    rows=[];nb=[];cells=[];tprints=collections.defaultdict(list);methods=collections.defaultdict(list)
    for i in index:
        rel=i['chemin'];p=R/rel
        if rel.startswith("notebooks/") and p.suffix=='.ipynb' and len(p.relative_to(R).parts)==2:
            meta=lire(p);t=[];suites=[];mods=set();vis=0;err=0;ar=0
            for j,c in enumerate(meta["cells"]):
                s=''.join(c['source']);m=c['cell_type']
                if m=='markdown':
                    t.extend(x.strip(' #') for x in s.splitlines() if x.startswith('#'));continue
                if m!='code' or not s.strip():continue
                out=c.get("outputs",[]);suites.append(c['execution_count'])
                err+=sum(x['output_type']=='error' for x in out);vis+=sum(any(k.startswith('image/') for k in x.get('data',{})) for x in out)
                mods.update(re.findall(r'(?m)^(?:from|import) ([\w.]+)',s));ar+=('p.name ==' in s and 'RO' in s)
                cells.append(dict(carnet=p.name[:2],cellule=j+1,ordre=c['execution_count'],sorties=len(out),debut=s.strip().splitlines()[0][:88],indicateurs=' '.join(k for k in ['corr','std','test','groupby','isna','dropna','duplicat','power','seed','connect','assert','save','pd.read','quantile','sensib'] if k in s.lower())))
            nb.append(dict(carnet=p.name,code=len(suites),absentes=suites.count(None),ordre_continu=suites==list(range(1,len(suites)+1)),erreurs=err,images=vis,nom_RO=ar,imports=' '.join(sorted(mods)),sections=' | '.join(t)))
        if p.suffix!='.py' or rel.split('/')[0] not in ['src','tools','tests','dashboard','experiments']:continue
        s=tokenize.open(str(p)).read();tree=ast.parse(s);nodes=list(ast.walk(tree));fn=[n for n in nodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
        ex=[n for n in nodes if isinstance(n,ast.ExceptHandler) and (n.type is None or ast.unparse(n.type)=='Exception')]
        for n in fn:
            if n.end_lineno-n.lineno>=8:tprints[hashlib.sha256(ast.dump(ast.Module(n.body,[])).encode()).hexdigest()].append(f"{rel}:{n.lineno} {n.name}")
        for n in nodes:
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('button','slider','selectbox','multiselect','checkbox','radio','download_button','number_input','form_submit_button','toggle','select_slider','text_input','tabs','date_input','pills','segmented_control') and rel.startswith(('dashboard/pages/','dashboard/components/','dashboard/app.')):
                methods[rel].append([n.lineno,n.func.attr,ast.unparse(n.args[0])[:95] if n.args else ''])
        rows.append(dict(chemin=rel,lignes=len(s.splitlines()),fonctions=len(fn),avec_retour_type=sum(bool(x.returns) for x in fn),documentees=sum(bool(ast.get_docstring(x)) for x in fn),maximum=max([0]+[x.end_lineno-x.lineno+1 for x in fn]),exceptions=' '.join(str(x.lineno) for x in ex),pass_silencieux=' '.join(str(x.lineno) for x in ex if len(x.body)==1 and isinstance(x.body[0],ast.Pass)),assertions=sum(isinstance(x,ast.Assert) for x in nodes),tests_sans_assert=' '.join(str(x.lineno) for x in fn if x.name.startswith('test_') and not any(isinstance(n,ast.Assert) for n in ast.walk(x))),nom_RO='p.name ==' in s and '"RO"' in s))
    tab('code.csv',rows);tab('carnets.csv',sorted(nb,key=lambda x:x['carnet']));tab('cellules.csv',cells)
    save('doublons_fonctions.json',[v for v in tprints.values() if len(v)>1]);save("controles_declares.json",methods)
def securite(index):
    tracked={p for p in git('ls-files','-z').split('\0') if p and dedans(p)}
    non_suivis={p for p in git('ls-files','-z','--others','--exclude-standard').split('\0') if p and not p.startswith(A.name+'/') and dedans(p)}
    import zipfile
    patterns={'cle_privee':rb'-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----','tokens':rb'(?:gh[pousr]_[0-9A-Za-z]{32,}|github_pat_[0-9a-zA-Z_]{40,}|AKIA[0-9A-Z]{16}|sk-[0-9A-Za-z_-]{42,})','url_auth':rb'(?:bolt|neo4j|https?)://[^/\s:@]{1,40}:[^/\s@]{6,80}@','poste':rb'(?i)[a-z]:[\\/]+Users[\\/]+[^/\\\s]+[\\/]'}
    from src.graphs.neo4j_client import load_settings
    secret=load_settings()['NEO4J_PASSWORD'].encode()
    def scan(data):
        return [k for k,q in patterns.items() if re.search(q,data)]+(['secret_actif'] if secret in data else [])
    hits=[];gros=[];excluded=[]
    for f in index:
        p=f['chemin']
        if p not in tracked|non_suivis:continue
        if f['octets']>=20_000_000:gros.append(p)
        if (R/p).suffix.lower() in ('.png','.jpg','.pdf','.tif','.zip','.gz','.gpkg','.parquet'):continue
        found=scan((R/p).read_bytes())
        if found:hits.append((p,found))
    z=R/'archive/diffusion/RO_sources.zip'
    with zipfile.ZipFile(z) as a:
        mp=json.loads(a.read('RO/MANIFESTE.json'))
        zz=[k for k in a.namelist() if dedans(k)]
        erreurs=[k for k in zz if k!='RO/MANIFESTE.json' and hashlib.sha256(a.read(k)).hexdigest()!=mp.get(k[3:])]
        differs=[k for k in zz if k!='RO/MANIFESTE.json' and (R/k[3:]).is_file() and sha(R/k[3:])!=mp.get(k[3:])]
        findings={k:scan(a.read(k)) for k in zz}
        absents=[p for p in ['Data/metadata/download_log.csv','Data/raw/pleiades_gis_data.zip','Data/processed/geo/observations_antiques.csv','results/geo/confirmatoire/S3/entrees.json.gz','Data/experimental/networks/manifest.json','results/geo/confirmatoire/comparaison.csv','notebooks/17_Optimisation_geographique_civile.ipynb','neo4j/validation/civil.json'] if "RO/"+p not in zz]
    save('git.json',dict(HEAD=git('rev-parse','HEAD').strip(),suivis=len(tracked),candidats=len(non_suivis),bruts_suivis=sum(k.startswith('Data/raw/') for k in tracked),traites_suivis=sum(k.startswith('Data/processed/') for k in tracked),gros=gros,signaux=hits,sensibles=[k for k in tracked|non_suivis if k.endswith(('.env','.dump','.key','.pem','.pfx')) or 'worldclim_points' in k or 'wc2.1_' in k],historique_env=bool(git('log','--all','--format=%H','--','.env')),archive=dict(manifeste_hors_exclusion=len(zz)-1,non_conformes=erreurs,differences=differs,alertes={k:v for k,v in findings.items() if v},absents=absents)))
if __name__=='__main__':
    positions,index,doubles=state()
    if 'fin' in sys.argv:
        with (E/'empreintes.csv').open(encoding='utf-8-sig') as h:old={x['chemin']:x['sha256'] for x in csv.DictReader(h)}
        now={x['chemin']:x['sha256'] for x in index}
        save("fin_reprise.json" if "reprise" in sys.argv else "fin.json",dict(modifies=[k for k in now.keys()&old.keys() if now[k]!=old[k]],apparus=sorted(now.keys()-old.keys()),disparus=sorted(old.keys()-now.keys())))
    else:
        tab('empreintes.csv',index);save('inventaire.json',dict(volumes=positions,fichiers_empreintes=len(index),doublons=doubles))
        code(index);securite(index)
        print('Fichiers',len(index),len(doubles),'groupes identiques hors caches')
