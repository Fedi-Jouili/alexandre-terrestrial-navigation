"""Oracles sans reprise de la fonction de transition du projet. Cas construits exclusivement pour l'audit."""
from base_audit import *
import random,itertools,math,dataclasses
import numpy as np
from src.logistics import model as m
from src.geonet import bicritere as b
from src.optimization import pareto
from ortools.linear_solver import pywraplp
from unittest.mock import patch
from scipy.optimize import linprog
def arc(i,a,z,t,ferme=()):
    return m.Arc(str(i),a,z,'A','synthétique',t,0,((20.,)*12,),((0.,)*12,),fermeture=ferme)
def net(arcs,e=(),f=(),o='S',d='T'):
    return m.Reseau("audit",arcs,{k:"oui" for k in e},{k:"oui" for k in f},{},o,d,{k:(20.,)*12 for k in 'SABT'})
def sc(H=8,**kw):
    return m.Scenario(f=1,horizon=H,**kw)
def besoins(w=2,f=4):
    return m.Besoins(1,1,1,4.5,6,25,(26,39),w,{'bagages':f})
def sol(s):
    return (s.arrivee,s.deficit) if s.faisable else None
def stat(x):
    return dict(faisable=x.faisable,statut=x.statut,solution=sol(x))
def oracle(n,s,z):
    # Exploration de TOUS les parcours bornés, y compris les circuits. Aucun élagage de dominance.
    W=z.autonomie_eau;F=z.autonomie_vivres['bagages'];fin=set()
    def walk(a,t,e,f,h):
        if h>s.epsilon or t>s.horizon or f<0:return
        if a==n.destination:fin.add((t,h));return
        if a in n.eau:e=W
        if a in n.vivres:f=F
        for l in n.arcs:
            if a!=l.de or (s.mois-1+t//30)%12+1 in l.fermeture:continue
            days=int(l.ortho_km)
            walk(l.vers,t+days,max(0,e-days),f-days,h+max(0,days-e))
        if s.attente and t<s.horizon and (f or a in n.vivres):
            walk(a,t+1,max(0,e-1),f-1 if a not in n.vivres else F,h+int(not e and a not in n.eau))
    walk(n.origine,0,W,F,0)
    return [x for x in sorted(fin) if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in fin)]
def stocks(ds,C,free,kmax):
    # Programmation sur stocks entiers et nombre de chargements. Les besoins du jeu sont entiers.
    states={(C,0):0}
    for i,d in enumerate(ds):
        after={}
        for (stock,k),cost in states.items():
            for y in range(stock,C+1):
                if y<d:continue
                q=(y-stock) if i not in free else 0
                key=(y-d,k+int(q>0))
                if key[1]<=kmax:after[key]=min(after.get(key,math.inf),cost+sum(ds[:i])*q)
        states=after
    return min(states.values(),default=None)
def rcsp():
    rng=random.Random(20261219);rows=[]
    for i in range(100):
        z=besoins(rng.randrange(4),rng.randrange(1,7));s=sc(7,attente=bool(i%2),epsilon=(0,2,8)[i%3])
        arcs=[arc(a+t,a,t,rng.randrange(1,4),(1,) if rng.random()<.12 else ()) for a in 'SAB' for t in 'ABT' if a!=t and rng.random()<.52]
        n=net(arcs,[x for x in 'SAB' if rng.random()<.4],[x for x in 'SAB' if rng.random()<.45])
        ref=oracle(n,s,z)
        v=m.plne(n,s,z,detail=True,limite_s=2)
        fr=[sol(x) for x in m.front_rcspp(n,s,z)]
        rows.append(dict(i=i,oracle=ref,etiquetage=fr,statut=v.statut,plne=sol(v),ok_front=fr==ref,ok_plne=sol(v)==next(iter(ref),None) and v.statut in ('optimal','infaisable')))
    tab('m1.csv',rows)
    return dict(cas=len(rows),sans_chemin=sum(not x['oracle'] for x in rows),ecarts_pd=sum(not x['ok_front'] for x in rows),ecarts_plne=sum(not x['ok_plne'] for x in rows))
def depots():
    rows=[]
    for ds in itertools.product((1,2,4),repeat=3):
        for free in ([],[1],[2]):
            a=[arc(j,'SAB'[j],'ABT'[j],d) for j,d in enumerate(ds)]
            n=net(a,f=['SAB'[j] for j in free]);z=besoins(f=3)
            for k in (None,0,1,2):
                ref=stocks(ds,3,free,3 if k is None else k)
                r=m.depots_pl(n,sc(20),z,a) if k is None else m.depots_plne(n,sc(20),z,a,max_depots=k)
                rows.append(dict(besoins=ds,gratuits=free,k=k,modele='M2' if k is None else 'M3',oracle=ref,cout=r.get('cout'),accord=r.get('cout')==ref))
    tab('depots.csv',rows)
    return dict(cas=len(rows),ecarts=sum(not x['accord'] for x in rows))
