"""Témoins calculables à la main, indépendants des données archivées."""
from dataclasses import replace

import pytest
from ortools.linear_solver import pywraplp
from src.logistics import model as m
from src.optimization import exact, simplex
from src.optimization.instance import Instance
from src.optimization.scalar import Scalarization
from src.geonet import bicritere as bic


def arc(code, dep, dest, jours, fermeture=()):
    return m.Arc(str(code), dep, dest, 'test', 'abstrait', jours, 0,
                 ((20.,) * 12,), ((0.,) * 12,), fermeture=fermeture)


def reseau(arcs, eau=(), vivres=(), destination='T'):
    nodes = {'S', destination} | {a.de for a in arcs} | {a.vers for a in arcs}
    return m.Reseau('A', arcs, dict.fromkeys(eau, 'oui'), dict.fromkeys(vivres, 'oui'),
                    {}, 'S', destination, dict.fromkeys(nodes, (20.,) * 12))


def besoins(eau=2, vivre=4):
    return m.Besoins(1, 1, 1, 4.5, 6, 25, (26, 39), eau, {'bagages': vivre})


SC = m.Scenario(f=1, horizon=20)


def test_m01_extreme_zero_et_arret_explicite():
    # Branche i de longueur 112+i. Seule la première étape peut manquer d'eau.
    arcs, eau = [], []
    for i in range(51):
        u, v = f'U{i}', f'V{i}'
        eau.extend([u, v])
        arcs.extend([arc(u, 'S', u, 110-i), arc(v, u, v, i+1), arc('T'+v, v, 'T', i+1)])
    args = reseau(arcs, eau), replace(SC, horizon=163, attente=False), besoins(60, 200)
    front = m.front_rcspp(*args)
    assert [(s.arrivee, s.deficit) for s in front] == [(112+i, 50-i) for i in range(51)]
    assert front.complet
    partiel = m.front_rcspp(*args, max_points=50)
    assert len(partiel) == 50 and not partiel.complet and partiel.epsilon_suivant == 0
    assert not m.front_rcspp(*args, methode=lambda *a: m.Solution("x", False, statut="erreur")).complet


@pytest.mark.parametrize('cas', ['attente_courte', 'attente_longue', 'negative', 'fraction',
                                  'disjoint', 'hors_reseau', 'incomplet', 'vide', 'interdite'])
def test_m02_plan_invalide(cas):
    a, b, c = arc(1, 'S', 'A', 1), arc(2, 'A', 'T', 2), arc(3, 'B', 'T', 1)
    net = reseau([a, b, c])
    assert m.simuler(net, SC, besoins(), [a, b])['duree'] == 3
    ch = {'disjoint': [a, c], 'hors_reseau': [a, replace(b, ortho_km=1)],
          'incomplet': [a], 'vide': []}.get(cas, [a, b])
    waits = {'attente_courte': [0], 'attente_longue': [0, 0, 1], 'negative': [-1, 0],
             'fraction': [0.5, 0], 'interdite': [1, 0]}.get(cas)
    with pytest.raises(ValueError):
        m.simuler(net, replace(SC, attente=cas != 'interdite'), besoins(), ch, waits)


@pytest.mark.parametrize('solve', [m.depots_pl, m.depots_plne])
def test_m03_bilan_par_visite(solve):
    ch = [arc(i, 'SABA'[i], 'ABAT'[i], 3) for i in range(4)]
    net = reseau(ch)
    r = solve(net, SC, besoins(vivre=3), ch)
    assert sum(r['livraisons'].values()) == pytest.approx(12)
    assert r['livraisons'] == pytest.approx({'S': 3, 'A': 6, 'B': 3})
    assert [v['noeud'] for v in r['visites']] == list('SABA')
    assert [v['livraison'] for v in r['visites']] == pytest.approx([3]*4)
    assert r['cout'] == pytest.approx(sum(i*3*v['livraison'] for i, v in enumerate(r['visites'])))
    assert r['cout'] == pytest.approx(54)
    assert not m.depots_plne(net, SC, besoins(vivre=3), ch, max_depots=2)['faisable']


def instance(delta=0.0001):
    return Instance(4, 0, 3, [0, 1+delta, 1., 0], [0, 10, 0, 0],
                    {(0, 1): 1, (0, 2): 1, (1, 3): 1, (2, 3): 1})


