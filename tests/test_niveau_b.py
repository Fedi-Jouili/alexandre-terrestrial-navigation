"""Tests ciblés de B1 à B6 sur des exemples indépendants des solutions comparées."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import json
import sys

import pandas as pd
import pytest

from src.evaluation.final_numbers import bilan_saisonnier
from src.graphs import availability_v2 as av, civil

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'NIVEAU_B'))
try:
    from temps import Calcul, journalier
    from effets import comparer
    from stabilite import relations
finally:
    sys.path.pop(0)


def test_fermeture_pendant_etape_et_frontiere_annee():
    neige=[1]+[0]*11
    f=[.5]+[0]*11
    # Décembre, un jour disponible. Trois jours de travail dont deux à demi-vitesse.
    assert journalier(3,neige,2199,f,11,29)==(5,200,4)
    assert journalier(3,neige,2200,f,11,29) is None
    assert journalier(1,neige,2200,f,11,29)==(1,0,0)
    assert journalier(2,neige,2100,f,0,29)==(3,50,1)


@pytest.mark.parametrize('mois,jour',[(11,27),(0,26),(8,0),(6,29)])
def test_calendrier_contre_boucle_journaliere(mois,jour):
    neige=[2 if i%3==0 else 0 for i in range(12)]
    fractions=[i/10 if i<10 else .25 for i in range(12)]
    for d in (1,2,8,21,31,60):
        travaille=sec=sn=t=0
        while travaille<2*d:
            m=(mois+(jour+t)//30)%12
            travaille+=1 if neige[m] else 2
            sn+=bool(neige[m])
            sec+=fractions[m]
            t+=1
        assert journalier(d,neige,1000,fractions,mois,jour)==(t,round(100*sec),sn)


@pytest.mark.parametrize('libre,report,pauses',list(product([False,True],repeat=3)))
def test_separation_attente_depart_et_chemin(libre,report,pauses):
    # S-A-T, ou S-B-T. Arrivée en A à la fin du premier mois. Le dernier arc
    # coûte 1 jour d'exposition en janvier et zéro à partir du jour 30.
    c=Calcul.__new__(Calcul)
    c.H,c.o,c.d=33,'S','T'
    c.temoins={1:[{'arcs':['sa','at']}]}
    c.arcs={'sa':dict(de='S',vers='A',jours=29),'at':dict(de='A',vers='T',jours=1),
            'sb':dict(de='S',vers='B',jours=28),'bt':dict(de='B',vers='T',jours=2)}
    c.retour={'S':30,'A':1,'B':2,'T':0}
    c.neige={'n':[0]*12}
    c.frac={'sa':[0]*12,'at':[1]+[0]*11,'sb':[0]*12,'bt':[.25]*12}
    c.out=defaultdict(list)
    for k,a in c.arcs.items():
        a.update(zone_id='n',alt_max=0)
        c.out[a['de']].append(k)
    f=c.resoudre(1,c.preparer('nominal'),libre=libre,report=report,pauses=pauses,limite_depart=29)
    # Énumération des horaires et trajets entiers, aucune relaxation de graphe.
    vals=set()
    for depart,pause in product(range(4 if report else 1),range(4 if pauses else 1)):
        arrivee=depart+pause+30
        if arrivee<=33:
            vals.add((arrivee,0 if depart+pause else 100))
            if libre:
                vals.add((arrivee,50))
    front=[(t,e) for t,e in sorted(vals) if not any((s,q)!=(t,e) and s<=t and q<=e for s,q in vals)]
    assert [x[:2] for x in f]==front
    assert not any(x[4] for x in f)  # Plusieurs horaires ne créent pas plusieurs tracés.


def test_ex_aequo_deux_traces_et_absences():
    c=Calcul.__new__(Calcul)
    c.o,c.d,c.H='S','T',1
    c.retour={'S':1,'T':0}
    x=c.resoudre(1,lambda u,m,j:[('T',1,7,'a',1),('T',1,7,'b',1)])
    assert len(x)==1 and x[0][4]
    q=(2,7,'x',False)
    d=comparer({1:None,2:None,3:q,4:q},{1:q,2:None,3:None,4:q})
    assert (d['communs'],d['gains'],d['pertes'],d['absents'],d['egaux'])==(1,1,1,1,1)


def test_cypher_profil_cible_uniquement():
    assert civil.requete_arcs('S1',True)==civil.Q_ARCS
    for code in ('S2','S3','X1'):
        assert 'USING INDEX r:GEO_STEP(scenario,leg)' in civil.requete_arcs(code,True)
        assert civil.requete_arcs(code,False)==civil.Q_ARCS
        assert civil.Q_ARCS_INDEX.split('RETURN')[1]==civil.Q_ARCS.split('RETURN')[1]


def test_choix_budget_et_borne_dijkstra():
    from dashboard.components.civil import resume_choix
    p=dict(T=6,E=150,attente=1,arcs=['a'],km=11)
    v=dict(code='S3',mois=7,points=[dict(T=5,E=200),p],choix=p,dijkstra=5,param=dict(horizon=10),budget=1.5)
    t=' '.join(resume_choix('B',v))
    assert 'Arrivée 6 j' in t and 'Dijkstra, 5 j' in t
    with pytest.raises(ValueError):
        resume_choix('B',dict(v,budget=1.49))
    assert 'budget' in ' '.join(resume_choix('B',dict(v,choix=None,motif='budget')))


def test_denominateurs_abc_complets():
    a=json.loads((ROOT/'results/final/abc_summary.json').read_text(encoding='utf8'))
    assert bilan_saisonnier(a)==((7,17),(0,51),4)
    a['A_irrealisables_par_mois'][0]['cas']-=1
    with pytest.raises(ValueError,match="Totaux"):
        bilan_saisonnier(a)
    a['A_irrealisables_par_mois'].pop()
    with pytest.raises(ValueError,match="Périodes"):
        bilan_saisonnier(a)


def test_groupes_et_independance_des_traditions():
    x=pd.DataFrame(dict(groupe=['u','u','v'],verdict=['contradiction','concordance','différence de contexte'],
                        independantes=[True,False,False],tradition_a=[av.TRAD_ARR]*3,
                        tradition_b=[av.TRAD_VUL,av.TRAD_ARR,av.TRAD_ARR]))
    d=av.bilan_comparaisons(x,pd.Series(['divergence']))
    assert d['paires']==3 and d['groupes']==2 and d['paires_independance_etablie']==1
    assert d['groupes_avec_contradiction']==d['groupes_contexte_seulement']==1
    assert d['groupes_concordants_seulement']==0


def test_relation_incomplete_est_detectee():
    assert relations([('a','b',3),('b','c',3)])==[('a','b','c')]
    assert relations([('a','b',3),('b','c',3),('a','c',4)])==[]
