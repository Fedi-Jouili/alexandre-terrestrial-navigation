"""Docker et base d'usage, sans réimport ni réécriture des exports scientifiques."""
from socle import *
from base_locale import docker,local,etat,connect,NOM
from tools import neo4j_validate as nv
from tempfile import TemporaryDirectory
import urllib.request
sys.path.insert(0,str(D))
from parcours import verifier
from src.graphs import civil
from dashboard.services import provenance_civile as detail

def services():
    local()
    docker('compose','config','--quiet')
    d=dict(version=docker('version','--format','{{.Server.Version}}'),compose=docker('compose','version','--short'))
    for n in (NOM,'ro-alexandre-dashboard'):
        statut=docker('inspect',n,'--format','{{.State.Health.Status}}')
        assert statut=='healthy'
        d[n]=dict(etat=statut,image=docker('inspect',n,'--format','{{.Config.Image}}'),
                  id=docker('inspect',n,'--format','{{.Image}}'))
    d['montages_dashboard']=json.loads(docker('inspect','ro-alexandre-dashboard','--format','{{json .Mounts}}'))
    d['montages_dashboard']={x['Destination']:x['RW'] for x in d['montages_dashboard'] if x['Type']=='bind'}
    assert not any(d['montages_dashboard'].values()) and '/app/dashboard' in d['montages_dashboard']
    d['dependances']=docker('compose','exec','-T','dashboard','python','-m','pip','check')
    d['dependances_hote']=subprocess.check_output([sys.executable,'-m','pip','check'],encoding='utf8').strip()
    d['etat_http']=urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health',timeout=7).read().decode()
    assert d['etat_http']=='ok'
    noms=['dashboard/components/civil.py','dashboard/services/provenance_civile.py',
          'dashboard/etapes_reference.json','src/graphs/civil.py','src/geonet/modele.py','src/geonet/bicritere.py']
    d['empreintes']={p:sha(R/p) for p in noms}
    h=docker('compose','exec','-T','dashboard','sha256sum',*noms)
    assert {s.split()[1]:s.split()[0] for s in h.splitlines()}==d['empreintes']
    ecrire('docker.json',d)

def graphe():
    assert len(sys.argv)==1
    with TemporaryDirectory(dir=PRIVE) as tmp:
        nv.OUT=Path(tmp)
        status=nv.main()
        v=lire(nv.OUT/'validation_report.json')
        resume={k:x['ok'] for k,x in v['controles'].items()}
        d=dict(controles=resume,echecs=v['echecs'],requetes=v['controles']['requetes_scientifiques']['detail'],
               preuves_preexistantes=['civil_reimport','civil_cypher'])
        assert status==0 and not v['echecs']
    with connect() as g:
        d['etat']=etat()
        d['inventaire']=nv.counts(g)
        assert d['inventaire']==lire(R/'neo4j/validation/civil.json')['inventaire']
        assert d['etat']==lire(PRE/'usage_apres.json')['etat']
        d['contraintes']=len(g.run('SHOW CONSTRAINTS'))
        d['index']=g.run('SHOW INDEXES YIELD state RETURN state, count(*) AS nombre')
        assert all(r['state']=='ONLINE' for r in d['index'])
        lignes=verifier(g)
        d['temoins']=len(lignes)
        for k in ('segments','etapes'):
            d[k]=sum(x[k] for x in lignes)
        assert d['segments']==44459
        d['variantes']=[]
        for code,mois,col,facteur in [('S3',1,2200,.5),('S2',7,2200,.5),('X1',7,1800,.3)]:
            vue=civil.resoudre(g,code,mois,col=col,facteur=facteur)
            v=detail.provenance(vue,g) if vue['choix'] else []
            assert not any(a['heures_absentes'] for a in v)
            d['variantes'].append(dict(code=code,mois=mois,col=col,facteur=facteur,
                statut=vue['statut'],etapes=len(v),arrivee=v[-1]['arrivee'] if v else None))
        a,b,c=d['variantes']
        assert a['etapes']==2 and b['etapes']==0 and c['etapes']>0
    ecrire('neo4j.json',d)
    print(len(d['controles']),len(d['requetes']),d['contraintes'],d['index'],d['temoins'])

if __name__=='__main__':
    services()
    graphe()
