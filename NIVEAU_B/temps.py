"""Programmation dynamique de sensibilité sur le graphe des étapes archivées."""
from entrees import B, charge, csv_ecrire, protocole, CODES, MOIS
import csv, itertools, math, sys
from collections import defaultdict
from functools import lru_cache

VARIANTES=('nominal','plafond','journalier','stations','bas','haut')
BUDGETS=(0,25,40,50,55,65,100)
INF=10**12


def journalier(d,neige,altitude,frac,mois,jour):
    """Découpage aux frontières mensuelles, y compris le changement d'année."""
    reste=2*d
    duree=enneiges=0
    expo=0.
    while reste>0:
        sn=neige[mois]>=1
        if sn and altitude>=2200:
            return None
        vitesse=1 if sn else 2
        jours=min(30-jour,(reste+vitesse-1)//vitesse)
        reste-=jours*vitesse
        duree+=jours
        enneiges+=jours*sn
        expo+=100*jours*frac[mois]
        mois,jour=(mois+1)%12,0
    return duree,round(expo),enneiges


def mouvement(a,fr,sn,mode,m,j):
    alt=a['alt_max']+{'haut':400,'bas':-400}.get(mode,0)
    d=a['jours']
    if mode=='plafond':
        d=max(1,math.ceil(a['heures']/7))
    if mode=='journalier':
        return journalier(d,sn,alt,fr,m,j)
    neige=sn[m]>=1
    if neige and alt>=2200:
        return None
    jours=d*(1+neige)
    return jours,round(100*jours*fr[m]),jours*neige


class Calcul:
    def __init__(self,code):
        self.code=code
        r,arcs,frac,zones,self.retour=charge(code)
        self.H,self.o,self.d=r['horizon'],r['o'],r['d']
        self.temoins={int(k):v['points'] for k,v in r['base']['mois'].items()}
        self.out=defaultdict(list)
        self.arcs={a['leg_id']:a for a in arcs}
        for a in arcs:
            self.out[a['de']].append(a['leg_id'])
        self.neige={z['zone_id']:z['neige'] for z in zones}
        self.frac=frac
        with (B/f'mailles_{code}.csv').open(encoding='utf-8-sig') as f:
            self.stations={x['arc']:x['variante'] for x in csv.DictReader(f)}
        assert self.arcs.keys()==self.stations.keys()

    def arc(self,k,mode,m,j):
        a=self.arcs[k]
        zone=self.stations[k] if mode=='stations' else a['zone_id']
        return mouvement(a,self.frac[k],self.neige[zone],mode,m,j)

    def preparer(self,mode):
        # Un vecteur par mois. La réévaluation journalière dépend aussi du jour de départ.
        @lru_cache(maxsize=15000 if mode=='journalier' else None)
        def adj(u,m,j):
            out=[]
            for k in self.out[u]:
                a=self.arcs[k]
                v=a['vers']
                if v not in self.retour:
                    continue
                x=self.arc(k,mode,m,j)
                if x:
                    out.append((v,x[0],x[1],k,self.retour[v]+x[0]))
            return out
        return adj

    def resoudre(self,mois,adj,mode='nominal',libre=True,report=True,pauses=True,limite_depart=None):
        # Tout état après le départ est distinct de l'origine virtuelle avant le départ.
        # La valeur retient un représentant et un booléen d'ex æquo de tracés.
        H=self.H
        if self.o not in self.retour:
            return []
        if not libre:
            if not self.temoins[mois]:
                return []
            trace=self.temoins[mois][0]['arcs']
        cible=self.d if libre else len(trace)
        etats=[{} for _ in range(H+1)]
        racine=self.o if libre else 0
        def propositions(u,t):
            m=(mois-1+t//30)%12
            j=t%30 if mode=='journalier' else 0
            if libre:
                return adj(u,m,j)
            k=trace[u]
            x=self.arc(k,mode,m,j)
            return [(u+1,x[0],x[1],k,x[0])] if x else []
        def avancer(u,t,e,legs,dates,multiple):
            restant=H-t
            for v,d,co,k,borne in propositions(u,t):
                if borne>restant:
                    continue
                bucket=etats[t+d]
                old=bucket.get(v)
                total=e+co
                if old is None or total<old[0]:
                    bucket[v]=(total,legs+(k,),dates+(t,),multiple)
                elif total==old[0] and not old[3] and (multiple or old[1][-1]!=k or old[1][:-1]!=legs):
                    bucket[v]=(*old[:3],True)
        front=[]
        best=INF
        for t in range(H+1):
            if t==0 or report and (limite_depart is None or t<=limite_depart):
                avancer(racine,t,0,(),(),False)
            for u,x in etats[t].items():
                if u==cible:
                    if x[0]<best:
                        best=x[0]
                        front.append((t,*x))
                    continue
                if t==H:
                    continue
                if pauses:
                    old=etats[t+1].get(u)
                    if old is None or x[0]<old[0]:
                        etats[t+1][u]=x
                    elif x[0]==old[0] and not old[3] and (x[3] or x[1]!=old[1]):
                        etats[t+1][u]=(*old[:3],True)
                avancer(u,t,*x)
        return front

    def etapes(self):
        lignes=[]
        for mois,pts in self.temoins.items():
            for rang,p in enumerate(pts):
                t=e=0
                for i,(k,dep) in enumerate(zip(p['arcs'],p['departs'],strict=True)):
                    m,j=(mois-1+dep//30)%12,dep%30
                    a=self.arcs[k]
                    d,co,sn=self.arc(k,'nominal',m,j)
                    q=self.arc(k,'journalier',m,j)
                    lignes.append(dict(code=self.code,mois=mois,rang=rang,etape=i+1,arc=k,depart=dep,attente=dep-t,
                        heures=a['heures'],jours_hors_neige=a['jours'],ecart_h=round(a['heures']-7*a['jours'],2),
                        plafond=math.ceil(a['heures']/7),duree=d,neige=sn,traverse_mois=j+d>30,
                        fermeture_journaliere=q is None,duree_journaliere=q[0] if q else None,
                        delta_neige=q[2]-sn if q else None,delta_E=q[1]-co if q else None,
                        maille=a['zone_id'],autre_maille=self.stations[k],
                        fermeture_autre_maille=self.arc(k,'stations',m,j) is None,
                        fermeture_haut=self.arc(k,'haut',m,j) is None))
                    t=dep+d
                    e+=co
                assert (t,e)==(p['T'],p['E'])
        return lignes

    def grilles(self,mois,mode,front,libre,report,pauses,horizons):
        for horizon,pct in itertools.product(horizons,BUDGETS):
            budget=self.H*pct
            x=next((q for q in front if q[0]<=horizon and q[1]<=budget),None)
            pause=None
            if x:
                t=0
                e=0
                pause=-x[3][0]
                u=self.o
                for k,dep in zip(x[2],x[3],strict=True):
                    assert dep>=t and u==self.arcs[k]['de']
                    u=self.arcs[k]['vers']
                    d,co,_=self.arc(k,mode,(mois-1+dep//30)%12,dep%30)
                    pause+=dep-t
                    t,e=dep+d,e+co
                assert u==self.d and (t,e)==x[:2] and (report or x[3][0]==0) and (pauses or pause==0)
            yield dict(code=self.code,mois=mois,mode=mode,horizon=horizon,budget_pct=pct,budget=budget,
                 libre=int(libre),report=int(report),pauses=int(pauses),faisable=x is not None,
                 T=x[0] if x else None,E=x[1] if x else None,depart=x[3][0] if x else None,
                 attente_interne=pause,ex_aequo=x[4] if x else None,
                 arcs=' '.join(x[2]) if x else '',dates=' '.join(map(str,x[3])) if x else '')


def calcul(code,lot):
    c=Calcul(code)
    rows=[]
    fronts=[]
    if lot=='B1' and any(c.temoins.values()):
        csv_ecrire('etapes_'+code+'.csv',c.etapes())
    for mode in (VARIANTES if lot=='B1' else ['nominal']):
        adj=c.preparer(mode)
        for m in MOIS:
            combis=[(1,1,1)] if lot=='B1' else itertools.product((0,1),repeat=3)
            for libre,report,pauses in combis:
                front=c.resoudre(m,adj,mode,libre,report,pauses,limite_depart=29 if lot=="B2" else None)
                if lot=='B1' and mode=='nominal' and libre and report and pauses:
                    assert [q[:2] for q in front]==[(p['T'],p['E']) for p in c.temoins[m]],(code,m,len(front))
                hs=[c.H] if lot=='B1' else [c.H,4*c.H//5]
                rows.extend(c.grilles(m,mode,front,libre,report,pauses,hs))
                fronts.append(dict(code=code,mois=m,mode=mode,libre=libre,report=report,pauses=pauses,
                    n=len(front),T_min=front[0][0] if front else None,E_min=front[-1][1] if front else None,
                    ex_aequo=sum(x[4] for x in front),vecteurs=' '.join(f'{x[0]}/{x[1]}' for x in front)))
        adj.cache_clear()
        print(code,lot,mode,len(rows),flush=True)
    csv_ecrire(lot+'_'+code+'.csv',rows)
    csv_ecrire('fronts_'+lot+'_'+code+'.csv',fronts)


if __name__=='__main__':
    protocole()
    for lot in sys.argv[1:] or ('B1','B2'):
        assert lot in ('B1','B2')
        if lot=='B2':
            assert all((B/('B1_'+c+'.csv')).exists() for c in CODES)
        for code in CODES:
            calcul(code,lot)
