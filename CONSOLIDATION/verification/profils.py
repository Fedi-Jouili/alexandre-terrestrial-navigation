"""Confronter les heures exactes des profils à celles des étapes sélectionnées pour l'import."""
import gzip, gc
from socle import *
from tools.neo4j_civil import charger_entrees, distance
from tools.reference_geo import verifier_reference
from tools.run_geo_confirmatoire import BASE
from src.geonet import modele as M


def empreinte(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()


def extraire(code,h,gel):
    d=CONF/code
    for f in ['entrees.json.gz','reseau.json.gz','resultats.json']:
        p=d/f
        assert sha(p)==h[p.relative_to(R).as_posix()]
    ref=lire(d/'resultats.json')
    ident='GEO-'+code
    with gzip.open(d/'reseau.json.gz','rt',encoding='utf8') as f:
        r=json.load(f)
    assert r['gel']==gel==ref['gel']
    raw=charger_entrees(d/'entrees.json.gz')
    et,fr=raw['et'],raw['fractions']
    src=distance(et['arcs'],ref['o'])
    dst=distance(et['arcs'],ref['d'],True)
    arcs=[a for a in et['arcs'] if src.get(a['de'],9999)+a['jours']+dst.get(a['vers'],9999)<=ref['horizon']] or et['arcs']
    zones={z["zone_id"]:(f'clim2deg:{z["lat"]:+.1f}:{z["lon"]:+.1f}',z["neige"]) for z in et["zones"]}
    heures=[M.duree_lien(l,BASE) for l in r['liens']]
    cles=[ident+'/'+str(i) for i in range(len(heures))]
    lignes=[]
    vus=set()
    n=0
    for a in arcs:
        k=a['leg_id']
        i=a['liens']
        assert i and r['liens'][i[0]]['de']==a['de'] and r['liens'][i[-1]]['vers']==a['vers']
        valeur=sum(heures[j] for j in i)
        assert round(valeur,2)==a['heures'] and max(1,round(valeur/BASE.h_jour))==a['jours']
        cell,neige=zones[a['zone_id']]
        details=[a['de'],a['vers'],a['jours'],a['alt_max'],fr[k],cell,neige,[cles[j] for j in i]]
        lignes.append(dict(uid=ident+'/'+k,heures=a['heures'],jours=a['jours'],signature=empreinte(details)))
        n+=len(i)
        vus.update(i)
    seg=[]
    for i in sorted(vus):
        x=r['liens'][i]
        seg.append(dict(uid=cles[i],signature=empreinte([x['statut_liaison'],x['code_periode'],x['source'],
            x['sous_classe'],x['km'],x['alt_max'],x['classe'],[c[0] for c in x['coords']],[c[1] for c in x['coords']]])))
    assert len({x['uid'] for x in lignes})==len(lignes)
    for type_,rows in [('etapes',lignes),('segments',seg)]:
        (PRIVE/f'{code}_{type_}.json').write_text(json.dumps(rows,separators=(',',':')),encoding='utf8')
    return dict(etapes=len(lignes),positions=n,segments=len(seg),ecarts=0,
                sha_etapes=sha(PRIVE/f'{code}_etapes.json'),sha_segments=sha(PRIVE/f'{code}_segments.json'))


if __name__=='__main__':
    g=verifier_reference()
    h=etat_d()
    out={}
    for code in CODES:
        out[code]=extraire(code,h,g)
        print(code,out[code]['etapes'],out[code]['positions'],flush=True)
        gc.collect()
    assert sum(x['etapes'] for x in out.values())==149258
    assert sum(x['positions'] for x in out.values())==31891164
    ecrire('profils.json',dict(gel=g,controles=out))
