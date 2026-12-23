"""Vérifier la remise sans accès réseau ni écriture. --figer crée le premier manifeste, une seule fois."""
from socle import *
from collections import Counter
from zipfile import ZipFile
from decimal import Decimal
import re

def dossier():
    avant=lire(PRE/'entree.json')
    h=etat_d()
    assert len(h)==avant['compte']==2785 and not avant['ecarts']
    assert sha(D/'bilan_verifie.json')==avant['fin_D']
    copie=PRIVE/'avant_consolidation.zip'
    assert sha(copie)==avant['archive']
    with ZipFile(copie) as z:
        assert set(z.namelist())==set(avant['docs'])
        for k,v in avant['docs'].items():
            assert hashlib.sha256(z.read(k)).hexdigest()==v==h[k]
    delta=sorted(k for k,v in h.items() if not (R/k).is_file() or sha(R/k)!=v)
    print('Fichiers différents depuis D',delta)
    assert delta==sorted(avant['docs'])
    return dict(examines=len(h),identiques=len(h)-len(delta),avant=avant['docs'],
        apres={k:sha(R/k) for k in delta},par_dossier={k:sum(x.startswith(k+'/') for x in h)
        for k in ('results','experiments','Data','AUDIT_INDEPENDANT','NIVEAU_A','NIVEAU_B','NIVEAU_C','NIVEAU_D')})

def registre():
    a=table(R/'AUDIT_INDEPENDANT/04_Registre_Problemes.csv')
    b=table(F/'REGISTRE.csv')
    orig={r['ID']:r for r in a}
    s=table(PRE/'tests.csv')
    assert {r['ID'] for r in b}==set(orig) and len(orig)==len(a)==len(b)==46
    preuves={}
    for r in b:
        k=r['ID']
        assert all(r[x]==orig[k][x] for x in ('Gravité','Priorité','Composant'))
        assert orig[k]['Problème']==r['Problème initial'] and r['Portée effective et réserve']
        for chemin in r['Preuves et fichiers depuis la racine'].split(' | '):
            p=R/chemin
            assert p.resolve().is_relative_to(R) and p.is_file() and p.stat().st_size,chemin
            assert not hors(chemin)
            if chemin not in preuves:
                preuves[chemin]=sha(p)
        cas=r['Cas pytest témoin']
        if cas:
            filtres=[x for x in s if x['test'].split('[')[0]==cas]
            assert filtres and all(x['resultat']=='passed' for x in filtres),cas
        if k in ('R01','G06'):
            assert r['Validation humaine ou décision externe']
        if r['Priorité']=='P0':
            assert r['État final']=='Correction vérifiée' and cas
    comptes=Counter(r['État final'] for r in b)
    assert comptes=={'Correction vérifiée':23,'Correction partielle':10,'Limitation assumée':13}
    return dict(etats=comptes,par_priorite={p:Counter(x['État final'] for x in b if x['Priorité']==p)
                for p in ('P0','P1','P2','P3')},temoins=sum(bool(x['Cas pytest témoin']) for x in b)),preuves

def donnees():
    d=lire(PRE/'donnees.json')
    assert d['bruts']['conformes_journal']==558 and d['bruts']['fichiers']==561
    assert not d['bruts']['erreurs'] and not d['bruts']['journal_absents']
    assert len(d['exceptions'])==6 and len(d['metrologie'])==10 and all(d['metrologie'].values())
    assert d['civil']['statuts']=={'optimal':188,'infaisable':68} and d['orbis']['geometries_identiques']
    assert d['reseaux']==19 and len(d['carnets'])==17
    s=lire(PRE/'suite.json')
    t=table(PRE/'tests.csv')
    assert len(t)==len({x['test'] for x in t})==s['executes']==458
    assert Counter(x['resultat'] for x in t)==s['statuts']==dict(passed=458)
    assert len(t)+len(s['hors_perimetre'])==s['collectes']==480 and s['retour']==0
    assert '458 passed, 22 deselected, 3 warnings' in (PRE/'pytest.log').read_text(encoding='utf8')
    cov=table(PRE/'couverture.csv')
    assert all(int(x['atteintes'])+len(x['non_vues'].split())==int(x['lignes_code']) for x in cov)
    assert sum(int(x['atteintes']) for x in cov)==s['atteintes']==10587
    assert sum(int(x['lignes_code']) for x in cov)==s['lignes']==21466
    assert round(100*s['atteintes']/s['lignes'],2)==s['pct']==49.32
    assert sum(x['test'].startswith('tests/test_integration_v2.py::') for x in t)==4
    assert len(table(PRE/'carnets.csv'))==17
    for x in table(PRE/'carnets.csv'):
        assert x['racine_validee']=='True' and (x['execution_complete']=='True')==(x['carnet'][:2] in ('14','17'))
        assert sha(R/'notebooks'/x['carnet'])==x['sha256']
    rep=lire(PRE/'reproduction.json')
    assert rep['comparaisons']==448000 and not rep['intervenant_externe'] and rep['C4']==sha(C/'C4_replication.zip')
    assert re.search(r'Ran 20 tests.*\s+OK\s*$',(PRE/'controles_C.log').read_text(encoding='utf8'))
    return {p:[sum(int(x[k]) for x in cov if x['fichier'].startswith(p+'/')) for k in ('atteintes','lignes_code')]
            for p in s['repertoires']}

