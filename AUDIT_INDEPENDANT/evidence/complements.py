from base_audit import *
import re,collections,random,itertools,ast,math
import pandas as pd,numpy as np,pyogrio,networkx as nx
from scipy.optimize import linprog
from src.optimization import simplex as s,exact
from src.optimization.instance import Instance
from src.optimization.scalar import Scalarization
from src.logistics import model as m
from src.logistics import networks as nw
from src.graphs.neo4j_client import connect
from contre_tests import arc,net,sc,besoins
def calcul():
    i=Instance(4,0,3,[0,1.0001,1.,0],[0,10,0,0],{(0,1):1,(0,2):1,(1,3):1,(2,3):1})
    z=Scalarization(c_max=3,d_max=10)
    d={'departage':dict(max_strict=exact.solve_milp(i,z,tie_break=0)[:3],grille=exact.epsilon_constraint_front(i,[3],[10]),exhaustif=exact.enumerate_paths(i))}
    a=[arc(i,'SABA'[i],'ABAT'[i],3) for i in range(4)]
    for nom,fn in [('M2',m.depots_pl),('M3',m.depots_plne)]:
        x=fn(net(a),sc(20),besoins(f=3),a)
        d[nom]=dict(livraisons=x['livraisons'],affiche=sum(x['livraisons'].values()),besoin_total=sum(x['jours_arcs']),hors_origine=sum(x['jours_arcs'][1:]),coût_affiché_recalculable=3*x['livraisons']['A']+6*x['livraisons']['B'],coût_optimal=x['cout'])
    rng=random.Random(2);bad=[]
    for j in range(50):
        c=[rng.randint(-5,8) for _ in range(2)]
        M=[[1,0],[0,1]]+[[rng.randint(-2,5) for _ in range(2)] for _ in range(2)]
        b=[5,5,rng.randint(0,16),rng.randint(0,15)]
        lp=s.LP(c,M,['<=']*4,b,maximize=True)
        st,tab=s.solve(lp);bb=s.branch_and_bound(lp)
        ref=-linprog([-v for v in c],A_ub=M,b_ub=b).fun
        val=max(np.dot(c,x) for x in itertools.product(range(6),repeat=2) if np.all(np.array(M)@x<=b))
        if st!='optimal' or abs(float(s.objective_value(tab))-ref)>1e-6 or bb['valeur']!=int(val):bad.append(j)
    d['simplexe']=dict(cas=50,ecarts=bad,non_borne=s.solve(s.LP([1],[[-1]],['<='],[0],True))[0],incompatible=s.solve(s.LP([1],[[1],[1]],['<=','>='],[1,2]))[0])
    return d
def tables():
    d={}
    for k in ['orbis_noeuds','orbis_aretes']:
        x=pyogrio.read_dataframe(R/'Data/processed/geo/routes_antiques.gpkg',layer=k)
        d[k]=dict(emprise=x.total_bounds.tolist(),origine_fausse=int(((x.geometry.bounds.minx==0)&(x.geometry.bounds.miny==0)).sum()))
        if k=='orbis_aretes':d[k]['km_plus_courts_vol_oiseau']=int((x.sinuosite<.99).sum())
    for f in (R/'Data/processed').glob('*.parquet'):
        p=f.with_suffix('.csv')
        if p.exists():
            a=pd.read_csv(p);b=pd.read_parquet(f)
            d[f.stem]=dict(dimensions=[list(a.shape),list(b.shape)],memes_colonnes=list(a)==list(b),vides=int(a.isna().sum().sum()),doublons=int(a.duplicated().sum()))
    graphs=[]
    for n in nw.manifeste():
        data=nw.lire_fichier(n['net_id'])
        a=data.get('arcs',[])
        G=nx.DiGraph()
        G.add_edges_from((l["de"],l["vers"]) for l in a)
        graphs.append(dict(id=n['net_id'],arcs=len(a),points_incidents=len(G),boucles=nx.number_of_selfloops(G),paires_repetees=len(a)-G.size(),composantes=nx.number_weakly_connected_components(G),cycle=not nx.is_directed_acyclic_graph(G)))
    tab('graphes_abstraits.csv',graphs)
    return d
def diag():
    out={}
    for f in ['couverture','code']:
        a=pd.read_csv(E/(f+'.csv'))
        out[f]={}
        for k,g in a.groupby(a.iloc[:,0].str.split('/').str[0]):
            out[f][k]=dict(n=len(g),**{c:int(g[c].sum()) for c in ['atteintes','lignes_code','fonctions','lignes','documentees','avec_retour_type','assertions'] if c in g})
    a=pd.read_csv(E/'code.csv')
    out['plus_longs']=a.nlargest(6,'maximum')[['chemin','maximum']].to_dict('records')
    out['silencieux']=int(a.pass_silencieux.count())
    out['couverture_detail']=pd.read_csv(E/'couverture.csv').set_index('fichier').pct.to_dict()
    out['tests_sans_assert']=a.dropna(subset=['tests_sans_assert']).set_index('chemin').tests_sans_assert.to_dict()
    files=[R/p for p in a.chemin]
    words=collections.Counter()
    for p in files:words.update(re.findall(r'\b\w+\b',p.read_text('utf-8-sig')))
    singles=[]
    for p in files:
        if not p.is_relative_to(R/'src'):continue
        for node in ast.parse(p.read_text('utf-8-sig')).body:
            if isinstance(node,ast.FunctionDef) and words[node.name]==1:singles.append([p.relative_to(R).as_posix(),node.lineno,node.name])
    out['uniques_lexicaux']=singles
    return out
def releve():
    with connect() as g:
        return dict(noeuds=g.scalar('MATCH (n) RETURN count(n)'),relations=g.scalar('MATCH ()-[r]->() RETURN count(r)'),contraintes=g.scalar('SHOW CONSTRAINTS YIELD name RETURN count(*)'),absence=g.scalar('MATCH ()-[r:GEO_STEP]->() WHERE NOT EXISTS { MATCH (c:ClimateCell) WHERE c.cell_id=r.cell AND size(c.snow)=12 } RETURN count(r)'))
if __name__=='__main__':
    save('donnees.json',json.loads((E/'donnees.json').read_text('utf-8'),parse_constant=lambda _:None))
    for k,fn in [('statique',diag),('autres_solveurs',calcul),('tables',tables),('base_apres',releve)]:
        try:
            r=fn();save(k+'.json',r);print(k,str(r)[:220],flush=True)
        except Exception:
            import traceback
            traceback.print_exc()