@pytest.mark.parametrize('delta', [0.0001, 0., 0.000001])
def test_m04_grille_lexicographique(delta):
    inst = instance(delta)
    oracle = max(exact.enumerate_paths(inst), key=lambda x: (x[1][0], -x[1][1]-x[1][2]))
    result = exact.epsilon_constraint_front(inst, [1, 3], [10])
    assert result == [oracle]
    assert [x['statut'] for x in result.cellules] == ['Infeasible', 'Optimal']
    assert result.cellules[1]['borne'] == pytest.approx(1+delta)
    assert result.certifiee and result.cellules[1]['departage'] == 'Optimal'
    assert exact.solve_milp(inst, Scalarization(c_max=3, d_max=10), tie_break=0)[1][0] == pytest.approx(1+delta)


def test_arret_borne_et_cause_native(monkeypatch):
    net = reseau([arc('a', 'S', 'T', 1)])
    monkeypatch.setattr(pywraplp.Solver, 'Solve', lambda *a: pywraplp.Solver.ABNORMAL)
    for detail in (True, False):
        sol = m.plne(net, SC, besoins(), detail=detail)
        assert (sol.statut, sol.code_natif, sol.faisable) == ('erreur','ABNORMAL',False)
    for fn in (m.depots_pl, m.depots_plne):
        r = fn(net, SC, besoins(), net.arcs)
        assert r['statut']=='erreur' and r['code_natif']=='ABNORMAL' and 'cout' not in r
    monkeypatch.setattr(pywraplp.Solver, 'CreateSolver', lambda name: None)
    assert m.plne(net, SC, besoins()).code_natif == 'INDISPONIBLE'


def test_bornes_branchement():
    lp = simplex.LP([1], [[2]], ['<='], [3], True)
    limite = simplex.branch_and_bound(lp, max_nodes=1)
    assert limite['statut']=='limite de nœuds' and limite['ouverts']==1
    assert float(limite['borne']) == 1.5 and limite['valeur'] is None
    ok = simplex.branch_and_bound(lp, max_nodes=3)
    assert ok['valeur'] == ok['borne'] == 1 and ok['statut']=='optimal'


def test_vide_et_aller_retour():
    net = reseau([], destination='S')
    for solve in (m.etiquetage, m.plne, m.force_brute):
        sol = solve(net, SC, besoins())
        assert sol.faisable and sol.arrivee == sol.deficit == 0
    assert m.depots_pl(net, SC, besoins(), [])['cout']==0
    net = reseau([arc('sa','S','A',2), arc('at','A','T',2), arc('ab','A','B',1),
                  arc('ba','B','A',1)], vivres=['B'])
    for solve in (m.etiquetage, m.plne, m.force_brute):
        sol=solve(net,replace(SC,horizon=6),besoins(vivre=3))
        assert (sol.arrivee, sol.deficit, sol.arcs)==(6, 4, ['sa','ab','ba','at'])


@pytest.mark.parametrize('cas', ['distance','vitesse','climat','horizon','mois','capacite'])
def test_invalides(cas):
    a = arc('x','S','T',1)
    a = {'distance':replace(a,ortho_km=-1), 'climat':replace(a,neige=((),))}.get(cas, a)
    sc = {'vitesse':replace(SC,vitesse=0),'horizon':replace(SC,horizon=-1),'mois':replace(SC,mois=13)}.get(cas,SC)
    with pytest.raises(ValueError):
        m.etiquetage(reseau([a]), sc, besoins(vivre=-1 if cas=='capacite' else 3))


def test_mois_climat_attente_et_stock():
    ch = [arc('premier','S','A',30), arc('dernier','A','T',1,(2,))]
    n = reseau(ch)
    s = replace(SC,horizon=63)
    for fn in (m.depots_pl, m.depots_plne):
        r = fn(n,s,besoins(vivre=31),ch)
        assert r['arcs_fermes']==['dernier'] and not r['faisable'] and r['calendrier']==[0,30,31]
        assert fn(n,replace(s,mois=12),besoins(vivre=31),ch)['faisable']
    assert not m.simuler(n,s,besoins(vivre=60),ch,[0,30])['faisable']
    r = m.simuler(n,s,besoins(vivre=61),ch,[0,30])
    assert r['duree']==61 and r['deficit_eau']==59
    assert not m.simuler(n,replace(s,epsilon=58),besoins(vivre=61),ch,[0,30])['faisable']


