"""Vérifier l'intégrité et les preuves D sans refaire les calculs ni ouvrir la base."""
from collections import Counter
import hashlib
from html.parser import HTMLParser
import re
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
from etat_d import R, D, C, CONF, CODES, INTEGRATION, lire, ecrire, sha, table

ACTIFS=[INTEGRATION,'dashboard/etapes_reference.json','dashboard/components/preuve_civile.py',
        'dashboard/services/provenance_civile.py','dashboard/tests/test_provenance_civile.py']


def predecesseurs():
    debut=lire(D/'initial.json')
    assert not debut['ecarts'] and sha(D/'00_Perimetre.md')==debut['cadre']
    h=debut['empreintes']
    assert len(h)==2746
    delta=[k for k,v in h.items() if not (R/k).is_file() or sha(R/k)!=v]
    assert delta==[INTEGRATION],delta[:20]
    archive=D/'civil_avant_D.zip'
    assert sha(archive)==debut['sauvegarde']
    with ZipFile(archive) as z:
        assert z.namelist()==delta and z.testzip() is None
        assert hashlib.sha256(z.read(INTEGRATION)).hexdigest()==h[INTEGRATION]
    assert h['NIVEAU_C/bilan_verifie.json']==sha(C/'bilan_verifie.json')
    return dict(avant=len(h),inchanges=len(h)-len(delta),integration=delta,original_sauvegarde=True,
                actifs={k:sha(R/k) for k in ACTIFS})


class Liens(HTMLParser):
    def __init__(self):
        super().__init__()
        self.liens=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            self.liens.append(dict(attrs)['href'])


def catalogue():
    info=lire(D/'inventaire.json')
    rows=table(D/'index_archives.csv')
    index={r['chemin']:r for r in rows}
    assert len(index)==len(rows)==info['pieces']==1032
    assert Counter(r['famille'] for r in rows)==info['familles']
    assert len(info['familles'])==29
    compte=Counter(r['sha256'] for r in rows)
    assert sum(n>1 for n in compte.values())==info['groupes_identiques']
    assert sum(n for n in compte.values() if n>1)==info['pieces_identiques']
    for k,x in index.items():
        f=(R/k).resolve()
        assert f.is_relative_to(R) and f.is_file() and f.stat().st_size==int(x['octets']) and sha(f)==x['sha256'],k
        assert int(x['occurrences'])==compte[x['sha256']]
        if x['equivalent_actuel']:
            assert index[x['equivalent_actuel']]['sha256']==x['sha256']
    initial=lire(D/'initial.json')['empreintes']
    groupes=lire(R/'AUDIT_INDEPENDANT/evidence/inventaire.json')['doublons']
    etats=table(D/'groupes_R05.csv')
    assert len(groupes)==len(etats)==86
    for n,(g,x) in enumerate(zip(groupes,etats,strict=True),1):
        assert all(index[k]['sha256']==initial[k] and int(index[k]['groupe_R05'])==n for k in g)
        assert x['etat']==('identique' if len({initial[k] for k in g})==1 else 'divergence de contenu')
    assert Counter(x['etat'] for x in etats)==info['groupes_R05']
    parse=Liens()
    parse.feed((D/'index_archives.html').read_text(encoding='utf8'))
    chemins=set()
    for k in parse.liens:
        assert not urlsplit(k).scheme and not urlsplit(k).netloc
        f=(D/unquote(k)).resolve()
        assert f.is_relative_to(R) and f.is_file(),k
        chemins.add(f.relative_to(R).as_posix())
    assert set(index)<=chemins
    nav=lire(D/'navigation_index.json')
    assert nav['affichage']==info['pieces'] and nav['copies']==info['pieces_identiques'] and nav['debord_320']<=1
    return dict(pieces=len(rows),liens=len(parse.liens),R05=info['groupes_R05'],groupes=info['groupes_identiques'])


