"""Inventaire local avant B puis contrôle des preuves historiques et des changements."""
import hashlib, json, sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
B = Path(__file__).resolve().parent
R = B.parent
sys.path.insert(0,str(R))
A = R/"NIVEAU_A"
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def lire(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def ecrire(n,o):
    (B/n).write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding="utf8")
def chemin(p):
    return p.relative_to(R).as_posix()
def inclure(d):
    return [p for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
def main():
    premiere=sys.argv[1:] == ['initial']
    chemin_init=B/'etat_initial.json'
    if premiere:
        assert not chemin_init.exists()
        avant=lire(A/'initial.json')['sha256']
        avant.update({k:v[1] for k,v in lire(A/'comparaison.json')['modifications'].items()})
        avant.update(lire(A/'bilan_verifie.json')['empreintes_pieces'])
        ecarts=[k for k,h in avant.items() if sha(R/k)!=h]
        assert not ecarts,ecarts
        fichiers = set(avant) | {chemin(p) for p in inclure(A)}
        for dossier in ('src','tools','tests','dashboard','notebooks','documentation'):
            fichiers.update(chemin(p) for p in inclure(R/dossier) if p.suffix in ('.py','.ipynb','.txt','.md','.toml','.yaml','.json') and not any(x in str(p).lower() for x in ('poster','report','rapport')))
        fichiers.add("NIVEAU_B/00_Protocole_B1_B2.md")
        h={k:sha(R/k) for k in sorted(fichiers)}
        with ZipFile(B/'sources_avant_B.zip','x',ZIP_DEFLATED) as z:
            for k in h:
                if k.startswith(('src/','dashboard/','notebooks/','tests/','tools/','documentation/')) or k in ('app_ro.py','README.md','compose.yaml','.gitignore','requirements.txt'):
                    z.write(R/k,k)
        ecrire('etat_initial.json',dict(empreintes=h,archive=sha(B/'sources_avant_B.zip'),ecarts_A=ecarts))
        print(len(h),'fichiers, état A vérifié, protocole',h['NIVEAU_B/00_Protocole_B1_B2.md'])
    else:
        old=lire(chemin_init)
        assert sha(B/'sources_avant_B.zip')==old['archive']
        delta={k:sha(R/k) for k,v in old['empreintes'].items() if sha(R/k)!=v}
        bloc=[k for k in delta if k.startswith(('NIVEAU_A/','NIVEAU_B/','AUDIT_INDEPENDANT/','results/','experiments/','suivi/','Data/'))]
        ecrire('integrite.json',dict(modifications=delta,ecarts_proteges=bloc))
        assert not bloc,bloc
        print(len(delta),'changements et aucune altération des références')
if __name__=='__main__':
    main()
