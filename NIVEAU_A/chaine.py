"""Intégration sur des volumes isolés. Reprise des contrôles de l’audit."""
from base_niveau import *
import secrets,socket,gc,logging
from src.graphs.neo4j_client import connect
from tools import neo4j_import as imp,neo4j_civil as nc
from src.geodata import neo4j_geo as geo
from src.logistics import coupling as cp,networks as nw
from src.graphs import civil
logging.getLogger('neo4j').setLevel(logging.CRITICAL)
r={}
def step(k,x):
    r[k]=x;save("validation_tests.json" if "tests-seuls" in sys.argv else "validation_interface.json" if "interface-seule" in sys.argv else "chaine.json",r);print(k,str(x)[:175],flush=True)
def wait():
    for _ in range(130):
        try:
            with connect(timeout=3) as g:return g.status()
        except Exception:time.sleep(2)
    raise TimeoutError("Démarrage de la base de contrôle")
def docker(*a,env=None):
    return paquet(['docker',*a],env=env)
def invent(g):
    info=dict(g.status());info.pop('uri',None)
    return [info,nc.inventaire(g),g.scalar('SHOW CONSTRAINTS YIELD name RETURN count(*)')]
def snap(g):
    vals=[]
    for n in nw.manifeste():
        d=cp.charger(n["net_id"],"C",g.driver)[2]
        vals.append(d)
    return hashlib.sha256(json.dumps(vals,sort_keys=True,default=str).encode()).hexdigest()
def socle(g):
    t=time.monotonic()
    for f in (imp.kg.import_all,imp.av.import_neo4j,imp.av2.import_neo4j,imp.lkg.import_neo4j,nw.import_neo4j):
        f(g.driver)
    return round(time.monotonic()-t,2)
def importer(g,num):
    step("socle_s_"+str(num),socle(g))
    step("avant_geo_"+str(num),invent(g))
    t=time.monotonic()
    for q in nc.DDL:g.run(q)
    geo.importer(g.driver,nc.tables())
    for k in civil.CODES:
        step('import_'+str(num)+k,nc.importer_reseau(g,k,gel))
        gc.collect()
    step('import_geo_s_'+str(num),round(time.monotonic()-t,2))
    return invent(g)
def delta(g):
    # Comparaison intra-système et réversibilité sur le clone
    before=snap(g)
    x=cp.experience_dynamique(g.driver)
    step("contrainte_dynamique",x)
    assert before==snap(g)
    # Perturbation transactionnelle d'une contrainte lue par la requête du solveur et restauration exacte.
    old=g.scalar("MATCH (p:GeoParameters {uid:'GEO-S3'}) RETURN p.horizon")
    def evaluer():
        v=civil.resoudre(g,'S3',7)
        return [v['param']['horizon'],v['statut'],v['dijkstra'],len(v['points'])]
    out=[evaluer()]
    try:
        g.run("MATCH (p:GeoParameters {uid:'GEO-S3'}) SET p.horizon=4")
        out.append(evaluer())
    finally:g.run("MATCH (p:GeoParameters {uid:'GEO-S3'}) SET p.horizon=$old",old=old)
    out.append(evaluer())
    step("S3_juillet_horizon",out);assert out[0]==out[-1]

IMAGE = "neo4j:5.26.35-community"
DASH = "ro-alexandre-dashboard:1.1"


def serveur(volume, nom, env):
    cid = docker('run','-d','--rm','--pull','never','--name',nom,'--label','ro.niveau=a',
        '-v',volume+':/data','-p','127.0.0.1::7687','-p','127.0.0.1::8501','-e','NEO4J_AUTH',
        '-e','NEO4J_server_memory_heap_initial__size=192m','-e','NEO4J_server_memory_heap_max__size=512m',
        '-e','NEO4J_server_memory_pagecache_size=96m','-e','NEO4J_dbms_usage__report_enabled=false',
        IMAGE,env=env)
    port=docker('port',cid,'7687/tcp').split(':')[-1]
    assert port.isdigit() and port != '7687'
    os.environ.update(NEO4J_URI='bolt://127.0.0.1:'+port,NEO4J_USER='neo4j',NEO4J_PASSWORD=pw)
    return cid


def transfert(volume, operation):
    dump = operation == 'dump'
    args = ['docker', 'run','--rm','--pull','never','-v',volume+':/data','--mount',
            'type=bind,source='+str(sauve)+',target=/copies',IMAGE,'neo4j-admin','database',
            operation,'neo4j','--to-path=/copies' if dump else '--from-path=/copies']
    with (E/(operation+'.log')).open('wb') as f:
        code = subprocess.run(args,stdout=f,stderr=subprocess.STDOUT).returncode
    step(operation,code)
    if code:
        raise RuntimeError(operation)


