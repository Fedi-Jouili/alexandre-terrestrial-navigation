"""D3. Mesurer ce qu'on sait des haltes sans attribuer de stocks aux lieux."""
from collections import Counter
import gzip
import json
from etat_d import R, C, CONF, CODES, lire, ecrire, table, tableau, sha

META=R/'Data/metadata'
PROC=R/'Data/processed'


def etudier():
    temoins=lire(C/'decision_temoin.json')
    assert temoins['verdict_metrique'] is None and not temoins['codage_independant_recu']
    index=lire(R/'dashboard/etapes_reference.json')
    sources=[META/'supply_observations.csv',META/'logistics_parameters.csv',
             PROC/'geo/observations_antiques.csv',PROC/'case_nodes.csv',
             PROC/'case_hydrography_nodes.csv',PROC/'case_hydrography_legs.csv']
    obs,coeffs,textes,cas,hydro,traversees=[table(f) for f in sources]
    assert all(r['rattachement'].startswith('E') for r in obs)
    assert set(r['unite'] for r in obs)<=set(['jours','jours (au moins)','stades',''])
    assert {x['groupe'] for x in coeffs}=={'ration antique','besoin moderne','mesure','vitesse'}
    assert all(x['unite'] in ('stade','stade/jour','jour','stade, jour','—','schène') for x in textes)
    assert {(r['cas'],r['node_id']) for r in cas}=={(r['cas'],r['node_id']) for r in hydro}
    faits={r['place_id']:r for r in cas if r['place_id']}
    final={}
    inventaire=[]
    ensemble=set()
    visites=set()
    for code in CODES:
        ref=lire(CONF/code/'resultats.json')
        with gzip.open(CONF/code/'reseau.json.gz','rt',encoding='utf8') as f:
            graphe=json.load(f)
        assert ref['gel']==graphe['gel']==index[code]['gel']
        lieux={n['node_id']:n for n in graphe['noeuds'] if n['type']=='lieu'}
        assert not graphe['parametres']['points_eau_fleuves']
        ensemble.update(lieux)
        passage=Counter()
        n=0
        for m in ref['base']['mois'].values():
            for p in m['points']:
                n+=1
                seq=[index[code]['etapes'][k] for k in p['arcs']]
                assert ref['o']==seq[0]['de'] and ref['d']==seq[-1]['vers']
                assert all(a['vers']==b['de'] for a,b in zip(seq,seq[1:]))
                passage.update(a['vers'] for a in seq[:-1])
        visites.update(passage)
        def compte(ids):
            return dict(lieux=len(ids),hypotheses=dict(Counter(lieux[i]['hyp_ressources'] for i in ids)),
                        etats=dict(Counter(lieux[i]['eau']+'/'+lieux[i]['vivres'] for i in ids)),
                        recoupements_cas=sorted(set(ids)&faits.keys()))
        final[code]=dict(reseau=compte(lieux),intermediaires=compte(passage),
            occurrences=sum(passage.values()),parcours=n)
        for ident,nod in lieux.items():
            assert nod['hyp_ressources'].startswith(('H-E1','H-E2','H-E3'))
            inventaire.append(dict(code=code,lieu=ident,hypothese=nod['hyp_ressources'],
                eau_modele=nod['eau'],vivres_modele=nod['vivres'],occurrences_intermediaires=passage[ident],
                cas_anterieur=faits.get(ident,{}).get('cas','')))
        print(code,final[code])
    assert sum(x['occurrences'] for x in final.values())==1712-87
    tableau('haltes.csv',inventaire)
    synthese=dict(scenarios=final,lieux_distincts=len(ensemble),intermediaires_distincts=len(visites),
        rattachements_supply=dict(Counter(r['rattachement'] for r in obs)),unites_supply=dict(Counter(r['unite'] for r in obs)),
        parametres=dict(Counter(x['groupe'] for x in coeffs)),textes_geo=len(textes),cas_anterieurs=len(cas),
        cas_avec_place_id=len(faits),hydrographie_lieux=len(hydro),hydrographie_etapes=len(traversees),
        recoupements_cas=sorted(ensemble&faits.keys()),recoupements_intermediaires=sorted(visites&faits.keys()),
        fichiers={p.relative_to(R).as_posix():dict(sha256=sha(p),colonnes=list(table(p)[0])) for p in sources},
        decision='maintien séparé',controle_C1=temoins['codage_local'])
    print({k:v for k,v in synthese.items() if k not in ('scenarios','fichiers','rattachements_supply')})
    ecrire('ressources.json',synthese)


if __name__=='__main__':
    etudier()
