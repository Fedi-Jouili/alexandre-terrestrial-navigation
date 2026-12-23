"""Sous-ensemble de lecture pour les étapes des 87 témoins, sans modifier les sources."""
import gc
import json
from etat_d import R, D, CONF, CODES, lire, sha, ecrire
from tools.neo4j_civil import charger_entrees

SORTIE=R/'dashboard/etapes_reference.json'


def extraire(code):
    d=CONF/code
    res=lire(d/'resultats.json')
    fichier=d/'entrees.json.gz'
    ids={k for m in res['base']['mois'].values() for p in m['points'] for k in p['arcs']}
    extrait=dict(gel=res['gel'],reseau=sha(d/'reseau.json.gz'),entrees=sha(fichier),etapes={})
    if not ids:
        return extrait
    data=charger_entrees(fichier)
    cellules={z['zone_id']:z for z in data['et']['zones']}
    for a in data['et']['arcs']:
        k=a['leg_id']
        if k not in ids:
            continue
        z=cellules[a['zone_id']]
        cell=f"clim2deg:{z['lat']:+.1f}:{z['lon']:+.1f}"
        extrait['etapes'][k]=dict(leg=k,de=a['de'],vers=a['vers'],jours=a['jours'],heures=a['heures'],
            alt=a['alt_max'],cell=cell,snow=z['neige'],dry=data['fractions'][k],
            segments=[f'GEO-{code}/{i}' for i in a['liens']])
    assert set(extrait['etapes'])==ids
    return extrait


if __name__=='__main__':
    original=lire(D/'initial.json')['empreintes']
    extrait={}
    for code in CODES:
        for f in ('resultats.json','entrees.json.gz','reseau.json.gz'):
            p=CONF/code/f
            assert sha(p)==original[p.relative_to(R).as_posix()]
        extrait[code]=extraire(code)
        print(code,len(extrait[code]['etapes']),flush=True)
        gc.collect()
    assert sum(len(x['etapes']) for x in extrait.values())==237
    contenu=(json.dumps(extrait,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf8')
    if SORTIE.exists():
        assert SORTIE.read_bytes()==contenu
    else:
        with SORTIE.open('xb') as f:
            f.write(contenu)
    ecrire('index_etapes.json',dict(sha256=sha(SORTIE),octets=len(contenu),
        effectifs={k:len(x['etapes']) for k,x in extrait.items()}))
