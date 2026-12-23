"""Une seule collecte du périmètre pytest du projet et couverture par lignes sous Python 3.14."""
from socle import *
from collections import Counter,defaultdict
import tempfile,types,platform
import pytest
import importlib.metadata as im

EXCLUSIONS=['tests/test_final_report.py','tests/test_poster_package.py',
    'tests/test_civil.py::test_livrables_civils','tests/test_data.py::test_report_and_poster_quote_current_key_numbers']


class Releve:
    def __init__(self):
        self.hors=[]
        self.fin={}
    def pytest_deselected(self,items):
        self.hors.extend(x.nodeid for x in items)
    def pytest_collection_finish(self,session):
        self.total=session.testscollected if session.testscollected else len(session.items)
        self.tests=[x.nodeid for x in session.items]
    def pytest_runtest_logreport(self,report):
        if report.failed or report.skipped or report.when=='call':
            self.fin[report.nodeid]=report.outcome


def lignes(c):
    # Convention des contrôles A et B. Les définitions exécutées comptent aussi.
    out={n for _,_,n in c.co_lines() if n}
    for obj in c.co_consts:
        if isinstance(obj,types.CodeType):
            out.update(lignes(obj))
    return out


def mesurer():
    assert os.environ['NEO4J_URI'].startswith('bolt://127.0.0.1:') and not os.environ['NEO4J_URI'].endswith(':7687')
    root=str(R).lower()+os.sep
    hits=defaultdict(set)
    tool=2
    def line(c,num):
        path=c.co_filename.lower()
        if path.startswith(root):
            rel=path[len(root):].replace('\\','/')
            if rel.startswith(('src/','dashboard/','experiments/','tools/')) and '/tests/' not in rel:
                hits[rel].add(num)
        return sys.monitoring.DISABLE
    rec=Releve()
    sys.monitoring.use_tool_id(tool,'verification_finale')
    sys.monitoring.register_callback(tool,sys.monitoring.events.LINE,line)
    sys.monitoring.set_events(tool,sys.monitoring.events.LINE)
    t=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='ro_validation_') as temp:
        os.environ['PYTEST_DEBUG_TEMPROOT']=temp
        rc=pytest.main(['-p','no:cacheprovider','-q','-rsf','--tb=short','--durations=14',
                        *['--deselect='+s for s in EXCLUSIONS]],plugins=[rec])
    sys.monitoring.set_events(tool,0)
    rows=[]
    for k in ('src','experiments','dashboard','tools'):
        for p in sorted((R/k).rglob('*.py')):
            rel=p.relative_to(R).as_posix()
            if '/tests/' in rel or any(w in rel.lower() for w in ('poster','report','rapport')):
                continue
            lines=lignes(compile(p.read_bytes(),str(p),'exec'))
            seen=hits[rel.lower()]&lines
            rows.append(dict(fichier=rel,atteintes=len(seen),lignes_code=len(lines),
                 pct=round(100*len(seen)/max(1,len(lines)),2),non_vues=' '.join(map(str,sorted(lines-seen)))))
    tableau('couverture.csv',rows)
    tableau('tests.csv',[dict(test=k,resultat=rec.fin.get(k,'non exécuté')) for k in rec.tests])
    n=sum(x['atteintes'] for x in rows)
    d=sum(x['lignes_code'] for x in rows)
    assert len(rec.tests)==len(set(rec.tests))
    out=dict(collectes=len(rec.tests)+len(rec.hors),executes=len(rec.tests),hors_perimetre=rec.hors,
        statuts=Counter(rec.fin.values()),retour=int(rc),secondes=round(time.monotonic()-t,2),
        atteintes=n,lignes=d,pct=round(100*n/d,2),python=platform.python_version(),
        pytest=im.version('pytest'),repertoires=['src','experiments','dashboard','tools'])
    ecrire('suite.json',out)
    print('Couverture',n,d,out['pct'],flush=True)
    assert set(rec.fin)==set(rec.tests)
    return int(rc)


if __name__=='__main__':
    sys.exit(mesurer())
