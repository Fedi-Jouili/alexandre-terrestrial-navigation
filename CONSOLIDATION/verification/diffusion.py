"""Inspection locale de l'arbre publiable et des objets Git, sans divulguer les valeurs détectées."""
from socle import *
from tools.preparer_diffusion import SUSPECT
from src.graphs.neo4j_client import load_settings
import re
from collections import Counter
G=['git','--no-optional-locks','-c','core.quotepath=false']
M=1024**2
POSTE=re.compile(rb'(?i)[A-Z]:[\\/]+Users[\\/]+(?!Public[\\/])[^\\/\x00\s]{2,48}[\\/]')
def git(*args):
    return subprocess.check_output([*G,*args]).decode('utf8')
def liste(*opts):
    return set(x for x in git('ls-files','-z',*opts).split('\0') if x and not hors(x))
def blobs():
    noms={}
    for r in git('rev-list','--objects','--all').splitlines():
        h,_,nom=r.partition(' ')
        if nom and not hors(nom):
            noms[h]=nom
    with subprocess.Popen([*G,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        try:
            for h,k in noms.items():
                p.stdin.write((h+'\n').encode('ascii'))
                p.stdin.flush()
                ref,typ,n=p.stdout.readline().split()
                assert ref.decode()==h
                b=p.stdout.read(int(n))
                assert len(b)==int(n) and p.stdout.read(1)==b'\n'
                if typ==b'blob':
                    yield k,b
        finally:
            p.stdin.close()
            assert p.wait()==0

def verifier(entrees):
    actif=load_settings()['NEO4J_PASSWORD'].encode('utf8')
    assert actif
    tailles=[]
    secrets,marqueurs,chemins,sensibles=[],[],[],[]
    for k,b in entrees:
        tailles.append((len(b),k))
        if actif in b:
            secrets.append(k)
        if SUSPECT.search(b):
            marqueurs.append(k)
        if POSTE.search(b):
            chemins.append(k)
        if Path(k).name in ('.env','secrets.toml') or k.lower().endswith(('.pem','.pfx','.p12','.key','.dump')):
            sensibles.append(k)
    return dict(fichiers=len(tailles),octets=sum(n for n,_ in tailles),
        maximum=max(tailles),bruts=sum(k.startswith('Data/raw/') for _,k in tailles),
        plus_20=[dict(chemin=k,octets=n) for n,k in sorted(tailles,reverse=True) if n>20*M],
        plus_50=sum(n>50*M for n,_ in tailles),plus_100=sum(n>100*M for n,_ in tailles),
        noms_sensibles=sensibles,motif_secret=marqueurs,mot_de_passe_actif=secrets,
        chemins_prives=len(chemins),exemples_chemins=sorted(set(chemins))[:8])

if __name__=='__main__':
    suivi=liste('--cached')
    autres=liste('--others','--exclude-standard')
    ignore=['.env','CONSOLIDATION/prive/avant_heures/neo4j.dump','CONSOLIDATION/prive/avant_consolidation.zip',
            'dashboard/etapes_reference.json','NIVEAU_A/sauvegarde/neo4j.dump',
            'Data/processed/geo/climat_worldclim_points.parquet']
    assert set(git('check-ignore','--',*ignore).splitlines())==set(ignore)
    # Les résumés eux-mêmes sont exclus pour que la vérification reste stable au rejeu.
    sortie={'CONSOLIDATION/preuves/diffusion.json','CONSOLIDATION/preuves/verification.json'}
    d=dict(ignores=ignore,licence_racine=[p.name for p in R.iterdir() if p.name.lower().startswith(('license','licence','copying'))],
        absents=sorted(x for x in suivi if not (R/x).is_file()),exclus=sorted(sortie))
    for cle,files in [('suivis',suivi),('ajoutables',autres),('historique',None)]:
        lignes=blobs() if files is None else ((k,(R/k).read_bytes()) for k in sorted(files-sortie) if (R/k).is_file())
        v=verifier(lignes)
        d[cle]=v
        print(cle,v['fichiers'],v['bruts'],v['maximum'],v['plus_50'],v['plus_100'],len(v['motif_secret']),len(v['mot_de_passe_actif']),v['chemins_prives'],flush=True)
    data=table(R/'Data/metadata/data_inventory.csv')
    d['inventaire']=dict(Counter(x['licence_verifiee'] for x in data))
    d['git_index_modifie']=bool(git('diff','--cached','--name-only'))
    grands=[]
    for k in liste('--others','--ignored','--exclude-standard','--','Data','results','archive',
                   'neo4j','NIVEAU_A','NIVEAU_B','NIVEAU_C','NIVEAU_D','CONSOLIDATION'):
        p=R/k
        if p.is_file() and p.stat().st_size>50*M:
            grands.append((p.stat().st_size,k))
    d['ignores_volumineux']=dict(plus_50=len(grands),plus_100=sum(n>100*M for n,k in grands),
        elements=sorted(grands,reverse=True))
    ecrire('diffusion.json',d)
