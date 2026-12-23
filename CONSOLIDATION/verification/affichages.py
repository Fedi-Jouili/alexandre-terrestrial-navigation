"""Relecture des attentes historiques sur les pages actuelles, y compris tableaux et titres Plotly."""
from socle import *
from tools import verify_dashboard_numbers as v
from streamlit.testing.v1 import AppTest
from base_locale import local

def normalise(x):
    return ' '.join(str(x).replace(' ',' ').replace(' ',' ').split())

def texte(p):
    path=next(v.PAGES.glob(p+'*.py'))
    at=AppTest.from_file(str(path),default_timeout=180)
    at.session_state['mode']='Présentation'
    at.run()
    assert not at.exception
    t=[m.value for m in [*at.markdown,*at.caption,*at.metric,*at.info,*at.success]]
    t+=[d.value.astype(str).to_string() for d in at.dataframe]
    t+=[json.loads(e.proto.spec)['layout'].get('title',{}).get('text','') for e in at.get('plotly_chart')]
    return [normalise(x) for x in t]

if __name__=='__main__':
    local()
    t={k:texte(k) for k in ('p01','p03','p07','p08','p11')}
    ancien=lire(PRE/'chiffres_interface.json')
    d=ancien['detail']
    cibles={
      0:('p03',['36 sources sur 68']),1:('p03',['160 mentions chiffrées']),
      2:('p01',['24/25']),3:('p03',['places.csv 9040']),
      12:('p11',['sur 12 conditions, 1 documentée(s), 4 partiellement']),
      13:('p03',["1 segment sur 24 ; 8 n'ont que des portions"]),
      14:('p07',['720 instances principales (+ 120 de robustesse)','1680 résolutions sur 1680']),
      15:('p07',[]),19:('p07',['21,8 % des cas']),24:('p08',[]),
      28:('p08',['LR médian 5,6']),32:('p08',['38,3 %']),
      34:('p08',['75,0 % des chemins efficaces'])}
    assert {i for i,x in enumerate(d) if not x['affiche']}==set(cibles)
    cas={12:'nouvelle matrice V2, ne pas comparer les deux statuts',15:'total non retrouvé',
         19:'partiel, glouton retrouvé, recuit absent du résumé',24:'couple de totaux non retrouvé'}
    lignes=[]
    for i,(k,indices) in cibles.items():
        for indice in indices:
            assert any(indice in line for line in t[k]),indice
        lignes.append(dict(libelle=d[i]['quoi'],attente=d[i]['attendu'],page_initiale=d[i]['page'],
            page_verifiee=k,indices=indices,etat=cas.get(i,'correspondance')))
    audit=R/'suivi/Audit/11_DM2_Experimental_Results.md'
    contenu=normalise(audit.read_text(encoding='utf8'))
    valeurs={x['quoi']:x['valeur'] for x in ancien['concordance_audit11']}
    assert all(x in contenu for x in valeurs.values())
    ecrire('lecture_interface.json',dict(ancien=ancien['reussis'],ecarts=lignes,concordances=len(lignes)-len(cas),
        audit=audit.relative_to(R).as_posix(),valeurs_retrouvees=valeurs))
    print('Correspondances et réserves',len(lignes)-len(cas),len(cas),cas)
