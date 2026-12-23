"""Copie à froid de la base utilisateur, restauration et isolation des essais."""
from socle import *
from contextlib import contextmanager
import secrets
import logging
from src.graphs.neo4j_client import connect,load_settings

logging.getLogger('neo4j').setLevel(logging.CRITICAL)
IMAGE='neo4j:5.26.35-community'
VOLUME='ro_alexandre_neo4j_data'
NOM='ro-alexandre-neo4j'
DOSSIER=PRIVE/'avant_heures'
DUMP=DOSSIER/'neo4j.dump'


def docker(*args,env=None):
    return subprocess.check_output(['docker',*args],env=env,encoding='utf8',errors='replace').strip()


def etat():
    with connect(timeout=3) as g:
        statut=g.status()
        statut.pop('uri')
        statut['etapes']=g.run("""MATCH ()-[r:GEO_STEP]->()
          RETURN r.scenario AS s,count(*) AS n,count(r.hours) AS h ORDER BY s""")
        return statut


def attendre():
    for _ in range(90):
        try:
            return etat()
        except Exception:
            time.sleep(2)
    raise TimeoutError('Neo4j non accessible')


def local():
    assert load_settings()['NEO4J_URI'] in ('bolt://localhost:7687','bolt://127.0.0.1:7687','neo4j://localhost:7687','neo4j://127.0.0.1:7687')
    assert docker('inspect',NOM,'--format','{{.Config.Image}}')==IMAGE
    assert docker('inspect',NOM,'--format','{{range .Mounts}}{{if eq .Destination "/data"}}{{.Name}}{{end}}{{end}}')==VOLUME
    assert docker('inspect',NOM,'--format','{{.State.Running}}')=='true'


@contextmanager
def volume_ephemere():
    nom='ro-controle-final-'+secrets.token_hex(6)
    vol=nom+'-data'
    assert vol not in docker('volume','ls','-q').splitlines()
    assert docker('volume','create','--label','ro.validation='+nom,vol)==vol
    try:
        yield nom,vol
    finally:
        if vol!=VOLUME and docker('volume','inspect','--format','{{index .Labels "ro.validation"}}',vol)==nom:
            docker('volume','rm',vol)


def sauvegarder():
    local()
    assert not DUMP.exists() and not (PRE/'sauvegarde.json').exists()
    avant=etat()
    assert sum(x['n'] for x in avant['etapes'])==149258
    assert sum(x['h'] for x in avant['etapes'])==0
    print('État initial vérifié',avant,flush=True)
    DOSSIER.mkdir(exist_ok=True)
    with volume_ephemere() as (_,vol):
        t=time.monotonic()
        try:
            docker('stop','--time','120',NOM)
            assert docker('inspect',NOM,'--format','{{.State.Running}}')=='false'
            docker('run','--rm','--pull','never','--network','none','-v',VOLUME+':/origine:ro','-v',vol+':/data',
                '--user','0','--entrypoint','cp',IMAGE,'-a','/origine/.','/data/')
        finally:
            docker('start',NOM)
        attente=attendre()
        secondes=round(time.monotonic()-t,2)
        print('Serveur rétabli',secondes,flush=True)
        assert attente==avant
        docker('run','--rm','--pull','never','--network','none','-v',vol+':/data','--mount',
            'type=bind,source='+str(DOSSIER)+',target=/copies',IMAGE,'neo4j-admin','database','dump',
            'neo4j','--to-path=/copies')
    assert DUMP.stat().st_size>1000000
    ecrire('sauvegarde.json',dict(avant=avant,reprise=attente,octets=DUMP.stat().st_size,
           sha256=sha(DUMP),duree_arret_reprise_s=secondes))
    print('Sauvegarde vérifiée',DUMP.stat().st_size)


@contextmanager
def restauration():
    meta=lire(PRE/'sauvegarde.json')
    assert sha(DUMP)==meta['sha256']
    env0=os.environ.copy()
    with volume_ephemere() as (nom,vol):
        docker('run','--rm','--pull','never','--network','none','-v',vol+':/data','--mount',
            'type=bind,source='+str(DOSSIER)+',target=/copies,readonly',IMAGE,
            'neo4j-admin','database','load','neo4j','--from-path=/copies')
        pw=secrets.token_urlsafe(26)
        cid=docker('run','-d','--rm','--pull','never','--name',nom,'-v',vol+':/data',
            '-p','127.0.0.1::7687','-e','NEO4J_AUTH','-e','NEO4J_server_memory_heap_initial__size=256m',
            '-e','NEO4J_server_memory_heap_max__size=768m','-e','NEO4J_server_memory_pagecache_size=128m',
            '-e','NEO4J_dbms_usage__report_enabled=false',IMAGE,env=dict(env0,NEO4J_AUTH='neo4j/'+pw))
        try:
            port=docker('port',cid,'7687/tcp').split(':')[-1]
            assert port.isdigit() and port!='7687'
            os.environ.update(NEO4J_URI='bolt://127.0.0.1:'+port,NEO4J_USER='neo4j',NEO4J_PASSWORD=pw)
            actuel=attendre()
            assert actuel==meta['avant'],actuel
            print('Restauration validée sur port isolé',flush=True)
            yield actuel
        finally:
            for k in ('NEO4J_URI','NEO4J_USER','NEO4J_PASSWORD'):
                if k in env0:
                    os.environ[k]=env0[k]
                else:
                    os.environ.pop(k,None)
            docker('stop',cid)


if __name__=='__main__':
    if sys.argv[1:]==['sauvegarde']:
        sauvegarder()
