"""Contrôle de réception B à partir des preuves enregistrées. Aucun nouveau calcul expérimental."""
from collections import Counter
import csv, re
from decimal import Decimal
from etat_b import A,B,R,ecrire,lire,sha
from zipfile import ZipFile


def lignes(n):
    with (B/n).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def bareme(p):
    return [[s.strip() for s in r.split('|')[1:-1]] for r in p.read_text(encoding='utf8').splitlines()
            if r.startswith('|') and '%' in r and '**' not in r]


def controle():
    if not __debug__:
        raise ValueError("Relancer sans optimisation Python")
    rapport={}
    initial,fin=lire(B/'etat_initial.json'),lire(B/'integrite.json')
    assert not initial['ecarts_A'] and not fin['ecarts_proteges']
    assert len(initial['empreintes'])==2582 and len(fin['modifications'])==26
    assert initial['archive']==sha(B/'sources_avant_B.zip')
    assert all(sha(R/k)==fin['modifications'].get(k,h) for k,h in initial['empreintes'].items())
    rapport['fichiers_avant']=len(initial['empreintes'])
    rapport['ecarts_proteges']=fin['ecarts_proteges']
    for x in lignes('index_versions.csv'):
        assert sha(R/x['chemin'])==x['sha256'],x['chemin']
    r0=lignes(A/'04_Registre_Problemes.csv')
    r1=lignes('04_Registre_Problemes.csv')
    assert len(r0)==len(r1)==len({x['ID'] for x in r1})==46
    for x,y in zip(r0,r1,strict=True):
        assert all(y[k]==v for k,v in x.items())
        if y['Lot B']=='Hors B':
            assert y['Statut final B']==x['Statut final']
        else:
            assert all((B/p).exists() for p in y['Preuves B'].split())
    rapport['statuts']=Counter(x['Statut final B'] for x in r1)
    assert rapport['statuts']=={'corrigé et vérifié':23,'partiellement corrigé':10,'limitation assumée':13}
    assert sum(x['Lot B']!='Hors B' for x in r1)==23
    assert all(x['Statut final B']=='corrigé et vérifié' for x in r1 if x['Priorité']=='P0')
    assert sum(x['Priorité']=='P1' and x['Statut final B']!='corrigé et vérifié' for x in r1)==15
    codes=['S1','S2','S3','X1']
    assert len(lignes('etapes_v1.csv'))==1712
    assert sum(len(lignes('B1_'+c+'.csv')) for c in codes)==672
    assert sum(len(lignes('B2_'+c+'.csv')) for c in codes)==1792
    p=lignes('plafonds_dijkstra.csv')
    assert len(p)==16 and all(x['accord']=='True' for x in p)
    assert next(x['arrivee_stricte'] for x in p if x['code']=='S1' and x['mois']=='7')=='107'
    doubles=lignes('doubles_temoins.csv')
    assert len(doubles)==87 and all(x['parcours1']!=x['parcours2'] for x in doubles)
    assert sum(x['segments_distincts']=='True' for x in doubles)==76
    effets=lignes('effets_B2.csv')
    assert len(effets)==32 and all(x['pertes']==x['degrades']=='0' for x in effets)
    rapport.update(demandes_B1=672,demandes_B2=1792,paires_ex_aequo=len(doubles))
    prof=lignes('profils.csv')
    assert len(prof)==32
    for c in codes:
        assert len(set(x['sha256'] for x in prof if x['code']==c))==1
        assert len(set((x['methode'],x['phase']) for x in prof if x['code']==c))==8
    db=lire(B/'liens_clone.json')
    assert all(db[c]['ecarts']==0 for c in codes)
    for k,n in [('temoins',87),('etapes',149258),('positions',31891164),('segments',76257)]:
        assert sum(db[c][k] for c in codes)==n
        rapport[k]=n
    for nom in ['profil_clone','liens_clone','carnet17_clone','validation_interface','validation_clone']:
        x=lire(B/(nom+'.json'))
        assert x['restauration'] and x['clone_arrete']
        if nom.startswith('validation'):
            assert x['reseaux_restaures'] and x.get('interface',0)==x.get('tests',0)==0
    ui=lire(B/'navigation.json')
    assert len(ui)==6 and all(not x['erreurs'] and not x['absente'] and x['debord']==0 and x['preuve'] for x in ui)
    assert {x['largeur'] for x in ui}=={320,420,1440} and ui[1]['calcul'] and 'Composition' in ui[2]['focus']
    assert all(x['accessible']>=5 and len(x['titres'])==2 and all(x['titres']) for x in ui)
    ns=lignes('carnets.csv')
    assert len(ns)==17 and all(x['racine_validee']=='True' and sha(R/'notebooks'/x['carnet'])==x['sha256'] for x in ns)
    assert {x['carnet'][:2] for x in ns if x['execution_complete']=='True'}=={'14','17'}
    assert all(x['sorties_conservees']=='True' for x in lignes('chemins_carnets.csv'))
    assert sum(int(x['cellules_sorties_avec_chemin']) for x in lignes('chemins_carnets.csv'))==2
    for x in lire(B/'profils_env.json')['profils'].values():
        assert sha(B/x['fichier'])==x['sha256']
    assert lire(B/'cache_independant.json')['etapes_X1']==276
    assert len(lignes('occurrences.csv'))==4468 and len(lignes('traductions.csv'))==4
    assert len(lignes('succes_par_graine.csv'))==1440 and len(lignes('ABC_par_reseau.csv'))==19
    rangs=lignes('bornes_rangs.csv')
    assert len(rangs)==88 and sum(x['premier']!=x['premier_apres'] for x in rangs)==9
    log=(B/'pytest.log').read_text(encoding='utf8',errors='replace')
    assert '458 passed, 3 warnings' in log and 'Statut pytest 0' in log
    cov=lignes('couverture.csv')
    a,b=[sum(int(x[k]) for x in cov) for k in ('atteintes','lignes_code')]
    assert (a,b)==(10804,21280)
    rapport.update(tests=458,couverture=round(100*a/b,2))
    avant,apres=bareme(A/'05_Evaluation_Academique.md'),bareme(B/'08_Evaluation.md')
    assert len(avant)==len(apres)==10
    for x,y in zip(avant,apres,strict=True):
        assert x[:2]==y[:2] and x[3]==y[2] and x[4]==y[4],(x,y)
    points=[sum(Decimal(r[k].replace(',','.')) for r in apres) for k in (2,3,4)]
    assert points==[Decimal('17.10'),Decimal('17.65'),Decimal('20')],points
    rapport['notes_A_B_max']=list(map(str,points))
    sortie=B/'bilan_verifie.json'
    liens=[f.parent/l for f in B.glob('*.md') for l in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')) if not l.startswith('http')]
    assert all(p==sortie or p.exists() for p in liens),[p.name for p in liens if p!=sortie and not p.exists()]
    rapport['liens_locaux']=len(liens)
    pieces=[p for p in B.rglob('*') if p.is_file() and p!=sortie and '__pycache__' not in p.parts]
    pieces.append(R/'tests/test_niveau_b.py')
    rapport['pieces']={p.relative_to(R).as_posix():sha(p) for p in sorted(pieces)}
    ecrire(sortie.name,rapport)
    assert all(p.exists() for p in liens) and lire(sortie)==rapport
    print(len(pieces),'pièces vérifiées,',len(liens),'liens,',rapport['tests'],'tests, barème',points)


if __name__=='__main__':
    controle()
