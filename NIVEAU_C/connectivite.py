"""Application par différence sur les quatre archives. Ne produit aucun fichier de production."""
from commun import C, R, CODES, MOIS, CONF, lire, ecrire, verifier, tableau, cadre
from generateur_v2 import etiqueter,voisinage_terrestre,liaisons
from src.geonet import reseau as rs, relief as rel, modele as M, bicritere as bic
from tools.run_geo_confirmatoire import BASE, fractions, rejouer
import gzip, json, gc as mem, sys
from collections import Counter
import networkx as nx
import pandas as pd


def topo(res,ref):
    g=nx.Graph()
    g.add_nodes_from(n['node_id'] for n in res['noeuds'])
    directions=Counter((x['de'],x['vers'],x['classe']) for x in res['liens'])
    assert all(directions[b,a,s]==n for (a,b,s),n in directions.items())
    g.add_edges_from((a,b) for a,b,s in directions)
    return dict(composantes=sorted(map(len,nx.connected_components(g)),reverse=True),
        isoles=nx.number_of_isolates(g),passage=nx.has_path(g,ref['o'],ref['d']),directions=len(res['liens']))


def etapes(res,ref,debut):
    et=M.etapes(res,BASE,elaguer_arcs=False)
    fr,manque=fractions(et,'worldclim')
    brut=len(et['arcs'])
    et['arcs']=[a for a in et['arcs'] if a['leg_id'] in fr]
    net,b=M.vers_modele(et,BASE,ref['o'],ref['d'],cas='C2')
    mois={}
    for m in MOIS:
        sc=M.scenario(m,horizon=ref['horizon'],s=.5,attente=True)
        pts=bic.front_pd(net,sc,b,fr)['points']
        t=bic.plus_tot(net,sc,b)
        assert t==(pts[0]['T'] if pts else None)
        for x in pts:
            rejouer(net,sc,b,fr,x)
        mois[str(m)]=dict(nombre=len(pts),arrivee=t,points=pts)
    G=nx.DiGraph()
    G.add_nodes_from([ref['o'],ref['d']])
    G.add_edges_from((a['de'],a['vers']) for a in et['arcs'])
    utilisees={k for m in mois.values() for p in m['points'] for k in p['arcs']}
    detail={}
    for a in et['arcs']:
        if a['leg_id'] in utilisees:
            d={k:a[k] for k in ('de','vers','jours','km')}
            d['ajouts']=[[res['liens'][j]['de'],res['liens'][j]['vers']] for j in a['liens'] if j>=debut]
            detail[a['leg_id']]=d
    assert set(detail)==utilisees
    assert all(any(detail[k]['ajouts'] for k in p['arcs']) for m in mois.values() for p in m['points'])
    return dict(jadj=BASE.jadj,horizon=ref['horizon'],avant_climat=brut,etapes=len(fr),detail=detail,
                atteignable=nx.has_path(G,ref['o'],ref['d']),mois=mois)


