"""Second calcul par les fonctions de référence, ordre inversé et retour aux segments fins."""
import csv,math,gzip,sys
from types import SimpleNamespace
from etat_b import B
from entrees import charge,csv_ecrire,MOIS,CODES
from src.geonet import modele as M,bicritere as bic
from src.logistics import model as lm


def controle(code):
    ref,arcs,f,zones,_=charge(code)
    lookup={a['leg_id']:a for a in arcs}
    zs={z['zone_id']:z['neige'] for z in zones}
    def fabriquer(strict):
        out=[]
        for a in reversed(arcs):
            sn=tuple(zs[a['zone_id']])
            ferm=tuple(i+1 for i,n in enumerate(sn) if n>=1 and a['alt_max']>=2200)
            d=max(1,math.ceil(a['heures']/7)) if strict else a['jours']
            out.append(lm.Arc(a['leg_id'],a['de'],a['vers'],'étape','civil',d,a['alt_max'],(),(sn,),fermeture=ferm))
        return M.ReseauGeo(code,out,{},{},{},ref['o'],ref['d'],{})
    def segments(legs):
        return [j for k in legs for j in lookup[k]['liens']]
    b=SimpleNamespace(vitesse=1.)
    avec_plafond=fabriquer(True)
    with (B/f'fronts_B1_{code}.csv').open(encoding='utf-8-sig') as fichier:
        plafond={int(x['mois']):int(x['T_min']) if x['T_min'] else None for x in csv.DictReader(fichier) if x['mode']=='plafond'}
    for m in MOIS:
        sc=M.scenario(m,horizon=ref['horizon'],s=.5,attente=True)
        assert bic.plus_tot(avec_plafond,sc,b)==plafond[m]
    del avec_plafond
    net=fabriquer(False)
    rows=[]
    for m in MOIS:
        sc=M.scenario(m,horizon=ref['horizon'],s=.5,attente=True)
        pts=bic.front_pd(net,sc,b,f)['points']
        for i,(x,y) in enumerate(zip(pts,ref['base']['mois'][str(m)]['points'],strict=True)):
            assert (x['T'],x['E'])==(y['T'],y['E'])
            rows.append(dict(code=code,mois=m,rang=i,T=x['T'],E=x['E'],arcs_distincts=x['arcs']!=y['arcs'],
                            segments_distincts=segments(x['arcs'])!=segments(y['arcs']),
                            arcs_reference=' '.join(y['arcs']),arcs_second_calcul=' '.join(x['arcs']),
                            dates_second_calcul=' '.join(map(str,x['departs']))))
    print(code,plafond,len(rows),sum(x['arcs_distincts'] for x in rows),sum(x['segments_distincts'] for x in rows),flush=True)
    return rows,plafond


if __name__=='__main__':
    tout=[]
    horaires=[]
    for c in CODES:
        r,p=controle(c)
        tout.extend(r)
        horaires.extend(dict(code=c,mois=m,arrivee_stricte=p[m],accord=True) for m in MOIS)
    assert len(tout)==87
    csv_ecrire('temoins_alternatifs.csv',tout)
    csv_ecrire('plafonds_dijkstra.csv',horaires)