def test_sans_attente_meme_quand_un_depart_tardif_domine():
    # Sans attente, le détour qui atteint A au jour 30 devient indispensable.
    arcs = [arc('a','S','A',1),arc('b','S','B',29),arc('c','B','A',1),arc('d','A','T',1,(1,))]
    n = reseau(arcs)
    f = {a.leg_id:[1]*12 for a in arcs}
    s = replace(SC, attente=False, horizon=32)
    assert bic.plus_tot(n,s,besoins())==31
    p = bic.front_pd(n,s,besoins(),f)['points']
    assert [(x['T'],x['E']) for x in p]==bic.force_brute(n,s,besoins(),f)==[(31,3100)]
    assert bic.plne_epsilon(n,s,besoins(),f,100)['statut']=='infaisable'
    assert bic.plne_epsilon(n,replace(s,attente=True),besoins(),f,200)['T']==31
    n = reseau([arc('a','S','T',1)])
    f['a'] = [1,0]+[1]*10
    assert len(bic.front_pd(n,s,besoins(),f)['points'])==1


def test_selection_h2_avec_rejets():
    n = reseau([arc('x','S','T',1,(1,)),arc('y','S','A',1),arc('z','A','T',2)])
    f = {i:[1]*12 for i in 'xyz'}
    assert bic.proportionnalite(n,SC,besoins(),f,k=1)['n']==1
    r = bic.proportionnalite(n,replace(SC,horizon=1),besoins(),f)
    assert (r['n'],r['hors_horizon'],r['fermes'])==(0,1,1)


def test_cumul_horaire_et_diagnostic():
    from src.graphs.temps_civil import bilan, diagnostic
    x = bilan(dict(arcs=['a','b'],attente=30), {'a':(7.1,1),'b':(6.2,1)}, 7)
    assert x['ecart']==-.7 and x['plafond_etapes']==3 and x['depassements']==1
    assert diagnostic(reseau([]),[],None)=='graphe'
    net = reseau([arc('a','S','T',1)])
    assert diagnostic(net,[],None)=='calendrier'
    assert diagnostic(net,[{}],None)=='budget'


def test_grille_riviere_coupure_et_candidats(monkeypatch):
    import numpy as np
    import pandas as pd
    from src.geonet import relief, reseau as constructeur
    from tools.neo4j_civil import distance
    grille = dict(nord=1.,ouest=0.,pas=.01,z=np.zeros((2,4)))
    terre = np.ones((2,4),bool)
    terre[:,2] = False
    eau = np.zeros_like(terre)
    eau[:,1] = True
    monkeypatch.setattr(relief,'grille',lambda *a:grille)
    monkeypatch.setattr(relief,'masques',lambda *a:dict(terre=terre,fleuve=eau))
    gc = relief.graphe_cout((0,1,0,1),gue_h=3)
    assert gc['G'][0,1] - gc['G'][1,0] == pytest.approx(3)
    assert relief.corridors(gc,relief.centre(grille,0,0),[relief.centre(grille,0,3)]) == [None]
    df = pd.DataFrame({'lat':[1,1,.99,.99],'lon':[0,.03,0,.03]})
    paires = constructeur.voisinage(df,1,0)
    assert sum(map(len,paires.values()))>=3
    arcs = [dict(de='S',vers='A',jours=2),dict(de='A',vers='T',jours=3)]
    assert distance(arcs,'T',inverse=True)['S']==5 and 'S' not in distance(arcs,'T')


def test_orbis_sentinelles_et_extremites():
    from src.geodata.harmonise import orbis
    n, e = orbis()
    assert not ((n.lon==0)&(n.lat==0)).any()
    assert (set(e.source)|set(e.target)) <= set(n.id)
    assert len(n)==275 and len(e)==804 and (e.sinuosite<.99).sum()==134


def test_gel_historique_distinct_du_code_actuel():
    from tools import gel_geo, reference_geo
    with pytest.raises(RuntimeError, match="divergent"):
        gel_geo.verifier()
    assert reference_geo.verifier_reference().startswith('cb7270303cb1')


