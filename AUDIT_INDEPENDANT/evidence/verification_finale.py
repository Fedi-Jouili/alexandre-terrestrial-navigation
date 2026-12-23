"""Vérification interne, sans écriture hors des preuves. Les deux pilotes doivent être terminés."""
from base_audit import *
import collections,re,ast
from PIL import Image
def j(k):return lire(E/(k+".json"))
def controller():
    a=j("navigation");b=j("commandes");c=j("filtres_verifies")
    pages=a['pages'];actions=b['actions']
    resultat={}
    def cle(x):return x['page']+' / '+x.get('widget','')
    by={cle(x):x for x in c['actions']}
    rows=[]
    for x in actions:
        w=x.get('widget','')
        rep=by.get(cle(x),{})
        v=((x.get('variation') and x.get('apres') is not None) or (rep.get('variation') and rep.get('apres') is not None))
        nature='bouton' if 'Button' in w else 'variation vue' if v else 'non établi'
        rows.append(dict(page=x['page'],controle=w,onglet=x.get('onglet'),categorie=nature,etat=x.get('etat'),secondes=x.get('secondes'),exceptions=x.get('exceptions'),alerte=bool(x.get('erreurs')),reprise=bool(rep),incident=x.get('incident')))
    tab('actions.csv',rows)
    resultat=dict(pages_presentation=len(pages[:18]),pages_exploration=len(b['pages']),captures=len(list((E/'captures').glob('*.png'))),plots=sum(p.get('plots',0) for p in pages[:18]),exceptions_initiales=sum(p.get('exceptions',0) for p in pages),onglets=sum(x.get('etat')=='onglet' and x['onglet'] in x['actif'] for x in a['actions']),modes=[x.get('mode') for x in a['actions'] if x.get('etat')=='mode' and x.get('clic')],tentatives_exploration=len(rows),categories=collections.Counter(x['categorie'] for x in rows),reprises=len(c['actions']),exceptions=[cle(x) for x in actions if x.get('exceptions')],incidents=[x for x in actions+c['actions'] if x.get('incident')],non_etablis=[x['page']+' / '+x['controle'] for x in rows if x['categorie']=='non établi'],boutons=[x['controle'] for x in rows if x['categorie']=='bouton'])
    resultat['mode_reprise']=c.get('mode')
    resultat['lecture_compteur']='Somme des éléments stException et des dialogues Page not found. Consulter detail_decision.json pour les mesures séparées.'
    resultat['etat_plne_reprise']=c.get('pages')
    resultat['actions_transmises_clone']=sum(x.get('etat')=='envoyée' for x in actions)
    resultat['hors_vue_clone']=sum(x.get('etat')=='hors vue' for x in actions)
    resultat['changements_supplementaires_fichiers']=sum(x.get('variation') and x.get('apres') is not None for x in c['actions'] if 'variation' in x)
    save('interactions.json',resultat)
    print('Interactions',str(resultat)[:1050])
    assert resultat['pages_exploration']==18 and len(pages)==20
