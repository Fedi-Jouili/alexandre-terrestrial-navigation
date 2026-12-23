"""Restauration du témoin A sur un volume de travail créé par cette invocation."""
from etat_b import A,B,R,sha,lire,ecrire
from contextlib import contextmanager
import os, sys, secrets, subprocess
sys.path.insert(1,str(A))
import chaine as a
from src.graphs.neo4j_client import connect

def journal(k,x):
    trace[k]=x
    ecrire(nom+'.json',trace)
    print(k,str(x)[:140],flush=True)


@contextmanager
def clone(operation):
    global trace,nom
    trace={}
    nom=operation+'_clone'
    a.E=B
    a.step=journal
    a.pw=secrets.token_urlsafe(25)
    env={**os.environ,'NEO4J_AUTH':'neo4j/'+a.pw}
    assert lire(A/'temoin_dump.json')['dump']==sha(A/'sauvegarde/neo4j.dump')
    ident='ro-controle-b-'+secrets.token_hex(6)
    a.name=ident
    vol=ident+'-data'
    assert vol not in a.docker('volume','ls','-q').splitlines()
    assert a.docker('volume','create','--label','ro.validation='+ident,vol)==vol
    serveur=None
    def demarrer():
        nonlocal serveur
        if serveur:
            a.docker('stop',serveur)
            serveur=None
        serveur=a.serveur(vol,ident,env)
        etat=a.wait()
        assert etat['nodes']==88663 and etat['relationships']==270628
        return serveur
    try:
        args=['docker','run','--rm','--pull','never','-v',vol+':/data','--mount',
              'type=bind,source='+str(A/'sauvegarde')+',target=/copies,readonly',a.IMAGE,
              'neo4j-admin','database','load','neo4j','--from-path=/copies']
        with (B/(nom+'.log')).open('wb') as f:
            subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,check=True)
        journal('restauration',True)
        yield demarrer
    finally:
        if serveur:
            a.docker('stop',serveur)
        if a.docker('volume','inspect','--format','{{index .Labels "ro.validation"}}',vol)==ident:
            a.docker('volume','rm',vol)
            journal('clone_arrete',True)


if __name__=='__main__':
    with clone('validation') as demarrer:
        cid=demarrer()
        if 'tests' in sys.argv:
            with (B/'pytest.log').open('wb') as f:
                p=subprocess.run([sys.executable,'-B',str(B/'suite.py')],stdout=f,stderr=subprocess.STDOUT)
            journal('tests',p.returncode)
        if 'interface' in sys.argv:
            a.navigateur(cid)
        with connect() as g:
            journal('reseaux_restaures',a.snap(g)==lire(A/'temoin_dump.json')['reseaux'])
        assert trace.get('tests',0)==trace.get('interface',0)==0 and trace['reseaux_restaures']
