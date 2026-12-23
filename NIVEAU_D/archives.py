"""D1. Catalogue local par usage. Aucun déplacement ou nettoyage des pièces."""
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote
import os
from etat_d import R, D, lire, table, tableau, ecrire, sha

FAMILLES={
    'archive':'Instantanés avant finalisation et diffusion',
    'suivi/Dashboard_Evaluation':'Démonstration initiale',
    'suivi/Dashboard_Evaluation_Final':'Démonstration après corrections',
    'suivi/Cartographie_Revision':'Révision de la carte',
    'suivi/Audit':'Audits historiques',
    'suivi/Final_Evaluation':'Évaluation antérieure',
    'documentation/archive':'Guides antérieurs',
    'dashboard/screenshots':'Captures du dashboard',
    'results/archive_runs':'Exécutions datées',
    'results/archive_v1':'Calculs V1 archivés',
    'results/v2/e2/correction_A7/avant':'E2 avant correction A7',
    'results/geo/pilote':'Pilote géographique',
    'Data/metadata/archive':'Anciennes métadonnées',
    'Data/processed/archive':'Anciennes tables',
    'neo4j/queries/archive':'Anciennes requêtes',
    'neo4j/validation/archive_avant_extension_geo_20261219':'Validations antérieures du graphe',
    'references/archive':'Anciennes bibliographies',
    'tools/archive':'Anciens outils',
    'NIVEAU_A/captures':'Contrôles A',
    'NIVEAU_B/captures':'Contrôles B',
    'NIVEAU_C/essai_initial':'Essai C écarté'
}

PIECES={
    'NIVEAU_A/sources_avant.zip':'Sauvegardes privées',
    'NIVEAU_A/sauvegarde/neo4j.dump':'Sauvegardes privées',
    'NIVEAU_A/demonstration_interne.zip':'Démonstration interne A',
    'NIVEAU_A/exemple_autonome.zip':'Exemple autonome A',
    'NIVEAU_B/sources_avant_B.zip':'Sauvegardes privées',
    'NIVEAU_C/C1_codage_aveugle.zip':'Lot de lecture C1',
    'NIVEAU_C/C4_replication.zip':'Lot autonome C4',
    'NIVEAU_D/civil_avant_D.zip':'Sauvegardes privées'
}
GUIDES=('README.md','documentation/DASHBOARD_GUIDE.md','documentation/DASHBOARD_PRESENTATION_GUIDE.md',
        'documentation/REPRODUCTIBILITE.md','documentation/NEO4J_DOCKER_GUIDE.md',
        'NIVEAU_A/05_Evaluation_Academique.md','NIVEAU_B/06_Reproduction.md','NIVEAU_B/index_versions.csv',
        'NIVEAU_C/01_Bilan_Niveau_C.md','NIVEAU_C/05_Replication.md','dashboard/components/civil.py')


def autorise(k):
    p=Path(k)
    # Journal technique d'import Neo4j inclus dans le groupe R05 n° 12.
    if k in ('neo4j/validation/import_report.json',
             'neo4j/validation/archive_avant_extension_geo_20261219/import_report.json'):
        return True
    return (not p.is_absolute() and '..' not in p.parts and
            not any(s.startswith('.') or s=='__pycache__' for s in p.parts) and
            not any(x in k.lower() for x in ('poster','report','rapport','secret','credential','password'))
            and p.suffix.lower() not in ('.pem','.key','.pfx','.env','.pyc'))


def collecter():
    roles={}
    for d,famille in FAMILLES.items():
        assert (R/d).is_dir(),d
        for root,dirs,files in os.walk(R/d,followlinks=False):
            base=Path(root)
            dirs[:]=[p for p in dirs if autorise(p) and not (base/p).is_symlink()]
            for nom in files:
                fichier=base/nom
                k=fichier.relative_to(R).as_posix()
                if autorise(k) and not fichier.is_symlink():
                    roles[k]=famille
    roles.update(PIECES)
    for k in GUIDES:
        roles[k]='Repères de lecture'
    for x in table(R/'NIVEAU_B/index_versions.csv'):
        if autorise(x['chemin']):
            roles.setdefault(x['chemin'],'Pièces de référence indexées en B')
    groupes=lire(R/'AUDIT_INDEPENDANT/evidence/inventaire.json')['doublons']
    origines={}
    for n,g in enumerate(groupes,1):
        for k in g:
            if autorise(k):
                roles.setdefault(k,'Autres pièces du contrôle R05')
                origines[k]=n
    assert all(autorise(k) and (R/k).is_file() for k in roles)
    return roles,origines,groupes


