"""Utilitaires du niveau C. Les sorties ne quittent pas le dossier de travail."""
from pathlib import Path
import csv, json, sys, hashlib, math
C=Path(__file__).resolve().parent
R=C.parent
B=R/'NIVEAU_B'
A=R/'NIVEAU_A'
CONF=R/'results/geo/confirmatoire'
sys.path.insert(0,str(R))
PROTO=C/'00_Protocole_C.md'
CODES=('S2','X1','S3','S1')
MOIS=(1,4,7,10)


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def lire(p):
    return p if isinstance(p,dict) else json.loads(p.read_text(encoding='utf-8-sig'))


def ecrire(nom,valeur):
    (C/nom).write_text(json.dumps(valeur,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')


def tableau(nom,lignes):
    with (C/nom).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def cadre(e):
    a,b,c,d=e
    return (math.floor(a*60)/60,math.ceil(b*60)/60,math.floor(c*60)/60,math.ceil(d*60)/60)


def verifier():
    if not __debug__ or sha(PROTO)!=lire(C/'initial.json')['protocole']:
        raise ValueError("Protocole modifié ou contrôles désactivés")


def initial():
    assert not (C/'initial.json').exists()
    h=lire(B/'etat_initial.json')['empreintes']
    h.update(lire(B/'integrite.json')['modifications'])
    h.update(lire(B/'bilan_verifie.json')['pieces'])
    h['NIVEAU_B/bilan_verifie.json']=sha(B/'bilan_verifie.json')
    delta=[k for k,v in h.items() if sha(R/k)!=v]
    assert not delta,delta
    ecrire('initial.json',dict(protocole=sha(PROTO),empreintes=h,ecarts=delta))
    print(len(h),'entrées vérifiées et protocole',sha(PROTO))


if __name__=='__main__':
    initial()