def traiter(code):
    ref=lire(CONF/code/'resultats.json')
    with gzip.open(CONF/code/'reseau.json.gz','rt',encoding='utf8') as f:
        res=json.load(f)
    assert ref['gel']==res['gel']
    params=res['parametres']
    assert (params['k_voisins'],params['rayon_km'],params['gue_h'])==(4,200,3)
    assert not params['points_eau_fleuves'] and params['selection']=='protocole'
    L=pd.DataFrame([n for n in res['noeuds'] if n['type']=='lieu']).reset_index(drop=True)
    rows=list(L.itertuples())
    index={x.node_id:i for i,x in enumerate(rows)}
    fenetre=cadre(res['emprise'])
    surface=rel.grille(*fenetre)
    masque=rel.masques(fenetre)
    groupes=etiqueter(L,dict(grille=surface,masques=masque))
    avant={(int(i),int(j)) for i,js in rs.voisinage(L,4,200).items() for j in js if i!=j}
    apres=voisinage_terrestre(L,groupes)
    inter=lambda ps:sum(groupes[i]!=groupes[j] or not groupes[i] for i,j in ps)
    assert inter(apres)==0
    def paire(x):
        return tuple(sorted((index[x['de']],index[x['vers']])))
    def hypo(x):
        return x['classe']=='hypothétique'
    conn=pd.read_csv(R/'Data/processed/historical_connections.csv')
    conn={tuple(sorted((index[x.from_place],index[x.to_place]))) for x in conn.itertuples()
          if x.relation=='CONNECTS_WITH_PLEIADES' and x.from_place in index and x.to_place in index and x.from_place!=x.to_place}
    anciens={paire(x) for x in res['liens'] if hypo(x)}
    assert anciens<=avant and not anciens&conn
    conserves=[x for x in res['liens'] if not hypo(x) or paire(x) in apres]
    supplement=apres-avant-conn
    ajouts=[]
    sorties={}
    if supplement:
        grille=rel.graphe_cout(fenetre,gue_h=3.)
        for i in sorted({x[0] for x in supplement}):
            a=rows[i]
            js=sorted(j for u,j in supplement if u==i)
            profils=rel.corridors(grille,(a.lon,a.lat),[(rows[j].lon,rows[j].lat) for j in js],limite_h=600.)
            for j,pr in zip(js,profils,strict=True):
                nouveaux=liaisons(a,rows[j],pr,grille)
                if nouveaux:
                    assert all(hypo(x) and x['statut_liaison']=='hypothétique' for x in nouveaux)
                    ajouts.extend(nouveaux)
                    sorties[i,j]='hypothèse retenue'
                else:
                    sorties[i,j]='limite 600 h' if pr is None else 'distance nulle'
        del grille
    modified=dict(res,liens=conserves+ajouts)
    assert [x for x in res['liens'] if not hypo(x)]==[x for x in modified['liens'] if not hypo(x)]
    assert len(ajouts)%2==0
    candidats=[]
    for i,j in sorted(avant|apres):
        p=(i,j)
        if p in conn:
            motif='priorité Pleiades, inchangée'
        elif p not in apres:
            motif='composantes différentes ou terre absente' if inter([p]) else 'voisinage recalculé'
        elif p not in avant:
            motif=sorties[p]
        else:
            motif='hypothèse conservée' if p in anciens else 'non retenue en base, même filtre'
        candidats.append(dict(cas=code,a=rows[i].node_id,b=rows[j].node_id,composante_a=groupes[i],
            composante_b=groupes[j],candidat_v1=int(p in avant),candidat_v2=int(p in apres),
            hypothese_v1=int(p in anciens),hypothese_v2=int((p in anciens and p in apres) or sorties.get(p)=='hypothèse retenue'),motif=motif))
    tableau('candidats_'+code+'.csv',candidats)
    out=dict(code=code,lieux=len(L),sans_terre=groupes.count(0),composantes_terrestres=len(set(groupes)-{0}),
        initial=len(avant),nouveau=len(apres),inter_avant=inter(avant),inter_apres=inter(apres),
        retirees=len(avant-apres),proposees=len(apres-avant),conflit_documentaire=len((apres-avant)&conn),
        hypothese_retiree=len(anciens-apres),hypothese_ajoutee=len(ajouts)//2,
        sans_corridor=len(supplement)-len(ajouts)//2,avant=topo(res,ref),apres=topo(modified,ref))
    if code=='S2' and out['avant']['passage']!=out['apres']['passage']:
        out['etapes']=etapes(modified,ref,len(conserves))
        # Enlever chaque nouvelle paire à tour de rôle, puis la tester seule.
        out['ablation']=[]
        for i in range(0,len(ajouts),2):
            seuls=conserves+ajouts[i:i+2]
            sans=conserves+ajouts[:i]+ajouts[i+2:]
            out['ablation'].append(dict(a=ajouts[i]['de'],b=ajouts[i]['vers'],
                seule=topo(dict(res,liens=seuls),ref)['passage'],
                sans=topo(dict(res,liens=sans),ref)['passage']))
        out['liaisons_experimentales']=[{k:x[k] for k in ('de','vers','km','h_pied','gue_h','statut_liaison')} for x in ajouts]
    print(code,{k:v for k,v in out.items() if isinstance(v,int)},out['apres']['passage'],flush=True)
    ecrire('reseau_'+code+'.json',out)


if __name__=='__main__':
    verifier()
    for code in sys.argv[1:] or CODES:
        traiter(code)
        mem.collect()