def graphe():
    i=lire(PRE/'integration.json')
    assert i['avant']==i['apres'] and i['contraintes_avant']==i['contraintes_apres']
    assert i['restauration'] and i['pytest']==0 and not i['alerte_native']
    avant=lire(PRE/'usage_avant.json')
    apres=lire(PRE/'usage_apres.json')
    lecture=lire(PRE/'lecture_graphe.json')
    sauvegarde=lire(PRE/'sauvegarde.json')
    assert avant==lire(PRE/'clone_avant.json') and apres==lire(PRE/'clone_apres.json')
    assert apres['programme']==sha(F/'verification/coherence.py')
    assert apres['profils']==sha(PRE/'profils.json')==lecture['profils']
    assert sauvegarde['sha256']==sha(PRIVE/'avant_heures/neo4j.dump')==apres['sauvegarde']
    assert apres['etat']==i['avant'] and sauvegarde['avant']==sauvegarde['reprise']
    assert apres['maj']==sum(x['n'] for x in avant.values())==149258
    assert sum(x['positions'] for x in avant.values())==31891164
    assert sum(x['fronts']['solutions'] for x in avant.values())==87
    for code in CODES:
        q=avant[code]
        assert q['heures']==q['ecarts']==0 and q['signatures_integrales']
        assert dict(q,heures=q['n'])==lecture['etapes'][code]
        assert lecture['etapes'][code]==dict(apres['etapes'][code],signatures_integrales=True)
        for t in ('segments','etapes'):
            assert sha(PRIVE/f'{code}_{t}.json')==lire(PRE/'profils.json')['controles'][code]['sha_'+t]
    db=lire(PRE/'neo4j.json')
    assert db['etat']==apres['etat'] and not db['echecs'] and len(db['requetes'])==35
    assert all(db['controles'].values()) and (db['temoins'],db['etapes'],db['segments'])==(87,1712,44459)
    cont=lire(PRE/'docker.json')
    assert all(cont['ro-alexandre-'+k]['etat']=='healthy' for k in ('dashboard','neo4j'))
    assert all(sha(R/n)==h for n,h in cont['empreintes'].items())
    assert len(lire(PRE/'pages.json'))==18
    for n in ('pages','navigation','navigation_etroite'):
        for p in lire(PRE/(n+'.json')):
            assert not p['erreurs'] and not p.get('introuvable',False)
            if n!='pages':
                assert p['debord']<=1
            assert not p.get('reconstitue',False)
    assert lire(PRE/'chiffres_interface.json')['reussis']==31
    assert lire(PRE/'lecture_interface.json')['concordances']==9
    diff=lire(PRE/'diffusion.json')
    assert not diff['git_index_modifie']
    assert diff['suivis']['chemins_prives']==37 and diff['ignores_volumineux']['plus_100']==2
    for k in ('suivis','ajoutables','historique'):
        assert not any(diff[k][x] for x in ('noms_sensibles','motif_secret','mot_de_passe_actif','plus_50'))
    assert diff['suivis']['bruts']==252 and not diff['licence_racine']

def documents():
    n=0
    for k in ['README.md','documentation/DASHBOARD_GUIDE.md','documentation/REPRODUCTIBILITE.md',
              'documentation/NEO4J_DOCKER_GUIDE.md','CONSOLIDATION/BILAN_FINAL.md']:
        p=R/k
        contenu=p.read_text(encoding='utf8')
        for lien in re.findall(r'\]\(([^)]+)\)',contenu):
            if lien.startswith(('https://','http://','#')):
                continue
            cible=(p.parent/lien.split('#')[0]).resolve()
            manifeste_initial=cible==PRE/'verification.json' and sys.argv[1:] in (['--figer'],['--examiner'])
            assert cible.is_relative_to(R) and (cible.is_file() or manifeste_initial),(k,lien)
            n+=1
    notes=[Decimal(x.replace(',','.')) for x in re.findall(r'\| ([0-9],[0-9]{2}) / [123] \|',contenu)]
    assert len(notes)==10 and f'{sum(notes):.2f}'.replace('.',',')+' / 20' in contenu,notes
    return n

if __name__=='__main__':
    integrite=dossier()
    reg,preuves=registre()
    couv=donnees()
    graphe()
    liens=documents()
    cible=PRE/'verification.json'
    fichiers={p.relative_to(R).as_posix():sha(p) for p in sorted(F.rglob('*'))
              if p.is_file() and p!=cible and PRIVE not in p.parents and '__pycache__' not in p.parts}
    resultat=dict(integrite=integrite,registre=reg,couverture=couv,liens_locaux=liens,empreintes=preuves|fichiers)
    if sys.argv[1:]==['--figer']:
        with cible.open('x',encoding='utf8') as f:
            json.dump(resultat,f,indent=1,ensure_ascii=False)
            f.write('\n')
    elif sys.argv[1:]!=['--examiner']:
        assert resultat==lire(cible),'La remise ou une preuve diffère du manifeste final'
    print(reg['etats'],len(resultat['empreintes']),'empreintes de clôture',liens,'liens locaux')
