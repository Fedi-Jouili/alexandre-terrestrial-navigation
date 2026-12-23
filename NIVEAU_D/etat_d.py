"""État d'entrée du niveau D et sauvegarde ciblée avant intégration."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import hashlib
import json
import sys

D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R))
C=R/'NIVEAU_C'
CONF=R/'results/geo/confirmatoire'
CODES=('S1','S2','S3','X1')
INTEGRATION='dashboard/components/civil.py'


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def lire(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def ecrire(nom,obj):
    (D/nom).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf8')


def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def tableau(nom,lignes):
    with (D/nom).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def initial():
    if not __debug__ or (D/'initial.json').exists():
        raise RuntimeError('État déjà enregistré ou contrôles désactivés')
    h=lire(C/'initial.json')['empreintes']
    h.update(lire(C/'bilan_verifie.json')['pieces'])
    h['NIVEAU_C/bilan_verifie.json']=sha(C/'bilan_verifie.json')
    assert INTEGRATION in h
    ecarts=[k for k,v in h.items() if not (R/k).is_file() or sha(R/k)!=v]
    assert not ecarts,ecarts[:10]
    f=D/'civil_avant_D.zip'
    with ZipFile(f,'x',ZIP_DEFLATED) as z:
        z.write(R/INTEGRATION,INTEGRATION)
    ecrire('initial.json',dict(empreintes=h,sauvegarde=sha(f),cadre=sha(D/'00_Perimetre.md'),ecarts=ecarts))
    print(len(h),'empreintes vérifiées, comparateur sauvegardé')


if __name__=='__main__':
    initial()