def test_construction_sur_deux_rives_sans_faux_pont(monkeypatch):
    """Le voisinage peut traverser l'eau. Seuls les trajets réels de la grille sont conservés."""
    import numpy as np
    import pandas as pd
    import networkx as nx
    from src.geonet import reseau as r, relief

    emprise = (0.001, .048, .951, .999)
    g = dict(nord=1.,ouest=0.,pas=.01,z=np.array([[9,7,0,8,8]]*5))
    terre = np.ones((5,5),bool)
    terre[:,2] = False
    fleuve = np.zeros_like(terre)
    fleuve[:,1] = True
    def grille(o,e,s,n,facteur):
        assert (o,e,s,n)==pytest.approx((0,.05,.95,1))
        return g
    monkeypatch.setattr(relief,'grille',grille)
    monkeypatch.setattr(relief,'masques',lambda *a:dict(terre=terre,fleuve=fleuve))
    xy=[(.005,.995),(.015,.965),(.035,.995),(.045,.965)]
    lieux=pd.DataFrame([dict(place_id=i,lon=x,lat=y,nom=i,eau="non",vivres="non",
                            hyp_ressources="",achemenide=False,types="",periodes="")
                        for i,(x,y) in zip("SABT",xy)])
    monkeypatch.setattr(r,'lieux',lambda *a:lieux)
    monkeypatch.setattr(r,'routes',lambda *a:[dict(coords=[(.005,.985),(.015,.985)],source="test",
                          nom="",connu=True,statut="attestée non datée",code_periode="")])
    with pytest.raises(ValueError,match='fleuves'):
        r.construire(emprise,selection="protocole",points_eau_fleuves=True)
    net=r.construire(emprise,selection="protocole",k_voisins=3,raccord_km=1.3)
    graph=nx.DiGraph((x["de"],x["vers"]) for x in net["liens"])
    assert nx.has_path(graph,"S","A") and nx.has_path(graph,"B","T")
    assert not nx.has_path(graph,"S","T")
    assert net["comptes"]["points_eau"]==0
    doc=[x for x in net["liens"] if x["classe"]=="documentée"]
    assert [x["gue_h"] for x in doc]==[3,0]
    assert doc[0]["coords"]==doc[1]["coords"][::-1]
    assert all(x["statut_liaison"]=="hypothétique" for x in net["liens"] if x not in doc)


def test_import_civil_ne_valide_pas_un_lot_incomplet():
    """Contrôle du contenu avant transaction sur S2. Un lot tronqué doit laisser ready faux."""
    from tools import neo4j_civil as nc
    import json
    gel=json.loads((nc.geo.CONF/"S2"/"resultats.json").read_text(encoding="utf8"))['gel']
    class Recepteur:
        def __init__(self, incomplet):
            self.incomplet=incomplet
            self.pret=False
            self.etapes={}
        def run(self,requete,**params):
            if 'p.ready=true' in requete:
                self.pret=True
        def scalar(self,requete,**params):
            if 'cells' in params:
                return len(params['cells'])
            rows=params['rows']
            if requete==nc.STEP:
                for x in rows:
                    assert x['hours']>0 and x['days']>=1 and len(x['dry'])==12
                    self.etapes[x['uid']]=x['hours']
                if self.incomplet:
                    return len(rows)-1
            return len(rows)
    faux=Recepteur(True)
    with pytest.raises(ValueError,match="manquante"):
        nc.importer_reseau(faux,'S2',gel)
    assert not faux.pret
    ok=Recepteur(False)
    assert nc.importer_reseau(ok,'S2',gel)['etapes']==len(ok.etapes)==626
    assert ok.pret
    with pytest.raises(ValueError,match="incompatible"):
        nc.importer_reseau(ok,'S2','gel absent')


def test_empreintes_identifiees_sans_requalification():
    from tools.verifier_ro import ecarts_documentes, verifier_protocoles
    controles=verifier_protocoles()
    ecarts={k for k,v in controles.items() if not v}
    assert len(ecarts)==6 and ecarts==ecarts_documentes()
    assert "src/optimization/exact.py" in ecarts and controles['experiments/PROTOCOL_v2.md']
