"""Contre-analyse des sorties déjà calculées. Aucun appel au solveur ni modification d'entrée."""
from base_audit import *
from collections import Counter
import math,gc
D=R/'results/geo/confirmatoire'
def effets():
    with (D/'comparaison.csv').open(encoding='utf-8-sig',newline='') as f:lines=list(csv.DictReader(f))
    base={(x['code'],x['mois']):x for x in lines if x['parametre']=='base'}
    allkeys={(x['code'],x['mois'],x['parametre'],x['valeur']) for x in lines}
    assert len(allkeys)==len(lines)==256 and len(base)==16
    out=[]
    for i,x in enumerate(lines,2):
        if x['parametre']=='base':continue
        k=(x['code'],x['mois']);b=base[k]
        ok=b['statut']==x['statut']=='optimal'
        info={'ligne':i,'code':k[0],'mois':k[1],'parametre':x['parametre'],'valeur':x['valeur'],'statut_base':b['statut'],'statut':x['statut']}
        for c in ['T','E_j','min_E_j','points','km','part_hyp']:
            info['delta_'+c]=round(float(x[c])-float(b[c]),5) if ok and b[c] and x[c] else None
        out.append(info)
    tab('sensibilite.csv',out)
    summary={}
    for code in ('S1','S2','S3','X1'):
        g=[x for x in out if x['code']==code];v=[x for x in g if x['delta_T'] is not None]
        summary[code]=dict(comparables=len(v),changement_statut=sum(x['statut_base']!=x['statut'] for x in g),changements={k:sum(x['delta_'+k]!=0 for x in v) for k in ['T','E_j','min_E_j','points','km']},temps_inchange_front_different=sum(x['delta_T']==0 and (x['delta_points']!=0 or x['delta_min_E_j']!=0) for x in v))
    save('sensibilite.json',summary);print(summary)
def heures():
    from tools.neo4j_civil import charger_entrees
    rows=[]
    for c in ('S3','X1','S1'):
        raw=lire(D/c/'resultats.json')
        g=charger_entrees(D/c/'entrees.json.gz')['et']
        arcs={a['leg_id']:a for a in g['arcs']};neige={v['zone_id']:v['neige'] for v in g['zones']}
        for m,part in raw['base']['mois'].items():
            for i,p in enumerate(part['points']):
                steps=[arcs[a] for a in p['arcs']]
                j0=[a['jours'] for a in steps]
                slow=[int(neige[a['zone_id']][(int(m)-1+t//30)%12]>=1) for a,t in zip(steps,p['departs'],strict=True)]
                walk=sum((1+s)*a for a,s in zip(j0,slow))
                assert p['T']==walk+p['attente']
                diffs=[a['heures']-7*a['jours'] for a in steps]
                # Le calcul est hors ralentissement saisonnier pour isoler l'effet d'arrondi.
                rows.append(dict(code=c,mois=int(m),rang=i,T=p['T'],E=p['E']/100,attente=p['attente'],marche=walk,etapes=len(steps),etapes_neige=sum(slow),h_hors_neige=round(sum(a['heures'] for a in steps),2),capacite_hors_neige=7*sum(j0),ecart_h=round(sum(diffs),2),depassements=sum(x>.01 for x in diffs),max_depassement_h=round(max(diffs),2),j_ceil_hors_neige=sum(math.ceil(a['heures']/7) for a in steps)))
        del g,arcs;gc.collect()
    tab("heures_87.csv",rows)
    out={}
    for c in ['S1','S3','X1']:
        q=[r for r in rows if r['code']==c]
        out[c]=dict(n=len(q),avec_depassement=sum(r['depassements']>0 for r in q),ecart_net_positif=sum(r['ecart_h']>.005*r['etapes'] for r in q),min_ecart=min(r['ecart_h'] for r in q),max_ecart=max(r['ecart_h'] for r in q),juillet=q[next(i for i,x in enumerate(q) if x['mois']==7)])
    assert len(rows)==87
    save("horaires.json",out);print(out)
if __name__=='__main__':effets();heures()
