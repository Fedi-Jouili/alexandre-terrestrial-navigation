"""Utilitaires de la vérification finale. Écritures limitées au dossier de consolidation."""
from pathlib import Path
import csv, json, hashlib, sys, os, subprocess, time
F=Path(__file__).resolve().parents[1]
R=F.parent
A,B,C,D=(R/('NIVEAU_'+i) for i in 'ABCD')
PRE=F/'preuves'
PRIVE=F/'prive'
CONF=R/'results/geo/confirmatoire'
CODES=('S1','S2','S3','X1')
PRE.mkdir(exist_ok=True)
sys.path.insert(0,str(R))
os.chdir(R)
sys.dont_write_bytecode=True
if not __debug__:
    raise RuntimeError('Activer les contrôles Python')


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def lire(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def ecrire(n,v):
    (PRE/n).write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')


def tableau(n,lignes):
    with (PRE/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def hors(k):
    k=k.lower().replace('\\','/')
    return 'poster' in k or 'rapport' in k or 'reports/' in k or 'build_report' in k or 'final_report' in k


def etat_d():
    h=lire(D/'initial.json')['empreintes']
    et=lire(D/'bilan_verifie.json')
    h.update(et['integrite']['actifs'])
    h.update(et['pieces'])
    h['NIVEAU_D/bilan_verifie.json']=sha(D/'bilan_verifie.json')
    return {k:v for k,v in h.items() if not hors(k)}


if __name__=='__main__':
    from zipfile import ZipFile,ZIP_DEFLATED
    if (PRE/'entree.json').exists():
        raise FileExistsError('État déjà pris')
    h=etat_d()
    ecarts=[k for k,v in h.items() if not (R/k).is_file() or sha(R/k)!=v]
    print('Références et écarts',len(h),ecarts[:15])
    assert not ecarts
    PRIVE.mkdir(exist_ok=True)
    docs=['README.md','.gitignore','.dockerignore','documentation/REPRODUCTIBILITE.md',
          'documentation/NEO4J_DOCKER_GUIDE.md','documentation/DASHBOARD_GUIDE.md']
    with ZipFile(PRIVE/'avant_consolidation.zip','x',ZIP_DEFLATED) as z:
        for k in docs:
            z.write(R/k,k)
    ecrire('entree.json',dict(compte=len(h),ecarts=ecarts,docs={k:sha(R/k) for k in docs},
        fin_D=sha(D/'bilan_verifie.json'),archive=sha(PRIVE/'avant_consolidation.zip')))
