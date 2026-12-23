"""Contrôles des entrées, de la filiation, des versions dérivées et des comparaisons civiles."""
from socle import *
from collections import Counter
from tools import verifier_ro as v
from src.geodata.metrologie import verifier
from src.graphs.civil import MOIS
import pyogrio
import numpy as np

def versions():
    delta={}
    for nom in ('points','quality'):
        brut=table(R/f'results/front_{nom}_raw.csv')
        revise=table(A/f'front_{nom}_v1_A.csv')
        def cle(r):
            return (r['n'],r['seed'],r['method'])
        def groupe(rows):
            return Counter(tuple(r.items()) for r in rows)
        a,b=groupe(brut),groupe(revise)
        pertes=[dict(x) for x in (a-b).elements()]
        ajouts=[dict(x) for x in (b-a).elements()]
        assert len(pertes)==len(ajouts)==2
        assert sorted(map(cle,pertes))==sorted(map(cle,ajouts))
        assert {(r['n'],r['seed']) for r in ajouts}=={('9','2'),('11','4')}
        if nom=='points':
            assert sorted(float(r['C']) for r in pertes)==[325,393.8]
            assert sorted(float(r['C']) for r in ajouts)==[322.3,390.5]
        else:
            for r in table(A/'indicateurs_revises.csv'):
                x=next(x for x in (pertes if r['version']=='avant' else ajouts)
                       if cle(x)==(r['n'],r['seed'],r['methode']))
                assert all(abs(float(r[k])-float(x[k]))<1e-10 for k in ('true_pareto_found','coverage','hv_ratio','spacing'))
        delta[nom]=dict(lignes=len(brut),avant=pertes,apres=ajouts)
    cells=table(A/'cellules_v1.csv')
    assert len(cells)==1785 and all(x['accord']=='True' for x in cells)
    return delta

def orbis():
    from src.geodata.harmonise import orbis as preparer
    p=A/'orbis_controle.gpkg'
    n,e=(pyogrio.read_dataframe(p,layer='orbis_'+l) for l in ('noeuds','aretes'))
    u,v=preparer()
    ancien=R/'Data/processed/geo/routes_antiques.gpkg'
    a,b=(pyogrio.read_dataframe(ancien,layer='orbis_'+l) for l in ('noeuds','aretes'))
    ids=set(a.id[(a.lon==0)&(a.lat==0)])
    touche=b.source.isin(ids)|b.target.isin(ids)
    assert len(ids)==23 and touche.sum()==102 and set(a.id)-ids==set(u.id)==set(n.id)
    assert set(b[~touche].edge_id)==set(v.edge_id)==set(e.edge_id)
    assert (set(v.source)|set(v.target))<=set(u.id)
    for ancien_t,actuel,cle in ((n,u,'id'),(e,v,'edge_id')):
        assert ancien_t.sort_values(cle).geometry.reset_index(drop=True).geom_equals_exact(
            actuel.sort_values(cle).geometry.reset_index(drop=True),tolerance=1e-10).all()
    from shapely import get_coordinates
    for t in (n,e):
        assert t.crs.to_epsg()==4326 and not t.is_empty.any() and not t.geometry.isna().any()
        xy=get_coordinates(t.geometry)
        assert np.isfinite(xy).all() and (np.abs(xy)<=[180,90]).all()
    assert len(n)==275 and len(e)==804
    return dict(noeuds=len(n),aretes=len(e),hors_bornes=0,sha256=sha(p),
                avant=[len(a),len(b)],ecartes=[len(ids),int(touche.sum())],geometries_identiques=True)

def civil():
    t=table(CONF/'comparaison.csv')
    assert len(t)==len({(x['code'],x['mois'],x['parametre'],x['valeur']) for x in t})==256
    a=[x for x in t if x['statut']=='infaisable']
    assert Counter(x['code'] for x in a)=={'S2':64,'X1':4}
    b=[x for x in a if x['code']=='X1']
    assert {int(x['mois']) for x in b}==set(MOIS) and all(x['parametre']=='phi_hors_route' and float(x['valeur'])==.6 for x in b)
    nb=sum(int(x['points']) for x in t if x['parametre']=='base')
    assert nb==lire(R/'results/final/key_numbers_final.json')['civil_points']['valeur']==87
    return dict(comparaisons=len(t),statuts=Counter(x['statut'] for x in t),sans_chemin=Counter(x['code'] for x in a),points_reference=nb)

if __name__=='__main__':
    d=dict(versions=versions(),orbis=orbis(),civil=civil())
    man=lire(R/'Data/experimental/networks/manifest.json')
    assert all(sha(R/x['fichier'])==x['sha256'] for x in man)
    gel=v.verifier_protocoles()
    connus=v.ecarts_documentes()
    d.update(reseaux=len(man),gel=gel,exceptions=sorted(connus),
             metrologie={x['id']:x['verifiee'] for x in verifier()},carnets=v.verifier_notebooks())
    assert all(a is not None for a in gel.values()) and {k for k,vv in gel.items() if not vv}==connus and len(connus)==6
    assert len(d['carnets'])==17 and all(not a['non_executees'] and not a['erreurs'] for a in d['carnets'].values())
    d['bruts']=v.controles_bruts()
    locaux=lire(A/'sources_hors_journal.json')
    assert {x['fichier']:x['empreinte_locale'] for x in d['bruts']['locaux']}=={k:v['sha256'] for k,v in locaux.items()}
    assert not d['bruts']['erreurs'] and not d['bruts']['journal_absents']
    ecrire('donnees.json',d)
    print(d['bruts']['fichiers'],d['reseaux'],len(gel),d['exceptions'],d['civil'])
