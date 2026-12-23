"""Diagnostic structurel, sans créer de liaison ni de nouvel itinéraire."""
from base_audit import *
import gzip,networkx as nx,pandas as pd
from src.geonet import reseau as rs,relief as rr
from scipy.sparse.csgraph import connected_components
D=R/'results/geo/confirmatoire/S2'
with gzip.open(D/'reseau.json.gz','rt',encoding='utf-8') as h:g=json.load(h)
r=lire(D/'resultats.json')
G=nx.Graph()
G.add_nodes_from([x['node_id'] for x in g['noeuds']]);G.add_edges_from([(x['de'],x['vers']) for x in g['liens']])
c={x:i for i,s in enumerate(nx.connected_components(G)) for x in s}
L=pd.DataFrame([x for x in g['noeuds'] if x['type']=='lieu']).reset_index(drop=True)
isol=set(nx.isolates(G))
def test(t):
    v=rs.voisinage(t,g['parametres']['k_voisins'],g['parametres']['rayon_km'])
    p=[(t.node_id[i],t.node_id[j]) for i,l in v.items() for j in l]
    cuts=[(x,y) for x,y in p if c[x]!=c[y]]
    return dict(n=len(t),paires=len(p),coupures=len(cuts),sur_isoles=sum(x in isol or y in isol for x,y in cuts),relient_deux_grandes=sum({c[x],c[y]}=={c[r['o']],c[r['d']]} for x,y in cuts))
out=dict(avant=test(L),sans_isoles_pour_selection_seule=test(L[~L.node_id.isin(isol)].reset_index(drop=True)))
save("coupure.json",out)
import math
try:
    rr.grille(*r['emprise'])
except ValueError as exc:out['essai_brut_sans_alignement']=str(exc)
o,e,s,n=r['emprise']
cadre=(math.floor(o*60)/60,math.ceil(e*60)/60,math.floor(s*60)/60,math.ceil(n*60)/60)
grid=rr.graphe_cout(cadre,gue_h=3.0)
_,lab=connected_components(grid['G'],directed=False)
w=grid['grille']['z'].shape[1]
def cell(k):
    x=L[L.node_id==k].iloc[0]
    i,j=rr.maille_terre(grid,x.lon,x.lat)
    return int(lab[i*w+j])
out['meme_composante_raster_terre']=cell(r['o'])==cell(r['d'])
out['isoles_hors_composante_origine']=sum(cell(i)!=cell(r['o']) for i in isol)
save("coupure.json",out);print(out)
