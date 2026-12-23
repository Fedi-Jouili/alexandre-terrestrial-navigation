from base_niveau import *
import tempfile
# Éviter de partager les répertoires numérotés entre les identités Windows de test.
os.environ["PYTEST_DEBUG_TEMPROOT"] = tempfile.mkdtemp(prefix="ro_niveau_a_")
assert os.environ['NEO4J_URI'].startswith("bolt://127.0.0.1:") and not os.environ['NEO4J_URI'].endswith(':7687')
import pytest,platform,importlib.metadata as im
save('environnement.json',{'python':sys.version,'prefixe_distinct':Path(sys.prefix).resolve() not in [(R/x).resolve() for x in ('.venv','.venv-validation')],'paquets':sorted(d.name+'=='+d.version for d in im.distributions())})
# Mesure des lignes atteintes au moins une fois, Python 3.14. Une instruction est désactivée après le premier passage.
import types,collections
hits=collections.defaultdict(set)
tool=2
root=str(R).lower()+os.sep
def line(c,num):
    path=c.co_filename
    if path.lower().startswith(root):
        rel=path[len(root):].replace('\\','/')
        if rel.startswith(('src/','dashboard/','experiments/','tools/')) and '/tests/' not in rel:
            hits[rel].add(num)
    return sys.monitoring.DISABLE
sys.monitoring.use_tool_id(tool,'audit_ro')
sys.monitoring.register_callback(tool,sys.monitoring.events.LINE,line)
sys.monitoring.set_events(tool,sys.monitoring.events.LINE)
t=time.monotonic()
code=pytest.main(['-p','no:cacheprovider','-q','-rsf','--tb=short','--durations=18'])
sys.monitoring.set_events(tool,0)
def nums(c):
    out={n for _,_,n in c.co_lines() if n}
    for o in c.co_consts:
        if isinstance(o,types.CodeType):out.update(nums(o))
    return out
rows=[]
for k in ('src','experiments','dashboard','tools'):
    for p in sorted((R/k).rglob('*.py')):
        rel=p.relative_to(R).as_posix()
        if '/tests/' in rel or any(w in rel for w in ('poster','report')):continue
        valid=nums(compile(p.read_bytes(),str(p),'exec'))
        seen=hits[rel]&valid
        rows.append(dict(fichier=rel,atteintes=len(seen),lignes_code=len(valid),pct=round(100*len(seen)/max(1,len(valid)),2),non_vues=' '.join(map(str,sorted(valid-seen)))))
tab('couverture.csv',rows)
print('Statut pytest',code,'secondes',round(time.monotonic()-t,2),flush=True)
sys.exit(code)
