"""Migration minimale des chemins et test dans une copie renommée, sans écrire les résultats d'origine."""
import ast, csv, json, os, shutil, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
from etat_b import R,A,B,lire,sha,ecrire
from entrees import csv_ecrire
NB=sorted((R/'notebooks').glob('*.ipynb'))
MARQUEUR='ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "src/geonet").is_dir() and (p / "notebooks").is_dir())'
FIG='suivi/Audit/figures/dm2_toy_weight_triangle.png'


def adapter(texte):
    d=json.loads(texte)
    def change(l):
        if l.startswith('ROOT = next('):
            return MARQUEUR+'\n'
        if l.startswith('            CWD / "RO" if '):
            return '# Le nom du dossier est libre.\n'
        if l.startswith('# ---- Racine du projet'):
            return '# Racine par les dossiers du projet, depuis le carnet ou un descendant.\n'
        if l.startswith('# (le notebook est rangé dans RO/notebooks/'):
            return '# Les données sont lues depuis la racine.\n'
        if l.startswith('fig_path = ROOT / "Audit"'):
            return l.replace('ROOT / "Audit"', 'ROOT / "suivi" / "Audit"')
        if l.startswith('from tools.gel_geo import verifier'):
            return 'from tools.reference_geo import verifier_reference as verifier\n'
        return l
    def rep(x):
        return json.dumps(x,ensure_ascii=False)
    for c in d['cells']:
        if c['cell_type']!='code':
            continue
        for i,l in enumerate(c['source']):
            n=change(l)
            if n!=l:
                assert texte.count(rep(l))==1,l
                texte=texte.replace(rep(l),rep(n))
                c['source'][i]=n
    assert json.loads(texte)==d
    assert texte.count('ROOT = next(')==1
    return texte


def preparer():
    assert len(NB)==17
    pending={}
    with ZipFile(B/'sources_avant_B.zip') as z:
        for p in NB:
            brut=z.read('notebooks/'+p.name)
            nouv=adapter(brut.decode('utf8')).encode('utf8')
            assert p.read_bytes() in (brut,nouv),p
            if p.read_bytes()!=nouv:
                pending[p]=nouv
    for p,t in pending.items():
        p.write_bytes(t)
    print(len(pending),'cellules de localisation mises à jour, aucune sortie modifiée')


def controle(td):
    lignes=[]
    dossier=td/'notebooks'
    dossier.mkdir(parents=True)
    shutil.copytree(R/'src',td/'src',ignore=shutil.ignore_patterns('__pycache__'))
    ici=Path.cwd()
    try:
        os.chdir(dossier)
        for p in NB:
            dest=dossier/p.name
            shutil.copyfile(p,dest)
            code=[''.join(c['source']) for c in lire(dest)['cells'] if c['cell_type']=='code']
            ligne=next(l for txt in code for l in txt.splitlines() if l.startswith('ROOT = next('))
            arbre=ast.parse(ligne)
            env={'Path':Path}
            exec(compile(arbre,p.name,'exec'),env)
            assert env['ROOT']==td
            lignes.append(dict(carnet=p.name,cellules=len(code),racine_validee=True,
                              sha256=sha(dest),execution_complete=False))
    finally:
        os.chdir(ici)
    return lignes


def executer():
    import nbformat
    from nbclient import NotebookClient
    from clone import clone
    from contextlib import nullcontext
    with tempfile.TemporaryDirectory(prefix='validation_carnets_') as d:
        td=Path(d).resolve()/'projet renomme'
        rows=controle(td)
        csv_ecrire('carnets.csv',rows)
        def copier(nom):
            dest=td/nom
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(R/nom,dest)
        copier(FIG)
        gel='experiments/PROTOCOL_geo_SHA256.txt'
        copier(gel)
        for ligne in (R/gel).read_text(encoding='utf8').splitlines():
            copier(ligne.split('  ',1)[1])
        for p in ['tools/reference_geo.py','NIVEAU_A/sources_avant.zip','NIVEAU_A/transition_geo.json',
                  'results/final/figures/civil_cartes.png','results/final/figures/civil_sensibilite.png',
                  'results/geo/confirmatoire/comparaison.csv','results/geo/confirmatoire/hypotheses.csv',
                  'results/geo/confirmatoire/S3/itineraires.geojson']:
            copier(p)
        for code in ('S1','S2','X1','S3'):
            copier(f'results/geo/confirmatoire/{code}/resultats.json')
        for i in (14,17):
            row=rows[i-1]
            if str(i) not in sys.argv and any(k.isdigit() for k in sys.argv[1:]):
                continue
            with clone('carnet17') if i==17 else nullcontext() as start:
                if start:
                    start()
                path=td/'notebooks'/row['carnet']
                nb=nbformat.read(path,as_version=4)
                # Prévenir toute importation accidentelle depuis la racine du poste.
                env={**os.environ,'PYTHONPATH':str(td),'PYTHONDONTWRITEBYTECODE':'1'}
                from jupyter_client.kernelspec import KernelSpecManager
                spec=td/'kernels'/'projet'
                spec.mkdir(exist_ok=True,parents=True)
                (spec/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],
                    'display_name':'Python RO','language':'python'}),encoding='utf8')
                from jupyter_client import AsyncKernelManager
                km=AsyncKernelManager(kernel_name='projet',kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(spec.parent)]))
                client=NotebookClient(nb,km=km,timeout=240,allow_errors=False)
                client.execute(cwd=str(path.parent),env=env,cleanup_kc=True)
                assert all(c.get('execution_count') for c in nb.cells if c.cell_type=='code')
                row['execution_complete']=True
                csv_ecrire('carnets.csv',rows)
                print(i,'exécuté,',row['cellules'],'cellules',flush=True)
        ecrire('copie_renommee.json',dict(nom=td.name,carnets=len(rows),executions=[r['carnet'] for r in rows if r['execution_complete']],
                  triangle=(td/FIG).is_file(),sorties_originales_modifiees=False))


if __name__=='__main__':
    if 'migrer' in sys.argv:
        preparer()
    if 'tester' in sys.argv:
        executer()
