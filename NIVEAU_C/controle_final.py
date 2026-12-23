"""Contrôle des pièces, des comptes et des fichiers antérieurs, sans relancer les simulations."""
from decimal import Decimal
import re
from commun import R, C, B, CODES, CONF, PROTO, ecrire, verifier, lire, sha, table
from lots import LOTS, verifier_lot
from contre_calcul import recompter

SORTIE=C/'bilan_verifie.json'


def bareme(p):
    lignes=[x.split('|')[1:-1] for x in p.read_text(encoding='utf-8-sig').splitlines()
            if x.startswith('| ') and ' %' in x and '**' not in x]
    return [[s.strip() for s in r] for r in lignes]


def controle():
    verifier()
    base=lire(C/'initial.json')
    assert base['protocole']=='3eba500ce8d5e216b2b34bbdb531e12ce2b01a7cfdd33211c17a383c2d216c6b'
    assert len(base['empreintes'])==2686 and not base['ecarts']
    ecarts=[k for k,h in base['empreintes'].items() if not (R/k).is_file() or sha(R/k)!=h]
    assert not ecarts,ecarts[:10]
    preuve=dict(empreintes_preexistantes=len(base['empreintes']),ecarts=ecarts,protocole=sha(PROTO))
    p=lire(C/'prediction.json')
    d=lire(C/'decision_temoin.json')
    assert d['prediction']==sha(C/'prediction.json') and p['trace_sha256']==sha(C/'trace_c1.json')
    assert p['source_code']==sha(C/'prediction.py') and not d['codage_independant_recu']
    assert d['milles_retenus'] is d['verdict_metrique'] is None
    assert len(table(C/'variantes_lecture.csv'))==12
    preuve['C1']=d['codage_local']
    bilans=lire(C/'diagnostic_graphes.json')
    totaux=[]
    for code in CODES:
        v=lire(C/f'reseau_{code}.json')
        rows=table(C/f'candidats_{code}.csv')
        assert v['inter_apres']==0 and all(int(x['composante_a'])==int(x['composante_b'])>0
                                          for x in rows if int(x['candidat_v2']))
        a,b,c,d=[sum(int(r[k]) for r in rows) for k in ('candidat_v1','candidat_v2','hypothese_v1','hypothese_v2')]
        assert a==v['initial'] and b==v['nouveau'] and d-c==v['hypothese_ajoutee']-v['hypothese_retiree']
        assert v['apres']['directions']-v['avant']['directions']==2*(d-c)
        assert v['apres']['passage'] and bilans[code]['apres']['passage']
        assert not v['sans_corridor']
        totaux.append(b)
    assert sum(totaux)==7809 and len(table(C/'rejets_communs.csv'))==38
    assert all(r['cause']=='même maille' for r in table(C/'rejets_communs.csv'))
    s=lire(C/'reseau_S2.json')
    ref=lire(CONF/'S2'/'resultats.json')
    assert not s['avant']['passage'] and all(not ref['base']['mois'][m]['points'] for m in ('1','4','7','10'))
    assert s['etapes']['jadj']==20 and s['etapes']['horizon']==90 and s['etapes']['etapes']==632
    assert [s['etapes']['mois'][m]['nombre'] for m in ('1','4','7','10')]==[1,1,1,16]
    assert all(v['arrivee']==29 for v in s['etapes']['mois'].values())
    preuve['C2']=dict(candidats=sum(totaux),paires_interdites=0,fronts_S2=19,arrivee_experimentale=29)
    z=lire(C/'hors_zone.json')
    assert len(table(C/'plis_climat.csv'))==36
    assert z['retenues']==220 and z['validation']['ensemble']['n']==2640
    assert [z['validation']['ensemble'][k] for k in ('desaccords_avant','desaccords_apres')]==[204,186]
    assert [{k:str(v) for k,v in x.items()} for x in recompter()]==table(C/'par_budget.csv')
    s=lire(C/'stress.json')
    assert (s['options'],s['passages'],s['pixels_mois'],s['blocs_saisons'])==(87,1712,2697,52)
    preuve['C3']={k:s[k]['ensemble'] for k in ('independant','blocs')}
    assert [x['changements'] for x in preuve['C3'].values()]==[21846,20758]
    repl=lire(C/'replication_locale.json')
    assert repl['resultat']==lire(C/'lot_minimal/attendu.json')
    assert all(repl[k] for k in ('controle_hors_depot','alteration_detectee','concordance_modele'))
    assert not repl['replication_tierce']
    for nom in LOTS:
        verifier_lot(nom)
        assert sha(C/(nom+'.zip'))==repl['empreintes'][nom]
    assert (C/'SHA256_lots.txt').read_text('ascii').splitlines()==[
          h+'  '+k+'.zip' for k,h in repl['empreintes'].items()]
    preuve['C4']=dict(local=True,tiers=False)
    x=(C/'tests_C.txt').read_text(encoding='utf8')
    assert x.count(' ... ok')==20 and 'Ran 20 tests' in x and x.strip().endswith('OK')
    preuve['tests_C']=20
    b,c=bareme(B/'08_Evaluation.md'),bareme(C/'06_Evaluation.md')
    assert len(b)==len(c)==10
    for avant,apres in zip(b,c):
        assert avant[:2]==apres[:2] and avant[3]==apres[2] and avant[4]==apres[4]
    tot=[sum(Decimal(r[i].replace(',','.')) for r in c) for i in (2,3,4)]
    assert tot==[Decimal('17.65'),Decimal('17.80'),Decimal('20')]
    preuve['B_C_local_max']=[str(n) for n in tot]
    registre=table(C/'registre_C.csv')
    assert [r['action'] for r in registre]==['C1','C2','C3','C4']
    assert all((C/r['preuve']).is_file() for r in registre)
    liens=[(f.parent/k).resolve() for f in C.rglob('*.md')
           for k in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')) if not k.startswith('http')]
    assert all(k==SORTIE or k.is_file() for k in liens),[k.name for k in liens if not k.is_file()]
    preuve['liens_locaux']=len(liens)
    pieces=[p for p in C.rglob('*') if p.is_file() and p!=SORTIE and '__pycache__' not in p.parts]
    preuve['pieces']={p.relative_to(R).as_posix():sha(p) for p in sorted(pieces)}
    if SORTIE.exists():
        assert lire(SORTIE)==preuve,'Les pièces diffèrent du bilan de clôture. Conserver la version de référence.'
    else:
        ecrire(SORTIE.name,preuve)
    assert all(k.is_file() for k in liens) and lire(SORTIE)==preuve
    print(len(pieces),'pièces,',len(liens),'liens, 2686 empreintes protégées, 20 tests C, contrôles conformes')


if __name__=='__main__':
    controle()