def archive(k):
    return k in PIECES or any(k.startswith(d+'/') for d in FAMILLES)


def catalogue():
    roles,origines,groupes=collecter()
    h={k:sha(R/k) for k in roles}
    par_empreinte=defaultdict(list)
    for k,v in h.items():
        par_empreinte[v].append(k)
    lignes=[]
    priorite={k:i for i,k in enumerate(GUIDES)}
    for k in sorted(roles,key=lambda p:(priorite.get(p,len(GUIDES)),roles[p],p)):
        groupe=par_empreinte[h[k]]
        actifs=sorted(x for x in groupe if not archive(x))
        # Une identité d'octets est distincte de l'autorité scientifique d'une version.
        repere=actifs[0] if len(actifs)==1 else ''
        statut=('référence de lecture' if k in GUIDES else
                'lot C' if k.startswith('NIVEAU_C/C') else
                'archive privée' if k in PIECES else
                'historique' if archive(k) else 'version de travail')
        lignes.append(dict(famille=roles[k],statut=statut,chemin=k,octets=(R/k).stat().st_size,
            sha256=h[k],occurrences=len(groupe),equivalent_actuel=repere if k!=repere else '',
            groupe_R05=origines.get(k,'')))
    etats=[]
    origine={x['chemin']:x['sha256'] for x in table(R/'AUDIT_INDEPENDANT/evidence/empreintes.csv')}
    entree=lire(D/'initial.json')['empreintes']
    for no,g in enumerate(groupes,1):
        vus=[k for k in g if k in h]
        n=len({h[k] for k in vus})
        statut=('hors périmètre partiel' if len(vus)!=len(g) else
                'identique' if n==1 else 'divergence de contenu')
        etats.append(dict(groupe_R05=no,pieces_initiales=len(g),comparees=len(vus),
                          empreintes_distinctes=n,etat=statut,
                          modifications_depuis_audit=' | '.join(k for k in vus if h[k]!=origine[k]),
                          absents_etat_initial_D=' | '.join(k for k in vus if k not in entree),
                          modifications_D=' | '.join(k for k in vus if k in entree and h[k]!=entree[k])))
    doublons=[g for g in par_empreinte.values() if len(g)>1]
    resume=dict(pieces=len(lignes),familles=dict(Counter(r['famille'] for r in lignes)),
        octets=sum(x['octets'] for x in lignes),groupes_identiques=len(doublons),
        pieces_identiques=sum(map(len,doublons)),equivalents_uniques=sum(bool(x['equivalent_actuel']) for x in lignes),
        groupes_R05=dict(Counter(x['etat'] for x in etats)))
    return lignes,etats,resume


def lien(k,libelle):
    return f'<a href="../{quote(k,safe="/")}">{escape(libelle)}</a>'


def publier(lignes):
    lignes_html=[]
    for x in lignes:
        k=x['chemin']
        ref=x['equivalent_actuel']
        doublon=' · '+str(x['occurrences'])+' exemplaires' if x['occurrences']>1 else ''
        suite=' · '+lien(ref,'Équivalent actuel') if ref else ''
        groupe=f" · R05 / {x['groupe_R05']}" if x['groupe_R05'] else ''
        lignes_html.append(f"""<li data-famille="{escape(x['famille'])}" data-copie="{int(bool(doublon))}">
        <span>{escape(x['famille'])} · {escape(x['statut'])}{doublon}{groupe}</span>
        <strong>{lien(k,k)}</strong>
        <small>{format(x['octets'],',').replace(',', ' ')} octets · SHA-256 <code>{x['sha256']}</code>{suite}</small></li>""")
    categories=''.join('<option>'+escape(n)+'</option>' for n in sorted({x['famille'] for x in lignes}))
    page="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Archives du projet · Navigation terrestre</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f6f1;color:#183649;font:16px/1.5 system-ui}header{background:#142e40;color:white}
