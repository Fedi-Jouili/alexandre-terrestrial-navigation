"""Relecture des décisions de C et répétition isolée du lot de réplication synthétique."""
from socle import *
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from base_locale import docker
sys.path.insert(0,str(C))
import lots,contre_calcul

if __name__=='__main__':
    for lot in lots.LOTS:
        lots.verifier_lot(lot)
    with (PRE/'controles_C.log').open('w',encoding='utf8') as out:
        subprocess.run([sys.executable,'-X','utf8','-B',str(C/'test_niveau_c.py'),'-v'],
            check=True,stdout=out,stderr=subprocess.STDOUT)
    b=contre_calcul.recompter()
    assert [{k:str(v) for k,v in r.items()} for r in b]==table(C/'par_budget.csv')
    total=sum(x['comparaisons'] for x in b)
    assert total==448000
    with TemporaryDirectory(prefix='repetition_c4_') as d:
        with ZipFile(C/'C4_replication.zip') as z:
            z.extractall(d)
        a=['run','--rm','--pull','never','--network','none','--cap-drop','ALL','--read-only',
           '--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--mount',f'type=bind,source={d},target=/cas,readonly',
           '-w','/cas','--entrypoint','python','ro-alexandre-dashboard:1.1','-I','-S','-B']
        version=docker(*a,'-V')
        sortie=json.loads(docker(*a,'repliquer.py'))
        assert sortie==lire(C/'lot_minimal/attendu.json')==lots.comparer_projet()
    ecrire('reproduction.json',dict(controles_C='controles_C.log',comparaisons=total,par_budget=sha(C/'par_budget.csv'),
        python_hote=sys.version.split()[0],python_conteneur=version,reseau_conteneur=False,
        C4=sha(C/'C4_replication.zip'),resultat=sortie,intervenant_externe=False))
    print(total,version,sortie)
