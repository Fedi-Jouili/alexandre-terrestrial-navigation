from base_audit import *
import networkx as nx,gzip,gc,math,collections
from tools.neo4j_civil import charger_entrees
from src.geonet import modele as gm
from src.logistics import model as m
from src.optimization import pareto
import numpy as np
D=R/'results/geo/confirmatoire'
def top(G,o,d):
    return dict(n=len(G),arcs=G.size(),isoles=len(list(nx.isolates(G))),boucles=nx.number_of_selfloops(G),C=sorted(map(len,nx.weakly_connected_components(G)),reverse=True)[:12],fortes=nx.number_strongly_connected_components(G),accessibles=len(nx.descendants(G,o))+1,dans_cycle=not nx.is_directed_acyclic_graph(G),temps_min=nx.shortest_path_length(G,o,d,weight="weight") if nx.has_path(G,o,d) else None)
def bilan(c):
    base=lire(D/c/'resultats.json')
    with gzip.open(D/c/'reseau.json.gz','rt',encoding='utf-8') as f:g=json.load(f)
    G=nx.DiGraph()
    G.add_nodes_from([x['node_id'] for x in g['noeuds']])
    o,d=base['o'],base['d']
    for l in g['liens']:
        a,b=l['de'],l['vers']
        h=l['h_pied']/.75/(1 if l['classe']=='documentée' and l.get('statut_liaison')!='hypothétique' else .8)+l.get('gue_h',0)
        if h<G.get_edge_data(a,b,{}).get('weight',math.inf):G.add_edge(a,b,weight=h)
    x=dict(fin=top(G,o,d),arcs_bruts=len(g['liens']),classes=collections.Counter(l['classe'] for l in g['liens']),statuts=collections.Counter(l.get('statut_liaison') for l in g['liens']))
    if c=='S2':
        x["composantes_extremites"]=[[i,len(nx.node_connected_component(G.to_undirected(),i))] for i in (o,d)]
        x['isolés']=[{a:b for a,b in node.items() if a in ('node_id','nom','name','lon','lat')} for node in g['noeuds'] if G.degree(node['node_id'])==0]
    del G
    if c=='X1':
        for j in (20,40):
            et=gm.etapes(g,gm.Parametres(phi_hors_route=.6,jadj=j),elaguer_arcs=False)
            G=nx.DiGraph();G.add_nodes_from([o,d]);G.add_weighted_edges_from((a['de'],a['vers'],a['jours']) for a in et['arcs'])
            x["phi06_jadj"+str(j)]=top(G,o,d)
    del g
    et=charger_entrees(D/c/'entrees.json.gz')['et']
    ar={l['leg_id']:l for l in et['arcs']}
    G=nx.DiGraph();G.add_nodes_from([o,d]);G.add_weighted_edges_from((a['de'],a['vers'],a['jours']) for a in ar.values())
    x['etapes_incidentes']=top(G,o,d)
    x['ecarts_arrondi']={}
    for month,front in base['base']['mois'].items():
        if not front['points']:continue
        p=front['points'][0];ls=[ar[k] for k in p['arcs']]
        h=sum(a['heures'] for a in ls)
        x['ecarts_arrondi'][month]=dict(T=p['T'],n=len(ls),h_hors_neige=round(h,2),h_nominales=7*sum(a['jours'] for a in ls),etapes_depassement=sum(a['heures']>7*a['jours']+.01 for a in ls),h_max_par_jour=max(a['heures']/a['jours'] for a in ls),j_plafond_hors_neige=sum(math.ceil(a['heures']/7) for a in ls))
    return x
def pareto2():
    rng=np.random.default_rng(179)
    diffs=[];masques=0
    for k in range(50):
        x=rng.integers(0,6,(12,3));x[-1]=x[0]
        ref=np.array([not any(np.all(y<=a) and np.any(y<a) for y in x) for a in x])
        a=pareto.nondominated_mask(x);b=m.efficaces(x)
        masques+=int(not np.array_equal(a,b))
        if not (set(map(tuple,x[a]))==set(map(tuple,x[ref])) and np.array_equal(b,ref)):diffs.append(k)
    return dict(ecarts_masques=masques,ecarts_vecteurs=diffs)
out={"pareto":pareto2()}
for c in ['S2','X1','S3','S1']:
    out[c]=bilan(c);save("terrain.json",out);gc.collect();print(c,out[c]['fin'],flush=True)