def checks():
    # Comparaison des relevés conservés, sans redémarrer les services du poste.
    z={k:j('base_apres')[k] for k in ['noeuds','relations','contraintes']}
    assert list(z.values())==[88663,270628,41]
    init=j('base_reelle')
    assert list(z.values())==[init['n']['lignes'][0]['n'],init['r']['lignes'][0]['n'],len(init['unicite']['lignes'])]
    z['origine_comptages']='base_reelle.json et base_apres.json avant interruption, aucune nouvelle requête'
    assert j('session_locale')['serveur_arrete']
    assert j('session_detail')['serveur_arrete'] and all(j(k)['pilote']==0 for k in ('session_detail','session_locale'))
    ui=j('detail_decision')
    assert len(ui)==9 and all(not x['exc'] for x in ui)
    assert all(any(d['vu'] and d['page_absente'] for d in x['dialogues'])==x['etape'].startswith('direct') for x in ui)
    assert sum(x['plne_terminee'] and x['etape'].endswith('_stabilise') for x in ui)==2
    assert j('interactions')['categories']=={'variation vue':91,'bouton':9,'non établi':2}
    assert sum(x['ecart_net_positif'] for x in j('horaires').values())==75
    assert sum(x['n'] for x in j('horaires').values())==87
    assert len(list(csv.DictReader((E/'sensibilite.csv').open(encoding='utf-8-sig'))))==240
    assert sum(x==False for x in j('gels').values())==5
    assert '404 passed' in (E/'pytest.log').read_text('utf-8')
    assert not j('isolation_commandes')['restauration_interface'] and j('isolation_commandes')['empreinte_reseaux_retablie']
    z['sauvegarde_clone']=j('isolation_commandes')['apres_interface'][0]
    assert z['sauvegarde_clone']['nodes']==88664 and z['sauvegarde_clone']['relationships']==270631
    assert all(not x for x in j("fin").values())
    assert all(not x for x in j("fin_reprise").values())
    z['apres_reprise']=j('fin_reprise')
    assert j("isolation")['instance_ephemere_arretee'] and j('isolation_commandes')['instance_ephemere_arretee']
    assert j('isolation')['pytest']==0
    assert j('isolation')['persistant']
    assert sum(m['temoins_et_coordonnees'] for d in j('oracles_geo').values() for m in d['mois'].values() if m['oracle_identique'])==87
    assert len(list(A.glob('[0-9][0-9]_*')))==7
    assert len([p for p in A.iterdir() if p.is_dir()])==1
    marks=[float(x.split('|')[3].split('/')[0].strip().replace(',','.')) for x in next(A.glob('07_*.md')).read_text('utf-8-sig').splitlines() if re.match(r'^\| [^|]+ \| \d+ % \| \d,',x)]
    assert len(marks)==10 and abs(sum(marks)-15.8)<1e-7,marks
    z['total_sur_20']=round(sum(marks),2)
    for f in E.glob('*.py'):ast.parse(f.read_text('utf-8-sig'))
    for p in (E/'captures').glob('*.png'):
        with Image.open(p) as im:im.verify()
    for p in E.glob('*.json'):
        json.loads(p.read_text('utf-8-sig'),parse_constant=lambda k:(_ for _ in ()).throw(ValueError((p.name,k))))
    for p in A.rglob('*.md'):
        content=p.read_text('utf-8-sig')
        assert '%%CONTROLES%%' not in content
        for k in re.findall(r'\]\(([^)]+)\)',content):
            if k.startswith(('https:','http:','#')):continue
            assert (p.parent/k).exists(),(p,k)
    for name,cols in [('03',6),('04',11)]:
        p=next(A.glob(name+'*.csv'))
        lines=list(csv.reader(p.open('r',encoding='utf-8-sig')))
        assert all(len(v)==cols and all(q.strip() for q in v) for v in lines)
        z[name]=len(lines)-1
        if name=='04':
            assert len(set(v[0] for v in lines))==len(lines)
            z['priorites']=collections.Counter(v[-1] for v in lines[1:])
            z['qualifications']=collections.Counter(v[2].split(' · ')[0] for v in lines[1:])
            assert z['priorites']==dict(P0=4,P1=24,P2=17,P3=1)
            assert z['qualifications']=={'Erreur démontrée':12,'Limite établie':23,'Risque non confirmé':10,'Amélioration facultative':1}
            assert all(v[-1] in ('P0','P1','P2','P3') for v in lines[1:])
    for p in E.glob('*.csv'):
        with p.open(encoding='utf-8-sig',newline='') as f:
            rd=csv.reader(f);n=len(next(rd))
            assert all(len(x)==n for x in rd),p
    z.update(liens='OK',csv='OK',png='OK',json='OK',modifications_projet=j('fin'),livrables={p.name:sha(p) for p in sorted(A.glob('[0-9][0-9]_*'))})
    save("verification_finale.json",z);print(str(z)[:420])
if __name__=='__main__':
    controller()
    if 'interface' not in sys.argv:checks()