def extra():
    r={}
    z=besoins(f=3);a=[arc(i,'SABA'[i],'ABAT'[i],3) for i in range(4)]
    n=net(a);s=sc(20)
    for nom,fn in [('M2',m.depots_pl),('M3',m.depots_plne)]:
        d=fn(n,s,z,a)
        r['visites_repetees_'+nom]=dict(resultat=d,livraison_attendue=9,somme_affichee=sum(d["livraisons"].values()))
    n=net([arc('sa','S','A',2),arc('at','A','T',2),arc('ab','A','B',1),arc('ba','B','A',1)],f=['B'])
    r['cycle']=dict(oracle=oracle(n,sc(6),z),etiquetage=stat(m.etiquetage(n,sc(6),z)),enumeration_projet=stat(m.force_brute(n,sc(6),z)),plne=stat(m.plne(n,sc(6),z)))
    n=net([],d='S')
    r['origine_destination']=dict(etiquetage=stat(m.etiquetage(n,sc(),z)),plne=stat(m.plne(n,sc(),z)))
    n=net([arc('x','S','T',3,(1,))])
    r["fermeture"]=dict(M1=stat(m.etiquetage(n,sc(),z)),M2=m.depots_pl(n,sc(),z,n.arcs),M3=m.depots_plne(n,sc(),z,n.arcs))
    n=net([arc(1,'S','A',1),arc(2,'A','T',2)])
    r['attentes_courtes']=m.simuler(n,sc(),z,n.arcs,[0])
    r['non_contigu']=m.simuler(n,sc(),z,[arc(3,'B','T',1)])
    r['temps_nul']=stat(m.etiquetage(n,sc(vitesse=0),z))
    r['arc_negatif']=stat(m.etiquetage(net([arc(1,'S','T',-7)]),sc(),z))
    r['aucun_stock']=stat(m.etiquetage(n,sc(),besoins(0,0)))
    for name,fn in [('climat_incomplet',lambda:m.etiquetage(net([dataclasses.replace(n.arcs[0],neige=((),))]),sc(),z)),('vide_M2',lambda:m.depots_pl(n,s,z,[])),('solver_absent',lambda:m.plne(n,s,z,solveur="AUDIT_INDISPONIBLE"))]:
        try:r[name]=str(fn())
        except Exception as exc:r[name]=type(exc).__name__
    # Tests de branche par injection du code de retour, sans prétendre à une vraie interruption.
    for label in ('ABNORMAL','NOT_SOLVED','INFEASIBLE'):
        with patch.object(pywraplp.Solver,'Solve',return_value=getattr(pywraplp.Solver,label)):
            r['statut_injecte_'+label]=dict(sans_details=stat(m.plne(n,sc(),z)),detail=stat(m.plne(n,sc(),z,detail=True)),M2=m.depots_pl(n,s,z,n.arcs),M3=m.depots_plne(n,s,z,n.arcs))
    A=[];nodes=[]
    for i in range(51):
        u,v='U'+str(i),'V'+str(i);nodes.extend([u,v])
        A.extend([arc(u,'S',u,110-i),arc(v,u,v,i+1),arc('T'+v,v,'T',i+1)])
    n=net(A,e=nodes);s=sc(163,attente=False);z=besoins(60,200)
    f=oracle(n,s,z);fs=m.front_rcspp(n,s,z)
    r['troncature']=dict(attendu=len(f),obtenu=len(fs),dernier_attendu=f[-1],dernier_obtenu=sol(fs[-1]))
    r['limite_1ms_reelle']=stat(m.plne(n,s,z,detail=True,limite_s=.001))
    a=[arc(1,'S','A',2),arc(2,'A','T',2)]
    n=net(a);z=besoins(f=3)
    x=m.depots_pl(n,s,z,a);xx=m.depots_pl(n,s,z,a,besoin_extra={'2':.001})
    r['dual']=dict(cout=x['cout'],derivee=(xx['cout']-x['cout'])/.001,prix=x['duaux_besoin']['2'])
    n=net([arc('d','S','T',1)])
    f={'d':[1,0]+[1]*10}
    r["attente_forcee_geo"]=b.front_pd(n,sc(34,attente=False),z,f)
    n=net([arc('x','S','T',1),arc('y','S','T',1),arc('z','S','T',2)])
    r['equivalence']=dict(marche=m.etiquetage(n,sc(),z).arcs,taille=len(m.front_rcspp(n,sc(),z)))
    r['plafond_H2']=b.proportionnalite(net([arc('x','S','T',3),arc('y','S','A',2),arc('a','A','T',2)]),sc(1),z,{k:[1]*12 for k in ['x','y','a']})
    return r
def pareto_test():
    rng=np.random.default_rng(179)
    diffs=[]
    for k in range(50):
        x=rng.integers(0,6,(12,3));x[-1]=x[0]
        ref=np.array([not any(np.all(y<=a) and np.any(y<a) for y in x) for a in x])
        if not(np.array_equal(m.efficaces(x),ref) and np.array_equal(pareto.nondominated_mask(x),ref)):diffs.append(k)
    x=np.array([[0,4],[2,3],[4,0],[2,3]],float)
    return dict(cas=50,ecarts=diffs,F=x.tolist(),efficaces=m.efficaces(x).tolist(),supportees=m.supportees(x,m.efficaces(x)).tolist(),epsilon=m.epsilon_contrainte(x,0,1,3))
if __name__=='__main__':
    d={}
    for func in [rcsp,depots,extra,pareto_test]:
        d[func.__name__]=func();save('contre_tests.json',d)
        print(func.__name__,str(d[func.__name__])[:110])
