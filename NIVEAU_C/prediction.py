"""Prédiction physique C1. Ce script ne lit aucune distance historique."""
from commun import C, verifier, cadre, sha, ecrire
from tools.run_geo_confirmatoire import coord, emprise
from src.geonet import relief as rel


def calcul():
    verifier()
    ids=['pleiades:678301','pleiades:687928']
    a,b=map(coord,ids)
    extent=cadre(emprise(a,b))
    grid=rel.graphe_cout(extent,gue_h=3.)
    o,d=[(v['lon'],v['lat']) for v in [a,b]]
    profil=rel.corridors(grid,o,[d],limite_h=600.)[0]
    out=dict(ids=ids,points=[o,d],cadre=extent,source_code=sha(C/'prediction.py'),faisable=profil is not None)
    if profil:
        points=[o]+profil['coords']+[d]
        z=rel.profil(points,grid['grille'])
        assert z['km']>=rel.haversine(*o,*d)
        out.update(km=float(z['km']),cells=len(points)-2,geodesique_km=float(rel.haversine(*o,*d)))
        ecrire('trace_c1.json',dict(type='LineString',coordinates=points))
        out['trace_sha256']=sha(C/'trace_c1.json')
    ecrire('prediction.json',out)
    print(out)


if __name__=='__main__':
    if (C/'prediction.json').exists():
        raise FileExistsError('Prédiction déjà enregistrée')
    calcul()
