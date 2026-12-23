"""C2. Contrôle du delta au niveau des lieux, des mailles et des deux coupures."""
from collections import Counter
import gzip
import json
import networkx as nx
from commun import C, CONF, CODES, verifier, ecrire, lire, table, tableau, cadre
from src.geonet import relief as rel, modele as M
from tools.run_geo_confirmatoire import BASE


def bilan(g,lieux,o,d):
    comp=list(nx.connected_components(g))
    c_o=nx.node_connected_component(g,o)
    return dict(composantes=len(comp),sans_lieu=sum(not c&lieux for c in comp),
        lieux_isoles=len(set(nx.isolates(g))&lieux),lieux_atteints=len(c_o&lieux),
        passage=d in c_o,tailles=sorted(map(len,comp),reverse=True))


def controler(code):
    v=lire(C/f'reseau_{code}.json')
    ref=lire(CONF/code/'resultats.json')
    lignes=table(C/f'candidats_{code}.csv')
    with gzip.open(CONF/code/'reseau.json.gz','rt',encoding='utf8') as f:
        net=json.load(f)
    lieux={n['node_id']:n for n in net['noeuds'] if n['type']=='lieu'}
    ids=set(lieux)
    arcs=Counter((x['de'],x['vers'],x['classe']) for x in net['liens'])
    assert all(arcs[b,a,c]==n for (a,b,c),n in arcs.items())
    fixes=[(a,b) for a,b,c in arcs if c!='hypothétique']
    avant={frozenset((a,b)) for a,b,c in arcs if c=='hypothétique'}
    assert len(avant)*2==sum(n for (a,b,c),n in arcs.items() if c=='hypothétique')
    assert all(x['a']!=x['b'] for x in lignes)
    assert len(lignes)==len({frozenset((x['a'],x['b'])) for x in lignes})
    out={}
    for i,nom in [(1,'avant'),(2,'apres')]:
        g=nx.Graph()
        g.add_nodes_from(n['node_id'] for n in net['noeuds'])
        g.add_edges_from(fixes)
        hyps=[(x['a'],x['b']) for x in lignes if int(x[f'hypothese_v{i}'])]
        if i==1:
            assert set(map(frozenset,hyps))==avant
        g.add_edges_from(hyps)
        b=bilan(g,ids,ref['o'],ref['d'])
        assert b.pop('tailles')==v[nom]['composantes'] and b['passage']==v[nom]['passage']
        out[nom]=b
    emprise=cadre(net['emprise'])
    raster=dict(grille=rel.grille(*emprise),masques=rel.masques(emprise))
    causes=Counter()
    rejets=[]
    for x in lignes:
        u,w=x['a'],x['b']
        i,j=int(x['composante_a']),int(x['composante_b'])
        if int(x['candidat_v2']):
            assert i==j and i>0
        if 0 in (i,j):
            causes['sans_terre']+=1
        elif i!=j:
            causes['separes']+=1
        if x['motif']=='non retenue en base, même filtre':
            cellules=[rel.maille_terre(raster,lieux[k]['lon'],lieux[k]['lat']) for k in (u,w)]
            cause='même maille' if cellules[0]==cellules[1] else 'non expliqué'
            causes[cause]+=1
            rejets.append(dict(code=code,a=u,b=w,maille_a=str(cellules[0]),maille_b=str(cellules[1]),cause=cause))
    assert causes['sans_terre']+causes['separes']==v['inter_avant']
    out['causes']=dict(causes)
    if code=='S2':
        voies=v['liaisons_experimentales']
        seuil=BASE.h_jour*BASE.jadj
        # Comparer les passages au seuil avant arrondi sur les deux directions.
        candidats=[]
        for i,x in enumerate(v['ablation']):
            u,w=voies[2*i:2*i+2]
            assert (x['a'],x['b'])==(u['de'],u['vers'])==(w['vers'],w['de'])
            aller,retour=(M.duree_lien(dict(a,classe='hypothétique'),BASE) for a in (u,w))
            candidats.append(dict(**x,km=u['km'],heures_aller=aller,heures_retour=retour,
                passe_seuil_aller=aller<=seuil,passe_seuil_retour=retour<=seuil))
        assert BASE.jmax<=BASE.jadj
        out['seuil_heures']=seuil
        out['coupure']=candidats
        # Les deux composantes de départ ne communiquent que par ces deux paires.
        # Retrait simultané des paires qui suffisent seules.
        g.remove_edges_from((x['a'],x['b']) for x in candidats if x['seule'])
        assert not nx.has_path(g,ref['o'],ref['d'])
        out['passage_sans_les_deux']=False
        out['noms']={k:lieux[k]['nom'] for x in candidats for k in (x['a'],x['b'])}
    return out,rejets


if __name__=='__main__':
    verifier()
    bilans={}
    total=[]
    for code in CODES:
        bilans[code],lignes=controler(code)
        total.extend(lignes)
        print(code,bilans[code]['avant'],bilans[code]['apres'],bilans[code]['causes'],flush=True)
    tableau('rejets_communs.csv',total)
    ecrire('diagnostic_graphes.json',bilans)
