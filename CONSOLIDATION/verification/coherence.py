"""Contrôle exhaustif et mise à niveau transactionnelle de la seule propriété GEO_STEP.hours."""
from socle import *
from base_locale import restauration,local,etat,connect,DUMP
from profils import empreinte
from src.graphs import civil
from src.geonet import modele,bicritere
from tools.reference_geo import verifier_reference
from dashboard.services import provenance_civile as preuve
import gc

Q="""MATCH (a:Place)-[r:GEO_STEP {scenario:$id}]->(b:Place)
OPTIONAL MATCH (c:ClimateCell {cell_id:r.cell})
RETURN r.uid,r.leg,r.hours,r.active,a.place_id,b.place_id,r.days,r.alt,r.dry,r.cell,c.snow,r.segments"""
SEG="""MATCH (:GeoScenario {scenario_id:$id})-[:USES_SEGMENT]->(x:GeoSegment)
RETURN x.uid,x.status,x.period,x.source,x.course,x.km,x.alt,x.kind,x.lon,x.lat"""
MAJ="""UNWIND $rows AS v
MATCH ()-[r:GEO_STEP {uid:v.uid}]->()
WHERE r.hours IS NULL AND r.scenario=v.scenario AND r.leg=v.leg AND r.days=v.jours
SET r.hours=v.heures
RETURN count(r) AS n"""


def donnees(code,typ,controle):
    p=PRIVE/f'{code}_{typ}.json'
    assert sha(p)==controle['sha_'+typ]
    return {x['uid']:x for x in lire(p)}


def reference():
    ref=lire(PRE/'profils.json')
    assert ref['gel']==verifier_reference()
    assert sha(DUMP)==lire(PRE/'sauvegarde.json')['sha256']
    return ref


def verifier(g,ref,code,complet=True,apres=False):
    ctl=ref['controles'][code]
    ident='GEO-'+code
    attendus=donnees(code,'etapes',ctl)
    segments=donnees(code,'segments',ctl)
    present=positions=actifs=0
    vus=set()
    with g.driver.session(database=g.database,fetch_size=400) as s:
        if complet:
            for r in s.run(SEG,id=ident):
                uid,*v=r.values()
                assert empreinte(v)==segments.pop(uid)['signature'],uid
            assert not segments
            print('Segments conformes',code,flush=True)
        q=Q if complet else """MATCH ()-[r:GEO_STEP {scenario:$id}]->()
          RETURN r.uid,r.leg,r.hours,r.active,r.days,size(r.segments)"""
        for ligne in s.run(q,id=ident):
            uid,leg,h,actif,*v=ligne.values()
            a=attendus.pop(uid)
            assert uid==ident+'/'+leg
            if complet:
                assert empreinte(v)==a['signature'],uid
                positions+=len(v[-1])
                vus.update(v[-1])
            else:
                assert a['jours']==v[0]
                positions+=v[1]
            if h is not None:
                present+=1
                assert h==a['heures'],uid
            actifs+=int(actif)
    assert not attendus and positions==ctl['positions']
    if complet:
        assert len(vus)==ctl['segments']
    assert present==(ctl['etapes'] if apres else 0),(code,present,apres)
    return dict(n=ctl['etapes'],actifs=actifs,heures=present,positions=positions,
        signatures_integrales=complet,segments=ctl['segments'],ecarts=0)


def vecteurs(g,code,ref,apres):
    res=lire(CONF/code/'resultats.json')
    params,net,_,b,f=civil.charger(g,code,1)
    assert params['gel']==res['gel']==ref['gel']
    assert params['heures']==7 and params['kappa']==.75
    assert len(net.horaires)==(len(net.arcs) if apres else 0)
    sols=g.run("""MATCH (:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x:GeoSolution)
        RETURN x.month AS m,x.rank AS r,x.legs AS k,x.departures AS d,x.days AS t,x.dry_exposure_days AS e""",id='GEO-'+code)
    stock={(x['m'],x['r']):x for x in sols}
    assert len(stock)==len(sols)
    serie=[]
    for mois in civil.MOIS:
        sc=modele.scenario(mois,horizon=params['horizon'],s=params['facteur'],attente=True)
        pts=bicritere.front_pd(net,sc,b,f)['points']
        old=res['base']['mois'][str(mois)]
        assert len(pts)==len(old['points'])
        assert bicritere.plus_tot(net,sc,b)==old['plus_tot']==(pts[0]['T'] if pts else None)
        for i,(x,y) in enumerate(zip(pts,old['points'],strict=True)):
            assert all(x[k]==y[k] for k in ('T','E','arcs','departs','attente'))
            z=stock.pop((mois,i))
            assert (z['k'],z['d'],z['t'],round(z['e']*100))==(y['arcs'],y['departs'],y['T'],y['E'])
            serie.append([mois,i,x['T'],x['E'],x['attente'],x['arcs'],x['departs']])
    assert not stock
    return dict(solutions=len(serie),mois=4,sha256=empreinte(serie))