def civil():
    idx=lire(D/'index_etapes.json')
    assert idx['sha256']==sha(R/'dashboard/etapes_reference.json')
    assert sum(idx['effectifs'].values())==237
    preuves=lire(D/'cypher.json')
    assert preuves['lecture_seule'] and preuves['concordance_profils_jours_climat']
    assert preuves['ecarts_bruts']==lire(D/'comparaison_base.json')
    props=lire(D/'proprietes_base.json')
    assert props['total']==dict(etapes=149258,heures=0,jours=149258,mailles=149258,listes=149258)
    assert all(sum(r[k] for r in props['reseaux'])==n for k,n in props['total'].items())
    for code,x in preuves['ecarts_bruts'].items():
        assert x['ecarts']=={'heures':idx['effectifs'][code]}
    assert [x['arrivee'] for x in preuves['variantes']]==[5,None,49]
    rows=table(D/'controle_parcours.csv')
    vus={(x['code'],x['mois'],int(x['rang'])) for x in rows}
    ref={c:lire(CONF/c/'resultats.json')['base']['mois'] for c in CODES}
    assert len(rows)==len(vus)==preuves['temoins']==87
    for r in rows:
        p=ref[r['code']][r['mois']]['points'][int(r['rang'])]
        assert all(int(r[k])==p[k] for k in ('T','E','attente')) and int(r['etapes'])==len(p['arcs'])
    n,m=[sum(int(r[k]) for r in rows) for k in ('etapes','segments')]
    assert (n,m)==(1712,44459)
    nav=lire(D/'navigation.json')
    assert len(nav)==6 and nav[0]['segments']==0 and nav[1]['source_archive']
    assert nav[1]['tableau']!=nav[2]['tableau']
    assert all(not v['erreurs'] and v['debord']<=1 and not v['alerte'] for v in nav)
    assert all(v['sources'] and v['controle'] for v in nav[1:])
    assert all(v['direct'] and v['reconstitue'] for v in nav[3:])
    assert {v['largeur'] for v in nav if v['defilement']} >= {320,420}
    return dict(temoins=len(rows),etapes=n,segments=m,neo4j=preuves['version'],vues=len(nav),
                proprietes_base=props['total'])


def ressources():
    x=lire(D/'ressources.json')
    for k,v in x['fichiers'].items():
        assert sha(R/k)==v['sha256']
    rows=table(D/'haltes.csv')
    inter=[r for r in rows if int(r['occurrences_intermediaires'])]
    assert len(rows)==2392 and len({r['lieu'] for r in rows})==x['lieux_distincts']==1680
    assert len({r['lieu'] for r in inter})==x['intermediaires_distincts']==172
    assert sum(int(r['occurrences_intermediaires']) for r in inter)==1625
    assert all(r['eau_modele']==r['vivres_modele']=='inconnu' and not r['cas_anterieur'] for r in inter)
    assert x['controle_C1']=='non concluant' and not x['recoupements_intermediaires']
    return dict(haltes=172,occurrences=1625,decision=x['decision'])


def controle():
    if not __debug__:
        raise RuntimeError('Les vérifications doivent rester activées')
    bilan=dict(integrite=predecesseurs(),D1=catalogue(),D2=civil(),D3=ressources())
    print('Contrôle des trois volets conforme.',flush=True)
    log=(D/'pytest.log').read_text(encoding='utf8')
    assert 'Windows fatal exception' not in log and not re.search(r'\d+ (?:errors?|failed)',log)
    val=re.search(r'(\d+) passed, (\d+) deselected',log)
    assert val and val.groups()==('168','1'),log[-260:]
    bilan['tests']=int(val[1])
    sortie=D/'bilan_verifie.json'
    liens=[(p.parent/unquote(k)).resolve() for p in D.glob('*.md')
        for k in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')) if not k.startswith('http')]
    assert all(k==sortie or k.is_file() for k in liens),[str(k) for k in liens if not k.is_file()]
    bilan['liens_md']=len(liens)
    pieces=[f for f in D.rglob('*') if f.is_file() and f!=sortie and '__pycache__' not in f.parts]
    bilan['pieces']={p.relative_to(R).as_posix():sha(p) for p in sorted(pieces)}
    if sortie.exists():
        assert bilan==lire(sortie),'Écart au bilan D déjà enregistré'
    else:
        ecrire(sortie.name,bilan)
    assert lire(sortie)==bilan
    print(len(pieces),'pièces,',bilan['liens_md'],'liens Markdown,',bilan['D1']['liens'],'liens HTML,',
          bilan['tests'],'tests et 2745 fichiers antérieurs inchangés')


if __name__=='__main__':
    controle()
