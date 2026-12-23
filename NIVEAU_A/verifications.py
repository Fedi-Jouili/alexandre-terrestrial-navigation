"""Contre-épreuves du niveau A, sorties séparées. Aucune écriture dans les preuves originales."""
import csv
import gc
import json
import math
import sys
from pathlib import Path

from etat import A, E, R

sys.path.insert(0, str(R))
from src.geonet import bicritere as B, modele as M
from src.graphs.temps_civil import bilan, diagnostic
from src.geodata import harmonise
from tools.neo4j_civil import charger_entrees
from tools.run_geo_confirmatoire import BASE
from tools.reference_geo import verifier_reference


def save(name, data):
    (A/name).write_text(json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8")


def table(name, rows):
    with (A/name).open("w", encoding="utf-8-sig", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def geographie():
    gel = verifier_reference()
    rapport, horaires = {}, {}
    with (E/'heures_87.csv').open(encoding='utf-8-sig') as stream:
        temoins = {(x['code'], int(x['mois']), int(x['rang'])): x for x in csv.DictReader(stream)}
    nb = 0
    for code in ('S3','S2','X1','S1'):
        dossier = R/'results/geo/confirmatoire'/code
        ref = json.loads((dossier/'resultats.json').read_text(encoding='utf8'))
        assert ref['gel'] == gel
        raw = charger_entrees(dossier/'entrees.json.gz')
        frac = raw['fractions']
        et = B.elaguer(raw['et'], 1., frac)
        net, b = M.vers_modele(et, BASE, ref['o'], ref['d'], cas=code)
        h = {a['leg_id']: (a['heures'], a['jours']) for a in et['arcs']}
        m = {a.leg_id: a for a in net.arcs}
        mesures, subset = {}, {}
        for mois in (1, 4, 7, 10):
            sc = M.scenario(mois, horizon=ref['horizon'], s=.5, attente=True)
            pts = B.front_pd(net, sc, b, frac)['points']
            old = ref['base']['mois'][str(mois)]['points']
            assert [[x[k] for k in ('T','E','arcs','departs','attente')] for x in pts] == [
                   [x[k] for k in ('T','E','arcs','departs','attente')] for x in old]
            for i,x in enumerate(pts):
                nb += 1
                t = e = pause = 0
                for k, jour in zip(x['arcs'], x['departs'], strict=True):
                    assert jour >= t
                    pause += jour-t
                    saison = (mois-1+jour//30)%12
                    a = m[k]
                    assert saison+1 not in a.fermeture
                    jours = h[k][1] * (2 if a.neige[0][saison]>=1 else 1)
                    t = jour + jours
                    e += round(100 * jours * frac[k][saison])
                    subset[k] = h[k]
                assert (t, e, pause) == (x['T'], x['E'], x['attente'])
                mesure = bilan(x,h,7)
                witness = temoins[code,mois,i]
                assert mesure['ecart'] == float(witness['ecart_h'])
                assert mesure['plafond_etapes'] == int(witness['j_ceil_hors_neige'])
            prop = B.proportionnalite(net,sc,b,frac)
            mesures[mois] = dict(points=len(pts),motif=diagnostic(net,pts,pts[0] if pts else None),
                                 H2=prop,plus_rapide=bilan(pts[0],h,7) if pts else None)
            print(code, mois, len(pts), prop['n'], flush=True)
        if code in ('S1','S3'):
            assert mesures[7]['H2']['proportionnels'] or all(v['points']==1 for v in mesures.values())
        rapport[code] = mesures
        horaires[code] = dict(gel=gel,etapes=subset)
        save('civils.json',rapport)
        del raw, et, net, b, h, m, frac
        gc.collect()
    assert nb == len(temoins) == 87
    (R/'dashboard/horaires_reference.json').write_text(json.dumps(horaires, sort_keys=True),encoding='utf8')


def orbis():
    import pyogrio
    p = R/'Data/processed/geo/routes_antiques.gpkg'
    a = pyogrio.read_dataframe(p,layer='orbis_noeuds')
    b = pyogrio.read_dataframe(p,layer='orbis_aretes')
    n,e = harmonise.orbis()
    ids = set(a.id[(a.lon==0)&(a.lat==0)])
    touches = b.source.isin(ids) | b.target.isin(ids)
    assert len(ids)==23 and touches.sum()==102
    assert not (set(n.id)&ids) and not (set(e.source)|set(e.target))&ids
    assert set(b[~touches].edge_id)==set(e.edge_id) and len(e)==len(b)-102
    assert set(n.id).issubset(set(a.id))
    assert set(e.source).union(e.target).issubset(set(n.id))
    def stats(n,e):
        return dict(noeuds=len(n),aretes=len(e),sinuosite_mediane=float(e.sinuosite.median()),
                    sous_099=int((e.sinuosite<.99).sum()),vitesse_mediane=float(e.km_par_jour.median()))
    save('orbis.json',dict(avant=stats(a,b),apres=stats(n,e),hors_jeu=sorted(map(str,ids)),
                           sans_coordonnees=e.attrs["noeuds_sans_coordonnees"],sentinelles=e.attrs["sentinelles_orbis"]))
    b.loc[touches,['edge_id','source','target']].to_csv(A/'orbis_aretes_isolees.csv',index=False)
    n.to_file(A/'orbis_controle.gpkg', layer='orbis_noeuds',driver='GPKG')
    e.to_file(A/'orbis_controle.gpkg', layer='orbis_aretes',driver='GPKG')
    print('ORBIS',stats(a,b),stats(n,e))


def petits():
    # L'oracle de l'audit importe un dispositif en lecture seule. Seule sa
    # fonction de sortie est fournie ici, dans un espace de noms indépendant.
    import random
    import itertools
    from src.logistics import model as m
    import ast
    source = E/'contre_tests.py'
    arbre = ast.parse(source.read_text(encoding='utf8'))
    noms = {'arc','net','sc','besoins','sol','oracle','stocks','rcsp','depots'}
    fonctions = [n for n in arbre.body if isinstance(n, ast.FunctionDef) and n.name in noms]
    ns = dict(m=m, math=math, random=random, itertools=itertools, tab=table)
    exec(compile(ast.Module(fonctions,type_ignores=[]),str(source),'exec'),ns)
    resultat = dict(m1=ns['rcsp'](),depots=ns['depots']())
    assert resultat['m1']['ecarts_pd']==resultat['m1']['ecarts_plne']==resultat['depots']['ecarts']==0
    save('oracles.json',resultat)
    print(resultat)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        {'orbis':orbis,'petits':petits,'geo':geographie}[arg]()