def controle(g,ref,apres=False,complet=True):
    sortie={}
    for code in CODES:
        a=verifier(g,ref,code,complet,apres)
        a['fronts']=vecteurs(g,code,ref,apres)
        sortie[code]=a
        print(code,a['n'],a['heures'],a['fronts']['solutions'],flush=True)
        gc.collect()
    assert sum(x['fronts']['solutions'] for x in sortie.values())==87
    return sortie


def synchroniser(g,ref):
    # Toutes les écritures ou aucune. Un changement concurrent de jours ou d'heures annule le lot.
    with g.driver.session(database=g.database) as s, s.begin_transaction(timeout=600) as tx:
        total=0
        for code in CODES:
            ident='GEO-'+code
            arcs=donnees(code,'etapes',ref['controles'][code])
            rows=[dict(uid=k,scenario=ident,leg=k.split('/')[1],jours=a['jours'],heures=a['heures']) for k,a in arcs.items()]
            for j in range(0,len(rows),1500):
                batch=rows[j:j+1500]
                n=tx.run(MAJ,rows=batch).single()['n']
                assert n==len(batch)
                total+=n
            # Contrôle de toutes les valeurs dans la transaction avant son unique validation.
            for uid,h in tx.run('MATCH ()-[r:GEO_STEP {scenario:$s}]->() RETURN r.uid,r.hours',s=ident):
                assert arcs.pop(uid)['heures']==h
            assert not arcs
        assert total==149258
        tx.commit()
    return total


def passage(nom,ref):
    avant=etat()
    assert avant==lire(PRE/'sauvegarde.json')['avant']
    with connect() as g:
        etapes=controle(g,ref)
        ecrire(nom+'_avant.json',etapes)
        if nom=='usage':
            assert etapes==lire(PRE/'clone_avant.json')
        n=synchroniser(g,ref)
        print('Transaction validée',n,flush=True)
        apres=controle(g,ref,True,False)
        assert all(apres[k]['fronts']==etapes[k]['fronts'] for k in CODES)
        v=civil.resoudre(g,'S3',7)
        detail=preuve.provenance(v,g)
        assert all(not a['heures_absentes'] for a in detail)
        assert round(sum(round(a['heures'],2) for a in detail),2)==v['choix']['horaire']['heures']
        apres_statut=etat()
        assert all(avant[k]==apres_statut[k] for k in ('nodes','relationships','version'))
        assert all(x['n']==x['h'] for x in apres_statut['etapes'])
        ecrire(nom+'_apres.json',dict(maj=n,etapes=apres,etat=apres_statut,
            gel=ref['gel'],S3_juillet=v['choix']['horaire'],profils=sha(PRE/'profils.json'),
            sauvegarde=sha(DUMP),programme=sha(Path(__file__))))
        print('Contrôles avant et après validés',nom,flush=True)


if __name__=='__main__':
    ref=reference()
    if sys.argv[1:]==['essai']:
        with restauration():
            passage('clone',ref)
    elif sys.argv[1:]==['synchroniser']:
        local()
        assert not (PRE/'usage_apres.json').exists()
        v=lire(PRE/'clone_apres.json')
        assert v['maj']==149258 and v['sauvegarde']==sha(DUMP) and v['profils']==sha(PRE/'profils.json')
        assert v['programme']==sha(Path(__file__))
        passage('usage',ref)
    elif sys.argv[1:]==['lire']:
        local()
        with connect() as g:
            ecrire('lecture_courante.json',controle(g,ref,True,False))