def test_suite():
    with (E/('pytest_complet.log' if 'tests-seuls' in sys.argv else 'pytest.log')).open('wb') as f:
        code=subprocess.run([sys.executable,'-B',str(E/'suite.py')],stdout=f,stderr=subprocess.STDOUT).returncode
    step('pytest',code)


def navigateur(cid):
    port=docker('port',cid,'8501/tcp').split(':')[-1]
    assert port!='8501' and port.isdigit()
    mounts=[]
    for chemin in ("dashboard","src","Data","results","experiments","neo4j/validation","visualisations",
                   ".streamlit","app_ro.py","README.md","documentation"):
        if (R/chemin).exists():
            mounts.extend(['--mount','type=bind,source='+str(R/chemin)+',target=/app/'+chemin+',readonly'])
    dash=docker('run','-d','--rm','--pull','never','--network','container:'+cid,
            '--name',name+'-dash','-e','NEO4J_URI=bolt://127.0.0.1:7687','-e','NEO4J_USER=neo4j',
            '-e','NEO4J_PASSWORD','-e','RO_INSTANCE=Validation A isolée','-e','STREAMLIT_SERVER_FILE_WATCHER_TYPE=none',
            *mounts,DASH,'streamlit','run','app_ro.py','--server.address=0.0.0.0','--server.port=8501')
    try:
        step("port_interface",port)
        local={k:v for k,v in os.environ.items() if not k.startswith("NEO4J")}
        local["RO_AUDIT_PORT"]=port
        code=subprocess.run([sys.executable,'-B','-u',str(E/'interface.py'),port],env=local).returncode
        step("interface",code)
    finally:
        docker('stop',dash)


if __name__=="__main__":
    gel=nc.verifier()
    name='ro-niveau-a-'+secrets.token_hex(5)
    pw=secrets.token_urlsafe(25)
    env={**os.environ,'NEO4J_AUTH':'neo4j/'+pw}
    volumes=[]
    cid=None
    sauve=E/'sauvegarde'
    sauve.mkdir(exist_ok=True)
    def creer(suffixe):
        nom=name+suffixe
        assert nom not in docker("volume","ls","-q").splitlines()
        vol=docker("volume","create","--label","ro.validation="+name,nom)
        assert nom==vol
        volumes.append(nom)
        return nom
    try:
        if "restaurer" not in sys.argv:
            src=creer("-source")
            cid=serveur(src,name,env)
            step('vide',wait())
            with connect() as g:
                assert g.status()['nodes']==0
                a=importer(g,1);step('initial',a)
                h=snap(g)
                b=importer(g,2)
                step('double',b);step('idempotent',a==b and h==snap(g))
                assert r['idempotent']
                step('heures',g.scalar("MATCH ()-[x:GEO_STEP]->() WHERE x.hours>0 RETURN count(x)"))
                assert r['heures']==149258
            docker('stop',cid);cid=None
            transfert(src,'dump')
            save("temoin_dump.json",dict(inventaire=b,reseaux=h,dump=sha(sauve/'neo4j.dump')))
            save("creation.json",r)
        temoin=lire(E/'temoin_dump.json')
        assert temoin['dump']==sha(sauve/'neo4j.dump')
        step("sha_sauvegarde",temoin['dump'])
        cible=creer("-cible")
        transfert(cible,'load')
        cid=serveur(cible,name+'-restaure',env)
        step('redemarrage',wait())
        with connect() as g:
            h=temoin['reseaux'];b=invent(g)
            step('restaure',json.loads(json.dumps(b))==temoin['inventaire'] and snap(g)==h)
            assert r['restaure']
            if 'interface-seule' not in sys.argv:
                delta(g)
        if 'interface-seule' not in sys.argv:
            test_suite()
            with connect() as g:step('restauration_tests',invent(g)==b and snap(g)==h)
        if 'tests-seuls' not in sys.argv:
            navigateur(cid)
            with connect() as g:
                step("apres_interface",invent(g))
                step("reseaux_restaures",snap(g)==h)
                step("routes",g.run("MATCH (r:NetRoute)-[h:HAS_LEG]->() WHERE r.uid CONTAINS ':DASH:' RETURN r.uid AS uid,count(h) AS etapes"))
    finally:
        if cid:docker('stop',cid)
        for vol in volumes:
            # Uniquement les volumes éphémères créés et étiquetés dans cette invocation.
            if vol.startswith(name+'-') and docker('volume','inspect','--format','{{index .Labels "ro.validation"}}',vol)==name:
                docker('volume','rm',vol)
        step('clones_arretes',True)