main,header div{max-width:1050px;margin:auto;padding:24px}h1{font:normal 2.25rem Georgia;margin:0}
nav{display:flex;flex-wrap:wrap;gap:1.3rem;margin:0 0 1.4rem}a{color:#095766;text-underline-offset:3px}
input,select,button{max-width:100%;font:inherit;color:inherit;padding:8px;background:white;border:1px solid #62777e;border-radius:.3rem}
form{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap}label{display:grid;grid-template-columns:minmax(0,1fr);gap:.2rem;max-width:100%;min-width:0}
select,input{min-width:0}select{width:100%}input[type=search]{width:16rem}
@media(max-width:540px){main,header div{padding:16px}h1{font-size:1.8rem}nav{gap:.7rem}label{width:100%}}
li{margin:0;padding:14px 0;border-top:1px solid #ccd5d6;overflow-wrap:anywhere}
ul{list-style:none;padding:0}strong{display:block}small,span{color:#465b64;font-size:.82rem}code{font-size:.78rem}
button{cursor:pointer}a:focus-visible,input:focus-visible,select:focus-visible,button:focus-visible{outline:3px solid #b35d26}
</style>
<header><div><h1>Archives et démonstrations</h1>Navigation terrestre · Index local du niveau D</div></header>
<main><nav>""" + ''.join(lien(k,n) for k,n in [
        ('documentation/DASHBOARD_PRESENTATION_GUIDE.md','Guide de démonstration'),
        ('suivi/Dashboard_Evaluation/11_Defense_Demonstration.md','Première démonstration'),
        ('suivi/Dashboard_Evaluation_Final/07_Defense_Demonstration.md','Démonstration révisée'),
        ('NIVEAU_B/index_versions.csv','Versions de référence'),
        ('NIVEAU_C/05_Replication.md','Réplication')])+"""</nav>
<p>Usage local. Les archives restent à leur emplacement d’origine. Une copie identique possède la même empreinte. Ne pas diffuser les sauvegardes privées.</p>
<form id="choix"><label>Recherche<input type="search" id="mot" placeholder="Nom, dossier, empreinte…"></label>
<label>Collection<select id="fam"><option value="">Toutes les collections</option>"""+categories+"""</select></label>
<label style="display:block"><input id="copie" type="checkbox"> Copies identiques</label><button type="reset">Tout afficher</button></form>
<p role="status" id="compteur"></p><ul>"""+''.join(lignes_html)+"""</ul>
<noscript>La liste complète est accessible sans JavaScript.</noscript></main>
<script>
const lignes=[...document.querySelectorAll('li')],form=document.querySelector('form');
function filtre(){
 const q=document.querySelector('#mot').value.toLocaleLowerCase('fr').trim();
 const cat=document.querySelector('#fam').value, copies=document.querySelector('#copie').checked;
 let n=0;
 for(const x of lignes){
 x.hidden=!!((cat && x.dataset.famille!==cat)||(copies&&x.dataset.copie!=='1')||!x.textContent.toLocaleLowerCase('fr').includes(q));
 if(!x.hidden)n++;
 }
 document.querySelector('#compteur').textContent=n.toLocaleString('fr')+(n>1?' fichiers sur ':' fichier sur ')+lignes.length.toLocaleString('fr');
}
form.addEventListener('submit',e=>e.preventDefault());form.addEventListener('input',filtre);
form.addEventListener('reset',()=>setTimeout(filtre,0));filtre();
</script></html>"""
    (D/'index_archives.html').write_text(page,encoding='utf8')


if __name__=='__main__':
    rows,groupes,bilan=catalogue()
    tableau('index_archives.csv',rows)
    tableau('groupes_R05.csv',groupes)
    ecrire('inventaire.json',bilan)
    publier(rows)
    print(bilan)
