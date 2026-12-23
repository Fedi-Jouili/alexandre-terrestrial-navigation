"""Depuis RO, python -B AUDIT_INDEPENDANT/evidence/isolation.py. Base jetable sans le moindre montage du volume RO."""
from base_audit import *
import secrets,socket,gc,logging
from src.graphs.neo4j_client import connect
from tools import neo4j_import as imp,neo4j_civil as nc
from src.geodata import neo4j_geo as geo
from src.logistics import coupling as cp,networks as nw
from src.graphs import civil
logging.getLogger('neo4j').setLevel(logging.CRITICAL)
r={}
def step(k,x):
    r[k]=x;save("isolation_commandes.json" if "commandes" in sys.argv else "isolation.json",r);print(k,str(x)[:175],flush=True)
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
if __name__=="__main__":
    gel=nc.verifier()
    if 'commandes' not in sys.argv and (E/'isolation.json').exists():
        save("tentative_"+str(time.time_ns())+".json",lire(E/'isolation.json'))
    name='ro-audit-'+secrets.token_hex(5)
    pw=secrets.token_urlsafe(25)
    env={**os.environ,'NEO4J_AUTH':'neo4j/'+pw}
    cid=docker('run','-d','--rm','--pull','never','--name',name,'--label','ro.audit=isolated',
        '-p','127.0.0.1::7687','-p','127.0.0.1::8501','-e','NEO4J_AUTH',
        '-e','NEO4J_server_memory_heap_initial__size=192m','-e','NEO4J_server_memory_heap_max__size=512m',
        '-e','NEO4J_server_memory_pagecache_size=96m','-e','NEO4J_dbms_usage__report_enabled=false',
        'neo4j:5.26.35-community',env=env)
    dash=None
    try:
        port=docker('port',cid,'7687/tcp').split(':')[-1]
        assert port!='7687' and port.isdigit()
        os.environ.update(NEO4J_URI='bolt://127.0.0.1:'+port,NEO4J_USER='neo4j',NEO4J_PASSWORD=pw)
        step("vide",wait())
        with connect() as g:
            assert g.status()['nodes']==0
            a=importer(g,1);step('initial',a)
            h=snap(g)
            b=a if 'simple' in sys.argv else importer(g,2)
            if 'simple' not in sys.argv:step('double',b);step('idempotent',a==b and h==snap(g))
        docker('restart',cid)
        time.sleep(3)
        p2=docker('port',cid,'7687/tcp').split(':')[-1]
        step("ports_avant_apres",[port,p2])
        assert p2!='7687' and p2.isdigit()
        os.environ["NEO4J_URI"]="bolt://127.0.0.1:"+p2
        step('redemarrage',wait())
        with connect() as g:
            step('persistant',invent(g)==b and h==snap(g))
            delta(g)
        if 'sans-tests' not in sys.argv:
            cmd=['uv','run','--offline','--no-project','--isolated','--python',sys.executable,'--with-requirements','requirements.txt','python','-B',str(E/'suite.py')]
            with (E/'pytest.log').open('wb') as f:
                code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
            if code and not (E/"couverture.csv").exists():
                step("uv_hors_ligne",code)
                with (E/'pytest_validation.log').open('wb') as f:
                    code=subprocess.run([str(R/'.venv-validation/Scripts/python.exe'),'-B',str(E/'suite.py')],stdout=f,stderr=subprocess.STDOUT).returncode
            step('pytest',code)
            with connect() as g:step('restauration_tests',invent(g)==b and snap(g)==h)
        portweb=docker('port',cid,'8501/tcp').split(':')[-1]
        dash=docker('run','-d','--rm','--pull','never','--network','container:'+cid,
            '--name',name+'-dash','-e','NEO4J_URI=bolt://127.0.0.1:7687','-e','NEO4J_USER=neo4j',
            '-e','NEO4J_PASSWORD','-e','RO_INSTANCE=Audit RO isolé','-e','STREAMLIT_SERVER_FILE_WATCHER_TYPE=none',
            '--mount','type=bind,source='+str(R)+',target=/app,readonly','ro-alexandre-dashboard:1.1')
        step("port_interface",portweb)
        # Le pilote Edge ne reçoit aucun identifiant de la base.
        pilote="commandes.py" if "commandes" in sys.argv else "navigateur.py"
        for _ in range(270):
            if (E/pilote).exists():break
            time.sleep(5)
        if (E/pilote).exists():
            local={k:v for k,v in os.environ.items() if not k.startswith('NEO4J')}
            code=subprocess.run([sys.executable,'-B','-u',str(E/pilote),portweb],env=local).returncode
            step("interface",code)
            if code:
                time.sleep(120)
        with connect() as g:
            step("apres_interface",invent(g))
            step("empreinte_reseaux_retablie",snap(g)==h)
            step("restauration_interface",invent(g)==b and snap(g)==h)
            if snap(g)!=h:
                nw.import_neo4j(g.driver)
                step('retour_reference',snap(g)==h)
    finally:
        if dash:docker('stop',dash)
        docker('stop',cid)
        step('instance_ephemere_arretee',True)
