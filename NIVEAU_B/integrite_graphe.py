"""Validation des listes de références et des témoins importés sur restauration isolée."""
import gc, json
import pandas as pd
from clone import clone,connect,journal
from etat_b import B,R,lire,ecrire
from entrees import CODES,MOIS,charge,csv_ecrire
from src.graphs import civil
from src.geonet import bicritere as bic,modele
from profils import INDEX

REQUETE="""
MATCH (a:Place)-[r:GEO_STEP {scenario:$id}]->(b:Place)
OPTIONAL MATCH (c:ClimateCell {cell_id:r.cell})
RETURN r.leg,a.place_id,b.place_id,r.days,r.hours,r.alt,r.dry,r.cell,c.snow,r.segments,r.active
"""


def controler(g,code):
    ref,arcs,frac,zones,_=charge(code)
    ident="GEO-"+code
    attendus={x["leg_id"]:x for x in arcs}
    meteo={z["zone_id"]:(f'clim2deg:{z["lat"]:+.1f}:{z["lon"]:+.1f}',z["neige"]) for z in zones}
    segments=set(x['id'] for x in g.run("MATCH (:GeoScenario {scenario_id:$id})-[:USES_SEGMENT]->(s:GeoSegment) RETURN s.uid AS id",id=ident))
    vus=set()
    nb=npositions=actifs=0
    with g.driver.session(database=g.database) as s:
        for row in s.run(REQUETE,id=ident):
            k,u,v,d,h,alt,secheresse,cell,neige,ids,actif=row.values()
            a=attendus.pop(k)
            assert (u,v,d,h,alt,secheresse)==(a['de'],a['vers'],a['jours'],a['heures'],a['alt_max'],frac[k])
            assert (cell,neige)==meteo[a['zone_id']]
            assert ids and ids==[ident+'/'+str(i) for i in a['liens']] and all(i in segments for i in ids)
            nb+=1
            npositions+=len(ids)
            actifs+=actif
            vus.update(ids)
    assert not attendus and vus==segments
    del arcs,frac
    gc.collect()
    p,net,sc,b,f=civil.charger(g,code,1)
    assert p["nombre"]==[nb,actifs]
    solutions=g.run("MATCH (s:GeoScenario {scenario_id:$id})-[:HAS_SOLUTION]->(x:GeoSolution) RETURN x.month AS m,x.rank AS r,x.legs AS k,x.departures AS d,x.days AS t,x.dry_exposure_days AS e",id=ident)
    stock={(x['m'],x['r']):x for x in solutions}
    assert len(stock)==len(solutions)
    for mois in MOIS:
        sc=modele.scenario(mois,horizon=p['horizon'],s=p['facteur'],attente=True)
        pts=bic.front_pd(net,sc,b,f)['points']
        old=ref["base"]["mois"][str(mois)]["points"]
        assert len(pts)==len(old)
        for i,(x,y) in enumerate(zip(pts,old,strict=True)):
            assert all(x[k]==y[k] for k in ('T','E','arcs','departs','attente'))
            z=stock.pop((mois,i))
            assert (z['k'],z['d'],z['t'],round(z['e']*100))==(y['arcs'],y['departs'],y['T'],y['E'])
    assert not stock
    return dict(etapes=nb,actives=actifs,segments=len(vus),positions=npositions,temoins=len(solutions),ecarts=0)


def isoles(g):
    import pyogrio
    lieux=set(pd.read_csv(R/'Data/processed/places.csv',usecols=['place_id']).place_id)
    extension=set(pyogrio.read_dataframe(R/'Data/processed/geo/lieux_pleiades_zone.gpkg',columns=['place_id'],read_geometry=False).place_id)
    liens=pd.read_csv(R/'Data/processed/historical_connections.csv')
    incidences=set(liens.from_place)|set(liens.to_place)
    rows=[]
    for x in g.run('MATCH (p:Place) WHERE NOT (p)--() RETURN p.place_id AS id ORDER BY id'):
        k=x['id']
        rows.append(dict(place_id=k,socle=k in lieux,extension=k in extension,mention_connexion=k in incidences,
                         constat="mention dans la table à examiner" if k in incidences else "aucune incidence dans la table historique"))
    if rows:
        csv_ecrire("lieux_isoles.csv",rows)
    return {k:sum(r[k] for r in rows) for k in ('socle','extension','mention_connexion')}|{'total':len(rows)}


if __name__=='__main__':
    assert civil.Q_ARCS_INDEX==INDEX
    with clone('liens') as start:
        start()
        with connect() as g:
            journal("isoles",isoles(g))
            for c in CODES:
                journal(c,controler(g,c))
                gc.collect()
